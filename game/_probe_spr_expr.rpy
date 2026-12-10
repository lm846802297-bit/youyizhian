# ============================================================================
# _probe_spr_expr.rpy —— 立绘／表情差分「真机可见性」探针（2026-10-25 重建）
# ----------------------------------------------------------------------------
# 背景：2026-10-25 批（spr_yugao_21 挂点接线）只有 lint + 门禁两重凭据，
#       `tools/_probe_spr_expr.py` 与旧探针 .rpy 均已丢失（只剩 .txt/.log/.png 产物）
#       ⇒ 重建，把「登记齐全」升级为「玩家真看得见」。
#
# 判据（每张图一行，落 tools/_probe_spr_expr_result.txt）：
#   registered  图片名在 Ren'Py 图片注册表里（tuple key in renpy.display.image.images）
#   loadable    ImageReference 解析到真实文件且 renpy.loadable(路径) 为真（真读盘）
#   show        走**生产路径** spr_fit_alpha(name) → renpy.show 后 renpy.showing 为真
#   size/fig/bbox  四表齐备（_SPR_SIZE / _SPR_FIG / _SPR_BBOX；缺 fig 会回落画布对齐＝换表情跳大小）
#   path        解析到的实际文件路径（截图为证）
#
# 用法（⛔ 门控双通道：flag 文件为主，env 为辅——Windows launcher 子进程 env 不可靠）：
#   python tools/_probe_spr_expr.py                 # 默认全量扫 expr 目录
#   python tools/_probe_spr_expr.py --names a,b,c
#
# ⚠️ 生产安全：未启用（无 flag 且无 env）时**整段惰性**——不挂回调、不改 start、不写 persistent。
# ⚠️ 必须挂在全项目唯一的 `label splashscreen`（在 _voice_probe.rpy）内跳转：
#      ⛔ 挂 label start 下无效（不点「开始游戏」永不执行，2026-10-14 实证）
#      ⛔ 别自建 `label splashscreen`（重复 label ⇒ lint 报错）
# ============================================================================

init python:

    import os as _spr_os
    import time as _spr_time

    _SPR_PROBE_ROOT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）"
    _SPR_PROBE_TOOLS = _spr_os.path.join(_SPR_PROBE_ROOT, "tools")
    _SPR_PROBE_LOG = _spr_os.path.join(_SPR_PROBE_TOOLS, "_probe_spr_expr.log")
    _SPR_PROBE_RESULT = _spr_os.path.join(_SPR_PROBE_TOOLS, "_probe_spr_expr_result.txt")
    _SPR_PROBE_FLAG = _spr_os.path.join(_SPR_PROBE_TOOLS, "_probe_spr_expr.flag")

    def _spr_probe_log(msg):
        """追加日志（>40KB 时字节级裁尾）。失败静默。"""
        try:
            if _spr_os.path.getsize(_SPR_PROBE_LOG) > 40000:
                with open(_SPR_PROBE_LOG, "rb") as f:
                    f.seek(-30000, 2)
                    _tail = f.read()
                with open(_SPR_PROBE_LOG, "wb") as f:
                    f.write(_tail)
        except Exception:
            pass
        try:
            with open(_SPR_PROBE_LOG, "a", encoding="utf-8") as f:
                f.write("{} {}\n".format(_spr_time.strftime("%H:%M:%S"), msg))
        except Exception:
            pass

    _spr_probe_names = []

    if _spr_os.path.exists(_SPR_PROBE_FLAG):
        try:
            with open(_SPR_PROBE_FLAG, "r", encoding="utf-8") as _f:
                _spr_probe_names = [_ln.strip() for _ln in _f
                                    if _ln.strip() and not _ln.strip().startswith("#")]
        except Exception:
            pass

    if not _spr_probe_names:
        _spr_env = _spr_os.environ.get("YYZA_SPR_EXPR_PROBE", "")
        if _spr_env.strip():
            _spr_probe_names = [_s.strip() for _s in _spr_env.replace(";", ",").split(",")
                                if _s.strip()]

    _spr_expr_probe_armed = bool(_spr_probe_names)


label _spr_expr_probe_label:

    python:
        _spr_probe_log("====== SPR EXPR PROBE 启用 ====== {} 张".format(len(_spr_probe_names)))
        _spr_probe_lines = []

        for _n in _spr_probe_names:
            _reg = "?"
            _loadable = "?"
            _show = "?"
            _size = "?"
            _fig = "?"
            _bbox = "?"
            _path = "-"
            _key = tuple(_n.split())

            try:
                _reg = "True" if _key in renpy.display.image.images else "False"
            except Exception as _e:
                _reg = "ERR"

            try:
                _ref = renpy.display.image.ImageReference(_key)
                if _ref.find_target():
                    _target = _ref.target
                    _path = getattr(_target, "filename", None) or "-"
                    _loadable = "True" if (_path != "-" and renpy.loadable(_path)) else "False"
                else:
                    _loadable = "False"
            except Exception as _e:
                _loadable = "ERR"
                _spr_probe_log("loadable 失败 {} {!r}".format(_n, _e))

            try:
                _size = "ok" if _SPR_SIZE.get(_n) else "MISS"
            except Exception:
                _size = "ERR"
            try:
                _fig = "ok" if _SPR_FIG.get(_n) else "MISS"
            except Exception:
                _fig = "ERR"
            try:
                _bbox = "ok" if _SPR_BBOX.get(_n) else "MISS"
            except Exception:
                _bbox = "ERR"

            # 走生产路径：spr_fit_alpha() 是剧本里的标准写法（薄壳→spr_fit_alpha_bbox）
            try:
                renpy.show("_spr_probe", at_list=[sprite_center], what=spr_fit_alpha(_n))
                renpy.pause(0.05)
                _show = "ok" if renpy.showing("_spr_probe") else "NOT_SHOWING"
                try:
                    renpy.screenshot(_spr_os.path.join(
                        _SPR_PROBE_TOOLS, "_shot_spr_expr_{}.png".format(_n)))
                except Exception as _e:
                    _spr_probe_log("截图失败 {} {!r}".format(_n, _e))
                renpy.hide("_spr_probe")
            except Exception as _e:
                _show = "ERR"
                _spr_probe_log("show 失败 {} {!r}".format(_n, _e))

            _line = "{}|loadable={}|registered={}|show={}|size={}|fig={}|bbox={}|path={}".format(
                _n, _loadable, _reg, _show, _size, _fig, _bbox, _path)
            _spr_probe_lines.append(_line)
            _spr_probe_log("RES " + _line)

        try:
            with open(_SPR_PROBE_RESULT, "w", encoding="utf-8") as _f:
                _f.write("\n".join(_spr_probe_lines) + "\nDONE\n")
        except Exception as _e:
            _spr_probe_log("写结果失败 {!r}".format(_e))

        _spr_probe_log("====== SPR EXPR PROBE 结束 ======")
        renpy.quit()

    return
