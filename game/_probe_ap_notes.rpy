# 探针：验证 AP 卡的 C.3b 追记表（2026-10-09 EVA）
label _probe_ap_notes:
    $ _r = []
    $ _n = AP_REVISITED_NOTES
    $ _r.append("追记条数=%d" % len(_n))
    $ _miss = [k for k in SOLUTION_CARDS if k.startswith("AP-") and k not in _n]
    $ _r.append("无追记的 AP 卡=%d %s" % (len(_miss), _miss))
    $ _r.append("样例 A1=%s" % _n.get("AP-A1", ""))
    $ _r.append("样例 F9=%s" % _n.get("AP-F9", ""))
    $ _r.append("样例 X1=%s" % _n.get("AP-X1", ""))
    $ _f = open(r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\_ap_notes.txt", "w", encoding="utf-8")
    $ _f.write("\n".join(_r))
    $ _f.close()
    $ quit(0)
