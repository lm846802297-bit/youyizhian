# 探针：验证新增线索注册（2026-10-09 EVA）
label _probe_newclues:
    $ _r = []
    $ _r.append("H_total=%d" % len(CLUES_H))
    $ _r.append("R_total=%d" % len(CLUES_R))
    $ _r.append("H54=%s" % str(CLUES_H.get("H54", {}).get("title", "MISS")))
    $ _r.append("H55=%s" % str(CLUES_H.get("H55", {}).get("title", "MISS")))
    $ _r.append("H56=%s" % str(CLUES_H.get("H56", {}).get("title", "MISS")))
    $ _r.append("R29=%s" % str(CLUES_R.get("R29", {}).get("title", "MISS")))
    $ _r.append("R30=%s" % str(CLUES_R.get("R30", {}).get("title", "MISS")))
    $ _f = open(r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\_newclues.txt", "w", encoding="utf-8")
    $ _f.write("\n".join(_r))
    $ _f.close()
    $ quit(0)
