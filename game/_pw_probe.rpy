# ============================================================================
# _pw_probe.rpy —— 时限窗口（pressure_choice screen）真机探针（2026-11-01）
# ----------------------------------------------------------------------------
# 验证 #4 实装：
#   P1 超时返回捕获：call screen pressure_choice(seconds=2.0) → _return=="timeout"
#   P2 短窗口渲染稳定：seconds=0.5（立即进入变灰区）→ 仍返回 "timeout"、不崩溃
#   P6 press/stop 分支返回：auto 钩子（production 不传，零影响）→ "press"/"stop"
#   P3 窗口秒数收缩（纯逻辑）：asked=0→12 / 1→8 / 2→4 / 3→4（下限钳制）
#   P4 表结构：base/min/options 恰 2 项（press/stop）；无倒计时数字显示（C4）
#   P5 源码级 C4：pressure_windows.rpy 不得把 _pw_left 当作 text 显示
#
# env: YYZA_PW_PROBE=1
# 用法：set YYZA_PW_PROBE=1 && renpy.exe <ROOT>/YYZA run --warp _pw_probe.rpy:<行号>
# 日志：YYZA/_pw_probe_result.txt（config.basedir）
# ⚠️ 无 env ⇒ 探针 label 不执行（脚本层门控）。
# ⚠️ 文件被 .gitignore:63 YYZA/game/_*.rpy 忽略 ⇒ 不进库。
# ============================================================================
init python:
    import os as _pw_os

    _PW_LOG = _pw_os.path.join(config.basedir, "_pw_probe_result.txt")

    def _pw_log(msg):
        try:
            # 🔴 35lm：日志体量上限（append 前查，超 200 KB 即重建，⛔ 无上限产物）
            if _pw_os.path.exists(_PW_LOG) and _pw_os.path.getsize(_PW_LOG) > 200000:
                _pw_os.remove(_PW_LOG)
            with open(_PW_LOG, "a", encoding="utf-8") as f:
                f.write(str(msg) + "\n")
        except Exception:
            pass


label _pw_probe_verify:
    python:
        try:
            open(_PW_LOG, "w", encoding="utf-8").close()
        except Exception:
            pass
        _pw_log("=== PW PROBE START ===")
        _fails = []

        def _pw_eq(tag, got, want, detail=""):
            ok = (got == want)
            _pw_log("%s %s got=%r want=%r%s" % (
                "PASS" if ok else "FAIL", tag, got, want,
                (" | " + str(detail)) if detail else ""))
            if not ok:
                _fails.append(tag)

        def _pw_true(tag, cond, detail=""):
            _pw_eq(tag, bool(cond), True, detail)

        # ── P3 秒数收缩（纯逻辑）──
        _cfg = PRESSURE_WINDOWS["hisae_d3_question"]
        store.pw_asked = {}
        _pw_true("P3a asked=0→12", abs(pw_seconds("hisae_d3_question") - 12.0) < 1e-6,
                 "got=%r" % pw_seconds("hisae_d3_question"))
        pw_count("hisae_d3_question")
        _pw_true("P3b asked=1→8", abs(pw_seconds("hisae_d3_question") - 8.0) < 1e-6,
                 "got=%r" % pw_seconds("hisae_d3_question"))
        pw_count("hisae_d3_question")
        _pw_true("P3c asked=2→4", abs(pw_seconds("hisae_d3_question") - 4.0) < 1e-6,
                 "got=%r" % pw_seconds("hisae_d3_question"))
        pw_count("hisae_d3_question")
        _pw_true("P3d asked=3 钳制下限→4", abs(pw_seconds("hisae_d3_question") - 4.0) < 1e-6,
                 "got=%r" % pw_seconds("hisae_d3_question"))
        store.pw_asked = {}

        # ── P4 表结构 ──
        _pw_true("P4a base=12", abs(_cfg["base"] - 12.0) < 1e-6, "got=%r" % _cfg["base"])
        _pw_true("P4b min=4", abs(_cfg["min"] - 4.0) < 1e-6, "got=%r" % _cfg["min"])
        _opts = [o["id"] for o in _cfg["options"]]
        _pw_true("P4c options=press/stop", _opts == ["press", "stop"], "got=%r" % _opts)

        # ── P5 源码级 C4：不显示 _pw_left 数字 ──
        try:
            _src = open(_pw_os.path.join(config.basedir, "game", "systems",
                                          "pressure_windows.rpy"),
                        encoding="utf-8").read()
        except Exception as _e:
            _src = ""
            _pw_log("P5 读源 FAIL %r" % (_e,))
        _pw_true("P5a 无 text 显示 _pw_left",
                 ('text _pw_left' not in _src and '[_pw_left]' not in _src), "")
        _pw_true("P5b 有 sensitive 变灰表达式", "sensitive (_pw_left > 2)" in _src, "")
        _pw_true("P5c 有超时兜底 Return(timeout)", 'Return("timeout")' in _src, "")

    # ── P6 press/stop 分支返回（auto 钩子；production 不传 auto ⇒ 零影响）──
    $ _pw_log("P6a auto=press …")
    $ _pw_rp = renpy.call_screen("pressure_choice", key="hisae_d3_question", seconds=12.0, auto="press")
    python:
        _pw_eq("P6a press 返回==press", _pw_rp, "press", "got=%r" % _pw_rp)
    $ _pw_log("P6b auto=stop …")
    $ _pw_rs = renpy.call_screen("pressure_choice", key="hisae_d3_question", seconds=12.0, auto="stop")
    python:
        _pw_eq("P6b stop 返回==stop", _pw_rs, "stop", "got=%r" % _pw_rs)

    # ── P1 真机：call screen 超时返回捕获（seconds=2.0，快速触发）──
    $ _pw_log("P1 call_screen seconds=2.0（等超时）…")
    $ _pw_r1 = renpy.call_screen("pressure_choice", key="hisae_d3_question", seconds=2.0)
    python:
        _pw_eq("P1 超时返回==timeout", _pw_r1, "timeout", "got=%r" % _pw_r1)

    # ── P2 真机：短窗口渲染稳定（seconds=0.5，立即变灰区）──
    $ _pw_log("P2 call_screen seconds=0.5（短窗口）…")
    $ _pw_r2 = renpy.call_screen("pressure_choice", key="hisae_d3_question", seconds=0.5)
    python:
        _pw_eq("P2 短窗口仍返回 timeout", _pw_r2, "timeout", "got=%r" % _pw_r2)

    # ── 汇总 ──
    python:
        _pw_log("=== PW PROBE END：%s（fails=%d）===" % (
            "PASS" if not _fails else "FAIL", len(_fails)))
        if _fails:
            _pw_log("failed: " + ", ".join(_fails))
    $ renpy.quit()
    return
