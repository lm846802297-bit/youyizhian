# ============================================================================
# data/memory_scenarios.rpy —— 记忆重构场景数据（2026-09-21）
# DLC Feature 3（第 1 手帐推理链 / 第 2 多结局分支 / 第 3 记忆重构）
# ============================================================================
# ★ 时间权威：脚本/真相圣经/T-Table_真实时间线_全量_20260917.md
#   （187 条行号引用已逐条回原作核验；本文件每片均带 src 出处）
# ★ 防回归：改本文件后重跑 python tools/_verify_ttable.py
# ★ init offset = -6：与 ending_variants.rpy 同层（data/ 之后、玩法层之前）
#
# ★ 纪律（抄 T-Table §纪律 + 设计文档 §二）：
#   · line      现象层叙述，⛔ 禁归因动词（谁杀的／为什么／凶手路线）
#   · anchor    真值时刻——**仅引擎与探针可见，绝不进 UI**（否则等于摊牌）
#   · id        ⛔ 不进 UI。ID 是「字母+连续数字」，字母序升序 ≈ 真值序，
#                摆到卡片上等于把答案写成角标（09-22 三层泄漏面之一）
#   · src       原作行号，审计用
#   · derivation 只并置事实，不给读法（"2点是什么"属 DLC1 推理链领地）
#   · hint      C.3b：只问不答，不点名任何一片的位置
#   · fragments 书写序**故意乱序**（各场景 concordance 0.30–0.33，低于 hint 0.5），
#                不是真值序；真值序只存在于 canonical_orders。⛔ 勿按 canonical
#                重排 fragments 列表（探针块 8c 会断言书写序不可直接过关）。
#                改序必须走 tools/_shuffle_mr_fragments.py 重算，保证落在失败区。
# ============================================================================
init offset = -6


default MEMORY_SCENARIOS = {

    # ================================================================
    # MR_L1_001「九点前后」— 第 1 天 · 伊都案（一周目发现时序重构）
    # ================================================================
    # d1 一周目 MR 场景（镜像 MR_L3_001「十点到十二点」口径）。
    # ★ 用途：RT_d1_sequence 重审的门控前置——玩家一周目重构 d1 发现时序后，
    #   发奖励 C_九点的发现（RT_d1_sequence.requires_clues 据此放行，对齐 d3 口径）。
    # ★ R 线：fragments 是**发现时序事件**（何时发现，META），非案件事实意义
    #   （铁靴/衣帽架首级＝真解摆台，⛔ 不取其意义，只取「何时被发现」）。
    #   镜像 MR_L3_001（其 fragments 亦取发现时序，非双头计意义）。
    # ⛔ 禁归因动词；anchor/id/src 不进 UI（纪律同 L3）。
    "MR_L1_001": {
        "id": "MR_L1_001",
        "name": "九点前后",
        "layer": 1,
        "week_lock": 1,
        "difficulty": 2,
        "day_label": "第 1 天",
        "requires_clues": ["H01", "H03"],   # 伊都无头尸 + 衣帽架人头（d1 发现线索）
        # ⚠ fragments 书写序故意乱序（[F2,F4,F3,F1] vs canonical [F1,F2,F3,F4] → concordance 0.3333 < 0.5）。
        #   目标序由 tools/_shuffle_mr_fragments.py 重算（失败区 [0.25,0.45]，三重自检过）。
        #   ⛔ 勿按 canonical 重排本列表（守书写序不可直接过关纪律）。
        "fragments": [
            {"id": "F2", "line": "——九点，日纱送早餐时，撞见了伊都的无头尸。",
             "anchor": "09:00", "src": "d1_arrival:454-456"},
            {"id": "F4", "line": "——有马的无头躯体，在地狱之门里被发现。",
             "anchor": "随后", "src": "d1_arrival:507"},
            {"id": "F3", "line": "——中森在衣帽架前确认：那颗头不是伊都的，是有马的。",
             "anchor": "九点后", "src": "d1_arrival:478"},
            {"id": "F1", "line": "——木更津到达苍鸦城，门厅衣帽架上，一颗戴帽的人头正瞅着他。",
             "anchor": "清晨·到达", "src": "d1_arrival:438"},
        ],
        "canonical_orders": [
            ["F1", "F2", "F3", "F4"],
        ],
        "concordance_hint": 0.5,
        "derivation": "木更津到达时看见衣帽架上的人头；九点，伊都的无头尸被送早餐的日纱撞见；中森确认那头是有马的；有马的躯体在地狱之门。",
        "hint": "有几件事，按先后。",
        "reward_clue": "C_九点的发现",
        "reward_exp": 45,
    },

    # ================================================================
    # MR_L3_001「十点到十二点」— 第 3 天 · 畝傍
    # ================================================================
    # T-Table §四：唯一有实质问讯内容的一日，全硬锚点。
    # 5 片，顺序唯一（F1<F2<F3<F4<F5）。
    "MR_L3_001": {
        "id": "MR_L3_001",
        "name": "十点到十二点",
        "layer": 3,
        "week_lock": 1,
        "difficulty": 2,
        "day_label": "第 3 天",
        "requires_clues": ["H36", "H38", "H39"],
        # ⚠ fragments 书写序是**故意乱序**（本序 concordance 0.30，低于 hint 0.5），
        #   不是真值序。真值序只存在于 canonical_orders。⛔ 勿按 canonical 重排本
        #   列表——那等于把答案直接摆到 UI 上。探针块 8c 断言书写序不可直接过关。
        "fragments": [
            {"id": "F2", "line": "——储藏室的低温里，有一个人不再呼吸。",
             "anchor": "10:00-10:30（推定）", "src": "L3649"},
            {"id": "F5", "line": "——例行取食的人，推开门。",
             "anchor": "12:10", "src": "L3553"},
            {"id": "F4", "line": "——有人赶到。比午饭更早。",
             "anchor": "12:00 前", "src": "L3551"},
            {"id": "F3", "line": "——尖叫。首级躺在被白粉涂过的地方。",
             "anchor": "10:40 左右", "src": "L3551"},
            {"id": "F1", "line": "——木槌声开始响。扶手，一根一根修过去。",
             "anchor": "9:50 左右", "src": "L3673"},
        ],
        "canonical_orders": [
            ["F1", "F2", "F3", "F4", "F5"],
        ],
        "concordance_hint": 0.5,
        "derivation": "首级先被看见。躯体，晚了七十分钟才被发现。",
        "hint": "有几点钟，是不会说谎的。",
        "reward_clue": "C_时差七十分钟",
        "reward_exp": 45,
    },

    # ================================================================
    # MR_L4_001「浴室的水」— 第 4 天 · 静马
    # ================================================================
    # T-Table §五。跨日界：T-Table 明注「翌日清晨按发现日计实为第 5 天清晨，
    # 真相圣经归第 4 天」。故本场景**只用相对次序，不引用绝对日期**，
    # 避免玩家撞上日序口径争议。
    "MR_L4_001": {
        "id": "MR_L4_001",
        "name": "浴室的水",
        "layer": 4,
        "week_lock": 1,
        "difficulty": 2,
        "day_label": "第 4 天",
        "requires_clues": ["H06", "H43"],
        # ⚠ 书写序故意乱序（concordance 0.3333），非真值序。⛔ 勿按 canonical 重排。
        "fragments": [
            {"id": "G2", "line": "——死亡推定，零点前后。",
             "anchor": "0:00-1:00", "src": "L4723"},
            {"id": "G4", "line": "——开棺之后，有人入山。",
             "anchor": "当日傍晚", "src": "L5457/L5461"},
            {"id": "G3", "line": "——清晨。水声，尖叫，有人晕倒。",
             "anchor": "翌日清晨", "src": "L4687/L4739"},
            {"id": "G1", "line": "——傍晚，在大厅里遇见他。",
             "anchor": "最后被见", "src": "L4605"},
        ],
        "canonical_orders": [
            ["G1", "G2", "G3", "G4"],
        ],
        "concordance_hint": 0.5,
        "derivation": "他被最后看见的时刻，与他被推定死亡的时刻，中间隔着一个整夜。",
        "hint": "有没有一件事，只发生在两个白天之间。",
        "reward_clue": "C_整夜",
        "reward_exp": 50,
    },

    # ================================================================
    # MR_L4_002「两点」— 第 5 天 · 双子
    # ================================================================
    # T-Table §六。本场景是钩子：把现象层（检视报告 13:30-14:30）
    # 与物证层（锦书「2点」）并排放置，让玩家自己看见错位。
    # ⚠️ 归因红线：T-Table §六 已撤回「2点＝身份签名（L7830）」读法；
    #   完整读法链属解说层。故推导**只并置两个事实**，不给任何读法。
    "MR_L4_002": {
        "id": "MR_L4_002",
        "name": "两点",
        "layer": 4,
        "week_lock": 1,
        "difficulty": 3,
        "day_label": "第 5 天",
        "requires_clues": ["H25", "H26"],
        # ⚠ 书写序故意乱序（concordance 0.3333），非真值序。⛔ 勿按 canonical 重排。
        "fragments": [
            {"id": "J2", "line": "——湖心的船上，血还在原地。",
             "anchor": "13:30-14:30", "src": "L5974"},
            {"id": "J4", "line": "——他们赶到时，太阳已经落下半截。",
             "anchor": "数小时后", "src": "L5970/L6036"},
            {"id": "J3", "line": "——有人吵嚷着报告，姐妹俩不见了。",
             "anchor": "16:00 后", "src": "L5756"},
            {"id": "J1", "line": "——湖的示意图，码头的箭头，两个字：「两点」。",
             "anchor": "时间未知（必然先于死亡）", "src": "L6010-6016"},
        ],
        "canonical_orders": [
            ["J1", "J2", "J3", "J4"],
        ],
        "concordance_hint": 0.5,
        "derivation": "锦书上写着两点。检视报告写着一点半到二点半。",
        "hint": "有两组钟点，彼此看着不像同一场雨。",
        "reward_clue": "C_两点与一点半",
        "reward_exp": 60,
    },

    # ================================================================
    # MR_L5_001「唱片」— 第 6 天 · 「日纱」
    # ================================================================
    # T-Table §七。最短的一局，节奏缓冲（3 片）。
    "MR_L5_001": {
        "id": "MR_L5_001",
        "name": "唱片",
        "layer": 5,
        "week_lock": 1,
        "difficulty": 1,
        "day_label": "第 6 天",
        "requires_clues": ["R09"],
        # ⚠ 书写序故意乱序（concordance 0.3333），非真值序。⛔ 勿按 canonical 重排。
        "fragments": [
            {"id": "K2", "line": "——清晨。首级摆在一张唱片之上。",
             "anchor": "翌日清晨", "src": "L6384/L6392"},
            {"id": "K3", "line": "——一枚戒指。一个名字。",
             "anchor": "查明身份", "src": "L6442"},
            {"id": "K1", "line": "——凌晨两点左右。",
             "anchor": "死亡推定（推定）", "src": "L6430"},
        ],
        "canonical_orders": [
            ["K1", "K2", "K3"],
        ],
        "concordance_hint": 0.5,
        "derivation": "被发现的那一刻，没有人知道她是谁。",
        "hint": "有一件事，比「她是谁」更早被知道。",
        "reward_clue": "C_无名",
        "reward_exp": 35,
    },

    # ================================================================
    # MR_W2_001「七日骨架」— 二周目总纲
    # ================================================================
    # T-Table §〇 总览表。week_lock=2。与既有 ch3_dual_memory（二周目双线
    # 回忆）呼应：那一节是叙事告诉玩家「你看过两遍」，这一局让玩家亲手
    # 把七日排一遍。
    # A7（第 2 天·无命案日）的位置唯一但推论指向「空」——
    # 它只能落在两个命案之间，因为它什么都没有发生。
    "MR_W2_001": {
        "id": "MR_W2_001",
        "name": "七日骨架",
        "layer": 5,
        "week_lock": 2,
        "difficulty": 3,
        "day_label": "七日",
        "requires_clues": ["R11", "R12", "R13"],
        # ⚠ 书写序故意乱序（concordance 0.3333），非真值序。
        #   原书写序 A1..A7 的 ID 字母序 concordance 就有 0.8095（差 A7 一位），
        #   故本场景也一并打散。⛔ 勿按 canonical 重排。
        "fragments": [
            {"id": "A1", "line": "——两封信，几乎同时送到。",
             "anchor": "前一夜", "src": "L1953"},
            {"id": "A5", "line": "——下午一点半。",
             "anchor": "第 5 天", "src": "L5974"},
            {"id": "A6", "line": "——凌晨两点。",
             "anchor": "第 6 天", "src": "L6430"},
            {"id": "A4", "line": "——凌晨零点。",
             "anchor": "第 4 天", "src": "L4723"},
            {"id": "A3", "line": "——上午十点。",
             "anchor": "第 3 天", "src": "L3649"},
            {"id": "A7", "line": "——有一天，什么都没发生。",
             "anchor": "第 2 天（锚点日）", "src": "T-Table §三"},
            {"id": "A2", "line": "——深夜三点到四点。没有一个人有不在场证明。",
             "anchor": "第 1 天", "src": "L1617/L1727"},
        ],
        "canonical_orders": [
            ["A1", "A2", "A7", "A3", "A4", "A5", "A6"],
        ],
        "concordance_hint": 0.5,
        "derivation": "七天里，有一天什么都没发生。可那一天的下午，有人在读一本书。",
        "hint": "有一个位置，只有空白才坐得住。",
        "reward_clue": "C_空日",
        "reward_exp": 80,
    },

    # ================================================================
    # MR_d3_retrial「取食记录」— d3 畝傍时序重审的新证据（P1-4 DLC）
    # ================================================================
    # # P1-4 双案件互扣（DLC 重审机制）的新证据场景。
    #   规格源：docs/02_系统设计/P1-4_双案件互扣DLC重审机制_设计规格_20261001.md §4.2
    #   被 RETRIAL_UNITS["RT_d3_sequence"] 的 evidence_sid 引用。
    #   重审引擎用 mr_concordance_best（纯函数）判本场景碎片排序，**不**走
    #   mr_try_arrange（避完成态冲突）；故本场景的 completed_memory_scenarios
    #   登记与重审流程互相独立——玩家亦可二周目在重构页签单独排一遍（reward=None）。
    # 内容状态（2026-10-01 内容填充）：fragments 已锚定 T-Table §四 现象层硬事实
    #   （L3551 首级 10:40／L3553 躯体 12:10／L3561 宫古「和往常一样」取食）。
    #   ⛔ 禁归因动词、不点破真凶（R-1）；重结停 R27② 层，不泄 L4 双头计（R-4）。
    "MR_d3_retrial": {
        "id": "MR_d3_retrial",
        "name": "取食记录",
        "layer": 5,
        "week_lock": 2,
        "difficulty": 2,
        "day_label": "第 3 天（重审）",
        "requires_clues": ["R11", "R12", "R13"],   # 与 MR_W2_001 同前置（终章三钥匙）
        # ⚠ 书写序故意乱序（[E1,E3,E2] vs canonical [E2,E1,E3] → concordance 0.333 < 0.5）。
        #   ⛔ 勿按 canonical 重排本列表（守书写序不可直接过关纪律）。
        # 现象层（⛔ 禁归因动词），锚定 T-Table §四（权威＝真相圣经 §0.1/§13.2/R27）。
        "fragments": [
            {"id": "E1", "line": "女佣去储藏室取食，一天三次，和往常一样。",
             "anchor": "12:00", "src": "L3561"},
            {"id": "E3", "line": "取食的时辰一到，躯体在储藏室被发现了。",
             "anchor": "12:10", "src": "L3553"},
            {"id": "E2", "line": "取食的时辰未到，首级先被撞见了。",
             "anchor": "10:40", "src": "L3551"},
        ],
        "canonical_orders": [
            ["E2", "E1", "E3"],
        ],
        "concordance_hint": 0.5,
        "derivation": "躯体在取食的时辰被发现，头却在取食之前。",
        "hint": "有一行时辰，和往常一样。",
        "reward_clue": None,          # 奖励走重审单元 RT_d3_sequence，不走本场景
        "reward_exp": 0,
        "easter_egg": False,
    },

    # ================================================================
    # MR_d1_retrial「九点的早餐」— d1 伊都案发现时序重审的新证据（P1-4 DLC）
    # ================================================================
    # # P1-4 双案件互扣（DLC 重审机制）的新证据场景。
    #   被 RETRIAL_UNITS["RT_d1_sequence"] 的 evidence_sid 引用。
    #   重审引擎用 mr_concordance_best（纯函数）判本场景碎片排序，**不**走
    #   mr_try_arrange（避完成态冲突）；故本场景的 completed_memory_scenarios
    #   登记与重审流程互相独立——玩家亦可二周目在重构页签单独排一遍（reward=None）。
    # 内容状态（2026-10-XX 内容填充）：fragments 锚定 d1_arrival 现象层硬事实
    #   （L454 日纱每天九点送早餐／L455-456 九点送早餐发现无头尸／L358 伊都无头尸在现场）。
    #   ⛔ 禁归因动词、不点破真凶（R-1）；重结停「不是偶然」层，不泄 L4 真解（R-4）。
    # ★ 同 MR_d3_retrial 型：证据＝背景作息（送餐），非案件事实意义（铁靴/衣帽架＝真解摆台，⛔ 不取）。
    "MR_d1_retrial": {
        "id": "MR_d1_retrial",
        "name": "九点的早餐",
        "layer": 5,
        "week_lock": 2,
        "difficulty": 2,
        "day_label": "第 1 天（重审）",
        "requires_clues": ["R11", "R12", "R13"],   # 与 MR_W2_001 同前置（终章三钥匙）
        # ⚠ 书写序故意乱序（[E2,E1,E3] vs canonical [E1,E3,E2] → concordance 0.333 < 0.5）。
        #   ⛔ 勿按 canonical 重排本列表（守书写序不可直接过关纪律）。
        # 现象层（⛔ 禁归因动词），锚定 d1_arrival（L454／L455-456／L358）。
        "fragments": [
            {"id": "E2", "line": "九点送早餐时，日纱撞见了伊都的无头尸。",
             "anchor": "09:00 发现", "src": "d1_arrival:455-456"},
            {"id": "E1", "line": "日纱每天九点过后，把早餐送到伊都的房间。",
             "anchor": "09:00 送餐", "src": "d1_arrival:454"},
            {"id": "E3", "line": "伊都的无头尸，就在他自己的房间里。",
             "anchor": "现场＝伊都房间", "src": "d1_arrival:358"},
        ],
        "canonical_orders": [
            ["E1", "E3", "E2"],
        ],
        "concordance_hint": 0.5,
        "derivation": "送早餐的时辰一到，伊都的尸体就在他自己的房间里被发现了。",
        "hint": "有一个时辰，和往常一样。",
        "reward_clue": None,          # 奖励走重审单元 RT_d1_sequence，不走本场景
        "reward_exp": 0,
        "easter_egg": False,
    },

    # ================================================================
    # MR_d5_retrial「湖心发现时序」— d5 双子案重审新证据（二周目）
    # ================================================================
    # ⚠ 书写序故意乱序（[F3,F1,F4,F2] vs canonical [F1,F2,F3,F4] → concordance 0.333 < 0.5）。
    #   ⛔ 勿按 canonical 重排本列表（守书写序不可直接过关纪律）。
    # 现象层（⛔ 禁归因动词），锚定 d5_makkato（L661/L665/L479/L555-557）。
    # ★ META 证据源＝发现时序（麦卡托先发现→香月后发现→锦书在袖兜），
    #   非锦书内容（H52 是证据本体，归因层才是真解）。
    "MR_d5_retrial": {
        "id": "MR_d5_retrial",
        "name": "湖心发现时序",
        "layer": 5,
        "week_lock": 2,
        "difficulty": 2,
        "day_label": "第 5 天（重审）",
        "requires_clues": ["C_重审时序"],   # 门控：RT_d3_sequence 奖励（二周目前置）
        # ⚠ 书写序故意乱序（[F3,F1,F4,F2] vs canonical [F1,F2,F3,F4] → concordance 0.333 < 0.5）。
        #   ⛔ 勿按 canonical 重排本列表（守书写序不可直接过关纪律）。
        "fragments": [
            {"id": "F3", "line": "香月后来划船到二号船，看见里面躺着什么。",
             "anchor": "二号船发现", "src": "d5_makkato:479"},
            {"id": "F1", "line": "麦卡托下午两点后在湖边散步，撞见了无头尸。",
             "anchor": "14:00 发现", "src": "d5_makkato:661"},
            {"id": "F4", "line": "锦书在死者的袖兜里被发现。",
             "anchor": "袖兜物证", "src": "d5_makkato:555-557"},
            {"id": "F2", "line": "他任由尸体在湖面上漂了两个小时之久。",
             "anchor": "延迟 2 小时", "src": "d5_makkato:665"},
        ],
        "canonical_orders": [
            ["F1", "F2", "F3", "F4"],
        ],
        "concordance_hint": 0.5,
        "derivation": "麦卡托先发现，却延迟了报告；香月后才发现。",
        "hint": "有人先看见了，却让别人后看见。",
        "reward_clue": None,          # 奖励走重审单元 RT_d5_sequence，不走本场景
        "reward_exp": 0,
        "easter_egg": False,
    },

    # ================================================================
    # MR_d6_retrial「清晨发现时序」— d6 日纱案重审新证据（二周目）
    # ================================================================
    # ⚠ 书写序故意乱序（[F3,F2,F4,F1] vs canonical [F2,F1,F3,F4] → concordance 0.333 < 0.5）。
    #   ⛔ 勿按 canonical 重排本列表（守书写序不可直接过关纪律）。
    # 现象层（⛔ 禁归因动词），锚定 d6_kagamigi（L67/L73/L99-100）＋ H49（L6432）。
    # ★ META 证据源＝发现时序（2 点死亡→清晨发现→唱片同步找到→头的摆放），
    #   非唱片归因（H48 是证据本体，归因层才是真解）。
    "MR_d6_retrial": {
        "id": "MR_d6_retrial",
        "name": "清晨发现时序",
        "layer": 6,
        "week_lock": 2,
        "difficulty": 2,
        "day_label": "第 6 天（重审）",
        "requires_clues": ["C_重审_d5"],   # 门控：RT_d5_sequence 奖励（二周目前置）
        # ⚠ 书写序故意乱序（[F3,F2,F4,F1] vs canonical [F2,F1,F3,F4] → concordance 0.333 < 0.5）。
        #   ⛔ 勿按 canonical 重排本列表（守书写序不可直接过关纪律）。
        "fragments": [
            {"id": "F3", "line": "同时找到了本以为已经遗失的 LP 唱片。",
             "anchor": "唱片同步发现", "src": "d6_kagamigi:73"},
            {"id": "F2", "line": "死亡时间是凌晨两点左右。",
             "anchor": "02:00 死亡", "src": "H49 (L6432)"},
            {"id": "F4", "line": "头摆在唱片上，唱片摆在中央的矮桌上。",
             "anchor": "唱片＝圆盆", "src": "d6_kagamigi:99-100"},
            {"id": "F1", "line": "翌日清晨，人们发现了家政妇的尸体。",
             "anchor": "清晨发现", "src": "d6_kagamigi:67"},
        ],
        "canonical_orders": [
            ["F2", "F1", "F3", "F4"],
        ],
        "concordance_hint": 0.5,
        "derivation": "凌晨两点死亡，清晨被发现时，唱片已和尸体在一起。",
        "hint": "唱片和尸体，是一起被发现的。",
        "reward_clue": None,          # 奖励走重审单元 RT_d6_sequence，不走本场景
        "reward_exp": 0,
        "easter_egg": False,
    },

    # ================================================================
    # MR_U2_retrial「首级与躯体」— U-2 畝傍案重审新证据（二周目）
    # ================================================================
    # ⚠ 书写序故意乱序（[F3,F1,F4,F2] vs canonical [F1,F2,F3,F4] → concordance 0.333 < 0.5）。
    #   ⛔ 勿按 canonical 重排本列表（守书写序不可直接过关纪律）。
    # 现象层（⛔ 禁归因动词），锚定 d3_amine（L3551/L3553/L3649/L3673）。
    # ★ META 证据源＝发现时序（10:40 首级 → 12:10 躯体），
    #   非双头计归因（H37「凶手预期躯体先被发现」是真解，⛔ 不取其意义）。
    # ★ 安全边界：⛔ 不点破「双头计」（多侍摩头调包到畝傍房→换回）＝L4 真解。
    "MR_U2_retrial": {
        "id": "MR_U2_retrial",
        "name": "首级与躯体",
        "layer": 3,
        "week_lock": 2,
        "difficulty": 2,
        "day_label": "第 3 天（重审）",
        "requires_clues": ["C_重审_L3"],   # 门控：RT_L3_contradictions 奖励（二周目前置）
        # ⚠ 书写序故意乱序（[F3,F1,F4,F2] vs canonical [F1,F2,F3,F4] → concordance 0.333 < 0.5）。
        #   ⛔ 勿按 canonical 重排本列表（守书写序不可直接过关纪律）。
        "fragments": [
            {"id": "F3", "line": "十二点十分，储藏室的门被推开，里面躺着畝傍的躯体。",
             "anchor": "12:10 躯体发现", "src": "d3_amine:3553"},
            {"id": "F1", "line": "十点四十分左右，日纱和山部发现畝傍的首级。",
             "anchor": "10:40 首级发现", "src": "d3_amine:3551"},
            {"id": "F4", "line": "首级脸上涂着白色粉末，像假面一样。",
             "anchor": "白粉面部", "src": "d3_amine:3551"},
            {"id": "F2", "line": "木槌声开始响——扶手，一根一根修过去。",
             "anchor": "9:50 木槌声", "src": "d3_amine:3673"},
        ],
        "canonical_orders": [
            ["F1", "F2", "F3", "F4"],
        ],
        "concordance_hint": 0.5,
        "derivation": "十点四十分发现首级，十二点十分才发现躯体——发现顺序与凶手预期相反。",
        "hint": "先看见的头，后找到的身体。",
        "reward_clue": None,          # 奖励走重审单元 RT_U2_sequence，不走本场景
        "reward_exp": 0,
        "easter_egg": False,
    },

    # ================================================================
    # MR_U4_retrial「棺中的头」— U-4 多侍摩案重审新证据（二周目）
    # ================================================================
    # ⚠ 书写序故意乱序（[F3,F1,F4,F2] vs canonical [F1,F2,F3,F4] → concordance 0.333 < 0.5）。
    #   ⛔ 勿按 canonical 重排本列表（守书写序不可直接过关纪律）。
    # 现象层（⛔ 禁归因动词），锚定 d4_sizuma（L771/L772/L575/L659）。
    # ★ META 证据源＝开棺发现时序（第四天开棺 → 头在棺中），
    #   非双头计归因（H37「凶手预期棺材不开」是真解，⛔ 不取其意义）。
    # ★ 安全边界：⛔ 不点破「双头计」（多侍摩头调包到畝傍房→换回棺中）＝L4 真解。
    "MR_U4_retrial": {
        "id": "MR_U4_retrial",
        "name": "棺中的头",
        "layer": 4,
        "week_lock": 2,
        "difficulty": 2,
        "day_label": "第 4 天（重审）",
        "requires_clues": ["C_重审_U2"],   # 门控：RT_U2_sequence 奖励（二周目前置）
        # ⚠ 书写序故意乱序（[F3,F1,F4,F2] vs canonical [F1,F2,F3,F4] → concordance 0.333 < 0.5）。
        #   ⛔ 勿按 canonical 重排本列表（守书写序不可直接过关纪律）。
        "fragments": [
            {"id": "F3", "line": "木更津原本推测：多侍摩可能未死，只是假死状态。",
             "anchor": "假死假说", "src": "d4_sizuma:575"},
            {"id": "F1", "line": "第四天，人们决定打开多侍摩的棺材。",
             "anchor": "第四天开棺", "src": "d4_sizuma:659"},
            {"id": "F4", "line": "开棺后，木更津的推理被证伪——他确实死了。",
             "anchor": "推理被证伪", "src": "d4_sizuma:771"},
            {"id": "F2", "line": "已死一月的多侍摩，头在棺中被斩下；腐烂异常迟缓。",
             "anchor": "棺中斩首", "src": "d4_sizuma:772"},
        ],
        "canonical_orders": [
            ["F1", "F2", "F3", "F4"],
        ],
        "concordance_hint": 0.5,
        "derivation": "第四天开棺，发现多侍摩的头在棺中被斩下——木更津的假死假说被证伪。",
        "hint": "棺材打开时，里面有什么？",
        "reward_clue": None,          # 奖励走重审单元 RT_U4_sequence，不走本场景
        "reward_exp": 0,
        "easter_egg": False,
    },

    # ================================================================
    # MR_L3_retrial「矛盾捕捉时序」— L3 d3 三条矛盾重审新证据（二周目）
    # ================================================================
    # ⚠ 书写序故意乱序（[F3,F1,F2] vs canonical [F1,F2,F3] → concordance 0.333 < 0.5）。
    #   ⛔ 勿按 canonical 重排本列表（守书写序不可直接过关纪律）。
    # 现象层（⛔ 禁归因动词），锚定 d3_contradictions（L13-38/L55-82/L95-124）。
    # ★ META 证据源＝矛盾捕捉（时间/地点/声音三处不匹配），
    #   非矛盾归因（矛盾本身是现象层事实，归因层才是真解）。
    # 🔴⚠️ 命名陷阱（2026-10-01 澄清）：本场景 layer=3 ⛔ **不是**推理剧场第三层，
    #     而是**读法层级 L3**——三条碎片全部来自 d3 章节玩家自行捕捉的隐性矛盾
    #     （`script/d3_contradictions.rpy`），⛔ 与 `systems/theater.rpy` 演出无任何重叠。
    #     详见 `retrial_units.rpy :: RT_L3_contradictions` 段落的完整澄清（三处独立锚点）。
    "MR_L3_retrial": {
        "id": "MR_L3_retrial",
        "name": "矛盾捕捉时序",
        "layer": 3,
        "week_lock": 2,
        "difficulty": 2,
        "day_label": "第 3 天（重审）",
        "requires_clues": ["C_重审_d6"],   # 门控：RT_d6_sequence 奖励（二周目前置）
        # ⚠ 书写序故意乱序（[F3,F1,F2] vs canonical [F1,F2,F3] → concordance 0.333 < 0.5）。
        #   ⛔ 勿按 canonical 重排本列表（守书写序不可直接过关纪律）。
        "fragments": [
            {"id": "F3", "line": "地狱之门外听见骨室响动，但两地相隔甚远。",
             "anchor": "声音不可能", "src": "d3_contradictions:95-124"},
            {"id": "F1", "line": "木更津的时间陈述与香月的证词对不上。",
             "anchor": "时间矛盾", "src": "d3_contradictions:13-38"},
            {"id": "F2", "line": "日纱的地点陈述与堀井的证词对不上。",
             "anchor": "地点矛盾", "src": "d3_contradictions:55-82"},
        ],
        "canonical_orders": [
            ["F1", "F2", "F3"],
        ],
        "concordance_hint": 0.5,
        "derivation": "三处矛盾——时间、地点、声音——都不是巧合。",
        "hint": "三处对不上，都不是巧合。",
        "reward_clue": None,          # 奖励走重审单元 RT_L3_contradictions，不走本场景
        "reward_exp": 0,
        "easter_egg": False,
    },
}


# ================================================================
# 统计（接口对齐 reasoning_chains.rpy）
# ================================================================
init python:
    def get_total_memory_scenarios():
        return len(MEMORY_SCENARIOS)

    def get_completed_memory_scenarios_count():
        return len(completed_memory_scenarios)
