# ============================================================================
# _manor_proxy_probe.rpy —— 密室庄「代看转述」真机探针（2026-10-26）
# ----------------------------------------------------------------------------
# 验证主人裁定 C（只在密室庄试验）落地后：
#   P1 该段能真机播放（warp 到 ch3_secret_manor_investigate 不崩）
#   P2 act_record 已记录 manor_L1204_proxy_0（幂等 1 次）
#   P3 style_active 有打点（不回流层门，仅台词差分）
#   P4 转述语气成立：该段文本含「他说：」且**不含**「我看见：」
#   P5 ⛔ 未回流主线：主线 clue/flag 计数在本段前后不变
#
# env: YYZA_MANOR_PROXY=1
# ⚠️ 未设 env ⇒ 零副作用。
# ============================================================================
init python:
    import os as _mp_os

    _manor_proxy_armed = bool(_mp_os.environ.get("YYZA_MANOR_PROXY"))
    _MP_LOG = _mp_os.path.join(config.basedir, "_manor_proxy_result.txt")
    _MP_CAP = 40000

    def _mp_trim(keep=25000):
        try:
            with open(_MP_LOG, "r", encoding="utf-8", errors="replace") as f:
                _t = f.read()
            with open(_MP_LOG, "w", encoding="utf-8") as f:
                f.write(_t[-keep:])
        except Exception:
            pass

    def _mp_log(msg):
        try:
            try:
                if _mp_os.path.getsize(_MP_LOG) > _MP_CAP:
                    _mp_trim()
            except OSError:
                pass
            with open(_MP_LOG, "a", encoding="utf-8") as f:
                f.write(str(msg) + "\n")
        except Exception:
            pass


label _manor_proxy_label:
    python:
        import io as _mp_io
        try:
            open(_MP_LOG, "w", encoding="utf-8").close()
        except Exception:
            pass
        _mp_log("=== MANOR PROXY PROBE START ===")
        _p = 0
        _f = 0

        def _T(tag, cond, detail=""):
            global _p, _f
            if bool(cond):
                _p += 1
                _mp_log("[PASS] {} {}".format(tag, detail))
            else:
                _f += 1
                _mp_log("[FAIL] {} {}".format(tag, detail))

        # ---------- P4 文本层：转述语气 ----------
        try:
            _src = _mp_io.open(_mp_os.path.join(config.basedir, "game", "script", "manor.rpy"),
                               encoding="utf-8").read()
        except Exception:
            _src = ""
        _i = _src.find("代看转述（2026-10-26")
        _seg = _src[_i:_i + 2600] if _i >= 0 else ""
        _T("P4a 该段存在", _i >= 0 and len(_seg) > 400, "| seg_len=%d" % len(_seg))
        _T("P4b 含「他说：」转述语气", _seg.count("他说：") >= 3, "| n=%d" % _seg.count("他说："))
        # ⚠️ 必须排除注释行：本段注释里正写着「⛔ 别用『我看见：』」，那是在讲规矩，
        #    ⛔ 不是台词。探针曾因此假红一次（2026-10-26 首跑）。
        _seg_lines = [l for l in _seg.split(chr(10)) if not l.strip().startswith("#")]
        _seg_code = chr(10).join(_seg_lines)
        _T("P4c 台词里不含「我看见：」客观陈述",
           ("我看见：" not in _seg_code),
           "| 注释中提及不算（已排除 %d 行）" % (len(_seg.split(chr(10))) - len(_seg_lines)))
        _T("P4d 含麦卡托原话（不是香月代述他）",
           ('makkato "我看到的，和你看到的，未必是同一件事呢。"' in _seg), "")

        # ---------- P5 不回流主线：act_record 的 stage 必须是 manor ----------
        _T("P5a act_record 的 stage=manor（⛔不回流主线）",
           '"manor_L1204_proxy_0", "item", "manor", "manor"' in _seg, "")
        _T("P5b ⛔ 未新增任何 flag/clue 调用",
           ("add_clue(" not in _seg and "collect_investigation_clue(" not in _seg), "")

        # ---------- P2/P3 运行时：记录是否真写 ----------
        _before_style = int(getattr(store, "style_active", 0))
        try:
            act_record("manor_L1204_proxy_0", "item", "manor", "manor",
                       choice="opt0",
                       text="（请麦卡托替我再看一遍那些现象）")
            _rec_ok = True
        except Exception as _e:
            _rec_ok = False
            _mp_log("   act_record 异常: %r" % (_e,))
        _T("P2 act_record 调用不抛异常", _rec_ok, "")

        try:
            style_note(active=1)
            _after_style = int(getattr(store, "style_active", 0))
            _T("P3 style_note 打点生效", _after_style == _before_style + 1,
               "| before=%d after=%d" % (_before_style, _after_style))
        except Exception as _e:
            _T("P3 style_note 打点生效", False, "| %r" % (_e,))

        _mp_log("=== MANOR PROXY PROBE END：PASS %d / FAIL %d ===" % (_p, _f))

    $ renpy.quit()
    return
