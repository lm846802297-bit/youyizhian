# -*- coding: utf-8 -*-
# data/estate_map.rpy —— 苍鸦城馆内地图数据表（探索玩法 · 数据层草稿）
# ----------------------------------------------------------------------------
# 🔴 状态：**A 阶段全量已铺开**（2026-10-23 · 主人批「走 A 阶段把 d1–d7 全量铺开」；
#   试点（园囿 4 点）先行验证后升级）。
#   接线面：`script/estate_map_hub.rpy`（主循环）＋ `screens/estate_map_screen.rpy`（地图屏）
#   ＋ `systems/estate_explore.rpy`（移动核心）＋ `search_hub` menu 第 4 项
#   「（在园子里走走。）」`if check_week2_unlocked()`。
#   ⭐ **可见性同源**（本文件尾部 `ESTATE_OFFCARD` ＋ `ESTATE_WIRED` 两节）：
#      卡片窗地点直接读 `data/investigation_map.rpy` 的 `earliest_day`（⛔ 本文件不另存一份）；
#      非卡片窗地点显式登记准入条件（fail-closed）。
#   时段推进已于同日上线（`systems/estate_explore.rpy`：早/昼/黄昏/夜，主线不占时段）。
#   🔴 desc 的**周目口径**（上屏前自查发现的真矛盾，2026-10-23 修）：
#      园囿三点**仅二周目开放**（`check_week2_unlocked()`），且二周目走
#      `BG_WEEK2_VARIANTS` 异变底图（温室 ruins／蔷薇园 drought／鸦舍塔空笼）
#      ⇒ 三点的 desc 必须按**异变后**的现象写；初稿写成「木花架上一排兰花」「喷泉涌水」
#      「一扇开着的笼门」＝与玩家实际看到的画面**矛盾**，已改枯败口径。
#
# 来历（2026-10-23 主人裁定）：
#   主人问「鸦 DLC 的探索玩法能不能进《有翼之暗》主体」⇒ 结论＝能，且比 DLC 更简单
#   （DLC 为「不污染主线记账」付出的隔离成本在主体里全部不需要）。
#   裁定三点：① 走 **B → A**（先在扩展区试点，验证后铺到主窗）；
#             ② 「错过」＝**该线索不进袋子，⛔ 不锁死任何层**（违 C13 层门控／C14 一解一位
#                的「错过即走向不同终局」写法是鸦 DLC 的，**⛔ 不搬到主体**）；
#             ③ 地图形态**先平面、后 3D**（本表即平面阶段的坐标源）。
#
# ⛔ 坐标性质：**示意布局草稿**，⛔ 不是地理考据。
#   唯一有据的部分＝地点清单（来自 `data/investigation_map.rpy` 的卡片 id）与
#   资产在位（来自 `design/art-bible/bg_命名映射表_354.csv`）。
#   相邻关系（EDGES）与坐标是为「点相邻节点移动」的形态服务的**布局假设**，
#   出美术平面图时以图为准修订本表（修订即留痕，⛔ 静默改）。
#   📌 留痕 2026-10-23：主人裁定「馆体加宽 20px」（storage_room 与右墙间距二选一）
#      ⇒ 园囿整体右移 20px 保持馆体↔园囿间隙，园囿四点 x 同步 +0.0104（≈20px），
#        馆内各点（含 storage_room）坐标一个不动。`tools/gen_estate_plan.py`
#        园囿小径/湖面的引用已同批改为读本表（⛔ 不再写死坐标）。
#
# 关联：`data/investigation_map.rpy`（现有卡片窗 · 地点清单来源）｜
#       `docs/02_系统设计/鸦DLC_野户村篇_探索玩法设计方案_20261012.md`（形态原型）｜
#       `tools/check_estate_map.py`（本表的专属门禁）
# ----------------------------------------------------------------------------

init offset = -1

# ------------------------------------------------------------------
# ESTATE_PLACES —— 馆内地点（探索地图的节点）
#   字段：name（玩家面地名）／zone（区域）／floor（层）／x,y（相对坐标 0–1）／desc
#   desc 纪律（沿用 `investigation_map.rpy:18` 的 D1）：
#     **只写现象层静态描述**，⛔ 禁「死亡现场／案发地／可去／该查」类事件定性与机制词。
#   ⚠️ 与既有卡片 desc 的差异（**状态：待裁定，⛔ 未接线故未生效**）：
#     卡片 `ito_room` 写「无头尸所在 · 书桌抽屉」，本表写「堆满书的房间。书桌的抽屉半开着。」
#     ——2026-10-23 双向取证后**撤回**我先前「卡片那句属事件定性词」的判断：
#       ① 揭示顺序＝无头尸初见（d1_arrival:527）→ `add_clue("H01")`（:545）→ 开窗（:973）
#          ⇒ 开窗时玩家已亲见，**零提前 ⇒ ⛔ 不剧透**（判据：剧透＝提前揭示）；
#       ② 「无头尸」是**玩家面既有词**（H01 线索 title＝「伊都的无头尸」，进手帐）；
#       ③ 同族判例：`hisae_room` 由「日纱死亡现场」改为「矮桌上的唱片与头颅」——
#          只去掉**事件定性**（死亡现场／案发地），保留**物件词**（头颅）⇒
#          「无头尸所在」属物件位置陈述，与「案发地」不同型。
#     ⇒ 结论：**卡片那句不违规，⛔ 不改** `investigation_map.rpy`；
#        本表的中性写法与卡片窗并存，接线时二选一，需主人裁定（⛔ 双事实源不得各自漂移，35lz）。
#   ⛔ 上屏纪律：只有 `estate_visible_places()` 判可见的点才进玩家面（屏上显示 name ＋ desc），
#     desc 已过 `check_ai_slop_style.py`／`check_my_text_style.py` 两支文风门禁（试点 4 点实测
#     零命中；2026-10-23）。A 阶段新上屏的 desc（各房间／地下）必须重跑这两支。
# ------------------------------------------------------------------

define ESTATE_PLACES = {
        "hall":         {"name": "门厅",       "zone": "主馆", "floor": "1F",
                         "x": 0.396, "y": 0.612,
                         "desc": "挑高的门厅。楼梯向二楼去，正面一道敞开的尖拱门洞。"},
        # ⭐ A 阶段新增（2026-10-23）：**纯通道节点**——二楼走廊。
        #   为什么必须有它：卡片窗 d1 的三张卡（地狱之门／伊都／有马）分散在地下与二楼，
        #   若走廊不进图，「门厅」在 d1 没有任何**可见**邻居 ⇒ 进图即无路可走。
        #   ⛔ 它不在卡片窗里（没有「走廊」这张卡）⇒ 登记进 `ESTATE_OFFCARD`（gate=always）。
        "corridor":     {"name": "走廊",       "zone": "主馆", "floor": "2F",
                         "x": 0.396, "y": 0.450,
                         "desc": "铺着长绒地毯的走廊。两侧是几扇门。"},
        "portrait_hall": {"name": "肖像廊",   "zone": "主馆", "floor": "2F",
                          "x": 0.396, "y": 0.124,
                          "desc": "一列画像挂在墙上。黑玫瑰与白鸦的纹章交替出现。"},
        "ito_room":     {"name": "伊都房间",   "zone": "主馆", "floor": "2F",
                         "x": 0.292, "y": 0.286,
                         "desc": "堆满书的房间。书桌的抽屉半开着。"},
        "arima_room":   {"name": "有马房间",   "zone": "主馆", "floor": "2F",
                         "x": 0.396, "y": 0.286,
                         "desc": "满墙都是马。唱机上搁着一张唱片。"},
        "hisae_room":   {"name": "日纱自室",   "zone": "主馆", "floor": "2F",
                         "x": 0.500, "y": 0.286,
                         "desc": "矮桌上放着唱片。窗边摆着一把椅子。"},
        "chapel":       {"name": "礼拜堂",     "zone": "主馆", "floor": "1F",
                         "x": 0.224, "y": 0.637,
                         "desc": "两米高的金色磔台十字架，玛利亚像与管风琴。"},
        "storage_room": {"name": "储藏室",     "zone": "主馆", "floor": "1F",
                         "x": 0.568, "y": 0.637,
                         "desc": "工具散落在架子上，地面留着白色的粉末痕迹。"},
        "ossuary":      {"name": "入殓所",     "zone": "地下", "floor": "B1",
                         "x": 0.292, "y": 0.812,
                         "desc": "水泥的箱形碑，东正教的石十字架。地下的置棺敞着口。"},
        "hellgate":     {"name": "地狱之门",   "zone": "地下", "floor": "B1",
                         "x": 0.396, "y": 0.937,
                         "desc": "圆筒形的石室。箭眼透进冷光，大理石浮雕门与断头台。"},
        "rose_pergola": {"name": "蔷薇园",     "zone": "园囿", "floor": "室外",
                         "x": 0.8024, "y": 0.562,
                         "desc": "铁艺的拱廊。藤已经枯了，喷泉也干了。"},
        "greenhouse":   {"name": "温室",       "zone": "园囿", "floor": "室外",
                         "x": 0.8644, "y": 0.762,
                         "desc": "玻璃碎了大半的穹顶。枯藤从铁架上垂下来。"},
        "raven_tower":  {"name": "鸦舍塔",     "zone": "园囿", "floor": "室外",
                         "x": 0.6824, "y": 0.411,
                         "desc": "鸟笼一样的塔。栖木上只剩羽毛。"},
        "lakeboat":     {"name": "湖船二号",   "zone": "湖",   "floor": "室外",
                         "x": 0.7654, "y": 0.887,
                         "desc": "系在湖心的小船。船身随着水面轻轻晃。"},
}

# ------------------------------------------------------------------
# ESTATE_EDGES —— 相邻关系（只能沿边走 ⇒ 这就是「探索」而不是「选单」）
#   ⛔ 无自环、⛔ 两端都必须在 ESTATE_PLACES 里（由 `check_estate_map.py` ②组断言）。
#   ⚠️ 本表非树（含 2 条环：ito–arima、greenhouse–lakeboat）⇒ 走法不止一条，
#      避免「只有一条路」把探索退化成线性。
# ------------------------------------------------------------------

define ESTATE_EDGES = [
    ("hall", "corridor"),
    ("corridor", "portrait_hall"),
    ("corridor", "ito_room"),
    ("corridor", "arima_room"),
    ("corridor", "hisae_room"),
    ("ito_room", "arima_room"),
    ("hall", "chapel"),
    ("hall", "storage_room"),
    ("chapel", "ossuary"),
    ("ossuary", "hellgate"),
    ("hall", "rose_pergola"),
    ("rose_pergola", "greenhouse"),
    ("rose_pergola", "raven_tower"),
    ("rose_pergola", "lakeboat"),
    ("greenhouse", "lakeboat"),
]

# ------------------------------------------------------------------
# ESTATE_START —— 进入地图时的所在地（＝门厅，与 `search_hub` 的 bg_hall 一致）
# ------------------------------------------------------------------

define ESTATE_START = "hall"

# ------------------------------------------------------------------
# 🔴 A 阶段（2026-10-23 主人「走 A 阶段把 d1–d7 全量铺开」）· 可见性**同源**机制
# ------------------------------------------------------------------
# 单一事实源＝`data/investigation_map.rpy` 的 `INVESTIGATION_MAP`：
#   卡片窗里每个地点自带 `earliest_day`（首次可被合理感知之日）⇒ 地图**直接读它**，
#   ⛔ 不在本文件另存一份 earliest_day（35lz：A 写 B 读的双事实源必须有对账门禁）。
#   `systems/estate_explore.rpy` 的 `estate_card_days()` 负责推导（同一地点多天重复 ⇒ 取 min）。
#
# 但有几类地点**不在卡片窗里**，必须显式登记准入条件（fail-closed：忘记登记 ⇒ 永不出现）：
#   · `hall`／`corridor`：通路（搜查中枢即门厅；二楼走廊是必经之路，没有「走廊」这张卡）
#   · `chapel`：第七日收束点（早于该日无可合理感知的理由）
#   · 园囿三点：二周目限定（`check_week2_unlocked()`），一周目进入即出戏
# ⛔ 每条必须写 `why`（门禁 ⑨ 组核 ≥6 字）——理由写在数据里，⛔ 不靠记忆。
# ------------------------------------------------------------------

define ESTATE_OFFCARD = {
    "hall":         {"gate": "always", "why": "搜查中枢就在门厅（search_hub 常驻 bg_hall）"},
    "corridor":     {"gate": "always", "why": "二楼走廊是通往各房间的必经通道，本无独立卡片"},
    "chapel":       {"gate": "day", "day": 7, "why": "礼拜堂是第七日收束点，早于该日无可合理感知"},
    "rose_pergola": {"gate": "week2", "why": "二周目限定场景，一周目进入即出戏（P2-2 异变位）"},
    "greenhouse":   {"gate": "week2", "why": "同蔷薇园：二周目限定异变场景"},
    "raven_tower":  {"gate": "week2", "why": "同蔷薇园：二周目限定异变场景"},
}

# ------------------------------------------------------------------
# ESTATE_WIRED —— **已做回汇分流**的地点（只有这些能被地图「走进去演一段」）
#   ⚠️ 为什么需要白名单（2026-10-23 实测卡片窗 9 个 `jump_label` 的收尾，分三类）：
#     ① A 类（4 个）收尾 `jump search_hub`：`search_agency`／`search_arima`／
#        `search_gate`／`search_ito`
#     ② B 类（4 个）收尾 `if in_investigation_window(): jump search_hub` 之后 **else 推进主线**：
#        `search_lakeboat`／`search_ossuary_window`／`search_portrait_hall`／`search_storage_room`
#     ③ C 类（1 个）`search_hisae` 末尾**无 jump，依赖 fallthrough** 落进下一个 label
#   ⇒ ① 类收尾是 `jump search_hub`（最简单）⇒ 加 `if estate_from_map:` 分流即可；
#   ⇒ ② 类（B 类）收尾＝`if in_investigation_window(): jump search_hub` 之后 else 推进主线
#      （portrait_hall→d2_mitsue／storage_room→d3_interview／ossuary_window→ch02_start／
#      lakeboat→ch2_lake_shore）——接法＝**分流前置**：`if estate_from_map:` 插在窗口
#      检查**之前**（地图流最先判 ⇒ 回地图；卡片窗流走窗口检查 ⇒ 回 search_hub；
#      主线流两 flag 皆 False ⇒ 走原 else。三条流互不干扰，原路径零变化）。
#      ⛔ 顺序反了＝地图流被窗口检查劫走 return search_hub（丢地图上下文）⇒ 门禁 ⑨「分流必须前置」锁。
#   ⇒ ③ 类（C 类）`search_hisae` 末尾 fallthrough 进 `ch2_record_b`（头颅盆揭秘＝剧透炸弹）
#      ——接法＝分流插在 `start_investigation` 之后、fallthrough 之前；不插＝从图走进日纱
#      自室直接撞大揭秘（2026-10-23 主人批「可以」后已接）。
#   ⛔ `agency` 不进图（京都事务所·不在馆内）。
#   名单＝3＋4 个卡片地点（A 类 hellgate/ito_room/arima_room ＋ B 类 portrait_hall/
#        storage_room/ossuary/lakeboat）＋1 个 C 类（hisae_room）＋3 个二周目园囿段
#        （ESTATE_SCENE_LABELS 直取，分流早已在位）。
#   门禁 ⑨ 组会核：本表每个键的目标 label，其**体内必须有 `if estate_from_map:` 分流**
#   （逐个查，⛔ 不数总数）；含窗口检查者分流必须前置。
# ------------------------------------------------------------------

define ESTATE_WIRED = ["hellgate", "ito_room", "arima_room", "portrait_hall", "storage_room", "ossuary", "lakeboat", "hisae_room", "raven_tower", "greenhouse", "rose_pergola"]

# ------------------------------------------------------------------
# ESTATE_SITES —— 通路点的**纯氛围勘验站**（2026-10-23 主人「给通路点加内容」）
#   三个通路点（门厅／走廊／礼拜堂）原本走过去只有一行 desc ⇒ 探索在通路上没有
#   任何「可查之物」。这里给它们各挂一个 `INVESTIGATION_SITES` 站点（全部 ambient、
#   required 空 ⇒ 零线索、零判定影响），走到就进勘验屏自由查看。
#   ⛔ 不加路牌式提示、⛔ 不显示「有 N 处可看」——玩家愿不愿意点，是他的事（零分母）。
#   ⚠️ 站点 id 与地图 id **刻意不同名**（`estate_` 前缀）：`INVESTIGATION_SITES` 里
#      `hall`/`corridor` 这类通用词容易与别处撞键 ⇒ 前缀隔离，映射表在此单点声明。
#   ⚠️ 这三处 **不进 `ESTATE_WIRED`**：WIRED 的语义是「有剧情段可演（jump expression）」，
#      通路点没有也不该有专属剧情段（它们只在勘验屏里自由看）⇒ 两张表分工明确，
#      门禁 ⑨ 只核 WIRED 的目标可解析、⑪ 只核通路点有站可看。
# ------------------------------------------------------------------

define ESTATE_SITES = {
    "hall": "estate_hall",
    "corridor": "estate_corridor",
    "chapel": "estate_chapel",
}
