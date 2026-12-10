# ============================================================================
# _builde_shot.rpy —— 补 E 红蓝字真机截图取样（2026-10-25）
# ----------------------------------------------------------------------------
# 目的：把"看不看得清"从口头判断变成**可测量的像素**。
#   ① 真机渲染 L2 那三句（含 {fact}/{claim}）→ 截图
#   ② 样本取色：红字 / 蓝字 / 底色 / 正常字色
#   ③ 算 WCAG 相对亮度与对比度，输出到 _builde_shot_result.txt
#
# env: YYZA_BUILDE_SHOT=1
# ⚠️ 未设 env ⇒ 零副作用。
# ============================================================================
init python:
    import os as _bshot_os

    _builde_shot_armed = bool(_bshot_os.environ.get("YYZA_BUILDE_SHOT"))
    _BSHOT_LOG = _bshot_os.path.join(config.basedir, "_builde_shot_result.txt")
    _BSHOT_PNG = _bshot_os.path.join(config.basedir, "_builde_shot.png")

    # judged 35lm：探针/日志必须自带体量截断（OC-2 预算治理）。
    _BSHOT_LOG_CAP = 40000

    def _bshot_log_trim(keep=25000):
        try:
            with open(_BSHOT_LOG, "r", encoding="utf-8", errors="replace") as f:
                _t = f.read()
            with open(_BSHOT_LOG, "w", encoding="utf-8") as f:
                f.write(_t[-keep:])
        except Exception:
            pass

    def _bshot_log(msg):
        try:
            try:
                if bshot_os.path.getsize(_BSHOT_LOG) > _BSHOT_LOG_CAP:
                    _bshot_log_trim()
            except OSError:
                pass
            with open(_BSHOT_LOG, "a", encoding="utf-8") as f:
                f.write(str(msg) + "\n")
        except Exception:
            pass

    def _bshot_lum(rgb):
        """WCAG 相对亮度。"""
        def _c(v):
            v = v / 255.0
            return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        r, g, b = rgb
        return 0.2126 * _c(r) + 0.7152 * _c(g) + 0.0722 * _c(b)

    def _bshot_ratio(c1, c2):
        l1, l2 = _bshot_lum(c1), _bshot_lum(c2)
        hi, lo = max(l1, l2), min(l1, l2)
        return (hi + 0.05) / (lo + 0.05)


screen _bshot_preview():
    ## 复刻 say 文本框的底色与字色（与 screens.rpy 保持一致），仅用于取样。
    zorder 100
    frame:
        xalign 0.5
        yalign 1.0
        xsize 1400
        ysize 300
        background "#14100c"
        padding (40, 30, 40, 30)
        vbox:
            spacing 18
            text "他说：{claim}木更津才是本案的真凶{/claim}。":
                size 33 color "#ece7dd"
            text "他说：{fact}斩首与密室{/fact}，都是为了{claim}让侦探的逗留显得自然{/claim}——":
                size 33 color "#ece7dd"
            text "（对照：这一行是不带任何标签的正文）":
                size 33 color "#ece7dd"


label _builde_shot_label:
    python:
        try:
            open(_BSHOT_LOG, "w", encoding="utf-8").close()
        except Exception:
            pass
        _bshot_log("=== BUILDE SHOT START ===")
        _bshot_log("STEP reached-label ok")

    # ⚠️ 不能用 say 语句：splashscreen 里 say 会等玩家点击，无人值守必卡住。
    #    改为**直接摆一个复刻 say 框的屏**，把三句真台词画出来 → 截图。
    scene black
    show screen _bshot_preview
    pause 0.6

    python:
        _bshot_log("STEP before-screenshot")
        try:
            _b = renpy.screenshot_to_bytes((config.screen_width, config.screen_height))
            _bshot_log("STEP got-bytes %s" % (len(_b) if _b else 0))
            if _b:
                with open(_BSHOT_PNG, "wb") as _f:
                    _f.write(_b)
            _bshot_log("SHOT %s exists=%s" % (_BSHOT_PNG, _bshot_os.path.exists(_BSHOT_PNG)))
        except Exception as e:
            _bshot_log("SHOT FAIL %r" % (e,))
        _bshot_log("STEP after-screenshot")

    $ renpy.quit()
    return
