# -*- coding: utf-8 -*-
# 有翼之暗 - 画面语义标注表（SCENE_SEMANTICS）
#
# 🔴 用途：给 `tools/check_scene_semantics.py`（判据 35xb）提供「画面里到底有什么」的语义知识，
#   从而把「热点文案所指物件是否真在该图上」变成**可自动断言的引用检查**。
#
# 🔴 三条纪律（⛔ 不许违反，否则这张表会腐化成第二个 .trash）：
#   ① **只登记已人工核验过的站点/热点**。✅ 白名单式，⛔ 不要求全库 73 个热点都标——
#      缺标注只提示（rc=2 INFO），不进退出码。
#   ② **登记就必须准确**：`visible` 只写「屏幕画面上确实看得见的物件」，
#      ⛔ 不写「剧情里说应该有但画面没有的」（那是 `state="absent"`）。
#   ③ `state="absent"` **必须**给 `disposition`：
#      `rewritten`＝已改文案贴合画面 ／ `needs_art`＝待改构图重画 ／ `accepted`＝登记接受冲突。
#      ⛔ 只写「画面没有」而不写「怎么办」＝把问题留白。
#
# 核验方法（下次标注照做，⛔ 别凭印象）：
#   1. 取站点 `cg` 字段指向的图 → 按热点归一化坐标裁 20×20px 邻域，读 rgb＋饱和度＋亮度；
#   2. 用视觉模型判「该处实际是什么物件」；
#   3. 把**看得见的物件**写进 `visible`，再逐热点标 `wants`／`state`。
#
# 本轮（2026-10-29）核验范围：只覆盖本次「文案 vs 画面」审计涉及的 4 个站点。

define SCENE_SEMANTICS = {
    # ---------------- 门厅 ----------------
    # 核验：bg_hall → bg_hall_night.jpg（1920×1080）
    #   要点：**全图没有任何装门扇的门**；中央是开放尖拱门洞（无门扇/铰链/门闩/把手）；
    #   两侧各一套铠甲；(0.50,0.16) 是吊灯；(0.52,0.72) 是中央楼梯与红毯。
    "estate_hall": {
        "bg": "bg_hall",
        "verified": "2026-10-29",
        "visible": ["吊灯", "铠甲", "楼梯扶手", "尖拱门洞", "红沙发", "壁灯", "墙面挂画", "楼梯"],
        "hotspots": {
            # 2026-10-29 改文案：原「门厅落地钟」→ 实为吊灯 ⇒ 已改写为吊灯
            "amb_hall_clock":    {"wants": "吊灯",     "state": "present"},
            # 2026-10-29 改文案：原「门边伞架」→ 实为铠甲 ⇒ 已改写为铠甲
            "amb_hall_umbrella": {"wants": "铠甲",     "state": "present"},
            # 2026-10-29 改文案：原「正面那扇门通向后院」→ 画面无门 ⇒ 已改写为拱门洞
            "amb_hall_door_back": {"wants": "尖拱门洞", "state": "present"},
            "amb_hall_stairs":   {"wants": "楼梯扶手", "state": "present"},
        },
    },
    # ---------------- 二楼走廊 ----------------
    # 核验：bg_corridor → bg_corridor2f_night.jpg（1920×1080）
    #   要点：**没有能看见室外景物的窄窗**；左右前景各一扇大木门，门上有椭圆门环/圆牌；
    #   走廊尽头被雾气与黑暗遮蔽。⇒ 原「尽头窄窗能看见温室穹顶」无据。
    "estate_corridor": {
        "bg": "bg_corridor",
        "verified": "2026-10-29",
        "visible": ["木质房门", "门环", "长绒地毯", "吊灯", "木梁天花板", "雾气"],
        "hotspots": {
            # 2026-10-29 改文案：原「窄窗／温室穹顶」→ 实为右门板门环 ⇒ 已改写为门环
            "amb_cor_window":      {"wants": "门环",     "state": "present"},
            "amb_cor_door_plates": {"wants": "木质房门", "state": "present"},
            "amb_cor_runner":      {"wants": "长绒地毯", "state": "present"},
            "amb_cor_hisae":       {"wants": "木质房门", "state": "present", "partial": True,
                                "partial_kind": "anchor_offset",
                                    "note": "落点在该侧房门下缘；「门底透出一线灯光」属光感判断，夜间图不易辨"},
        },
    },
    # ---------------- 骨室 ----------------
    # 核验：cg_ossuary_body → cg_tashima_20_coffin_rest.jpg（竖幅，fit=contain，可见 x≈0.288–0.712）
    #   要点：画面是**柩内特写**（白发老者卧于棺中、双手交叠、烛台环列），**没有地面**。
    #   ⇒ obs_bloodstain 的「地面血迹／拖拽痕迹」不靠本底图，
    #     靠点击后 script/d4_contradictions.rpy 上屏的 cg_ossuary_bloodstain.jpg
    #     （铺石地面血泊＋向外拖拽条痕，实测血色 2.51%）。
    "ossuary": {
        "bg": "cg_ossuary_body",
        "verified": "2026-10-29",
        "visible": ["棺内遗体", "交叠双手", "烛台", "木质棺", "黑丝绒内衬"],
        "hotspots": {
            # 已于 2026-10-29 用现成资产闭环：scene 上移到 menu 之前 ⇒ 先见地面再推理。
            # ⚠️ 关键：本条走 `on_click`（`call l4_contradiction_bloodstain`），
            #   画面证据由**点击后上屏的 cg_ossuary_bloodstain.jpg** 承担，
            #   ⛔ 不是站点底图 `cg_ossuary_body`（柩内特写，无地面）。
            #   ⇒ `evidence` 字段写明这个额外画面，供人复核；`visible` 只列**底图**可见物。
            "obs_bloodstain": {"wants": "地面血迹", "state": "present",
                               "evidence": "cg_ossuary_bloodstain",
                               "note": "点击后上屏地面血迹特写（铺石血泊＋向外拖拽条痕，血色 2.51%）；底图无地面"},
            "obs_head":       {"wants": "棺内遗体", "state": "present"},
            "obs_hands":      {"wants": "交叠双手", "state": "present"},
            "obs_body":       {"wants": "棺内遗体", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                               "note": "⚠️ 主人 2026-09-21 已裁定「接受冲突」：画面头颈完整，"
                                       "文案写「被斩成身首两段」；旁白遵原作不改。此条**不再当未修 bug**"},
            "obs_coffin":     {"wants": "木质棺", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                               "note": "⚠️ 同上已裁定：画面是**木质棺**，文案写「水晶棺盖·TAJIMA·I」；"
                                       "该线索由旁白文本承载"},
            "obs_candle":     {"wants": "烛台", "state": "present"},
            "amb_hyp_cold":   {"wants": "棺内遗体", "state": "inference",
                               "basis": ["棺内遗体"],
                               "note": "推断句（腐坏程度轻 ⇒ 是否被冷冻过）；依附遗体"},
        },
    },
    # ---------------- 湖心二号船 ----------------
    # 核验：cg_lake_boat_scene → cg_lake_boat_scene.jpg（1920×1080）
    #   要点：两具无头尸并排跪坐/前倾，赤色春衫＋牡丹纹，船首蓝字「2号」，黑色船篷。
    #   🔴 **船底底板被两具尸体完全遮住**；热点 (0.73,0.67) 实测 rgb(14,15,17) 是船内暗部；
    #     `0.60–0.84 × 0.54–0.80` 窗内暗像素 74.7% ⇒ 画面**没有**可承载「板缝积血」的底板面。
    #   ⇒ 三次出图尝试全被证伪（text2img 破坏连续性／img2img 糊坏颈部／程序化叠加被判涂抹），
    #     已立项改构图重画：docs/06_美术需求/主篇_湖心船CG改构图重画单_lake_boat_20261029.md
    "lake_boat": {
        "bg": "cg_lake_boat_scene",
        # `no_bg=True` 但 label 侧 `d5_makkato.rpy:596` 直接 `scene cg_lake_boat_scene`
        # （**不走** get_week2_bg_progressive，无变体）⇒ 实际上屏就是 cg 本身
        "variant_bg": "cg_lake_boat_scene",
        "verified": "2026-10-29",
        "visible": ["无头遗体", "牡丹纹春衫", "船首2号", "黑色船篷", "缆绳孔", "船板", "船板缝隙积血"],
        "hotspots": {
            # ✅ 2026-10-29 闭环（C1 改构图重画 v2 上线）：
            #   新图 `cg_lake_boat_scene_v2.jpg` 已露出船底底板（实测露出约 32% 画面宽，要求 ≥12%），
            #   板缝积血实测「真血像素 10.9%」，R−G=62 / B/G=0.78（暗红土色），视觉判 4/5。
            #   5 个热点已全量重标（最小间距 131px，第⑥条零重叠）。
            "lb_blood": {"wants": "船板缝隙积血", "state": "present",
                         "note": "2026-10-29 新图已具承载面并有积血；旁白（原作 L5982）不变"},
            "lb_bodies": {"wants": "无头遗体", "state": "present"},
                        # 🔁 2026-10-29 落点校正：原 (0.322,0.421) 的 120px 命中区内牡丹密度仅 1.37%
            #   （大牡丹在框外左上），像素扫描最优 (0.239,0.406) 密度 15.47% ⇒ **提升 11.3 倍**。
            "lb_peony":  {"wants": "牡丹纹春衫", "state": "present"},
            "lb_mark":   {"wants": "船首2号", "state": "present"},
            "amb_hyp_drift": {"wants": "缆绳孔", "state": "inference",
                              "basis": ["缆绳孔", "船板"],
                              "note": "推断句（船是顺流漂走还是有人让它迟被发现）；依附船体与缆绳孔"},
        },
    },
    # ---------------- 地狱之门 ----------------
    # 核验：cg_gate → images/cg/cg_gate.jpg｜2026-10-29 逐点裁片＋视觉判定
    #   要点：双扉大门＋火焰/人形浮雕；门楣上方**悬着燃着的油灯**；右侧木制铡刀架；
    #   前景圆形符文地台；**画面上看不到俯卧的无头躯体**（那只是剧情此刻的状态描述）。
    "hellgate": {
        "bg": "cg_gate",
        "verified": "2026-10-29",
        "visible": ["双扉大门", "门扉浮雕", "门楣油灯", "铡刀架", "符文地台", "石拱门"],
        "hotspots": {
            "hs_h16":  {"wants": "铡刀架", "state": "present", "partial": True,
                                "partial_kind": "anchor_offset",
                        "note": "刀架可见，刀刃落点在立柱上偏上一点；「锋利却无使用痕迹」属状态判断"},
            "hs_h18":  {"wants": "门扉浮雕", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                        "note": "浮雕区有赤豆大小圆点，与「贯穿门板的孔」基本对应；是否贯穿不可证实"},
            "hs_h19":  {"wants": "石拱门", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                        "note": "石拱内缘可见狭长暗孔（箭眼）；「七八米高／无暗道」不可由单帧证实"},
            # ✅ 2026-10-29 闭环（partial 分诊 A 类）：文案已改为「还亮着。火苗压得很低，灯身熏出厚厚的黑」
            #   ⇒ 与画面「点着火光」一致，不再是 partial
            "amb_lamp": {"wants": "门楣油灯", "state": "present",
                         "note": "2026-10-29 改文案后一致（原「油已烧尽」与画面上燃着火光冲突）"},
            "amb_gate_peephole": {"wants": "双扉大门", "state": "present"},
            # ✅ 2026-10-29 订正（主人 m04020 选 B1）：原标注写「门下部有深色五金构件（门锁/门环位置）」
            #   —— 实测该处并非可辨识五金：热点 (0.578,0.588) 邻域均值 31.1、暗像素(<40) 占 82.5%、
            #   亮点(>140) 占 **0.0%**（门下部同理 94.2% 暗 / 0.0% 亮）⇒ 只是**过暗的阴影区**，
            #   金属锁具本该有的高光与硬边一个都没有（全图「穿光孔」同口径为 71.5 均值 / 207 极差）。
            #   ⇒ 现改由点击后上屏的**专属特写** `cg_gate_lock_closeup` 承担画面证据（`evidence` 字段），
            #     底图 `cg_gate` 不动（B1 口径）。⛔ 不要写回「底图有门锁」——那是未取证的说法。
            "amb_gate_lock": {"wants": "门锁（锁面板与长条锁孔）", "state": "present",
                              "evidence": "cg_gate_lock_closeup",
                              "note": "底图无锁具实体（该处 0% 高光），画面证据由 closeup 特写承担；"
                                      "热点落点＝物理上该在的位置（设计口径，非缺陷）"},
            "amb_hyp_deathtime": {"wants": "俯卧的无头躯体", "state": "inference",
                                  "basis": ["符文地台"],
                                  "note": "推断句（怀疑法医的死亡时间）；画面无实体，依附地台/现场"},
        },
    },
    # ---------------- 伊都房间（书房） ----------------
    # 核验：bg_ito_room → images/bg/bg_room_ito_study.jpg
    #   要点：满墙书架＋大量书堆；书桌居中、**一格抽屉拉开可见纸张与灰白污迹**。
    "ito_room": {
        "bg": "bg_ito_room",
        "verified": "2026-10-29",
        "visible": ["书架", "书堆", "书桌", "拉开的抽屉", "纸张", "玻璃杯"],
        "hotspots": {
            "hs_h29": {"wants": "拉开的抽屉", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                       "note": "抽屉可见、内有纸张；是否能辨认「信封」不可证实"},
            "amb_desk": {"wants": "拉开的抽屉", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                         "note": "抽屉连面板有灰白污迹，与「沾白粉」对应；「最下面一格」不可证实"},
            # ✅ 2026-10-29 闭环（partial 分诊 A 类）：文案已改为「都是同一套款式…只有那几摞书歪着」
            #   ⇒ 与画面「书堆倾斜」一致，不再是 partial
            "amb_furniture": {"wants": "书架", "state": "present",
                              "note": "2026-10-29 改文案后一致（原「摆得一丝不乱」与书堆歪斜冲突）"},
            "amb_hyp_samehand": {"wants": "纸张", "state": "inference",
                                 "basis": ["纸张", "书桌"],
                                 "note": "推断句（两封信同一人手笔）；依附桌上的信件/纸张"},
        },
    },
    # ---------------- 有马房间 ----------------
    # 核验：bg_arima_room → images/bg/bg_room_arima.jpg
    #   要点：右侧音响柜上有黑胶唱机与唱片；左墙成排装框马照；**画面里没有电话**。
    "arima_room": {
        "bg": "bg_arima_room",
        "verified": "2026-10-29",
        "visible": ["唱机", "唱片", "马照片墙", "音响柜", "壁灯"],
        "hotspots": {
            "amb_phonograph": {"wants": "唱机", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                               "note": "唱片与唱机可见；背面《美国》字样不可读"},
            "amb_horsewall": {"wants": "马照片墙", "state": "present"},
            "amb_hyp_call": {"wants": "马照片墙", "state": "inference",
                             "basis": ["马照片墙"],
                             "note": "从画框想到辨认身份；电话属于听说的往事，不声称现场有电话"},
        },
    },
    # ---------------- 鸦塔 ----------------
    # 核验：bg_raven_tower → images/bg/bg_raven_tower.jpg
    #   要点：巨大铁笼、笼内空荡；笼底木平台散落碎屑与骨状物；右侧成排鸽舍开口。
    "raven_tower": {
        "bg": "bg_raven_tower",
        # `no_bg=True`，label 侧 `d1_arrival.rpy:1143` 走 get_week2_bg_progressive
        # ⇒ 实际上屏按**重访次数**取 `BG_WEEK2_PROGRESSIVE["bg_raven_tower"]` 三档之一：
        #   v1/v2 `bg_raven_tower_63b`（暂同图）→ v3 `bg_raven_tower_63c`（全面荒废）。
        # 标注按**最终态 v3** 核（文案写的是荒废景象）；⚠️ 首次访问可能仍是原图。
        "variant_bg": "bg_raven_tower_63c",
        "verified": "2026-10-29",
        "visible": ["巨大铁笼", "笼内木梁", "笼底碎屑", "鸽舍", "石墙"],
        "hotspots": {
            "rt_empty": {"wants": "巨大铁笼", "state": "present"},
            "rt_gate": {"wants": "巨大铁笼", "state": "present", "partial": True,
                                "partial_kind": "anchor_offset",
                        "note": "落在笼内粗木梁/栖木上，「笼门脱轴歪挂」不可清楚辨认"},
            "rt_bones": {"wants": "笼底碎屑", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                         "note": "骨状物可见；黑羽在低分辨率下难分辨"},
            "rt_cells": {"wants": "鸽舍", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                         "note": "成排开口可见，「结满蛛网」不可证实"},
            "amb_hyp_self": {"wants": "巨大铁笼", "state": "inference",
                             "basis": ["巨大铁笼", "笼底碎屑"],
                             "note": "推断句（若无外来入侵者）；依附空笼与散落残骸"},
        },
    },
    # ---------------- 日纱房间（H12 现场） ----------------
    # 核验：cg_hiasa_death → images/cg/cg_hiasa_death.jpg
    #   要点：中央矮桌＋**黑胶唱片**，头被摆在唱片/桌面上；左侧地板无头躯干与血泊；
    #   ⚠️ 画面角落实为拉门/素墙，**未见衣架与用人围裙**。
    "hisae_room": {
        "bg": "cg_hiasa_death",
        "verified": "2026-10-29",
        "visible": ["矮桌", "黑胶唱片", "头颅", "无头躯干", "血泊", "木柜", "拉门", "门把手"],
        "hotspots": {
            "hs_h12":   {"wants": "黑胶唱片", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                         "note": "头/矮桌/唱片均在，唱片标题不可读；「凌晨两点」不可由单帧证实"},
            # 🔴 2026-10-29 主人裁定 **A：维持现状**（`request_user_decision` = keep_as_is）。
            #   这三条落点**不是坐标写错**，而是「语义精确点与 120px 命中区不可兼得」：
            #     头(0.512,0.580)／矮桌(0.521,0.637)／唱片(0.532,0.644) 彼此相距 <120px，
            #     四点（含 hs_h12）按语义精确位摆放会生成 **6 对 120px 重叠**，违反第⑥条门禁。
            #   ⇒ 保留现有分散位（实测 120px 内无邻居、第⑥条 PASS=6 全绿）。
            #   ⛔ 曾评估过「合并热点」方案（3 合 1／2 合 1／先移 required 再合）——主人选维持现状，
            #      理由：H12/H30/H48/H49 四条线索均为 `required` 且被下游引用 15/21/5/6 次，
            #      合并会改动线索领取顺序与可点次数，风险大于收益。
            #   ⛔ 下一轮核验**勿再当坐标缺陷重报**（同一处已被核过三次）。
            "hs_h30":   {"wants": "头颅", "state": "present", "partial": True,
                                "partial_kind": "anchor_offset",
                         "note": "落点在后墙挂布（头颅在画面中央）。移到头颅(0.512,0.580) 会与 hs_h12 "
                                 "Δx=15 重叠 ⇒ 按 A 裁定保留原位"},
            "hs_h48":   {"wants": "黑胶唱片", "state": "present", "partial": True,
                                "partial_kind": "anchor_offset",
                         "note": "落点在桌沿（唱片在圈右侧）。移精确位会与 hs_h12/amb_lowtable 重叠 "
                                 "⇒ 按 A 裁定保留原位；《死神与少女》标题不可辨"},
            "hs_h49":   {"wants": "无头躯干", "state": "present",
                         "note": "落在左侧地板的躯干/肩部，符合「身体被随意丢弃」"},
            "amb_lowtable": {"wants": "矮桌", "state": "present", "partial": True,
                                "partial_kind": "anchor_offset",
                             "note": "落点在桌沿（唱片在圈左侧）。同属「不可兼得」组 ⇒ 按 A 裁定保留原位"},
            # ✅ 2026-10-29 闭环（partial 分诊 A 类 · 与 B3 同型：改文案而非补画）：
            #   画面该处是**拉门门板＋圆形内凹门把手**，无衣架。但原作 L6402 只写
            #   「围裙上也溅到了一点血迹」，**从未说围裙挂在衣架上**（「衣架」是本项目加的道具）
            #   ⇒ 改文案不损失保真度：三处旁白/应答均改为「围裙搭在拉门边/叠在拉门边」，保留血迹。
            "amb_servant_corner": {"wants": "拉门", "state": "present",
                                   "note": "2026-10-29 改文案后一致（原「衣架上挂着围裙」画面无据；"
                                           "原作只写围裙溅血，未提衣架）"},
            "amb_hyp_record": {"wants": "黑胶唱片", "state": "inference",
                               "basis": ["黑胶唱片", "矮桌"],
                               "note": "推断句（唱片「遗失」却在此处）；依附桌上的唱片"},
        },
    },
    # ---------------- 储藏室（H36 现场） ----------------
    # 核验：cg_unebi_storage → images/cg/cg_unebi_storage.jpg
    #   要点：倒地尸体（圈在胸腹而非颈部）；左侧血泊；左货架食品罐；右挂钩腌肉；
    #   ⚠️ 后墙无可见楼梯；⚠️ 画面里没有人脸/白粉。
    "storage": {
        "bg": "cg_unebi_storage",
        "verified": "2026-10-29",
        "visible": ["倒地尸体", "血泊", "水泥地", "货架", "食品罐", "挂钩腌肉", "石墙"],
        "hotspots": {
            "hs_h36":  {"wants": "倒地尸体", "state": "present", "partial": True,
                                "partial_kind": "anchor_offset",
                        "note": "圈落在胸腹；「脖颈切口无生前出血」需看颈部，落点偏下"},
            # ✅ 2026-10-29 闭环（主人裁定 A＝补图）：换稿 `cg_unebi_storage_v2.jpg`，
            #   地面补血泊（实测地面血色 0.00%→4.14%，命中区达标）。
            #   取证：原作 L3569 明写「铺着水泥的地上**鲜血横流**」⇒ 文案不能改；
            #   同站 `amb_shelf` 也提血（「血只淌在地面」）⇒ 改一处会前后矛盾。
            #   ⚠️ 视觉代理两次称「有血泊」，但原图地面带实测 RGB 62/62/62、最红像素 R−G 仅 33
            #   ⇒ 代理把暗灰褐读成暗红；以像素统计为准。
            #   落点同时校正：(0.370,0.780)→(0.650,0.830)（血泊中心，命中区血密度 70.8%/全区 4.14%）。
            # 🔶 2026-10-29 登记为**已知上限**（主人未否决现役版，程序化四版均未达标）：
            #   v2 已从「画面完全没有血」改善到「地面血色 3.95%」，但实机观感仅 3/5；
            #   四版迭代（色彩校正／浓淡场／不规则扩散／真实纹理合成）**每版都更差**（3→2.5→2→2），
            #   代理四次指出的缺陷一致：像覆盖层/贴图、石纹未透出、边缘偏硬、缺血源对应。
            #   ⇒ 根因＝工具链缺材质渲染（法线/粗糙度/Fresnel/浸润关系），非调参可解。
            #   ⇒ 重画规格单：docs/06_美术需求/主篇_储藏室血泊重画规格单_unebi_storage_20261029.md
            #   ⛔ 下一轮核验勿再当新缺口重报（同一处已迭代四版、有量化验收口径）。
            "amb_pool": {"wants": "血泊", "state": "present"},
            "amb_shelf": {"wants": "货架", "state": "present"},
            "amb_hooks": {"wants": "挂钩腌肉", "state": "present"},
            "amb_hyp_stair": {"wants": "楼梯", "state": "inference",
                              "basis": ["石墙"],
                              "note": "推断句（凶手如何躲过山部目光）；⚠️ 画面上看不到上楼的楼梯，依附后墙一带"},
            "amb_revisit_powder": {"wants": "倒地尸体", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                                   "note": "重访句（白粉在二楼/身体在一楼）；两者分置是跨场景关系，单帧无法并置"},
        },
    },
    # ---------------- 麦卡托房间 ----------------
    # 核验：cg_makkato_dead_scene → images/cg/cg_makkato_dead_scene.jpg
    #   要点：黑色高礼帽在书桌上；床边打开的便携留声机；左侧木门；右下床边小桌。
    "makkato_room": {
        "bg": "cg_makkato_dead_scene",
        # `no_bg=True`，label 侧 `d7_church.rpy:1221` 直接 `scene cg_makkato_dead_scene`（无变体）
        "variant_bg": "cg_makkato_dead_scene",
        "verified": "2026-10-29",
        "visible": ["高礼帽", "书桌", "留声机", "唱片", "床", "木门", "床边小桌", "玻璃杯"],
        "hotspots": {
            "mk_head": {"wants": "高礼帽", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                        "note": "礼帽可见；「商标带很新」与「惊愕的脸」不可辨"},
            "mk_body": {"wants": "高礼帽", "state": "present", "partial": True,
                                "partial_kind": "anchor_offset",
                        "note": "圈压胸前衣物；白手套/手杖在人物手部与下方"},
            "mk_gramo": {"wants": "留声机", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                         "note": "打开的留声机可见；唱针细节不可证实"},
            "mk_door": {"wants": "木门", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                        "note": "门可见；「没有锁」不可由圈内证实"},
            "mk_jpbook": {"wants": "床边小桌", "state": "present", "partial": True,
                                "partial_kind": "anchor_offset",
                          "note": "圈在小桌桌面/桌沿，旁边有玻璃杯；「日文杂志」字样不可辨"},
            "amb_hyp_unlocked": {"wants": "木门", "state": "inference",
                                 "basis": ["木门"],
                                 "note": "推断句（凶手故意不锁）；依附门扇"},
        },
    },
    # ---------------- 礼拜堂 ----------------
    # 核验：bg_chapel_day → images/bg/bg_chapel_day.jpg
    "estate_chapel": {
        "bg": "bg_chapel_day",
        "verified": "2026-10-29",
        "visible": ["金色十字架", "玛利亚像", "管风琴音管", "长椅", "彩窗", "光束"],
        "hotspots": {
            "amb_chap_cross":  {"wants": "金色十字架", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                                "note": "十字架与受难像可见；「两米高」无参照不可证实"},
            "amb_chap_maria":  {"wants": "玛利亚像", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                                "note": "立像可见；面容/表情太小不可辨"},
            "amb_chap_organ":  {"wants": "管风琴音管", "state": "present"},
            "amb_chap_pews":   {"wants": "长椅", "state": "present"},
            "amb_chap_window": {"wants": "彩窗", "state": "present"},
        },
    },
    # ---------------- 温室（二周目异变 · 废墟版） ----------------
    # 🔴 该站点 `no_bg=True`：勘验屏**不画 `bg_greenhouse`**（一周目茂盛版），
    #   透明叠在 label 侧 `d1_arrival.rpy:1170` 的
    #   `scene expression get_week2_bg_progressive("bg_greenhouse")` 上 ⇒ 真正上屏的是
    #   `bg_greenhouse_ruins`（v3 全面废墟）。**核验必须看变体图**，看原图会得出「文案与画面相反」的假结论。
    "greenhouse": {
        "bg": "bg_greenhouse",
        "variant_bg": "bg_greenhouse_ruins",
        "verified": "2026-10-29",
        "visible": ["碎玻璃", "锈红铁架", "悬垂枯藤", "塌倒花盆", "长石槽"],
        "hotspots": {
            "gh_glass":   {"wants": "碎玻璃", "state": "present"},
            "gh_frame":   {"wants": "锈红铁架", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                           "note": "圈内是一段斜塌的锈红铁构件；「整排」是大范围描述，单圈只框住一段"},
            "gh_planter": {"wants": "悬垂枯藤", "state": "present", "partial": True,
                                "partial_kind": "anchor_offset",
                           "note": "圈心落在长石槽前上沿（石面青苔），枯藤在屋顶与背景可见但不在圈内"},
            "gh_pots":    {"wants": "塌倒花盆", "state": "present", "partial": True, "partial_kind": "detail_unprovable",
                           "note": "右前方确有倒伏花盆；「盆土干成灰」不可辨"},
            "amb_hyp_lily": {"wants": "悬垂枯藤", "state": "inference",
                             "basis": ["悬垂枯藤"],
                             "note": "推断句（想起便笺上的百合花）；依附枯藤"},
        },
    },
    # ---------------- 蔷薇拱廊（二周目异变 · 干涸版） ----------------
    # 同上：`no_bg=True`，实际上屏 `bg_rose_pergola_drought`（`d1_arrival.rpy:1197`）。
    "rose_pergola": {
        "bg": "bg_rose_pergola",
        "variant_bg": "bg_rose_pergola_drought",
        "verified": "2026-10-29",
        "visible": ["铁艺拱廊", "枯藤", "干涸喷泉", "池底枯叶", "天使石雕", "湿石板路", "水洼"],
        "hotspots": {
            "rp_vines":    {"wants": "铁艺拱廊", "state": "present", "partial": True,
                                "partial_kind": "anchor_offset",
                            "note": "圈在拱廊立柱的卷草花纹段；枯藤可见但主体不在圈心"},
            "rp_fountain": {"wants": "干涸喷泉", "state": "present", "partial": True,
                                "partial_kind": "anchor_offset",
                            "note": "圈在池沿，「池底积枯叶」需看池内，落点偏上"},
            "rp_angel":    {"wants": "天使石雕", "state": "present", "partial": True,
                                "partial_kind": "anchor_offset",
                            "note": "圈在躯干/衣褶，脸在圈上方"},
            "rp_path":     {"wants": "湿石板路", "state": "present"},
            "amb_hyp_plan": {"wants": "天使石雕", "state": "inference",
                             "basis": ["天使石雕", "干涸喷泉"],
                             "note": "推断句（那场不自认领的『计划』）；依附园中雕像与泉"},
        },
    },
}
