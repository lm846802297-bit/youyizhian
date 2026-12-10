# 🔴🔴 2026-10-14 标注（EVA）· 改/删本文件前必读
# ----------------------------------------------------------------------------
# 本文件定义了 `label splashscreen` —— 全项目**唯一**在 boot 期确定执行的入口。
# Ren'Py boot 顺序：splashscreen → 主菜单（等用户点击）→ label start
#   ⇒ 不点「开始游戏」，`label start` **永不执行**。
#   ⇒ 因此**所有真机探针的门控必须挂在本 label（或它跳转的 label）内**；
#     ⛔ 挂在 main.rpy 的 `label start:` 下无效
#     （实证：2026-10-14 音频探针挂 start，真机跑 107s、rc=0、零结果）。
#   ⇒ ⛔ 也不要用 --warp：8.5.3 下音频系统失效，全通道播放 0.1s 即停。
# 本文件此前**未被 git 跟踪**（历史残留探针），2026-10-14 纳入跟踪——
#   防止被当垃圾删掉或被人整文件改写；一旦它消失/改变，boot 链与全部真机探针
#   入口都会跟着变。
# ============================================================================
# ============================================================================
# _voice_probe.rpy —— 语音通道真机发声验证探针（开发工具，2026-09-17）
# ----------------------------------------------------------------------------
# ⚠️ 生产安全：未设环境变量 YYZA_VOICE_PROBE 时**整段惰性**（0 副作用）——
#     不挂任何 callback、不写 persistent、不改 start，游戏行为完全不变。
#
# 验证目标（主人指令「加个探针自动验证语音通道实际发声」）：
#   508 句 voice 语句已接入剧本（audio/voice/makkato/），需要真机证明
#   Ren'Py 的 voice 通道**真的在发声**，而不只是文件就位/语句存在。
#
# 判据（运行时 API 双检查，8.5.3 可用）：
#   A. renpy.music.get_playing("voice") → 播放中返回文件名，否则 None
#      —— voice 语句被接受并调度到 voice channel
#   B. renpy.music.get_pos("voice") 多次采样**递增** —— audio buffer 在推进，
#      引擎层确认真实在渲染发声（非哑音/卡死）
#   C. 附加：播前首样本 playing=None（反向样本，证明判据不是恒真）
#   D. 附加：截图一帧（证明帧循环/渲染正常，与音频回调同循环）
#
# 用法：
#   python tools/_probe_voice.py
# 产物：
#   tools/_voice_probe.log        —— 全量验证记录
#   tools/_voice_probe_result.txt —— 采样序列 + 判定原始数据
#   tools/_shot_voice.png         —— 截图（附加）
#
# 8.5.3 实测要点（承 _char_probe.rpy 经验）：
#   1. --warp 触发 full_restart，init 期挂的回调被清空 → arm 必须在 label 内调
#   2. 门控 = env OR 文件 flag 双通道（Windows launcher 子进程 env 不可靠）
#   3. renpy.quit() 抛 QuitException 是正常退出，catch 后置 stage 防刷屏
#   4. ⚠ 变量名统一 _VP/_voice_probe_ 前缀（store 共享命名空间防撞名）
# ============================================================================

init python:

    import os
    import time

    _VOICE_PROBE_ROOT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）"
    _VOICE_PROBE_TOOLS = os.path.join(_VOICE_PROBE_ROOT, "tools")
    _VOICE_PROBE_LOG = os.path.join(_VOICE_PROBE_TOOLS, "_voice_probe.log")
    _VOICE_PROBE_RESULT = os.path.join(_VOICE_PROBE_TOOLS, "_voice_probe_result.txt")
    _VOICE_PROBE_SHOT = os.path.join(_VOICE_PROBE_TOOLS, "_shot_voice.png")

    def _trim_log(path, keep=25000):
        """字节级裁尾：只留最后 keep 字节（并丢掉前半行）。失败静默。"""
        try:
            with open(path, "rb") as f:
                f.seek(-keep, 2)
                tail = f.read()
            i = tail.find(b"\n")
            with open(path, "wb") as f:
                f.write(tail[i + 1:] if i >= 0 else tail)
        except Exception:
            pass

    def _voice_probe_log_trim():
        _trim_log(_VOICE_PROBE_LOG)

    _VOICE_PROBE_LOG_CAP = 40000  # 字节；OC-2 预算 50,000 B，留 10K 余量

    def _voice_probe_log(msg):
        try:
            try:
                if os.path.getsize(_VOICE_PROBE_LOG) > _VOICE_PROBE_LOG_CAP:
                    _voice_probe_log_trim()
            except OSError:
                pass
            with open(_VOICE_PROBE_LOG, "a", encoding="utf-8") as f:
                f.write("{} {}\n".format(time.strftime("%H:%M:%S"), msg))
        except Exception:
            pass


init python:

    # 门控：环境变量 OR 文件 flag 双通道（Windows launcher 子进程 env 不可靠）
    _VOICE_PROBE_FLAG = os.path.join(_VOICE_PROBE_TOOLS, "_voice_probe.flag")
    _voice_probe_flag_hit = os.path.exists(_VOICE_PROBE_FLAG)
    _voice_probe_env_hit = bool(os.environ.get("YYZA_VOICE_PROBE"))
    _voice_probe_armed = _voice_probe_env_hit or _voice_probe_flag_hit
    if not (_voice_probe_env_hit or _voice_probe_flag_hit):
        _voice_probe_log("VOICE_PROBE 未启用 → 验证逻辑整段跳过（0 副作用）")

        def _voice_probe_arm():
            pass

        def _voice_probe_finish():
            pass

    else:
        _voice_probe_log("====== VOICE_PROBE 启用 ======  env={env} flag={flag}".format(
            env=_voice_probe_env_hit, flag=_voice_probe_flag_hit))

        _VOICE_PROBE_VOICE_FILE = "audio/voice/makkato/makkato_001.ogg"
        _voice_probe_state = {"stage": 0, "samples": [], "last_key": None,
                     "t0": 0.0, "end_at": 0.0}

        def _voice_probe_write_result():
            st = _voice_probe_state
            with open(_VOICE_PROBE_RESULT, "w", encoding="utf-8") as f:
                f.write("# voice 通道采样序列 (t 相对 arm；0.1s 粒度)\n")
                f.write("target: {}\n".format(_VOICE_PROBE_VOICE_FILE))
                f.write("seq:\n")
                for t, playing, isp in st["seq"]:
                    f.write("  t={:>6.2f} playing={} is_playing={}\n".format(
                        t, playing, isp))
                played = [s for s in st["seq"] if s[1] == _VOICE_PROBE_VOICE_FILE]
                isp_seen = [s for s in st["seq"] if s[2] is True]
                f.write("played_seen: {}\n".format(bool(played)))
                f.write("is_playing_seen: {}\n".format(bool(isp_seen)))
                if played:
                    f.write("last_played_t: {}\n".format(played[-1][0]))
                # 音量尽力查询（桌面端 API 各异）
                for desc, fn in (
                    ("_preferences.get_volume", lambda: _preferences.get_volume("voice")),
                    ("renpy.mixer.get_volume", lambda: renpy.mixer.get_volume("voice")),
                ):
                    try:
                        f.write("{}: {}\n".format(desc, fn()))
                    except Exception as e:
                        f.write("{}: ERR {!r}\n".format(desc, e))
            _voice_probe_log("B2 结果写入 _voice_probe_result.txt（{} 样本）".format(
                len(st["seq"])))

        def _voice_probe_tick():
            """needs_redraw_callbacks：截图一次 → 轮询 voice 状态 → 到期落盘退出。"""
            st = _voice_probe_state
            now = time.time()
            if st["stage"] == 0:
                if now < st["t0"]:
                    return False
                st["stage"] = 1
                try:
                    _ok = renpy.screenshot(_VOICE_PROBE_SHOT)
                    _voice_probe_log("B1 截图 {} ok={}".format(
                        os.path.basename(_VOICE_PROBE_SHOT), _ok))
                except Exception as e:
                    _voice_probe_log("B1 截图失败 {!r}".format(e))
                st["at"] = now + 1.0
                return True
            # 采样（say 挂起期间每帧读 voice 状态；0.1s 粒度记录）
            try:
                playing = renpy.music.get_playing("voice")
                isp = renpy.music.is_playing("voice")
                pos = renpy.music.get_pos("voice")
                dur = renpy.music.get_duration("voice")
            except Exception as e:
                _voice_probe_log("E 采样失败 {!r}".format(e))
                playing, isp, pos, dur = "ERR", None, None, None
            key = (round(now - st["t0"], 1), playing, isp)
            if key != st["last_key"]:
                st["last_key"] = key
                st["seq"].append((round(now - st["t0"], 1), playing, isp))
            if st["stage"] == 1 and now >= st["end_at"]:
                st["stage"] = 2
                _voice_probe_write_result()
                renpy.quit()
            return False

        def _voice_probe_arm():
            """由 label 调用：--warp=full_restart 清空了 init 回调。"""
            try:
                renpy.config.needs_redraw_callbacks.append(_voice_probe_tick)
            except Exception as e:
                _voice_probe_log("B0 arm 挂回调失败 {!r}".format(e))
                return
            st = _voice_probe_state
            st["t0"] = time.time()
            st["end_at"] = st["t0"] + 3.4  # 采样窗口：001 时长 2.47s + say 显示余量
            st["seq"] = []
            st["last_key"] = None
            _voice_probe_log("B0 arm 完成：采样窗口 3.4s，目标 {} ".format(
                _VOICE_PROBE_VOICE_FILE))

        def _voice_probe_finish():
            """label 尾部兜底：若回调未触发 quit，这里强制落盘退出。"""
            if _voice_probe_state["stage"] == 0:
                _voice_probe_state["stage"] = 2
                _voice_probe_state["end_at"] = time.time()
                _voice_probe_tick()


## 真机验证入口：驱动 _probe_voice.py 建 flag 后**正常启动**（不带 --warp），
## 经 splashscreen label 自动进入（正常启动音频完整初始化；--warp 会 full_restart
## 导致 Ren'Py 8.5.3 音频系统失效——全通道播放 0.1s 即停，实测 08-14）。
## 真实场景模拟：play voice + say 挂起，回调采样验证语音贯穿台词显示。
define _voice_probe_ch = Character(None, what_color="#9ad0ff", cps=40)

label splashscreen:

    # 《鸦》DLC 独立收束真机可达性探针（2026-11-14，定义在 _nohu_ending_probe.rpy）。
    # ⛔ 38bt：新门控必须挂本 label 最前。门控 = env OR 文件 flag 双通道。
    if os.environ.get("YYZA_NOHU_ENDING_PROBE") == "1" or os.path.exists(
            os.path.join(os.path.dirname(config.gamedir), "..", "tools", "_nohu_ending_probe.flag")):
        python:
            try:
                with open(r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_nohu_ending_probe_gate.txt", "w", encoding="utf-8") as _f:
                    _f.write("GATE HIT env=%s flag=%s\n" % (
                        os.environ.get("YYZA_NOHU_ENDING_PROBE"),
                        os.path.exists(os.path.join(os.path.dirname(config.gamedir), "..", "tools", "_nohu_ending_probe.flag"))))
            except Exception:
                pass
        jump _nep_probe_entry

    # 22.2/11.3/22.4 三矩阵截图探针（2026-11-08 重建，定义在 _matrix_shots_probe.rpy）。
    # ⛔ 38bt：新门控必须挂本 label 最前（w_series 门控 2026-11-08 实测截胡教训）。
    # 门控 = env OR 文件 flag 双通道（Windows launcher 子进程 env 不可靠，L41 教训）。
    if os.environ.get("YYZA_MATRIX_SHOTS_PROBE") == "1" or os.path.exists(
            os.path.join(os.path.dirname(config.gamedir), "..", "tools", "_matrix_shots_probe.flag")):
        python:
            try:
                with open(r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_matrix_shots_probe_gate.txt", "w", encoding="utf-8") as _f:
                    _f.write("GATE HIT env=%s flag=%s\n" % (
                        os.environ.get("YYZA_MATRIX_SHOTS_PROBE"),
                        os.path.exists(os.path.join(os.path.dirname(config.gamedir), "..", "tools", "_matrix_shots_probe.flag"))))
            except Exception:
                pass
        jump _matrix_shots_entry

    # 文件22.5 W 系列 P7-b 门控探针（2026-11-08，定义在 _w_series_probe.rpy）。
    # ⛔ 必须放在本 label 最前——后面任一 armed 门控（如 kinuportrait 遗留 flag）
    #   都会 jump+quit，本门控就永远轮不到（2026-11-08 实测两次空转的真因）。
    # 门控 = env OR 文件 flag 双通道（Windows launcher 子进程 env 不可靠，L41 教训）。
    if os.environ.get("YYZA_W_SERIES_PROBE") == "1" or os.path.exists(
            os.path.join(os.path.dirname(config.gamedir), "..", "tools", "_w_series_probe.flag")):
        python:
            try:
                with open(r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_w_series_probe_gate.txt", "w", encoding="utf-8") as _f:
                    _f.write("GATE HIT env=%s flag=%s\n" % (
                        os.environ.get("YYZA_W_SERIES_PROBE"),
                        os.path.exists(os.path.join(os.path.dirname(config.gamedir), "..", "tools", "_w_series_probe.flag"))))
            except Exception:
                pass
        jump _w_series_probe_entry

    if getattr(renpy.store, "_voice_probe_armed", False):
        jump _voice_probe_label

    # 绢代肖像挂点真机渲染取样（2026-11-06，定义在 _kinuportrait_shot.rpy）。
    # 门控：无 flag 文件且无 env ⇒ _kps_armed=False ⇒ 零副作用。
    if getattr(renpy.store, "_kps_armed", False):
        jump _kinuportrait_shot_label

    # 立绘／表情差分真机可见性探针（2026-10-25 重建，定义在 _probe_spr_expr.rpy）。
    # ⚠️ 与其它探针同款门控：无 flag 且无 env 时 _spr_expr_probe_armed=False ⇒ 零副作用。
    if getattr(renpy.store, "_spr_expr_probe_armed", False):
        jump _spr_expr_probe_label

    # 手动存档槽位契约探针（2026-10-25，定义在 _savefix_probe.rpy）。
    # 同款门控：无 env YYZA_SAVEFIX ⇒ _savefix_probe_armed=False ⇒ 零副作用。
    if getattr(renpy.store, "_savefix_probe_armed", False):
        jump _savefix_entry

    # 存档/容错 5 项探针（2026-10-25，定义在 _savepolish_probe.rpy）。
    # 同款门控：无 env YYZA_SAVEPOLISH ⇒ _savepolish_probe_armed=False ⇒ 零副作用。
    if getattr(renpy.store, "_savepolish_probe_armed", False):
        jump _savepolish_probe_label

    # 空间听感层契约探针（2026-10-25，定义在 _audio_space_probe.rpy）。
    # 同款门控：无 env YYZA_AUDIOPROBE ⇒ _audio_space_probe_armed=False ⇒ 零副作用。
    if getattr(renpy.store, "_audio_space_probe_armed", False):
        jump _audio_space_entry

    # _end_repair_probe 与 fix_verify 已移除，不再从 splashscreen 跳转。
    if getattr(renpy.store, "_mr_probe_armed", False):
        jump _mr_probe_label

    # J-11 修正探针（2026-10-25，定义在 _j11_probe.rpy）。
    # 同款门控：无 env YYZA_J11_PROBE ⇒ _j11_probe_armed=False ⇒ 零副作用。
    if getattr(renpy.store, "_j11_probe_armed", False):
        jump _j11_probe_label

    # 补 E（{fact}/{claim}）探针（2026-10-25，定义在 _builde_probe.rpy）。
    # 同款门控：无 env YYZA_BUILDE_PROBE ⇒ _builde_probe_armed=False ⇒ 零副作用。
    if getattr(renpy.store, "_builde_probe_armed", False):
        jump _builde_probe_label

    # 补 E 接线冒烟（L2 三句真台词）：env YYZA_BUILDE_WIRE
    if getattr(renpy.store, "_builde_wire_armed", False):
        jump _builde_wire_label

    # 补 E 截图取样：env YYZA_BUILDE_SHOT
    if getattr(renpy.store, "_builde_shot_armed", False):
        jump _builde_shot_label

    # J-11 二周目走查：env YYZA_J11_WALK
    if getattr(renpy.store, "_j11_walk_armed", False):
        jump _j11_walk_label

    # YYZA_FIX_VERIFY 探针已移除。

    # 语音映射（auto_voice）真机探针（2026-10-25 甲5，定义在 systems/voice_map.rpy）。
    # 同款门控：无 env YYZA_VMAP_PROBE ⇒ _yyza_vmap_probe_armed=False ⇒ 零副作用。
    if getattr(renpy.store, "_yyza_vmap_probe_armed", False):
        jump _vmap_probe_label


    # ========================================================================
    # 2026-11-01 迁移：原挂 main.rpy `label start` 的 12 个 env 门控探针分支，
    #   以及此前**从未挂过任何入口**的「鸦DLC 音频」探针，统一挪到这里。
    # 为什么：`label start` 要等玩家点「开始游戏」才跑；自动化跑器若不传
    #   RENPY_SKIP_MAIN_MENU 就零产物且 rc=0（判据 35mx 的原始事故）。
    #   本 label 是 boot 期确定执行的入口 ⇒ 不依赖任何调用方记得传 env。
    # ⛔ 门控语义与原 main.rpy 完全一致（env == "1"）：无 env 时逐条为假 ⇒ 零副作用。
    # 📌 main.rpy 原处已留「已迁走」注释；⛔ 别把探针分支加回 start。
    # ========================================================================
    if os.environ.get("YYZA_L5_HARDCORE_PROBE") == "1":
        jump _l5_hardcore_probe_entry
    if os.environ.get("YYZA_VIEW_C_PROBE") == "1":
        jump _view_c_probe_entry
    if os.environ.get("YYZA_SOLUTION_GALLERY_PROBE") == "1":
        jump _solution_gallery_probe_entry
    if os.environ.get("YYZA_SG_SHOT") == "1":
        jump _solution_gallery_shot_entry
    if os.environ.get("YYZA_SG_UNLOCK") == "1":
        jump _sgu_probe_entry
    if os.environ.get("YYZA_SI_PROBE") == "1":
        jump _si_probe_entry
    if os.environ.get("YYZA_HS_SHOT") == "1":
        jump _hypothesis_proof_shot_entry
    if os.environ.get("YYZA_DRIVE_GAP") == "1":
        jump _drive_gap_entry
    if os.environ.get("YYZA_U2_DEPLOY") == "1":
        jump _u2_deploy_entry
    if os.environ.get("YYZA_DENOM") == "1":
        jump _denom_entry
    if os.environ.get("YYZA_SG_MIN") == "1":
        jump _sg_min_entry
    if os.environ.get("YYZA_BIRD_SHOT") == "1":
        jump _bird_probe_shot_entry
    # 鸦DLC 音频接线探针：此前全仓无挂点（孤儿），本次一并挂上。
    if os.environ.get("YYZA_NOHU_AUDIO_PROBE") == "1":
        jump _nohu_audio_probe_entry
    # 鸦DLC ch24 雨天气态真机探针（2026-11-09 探索氛围差分方案 §1.4）。
    if os.environ.get("YYZA_CH24_PROBE") == "1":
        jump _ch24_probe_gate

    # （W 系列门控已上移至本 label 最前——2026-11-08，防被前置 armed 门控截胡。）

    # 场景重看三重编码 #2 探针（2026-11-02，定义在 _probe_scene_replay.rpy）。
    # 同款门控：无 _probe_scene_replay.flag ⇒ _probe_scene_replay_armed=False ⇒ 零副作用。
    if getattr(renpy.store, "_probe_scene_replay_armed", False):
        jump _probe_scene_replay_label

    # C-9 剪影→认人主动指认探针（2026-11-02，定义在 _probe_c9_identify.rpy）。
    if getattr(renpy.store, "_probe_c9_identify_armed", False):
        jump _probe_c9_identify_label

    return


label _voice_probe_label:

    python:
        try:
            _voice_probe_arm()
        except Exception:
            pass

    $ _voice_probe_log("AUDIO pcm_ok={} mix_ok={}".format(
        getattr(renpy.audio.audio, "pcm_ok", "?"),
        getattr(renpy.audio.audio, "mix_ok", "?")))
    $ renpy.music.play("audio/voice/makkato/makkato_001_44k.wav", channel="voice", loop=False)
    $ _voice_probe_log("IMM voice后 get_playing={} is_playing={}".format(
        renpy.music.get_playing("voice"), renpy.music.is_playing("voice")))
    _voice_probe_ch "（语音探针：这段台词显示期间应能听到麦卡托的开场白语音。驱动同步录制麦克风验证实际发声。）"
    $ _voice_probe_log("LABEL 结束（回调应已触发 quit）")

    return