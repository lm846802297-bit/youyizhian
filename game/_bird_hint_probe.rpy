# _bird_hint_probe.rpy —— 「再提交」引导显隐判据真机断言探针（2026-10-18 体验批）
# 一次性件（`_` 前缀＝gitignore）。跑法：renpy.exe YYZA run --warp _bird_hint_probe.rpy:<行号>

init python:
    import os as _hp_os
    _hp_log = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_bird_hint_probe.log"
    _hp_fails = []

    def _hp_eq(tag, got, want):
        ok = (got == want)
        # 35lm：append 日志带体量截断（OC-2 预算 50000 B）
        def _trim(_p, _cap=40000):
            try:
                if _hp_os.path.getsize(_p) > _cap:
                    _raw = open(_p, "rb").read()[-_cap // 2:]
                    open(_p, "wb").write(b"[truncated]\n" + _raw)
            except Exception:
                pass
        try:
            with open(_hp_log, "a", encoding="utf-8") as _f:
                _f.write("%s %s got=%r want=%r\n" % ("PASS" if ok else "FAIL", tag, got, want))
            _trim(_hp_log)
        except Exception:
            pass
        if not ok:
            _hp_fails.append(tag)


label _bird_hint_verify:
    python:
        with open(_hp_log, "w", encoding="utf-8") as _f:
            _f.write("=== 再提交引导显隐探针 ===\n")

    python:
        # 干净态
        hs_results.pop("C1-A5", None); hs_reveal_count.pop("C1-A5", None)
        hs_results.pop("C1-A1", None); hs_reveal_count.pop("C1-A1", None)

        # ── ① ch26：A5 可见反证 3 条，未提交 ⇒ hint False（未 rejected）──
        store.nohu_chapter = 25
        _hp_eq("ch26 A5 未提交 hint=False", _bird_more_hint("C1-A5"), False)

        # ── ② 提交一次（揭示 1/3）⇒ rejected 且 hint True ──
        store.nohu_clues = list(set(store.nohu_clues or []) | {"N08"})
        hs_submit_bird("C1-A5")
        _hp_eq("ch26 A5 首提后 state=rejected", (hs_results or {}).get("C1-A5"), "rejected")
        _hp_eq("ch26 A5 reveal=1 hint=True", _bird_more_hint("C1-A5"), True)

        # ── ③ 再提到显尽（reveal=3）⇒ hint False（终局态不多嘴）──
        hs_submit_bird("C1-A5"); hs_submit_bird("C1-A5")
        _hp_eq("ch26 A5 显尽 reveal=3", int(hs_reveal_count["C1-A5"]), 3)
        _hp_eq("ch26 A5 显尽 hint=False", _bird_more_hint("C1-A5"), False)

        # ── ④ ch15：A1 可见反证 2 条（L8866/L8874 揭示章 15 已到），reveal=1 ⇒ hint True ──
        store.nohu_chapter = 14
        store.nohu_clues = list(set(store.nohu_clues or []) | {"N10"})
        hs_results["C1-A1"] = "rejected"; hs_reveal_count["C1-A1"] = 1
        _hp_eq("ch15 A1 可见2条 reveal1 hint=True", _bird_more_hint("C1-A1"), True)
        # 未提交态（state 清掉）⇒ False（🔴 状态判据：探针残留 reveal 不许误 True）
        hs_results.pop("C1-A1", None)
        _hp_eq("ch15 A1 未提交 hint=False", _bird_more_hint("C1-A1"), False)

        hs_results.pop("C1-A5", None); hs_reveal_count.pop("C1-A5", None)
        hs_results.pop("C1-A1", None); hs_reveal_count.pop("C1-A1", None)
        with open(_hp_log, "a", encoding="utf-8") as _f:
            _f.write("HINTPROBE %s (fails=%d)\n" % ("PASS" if not _hp_fails else "FAIL", len(_hp_fails)))
        renpy.quit()
