# 探针：验证 AP 卡的 drive 门槛（2026-10-09 EVA）
label _probe_ap_gate:
    $ _r = []
    # 当前（可能带 persistent）状态
    $ _ap = sorted([k for k in SOLUTION_CARDS if k.startswith("AP-")])
    $ _vis = [k for k in _ap if hs_visible(k)]
    $ _r.append("当前 AP 可见 %d / %d" % (len(_vis), len(_ap)))
    # drive 持有情况（逐卡）
    $ _rows = []
    $ _rows = ["%s drive=%s has=%s" % (k, SOLUTION_CARDS[k].get("drive"), [has(f) for f in (SOLUTION_CARDS[k].get("drive") or [])]) for k in _ap[:6]]
    $ _r.extend(_rows)
    # 对照：U1 卡（不受新门槛影响）
    $ _u1 = sorted([k for k in SOLUTION_CARDS if k.startswith("U1-")])
    $ _u1v = [k for k in _u1 if hs_visible(k)]
    $ _r.append("对照 U1 可见 %d / %d（应不受影响）" % (len(_u1v), len(_u1)))
    $ _f = open(r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\_ap_gate.txt", "w", encoding="utf-8")
    $ _f.write("\n".join(_r))
    $ _f.close()
    $ quit(0)
