# _drive_gap_probe.rpy —— drive 门控覆盖探针 v2（2026-10-09 修正）
# 仅 YYZA_DRIVE_GAP=1 时由 start 跳入。
#
# 🔴 v1 的严重错误（已修正）：
#   我按「drive=[] ⇒ 不可见」统计，得出「129 张真缺口」。
#   ⛔ 实际 `hs_visible`（hypothesis_system.rpy:335-341）的 drive 门槛**只对 AP- 卡生效**：
#       if str(sid).startswith("AP-"): ...drive 检查...
#       return True          ← U/P 卡永远走到这里
#   ⇒ U 卡 drive=[] **不影响可见性**（默认可见，除非 layer 门控或 status 含 ⛔）。
#
# 本版如实统计三件事：
#   ① 每族「实际可见」张数（用游戏自身 hs_visible）
#   ② 每族 drive 覆盖（有无 drive）
#   ③ ⛔ 真正不可见的卡及其原因（status ⛔ / layer 门控 / AP drive 未满足）
#
# 输出：tools/_drive_gap_result.txt

init python:
    import os as _dgp_os

    _dgp_enabled = bool(_dgp_os.environ.get("YYZA_DRIVE_GAP"))
    _dgp_path = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_drive_gap_result.txt"

    def _dgp_write(text):
        try:
            with open(_dgp_path, "w", encoding="utf-8") as _f:
                _f.write(text)
        except Exception:
            pass


label _drive_gap_entry:
    python:
        import collections as _dgp_c
        _lines = []
        try:
            _stat = _dgp_c.defaultdict(lambda: [0, 0, 0, 0])  # 总/可见/不可见/有drive
            _hidden_reason = _dgp_c.Counter()
            _ap_drive_blocked = []
            for _sid in sorted(SOLUTION_CARDS):
                _cd = SOLUTION_CARDS[_sid]
                _pre = _sid.split("-")[0]
                _dr = list(_cd.get("drive") or [])
                _st = str(_cd.get("status", ""))
                _ly = int(_cd.get("layer", 0) or 0)
                _vis = hs_visible(_sid)
                _stat[_pre][0] += 1
                if _vis:
                    _stat[_pre][1] += 1
                else:
                    _stat[_pre][2] += 1
                    if "⛔" in _st:
                        _hidden_reason["status⛔(不投放)"] += 1
                    elif "pending" in _st or "not_implemented" in _st:
                        _hidden_reason["status pending"] += 1
                    elif _ly > 0 and current_layer() < _ly:
                        _hidden_reason["layer 门控"] += 1
                    elif _sid.startswith("AP-") and _dr:
                        _hidden_reason["AP drive 未满足"] += 1
                        _ap_drive_blocked.append(_sid)
                    else:
                        _hidden_reason["其他"] += 1
                if _dr:
                    _stat[_pre][3] += 1

            _lines.append("前缀   总卡   可见   不可见   (有drive)")
            _tot = [0, 0, 0, 0]
            for _k in sorted(_stat, key=lambda x: -_stat[x][2]):
                _v = _stat[_k]
                for _i in range(4):
                    _tot[_i] += _v[_i]
                _lines.append(f"{_k:6s} {_v[0]:5d} {_v[1]:6d} {_v[2]:7d} {_v[3]:9d}")
            _lines.append(f"合计   {_tot[0]:5d} {_tot[1]:6d} {_tot[2]:7d} {_tot[3]:9d}")
            _lines.append("")
            _lines.append("不可见原因分布：")
            for _k, _v in _hidden_reason.most_common():
                _lines.append(f"   {_k:22s} {_v}")
            _lines.append("")
            _lines.append(f"AP 卡因 drive 未满足而隐藏 = {len(_ap_drive_blocked)} 张")
            _lines.append(f"   （探针环境未持有任何线索，故 AP 全隐属**预期**）")
            _dgp_write("\n".join(_lines) + "\n")
        except Exception as _e:
            _dgp_write("FAIL\n" + "\n".join(_lines) + "\nERR " + repr(_e))
    $ quit(0)
