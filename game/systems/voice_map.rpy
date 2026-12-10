# -*- coding: utf-8 -*-
# ============================================================================
# voice_map.rpy —— 麦卡托语音「台词 → 录音」自动接线（config.auto_voice）
# 甲5 · voice-binder · 2026-10-25
# ----------------------------------------------------------------------------
# 背景（实测，非推测）：
#   库里原作者内联绑定 588 处，形态为
#       $ renpy.music.play("audio/voice/makkato/makkato_NNN.ogg", channel="voice", loop=False)
#       makkato "台词"
#   一条录音紧跟一句台词（中间只隔空行/注释/无 say 的演出语句），指向缺失文件＝0。
#
#   但这些内联播放**在台词真正显示时已经被引擎停掉**：
#   renpy/common/00voice.rpy 的 voice_interact()（每交互开始执行）在本行没有
#   voice 语句（_voice.play 为 None）时走 `renpy.sound.stop(channel="voice")`
#   （8.5.3 源码 508-511 行）⇒ 内联 play 起播的那一帧之后即被静音，玩家听不到。
#   真机读数（tools/_voice_map.log，2026-10-25 18:33 帧采样）：
#       P8a playing='audio/voice/makkato/makkato_001.ogg'   ← play 后确实起播
#       SM  n=1..37 playing=None pos=None                  ← 台词一开始就全 None
#   对照：由 auto_voice 交给引擎播的那一条，在同一台词期间 pos 正常前进
#       P4 post-say playing='.../makkato_223.ogg' pos=0.256 。
#   ⇒ 结论：内联 play + say 的写法在 8.5.3 下是「哑语音」；由引擎语音通道接管才发声。
#
# 因此本文件做的事：让 config.auto_voice 用「台词文本 → 录音」可证索引接管播放，
#   把已经写好但发不出声的 588 处绑定**变回声**；未命中一律返回 None（零副作用）。
#
# 三保险（任一不满足即返回 None）：
#   1) 预测期不参与（避免 preload 错文件、日志噪音）；
#   2) 归一化文本必须在 data/voice_map.rpy 里唯一命中；
#   3) 命中的文件必须 renpy.loadable(..., directory="audio")。
#   ⚠️ 曾经的「voice 通道正在播就让路」守卫已**删除**：实测它会让台词彻底静音，
#      与修复目标相反（内联那一条本来就活不到台词显示）。
#
# ⭐ 2026-10-25 voice-disambig 补：**两级查找**——① 先查 `_YYZA_VOICE_POS_MAP`
#   （按 tlid 的位置精确绑定，18 条，修复文本重复歧义 + 文本归一化为空的点位）；
#   ② 再回落本文上面说的文本表（560 条）。位置表由
#   `tools/gen_voice_map_by_pos.py` 从「引擎导出的 tlid 表 × 剧本内联 play 的
#   文件:行」复算生成，⛔ 非手抄。实测覆盖率 573/594 → 591/594，剩余 3 处
#   （d7_church.rpy:143/172、manor.rpy:2868 的 play 后面没有可归属的台词，
#   auto_voice 根本不会被调用）属资产缺口，不硬凑。
#
# 归一化规则（必须与生成器逐字一致；生成器：
#   C:\Users\84680\AppData\Local\Temp\yyza_gen_voice_map.py）：
#   [[tag:内容]] → 内容 ；[[tag]] → 空 ；最后只保留字母/数字/汉字（丢标点与空白）。
#
# 玩家面：本文件不含任何面向玩家的文案。日志/探针仅在 YYZA_VMAP_LOG=1 或
#   YYZA_VMAP_PROBE=1 时启用；正式运行 0 写盘、0 副作用。
# ============================================================================

init -8 python:

    import os as _yyza_vmap_os
    import re as _yyza_vmap_re
    import time as _yyza_vmap_time
    import io as _yyza_vmap_io

    # ---- 探针/日志开关（默认全关）------------------------------------------
    _yyza_vmap_probe_armed = (_yyza_vmap_os.environ.get("YYZA_VMAP_PROBE") == "1")
    _yyza_vmap_dbg = (_yyza_vmap_os.environ.get("YYZA_VMAP_LOG") == "1") or _yyza_vmap_probe_armed

    _YYZA_VMAP_ROOT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）"
    _YYZA_VMAP_LOG = _yyza_vmap_os.path.join(_YYZA_VMAP_ROOT, "tools", "_voice_map.log")

    def _vmap_probe_log(msg):
        if not _yyza_vmap_dbg:
            return
        try:
            with _yyza_vmap_io.open(_YYZA_VMAP_LOG, "a", encoding="utf-8", newline="") as _f:
                _f.write(u"{} {}\n".format(_yyza_vmap_time.strftime("%H:%M:%S"), msg))
        except Exception:
            pass

    def _vmap_probe_reset():
        if not _yyza_vmap_dbg:
            return
        try:
            with _yyza_vmap_io.open(_YYZA_VMAP_LOG, "w", encoding="utf-8", newline="") as _f:
                _f.write(u"")
        except Exception:
            pass

    # ---- 归一化（与生成器同规则）-------------------------------------------
    _YYZA_VMAP_TAG_RE = _yyza_vmap_re.compile(r"\[\[\s*[a-z\-]+\s*:\s*([^\]]*)\]\]")
    _YYZA_VMAP_BARE_RE = _yyza_vmap_re.compile(r"\[\[[^\]]*\]\]")

    def _yyza_voice_norm(text):
        if not text:
            return u""
        s = _YYZA_VMAP_TAG_RE.sub(lambda m: m.group(1), text)
        s = _YYZA_VMAP_BARE_RE.sub(u"", s)
        return u"".join([ch for ch in s if ch.isalnum()])

    # ---- 引擎钩子：config.auto_voice(tlid) ---------------------------------
    # 🔴 说话人白名单：`renpy/ast.py:988` 在 say 之前写 `_last_say_who = self.who`
    #   （脚本里写的原始名，如 "makkato"）。没有这道闸，映射表里那些短句
    #   （"是的。""怎么会。""谁知道呢。"…）会被旁白／其他角色的同名台词命中 ⇒ 张冠李戴。
    #   实测：全库有 87 处非 makkato 台词与映射表文本相同（narration 37＋他人 50）。
    #   ⚠️ 只放 makkato：它是全库唯一有录音且被内联绑定过的角色（594 处绑定全挂在它名下）。
    #      `nohu_makkato`（script/nohu_ch04.rpy:57，同为「麦卡托」）刻意**未放**——
    #      该分支零语音绑定（nohu_ending_main.rpy 14 句 0 绑定），无证据共享录音；
    #      若主人裁定要放，只改这一行常量即可（影响 3 句）。
    _YYZA_VMAP_WHO = (u"makkato",)

    def _yyza_auto_voice(tlid):
        try:
            if getattr(renpy.display.predict, "predicting", False):
                return None
            who = getattr(renpy.store, "_last_say_who", None)
            if who not in _YYZA_VMAP_WHO:
                return None
            # ---- ① 位置精确绑定（voice-disambig · 2026-10-25）------------------
            #   `tlid` 是 Ren'Py 为**每条 say 语句**生成的 translation identifier
            #   （`<label>_<md5[:8]>`，renpy/translation/__init__.py:317），行级唯一；
            #   表值＝该行作者内联 play 的录音。故「同一句台词在不同场景配不同录音」
            #   （纯文本表必然二选一的 14 处）与「归一化后文本为空」（「……」1 处）
            #   都能按位置钉死。**先查位置表，查不到再回落文本表** ⇒ 老路径零回归。
            #   ⚠️ 用 getattr 而不是直接引用：生成物 data/voice_map.rpy 若被回滚成
            #      没有 POS 段的旧版，这里退化为 {}（＝退回纯文本，不会 NameError 全哑）。
            _pos_map = getattr(renpy.store, "_YYZA_VOICE_POS_MAP", None) or {}
            _pos = _pos_map.get(tlid)
            if _pos is not None:
                _pos_fn, _pos_who = _pos
                if who == _pos_who and renpy.loadable(_pos_fn, directory="audio"):
                    _vmap_probe_log(u"AUTO pos tlid={!r} who={!r} -> {!r}".format(
                        tlid, who, _pos_fn))
                    return _pos_fn
                _vmap_probe_log(u"AUTO pos-skip tlid={!r} who={!r} want={!r} loadable={!r}".format(
                    tlid, who, _pos_who, renpy.loadable(_pos_fn, directory="audio")))
            # ---- ② 回落：台词文本 → 录音（上一批的 560 条索引，保持原样）--------
            text = getattr(renpy.store, "_last_say_what", None)
            if not text:
                return None
            key = _yyza_voice_norm(text)
            fn = _YYZA_VOICE_TEXT_MAP.get(key)
            if not fn:
                _vmap_probe_log(u"AUTO miss tlid={!r} who={!r} key={!r}".format(tlid, who, key))
                return None
            if not renpy.loadable(fn, directory="audio"):
                _vmap_probe_log(u"AUTO not-loadable {!r}".format(fn))
                return None
            _vmap_probe_log(u"AUTO play tlid={!r} who={!r} key={!r} -> {!r}".format(tlid, who, key, fn))
            return fn
        except Exception as _e:
            _vmap_probe_log(u"AUTO error {!r}".format(_e))
            return None

    config.auto_voice = _yyza_auto_voice

    # ---- 探针设施 ----------------------------------------------------------
    _yyza_vmap_probe_state = {"t0": 0.0, "n": 0}

    def _vmap_probe_watchdog():
        # 单次触发：一旦决定退出就不再重复调用 renpy.quit()（上一版无限重复曾刷满日志）
        try:
            _st = _yyza_vmap_probe_state
            if _st.get("p9"):
                return
            _t0 = _st.get("t0") or 0.0
            if _t0 and (_yyza_vmap_time.time() - _t0) > 45.0:
                _st["p9"] = True
                try:
                    renpy.config.needs_redraw_callbacks.remove(_vmap_probe_watchdog)
                except Exception:
                    pass
                try:
                    renpy.config.needs_redraw_callbacks.remove(_vmap_sampler)
                except Exception:
                    pass
                _vmap_probe_log(u"P9 watchdog quit")
                renpy.quit()
        except Exception:
            pass

    def _vmap_sampler():
        """逐帧采样：语音是否真的在台词期间发声（voice 与 sound 通道对照）。"""
        try:
            _st = _yyza_vmap_probe_state
            _st["n"] = _st.get("n", 0) + 1
            if _st["n"] <= 30:
                _vmap_probe_log(u"SM n={} voice={!r}/{!r} sound={!r}/{!r}".format(
                    _st["n"],
                    renpy.music.get_playing("voice"), renpy.music.get_pos("voice"),
                    renpy.music.get_playing("sound"), renpy.music.get_pos("sound")))
        except Exception:
            pass


# ============================================================================
# 真机探针（env YYZA_VMAP_PROBE=1 时由 splashscreen 分发进入）
#   证明：① 命中返回正确文件；② 未命中返回 None 且不报错；
#        ③ 引擎真的把该文件送到 voice 通道并在台词期间发声（pos 前进）；
#        ④ 对照：同一文件走 sound 通道能活，走 voice 通道被引擎停掉。
# ⚠️ 必须挂 label splashscreen 分发（主菜单不走 label start；--warp 会废掉音频）。
# ============================================================================

define _vmap_probe_ch = Character(None, what_color="#9ad0ff", cps=40)


screen _vmap_probe_screen():
    timer 0.4 action Return()


label _vmap_probe_label:

    $ _vmap_probe_reset()
    $ _vmap_probe_log(u"P0 armed map={} ambig={}".format(len(_YYZA_VOICE_TEXT_MAP), len(_YYZA_VOICE_AMBIGUOUS)))

    python:
        _yyza_vmap_probe_state["t0"] = _yyza_vmap_time.time()
        try:
            renpy.config.needs_redraw_callbacks.append(_vmap_probe_watchdog)
        except Exception as _e:
            _vmap_probe_log(u"P0b watchdog arm failed {!r}".format(_e))
        try:
            renpy.game.preferences.afm_enable = True
            renpy.game.preferences.afm_time = 1
        except Exception as _e:
            _vmap_probe_log(u"P0c afm set failed {!r}".format(_e))

    # ---- ①② 解析器单元测试 -------------------------------------------------
    python:
        _vmap_saved = getattr(renpy.store, "_last_say_what", None)
        _vmap_saved_who = getattr(renpy.store, "_last_say_who", None)
        renpy.store._last_say_who = u"makkato"
        renpy.store._last_say_what = u"这栋房子里只有你我二人。窗户和门都从里面反锁，外面打不开。"
        _vmap_probe_log(u"P1 unit-hit -> {!r}".format(_yyza_auto_voice("probe-hit")))
        renpy.store._last_say_what = u"（探针：这句台词在库里没有录音。）"
        _vmap_probe_log(u"P2 unit-miss -> {!r}".format(_yyza_auto_voice("probe-miss")))
        # 守卫用例：文本命中但说话人不是 makkato ⇒ 必须 None（否则张冠李戴）
        renpy.store._last_say_what = u"怎么会。"
        renpy.store._last_say_who = u"kisarazu"
        _vmap_probe_log(u"P2b unit-other-who -> {!r}".format(_yyza_auto_voice("probe-other")))
        renpy.store._last_say_who = u"makkato"
        _vmap_probe_log(u"P2c unit-same-who -> {!r}".format(_yyza_auto_voice("probe-same")))
        renpy.store._last_say_what = _vmap_saved
        renpy.store._last_say_who = _vmap_saved_who

    # ---- ③ 端到端：真 say 走引擎 auto_voice，期间逐帧采样 -------------------
    python:
        renpy.music.stop(channel="voice")
        _yyza_vmap_probe_state["n"] = 0
        renpy.config.needs_redraw_callbacks.append(_vmap_sampler)
        _vmap_probe_log(u"P3 pre-say voice={!r}".format(renpy.music.get_playing("voice")))
        _vmap_probe_log(u"P3b guard-who={!r}".format(getattr(renpy.store, "_last_say_who", None)))
    makkato "这栋房子里只有你我二人。窗户和门都从里面反锁，外面打不开。"
    python:
        _vmap_probe_log(u"P4 post-say voice={!r} pos={!r}".format(
            renpy.music.get_playing("voice"), renpy.music.get_pos("voice")))

    # ---- ④ 未命中：不得报错、不得出声 --------------------------------------
    python:
        _yyza_vmap_probe_state["n"] = 0
    _vmap_probe_ch "（探针：本句文本不在映射表内，应当完全静音且无异常。）"
    python:
        _yyza_vmap_probe_state["n"] = 0
    _vmap_probe_ch "怎么会。"
    python:
        _vmap_probe_log(u"P5b narrator-collide voice={!r} pos={!r}".format(
            renpy.music.get_playing("voice"), renpy.music.get_pos("voice")))
    python:
        _vmap_probe_log(u"P5 post-miss voice={!r} pos={!r}".format(
            renpy.music.get_playing("voice"), renpy.music.get_pos("voice")))

    # ---- ⑤ 对照：同一文件走 sound 通道，看它能不能活过一句 say -------------
    python:
        renpy.music.stop(channel="voice")
        renpy.music.stop(channel="sound")
        _yyza_vmap_probe_state["n"] = 0
        renpy.music.play("audio/voice/makkato/makkato_002.ogg", channel="sound", loop=False)
        _vmap_probe_log(u"P6a sound-play voice={!r} sound={!r}".format(
            renpy.music.get_playing("voice"), renpy.music.get_playing("sound")))
    _vmap_probe_ch "（探针：对照通道采样。）"
    python:
        _vmap_probe_log(u"P6b sound-post voice={!r} sound={!r} pos={!r}".format(
            renpy.music.get_playing("voice"), renpy.music.get_playing("sound"),
            renpy.music.get_pos("sound")))

    # ---- ⑥ 生产形态：内联 play（真脚本里就有这一行）＋ auto 接管，不得双播/哑 ----------
    python:
        renpy.music.stop(channel="voice")
        renpy.music.stop(channel="sound")
        _yyza_vmap_probe_state["n"] = 0
        _yyza_vmap_probe_state["t0"] = _yyza_vmap_time.time()
        renpy.music.play("audio/voice/makkato/makkato_223.ogg", channel="voice", loop=False)
        _vmap_probe_log(u"P6x inline-pre voice={!r} pos={!r}".format(
            renpy.music.get_playing("voice"), renpy.music.get_pos("voice")))
    makkato "这栋房子里只有你我二人。窗户和门都从里面反锁，外面打不开。"
    python:
        _vmap_probe_log(u"P6y inline-post voice={!r} pos={!r} last_voice_play={!r}".format(
            renpy.music.get_playing("voice"), renpy.music.get_pos("voice"),
            getattr(renpy.store, "_last_voice_play", None)))

    # ---- ⑦ 过期文本重播风险：say 之后的非 say 交互（pause / with）不得让上句重播 ----
    python:
        _yyza_vmap_probe_state["n"] = 0
    $ _vmap_probe_log(u"P7a pre-pause voice={!r} pos={!r}".format(renpy.music.get_playing("voice"), renpy.music.get_pos("voice")))
    $ renpy.pause(1.2)
    $ _vmap_probe_log(u"P7b post-pause voice={!r} pos={!r}".format(renpy.music.get_playing("voice"), renpy.music.get_pos("voice")))
    scene black with dissolve
    $ _vmap_probe_log(u"P7c post-with voice={!r} pos={!r}".format(renpy.music.get_playing("voice"), renpy.music.get_pos("voice")))
    python:
        _yyza_vmap_probe_state["n"] = 0
        renpy.music.stop(channel="voice")
    $ _vmap_probe_log(u"P7d pre-screen voice={!r}".format(renpy.music.get_playing("voice")))
    call screen _vmap_probe_screen
    $ _vmap_probe_log(u"P7e post-screen voice={!r} pos={!r}".format(renpy.music.get_playing("voice"), renpy.music.get_pos("voice")))

    # ---- ⑧ POS 消歧专项探针（voice-disambig · 2026-10-25）------------------
    # 一次性残片 `_voice_pos_probe.rpy` 存在时才执行（该残片自带
    # `_yyza_pos_probe_defined = True`）；残片跑完即删 ⇒ 正式运行与后续探针里
    # 这一段只是空转，零副作用。
    # ⚠️ 必须写 `call expression`：写成 `call _yyza_pos_probe_label` 在残片删除后
    #   会让 lint 报「call 到不存在的 label」。
    if getattr(renpy.store, "_yyza_pos_probe_defined", False):
        call expression "_yyza_pos_probe_label"

    $ _vmap_probe_log(u"P7 done")
    $ renpy.quit()

    return
