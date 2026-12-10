# 探针：验证 SOLUTION_CARDS 加载 AP 系列（2026-10-09 EVA）
# 范式：$ 写 log（⛔别 print）→ quit(0)；warp 指本 label 后第一条语句行
label _probe_ap_cards:
    $ _r = []
    $ _r.append("total=%d" % len(SOLUTION_CARDS))
    $ _ap = sorted([k for k in SOLUTION_CARDS if k.startswith("AP-")])
    $ _r.append("ap_count=%d" % len(_ap))
    $ _r.append("ap_ids=" + ",".join(_ap))
    $ _empty = [k for k in _ap if not SOLUTION_CARDS[k].get("summary")]
    $ _r.append("empty_summary=%d" % len(_empty))
    $ _rb = [k for k in _ap if len(SOLUTION_CARDS[k].get("rebuttals") or []) == 0]
    $ _r.append("no_rebuttal=%d" % len(_rb))
    $ _nat = {}
    $ [ _nat.__setitem__(SOLUTION_CARDS[k].get("nature",""), _nat.get(SOLUTION_CARDS[k].get("nature",""),0)+1) for k in _ap ]
    $ _r.append("natures=" + " ｜ ".join("%s:%d" % (k,v) for k,v in sorted(_nat.items())))
    $ _r.append("status_sample=" + SOLUTION_CARDS["AP-A1"].get("status",""))
    $ _f = open(r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\_ap_probe.txt", "w", encoding="utf-8")
    $ _f.write("\n".join(_r))
    $ _f.close()
    $ quit(0)
