# ============================================================================
# data/nohu_places.rpy —— 《鸦》DLC（野户村）· 地点表与道路表
# ----------------------------------------------------------------------------
# 出处：docs/02_系统设计/鸦DLC_野户村篇_探索玩法设计方案_20261012.md §五·5.1
# 原作：脚本/原作/鸦_麻耶雄嵩.md（引用行号均回该文件核过）
#
# ⛔ 本表只放**地点与道路**两个静态事实，不放剧情、不放状态。
# ⛔ 玩家面用词守四不：不点破结构、不出现机制词、不给计数、不出戏。
#    ⇒ 本表 name/desc 一律现象层措辞（判据：check_my_text_style.py MODERN 词表）。
# 🔴 命名空间隔离（判据 35gs/check_id_collision）：DLC 一律 `nohu_` 前缀，
#    ⛔ 不碰主线的 H/R/U/W 编号空间与 `d1_`–`d8_` / `n3_` label 空间。
# ============================================================================
init offset = -1


init python:
    # ------------------------------------------------------------------
    # 地点表
    #   name  玩家面地名（现象层，⛔ 不含「遗址／现场／案发地」这类判定词）
    #   bg    底图名（占位别名，真图落盘后同名自动接管，见 images.rpy）
    #   x/y   地图屏上的节点坐标（0–1，相对底图）
    #   desc  地图屏脚注（只写看见什么，⛔ 不写「去这里查」）
    #   act   最早可见的一幕（1–4）；不到那一幕**不在地图上占位**（⛔ 无灰格子）
    # ------------------------------------------------------------------
    NOHU_PLACES = {
        "road_end": {
            "name": "下到村子的地方",
            "bg": "bg_nohu_road_end",
            "x": 0.11, "y": 0.70, "act": 1,
            "desc": "坡上长满灌木，连一条小径都看不出来。",
        },
        "village_in": {
            "name": "村口",
            "bg": "bg_nohu_village_in",
            "x": 0.26, "y": 0.60, "act": 1,
            "desc": "稻草屋顶挨着稻草屋顶。田里的水亮得刺眼。",
        },
        "heron_pond": {
            "name": "鹭之池",
            "bg": "bg_nohu_heron_pond",
            "x": 0.15, "y": 0.50, "act": 1,
            "desc": "水很静。岸边的草被踩倒过一片。",
        },
        "river": {
            "name": "镜川",
            "bg": "bg_nohu_river",
            "x": 0.52, "y": 0.82, "act": 1,
            "desc": "水浅，河底的石头被磨得发白。",
        },
        "senbon": {
            "name": "千本家",
            "bg": "bg_nohu_senbon",
            "x": 0.34, "y": 0.56, "act": 2,
            "desc": "瓦片屋顶。门面比别处的稻草屋顶气派。",
        },
        "backyard": {
            "name": "后院",
            "bg": "bg_nohu_backyard",
            "x": 0.40, "y": 0.63, "act": 2,
            "desc": "一棵柿子树。树后斜对面就是仓库。",
        },
        "storehouse": {
            "name": "仓库",
            "bg": "bg_nohu_storehouse",
            "x": 0.46, "y": 0.71, "act": 2,
            "lock_key": "nohu_storehouse_locked",
            "desc": "土墙上有一道裂缝，从墙根一直裂到屋檐。",
        },
        "attic": {
            "name": "阁楼",
            "bg": "bg_nohu_attic",
            "x": 0.58, "y": 0.58, "act": 2,
            "lock_key": "nohu_storehouse_locked",
            "desc": "窗被钉死了。光从板缝里漏进来。",
        },
        "old_well": {
            "name": "柿子树后的井",
            "bg": "bg_nohu_old_well",
            "x": 0.53, "y": 0.65, "act": 2,
            "desc": "木板很厚，边角被手磨得发亮。",
        },
        "ruin": {
            "name": "废屋",
            "bg": "bg_nohu_ruin",
            "x": 0.66, "y": 0.64, "act": 3,
            "desc": "门上的铰链随时会脱落。屋里比外面干净。",
        },
        "ruin_well": {
            "name": "屋檐下的井",
            "bg": "bg_nohu_ruin_well",
            "x": 0.72, "y": 0.71, "act": 3,
            "desc": "井口比别处的井小，上面压着一块木盖。",
        },
        "palace": {
            "name": "山腰那座屋子",
            "bg": "bg_nohu_palace",
            "x": 0.58, "y": 0.10, "act": 4,
            "desc": "山腰上有一座小小的屋子，样式很旧。",
        },
    }

    # ------------------------------------------------------------------
    # 道路表（无向）；地图屏只出示「与当前所在地相邻」的节点
    # ------------------------------------------------------------------
    NOHU_EDGES = [
        ("road_end", "village_in"),
        ("village_in", "senbon"),
        ("village_in", "river"),
        ("village_in", "heron_pond"),
        ("village_in", "palace"),
        ("senbon", "backyard"),
        ("backyard", "storehouse"),
        ("storehouse", "attic"),
        ("backyard", "old_well"),
        ("river", "ruin"),
        ("ruin", "ruin_well"),
    ]

    NOHU_START = "village_in"

    # 邻接表（无向，双向登记）
    NOHU_ADJ = {}
    for _a, _b in NOHU_EDGES:
        NOHU_ADJ.setdefault(_a, [])
        NOHU_ADJ.setdefault(_b, [])
        if _b not in NOHU_ADJ[_a]:
            NOHU_ADJ[_a].append(_b)
        if _a not in NOHU_ADJ[_b]:
            NOHU_ADJ[_b].append(_a)

    def nohu_place(pid):
        """取地点定义；未知 id 返回 None（⛔ 不静默造一个空地点）。"""
        return NOHU_PLACES.get(pid)

    def nohu_neighbors(pid):
        """当前可去的地点（已按「这一幕有没有这条路」＋故事性门控过滤）。

        🔴 故事性门控（可选键 · 2026-10-15 加 · 主人 m05145 裁定走「B′＋D」）：
           地点条目可带 `"lock_key": "<store 变量名>"`；该变量为真时本地点**不进邻接表**
           （＝地图上看不到、也走不过去）。
           ✅ **2026-10-22 已实装**（仓库上锁；闭环排期表 §四 ch17 行「📌 留档缺口」）：
             `storehouse`／`attic` 均挂 `nohu_storehouse_locked`；由 `nohu_ch17.rpy`
             收束置位（`nohu_lock_storehouse()`；照原作 L6473「门上挂了一道坚固的锁」），
             `nohu_ch21.rpy` 收束清位（`nohu_unlock_storehouse()`；原作 L7655
             「很幸运地，门上没有上锁」）。成立窗口＝第十七章之后 → 第二十一章
             夜潜入之前（`:7261` ch20「牢牢锁住」在窗口内；`:8445` ch24「大锁已经
             脱落」在其后）。
             ⚠️ `attic` 挂着 `nohu_attic_trapdoor`（竖穴→宫殿的探索面路线）：锁止
             窗口内不可用，ch21 清位后恢复 ⇒ 终局路线不受影响。
             ⚠️ 旧存档（已过 ch17 而锁变量未置）⇒ 仓库保持可进（兼容优先，⛔ 不补迁移）。
             ⚠️ 键名 2026-10-22 更名 `lock_flag` → `lock_key`：旧键名会撞门禁 ⑤C4
             （数据行的行首引号形态被 `_player_text` 当玩家文案扫 ⇒ "flag" 命中机制词表）。
        """
        out = []
        for _n in NOHU_ADJ.get(pid, []):
            _p = NOHU_PLACES.get(_n)
            if not _p:
                continue
            if int(_p.get("act", 1)) > int(getattr(store, "nohu_act", 1)):
                continue
            _lk = _p.get("lock_key")
            if _lk and getattr(store, str(_lk), False):
                continue
            out.append(_n)
        return out

    def nohu_here():
        """玩家现在在哪。"""
        return getattr(store, "nohu_cur_place", NOHU_START)

    def nohu_here_name():
        _p = NOHU_PLACES.get(nohu_here())
        return _p["name"] if _p else ""

    def nohu_locate_name(pid):
        _p = NOHU_PLACES.get(pid)
        return _p["name"] if _p else ""
