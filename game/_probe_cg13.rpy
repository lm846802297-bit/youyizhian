# ============================================================================
# _probe_cg13.rpy —— 13 张「真留黑」CG 的一轮真机几何复核（2026-10-27）
# ----------------------------------------------------------------------------
# 目的：把 check_sprite_frame_overlap 的**离线复刻口径**换成 Ren'Py 真机读数。
#      逐张 `renpy.show("frame_<id>")` → `renpy.get_image_bounds()` → 下一张，
#      一轮跑完 13 张，避免 13 次 warp。
#
# 用法（两步）：
#   ① 建 flag：  echo x > tools/_cg13_probe.flag
#   ② 跑：       renpy.exe <ROOT>/YYZA run
#   ③ 读数：     tools/_cg13_probe.log
#
# 期望（cg_frame 口径）：中央槽 555..1365（810 宽），CG 按高 1080 适配后
#      水平居中；fit_w<810 时两侧留缝并用 cg_gap_mask 填充。
#      ⇒ 期望 bounds = (555 + (810-fit_w)//2, 0, fit_w, 1080)
#
# ⚠️ 生产安全：无 flag ⇒ _cg13_armed=False ⇒ 回调首行即返回，零副作用。
# ⚠️ 文件被 `.gitignore:63 YYZA/game/_*.rpy` 忽略 ⇒ 不进库。
# ============================================================================

init python:
    import os as _c13_os

    _C13_TOOLS = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools"
    _C13_FLAG = _c13_os.path.join(_C13_TOOLS, "_cg13_probe.flag")
    _C13_IDS = _c13_os.path.join(_C13_TOOLS, "_cg13_ids.txt")
    _C13_LOG = _c13_os.path.join(_C13_TOOLS, "_cg13_probe.log")

    def _c13_log(msg):
        try:
            with open(_C13_LOG, "a", encoding="utf-8") as f:
                f.write(msg + "\n")
        except Exception:
            pass

    _cg13_armed = _c13_os.path.exists(_C13_FLAG)
    _cg13_ids = []
    if _cg13_armed:
        try:
            with open(_C13_IDS, encoding="utf-8") as f:
                _cg13_ids = [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
        except Exception as _e:
            _c13_log("INIT ERR ids %r" % (_e,))
        _c13_log("INIT armed=True n=%d" % len(_cg13_ids))

    _c13_i = 0
    _c13_wait = 0
    _c13_ticks = 0
    _c13_done = False

    def _cg13_cb():
        global _c13_i, _c13_wait, _c13_ticks, _c13_done
        if not _cg13_armed or _c13_done:
            return
        _c13_ticks += 1
        if _c13_ticks < 3:
            return                       # 等引擎把 splashscreen 让出来
        if _c13_i >= len(_cg13_ids):
            _c13_done = True
            _c13_log("DONE all=%d ticks=%d" % (len(_cg13_ids), _c13_ticks))
            renpy.quit()
            return
        cid = _cg13_ids[_c13_i]
        name = "frame_" + cid
        if _c13_wait == 0:
            try:
                renpy.scene()
                renpy.show(name)
                _c13_log("SHOW %d %s" % (_c13_i + 1, name))
            except Exception as _e:
                _c13_log("SHOW_ERR %s %r" % (name, _e))
                _c13_i += 1
                return
            _c13_wait = 1
            return
        _c13_wait += 1
        if _c13_wait < 3:
            return                       # 等 2 tick 让变换/矩阵生效
        try:
            b = renpy.get_image_bounds(name)
        except Exception as _e:
            b = "ERR %r" % (_e,)
        _c13_log("BOUNDS %s %r" % (cid, b))
        # 引擎口径的源图尺寸（用于核对离线表是否与引擎同源）
        try:
            _sz = None
            for _ext in (".jpg", ".png"):
                _p = "images/cg/" + cid + _ext
                if renpy.loadable(_p):
                    _sz = renpy.image_size(_p)
                    break
            _c13_log("SRCSIZE %s %r" % (cid, _sz))
        except Exception as _e:
            _c13_log("SRCSIZE_ERR %s %r" % (cid, _e))
        try:
            _c13_os.makedirs(_c13_os.path.join(_C13_TOOLS, "_cg13_shots"), exist_ok=True)
            renpy.screenshot(_c13_os.path.join(_C13_TOOLS, "_cg13_shots", cid + ".png"))
        except Exception as _e:
            _c13_log("SHOT_ERR %s %r" % (cid, _e))
        try:
            renpy.hide(name)
        except Exception:
            pass
        _c13_i += 1
        _c13_wait = 0

    config.periodic_callbacks.append(_cg13_cb)
