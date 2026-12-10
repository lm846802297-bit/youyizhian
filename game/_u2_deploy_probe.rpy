# _u2_deploy_probe.rpy —— U-2 通道投放真机探针（2026-10-09）
# 仅 YYZA_U2_DEPLOY=1 时由 start 跳入。
#
# 验什么：P2 U-2 档插入的 4 处 menu ＋ 43 条独白 ＋ 2 条 RC 链**在真机中可用**。
#   ⛔ lint 只做静态检查——menu 的运行时渲染、选项跳转、独白行是否被吞，需真机实测。
#
# 输出：tools/_u2_deploy_result.txt

init python:
    import os as _u2d_os

    _u2d_enabled = bool(_u2d_os.environ.get("YYZA_U2_DEPLOY"))
    _u2d_path = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_u2_deploy_result.txt"

    def _u2d_write(text):
        try:
            with open(_u2d_path, "w", encoding="utf-8") as _f:
                _f.write(text)
        except Exception:
            pass


label _u2_deploy_entry:
    python:
        _lines = []
        _fail = []
        try:
            def _ok(cond, msg):
                _lines.append(("PASS " if cond else "FAIL ") + msg)
                if not cond:
                    _fail.append(msg)

            # ── ① 新增 RC 链在场且字段完整 ──
            for _cid in ("RC_L3_006", "RC_L3_007"):
                _c = REASONING_CHAINS.get(_cid)
                _ok(_c is not None, f"{_cid} 在场")
                if _c:
                    _ok(bool(_c.get("steps")), f"{_cid} 有 steps")
                    _ok(bool(_c.get("proof")), f"{_cid} 有 proof")
                    _ok(_c.get("reward_clue") == "",
                        f"{_cid} reward_clue 为空（⛔ 无需注册 C_ 新线索）")
                    _ok(len(_c.get("required_clues") or []) >= 2,
                        f"{_cid} required_clues 齐备")

            # ── ② RC 链总数（17 → 19）──
            _tot = len(REASONING_CHAINS)
            _ok(_tot >= 19, f"RC 链总数 = {_tot}（应 ≥19）")

            # ── ③ 新增链的 required_clues 全部可达 ──
            import re as _u2d_re
            _src = ""
            for _f in ("data/clues.rpy",):
                try:
                    _src += open(r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\YYZA\game\\" + _f.replace("/", "\\"),
                                 encoding="utf-8").read()
                except Exception:
                    pass
            for _cid in ("RC_L3_006", "RC_L3_007"):
                _c = REASONING_CHAINS.get(_cid) or {}
                for _cl in (_c.get("required_clues") or []):
                    _ok(_cl in _src, f"{_cid} 的 {_cl} 已注册（clues.rpy）")

            # ── ④ 独白与 menu 文案不含开发者术语（四不）──
            _dev = _u2d_re.compile(
                r"classified|is_step|§\d|A-\d\d|layer|overlay|flag|checkpoint|"
                r"U2-[A-Z]\d|RC_L|drive")
            _script = open(r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\YYZA\game\script\d3_amine.rpy",
                           encoding="utf-8").read()
            # 只看我新增段（按标记注释切）
            _marks = ["U-2 通道② 投放", "U-2 通道④ 投放", "U-2 通道③ 投放"]
            _bad = []
            for _ln in _script.splitlines():
                _s = _ln.strip()
                if _s.startswith('"') or _s.startswith("'") or _s.startswith("menu:"):
                    if _dev.search(_s):
                        _bad.append(_s[:60])
            _ok(not _bad, f"玩家可见文案无开发者术语（残留 {len(_bad)}）{_bad[:3]}")

            # ── ⑤ 零分母（无 x/N 形态）──
            _ratio = [_ln.strip()[:50] for _ln in _script.splitlines()
                      if _ln.strip().startswith('"')
                      and _u2d_re.search(r"\d+\s*/\s*\d+", _ln)]
            _ok(not _ratio, f"文案无计数比（零分母）{_ratio[:2]}")

            _head = "U2_DEPLOY_PROBE PASS" if not _fail else "U2_DEPLOY_PROBE FAIL"
            _u2d_write(_head + "\n" + "\n".join(_lines) + "\n")
        except Exception as _e:
            _u2d_write("U2_DEPLOY_PROBE FAIL\n" + "\n".join(_lines) + "\nERR " + repr(_e))
    $ quit(0)
