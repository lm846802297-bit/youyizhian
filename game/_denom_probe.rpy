# _denom_probe.rpy —— 零分母探针（2026-10-09）
# 仅 YYZA_DENOM=1 时由 start 跳入。
# 验证：67 条 proof 经**游戏自身清洗函数**处理后，玩家可见字段是否残留 x/y 分母。
#   ⛔ 不用 Python 模拟——用**游戏里真正的清洗函数**，这才是玩家实际看到的。

init python:
    import os as _dn_os

    _dn_enabled = bool(_dn_os.environ.get("YYZA_DENOM"))
    _dn_path = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_denom_result.txt"

    def _dn_write(text):
        try:
            with open(_dn_path, "w", encoding="utf-8") as _f:
                _f.write(text)
        except Exception:
            pass


label _denom_entry:
    python:
        import re as _dn_re
        _lines = []
        _bad = []
        try:
            _ratio = _dn_re.compile(r"\d+\s*/\s*\d+")
            _n = 0
            for _sid, _pf in SOLUTION_PROOFS.items():
                _n += 1
                # conclusion（玩家可见）
                _c = solution_proof_player_conclusion(_pf)
                for _r in _ratio.findall(_c or ""):
                    _bad.append((_sid, "conclusion", _r, (_c or "")[:70]))
                # symbols 值（玩家可见）
                for _k, _v in (_pf.get("symbols") or {}).items():
                    _cv = solution_proof_player_text(_v)
                    for _r in _ratio.findall(_cv or ""):
                        _bad.append((_sid, "symbols." + str(_k), _r, (_cv or "")[:70]))
                # axioms / derivation（玩家可见）
                for _key in ("axioms", "derivation"):
                    for _v in (_pf.get(_key) or []):
                        _cv = solution_proof_player_text(_v)
                        for _r in _ratio.findall(_cv or ""):
                            _bad.append((_sid, _key, _r, (_cv or "")[:70]))
                # 🆕 steps（自然语言推理链 · 2026-10-09 新增）
                #   检查两项：① 零分母；② 开发标记残留（行号/编号/节号）
                _devpat = _dn_re.compile(
                    r"L\d{3,5}|F\d{1,2}\b|P-[A-G]\d|§|classified|is_step|A-\d")
                for _v in (_pf.get("steps") or []):
                    _cv = solution_proof_player_text(_v)
                    for _r in _ratio.findall(_cv or ""):
                        _bad.append((_sid, "steps", _r, (_cv or "")[:70]))
                    _dm = _devpat.search(_cv or "")
                    if _dm:
                        _bad.append((_sid, "steps.术语", _dm.group(0), (_cv or "")[:70]))

            _lines.append("扫描 proof 条目 = %d" % _n)
            _lines.append("玩家可见字段残留 x/y 分母 = %d 处" % len(_bad))
            for _x in _bad:
                _lines.append("  ⚠ %s [%s] 分母「%s」→ %s" % _x)
            if not _bad:
                _lines.append("  ✅ 零分母合规")
            _dn_write("\n".join(_lines) + "\n")
        except Exception as _e:
            _dn_write("FAIL\n" + "\n".join(_lines) + "\nERR " + repr(_e))
    $ quit(0)
