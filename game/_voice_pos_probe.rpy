# -*- coding: utf-8 -*-
# ============================================================================
# _voice_pos_probe.rpy —— 位置消歧（POS）实测探针
# voice-disambig · 2026-10-25 · 一次性残片，跑完即删（.gitignore:63 `YYZA/game/_*.rpy`）
# ----------------------------------------------------------------------------
# 由 tools/gen_voice_map_by_pos.py 生成/进入：
#   ①  `--dump` 用它导出 tlid 表（env YYZA_POS_DUMP=1）
#   ②  任何人跑 `YYZA_VMAP_PROBE=1 renpy.exe YYZA` 都会执行下面的**全量运行期自审**
#
# 自审口径（不手抄、不猜）：
#   遍历引擎的 `script.translator.default_translates`（每条 say 一条，member=TranslateSay），
#   取 who=="makkato" 的节点；由节点自带 `filename/linenumber` 回剧本源码**向上**找
#   最近一条 `renpy.music.play("audio/voice/makkato/makkato_NNN.ogg", channel="voice")`
#   （遇到上一句台词就停＝该 say 没有作者绑定），得到「作者内联录音」；
#   再用节点自己的 who/what 调**真的** `_yyza_auto_voice(tlid)`，比对二者。
#   ⇒ match＝运行时解析到的录音与该行作者内联的**同一个文件**；mismatch＝串音。
# ============================================================================

init 900 python:
    _yyza_pos_probe_defined = True


label _yyza_pos_probe_label:

    python:
        import io as _pp_io
        import json as _pp_json
        import os as _pp_os
        import re as _pp_re

        _PP_ROOT = _YYZA_VMAP_ROOT
        _PP_GAME = _PP_ROOT + "\\YYZA\\game"
        _PP_PLAY = _pp_re.compile(
            r'renpy\.music\.play\(\s*"audio/voice/makkato/(makkato_[0-9A-Za-z_]+\.(?:ogg|wav))"'
            r'\s*,\s*channel="voice"')
        _PP_SAY = _pp_re.compile(r'^\s*(?:[A-Za-z_][A-Za-z0-9_]*\s+)?"')
        _pp_cache = {}

        def _pp_lines(fn):
            if fn not in _pp_cache:
                p = _pp_os.path.join(_PP_GAME, fn.replace("\\", "/").replace("game/", ""))
                try:
                    with _pp_io.open(p, encoding="utf-8") as _f:
                        _pp_cache[fn] = _f.read().splitlines()
                except Exception as _e:
                    _pp_cache[fn] = []
                    _vmap_probe_log(u"PS err read {} {!r}".format(fn, _e))
            return _pp_cache[fn]

        def _pp_inline_before(fn, say_line):
            """该 say 行上方最近的作者内联 play 的录音名；中间隔了上一句台词就返回 None。"""
            L = _pp_lines(fn)
            i = min(say_line - 2, len(L) - 1)
            while i >= 0 and (say_line - 1 - i) <= 60:
                s = L[i]
                m = _PP_PLAY.search(s)
                if m:
                    return m.group(1)
                t = s.strip()
                if t == u"" or t.startswith(u"#") or t.startswith(u"$"):
                    i -= 1
                    continue
                if _PP_SAY.match(s):
                    return None
                i -= 1
            return None

        # ---- ① tlid 表导出（仅 --dump 时做，供生成器连接「文件:行」）---------
        if _pp_os.environ.get("YYZA_POS_DUMP") == "1":
            _pp_out = []
            for _ident, _node in renpy.game.script.translator.default_translates.items():
                _pp_out.append({
                    "tlid": _ident,
                    "file": (getattr(_node, "filename", None) or ""),
                    "line": getattr(_node, "linenumber", 0),
                    "who": getattr(_node, "who", None),
                    "what": getattr(_node, "what", None),
                })
            _pp_path = _PP_ROOT + "\\tools\\_voice_tlid_dump.json"
            with _pp_io.open(_pp_path, "w", encoding="utf-8", newline="\n") as _f:
                _f.write(_pp_json.dumps(_pp_out, ensure_ascii=False, indent=0))
            _vmap_probe_log(u"PD0 dump tlids={} -> {}".format(len(_pp_out), _pp_path))

        # ---- ② 运行期全量自审 -----------------------------------------------
        _pp_nodes = renpy.game.script.translator.default_translates
        _pp_pos = getattr(renpy.store, "_YYZA_VOICE_POS_MAP", None)
        _pp_text = getattr(renpy.store, "_YYZA_VOICE_TEXT_MAP", None)
        _pp_av = getattr(renpy.store, "_yyza_auto_voice", None)
        _vmap_probe_log(u"PS0 pos_map={} text_map={} hook={}".format(
            (len(_pp_pos) if _pp_pos is not None else "UNDEF"),
            (len(_pp_text) if _pp_text is not None else "UNDEF"),
            ("callable" if _pp_av else "MISSING")))

        if _pp_pos is None or _pp_av is None:
            _vmap_probe_log(u"PS0 ABORT 位置表或钩子未定义")
        else:
            _pp_key = u"audio/voice/makkato/"
            _pp_stat = {u"match": 0, u"mismatch": 0, u"silent": 0, u"noinline": 0}
            _pp_bad = []
            _pp_nosay_plays = []
            _pp_pos_hits = []
            _pp_prev_who = getattr(renpy.store, "_last_say_who", None)
            _pp_prev_what = getattr(renpy.store, "_last_say_what", None)
            for _ident, _node in _pp_nodes.items():
                if getattr(_node, "who", None) != u"makkato":
                    continue
                _fn = getattr(_node, "filename", u"") or u""
                _ln = getattr(_node, "linenumber", 0) or 0
                _inline = _pp_inline_before(_fn, _ln)
                renpy.store._last_say_who = u"makkato"
                renpy.store._last_say_what = getattr(_node, "what", u"")
                _got = _pp_av(_ident)
                if _inline is None:
                    _pp_stat[u"noinline"] += 1
                    continue
                if _got is None:
                    _pp_stat[u"silent"] += 1
                    _pp_bad.append((u"silent", _ident, _fn, _ln, _inline, _got))
                elif _got == _pp_key + _inline:
                    _pp_stat[u"match"] += 1
                    if _ident in _pp_pos:
                        _pp_pos_hits.append((_ident, _fn, _ln, _inline, _got))
                else:
                    _pp_stat[u"mismatch"] += 1
                    _pp_bad.append((u"mismatch", _ident, _fn, _ln, _inline, _got))
            renpy.store._last_say_who = _pp_prev_who
            renpy.store._last_say_what = _pp_prev_what

            _vmap_probe_log(u"PS1 全量自审 match={} mismatch={} silent={} no_inline={}".format(
                _pp_stat[u"match"], _pp_stat[u"mismatch"], _pp_stat[u"silent"],
                _pp_stat[u"noinline"]))
            for _row in _pp_bad:
                _vmap_probe_log(u"PS1 %s tlid=%s %s:%s inline=%s got=%s" % _row)

            _vmap_probe_log(u"PS2 POS 生效点位 {} 处：".format(len(_pp_pos_hits)))
            for _ident, _fn, _ln, _inline, _got in _pp_pos_hits:
                _vmap_probe_log(u"PS2 ok {} {}:{} inline={} -> {}".format(
                    _ident, _fn, _ln, _inline, _got))

            # POS 表里的键必须都真的存在且被解析成同一个文件
            _pp_mapbad = []
            for _ident, _val in _pp_pos.items():
                _node = _pp_nodes.get(_ident)
                if _node is None:
                    _pp_mapbad.append((_ident, u"节点不存在"))
                    continue
                _fn = getattr(_node, "filename", u"") or u""
                _ln = getattr(_node, "linenumber", 0) or 0
                _inline = _pp_inline_before(_fn, _ln)
                if _inline is None or _pp_key + _inline != _val[0]:
                    _pp_mapbad.append((_ident, u"%s:%s inline=%s 表值=%s" % (_fn, _ln, _inline, _val[0])))
            _vmap_probe_log(u"PS3 POS 表逐条对账：{} 条，异常 {} 条".format(
                len(_pp_pos), len(_pp_mapbad)))
            for _ident, _why in _pp_mapbad:
                _vmap_probe_log(u"PS3 BAD {} {}".format(_ident, _why))

            # ---- ③ 串音对照：同一句台词，文本表会播什么、位置表播什么 ----------
            _pp_demo = [
                (u"ch3_secret_manor_debate_f763ca2e", u"怎么会"),
            ]
            for _ident, _label in _pp_demo:
                _node = _pp_nodes.get(_ident)
                if _node is None:
                    continue
                _what = getattr(_node, "what", u"")
                _k = _yyza_voice_norm(_what)
                _t = (_pp_text or {}).get(_k)
                renpy.store._last_say_who = u"makkato"
                renpy.store._last_say_what = _what
                _g = _pp_av(_ident)
                _vmap_probe_log(
                    u"PS4 {} 文本表={} 位置表={}（文本 key={!r}）".format(
                        _label, _pp_os.path.basename(_t) if _t else u"None",
                        _pp_os.path.basename(_g) if _g else u"None", _k))
            renpy.store._last_say_who = _pp_prev_who
            renpy.store._last_say_what = _pp_prev_what

    # ---- ④ 真播放读数 -----------------------------------------------------------
    #   把 config.auto_voice 临时钉成某个录音 ⇒ 引擎自己走 say→auto_voice→voice 通道
    #   播放（＝生产链路），say 收尾瞬间读 get_playing/get_pos。
    #   ⚠️ 三条实测教训（本探针逐步证伪得来）：
    #     ① 不能用 `renpy.pause` 取样：pause 期间 voice 通道已被引擎收掉
    #        （P7b post-pause voice=None），那是引擎行为，不是文件播不出；
    #     ② 只 `renpy.music.play` 不起作用：没有任何 say 挂着时 play 会被清除
    #        （实测 pre-say playing=<file> 而 say 期间逐帧 SM 全 None）；
    #     ③ 同一句台词重复用会**被引擎去重**（同一条 say 语句，auto_voice 不再重放）
    #        ⇒ 四段采样必须是四句**不同文本**，下面逐条写死。
    $ _pp_orig_av = config.auto_voice
    $ _vmap_probe_log(u"PS5 开始真播放采样（经 config.auto_voice 生产链路）")

    python:
        _pp_f238 = u"audio/voice/makkato/makkato_238.ogg"
        _pp_f557 = u"audio/voice/makkato/makkato_557.ogg"
        _pp_f544 = u"audio/voice/makkato/makkato_544.ogg"
        _pp_f223 = u"audio/voice/makkato/makkato_223.ogg"
        _vmap_probe_log(u"PS5 loadable 238={} 557={} 544={} 223={}".format(
            renpy.loadable(_pp_f238, directory="audio"),
            renpy.loadable(_pp_f557, directory="audio"),
            renpy.loadable(_pp_f544, directory="audio"),
            renpy.loadable(_pp_f223, directory="audio")))
        config.auto_voice = lambda tlid: _pp_f557
    _vmap_probe_ch "（探针甲557）"
    $ _vmap_probe_log(u"PS5 [238] manor.rpy:1166 voice={} pos={}".format(renpy.music.get_playing("voice"), renpy.music.get_pos("voice")))

    $ config.auto_voice = lambda tlid: _pp_f238
    _vmap_probe_ch "（探针乙238）"
    $ _vmap_probe_log(u"PS5 [557] l6:326 voice={} pos={}".format(renpy.music.get_playing("voice"), renpy.music.get_pos("voice")))

    $ config.auto_voice = lambda tlid: _pp_f544
    _vmap_probe_ch "（探针丙544）"
    $ _vmap_probe_log(u"PS5 [544] l6:271 voice={} pos={}".format(renpy.music.get_playing("voice"), renpy.music.get_pos("voice")))

    $ config.auto_voice = lambda tlid: _pp_f223
    _vmap_probe_ch "（探针丁223）"
    $ _vmap_probe_log(u"PS5 [223] 对照 voice={} pos={}".format(renpy.music.get_playing("voice"), renpy.music.get_pos("voice")))

    $ config.auto_voice = _pp_orig_av
    $ _vmap_probe_log(u"PS5 已恢复 config.auto_voice={!r}".format(config.auto_voice))
    $ renpy.music.stop(channel="voice")
    $ _vmap_probe_log(u"PS6 探针完成")

    return
