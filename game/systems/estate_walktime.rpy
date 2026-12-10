# ============================================================================
# systems/estate_walktime.rpy —— 苍鸦城步行时间表（2026-10-26）
# ----------------------------------------------------------------------------
# 由来：`报告_日本推理游戏逆向补遗_20261026.md` §12.5
#   西村京太郎「時刻表トリック」＝靠时刻表证明"某人物理上不可能在场"。
#   本作要做这个，必须先有「从 A 走到 B 要多久」这张表——此前认为"需主笔提供"，
#   实测后发现**可以纯由既有数据推导**：`data/estate_map.rpy` 已有
#     ① `ESTATE_PLACES` 的 x,y 相对坐标（0–1）
#     ② `ESTATE_EDGES` 的相邻关系（15 条边，含 2 条环）
#   ⇒ 用「沿边最短路 × 单位步行时长」即可得一阶估计，⛔ 不需要主笔另出设定。
#
# 🔴 定位（⛔ 别误用）：
#   · 本表是**推导值**，不是美术考据；实测应以美术平面图为准（`estate_map.rpy:30-31`
#     原话「出美术平面图时以图为准修订本表」）。
#   · ⛔ 本模块**不判对错**、⛔ 不产出 Flag、⛔ 不进层门。它只是"查得到的一个数"。
#   · ⛔ 玩家面不显示数字秒数（C3）。对外只给**档位**：
#       近（同层相邻）／几步路／要绕一段／隔着一整栋楼
#
# 物理假设（可调，⛔ 不是定论）：
#   · 同一条边（相邻房间）＝ 6 秒基础 + 按坐标距离加成
#   · 一格跨层（floor 不同）＝ 额外 +10 秒（楼梯）
#   · 人在疾行时 ÷2；搀扶/摸黑 ×2（留给剧情当参数）
# ============================================================================
init offset = -2

init python:
    import heapq as _ew_heap

    # ---- 可调参数（⛔ 改这里就等于改全表口径）----
    # 🔴 2026-10-26 二次标定：距离改用**真实像素**（见 _ew_px 注释），
    #   `EW_SCALE_PX` 单位随之变成 **秒/像素**。
    #   标定依据：相邻边像素中位数 ≈ 219 px，一条相邻边约 7~8 秒
    #   ⇒ 219 × 0.035 ≈ 7.7s，故取 0.035。
    EW_BASE_PER_EDGE = 2.0      # 每条边的基础耗时（秒）：开门/推门的那一下
    EW_SCALE_PX = 0.035         # 秒 / 像素（⛔ 不是"秒/相对坐标"）
    EW_STAIR_PENALTY = 8.0      # 每跨一层额外耗时（秒）

    def ew_id_of(name):
        """把地点 id 或玩家面地名统一成 id；未知返回 None。"""
        if name in ESTATE_PLACES:
            return name
        for _k, _v in ESTATE_PLACES.items():
            if _v.get("name") == name:
                return _k
        return None

    # ---- 地图映射（⛔ 与 tools/gen_estate_plan.py:58-66 必须逐字一致）----
    #   map_x(v) = clamp(v, 0.06, 0.94) * 1920
    #   map_y(v) = (0.14 + v * 0.74) * 1080
    # ⇒ x 方向 1.0 = 1690 px ；y 方向 1.0 = 799 px（**两向尺度差 2.1 倍**）
    EW_MAP_X_MIN, EW_MAP_X_MAX = 0.06, 0.94
    EW_MAP_Y_BASE, EW_MAP_Y_SPAN = 0.14, 0.74
    EW_CANVAS_W, EW_CANVAS_H = 1920, 1080

    def _ew_px(pid):
        """相对坐标 → 平面图像素坐标（各向异性）。

        🔴 2026-10-26：原版直接对 (x,y) 求欧氏距离，把两个方向当同一尺度，
           实测相邻边偏差最高 111%（hall-corridor 真值 129px，误算成 ≈273px）。
        """
        p = ESTATE_PLACES.get(pid, {})
        try:
            x = min(max(float(p.get("x", 0.0)), EW_MAP_X_MIN), EW_MAP_X_MAX)
            y = float(p.get("y", 0.0))
        except Exception:
            return 0.0, 0.0
        return (x * EW_CANVAS_W,
                (EW_MAP_Y_BASE + y * EW_MAP_Y_SPAN) * EW_CANVAS_H)

    # 🔴 2026-10-26 修：`floor` 是**字符串**（"1F"/"2F"/"B1"/"室外"），
    #   原写 int(...) 会抛异常被 except 吞掉 → 全部返回 0 → **跨层惩罚从未生效**。
    #   探针 W6 就是这么抓出来的（"跨层边=0"）。⇒ 改为映射表，非数字层给序号。
    _EW_FLOOR_RANK = {"B1": -1, "1F": 1, "2F": 2, "3F": 3, "室外": 0}

    def _ew_floor(pid):
        """楼层序号（越大越高）。⛔ 未知楼层返 None（不猜 0，免得与"室外"混淆）。"""
        f = str(ESTATE_PLACES.get(pid, {}).get("floor", "") or "").strip()
        if f in _EW_FLOOR_RANK:
            return _EW_FLOOR_RANK[f]
        return None

    def _ew_edge_seconds(a, b):
        """单条边的耗时：基础 + **像素**距离 × 秒/像素 + 跨层差×惩罚。"""
        ax, ay = _ew_px(a)
        bx, by = _ew_px(b)
        dist = ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5
        t = EW_BASE_PER_EDGE + dist * EW_SCALE_PX
        fa, fb = _ew_floor(a), _ew_floor(b)
        if fa is not None and fb is not None and fa != fb:
            t += EW_STAIR_PENALTY * abs(fa - fb)
        return t

    def ew_graph():
        """邻接表（双向）。"""
        g = {}
        for a, b in ESTATE_EDGES:
            g.setdefault(a, {})[b] = _ew_edge_seconds(a, b)
            g.setdefault(b, {})[a] = _ew_edge_seconds(b, a)
        return g

    def ew_walk_seconds(src, dst):
        """沿边最短路的步行耗时（秒，float）。不可达返回 None。

        ⛔ 未知地点返回 None（不猜、不默认 0）——调用方须自行处理"查不到"。
        """
        s, d = ew_id_of(src), ew_id_of(dst)
        if s is None or d is None:
            return None
        if s == d:
            return 0.0
        g = ew_graph()
        if s not in g:
            return None
        dist = {s: 0.0}
        pq = [(0.0, s)]
        seen = set()
        while pq:
            cur, u = _ew_heap.heappop(pq)
            if u in seen:
                continue
            seen.add(u)
            if u == d:
                return cur
            for v, w in g.get(u, {}).items():
                nd = cur + w
                if nd < dist.get(v, 1e18):
                    dist[v] = nd
                    _ew_heap.heappush(pq, (nd, v))
        return None

    def ew_band(seconds):
        """秒数 → 玩家面档位（⛔ 不给数字，C3）。

        档位是**定性**描述，⛔ 不是"A 比 B 快多少"的竞赛。
        """
        if seconds is None:
            return None
        # 🔴 2026-10-26 二次标定：原 15/30/60 是把距离当各向同性时定的；
        #   改正像素后全表 182 对最短路的四分位是
        #   p25=24.9 / 中位=51.9 / p75=69.2 / max=96.9（秒）
        #   ⇒ 按实际分布重切四档，让四档都有样本（旧值 60s 以上几乎空档）。
        if seconds <= 20:
            return "就在隔壁"      # 同层相邻，走两步
        if seconds <= 45:
            return "几步路"
        if seconds <= 70:
            return "要绕一段"
        return "隔着一整栋楼"

    def ew_can_arrive_in(src, dst, minutes, haste=1.0):
        """「这个时间够不够从 src 走到 dst」——⛔ 不判对错，只回答够不够。

        minutes: 可用分钟数
        haste:   1.0 常速 / 2.0 疾行（耗时÷2） / 0.5 摸黑搀扶（耗时×2）
        """
        sec = ew_walk_seconds(src, dst)
        if sec is None:
            return None
        try:
            h = float(haste)
            if h <= 0:
                h = 1.0
        except Exception:
            h = 1.0
        need = sec / h
        try:
            avail = float(minutes) * 60.0
        except Exception:
            return None
        return need <= avail

    def ew_table_dump():
        """全表导出（供探针/检查器核对，⛔ 不上玩家面）。"""
        out = []
        ids = sorted(ESTATE_PLACES.keys())
        for a in ids:
            for b in ids:
                if a == b:
                    continue
                sec = ew_walk_seconds(a, b)
                out.append((a, b, sec, ew_band(sec)))
        return out
