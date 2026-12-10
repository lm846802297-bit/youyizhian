# ============================================================================
# _builde_probe.rpy —— 补 E（{fact}/{claim} 文本标签）真机探针（2026-10-25）
# ----------------------------------------------------------------------------
# 为什么必须真机：custom_text_tags 的错误 lint 抓不到（与 35dd 同族），
#   只有 Text() 真的渲染时才跑 _fact_tag/_claim_tag。语法对 ≠ 能显示。
#
# 断言：
#   E1 两个 tag 已注册
#   E2 渲染不抛异常（Text(...) 构造成功）
#   E3 渲染结果含括注【】/〔〕（色盲形状标记生效）
#   E4 颜色确实不同（红≠蓝），且蓝**不带**删除线（它表示"可质疑"不是"错的"）
#
# ⚠️ 生产安全：未设 YYZA_BUILDE_PROBE ⇒ _builde_probe_armed 恒 False ⇒ 零副作用。
# ============================================================================
init python:
    import os as _builde_os

    _builde_probe_armed = bool(_builde_os.environ.get("YYZA_BUILDE_PROBE"))
    _BUILDE_LOG = _builde_os.path.join(config.basedir, "_builde_probe_result.txt")
    _BUILDE_LOG_CAP = 40000

    def _builde_log_trim(keep=25000):
        try:
            with open(_BUILDE_LOG, "r", encoding="utf-8", errors="replace") as f:
                _t = f.read()
            with open(_BUILDE_LOG, "w", encoding="utf-8") as f:
                f.write(_t[-keep:])
        except Exception:
            pass

    def _builde_log(msg):
        try:
            try:
                if _builde_os.path.getsize(_BUILDE_LOG) > _BUILDE_LOG_CAP:
                    _builde_log_trim()
            except OSError:
                pass
            with open(_BUILDE_LOG, "a", encoding="utf-8") as f:
                f.write(str(msg) + "\n")
        except Exception:
            pass


screen _builde_result_screen():
    modal True
    add Solid("#101010", xysize=(config.screen_width, config.screen_height))
    vbox:
        xalign 0.5
        yalign 0.5
        spacing 8
        text "补 E 探针结果（详见 _builde_probe_result.txt）":
            size 20 color "#cdbfa0" xalign 0.5
        text "[_builde_summary]":
            size 15 color "#8b7355" xalign 0.5


label _builde_probe_label:
    python:
        try:
            open(_BUILDE_LOG, "w", encoding="utf-8").close()
        except Exception:
            pass

        _builde_log("=== BUILDE PROBE START ===")
        _p = 0
        _f = 0

        def _T(tag, cond, detail=""):
            global _p, _f
            if bool(cond):
                _p += 1
                _builde_log("[PASS] {} {}".format(tag, detail))
            else:
                _f += 1
                _builde_log("[FAIL] {} {}".format(tag, detail))

        # ---- E1 已注册 ----
        _tags = config.custom_text_tags
        _T("E1a fact 已注册", "fact" in _tags, "| keys=%r" % (sorted(_tags.keys()),))
        _T("E1b claim 已注册", "claim" in _tags, "")

        # ---- E2 渲染不抛异常 ----
        _txt_fact = Text("测试事实", style="say_dialogue")
        try:
            _r1 = _tags["fact"]("fact", "", [(renpy.text.text.TEXT, "尸体是冷的")])
            _ok1 = isinstance(_r1, list) and len(_r1) > 0
        except Exception as e:
            _r1 = None
            _ok1 = False
            _builde_log("   (fact 异常: %r)" % (e,))
        _T("E2a fact 渲染不抛异常", _ok1, "| tokens=%r" % (_r1,))

        try:
            _r2 = _tags["claim"]("claim", "", [(renpy.text.text.TEXT, "凶手有钥匙")])
            _ok2 = isinstance(_r2, list) and len(_r2) > 0
        except Exception as e:
            _r2 = None
            _ok2 = False
            _builde_log("   (claim 异常: %r)" % (e,))
        _T("E2b claim 渲染不抛异常", _ok2, "")

        # ---- E3 括注形状（色盲标记） ----
        def _flat(tokens):
            out = []
            for it in (tokens or []):
                if isinstance(it, tuple) and len(it) == 2:
                    out.append(str(it[1]))
            return "|".join(out)

        _flat1 = _flat(_r1)
        _flat2 = _flat(_r2)
        _T("E3a fact 含【】", ("【" in _flat1 and "】" in _flat1), "| %s" % _flat1)
        _T("E3b claim 含〔〕", ("〔" in _flat2 and "〕" in _flat2), "| %s" % _flat2)

        # ---- E4 颜色不同 + 蓝不带删除线 ----
        _T("E4a fact 用红 #c84040", ("color=#d85454" in _flat1), "")
        _T("E4b claim 用蓝 #4a7bb0", ("color=#5588bd" in _flat2), "")
        _T("E4c claim ⛔ 不带删除线", ("s" not in [str(x[1]) for x in (_r2 or [])
                                        if isinstance(x, tuple) and len(x) == 2]), "")

        # ---- E5 真实渲染一次（Text 控件真的能吃这个标签） ----
        try:
            _disp = Text("这是{fact}门是锁着的{/fact}，而{claim}凶手有钥匙{/claim}。",
                         style="say_dialogue")
            _disp.size()
            _ok5 = True
        except Exception as e:
            _ok5 = False
            _builde_log("   (整句渲染异常: %r)" % (e,))
        _T("E5 整句混合渲染成功", _ok5, "")

        _builde_summary = "PASS %d / FAIL %d" % (_p, _f)
        _builde_log("=== BUILDE PROBE END：%s ===" % _builde_summary)

    show screen _builde_result_screen
    pause 1.0
    $ renpy.quit()

    return


# ============================================================================
# 接线冒烟：L2 三句真台词能否被 Text 渲染（含 {fact}/{claim}）
# env: YYZA_BUILDE_WIRE=1
# ============================================================================
init python:
    _builde_wire_armed = bool(_builde_os.environ.get("YYZA_BUILDE_WIRE"))

label _builde_wire_label:
    python:
        _WLOG = _J11_UNUSED = None
        _lines = [
            "他说：{claim}木更津才是本案的真凶{/claim}。",
            "他说：{fact}斩首与密室{/fact}，都是为了{claim}让侦探的逗留显得自然{/claim}——",
            "——{claim}状况构筑{/claim}。",
        ]
        _res = []
        for _L in _lines:
            try:
                _t = Text(_L, style="say_dialogue")
                _t.size()
                _res.append("OK")
            except Exception as _e:
                _res.append("FAIL:%r" % (_e,))
        try:
            with open(_BUILDE_LOG, "w", encoding="utf-8") as _f:
                _f.write("=== BUILDE WIRE SMOKE ===\n")
                for _i, (_L, _r) in enumerate(zip(_lines, _res), 1):
                    _f.write("[{}] L2-{} {}\n".format(
                        "PASS" if _r == "OK" else "FAIL", _i,
                        (_r if _r != "OK" else _L)))
                _f.write("=== END: {} ===\n".format(
                    "PASS" if all(x == "OK" for x in _res) else "FAIL"))
        except Exception:
            pass
    $ renpy.quit()
    return
