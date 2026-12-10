# -*- coding: utf-8 -*-
# data/investigation_map.rpy —— 场景选择屏数据表（调查阶段体验升级 · MVP）
#   按天定义可调查场景，场景选择屏（screen investigation_map）读取此表渲染。
#   本质是 search_hub 文本menu的可视化升级——仍然是按日解锁的有限场景选择，不是自由探索地图。
#   关联：design/调查阶段体验升级_信息版道具系统_挂点方案_20260920.md §四
#   方案B：场景卡片列表（复用现有BG缩略图，不需要平面图美术）

init offset = -1

# ------------------------------------------------------------------
# INVESTIGATION_MAP —— 场景选择屏数据表（按天卡片 · 自由调查窗）
#   关联：docs/02_系统设计/日中自由调查窗_设计规格_20261010.md（A′ 模型：累积开放＋逐卡 earliest_day）
#   卡片字段：
#     id / name / desc / thumbnail / unlock_condition / jump_label / complete_check
#     visible_condition（可选）——同日内须先亲历事件；条件不满足时不显示该卡。
#     earliest_day（新增 · A′ 模型）——该地点在真相圣经里"首次可被玩家合理感知日"。
#       屏侧：第 N 天只显示 earliest_day ≤ N 的卡片（早于该日 = 剧透违规，验收闸 D2）。
#       缺省＝1（初始即见，兼容现状 d1 三卡与 d6 单卡）。
#   desc 纪律（验收闸 D1）：只写现象层静态描述，禁"死亡现场/案发地/可去/该查"类词。
#   本质仍是按日解锁的有限场景选择，不是自由探索地图。
# ------------------------------------------------------------------

define INVESTIGATION_MAP = {
    # ---- d1：首日三个案发现场（现状 · 零回归）----
    "d1": [
        {
            "id": "hellgate",
            "name": "地狱之门",
            "desc": "石室断头台 · 门上小孔",
            "thumbnail": "cg_gate",
            "earliest_day": 1,
            "unlock_condition": None,           # 初始解锁
            "jump_label": "search_gate",        # 点击跳转
            "complete_check": "investigation_required_all('hellgate')",     # required 全收（H16/H18/H19）才算已调查
        },
        {
            "id": "ito_room",
            "name": "伊都房间",
            "desc": "无头尸所在 · 书桌抽屉",
            "thumbnail": "bg_ito_room",
            "earliest_day": 1,
            "unlock_condition": None,
            "jump_label": "search_ito",
            "complete_check": "investigation_required_all('ito_room')",     # required 全收（H29）才算已调查
        },
        {
            "id": "arima_room",
            "name": "有马房间",
            "desc": "满墙的马 · 唱机上的唱片",
            "thumbnail": "bg_arima_room",
            "earliest_day": 1,
            "unlock_condition": None,
            "jump_label": "search_arima",
            "complete_check": "has('H_NONE')",     # ⛔ 无收集物（H04 橘核已归 d1b_ch3 第 1 日·地狱之门现场勘验）——必须恒 False，理由同 agency 卡
        },
        # [2026-10-11 主人裁定 m02843 · 甲方案] 木更津侦探社（面② 卡入口 → label search_agency）
        #   本卡原为 2026-10-07「26b」原创雨夜氛围段（原作零支撑：全库「雨」仅 L4513/L5111
        #   两处且均在案发后期）＋两句自造木更津台词 ⇒ 场景穿帮（第 1 日玩家在苍鸦城门厅，
        #   画面却直切京都事务所）＋与「此刻木更津与香月同在城内」冲突 ⇒ 已按甲方案改为
        #   **《序章·事务所》原作场面的有据回看**（台词/旁白逐字取自 d0_detective.rpy 的
        #   已核原作句 L747-767）⇒ 零自造（m01429）；「回看」框架由卡名/desc 承担。
        #   ⛔ 仍不投放线索、不解锁收作物；入口＝调查窗里这张卡，演毕 jump search_hub 回窗。
        #   ⛔ complete_check 必须给一个**返回 False** 的 has()：无字段/空串会被
        #      _eval_investigation_condition 判成 True（flags.rpy:1062 `if not expr: return True`）
        #      → 新卡一进窗就错显「✓ 已调查」（screens.rpy:3170）。
        {
            "id": "agency",
            "name": "木更津侦探社",
            "desc": "回看 · 昨日那两封信",
            "thumbnail": "bg_office",
            "earliest_day": 1,
            "unlock_condition": None,
            "jump_label": "search_agency",
            "complete_check": "has('H_NONE')",  # 纯回看段无收集物；⛔ 不可留空（见上）
        },
    ],
    # 注：入殓所（search_ossuary）是 d4 开棺剧情，唯一入口在 d4_sizuma.rpy 表态分支，
    #     不属于 d1 自由搜查；曾误置于此（第一天就跨章跳进 d4 开棺），已移除。
    # ---- d2：d1 三卡延续（A′ 累积 · earliest_day=1）＋ d2 新增卡 ----
    "d2": [
        # 三卡延续：现状 search_hub 的 d1-d4 共用行为在 A′ 下保留（earliest_day=1，第 2 天仍可见）
        {"id": "hellgate", "name": "地狱之门", "desc": "石室断头台 · 门上小孔",
         "thumbnail": "cg_gate", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_gate", "complete_check": "investigation_required_all('hellgate')"},
        {"id": "ito_room", "name": "伊都房间", "desc": "无头尸所在 · 书桌抽屉",
         "thumbnail": "bg_ito_room", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_ito", "complete_check": "investigation_required_all('ito_room')"},
        {"id": "arima_room", "name": "有马房间", "desc": "满墙的马 · 唱机上的唱片",
         "thumbnail": "bg_arima_room", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_arima", "complete_check": "has('H_NONE')"},
        # d2 新增：肖像廊（d2_portraits 纯叙事段 · 零 add_clue · 无收集物）——
        #   complete_check 给 `has('H_NONE')`（恒 False，照 d1 agency 卡写法），纯重访入口。
        #   ⛔ **不可写 None/留空**——`flags.rpy:_eval_investigation_condition` 走
        #   `if not expr: return True` ⇒ 卡一进窗就判 completed、屏打绿字「✓ 已调查」
        #   （2026-10-11 修，同 _lead_0xb7 第 53 条判据）。
        #   旧写 has('H08') 语义错误（H08=d3 畝傍白粉，与肖像廊无关）。
        {"id": "portrait_hall", "name": "肖像廊", "desc": "一排画像 · 黑玫瑰与白鸦的隐喻",
         "thumbnail": "bg_corridor2f_night", "earliest_day": 2,
         "unlock_condition": None, "jump_label": "search_portrait_hall",
         "complete_check": "has('H_NONE')"},
    ],
    # ---- d3：d1-d2 延续 ＋ d3 新增（储藏室/门搜/d3 现场）----
    "d3": [
        {"id": "hellgate", "name": "地狱之门", "desc": "石室断头台 · 门上小孔",
         "thumbnail": "cg_gate", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_gate", "complete_check": "investigation_required_all('hellgate')"},
        {"id": "ito_room", "name": "伊都房间", "desc": "无头尸所在 · 书桌抽屉",
         "thumbnail": "bg_ito_room", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_ito", "complete_check": "investigation_required_all('ito_room')"},
        {"id": "arima_room", "name": "有马房间", "desc": "满墙的马 · 唱机上的唱片",
         "thumbnail": "bg_arima_room", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_arima", "complete_check": "has('H_NONE')"},
        {"id": "portrait_hall", "name": "肖像廊", "desc": "一排画像 · 黑玫瑰与白鸦的隐喻",
         "thumbnail": "bg_corridor2f_night", "earliest_day": 2,
         "unlock_condition": None, "jump_label": "search_portrait_hall",
         "complete_check": "has('H_NONE')"},
        # d3 新增：储藏室（d3 案发后首次可合理感知的地点，earliest_day=3 锁定）
        {"id": "storage_room", "name": "储藏室", "desc": "储藏室 · 散落的工具与白粉痕迹",
         "thumbnail": "cg_unebi_storage", "earliest_day": 3,
         "unlock_condition": "has('H08')",  # 先发现现场（H08）才可搜储藏室
         "site_id": "storage",   # 卡 id 是 UI 名，现场数据表键是 storage（全收齐判定用）
         "jump_label": "search_storage_room",
         "complete_check": "investigation_required_all('storage')"},
    ],
    # ---- d4：d1-d3 延续 ＋ d4 新增（入殓所开棺）----
    "d4": [
        {"id": "hellgate", "name": "地狱之门", "desc": "石室断头台 · 门上小孔",
         "thumbnail": "cg_gate", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_gate", "complete_check": "investigation_required_all('hellgate')"},
        {"id": "ito_room", "name": "伊都房间", "desc": "无头尸所在 · 书桌抽屉",
         "thumbnail": "bg_ito_room", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_ito", "complete_check": "investigation_required_all('ito_room')"},
        {"id": "arima_room", "name": "有马房间", "desc": "满墙的马 · 唱机上的唱片",
         "thumbnail": "bg_arima_room", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_arima", "complete_check": "has('H_NONE')"},
        {"id": "portrait_hall", "name": "肖像廊", "desc": "一排画像 · 黑玫瑰与白鸦的隐喻",
         "thumbnail": "bg_corridor2f_night", "earliest_day": 2,
         "unlock_condition": None, "jump_label": "search_portrait_hall",
         "complete_check": "has('H_NONE')"},
        {"id": "storage_room", "name": "储藏室", "desc": "储藏室 · 散落的工具与白粉痕迹",
         "thumbnail": "cg_unebi_storage", "earliest_day": 3,
         "unlock_condition": "has('H08')",
         "site_id": "storage",   # 卡 id 是 UI 名，现场数据表键是 storage（全收齐判定用）
         "jump_label": "search_storage_room",
         "complete_check": "investigation_required_all('storage')"},
        # 开棺之后才允许重访；中午调查窗早于开棺。
        {"id": "ossuary", "name": "入殓所", "desc": "入殓所 · 石棺与木更津的挑绷子",
         "thumbnail": "bg_crypt", "earliest_day": 4,
         "visible_condition": "has('H10')",
         "jump_label": "search_ossuary_window",   # 2026-10-07 修：Bug#25 重访修复只做了 label，地图漏改 → 重访仍整段重放开棺戏
         "complete_check": "has('H10')"},
    ],
    # ---- d5：d1-d4 延续 ＋ d5 新增（湖船二号 · 现 d1-d4 共用 hub 在 A′ 下锁住 d5 新卡）----
    "d5": [
        {"id": "hellgate", "name": "地狱之门", "desc": "石室断头台 · 门上小孔",
         "thumbnail": "cg_gate", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_gate", "complete_check": "investigation_required_all('hellgate')"},
        {"id": "ito_room", "name": "伊都房间", "desc": "无头尸所在 · 书桌抽屉",
         "thumbnail": "bg_ito_room", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_ito", "complete_check": "investigation_required_all('ito_room')"},
        {"id": "arima_room", "name": "有马房间", "desc": "满墙的马 · 唱机上的唱片",
         "thumbnail": "bg_arima_room", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_arima", "complete_check": "has('H_NONE')"},
        {"id": "portrait_hall", "name": "肖像廊", "desc": "一排画像 · 黑玫瑰与白鸦的隐喻",
         "thumbnail": "bg_corridor2f_night", "earliest_day": 2,
         "unlock_condition": None, "jump_label": "search_portrait_hall",
         "complete_check": "has('H_NONE')"},
        {"id": "storage_room", "name": "储藏室", "desc": "储藏室 · 散落的工具与白粉痕迹",
         "thumbnail": "cg_unebi_storage", "earliest_day": 3,
         "unlock_condition": "has('H08')",
         "site_id": "storage",   # 卡 id 是 UI 名，现场数据表键是 storage（全收齐判定用）
         "jump_label": "search_storage_room",
         "complete_check": "investigation_required_all('storage')"},
        {"id": "ossuary", "name": "入殓所", "desc": "入殓所 · 石棺与木更津的挑绷子",
         "thumbnail": "bg_crypt", "earliest_day": 4,
         "visible_condition": "has('H10')",
         "jump_label": "search_ossuary_window",   # 2026-10-07 修：Bug#25 重访修复只做了 label，地图漏改 → 重访仍整段重放开棺戏
         "complete_check": "has('H10')"},
        # d5 新增：湖船二号（d5 案发后首次可合理感知，earliest_day=5 锁定剧透面）
        {"id": "lakeboat", "name": "湖船二号", "desc": "湖心小船 · 系泊于湖心",
         "thumbnail": "bg_lake_boat_number2_3d", "earliest_day": 5,
         "unlock_condition": "has('H11')",
         "jump_label": "search_lakeboat",
         "complete_check": "has('H_NONE')"},
    ],
    # ---- d6：d1-d5 延续 ＋ d6 新增（日纱自室 · 修正现状 desc 铁律 1 违规）----
    "d6": [
        {"id": "hellgate", "name": "地狱之门", "desc": "石室断头台 · 门上小孔",
         "thumbnail": "cg_gate", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_gate", "complete_check": "investigation_required_all('hellgate')"},
        {"id": "ito_room", "name": "伊都房间", "desc": "无头尸所在 · 书桌抽屉",
         "thumbnail": "bg_ito_room", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_ito", "complete_check": "investigation_required_all('ito_room')"},
        {"id": "arima_room", "name": "有马房间", "desc": "满墙的马 · 唱机上的唱片",
         "thumbnail": "bg_arima_room", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_arima", "complete_check": "has('H_NONE')"},
        {"id": "portrait_hall", "name": "肖像廊", "desc": "一排画像 · 黑玫瑰与白鸦的隐喻",
         "thumbnail": "bg_corridor2f_night", "earliest_day": 2,
         "unlock_condition": None, "jump_label": "search_portrait_hall",
         "complete_check": "has('H_NONE')"},
        {"id": "storage_room", "name": "储藏室", "desc": "储藏室 · 散落的工具与白粉痕迹",
         "thumbnail": "cg_unebi_storage", "earliest_day": 3,
         "unlock_condition": "has('H08')",
         "site_id": "storage",   # 卡 id 是 UI 名，现场数据表键是 storage（全收齐判定用）
         "jump_label": "search_storage_room",
         "complete_check": "investigation_required_all('storage')"},
        {"id": "ossuary", "name": "入殓所", "desc": "入殓所 · 石棺与木更津的挑绷子",
         "thumbnail": "bg_crypt", "earliest_day": 4,
         "visible_condition": "has('H10')",
         "jump_label": "search_ossuary_window",   # 2026-10-07 修：Bug#25 重访修复只做了 label，地图漏改 → 重访仍整段重放开棺戏
         "complete_check": "has('H10')"},
        {"id": "lakeboat", "name": "湖船二号", "desc": "湖心小船 · 系泊于湖心",
         "thumbnail": "bg_lake_boat_number2_3d", "earliest_day": 5,
         "unlock_condition": "has('H11')",
         "jump_label": "search_lakeboat",
         "complete_check": "has('H_NONE')"},
        # d6：日纱自室——desc 现状"日纱死亡现场"违反铁律 1（事件定性词），改现象层静态描述（D1）
        {"id": "hisae_room", "name": "日纱自室",
         "desc": "日纱自室 · 矮桌上的唱片与头颅",  # D1 修正：原"日纱死亡现场"→现象层
         "thumbnail": "cg_hiasa_death", "earliest_day": 6,
         "unlock_condition": None, "jump_label": "search_hisae",
         "complete_check": "investigation_required_all('hisae_room')"},
    ],
    # ---- d7：d1-d6 全延续（窗最短——d7 进礼拜堂即收束）----
    "d7": [
        {"id": "hellgate", "name": "地狱之门", "desc": "石室断头台 · 门上小孔",
         "thumbnail": "cg_gate", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_gate", "complete_check": "investigation_required_all('hellgate')"},
        {"id": "ito_room", "name": "伊都房间", "desc": "无头尸所在 · 书桌抽屉",
         "thumbnail": "bg_ito_room", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_ito", "complete_check": "investigation_required_all('ito_room')"},
        {"id": "arima_room", "name": "有马房间", "desc": "满墙的马 · 唱机上的唱片",
         "thumbnail": "bg_arima_room", "earliest_day": 1,
         "unlock_condition": None, "jump_label": "search_arima", "complete_check": "has('H_NONE')"},
        {"id": "portrait_hall", "name": "肖像廊", "desc": "一排画像 · 黑玫瑰与白鸦的隐喻",
         "thumbnail": "bg_corridor2f_night", "earliest_day": 2,
         "unlock_condition": None, "jump_label": "search_portrait_hall",
         "complete_check": "has('H_NONE')"},
        {"id": "storage_room", "name": "储藏室", "desc": "储藏室 · 散落的工具与白粉痕迹",
         "thumbnail": "cg_unebi_storage", "earliest_day": 3,
         "unlock_condition": "has('H08')",
         "site_id": "storage",   # 卡 id 是 UI 名，现场数据表键是 storage（全收齐判定用）
         "jump_label": "search_storage_room",
         "complete_check": "investigation_required_all('storage')"},
        {"id": "ossuary", "name": "入殓所", "desc": "入殓所 · 石棺与木更津的挑绷子",
         "thumbnail": "bg_crypt", "earliest_day": 4,
         "visible_condition": "has('H10')",
         "jump_label": "search_ossuary_window",   # 2026-10-07 修：Bug#25 重访修复只做了 label，地图漏改 → 重访仍整段重放开棺戏
         "complete_check": "has('H10')"},
        {"id": "lakeboat", "name": "湖船二号", "desc": "湖心小船 · 系泊于湖心",
         "thumbnail": "bg_lake_boat_number2_3d", "earliest_day": 5,
         "unlock_condition": "has('H11')",
         "jump_label": "search_lakeboat",
         "complete_check": "has('H_NONE')"},
        {"id": "hisae_room", "name": "日纱自室", "desc": "日纱自室 · 矮桌上的唱片与头颅",
         "thumbnail": "cg_hiasa_death", "earliest_day": 6,
         "unlock_condition": None, "jump_label": "search_hisae",
         "complete_check": "investigation_required_all('hisae_room')"},
    ],
}

# ------------------------------------------------------------------
# 通用选项（场景选择屏底部固定显示，与具体天数无关）
# ------------------------------------------------------------------
define INVESTIGATION_MAP_COMMON = [
    {
        "id": "notebook",
        "name": "翻开手帐",
        "desc": "查看已收集的线索与推理",
        "thumbnail": None,
        "action": "notebook",
    },
    {
        "id": "leave",
        "name": "（结束搜查）",
        "desc": "离开调查阶段，继续剧情",
        "thumbnail": None,
        "action": "leave",
    },
]
