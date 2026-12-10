# ============================================================================
# _probe_d3_stair.rpy —— 通用「真机截图」探针（2026-10-25，通用化）
# ----------------------------------------------------------------------------
# 起源：d3 执手段立绘压画框取证；现通用化，可用于任何 `scene frame_*` 区段。
#
# 用法（三步）：
#   ① 建 flag：  echo x > tools/_d3_stair_probe.flag
#   ② 跑：       renpy.exe <ROOT>/YYZA run --warp "script/<文件>.rpy:<行号>"
#   ③ 取图：     tools/_d3_stair_probe_shots/<DS_PROBE_SHOT>
#
# env 开关：
#   DS_PROBE_TAGS   逗号分隔的 image tag 列表，**全部**上屏后才截图。默认 `spr_yugao`
#   DS_PROBE_SHOT   输出文件名。默认 `shot_d3_hand_left.png`
#   DS_PROBE_SETTLE 全部上屏后再等几个 tick（等 dissolve 收尾）。默认 2
#
# 机制：periodic 回调先写心跳（证明加载/回调活着），目标齐全即
#      `renpy.get_image_bounds(tag)` 逐 tag 记实测矩形 → `renpy.screenshot()` → `renpy.quit()`。
# ⚠️ 生产安全：无 flag ⇒ `_d3_stair_probe_armed=False` ⇒ 回调首行即返回，零副作用。
# ⚠️ 别自建 `label splashscreen`；本探针不依赖 splashscreen（走 warp）。
# ⚠️ 文件被 `.gitignore:63 YYZA/game/_*.rpy` 忽略 ⇒ 不进库。
# ============================================================================

# 临时暖色试色 transform（仅探针期用；不参与正式演出）
transform _ds_warm_tint:
    matrixcolor TintMatrix("#fff0e0")

# 临时：env 驱动的立绘站位（比对用，不参与正式演出）
transform _ds_pos:
    xalign _ds_xalign
    yalign 1.0

# 临时：方案 B 侧边条「居中落点」——左边条 0..555、右边条 1365..1920，
# 立绘宽 w 时居中 xalign＝(slot_x)/(1920-w)；w=491 时为 0.0224 / 0.978。
transform _ds_frame_left:
    xalign 0.0224
    yalign 1.0

transform _ds_frame_right:
    xalign 0.978
    yalign 1.0

# 临时：缩放到边条宽（555）后再居边条——双胞胎立绘实测宽 641／608 都**大于**边条 555，
# 不缩就只能溢出侧边条。marie 641→540（zoom .842）、kanae 608→540（zoom .888）。
transform _ds_fl_z:
    zoom 0.842
    xalign 0.0054
    yalign 1.0

# 临时：木更津缩身档——画布 w=760 > 边条 555，zoom 760->555 = 0.730263，
# 缩放后宽 555 恰好填满左边条（x=0..555），压中央槽 176px -> 0px。
transform _ds_kisa_z85:
    zoom 0.85
    xalign 0.0
    yalign 1.0

transform _ds_kisa_z:
    zoom 0.7302632
    xalign 0.0
    yalign 1.0

transform _ds_fr_z:
    zoom 0.888
    xalign 0.9946
    yalign 1.0

init python:

    import os as _ds_os

    _DS_PROBE_TOOLS = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools"
    _DS_PROBE_OUT = _ds_os.path.join(_DS_PROBE_TOOLS, "_d3_stair_probe_shots")
    _DS_PROBE_FLAG = _ds_os.path.join(_DS_PROBE_TOOLS, "_d3_stair_probe.flag")
    _DS_PROBE_LOG = _ds_os.path.join(_DS_PROBE_TOOLS, "_d3_stair_probe.log")

    def _ds_probe_log(msg):
        try:
            _ds_os.makedirs(_DS_PROBE_TOOLS, exist_ok=True)
            with open(_DS_PROBE_LOG, "a", encoding="utf-8") as f:
                f.write(msg + "\n")
        except Exception:
            pass

    _d3_stair_probe_armed = _ds_os.path.exists(_DS_PROBE_FLAG)
    _ds_xalign = float(_ds_os.environ.get("DS_YUGAO_XALIGN", "0.88"))
    _ds_tags = [t.strip() for t in
                _ds_os.environ.get("DS_PROBE_TAGS", "spr_yugao").split(",") if t.strip()]
    _ds_shot_name = _ds_os.environ.get("DS_PROBE_SHOT", "shot_d3_hand_left.png")
    try:
        _ds_settle = int(_ds_os.environ.get("DS_PROBE_SETTLE", "2"))
    except Exception:
        _ds_settle = 2

    if _d3_stair_probe_armed:
        try:
            _ds_os.makedirs(_DS_PROBE_OUT, exist_ok=True)
        except Exception:
            pass
        _ds_probe_log("INIT armed=True tags=%r shot=%r warp_ok" % (_ds_tags, _ds_shot_name))

    _d3_stair_ticks = 0
    _d3_stair_seen = 0
    _d3_stair_done = False

    def _d3_stair_shot_cb():
        global _d3_stair_ticks, _d3_stair_seen, _d3_stair_done
        if not _d3_stair_probe_armed or _d3_stair_done:
            return
        _d3_stair_ticks += 1
        if _d3_stair_ticks <= 3 or _d3_stair_ticks % 200 == 0:
            try:
                _ds_probe_log("TICK %d showing=%r" % (
                    _d3_stair_ticks, [renpy.showing(t) for t in _ds_tags]))
            except Exception as _e:
                _ds_probe_log("TICK %d ERR %r" % (_d3_stair_ticks, _e))
        try:
            missing = [t for t in _ds_tags if not renpy.showing(t)]
        except Exception:
            return
        if missing:
            return
        # 全部上屏 → 等 settle 个 tick 让 dissolve 收尾
        if _d3_stair_seen < _ds_settle:
            _d3_stair_seen += 1
            return
        _d3_stair_done = True
        for t in _ds_tags:
            try:
                _ds_probe_log("SPR_BOUNDS %s %r" % (t, renpy.get_image_bounds(t)))
            except Exception as _e:
                _ds_probe_log("SPR_BOUNDS_ERR %s %r" % (t, _e))
        try:
            _p = _ds_os.path.join(_DS_PROBE_OUT, _ds_shot_name)
            renpy.screenshot(_p)
            _ds_probe_log("SHOT_OK " + _p)
        except Exception as _e:
            _ds_probe_log("SHOT_FAIL {!r}".format(_e))
        renpy.quit()

    config.periodic_callbacks.append(_d3_stair_shot_cb)
