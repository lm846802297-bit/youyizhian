# 探针：验证 AP 卡在当前机制下的可见性（2026-10-09 EVA）
label _probe_ap_visible:
    $ _r = []
    $ _ap = sorted([k for k in SOLUTION_CARDS if k.startswith("AP-")])
    $ _vis = [k for k in _ap if hs_visible(k)]
    $ _r.append("ap_total=%d" % len(_ap))
    $ _r.append("ap_visible=%d" % len(_vis))
    $ _r.append("visible_ids=" + ",".join(_vis[:50]))
    $ _r.append("sample_card=" + str(SOLUTION_CARDS.get("AP-A1", {}).get("summary", ""))[:120])
    $ _r.append("sample_rebuttal=" + str((SOLUTION_CARDS.get("AP-A1", {}).get("rebuttals") or [""])[0])[:160])
    $ _u1 = sorted([k for k in SOLUTION_CARDS if k.startswith("U1-")])
    $ _u1v = [k for k in _u1 if hs_visible(k)]
    $ _r.append("u1_total=%d u1_visible=%d" % (len(_u1), len(_u1v)))
    $ _f = open(r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\_ap_vis.txt", "w", encoding="utf-8")
    $ _f.write("\n".join(_r))
    $ _f.close()
    $ quit(0)
