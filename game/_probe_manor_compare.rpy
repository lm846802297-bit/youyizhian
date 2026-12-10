# ============================================================================
# _probe_manor_compare.rpy —— 密室庄「找不同」screen 真机探针（2026-11-01）
# ----------------------------------------------------------------------------
# start_callbacks 版：在正常游戏上下文（start label 执行时）跑断言。
#   C3 前强制加载 style 系统（progressbar 缺失 = start_callbacks 时
#   screens.rpy 的 style 未初始化，强制 displayable 触发 style 链加载）。
#   用 `renpy.exe YYZA run --warp game/main.rpy:6` 触发 start。
#
# 断言：
#   C1 pick 返回有效（base/altered）
#   C2 两个图像名可被 Ren'Py 解析（renpy.displayable）
#   C3 show screen 不阻塞 + screen 已显示 + hide 正常
#
# env: YYZA_MANOR_COMPARE=1（未设 ⇒ 零副作用，探针不执行）
# ============================================================================
init python:
    import os as _mc_os

    _mc_armed = bool(_mc_os.environ.get("YYZA_MANOR_COMPARE"))
    _MC_LOG = _mc_os.path.join(config.basedir, "_manor_compare_result.txt")

    def _mc_log(msg):
        try:
            with open(_MC_LOG, "a", encoding="utf-8") as f:
                f.write(str(msg) + "\n")
        except Exception:
            pass

    def _mc_run_probe():
        """在正常游戏上下文执行断言。"""
        try:
            open(_MC_LOG, "w", encoding="utf-8").close()
        except Exception:
            pass
        _mc_log("=== MANOR COMPARE PROBE START ===")
        _p = 0
        _f = 0

        def _T(tag, cond, detail=""):
            nonlocal _p, _f
            if bool(cond):
                _p += 1
                _mc_log("[PASS] {} {}".format(tag, detail))
            else:
                _f += 1
                _mc_log("[FAIL] {} {}".format(tag, detail))

        # ---------- C0：强制加载 style 系统（progressbar 缺 = style 未初始化） ----------
        try:
            _t0 = renpy.displayable(Text("style-warmup"))
            _T("C0 style 系统可构建 Text", _t0 is not None, "")
        except Exception as _e:
            _T("C0 style 系统可构建 Text", False, "| %r" % (_e,))

        # ---------- C1：数据表与 pick ----------
        try:
            _anom = manor_compare_pick("manor_living", "manor_living_wk1")
            _T("C1a pick 返回非 None", _anom is not None, "")
            _T("C1b 含 base/altered", _anom is not None and "base" in _anom and "altered" in _anom,
               "| base=%s altered=%s" % (_anom.get("base") if _anom else "?", _anom.get("altered") if _anom else "?"))
        except Exception as _e:
            _T("C1 pick 异常", False, "| %r" % (_e,))
            _anom = None

        # ---------- C2：图像名可解析 ----------
        if _anom is not None:
            for _k in ("base", "altered"):
                _img = _anom.get(_k)
                try:
                    _d = renpy.displayable(_img)
                    _ok = _d is not None
                    _T("C2a %s 可解析" % _k, _ok, "| %s -> %r" % (_img, type(_d).__name__ if _ok else _d))
                except Exception as _e:
                    _T("C2a %s 可解析" % _k, False, "| %r" % (_e,))

            # ---------- C3：show/hide（同步检查注册，⛔ 不用 pause 防死锁） ----------
            try:
                renpy.show_screen("manor_compare_screen", anom=_anom)
                _shown = renpy.get_screen("manor_compare_screen") is not None
                _T("C3a screen 已显示（注册）", _shown, "")
                renpy.hide_screen("manor_compare_screen")
                _hidden = renpy.get_screen("manor_compare_screen") is None
                _T("C3b hide 后已移除", _hidden, "")
            except Exception as _e:
                _T("C3 screen show/hide 异常", False, "| %r" % (_e,))
        else:
            _T("C2/C3 跳过（anom None）", False, "")

        _mc_log("=== MANOR COMPARE PROBE END：PASS %d / FAIL %d ===" % (_p, _f))
        renpy.quit()

    if _mc_armed:
        config.start_callbacks.append(_mc_run_probe)
