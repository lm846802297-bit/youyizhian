# ============================================================================
# data/quant_constraints.rpy —— 定量反证约束表（M-2 / P0-B）
# ----------------------------------------------------------------------------
# 来源：《那种可能性早已料及》借鉴分析（docs/02_系统设计/…_20261003.md）
#       §四 M-2「定量反证（算术型排除）」＋ §六 P0-B
# 消费方：systems/quant_rebuttal.rpy（引擎）／screens/quant_panel.rpy（填数面板）
#
# ★ 本文件回答的问题：
#   「这个假说在**数量上**说得通吗？」
#   本书用硬算术把人算死（33 只猪蹄 ⇒ 至少 9 头猪；12 倒读 21 ⇒ 最多 9 头
#   ⇒ 恰好 9 头 ⇒ 动力源不存在）。本作补上这个**可计算的否证维度**。
#
# ⛔⛔ 三条数据铁律（违反任何一条都会伤到六层结构或公平性）
#   ① 【只登记原作明示的量】——每条必须有 `clue`（已注册的 H/U 编号）
#      与 `source_text`（该编号文案里**逐字出现**的中文数字/时刻）。
#      ⛔ 严禁为了让"定量反证有东西可玩"而发明数字（MEMORY §三：原作未给
#      "分钟"就不发明分钟；MEMORY #27：前提断言须当场验证）。
#      探针块 2 会对 `source_text` 做**逐字命中**校验，写错即 FAIL。
#   ② 【只作同一层内的排除工具】——定量反证 ⛔ **不是升层钥匙**。
#      它不得推翻 L1–L5 任何一层，不得改动层门、Flag、hs_results
#      （与 P0-A 同纪律：审计不是判分）。
#   ③ 【只回三态，不给答案】——引擎只返回
#      consistent／violated／insufficient；⛔ 不说"错在哪个数"、不给正确值。
#      未登记的量一律 insufficient（⛔ 不猜测、不近似）。
#
# ★ kind 语义（引擎 quant_check 依此判定）
#   "leq"    玩家填的数 ≤ value  → consistent（原作只说"以内/至少"）
#   "geq"    玩家填的数 ≥ value  → consistent
#   "eq"     玩家填的数 == value → consistent
#   "range"  lo ≤ 玩家填的数 ≤ hi → consistent（lo/hi 两端闭区间）
#
# ★ 字段
#   axis         判定轴（唯一键；必须登记在 QUANT_AXES 里，否则引擎回 insufficient）
#   label        面板左列显示名（⛔ 不含答案）
#   prompt       玩家可见题面（⛔ 不含答案：探针块 2 断言 prompt 不含 source_text／value）
#   unit         单位（玩家可见）
#   kind         leq / geq / eq / range
#   value        eq/leq/geq 的判定值；range 用 lo/hi
#   clue         承载该量的已注册线索编号（H##／U##）
#   source_text  原作明示的中文数字/时刻（**必须逐字出现在该 clue 的 text 里**）
#   source       出处（供开发核对，⛔ 不对玩家展示）
#   case         所属案别（U1…U7／P）——仅供分类，⛔ 不参与判定
#
# ★ 试点范围（2026-10-03 · 7 首批 ＋ 3 扩量）
#   按 P0-B「先在单条上试点，不一次性全库铺开」的纪律，本表分两批：**首批 7 条**
#   （H06／H32／H34／H43／H46／U54／U102）＋ **第一批扩量 3 条**
#   （H23／H45／H52，2026-10-03，见决策文档），共 **10 条**；只覆盖已有明确数字的线索。
#   ⛔ 未登记的量一律 insufficient。
# ============================================================================

define QUANT_CONSTRAINTS = {

    # ---- U1 案（伊都／有马之死）----
    "QC_ITTO_CUT_DELAY": {
        "axis": "itto_cut_delay_minutes",
        "label": "伊都双脚被切下的时点",
        "prompt": "填一个与记录相符的时间差：伊都死后多少分钟，双脚可能被切下？（单位：分钟）",
        "unit": "分钟",
        "kind": "range",
        "lo": 0,
        "hi": 30,
        "clue": "H34",
        "source_text": "三十分钟",
        "source": "clues.rpy H34（src=三）「伊都的两只脚是在死后三十分钟内被切下的，具体时点不明」",
        "case": "U1",
    },
    "QC_DEATH_WINDOW": {
        "axis": "death_minute_from_midnight",
        "label": "伊都／有马的死亡推定时刻",
        "prompt": "在推定的死亡时间段内任选一个时刻，填写从 0:00 起算的分钟数。",
        "unit": "分钟（自 0:00 起算）",
        "kind": "range",
        "lo": 180,
        "hi": 210,
        "clue": "H06",
        "source_text": "3:00",
        "source": "clues.rpy H06（src=三）「死亡推定 深夜 3:00–3:30」",
        "case": "U1",
    },

    # ---- U-2 案（畝傍之死）----
    "QC_STORAGE_VISITS": {
        "axis": "storage_visits_per_day",
        "label": "宫古一天去储藏室的次数",
        "prompt": "宫古一天要去储藏室几次？（单位：次／天）",
        "unit": "次／天",
        "kind": "eq",
        "value": 3,
        "clue": "U54",
        "source_text": "三次",
        "source": "clues.rpy U54（src=三）「宫古说，储藏室一天要去三次；这天她也和往常一样去取食物」",
        "case": "U2",
    },

    # ---- U-1／U-4 共用的物证（多侍摩）----
    "QC_POISON_MONTHS": {
        "axis": "poison_months",
        "label": "多侍摩被喂砒霜的持续时长",
        "prompt": "记录只给出大致时长。填一个与记录相符的整月数。",
        "unit": "月",
        "kind": "geq",
        "value": 2,
        "whole_number": True,
        "clue": "H32",
        "source_text": "数月",
        "source": "clues.rpy H32（src=六埋/十亮）「多侍摩被连续数月喂食砒霜，对外宣称死于心脏病」",
        "case": "U1",
    },
    "QC_HEAD_CUT_DAYS": {
        "axis": "head_cut_days_after_death",
        "label": "多侍摩的头被切下的时点",
        "prompt": "多侍摩的头，是在他死后第几天被切下的？（单位：天）",
        "unit": "天",
        "kind": "eq",
        "value": 3,
        "clue": "H43",
        "source_text": "三天",
        "source": "clues.rpy H43（src=六）「多侍摩的头被切下，是在他死去的三天后——不是最近」",
        "case": "U1",
    },

    # ---- U-3 案（静马／湖上）----
    "QC_BOAT_COUNT": {
        "axis": "boat_count",
        "label": "湖上的船总数",
        "prompt": "湖上一共有几艘船？（单位：艘）",
        "unit": "艘",
        "kind": "eq",
        "value": 3,
        "clue": "H46",
        "source_text": "三艘",
        "source": "clues.rpy H46（src=七）「船有三艘：一号船有破洞无法使用，尸体在二号船；香月与麦卡托乘三号船」",
        "case": "U3",
    },

    # ---- 悬置物（原作明示、但永不回收——只作"可计算的量"用）----
    "QC_WILL_DAYS": {
        "axis": "will_open_days",
        "label": "遗嘱规定的开封期限",
        "prompt": "遗嘱规定在他死后多少天才可开封？（单位：天）",
        "unit": "天",
        "kind": "eq",
        "value": 50,
        "clue": "U102",
        "source_text": "五十天",
        "source": "clues.rpy U102（src=三）「祖父的遗嘱要在他死后再过五十天才能开封」",
        "case": "U3",
    },

    # ---- 2026-10-03 第一批扩量（决策文档 · 分批铺开）----
    #   ⛔ 全部为「单值确定、可从已持线索推出」的量；⛔ 不碰 P 系列（P 反证为定性/结构性）。
    #   ⚠️ 设计自知（决策文档 §三）：这些量多为「确认读法」而非「算术推理」——
    #     答案就写在已持线索里；且锁卡与 drive 持有要求**冗余**（卡能否被驳回本就要求
    #     持有该线索）。故本批的价值＝让玩家**主动读出那个数**，而非新增关卡。
    "QC_DOOR_FINGERPRINTS": {
        "axis": "door_fingerprint_persons",
        "label": "门把手新指纹的人数",
        "prompt": "门扉内外把手上，留下新指纹的人有几个？（单位：人）",
        "unit": "人",
        "kind": "eq",
        "value": 2,
        "clue": "H23",
        "source_text": "伊都、有马",
        "source": "clues.rpy H23（src=三）「门扉内外把手新指纹仅伊都、有马。」",
        "case": "U1",
    },
    "QC_JINSHO_TIME": {
        "axis": "jinsho_time_hour",
        "label": "锦书约定的时刻",
        "prompt": "锦书上约定的见面时刻是几点？（单位：时）",
        "unit": "时",
        "kind": "eq",
        "value": 2,
        "clue": "H52",
        "source_text": "2点",
        "source": "clues.rpy H52（src=五）「…「2点」（平假名 2じ）＋「秘密」——左手拙字。」",
        "case": "U5",
    },
    "QC_TWIN_COUNT": {
        "axis": "twin_count",
        "label": "赤色春衫的遇害者人数",
        "prompt": "湖心小船上，身着赤色春衫的遇害者有几人？（单位：人）",
        "unit": "人",
        "kind": "eq",
        "value": 2,
        "clue": "H45",
        "source_text": "二人",
        "source": "clues.rpy H45（src=七）「双胞胎二人皆穿赤色春衫，仿佛没有了头的日本人偶…」",
        "case": "U5",
    },
}


# ----------------------------------------------------------------------------
# 已登记判定轴白名单（⛔ 引擎只在白名单内作答；不在表内 → insufficient）
# ----------------------------------------------------------------------------
define QUANT_AXES = {
    "itto_cut_delay_minutes": "QC_ITTO_CUT_DELAY",
    "death_minute_from_midnight": "QC_DEATH_WINDOW",
    "storage_visits_per_day": "QC_STORAGE_VISITS",
    "poison_months": "QC_POISON_MONTHS",
    "head_cut_days_after_death": "QC_HEAD_CUT_DAYS",
    "boat_count": "QC_BOAT_COUNT",
    "will_open_days": "QC_WILL_DAYS",
    # 2026-10-03 第一批扩量
    "door_fingerprint_persons": "QC_DOOR_FINGERPRINTS",
    "jinsho_time_hour": "QC_JINSHO_TIME",
    "twin_count": "QC_TWIN_COUNT",
}


# ----------------------------------------------------------------------------
# 「量钥匙」登记表（P0-B 接线 · 2026-10-03）
# ----------------------------------------------------------------------------
# ★ 它做什么：让「**自己算对了**」成为**否掉某张卡的前提**——这才是本书定量反证
#   的真实用法（猪蹄计数把大门的水车假说算死）。此前 P0-B 只做了"填数回三态"，
#   与判定链**没有接线**，形同一个零后果计算器。
#
# ⛔⛔ 四条纪律（违反任何一条都会伤到主线或公平性）
#   ① 只锁 **⭕ 伪解答**卡——⛔ 绝不锁 ✅ 正解卡、L3/L4 必需节点（会阻断主线）。
#      探针块 9 会对 nature 逐条断言（含 "⭕" 且不含 "✅"）。
#   ② 被锁的卡，其 `drive` 必须**已含**该量所依托的线索（`clue`）——
#      ⛔ 不得为了让"量钥匙"看起来有用而**凭空造依赖**。探针块 9 逐条断言。
#   ③ 锁**只拦 UI 提交**：不改 `hs_results`、不改层门、不判分；算错**静默**
#      （§0.5 第 0 档）——不提示错在哪、不给答案、不计数显示。
#   ④ 量的**题面与判定**仍全部由 QUANT_CONSTRAINTS 承担；本表只声明"哪张卡认哪把钥匙"。
# ----------------------------------------------------------------------------
define QUANT_CARD_LOCKS = {
    # 「用断头台杀人」——drive 含 H34（伊都双脚是死后三十分钟内被切下的）
    "U1-B2": "QC_ITTO_CUT_DELAY",
    # 「死亡时间被伪造（3:00–3:30 不准）」——drive 含 H06（死亡推定 深夜 3:00–3:30）
    "U1-C4": "QC_DEATH_WINDOW",

    # ---- 2026-10-03 第一批扩锁（决策文档 · 分批铺开）----
    #   全部 ⭕ 伪解答 ＋ drive 必含量化线索；⛔ 不碰 P 系列（🔵 叠加解）。
    #   值多为「确认读法」的琐碎答案（2）——设计自知：锁卡与 drive 持有要求冗余，
    #   价值在让玩家主动读出那个数，而非设关卡（见决策文档 §三）。
    "U1-A4":   "QC_DOOR_FINGERPRINTS",   # 丝线机关说（drive 含 H23）
    "U1-A8":   "QC_DOOR_FINGERPRINTS",   # 延时装置（drive 含 H23）
    "U1-A11":  "QC_DOOR_FINGERPRINTS",   # 凶手仍在室内（drive 含 H23）
    "U1-C3":   "QC_DOOR_FINGERPRINTS",   # 指纹仅二人＝凶手也擦了把手（drive 含 H23）
    "U1-P-01": "QC_DOOR_FINGERPRINTS",   # 外来入侵者说（drive 含 H23）
    "U5-F2":   "QC_JINSHO_TIME",         # 便条是双胞胎之一写的（drive 含 H52）
    "U5-M6":   "QC_TWIN_COUNT",          # 赤色春衫＝有意为之（drive 含 H45）
}


# ----------------------------------------------------------------------------
# 探针自检用：本表应满足的不变量（供 _quant_rebuttal_probe 断言）
#   · 每条 kind ∈ {leq, geq, eq, range}；range 必须有 lo/hi
#   · 每条 clue 必须在 CLUES_H／CLUES_U 中存在
#   · 每条 source_text 必须逐字出现在该 clue 的 text 里（不发明数字）
#   · 每条 axis 必须在 QUANT_AXES 中登记
#   · prompt／label ⛔ 不得含 source_text（不得提前给答案）
#   · 本表不得出现任何"正确值"以外的解释性答案文本
# ----------------------------------------------------------------------------
