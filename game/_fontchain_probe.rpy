# ============================================================================
# _fontchain_probe.rpy —— 渲染「走默认链、不写 font」的文字并截图（2026-11-04 v4）
# ----------------------------------------------------------------------------
# 用途：修复（systems/font_default_chain.rpy 把 default.font 设回中文 FontGroup）后，
#   取一段「不显式写 font、走默认链」的真实渲染，交像素指纹对比确认是汉字非豆腐块。
# v4 简化：只渲染单屏（旧 v3 双屏切换在 timer tick 里失效，两屏像素 diff=0 不可用）。
# 生产安全：无 flag/env 整段惰性。
# ============================================================================

init python:
    import os as _fcp_os, time as _fcp_time, traceback as _fcp_tb
    _FCP_ROOT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）"
    _FCP_TOOLS = _fcp_os.path.join(_FCP_ROOT, "tools")
    _FCP_STAGE = _fcp_os.path.join(_FCP_TOOLS, "_fontchain_stage.txt")
    _FCP_FLAG = _fcp_os.path.join(_FCP_TOOLS, "_fontchain.flag")
    _FCP_SHOT = _fcp_os.path.join(_FCP_TOOLS, "_fontchain_fixed.png")

    def _fcp_stage(mark):
        try:
            # 🔴 35lm：日志体量上限（append 前查，超 200 KB 即重建，⛔ 无上限产物）
            if _fcp_os.path.exists(_FCP_STAGE) and _fcp_os.path.getsize(_FCP_STAGE) > 200000:
                _fcp_os.remove(_FCP_STAGE)
            with open(_FCP_STAGE, "a", encoding="utf-8") as _sf:
                _sf.write("{} {}\n".format(_fcp_time.strftime("%H:%M:%S"), mark))
        except Exception:
            pass

    _fcp_armed = False
    if _fcp_os.path.exists(_FCP_FLAG):
        try:
            with open(_FCP_FLAG, "r", encoding="utf-8") as _f:
                _fcp_armed = bool(_f.read().strip())
        except Exception:
            pass
    if not _fcp_armed:
        _fcp_armed = bool(_fcp_os.environ.get("YYZA_FONTCHAIN_PROBE", "").strip())

    def _fcp_run():
        try:
            renpy.call_in_new_context("_fontchain_label")
        except BaseException as e:
            _fcp_stage("call EXC {!r}".format(e))
            try:
                renpy.quit(status=1)
            except Exception:
                pass

    if _fcp_armed:
        _fcp_stage("INIT armed=True")
        config.start_callbacks.append(_fcp_run)


# 对照屏：不写 font，走默认链（与手帐 D/E 视图写法一致）
screen _fontchain_scr():
    frame:
        xfill True yfill True
        background Solid("#141008")
        vbox:
            spacing 16
            xalign 0.5 yalign 0.5
            text "线索清单 第1章 归档记录" size 40 color "#f0e6c8"
            text "已掌握 未掌握 归档 筛选 排序 返回" size 40 color "#ffffff"
            text "地点：书房 走廊 密室 玄关 中庭" size 40 color "#d4a855"
            text "Aa Latin 中文混排 123" size 40 color "#ffffff"


screen _fontchain_driver():
    timer 1.0 repeat True action Function(_fcp_tick)


label _fontchain_label:

    python:
        _fcp_stage("label entered")
        if ("progressbar",) not in renpy.style.styles:
            _pb = renpy.style.get_or_create_style("progressbar")
            _pb.background = Solid("#2a2317")
            _pb.foreground = Solid(gui.accent_color)
            _fcp_stage("progressbar registered")
        _sdef = renpy.style.get_style("default")
        _fcp_stage("DIAG default.font type={}".format(type(_sdef.font).__name__))
        renpy.show_screen("_fontchain_scr", _tag="fc_scr")
        renpy.show_screen("_fontchain_driver", _tag="fc_drv")
        _fcp_stage("scr+drv shown")

    $ renpy.call_screen("_fontchain_driver")
    return


init python:
    _FCP_TICK = 0
    def _fcp_tick():
        global _FCP_TICK
        _FCP_TICK += 1
        step = _FCP_TICK - 1
        try:
            if step == 1:
                _fcp_stage("TICK1 截图")
                renpy.screenshot(_FCP_SHOT)
                _fcp_stage("TICK1 完成")
                try:
                    renpy.quit(status=0)
                except BaseException as _q:
                    _fcp_stage("quit {!r}".format(_q))
                return
            _fcp_stage("TICK step={}".format(step))
        except BaseException as e:
            _fcp_stage("TICK EXC {!r}".format(e))
            try:
                renpy.quit(status=1)
            except BaseException:
                pass
