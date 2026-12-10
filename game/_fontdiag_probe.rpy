# ============================================================================
# _fontdiag_probe.rpy —— 只读诊断：init 相位时序 + default.font 真实值（2026-11-04）
# ----------------------------------------------------------------------------
# 疑点：screens.rpy 的 style default（init -1）加了 font gui.text_font，
#       但 start_callbacks 期 default.font 仍读 DejaVuSans。
# 本探针在多个相位采样 gui.text_font 是否已定义、default.font 真实值，纯只读不改动。
# 范式：start_callbacks + timer 驱动屏。生产安全：无 flag/env 整段惰性。
# ============================================================================

init python:
    import os as _fd_os, time as _fd_time, traceback as _fd_tb
    _FD_ROOT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）"
    _FD_TOOLS = _fd_os.path.join(_FD_ROOT, "tools")
    _FD_STAGE = _fd_os.path.join(_FD_TOOLS, "_fontdiag_stage.txt")
    _FD_FLAG = _fd_os.path.join(_FD_TOOLS, "_fontdiag.flag")

    def _fd_stage(mark):
        try:
            # 🔴 35lm：日志体量上限（append 前查，超 200 KB 即重建，⛔ 无上限产物）
            if _fd_os.path.exists(_FD_STAGE) and _fd_os.path.getsize(_FD_STAGE) > 200000:
                _fd_os.remove(_FD_STAGE)
            with open(_FD_STAGE, "a", encoding="utf-8") as _sf:
                _sf.write("{} {}\n".format(_fd_time.strftime("%H:%M:%S"), mark))
        except Exception:
            pass

    # init -2 采样：gui.text_font 此时是否已定义（screens.rpy 的 style default 在 init -1）
    _fd_stage("PHASE init-2: gui有text_font? {}".format(hasattr(gui, "text_font")))
    try:
        _fd_stage("PHASE init-2: gui.text_font type={}".format(type(gui.text_font).__name__))
    except BaseException as _e:
        _fd_stage("PHASE init-2: 读 gui.text_font EXC {!r}".format(_e))

    _fd_armed = False
    if _fd_os.path.exists(_FD_FLAG):
        try:
            with open(_FD_FLAG, "r", encoding="utf-8") as _f:
                _fd_armed = bool(_f.read().strip())
        except Exception:
            pass
    if not _fd_armed:
        _fd_armed = bool(_fd_os.environ.get("YYZA_FONTDIAG_PROBE", "").strip())

    def _fd_run():
        try:
            renpy.call_in_new_context("_fontdiag_label")
        except BaseException as e:
            _fd_stage("call EXC {!r}".format(e))
            try:
                renpy.quit(status=1)
            except Exception:
                pass

    if _fd_armed:
        _fd_stage("INIT armed=True")
        config.start_callbacks.append(_fd_run)


screen _fontdiag_driver():
    timer 1.0 repeat True action Function(_fd_tick)


label _fontdiag_label:

    python:
        _fd_stage("label entered")
        try:
            _sdef = renpy.style.get_style("default")
            _fd_stage("DIAG default.font type={} repr={:.80}".format(
                type(_sdef.font).__name__, repr(_sdef.font)))
            _fd_stage("DIAG gui.text_font type={}".format(type(gui.text_font).__name__))
            _fd_stage("DIAG default.font is gui.text_font? {}".format(_sdef.font is gui.text_font))
            _fd_stage("DIAG defer_styles={}".format(getattr(renpy.config, "defer_styles", "?")))
        except BaseException as _e:
            _fd_stage("DIAG EXC {!r}\n{}".format(_e, _fd_tb.format_exc()))

        renpy.show_screen("_fontdiag_driver", _tag="fd_drv")
        _fd_stage("drv shown")

    $ renpy.call_screen("_fontdiag_driver")
    return


init python:
    _FD_TICK = 0
    def _fd_tick():
        global _FD_TICK
        _FD_TICK += 1
        if _FD_TICK >= 2:
            try:
                renpy.quit(status=0)
            except BaseException:
                pass
