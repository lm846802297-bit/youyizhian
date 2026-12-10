# ============================================================================
# _fontdiag2_probe.rpy —— 定位 default.font 覆盖点（2026-11-04 v2 只读）
# ----------------------------------------------------------------------------
# 已证：init-2 时 gui.text_font 是 FontGroup；style default 在 init-1（更晚）；
#       force-compile 后 default.font 仍 DejaVuSans。
# 疑点：gui.text_font 定义在 gui namespace，style default 在 store；可能命名空间/父链问题。
# 本探针只读采样：store.gui.text_font、style default 父链、实际 font 解析值。
# 范式：start_callbacks + timer 驱动屏。生产安全：无 flag/env 整段惰性。
# ============================================================================

init python:
    import os as _fd2_os, time as _fd2_time, traceback as _fd2_tb
    _FD2_ROOT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）"
    _FD2_TOOLS = _fd2_os.path.join(_FD2_ROOT, "tools")
    _FD2_STAGE = _fd2_os.path.join(_FD2_TOOLS, "_fontdiag2_stage.txt")
    _FD2_FLAG = _fd2_os.path.join(_FD2_TOOLS, "_fontdiag2.flag")

    def _fd2_stage(mark):
        try:
            # 🔴 35lm：日志体量上限（append 前查，超 200 KB 即重建，⛔ 无上限产物）
            if _fd2_os.path.exists(_FD2_STAGE) and _fd2_os.path.getsize(_FD2_STAGE) > 200000:
                _fd2_os.remove(_FD2_STAGE)
            with open(_FD2_STAGE, "a", encoding="utf-8") as _sf:
                _sf.write("{} {}\n".format(_fd2_time.strftime("%H:%M:%S"), mark))
        except Exception:
            pass

    _fd2_armed = False
    if _fd2_os.path.exists(_FD2_FLAG):
        try:
            with open(_FD2_FLAG, "r", encoding="utf-8") as _f:
                _fd2_armed = bool(_f.read().strip())
        except Exception:
            pass
    if not _fd2_armed:
        _fd2_armed = bool(_fd2_os.environ.get("YYZA_FONTDIAG2_PROBE", "").strip())

    def _fd2_run():
        try:
            renpy.call_in_new_context("_fontdiag2_label")
        except BaseException as e:
            _fd2_stage("call EXC {!r}".format(e))
            try:
                renpy.quit(status=1)
            except Exception:
                pass

    if _fd2_armed:
        _fd2_stage("INIT armed=True")
        config.start_callbacks.append(_fd2_run)


screen _fontdiag2_driver():
    timer 1.0 repeat True action Function(_fd2_tick)


label _fontdiag2_label:

    python:
        _fd2_stage("label entered")
        try:
            # 1) store 命名空间下 gui.text_font 真实值
            _fd2_stage("1 store.gui.text_font type={}".format(type(gui.text_font).__name__))

            # 2) style default 父链
            _sdef = renpy.style.get_style("default")
            _fd2_stage("2 default.parents={}".format([p[0] for p in _sdef.parents] if hasattr(_sdef, "parents") else "NO_ATTR"))

            # 3) default.font（继承解析后）
            _fd2_stage("3 default.font type={} repr={:.80}".format(
                type(_sdef.font).__name__, repr(_sdef.font)))

            # 4) 是否有别的 style 定义把 default 覆盖 —— 直接列 default 的所有 index
            _fd2_stage("4 default index={} name={}".format(getattr(_sdef, "index", "?"), getattr(_sdef, "name", "?")))

            # 5) 逐个查谁定义了 font="DejaVuSans"：检查 gui_text / 各种 is default 的 style
            for _sn in ("gui_text", "input", "button_text", "say_dialog"):
                try:
                    _s = renpy.style.get_style(_sn)
                    _fd2_stage("5 style {} font repr={:.60} parents={}".format(
                        _sn, repr(_s.font),
                        [p[0] for p in _s.parents] if hasattr(_s, "parents") else "?"))
                except BaseException as _e:
                    _fd2_stage("5 style {} EXC {!r}".format(_sn, _e))

            # 6) 直接把 default.font 强制设为 gui.text_font，看渲染是否恢复
            _fd2_stage("6 强制 default.font = gui.text_font")
            _sdef.font = gui.text_font
            renpy.style.build_styles()
            _sdef2 = renpy.style.get_style("default")
            _fd2_stage("6 强制后 default.font type={} is_gui_text_font={}".format(
                type(_sdef2.font).__name__, _sdef2.font is gui.text_font))

        except BaseException as _e:
            _fd2_stage("DIAG EXC {!r}\n{}".format(_e, _fd2_tb.format_exc()))

        renpy.show_screen("_fontdiag2_driver", _tag="fd2_drv")
        _fd2_stage("drv shown")

    $ renpy.call_screen("_fontdiag2_driver")
    return


init python:
    _FD2_TICK = 0
    def _fd2_tick():
        global _FD2_TICK
        _FD2_TICK += 1
        if _FD2_TICK >= 2:
            try:
                renpy.quit(status=0)
            except BaseException:
                pass
