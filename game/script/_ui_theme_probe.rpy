# ============================================================================
# _ui_theme_probe.rpy —— game_menu 暗金主题预览探针 v3（2026-10-10 · 一次性）
# ----------------------------------------------------------------------------
# 目的：截取设置页（preferences）当前渲染，供「改造前/后」对比。
# v3 最终改法（前两版踩坑记录）：
#   v1 warp+label 里 renpy.run(ShowMenu) 不阻塞 → 界面没稳住 → 超时；
#   v2 overlay 驱动屏 timer ——主菜单场景 overlay timer 不触发（调试日志为证）；
#   v3 = config.start_label 直达 label + call screen 阻塞 + needs_redraw
#        截图回调（与 _cursor_probe 02:29 验证过的模式同源）。
# ⚠️ 生产安全：未设环境变量 YYZA_UI_PROBE 时整段惰性（0 副作用）。
# 用法：YYZA_UI_PROBE=1  YYZA_UI_OUT=<png 路径>  renpy.exe <YYZA> 正常启动；
#   驱动方轮询 tools\_ui_probe_result.txt 出现后杀进程。
# 验证完成后本文件（.rpy + .rpyc）应删除。
# ============================================================================

init python:
    import os

    if os.environ.get("YYZA_UI_PROBE"):

        renpy.config.start_label = "zz_ui_theme_probe"

        _UI_OUT = os.environ.get(
            "YYZA_UI_OUT",
            r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_shot_prefs.png",
        )
        _UI_RESULT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_ui_probe_result.txt"
        _ui_state = {"frames": 0, "done": False}

        def _ui_tick():
            """needs_redraw_callbacks：设置页出现后等 90 帧（动画落定）再截图。"""
            if _ui_state["done"]:
                return False
            _ui_state["frames"] += 1
            try:
                prefs = renpy.get_screen("preferences") or renpy.get_screen("menu")
            except Exception:
                prefs = None
            if prefs is None and _ui_state["frames"] < 1200:
                return False
            if prefs is None:
                try:
                    with open(_UI_RESULT, "w", encoding="utf-8") as f:
                        f.write("prefs_seen=False frames={}\n".format(_ui_state["frames"]))
                except Exception:
                    pass
                _ui_state["done"] = True
                return False
            if _ui_state["frames"] < 90:
                return False
            _ui_state["done"] = True
            lines = ["prefs_seen=True", "frames={}".format(_ui_state["frames"])]
            try:
                ok = renpy.screenshot(_UI_OUT)
                lines.append("screenshot ok={}".format(ok))
            except Exception as exc:
                lines.append("screenshot EXC {!r}".format(exc))
            try:
                with open(_UI_RESULT, "w", encoding="utf-8") as f:
                    f.write("\n".join(lines) + "\n")
            except Exception:
                pass
            return False

        renpy.config.needs_redraw_callbacks.append(_ui_tick)

label zz_ui_theme_probe:
    call screen preferences
    return
