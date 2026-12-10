# systems/audio_system.rpy
# 《有翼之暗》音频系统补强层（2026-09-14 · v1.0）
#
# 设计文档：docs/02_系统设计/有翼之暗_音频系统设计_20260914.md
# 与 data/audio_map.rpy 的关系：只叠加、不重构。passage 映射表与全剧本 389 处接线不动。
#
# 职责：
#   1. 显式注册 ambience / ui 通道
#      （必修：Ren'Py 8.5.3 get_channel 对未注册通道抛异常，auto_channels 仅含 "audio"）
#   2. 音量总线：duck/restore、mixer 读写、通道渐变音量
#   3. 情绪状态机：set_mood（档位切曲）/ set_tension（段内张力分层，不换曲）
#   4. SFX 随机化容器：play_sfx_v（多变体文件 + 音量随机；8.5.3 无 pitch 变调）
#
# 铁律（项目记忆）：
#   - screen 内触发音频必须用 `on "show"`，绝不用 `$` 语句（restart_interaction 死循环）
#   - 一切播放前 renpy.loadable 探测，缺失静默跳过（资产异步就位不阻塞开发）

init -50 python:

    # ------------------------------------------------------------------
    # 1. 通道注册（必须在 init phase；早于 audio_map.rpy 的 init 0）
    # ------------------------------------------------------------------
    # ambience：环境循环层（风/雨/心跳/脚步）
    #   - mixer="ambience"：**独立音量分组**（2026-10-25 起，此前挂 sfx）
    #     理由：挂 sfx 时环境音与音效抢同一个滑块，玩家无法单独平衡；
    #     实测环境层响度曾到 -54.1 LUFS（极差 33.6dB），独立分组才能与音效分别调。
    #   - loop=True + tight=True：无缝循环，fadeout 与下一循环重叠
    if not renpy.music.channel_defined("ambience"):
        renpy.music.register_channel("ambience", mixer="ambience", loop=True, tight=True)

    # ui：交互反馈音（点击/悬停/章节提示）
    #   - mixer="sfx"：属音效族，随音效滑块（UI 反馈不该单独占一档）
    #   - loop=False：一次性，零延迟优先
    if not renpy.music.channel_defined("ui"):
        renpy.music.register_channel("ui", mixer="sfx", loop=False)

    # 新 mixer 的兜底（2026-10-25 订正因果，取证见
    #   docs/02_系统设计/说明_RenPy引擎能力逆向_20261025.md）
    #   ⚠️ 旧注释「get_volume 缺键返回 0.0 ⇒ 老 persistent 环境音静默变哑」**因果不成立**：
    #     · 读口 renpy/preferences.py get_volume() 缺键确实给 0.0；
    #     · 但**播放口** renpy/audio/audio.py 用的是 volumes.get(mixer, 1.0) ⇒ 缺键＝满音量；
    #     · 且 init_mixers()（common/00mixers.rpy，init 1600）必然 setdefault 补 1.0，
    #       而 persistent 恢复早于 init 执行 ⇒ 老存档进游戏时也会被补齐。
    #   真会哑的只有「init 之后 register_channel(force=True) 新建 mixer」这一类，本项目不走。
    #   本函数**保留**：显式补键比依赖 init 顺序更稳（幂等、零成本）；
    #   但⛔ 别再把它描述成「必须修的老存档 bug」（它是防御，不是修复）。
    def _ensure_ambience_mixer():
        prefs = renpy.game.preferences
        if "ambience" not in prefs.volumes:
            prefs.volumes["ambience"] = 1.0
        prefs.mute.setdefault("ambience", False)

    _ensure_ambience_mixer()

    # ------------------------------------------------------------------
    # 1b. voice 峰值守卫：播放时按 AUDIO_LEVEL 注入逐文件 relative_volume
    #     （2026-10-25 主人裁定；表头见 data/audio_levels.rpy「voice → 峰值守卫」）
    #
    # 为什么需要钩子：voice 全库 595 处脚本直调 renpy.music.play(..., channel="voice")，
    #   而引擎**没有逐文件音量**（只有通道级 set_volume）⇒ 要按文件压只能在 play 处注入。
    # 为什么不改那 595 处调用点：改动面过大，且以后新增台词又得改一遍；
    #   包一层 renpy.music.play 对所有调用者一次生效。
    # 为什么只压不抬：voice 中位 -18.0 LUFS 已与 BGM 目标一致，动的是**真峰值 >-1 dBTP**
    #   的那 232 条（max +0.9 dBTP ＝真越 0 dBFS）；系数 10^((-1.0-TP)/20)，最大 -1.9 dB。
    # 幂等：_yyza_voice_level 标记防多次 init（reload／二周目）套娃包装。
    def _voice_level_of(path):
        """查 voice 峰值守卫系数；表里没有（＝真峰值已 ≤-1 dBTP）返回 1.0。"""
        try:
            table = AUDIO_LEVEL                 # data/audio_levels.rpy（init 0 定义）
        except NameError:
            return 1.0
        try:
            return float(table.get(path, 1.0))
        except Exception:                       # noqa: BLE001
            return 1.0

    def _install_voice_peak_guard():
        rm = renpy.music
        if getattr(rm, "_yyza_voice_level", False):
            return
        _orig_play = rm.play

        def _play_with_voice_level(filenames, channel="music", *args, **kwargs):
            if channel == "voice" and kwargs.get("relative_volume", 1.0) == 1.0:
                p = filenames[0] if isinstance(filenames, (list, tuple)) and filenames else filenames
                if isinstance(p, str):
                    lvl = _voice_level_of(p)
                    if lvl != 1.0:
                        kwargs["relative_volume"] = lvl
                        # 供真机探针取证（tools/_probe_audio_mixers.py 读它）：
                        # 只记**实际注入过**的最后一条，值＝那条台词被乘的系数
                        rm._yyza_voice_last = (p, lvl)
            return _orig_play(filenames, channel, *args, **kwargs)

        rm.play = _play_with_voice_level
        rm._yyza_voice_level = True

    _install_voice_peak_guard()

init python:

    # ------------------------------------------------------------------
    # 2. 音量总线
    # ------------------------------------------------------------------
    def get_mixer_volume(mixer):
        """读取 mixer 音量（0.0–1.0）。mixer ∈ {"music", "sfx", "voice", "ambience"}"""
        return renpy.game.preferences.get_volume(mixer)

    def set_mixer_volume(mixer, volume):
        """设置 mixer 音量（0.0–1.0）。mixer ∈ {"music", "sfx", "voice", "ambience"}"""
        renpy.game.preferences.set_volume(mixer, max(0.0, min(1.0, volume)))

    def set_channel_volume(channel, volume, delay=0.0):
        """通道级相对音量。delay = 渐变秒数（0 即时，>0 平滑）。"""
        renpy.music.set_volume(max(0.0, min(1.0, volume)), delay=delay, channel=channel)

    def duck_music(depth=0.45, fade=0.3):
        """叙事级 BGM 闪避：对质/揭示前压低音乐，突出 VO/SFX/心跳。
        depth: 压低比例（0.45 = 音乐降到 55%）；fade: 渐变秒数。"""
        renpy.music.set_volume(max(0.0, 1.0 - depth), delay=fade, channel="music")

    def restore_music(fade=1.2):
        """恢复 BGM 到 100%。"""
        renpy.music.set_volume(1.0, delay=fade, channel="music")

    # ------------------------------------------------------------------
    # 3. 情绪状态机（自适应音乐 · Ren'Py 无中间件的实现）
    # ------------------------------------------------------------------
    # 张力标尺 0 → 1：calm → unease → tension → dread → crisis
    # 候选曲均取自已入库的现库 BGM（set_mood 只选 renpy.loadable 存在的）
    MOOD_TRACKS = {
        "calm":    ["bgm_journey.mp3", "bgm_lake.mp3", "bgm_dawn.mp3"],
        "unease":  ["bgm_hub_ambient.mp3", "bgm_suspense_piano.mp3", "bgm_eerie.mp3"],
        "tension": ["bgm_deduction.mp3", "bgm_confront.mp3", "bgm_illusion.mp3"],
        "dread":   ["bgm_dark_abyss.mp3", "bgm_ritual_drums.mp3", "bgm_twins_creepy.mp3"],
        "crisis":  ["bgm_ultimate_confront.mp3", "bgm_truth_final.mp3", "bgm_dark_branch.mp3"],
    }

    # 当前情绪档位（防同档重复切曲）
    _current_mood = None
    # 当前张力 0–1
    _tension_level = 0.0
    # 张力心跳层是否由 set_tension 播起（stop 时只停自己播的）
    _tension_heartbeat_on = False

    def _mood_track_ok(fname):
        return renpy.loadable("audio/bgm/" + fname)

    def set_mood(mood, fadeout=1.5, fadein=1.0):
        """切情绪档位：从候选池随机选曲（只选文件存在的）。
        优先级低于精确映射——不要用它覆盖 play_bg 已显式指定的曲目。
        用法：自由探索段/系统界面（无精确映射时）的兜底选曲。"""
        global _current_mood
        if mood not in MOOD_TRACKS:
            return
        if mood == _current_mood:
            return
        pool = [t for t in MOOD_TRACKS[mood] if _mood_track_ok(t)]
        if not pool:
            return
        _current_mood = mood
        _chosen = "audio/bgm/" + renpy.random.choice(pool)
        # [2026-10-25 音量系数表] 兜底选曲同样走统一响度（audio_levels.rpy），否则与 play_bg 的曲子忽大忽小
        renpy.music.play(
            _chosen,
            channel="music", loop=True,
            fadeout=fadeout, fadein=fadein,
            relative_volume=AUDIO_LEVEL.get(_chosen, 1.0),
        )

    def set_tension(level, fade=0.5):
        """连续张力 0 → 1（段内不换曲的动态层）：
        - 音乐相对音量 1.0 → 0.75 微压（给心跳层让位）
        - level > 0.4 起叠加心跳循环层（sound 通道，音量随 level 升）
        - level == 0：恢复音乐音量、停自己播的心跳层
        心跳走 sound 通道而非 ambience，避免与 play_ambience 的环境层互相踩。"""
        global _tension_level, _tension_heartbeat_on
        level = max(0.0, min(1.0, level))
        if level == _tension_level:
            return
        _tension_level = level

        # 音乐微压（线性：满张力时 -25%）
        renpy.music.set_volume(1.0 - 0.25 * level, delay=fade, channel="music")

        if level > 0.4:
            if not _tension_heartbeat_on:
                # 心跳文件复用 AMBIENCE["heartbeat"] 槽位（audio_map.rpy 定义）
                hb = AMBIENCE.get("heartbeat", "ambience_heartbeat.wav")
                p = "audio/sfx/" + hb
                if renpy.loadable(p):
                    renpy.sound.play(
                        p, channel="sound", loop=True, fadein=fade,
                        relative_volume=0.12 + 0.28 * level,
                    )
                    _tension_heartbeat_on = True
        else:
            if _tension_heartbeat_on:
                renpy.music.stop(channel="sound", fadeout=fade)
                _tension_heartbeat_on = False

    # ------------------------------------------------------------------
    # 4. SFX 随机化容器（multi-shot）
    # ------------------------------------------------------------------
    # 引擎事实（8.5.3 源码验证）：无 pitch 变调 → 变体靠文件。
    # 变体约定：基文件 sfx_xxx.ext 的兄弟文件 sfx_xxx_01.ext、_02.ext…（编号连续）。
    # 播放时从 [基文件 + 全部变体] 随机挑一个，音量在区间内随机（relative_volume）。
    def play_sfx_v(name, vol=(0.85, 1.0), channel="sound"):
        """multi-shot 随机容器：多变体文件随机 + 音量随机（区间可调）。
        变体池由 audio_map.rpy 的 sfx_variant_pool 统一提供，单点实现不重复。
        基文件不存在 → 静默跳过（防御原则）。"""
        f = SFX.get(name)
        if not f:
            return
        pool = sfx_variant_pool(f)
        if not pool:
            return
        chosen = renpy.random.choice(pool)
        volume = renpy.random.uniform(max(0.0, vol[0]), min(1.0, vol[1]))
        renpy.sound.play(chosen, channel=channel, relative_volume=volume)
        # 「音效鉴赏」（2026-11-07）：听过即解锁（与 play_sfx 同口径；幂等、静默、不写档）
        try:
            unlock_music(name)
        except Exception:
            pass
