# ============================================================================
# _estate_walk_probe.rpy —— 步行时间表真机探针（2026-10-26）
# ----------------------------------------------------------------------------
# 断言：
#   W1 图连通：ESTATE_START 能到所有 ESTATE_PLACES（无孤岛）
#   W2 自反：a→a = 0；未知地点 = None（⛔ 不猜 0）
#   W3 对称：a→b ≈ b→a（差 < 0.01）
#   W4 三角不等式：a→c ≤ a→b + b→c（沿最短路必然成立）
#   W5 档位单调：秒数越大档位不越"近"
#   W6 跨层惩罚生效：跨层边 > 同层边（同坐标距离前提下难直接比，改为"至少 ≥ 基础")
#   W7 can_arrive_in 边界：刚够 / 差一点
#   W8 实测几张有意义的对照（hall→hellgate 应远、ito_room→arima_room 应近）
#
# env: YYZA_EW_PROBE=1
# ⚠️ 未设 env ⇒ 零副作用。
# ============================================================================
init python:
    import os as _ewp_os

    _ew_probe_armed = bool(_ewp_os.environ.get("YYZA_EW_PROBE"))
    _EWP_LOG = _ewp_os.path.join(config.basedir, "_estate_walk_result.txt")
    _EWP_CAP = 40000

    def _ewp_trim(keep=25000):
        try:
            with open(_EWP_LOG, "r", encoding="utf-8", errors="replace") as f:
                _t = f.read()
            with open(_EWP_LOG, "w", encoding="utf-8") as f:
                f.write(_t[-keep:])
        except Exception:
            pass

    def _ewp_log(msg):
        try:
            try:
                if _ewp_os.path.getsize(_EWP_LOG) > _EWP_CAP:
                    _ewp_trim()
            except OSError:
                pass
            with open(_EWP_LOG, "a", encoding="utf-8") as f:
                f.write(str(msg) + "\n")
        except Exception:
            pass


label _estate_walk_label:
    python:
        try:
            open(_EWP_LOG, "w", encoding="utf-8").close()
        except Exception:
            pass
        _ewp_log("=== ESTATE WALK PROBE START ===")
        _p = 0
        _f = 0

        def _T(tag, cond, detail=""):
            global _p, _f
            if bool(cond):
                _p += 1
                _ewp_log("[PASS] {} {}".format(tag, detail))
            else:
                _f += 1
                _ewp_log("[FAIL] {} {}".format(tag, detail))

        _ids = sorted(ESTATE_PLACES.keys())
        _ewp_log("地点数=%d 边数=%d" % (len(_ids), len(ESTATE_EDGES)))

        # ---- W1 连通 ----
        _unreach = [x for x in _ids if ew_walk_seconds(ESTATE_START, x) is None]
        _T("W1 从 ESTATE_START 可达全部地点", len(_unreach) == 0, "| unreachable=%r" % (_unreach,))

        # ---- W2 自反 / 未知 ----
        _T("W2a 自反=0", ew_walk_seconds("hall", "hall") == 0.0, "")
        _T("W2b 未知地点=None（⛔不猜0）",
           (ew_walk_seconds("hall", "不存在的房间") is None
            and ew_walk_seconds("不存在的房间", "hall") is None), "")

        # ---- W3 对称 ----
        _asym = []
        for a in _ids:
            for b in _ids:
                if a >= b:
                    continue
                x, y = ew_walk_seconds(a, b), ew_walk_seconds(b, a)
                if x is None or y is None:
                    continue
                if abs(x - y) > 0.01:
                    _asym.append((a, b, round(x, 2), round(y, 2)))
        _T("W3 对称（a→b ≈ b→a）", len(_asym) == 0, "| asym=%r" % (_asym[:3],))

        # ---- W4 三角不等式（对随机/全量抽样）----
        _vio = []
        for a in _ids:
            for b in _ids:
                ab = ew_walk_seconds(a, b)
                if ab is None:
                    continue
                for c in _ids:
                    bc, ac = ew_walk_seconds(b, c), ew_walk_seconds(a, c)
                    if bc is None or ac is None:
                        continue
                    if ac > ab + bc + 0.01:
                        _vio.append((a, b, c))
        _T("W4 三角不等式成立", len(_vio) == 0, "| violations=%d" % len(_vio))

        # ---- W5 档位单调 ----
        _order = ["就在隔壁", "几步路", "要绕一段", "隔着一整栋楼"]
        _mono_ok = True
        _prev = -1
        _samples = sorted([ew_walk_seconds("hall", x) for x in _ids
                           if ew_walk_seconds("hall", x) is not None])
        for _s in _samples:
            _k = _order.index(ew_band(_s))
            if _k < _prev:
                _mono_ok = False
                break
            _prev = _k
        _T("W5 档位随秒数单调", _mono_ok, "| samples=%r" % ([round(s,1) for s in _samples],))

        # ---- W6 跨层惩罚生效 ----
        _cross = [(a, b) for a, b in ESTATE_EDGES if _ew_floor(a) != _ew_floor(b)]
        _same = [(a, b) for a, b in ESTATE_EDGES if _ew_floor(a) == _ew_floor(b)]
        _ewp_log("跨层边=%d 同层边=%d" % (len(_cross), len(_same)))
        if _cross:
            _cw = min(_ew_edge_seconds(a, b) for a, b in _cross)
            _T("W6 跨层边含楼梯惩罚（≥基础+惩罚）",
               _cw >= EW_BASE_PER_EDGE + EW_STAIR_PENALTY - 0.01,
               "| min_cross=%.2f" % _cw)
        else:
            _T("W6 跨层边存在", False, "| 无跨层边（数据可疑）")

        # ---- W7 can_arrive_in 边界 ----
        _sec = ew_walk_seconds("hall", "hellgate")
        _enough = ew_can_arrive_in("hall", "hellgate", _sec / 60.0 + 0.05)
        _not_enough = ew_can_arrive_in("hall", "hellgate", max(0.0, _sec / 60.0 - 0.05))
        _T("W7a 时间刚够→True", _enough is True, "| need=%.1fs" % _sec)
        _T("W7b 时间差一点→False", _not_enough is False, "")
        _T("W7c 疾行×2 后更容易到达", ew_can_arrive_in("hall", "hellgate", _sec / 120.0 + 0.05, haste=2.0) is True, "")

        # ---- W8 语义对照（人工可读）----
        _near = ew_walk_seconds("ito_room", "arima_room")   # 有一条直达边
        _far = ew_walk_seconds("hall", "hellgate")          # 要绕 hall→chapel→ossuary→hellgate
        _T("W8a 相邻房(ito→arima) 应为最近档", ew_band(_near) == "就在隔壁",
           "| %.1fs → %s" % (_near, ew_band(_near)))
        _T("W8b hall→hellgate 应比相邻远", _far > _near * 2,
           "| %.1fs(%.0f) vs %.1fs(%.0f)" % (_far, _far, _near, _near))

        # ---- 抽样打印，供人读 ----
        _ewp_log("---- 抽样（hall 出发）----")
        for x in _ids:
            _s = ew_walk_seconds("hall", x)
            if _s is not None:
                _ewp_log("  hall → %-14s %6.1fs  %s" % (x, _s, ew_band(_s)))

        # ---- W9 四档在全表都应有样本（防"某一档永远是空的"）----
        from collections import Counter as _C
        _bands = _C(b for _a, _b2, _sec2, b in ew_table_dump() if b)
        _missing = [k for k in ("就在隔壁", "几步路", "要绕一段", "隔着一整栋楼") if k not in _bands]
        _T("W9 四档全表均有样本", len(_missing) == 0,
           "| dist=%r" % (dict(_bands),))

        # ---- W10 接入验证：走的远近应占不同格数 ----
        _sv_here = getattr(store, "estate_here", None)
        _sv_time = getattr(store, "estate_time", None)
        try:
            store.estate_here = "hall"
            _c_near = estate_walk_cost("chapel")     # 13.6s → 0 格
            _c_mid = estate_walk_cost("corridor")    # 14.5s → 0 格
            store.estate_here = "hall"
            _c_far = estate_walk_cost("lakeboat")    # 48.8s → 2 格
            store.estate_here = "hall"
            _c_unk = estate_walk_cost("不存在")       # 未知 → 保守 1
        finally:
            if _sv_here is not None:
                store.estate_here = _sv_here
            if _sv_time is not None:
                store.estate_time = _sv_time
        _T("W10a 近处（13.6s）不占时段", _c_near == 0, "| cost=%d" % _c_near)
        _T("W10b 远处（48.8s）占 2 格", _c_far == 2, "| cost=%d" % _c_far)
        _T("W10c 未知地点保守退回 1 格（⛔ 不退 0）", _c_unk == 1, "| cost=%d" % _c_unk)
        _T("W10d 远近确实不同（⛔ 不是一律 1 格）", (_c_near != _c_far), "")

        _ewp_log("=== END：PASS %d / FAIL %d ===" % (_p, _f))

    $ renpy.quit()
    return
