# 探针：动态走查（第二层·发放可达性）—— 2026-10-09 EVA（v2：逻辑入 python 函数）
init python:
    def _walkthrough():
        r = []
        # ---------- A 段：勘验屏热点 ----------
        site_ids = sorted(INVESTIGATION_SITES.keys())
        r.append("勘验屏站点数=%d %s" % (len(site_ids), ",".join(site_ids)))
        ok, fail = [], []
        for ss in site_ids:
            site = INVESTIGATION_SITES.get(ss, {})
            for hs in site.get("hotspots", []):
                if hs.get("type") != "H":
                    continue
                cid = hs["clue_id"]
                before = has(cid)
                collect_investigation_clue(ss, hs["clue_id"], hs.get("title", ""), hs.get("text", ""))
                after = has(cid)
                if after and not before:
                    ok.append(cid)
                elif not after:
                    fail.append(cid)
        r.append("勘验屏热点收集成功(+%d)=%s" % (len(set(ok)), ",".join(sorted(set(ok)))))
        r.append("收集失败=%s" % (fail if fail else "无"))
        # ---------- B 段：剧本直发（AP 依赖的 7 Flag 中剧本直发者） ----------
        script_ok = []
        for cf in ["H01", "H08", "H09", "H11", "H15"]:
            before = has(cf)
            add_clue(cf)
            after = has(cf)
            if after and not before:
                script_ok.append(cf)
        r.append("剧本直发成功(+%d)=%s" % (len(script_ok), ",".join(script_ok)))
        # ---------- C 段：AP 卡可见性（全 7 Flag 到手后） ----------
        ap = sorted([k for k in SOLUTION_CARDS if k.startswith("AP-")])
        vis_after = [k for k in ap if hs_visible(k)]
        r.append("AP 卡可见 %d / %d（全部 Flag 已发）" % (len(vis_after), len(ap)))
        missing = [k for k in ap if not hs_visible(k)]
        if missing:
            r.append("仍不可见的 AP 卡=%s" % ",".join(missing))
        # ---------- D 段：U1 对照 ----------
        u1 = sorted([k for k in SOLUTION_CARDS if k.startswith("U1-")])
        u1v = [k for k in u1 if hs_visible(k)]
        r.append("对照 U1 可见 %d / %d（不受影响）" % (len(u1v), len(u1)))
        f = open(r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\_walkthrough.txt", "w", encoding="utf-8")
        f.write("\n".join(r))
        f.close()
        renpy.quit(0)

label _probe_walkthrough:
    $ _walkthrough()