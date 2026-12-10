# ============================================================================
# systems/gallery.rpy —— CG 鉴赏 + 音乐鉴赏 + 章节标题过渡
# ----------------------------------------------------------------------------
# 归属：engineering-lead（UI 逻辑层）
# 依据：design/art-bible/v3.6_phase4_UI总设计_20260912.md §1.6 / §1.7 / §1.9
# 铁律：不显示总数、不写"未解锁"、解锁靠 persistent
# ============================================================================
init offset = -1

## ===========================================================================
## 解锁追踪（persistent）
## ===========================================================================
init python:

    # 默认解锁集为空；首次启动后由 unlock_cg / unlock_music 累积写入
    # ⚠ persistent 属性首次访问自动创建为 None，必须用 isinstance 检查
    if not isinstance(persistent.unlocked_cg, dict):
        persistent.unlocked_cg = {}
    if not isinstance(persistent.unlocked_music, dict):
        persistent.unlocked_music = {}

    # ---- CG 目录（按章节分组）----
    # 每条：(cg_id, 显示名, 章节标记, 图片路径)
    CG_CATALOG = {
        # ---- 场景 CG（1920×1080 横版）----
        "cg_arrival_wide":       ("苍鸦城的黄昏",     "第一日",  "cg_arrival_wide.jpg"),
        "cg_dawn_wide":          ("十二月的清晨",     "第六日",  "cg_dawn_wide.jpg"),
        "cg_hall":              ("门厅大厅",         "第一日",  "cg_hall.jpg"),
        "cg_gate":              ("地狱之门",         "第一日",  "cg_gate.jpg"),
        "cg_ossuary_open":      ("置棺室",           "第四日",  "cg_ossuary_open.jpg"),
        "cg_ossuary_body":      ("棺中的头",         "第四日",  "cg_tashima_20_coffin_rest.jpg"),   # 🔁 2026-09-21 换稿：逻辑名不变、文件名改挂 v7 黑血版；旧断头稿归档 design/art_backup/
        "cg_ossuary_bloodstain":("血迹的形态",       "第四日",  "cg_ossuary_bloodstain.jpg"),  # L4 二周目深层矛盾捕捉·骨室血迹对比特写（2026-09-22 接入）
        "cg_arima_scene":       ("安明案件",         "第一日",  "cg_arima_scene.jpg"),
        # ✅ 2026-09-20 主人裁定：cg_lake_boat 灰档保留（过渡态）。d5 湖场景已改走 cg_lake_boat_scene（:33），
        #   本条剧本已无 unlock → 玩家永远灰档；窄图文件仍在 images/cg/，图鉴详情页可显示。
        #   未来若要清孤儿，先确认「窄图回廊」不再需要，再删本行。
        "cg_lake_boat":         ("湖心划艇",         "第五日",  "cg_lake_boat.jpg"),
        "cg_lake_boat_scene":   ("湖心二号船",       "第五日",  "cg_lake_boat_scene_v2.jpg"),
        "cg_makkato_lecture":   ("麦卡托的解说",     "第七日",  "cg_makkato_lecture.jpg"),
        "cg_makkato_chapel":    ("麦卡托·礼拜堂",     "第六日",  "cg_makkato_chapel.jpg"),
        "cg_makkato_hall":      ("麦卡托·会客厅",     "第七日",  "cg_makkato_hall.jpg"),
        "cg_makkato_dead_scene": ("麦卡托的房间",    "第七日",  "cg_makkato_dead_scene.jpg"),
        "cg_church_truth":      ("真相揭示",         "第七日",  "cg_church_truth.jpg"),
        "cg_church_final":      ("闭幕",             "尾声",    "cg_church_final.jpg"),
        # ---- p18「看客」结局 CG（2026-10-10 · 行动后果强化）----
        "cg_p18_spectator":      ("看客",             "尾声",    "cg_p18_spectator.jpg"),
        "cg_p18_spectator_alt1": ("看客·远",          "尾声",    "cg_p18_spectator_alt1.jpg"),
        "cg_p18_spectator_alt2": ("看客·门",          "尾声",    "cg_p18_spectator_alt2.jpg"),
        "cg_p18_spectator_alt3": ("看客·近",          "尾声",    "cg_p18_spectator_alt3.jpg"),
        # ---- P0-G 物证特写插镜（2026-09-19）----
        "cg_ev_two_letters":    ("桌上的两封信",     "序章",    "cg_ev_two_letters.jpg"),
        "cg_ev_orange_pips":    ("酸橙的橘核",       "第一日",  "cg_ev_orange_pips.jpg"),
        "cg_ev_arima_photos":   ("赛马照片墙",       "第一日",  "cg_ev_arima_photos.jpg"),
        "cg_ev_brocade_note":   ("袖兜锦书",         "第五日",  "cg_ev_brocade_note.jpg"),
        "cg_ev_ring_shiitsuki": ("磨平刻字的戒指",   "第六日",  "cg_ev_ring_shiitsuki.jpg"),
        "cg_ev_cleaver_weapon": ("雾绘的砍刀",       "第七日",  "cg_ev_cleaver_weapon.jpg"),
        "cg_ev_queen_book":     ("奎因的文库本",     "第七日",  "cg_ev_queen_book.jpg"),
        "cg_hisae_02_corridor_moonlight":  ("月光走廊",  "第二日", "cg_hisae_02_corridor_moonlight.jpg"),
        "cg_hisae_09_snow_window":         ("雪窗",      "第六日", "cg_hisae_09_snow_window.jpg"),
        "cg_ito_06_night_corridor":        ("夜间走廊",  "第一日", "cg_ito_06_night_corridor.jpg"),
        "cg_ito_unebi_14_argument":        ("畝傍的对质","第一日","cg_ito_unebi_14_argument.jpg"),
        "cg_kane_16_darkroom_kneel":       ("暗室跪坐",  "第二日", "cg_kane_16_darkroom_kneel.jpg"),
        "cg_yugao_01_portrait":            ("夕颜肖像",  "第二日", "cg_yugao_01_portrait.jpg"),
        "cg_yugao_08_rain_corridor_lantern": ("雨夜灯笼","第二日","cg_yugao_08_rain_corridor_lantern.jpg"),
        "cg_yugao_10_snow_black_umbrella":  ("雪夜黑伞","第五日","cg_yugao_10_snow_black_umbrella.jpg"),
        "cg_tashima_kinu_14_first_meeting":("初遇",    "第二日", "cg_tashima_kinu_14_first_meeting.jpg"),
        # 🚫 2026-09-21 起注释：本条与 :31 `cg_ossuary_body` 指向同一文件 cg_tashima_20_coffin_rest.jpg（v7）
        #    → 图鉴会重复展示同一张图；("置棺室","第一日") 名额也已由 :30 cg_ossuary_open 占用。
        #    原 unlock 点 theater_demo_l1_personcg 系不可达选型 Demo，已于 2026-09-21 删除（看板 §一百六十八）；
        #    v7 的图鉴解锁统一由 d4 `cg_ossuary_body`（:31，标签「棺中的头·第四日」）承担。
        #    ⚠️ 恢复条件：仅当本图有了独立于 v7 的素材、且需要单独图鉴条目时再启用。
        # "cg_tashima_20_coffin_rest":      ("置棺室",  "第一日", "cg_tashima_20_coffin_rest.jpg"),
        "cg_arima_twins_17_with_daughters":("双胞胎",  "尾声", "cg_arima_twins_17_with_daughters.jpg"),
        "cg_arima_18_snow_night_return":   ("雪夜归来","第七日", "cg_arima_18_snow_night_return.jpg"),
        # 2026-11-06 补：楼梯平台·绢代肖像（d8_l4_reveal 指认段的「认出这张脸」兑现）。
        #   标签按 §章节标签口径（:386 注释）「内容日」：本图挂点为 d8＝L4 揭示段（非主线日）
        #   ⇒ 归「尾声」，与同段 arima_twins_17 一致。标题过玩家面四不：⛔ 无机制词、⛔ 不剧透
        #   （只写「肖像」，⛔ 不写「绢代」「日纱」，玩家未到 L4 前不该从图鉴读出身份）。
        "cg_kinuyo_stair_portrait":        ("楼梯平台的肖像","尾声", "cg_kinuyo_stair_portrait.jpg"),
        "cg_shizuki_01_cell_kneel":        ("牢房跪坐","第一日", "cg_shizuki_01_cell_kneel.jpg"),  # ⏸ 2026-11-08 素材已备、剧本挂点待接（本轮审计：从未上屏 ⇒ 图鉴永远拿不到）
        "cg_shizuki_02_cell_chains":       ("牢房铁链","第一日", "cg_shizuki_02_cell_chains.jpg"),  # ⏸ 2026-11-08 素材已备、剧本挂点待接（本轮审计：从未上屏 ⇒ 图鉴永远拿不到）
        "cg_shizuki_kinu_15_confrontation":("对质",    "第六日", "cg_shizuki_kinu_15_confrontation.jpg"),  # ⏸ 2026-11-08 素材已备、剧本挂点待接（本轮审计：从未上屏 ⇒ 图鉴永远拿不到）
        "cg_unebi_20_portrait_monologue":  ("畝傍独白","第三日", "cg_unebi_20_portrait_monologue.jpg"),
        # ---- 2026-10-29 nohu_ch10 补图批（2 张 · 该章 CG 密度最低：176 句 / 1 CG）----
        # 标题过玩家面四不：⛔ 无机制词；「殿中的钟」不点破「时间被谁掌管」，留给正文。
        "cg_nohu_makkato_backlit_dusk": ("夕阳下的背影","鸦", "cg_nohu_makkato_backlit_dusk.jpg"),
        "cg_nohu_palace_clock_face":    ("殿中的钟","鸦", "cg_nohu_palace_clock_face.jpg"),
        # ---- 7 张启用素材（2026-10-20 · 主人授权接线；原 cjk_cg_NNN_<日期戳>.png）----
        # ⚠️ 必须进本表：`unlock_cg()` 实现是 `if cg_id in CG_CATALOG` ⇒ 不先进表，
        #   加了 unlock 也**静默无效**、玩家画廊永远看不到（判据 35c／gallery.rpy:141 注释）。
        # 章节标记按其挂点所在日填；标题过玩家面四不（⛔ 无机制词、⛔ 不剧透）。
        "cg_cafe_snow_window":        ("雪窗咖啡",  "第七日", "cg_cafe_snow_window.jpg"),
        "cg_snow_window_hand":        ("窗上的手",  "第七日", "cg_snow_window_hand.jpg"),
        "cg_chapel_altar_candles":    ("祭坛烛火",  "第七日", "cg_chapel_altar_candles.jpg"),
        "cg_corridor_armor_candles":  ("甲胄长廊",  "第一日", "cg_corridor_armor_candles.jpg"),
        "cg_corridor_figure_afar":    ("长廊尽头",  "第三日", "cg_corridor_figure_afar.jpg"),
        "cg_cellar_arch_figure":      ("石拱廊",    "第七日", "cg_cellar_arch_figure.jpg"),
        "cg_lake_fog_boat":           ("雾湖孤舟",  "第五日", "cg_lake_fog_boat.jpg"),
        "cg_ossuary_coffin_vigil":    ("置棺室烛火","第四日", "cg_ossuary_coffin_vigil.jpg"),


        "cg_kirihe_17_gallows_stand":      ("白衣女子",  "第五日", "cg_kirihe_17_gallows_stand.jpg"),
        "cg_kirihe_makkato_19_meeting":    ("会面",    "第五日", "cg_kirihe_makkato_19_meeting.jpg"),
        "cg_shizuma_bath":                 ("浴室·静马","第四日","cg_shizuma_bath.jpg"),
        "cg_horii_kisarazu_03_confrontation":("堀井对质","第四日","cg_horii_kisarazu_03_confrontation.jpg"),
        "cg_kazuki_yugao_13_stair_hand":   ("楼梯之手","第二日","cg_kazuki_yugao_13_stair_hand.jpg"),
        # 2026-09-19 麦卡托登场·走近序列（视频过场后远→近三帧；d5_makkato ch2_d5_arrive）
        "cg_makkato_arrive_01": ("远方的来客",   "第五日", "cg_makkato_arrive_01.jpg"),
        "cg_makkato_arrive_02": ("渐近的身影",   "第五日", "cg_makkato_arrive_02.jpg"),
        "cg_makkato_arrive_03": ("门前驻足",     "第五日", "cg_makkato_arrive_03.jpg"),
        "cg_mansue_kane_05_stereo_dialogue":("立体对话","第二日","cg_mansue_kane_05_stereo_dialogue.jpg"),
        "cg_mansue_08_stair_railing":      ("楼梯扶手","第二日","cg_mansue_08_stair_railing.jpg"),
        # ---- 2026-10-15 补录 B 类 8 张（有 unlock 无条目⇒解锁静默无效，玩家看不到）----
        #    口径：章节标记＝解锁日（§1.6 分类页签语义）；显示名对齐既有条目风格
        "cg_kisarazu_01":   ("木更津",     "序章",  "cg_kisarazu_01.jpg"),   # d0_detective:48 序幕登场
        "cg_kisarazu_02":   ("推理崩塌",   "第四日", "cg_kisarazu_02.jpg"),   # d4_sizuma:1139 开棺证伪
        "cg_sugihiko_01":   ("菅彦",       "第一日", "cg_sugihiko_01.jpg"),   # d1b_ch3:289 菅彦登场
        "cg_mitsue_01":     ("雾绘",       "第二日", "cg_mitsue_01.jpg"),     # d2_encounter:450 雾绘初见
        "cg_arima_03":      ("地毯上的血", "第一日", "cg_arima_03.jpg"),      # d1b_ch3:719 血迹讨论
        "cg_makkato_02":    ("帽檐",       "第五日", "cg_makkato_02.jpg"),    # d5_makkato:476 摩挲帽檐
        "cg_hiasa_03":      ("戒指",       "第六日", "cg_hiasa_03.jpg"),      # d6_kagamigi:333 身份揭示
        "cg_sugihiko_04":   ("溺亡旧案",   "第三日", "cg_sugihiko_04.jpg"),   # d3_amine:1437 旧案揭示
        # ---- 2026-09-20 案发现场CG（美术/CG/案发现场cg 导入）+ 麦卡托客房 ----
        "cg_ito_room_scene":       ("伊都的房间",   "第一日", "cg_ito_room_scene.jpg"),
        "cg_arima_hellgate":       ("地狱之门",     "第一日", "cg_arima_hellgate.jpg"),
        "cg_arima_death":          ("有马之死",     "第一日", "cg_arima_death.jpg"),
        "cg_unebi_storage":        ("畝傍的死状",   "第三日", "cg_unebi_storage_v2.jpg"),
        "cg_makkato_guest_room":   ("麦卡托的客房", "第五日", "cg_makkato_guest_room.jpg"),
        "cg_hiasa_death":          ("日纱之死",     "第六日", "cg_hiasa_death.jpg"),
        "cg_kirie_gallows_scene":  ("雾绘之死",     "第七日", "cg_kirie_gallows_scene.jpg"),
        "cg_sugihiko_cross":       ("菅彦的十字架", "第七日", "cg_sugihiko_cross.jpg"),
        # ---- 2026-11-19 补录 3 张（有 unlock 无条目 ⇒ 解锁静默无效，玩家看不到）；
        #      口径同 2026-10-15 B 类补录：章节＝解锁日、显示名对齐既有条目风格 ----
        "cg_sugihiko_drunk_truth":   ("醉后真言", "第七日", "cg_sugihiko_drunk_truth.jpg"),   # d7_church 丁27
        "cg_makkato_lineage_reveal": ("血脉之名", "第七日", "cg_makkato_lineage_reveal.jpg"),  # d7_church 丁25
        "cg_conclusion_infer_makkato": ("案上推演", "第七日", "cg_conclusion_infer_makkato.jpg"),  # d7_church 丁30
        # ---- L5 重演 CG（2026-09-22 接入，重演 theater_replay 专用）----
        "cg_replay_d1_gate":     ("重演·合门",    "重演", "cg_replay_d1_gate.jpg"),
        "cg_replay_d3_storage":  ("重演·第三日",  "重演", "cg_replay_d3_storage.jpg"),
        "cg_replay_d4_corridor": ("重演·走廊",    "重演", "cg_replay_d4_corridor.jpg"),
        "cg_replay_d5_lake":     ("重演·湖心",    "重演", "cg_replay_d5_lake.jpg"),
        "cg_replay_d6_room":     ("重演·第六夜",  "重演", "cg_replay_d6_room.jpg"),
        "cg_replay_d7_hall":     ("重演·闭幕",    "重演", "cg_replay_d7_hall.jpg"),
        # ---- M11 木更津离开苍鸦城（2026-09-22 接入）----
        "cg_kisarazu_leave_01":  ("木更津离开·雪径背影", "第四日", "cg_kisarazu_leave_01.jpg"),
        "cg_kisarazu_leave_02":  ("木更津离开·苍鸦城远景", "第四日", "cg_kisarazu_leave_02.jpg"),
        # ---- P2 点缀 CG（2026-09-22 接入）----
        "cg_p2_atmo_01_moonlight_blade":    ("月色癫狂",      "第七日", "cg_p2_atmo_01_moonlight_blade.jpg"),
        "cg_p2_atmo_02_hearth_fire":        ("壁炉火光",      "尾声", "cg_p2_atmo_02_hearth_fire.jpg"),
        "cg_p2_atmo_03_snow_window":        ("雪窗白桦",      "密室庄", "cg_p2_atmo_03_snow_window.jpg"),
        "cg_p2_atmo_04_room_candle":        ("起居室烛光",    "尾声", "cg_p2_atmo_04_room_candle.jpg"),
        "cg_p2_atmo_05_chapel_candle":      ("圣坛烛火·白昼","第七日", "cg_p2_atmo_05_chapel_candle.jpg"),
        "cg_p2_atmo_06_snow_night_window":  ("雪夜窗景",      "第五日", "cg_p2_atmo_06_snow_night_window.jpg"),
        "cg_p2_atmo_07_hellgate_facade":    ("铁叶门·初见",  "第一日", "cg_p2_atmo_07_hellgate_facade.jpg"),
        "cg_p2_atmo_08_lake_mirror":        ("如镜湖面",      "第五日", "cg_p2_atmo_08_lake_mirror.jpg"),
        "cg_kurasu_three_spires_dusk":     ("三塔·暮色",    "第一日", "cg_kurasu_three_spires_dusk.jpg"),
        "cg_p2_memory_01_cafe_protagonist": ("咖啡馆·主角",  "尾声",  "cg_p2_memory_01_cafe_protagonist.jpg"),
        "cg_p2_memory_02_cafe_kozuki":      ("咖啡馆·香月",  "尾声",  "cg_p2_memory_02_cafe_kozuki.jpg"),
        "cg_p2_memory_03_corridor_protagonist": ("走廊·主角","尾声",  "cg_p2_memory_03_corridor_protagonist.jpg"),
        "cg_p2_memory_04_corridor_kozuki":  ("走廊·香月",    "尾声",  "cg_p2_memory_04_corridor_kozuki.jpg"),
        "cg_p2_memory_05_scene_protagonist": ("现场·主角",   "尾声",  "cg_p2_memory_05_scene_protagonist.jpg"),
        "cg_p2_memory_06_scene_kozuki":     ("现场·香月",    "尾声",  "cg_p2_memory_06_scene_kozuki.jpg"),
        "cg_p2_memory_07_dark_branch":      ("暗线深化",      "尾声",  "cg_p2_memory_07_dark_branch.jpg"),
        "cg_p2_memory_08_frozen_frame":     ("画面定格",      "尾声",  "cg_p2_memory_08_frozen_frame.jpg"),
        "cg_p2_memory_09_ossuary_final":    ("终极对质前",    "尾声",  "cg_p2_memory_09_ossuary_final.jpg"),
        "cg_p2_memory_10_morning_sunlight": ("最终场景",      "尾声",  "cg_p2_memory_10_morning_sunlight.jpg"),
        "cg_p2_memory_11_night_manor":      ("五周目尾声",    "尾声",  "cg_p2_memory_11_night_manor.jpg"),
        # 2026-10-09 · G8 交付：E6 控诉清单段十死者列阵（主人自出图 · 需求单 死者控诉CG_外发AI生成说明_20261009.md）
        "cg_e6_accusation_ten":             ("十死者列阵",    "密室庄", "cg_e6_accusation_ten.jpg"),
        # 2026-10-14 · 觉醒链 CG2 入画廊：P17 L2071 本有 scene 演出，但此前不在本表
        #   ⇒ `unlock_cg()` 的 `if cg_id in CG_CATALOG` 对它**静默无效**，玩家画廊永远看不到。
        #   标题 ⛔ 不写「主谋/视角」（剧透）⇒ 取画面特征；日期栏「尾声」。
        "cg_mastermind_vision": ("苍鸦城夜景",           "尾声",  "cg_mastermind_vision.jpg"),
        # 2026-10-14 · CG1 碎裂镜面入画廊：P16 无限镜像段 scene 演出（此前
        #   仅 images_cg.rpy 有定义、全库零 scene 调用＝死资产）。
        #   标题 ⛔ 不写「镜／元层」等机制词 ⇒ 取画面特征；日期栏「尾声」。
        "cg_shattered_mirror":    ("碎镜回廊",             "尾声",  "cg_shattered_mirror.jpg"),
        # 2026-10-14 · E3/N3/K-U 意象与空景 CG 入画廊（全库盘点：有 scene 演出、此前不在本表
        #   ⇒ unlock_cg 的 if cg_id in CG_CATALOG 对其**静默无效**，玩家画廊看不到；现补表 + 剧本 unlock 埋点）。
        #   标题 ⛔ 不剧透分支/层名/机制词；日期栏「尾声」（均为支线收束/结局氛围图）。
        "cg_e3_chapel_candles":   ("烛火礼拜堂",   "尾声",  "cg_e3_chapel_candles.png"),
        "cg_e3_manor_snow":       ("雪夜苍鸦城",   "尾声",  "cg_e3_manor_snow.png"),
        "cg_e3_candle_extinguish":("余烛",         "尾声",  "cg_e3_candle_extinguish.png"),
        "cg_k_art_chapel_cross":  ("十字与烛阵",   "尾声",  "cg_k_art_chapel_cross.png"),
        "cg_u_art_manor_sealed":  ("封宅",         "尾声",  "cg_u_art_manor_sealed.png"),
        "cg_n3_empty_chapel":     ("空礼拜堂",     "尾声",  "cg_n3_empty_chapel.png"),
        # 2026-09-13 主人裁定：雾中人影 R01-R21 不再进入档案（仍可在剧本中 unlock 但档案不显示）
        # ---- 《鸦》DLC CG（2026-10-23 批CG39 · 39 张 · 全部经主人目视验收）----
        "cg_nohu_doll_fading_candle":    ("将熄的烛光",    "鸦",    "cg_nohu_doll_fading_candle.jpg"),
        "cg_nohu_mottled_arm":    ("手背到前臂",    "鸦",    "cg_nohu_mottled_arm.jpg"),
        "cg_nohu_hand_reach_throat":    ("无意识的手",    "鸦",    "cg_nohu_hand_reach_throat.jpg"),
        "cg_nohu_bandaged_hand":    ("缠到手腕的布条",    "鸦",    "cg_nohu_bandaged_hand.jpg"),
        "cg_nohu_bandaged_marked_hand":    ("布条下面",    "鸦",    "cg_nohu_bandaged_marked_hand.jpg"),
        "cg_nohu_strangle_from_behind":    ("颈后的手",    "鸦",    "cg_nohu_strangle_from_behind.jpg"),
        "cg_nohu_palace_fire":    ("宫殿的火",    "鸦",    "cg_nohu_palace_fire.jpg"),
        "cg_nohu_severed_fingers":    ("一包白布",    "鸦",    "cg_nohu_severed_fingers.jpg"),
        "cg_nohu_riverside_identity_reveal":    ("河面上的倒影",    "鸦",    "cg_nohu_riverside_identity_reveal.jpg"),
        "cg_nohu_riverbed_end":    ("苍白的河底",    "鸦",    "cg_nohu_riverbed_end.jpg"),
        "cg_nohu_mirror_shadow":    ("御帘后的人影",    "鸦",    "cg_nohu_mirror_shadow.jpg"),
        "cg_nohu_ebisu_body_by_lighter":    ("打火机的光",    "鸦",    "cg_nohu_ebisu_body_by_lighter.jpg"),
        "cg_nohu_makkato_mark_deduction":    ("被点出的课题",    "鸦",    "cg_nohu_makkato_mark_deduction.jpg"),
        "cg_nohu_toi_pink_ears":    ("草丛里的耳朵",    "鸦",    "cg_nohu_toi_pink_ears.jpg"),
        "cg_nohu_otsukuni_workshop":    ("小屋里的男人",    "鸦",    "cg_nohu_otsukuni_workshop.jpg"),
        "cg_nohu_youth_burst_in":    ("门口的青年",    "鸦",    "cg_nohu_youth_burst_in.jpg"),
        "cg_nohu_tokuro_fist":    ("握紧的拳头",    "鸦",    "cg_nohu_tokuro_fist.jpg"),
        "cg_nohu_rain_funeral":    ("雨中的队伍",    "鸦",    "cg_nohu_rain_funeral.jpg"),
        "cg_nohu_doll_cold_hand":    ("冰冷的手",    "鸦",    "cg_nohu_doll_cold_hand.jpg"),
        "cg_nohu_white_hair_man":    ("院中的老人",    "鸦",    "cg_nohu_white_hair_man.jpg"),
        "cg_nohu_minookiya_shake_head":    ("老人摇头",    "鸦",    "cg_nohu_minookiya_shake_head.jpg"),
        "cg_nohu_shoji_hole_stone":    ("纸门上的洞",    "鸦",    "cg_nohu_shoji_hole_stone.jpg"),
        "cg_nohu_doll_double_night":    ("夜里的人偶",    "鸦",    "cg_nohu_doll_double_night.jpg"),
        "cg_nohu_hand_behind_door":    ("门缝里的手",    "鸦",    "cg_nohu_hand_behind_door.jpg"),
        "cg_nohu_armor_in_vines":    ("藤笼与白衣",    "鸦",    "cg_nohu_armor_in_vines.jpg"),
        "cg_nohu_sashimi_chicken":    ("一人份的菜",    "鸦",    "cg_nohu_sashimi_chicken.jpg"),
        "cg_nohu_mother_death_news":    ("母亲的脸",    "鸦",    "cg_nohu_mother_death_news.jpg"),
        "cg_nohu_boy_cries_murder":    ("少年的喊声",    "鸦",    "cg_nohu_boy_cries_murder.jpg"),
        "cg_nohu_sakura_at_door":    ("门口的等待",    "鸦",    "cg_nohu_sakura_at_door.jpg"),
        "cg_nohu_wooden_key":    ("袖口的钥匙",    "鸦",    "cg_nohu_wooden_key.jpg"),
        "cg_nohu_childhood_flashback":    ("两张成绩单",    "鸦",    "cg_nohu_childhood_flashback.jpg"),
        "cg_nohu_highschool_reversal":    ("那次逆转",    "鸦",    "cg_nohu_highschool_reversal.jpg"),
        "cg_nohu_white_robe_guard":    ("樱树下的白衣",    "鸦",    "cg_nohu_white_robe_guard.jpg"),
        "cg_nohu_bookstore_kayoko":    ("书架的包围",    "鸦",    "cg_nohu_bookstore_kayoko.jpg"),
        "cg_nohu_beyond_fence":    ("想有翅膀",    "鸦",    "cg_nohu_beyond_fence.jpg"),
        "cg_nohu_underfloor_stream":    ("地板下的水声",    "鸦",    "cg_nohu_underfloor_stream.jpg"),
        "cg_nohu_mirror_gold":    ("山腹里的光",    "鸦",    "cg_nohu_mirror_gold.jpg"),
        "cg_nohu_ten_triangle_riceballs":    ("十个饭团",    "鸦",    "cg_nohu_ten_triangle_riceballs.jpg"),
        "cg_nohu_hiding_closet":    ("壁橱里",    "鸦",    "cg_nohu_hiding_closet.jpg"),
        # ---- 《鸦》DLC CG（旧 56 张 · 2026-10-23 同批补入画廊）----
        # ---- 2026-10-29 恢复：雪夜分支批（7 张 + d5 两批 + ch10 批）----
        # ⚠️ 本条组此前因「最小补丁」误伤丢失，已按 bak_ch10two 原样恢复。⛔ 勿再删。
        "cg_snow_seated_figure":      ("雪地里的人","第四日", "cg_snow_seated_figure.jpg"),
        "cg_snow_ridge_path":         ("山脊上的路","第四日", "cg_snow_ridge_path.jpg"),
        "cg_snow_lost_forest":        ("走不出的林子","第四日", "cg_snow_lost_forest.jpg"),
        "cg_snow_cabin_interior":     ("小屋","第四日", "cg_snow_cabin_interior.jpg"),
        "cg_snow_shadow_figure":      ("树影里的人","第四日", "cg_snow_shadow_figure.jpg"),
        "cg_snow_falling_face_up":    ("落雪","第四日", "cg_snow_falling_face_up.jpg"),
        "cg_lake_still_boats_snow":   ("雪后的湖","第五日", "cg_lake_still_boats_snow.jpg"),
        "cg_door_ajar_corridor":       ("门缝","第五日", "cg_door_ajar_corridor.jpg"),
        "cg_two_footprint_lines_snow": ("两行脚印","第五日", "cg_two_footprint_lines_snow.jpg"),
        # ---- 2026-10-29 恢复：并行会话已完成的条目（yugao/kozuki/n3/密室庄等）----
        # ⚠️ 同上，误伤恢复。这些条目来自其他会话的成果，⛔ 不要因为「看着陌生」删掉。
        "cg_e7_reveal_record":             ("唱片与尖塔","结局", "cg_e7_reveal_record.jpg"),
        "cg_storage_cement_floor":         ("水泥地","第三日", "cg_storage_cement_floor.jpg"),  # ⏸ 2026-11-08 素材已备、剧本挂点待接（本轮审计：从未上屏 ⇒ 图鉴永远拿不到）
        "cg_anastasia_corner_figure":      ("暗处的身影","终局", "cg_anastasia_corner_figure.jpg"),  # ⏸ 2026-11-08 素材已备、剧本挂点待接（本轮审计：从未上屏 ⇒ 图鉴永远拿不到）
        "cg_catscradle_star":              ("挑绷子","第一日", "cg_catscradle_star.jpg"),
        "cg_gold_cross":                   ("金十字架","第六日", "cg_gold_cross.jpg"),  # ⏸ 2026-11-08 素材已备、剧本挂点待接（本轮审计：从未上屏 ⇒ 图鉴永远拿不到）
        "cg_armor_pair_stair":             ("楼梯甲胄","第一日", "cg_armor_pair_stair.jpg"),
        "cg_nohu_sakura_empty_room":       ("农家的屋子","鸦", "cg_nohu_sakura_empty_room.jpg"),  # ⏸ 2026-11-08 素材已备、剧本挂点待接（本轮审计：从未上屏 ⇒ 图鉴永远拿不到）
        "cg_yugao_12_hand_holding": ('执起的手', '第三日', 'cg_yugao_12_hand_holding.jpg'),
        "cg_yugao_18_fable_reading": ('寓言讲述', '第三日', 'cg_yugao_18_fable_reading.jpg'),
        "cg_yugao_02_balcony_butterfly": ('倚栏望蝶', '第三日', 'cg_yugao_02_balcony_butterfly.jpg'),
        "cg_yugao_03_hall_cold_stare": ('门厅冷眼', '第二日', 'cg_yugao_03_hall_cold_stare.jpg'),
        "cg_kozuki_03_writing": ('灯下伏案', '第二日', 'cg_kozuki_03_writing.jpg'),
        "cg_kozuki_05_reading": ('长凳候书', '第七日', 'cg_kozuki_05_reading.jpg'),
        "cg_mephisto_map_4f": ('四层图', '密室庄', 'cg_mephisto_map_4f.png'),
        "cg_e3_servant_cross": ('擦十字架', '尾声', 'cg_e3_servant_cross.png'),
        "cg_n3_beiyings_deep_coat": ('深衣背影', '尾声', 'cg_n3_beiyings_deep_coat.png'),
        "cg_n3_beiyings_long_coat": ('长衣背影', '尾声', 'cg_n3_beiyings_long_coat.png'),
        "cg_nohu_lakeside_rope_site": ('绳桩白沙', '鸦', 'cg_nohu_lakeside_rope_site.jpg'),
        "cg_p10_prop_still_life": ('静物', '尾声', 'cg_p10_prop_still_life.png'),
        # ---- 2026-10-29 cg_nohu_yuki_body_at_pond 归位批（2 张 · 死亡现场专用图）----
        # 标题过玩家面四不：⛔ 无机制词、⛔ 不点破死因与凶手。
        "cg_nohu_uncle_death_indoor":  ("雪晨的屋子","鸦", "cg_nohu_uncle_death_indoor.jpg"),
        "cg_nohu_fuyu_corner_death":    ("起居室的一角","鸦", "cg_nohu_fuyu_corner_death.jpg"),
        "cg_nohu_ebisu_door_scene":    ("隔间门后","鸦", "cg_nohu_ebisu_door_scene.jpg"),

        "cg_nohu_crows":    ("鸦群袭击",    "鸦",    "cg_nohu_crows.jpg"),
        "cg_nohu_yuki_body_at_pond":    ("倒在岸边的人",    "鸦",    "cg_nohu_yuki_body_at_pond.jpg"),
        "cg_nohu_attic_doll":    ("阁楼里端坐的等身人偶",    "鸦",    "cg_nohu_attic_doll.jpg"),
        "cg_nohu_bloody_handprint":    ("地板上的右手印",    "鸦",    "cg_nohu_bloody_handprint.jpg"),
        "cg_nohu_well_woman":    ("井底横穴里抱着帝加的白衣年轻女子",    "鸦",    "cg_nohu_well_woman.jpg"),
        "cg_nohu_faceless":    ("被弃置角落的无脸人偶",    "鸦",    "cg_nohu_faceless.jpg"),
        "cg_nohu_room_jacket":    ("千本家客房（墙上挂着伤痕累累的红夹克）",    "鸦",    "cg_nohu_room_jacket.jpg"),
        "cg_nohu_semiko_rabbit":    ("蝉子抱兔登场",    "鸦",    "cg_nohu_semiko_rabbit.jpg"),
        "cg_nohu_toi_entry":    ("头仪登场（瓦片屋顶般的脸）",    "鸦",    "cg_nohu_toi_entry.jpg"),
        "cg_nohu_bell":    ("山上的钟开始报时",    "鸦",    "cg_nohu_bell.jpg"),
        "cg_nohu_village_night_cg":    ("村庄夜景",    "鸦",    "cg_nohu_village_night_cg.jpg"),
        "cg_nohu_backyard_cg":    ("后院月夜",    "鸦",    "cg_nohu_backyard_cg.jpg"),
        "cg_nohu_storehouse_door":    ("仓库门没有上锁",    "鸦",    "cg_nohu_storehouse_door.jpg"),
        "cg_nohu_doll_daylight":    ("日光下的人偶",    "鸦",    "cg_nohu_doll_daylight.jpg"),
        "cg_nohu_doll_vs_semiko":    ("人偶像「五年后的蝉子」",    "鸦",    "cg_nohu_doll_vs_semiko.jpg"),
        "cg_nohu_kimono_sleeve":    ("青竹色底布·红白梅花的袖子",    "鸦",    "cg_nohu_kimono_sleeve.jpg"),
        "cg_nohu_doll_candle":    ("烛光下的人偶",    "鸦",    "cg_nohu_doll_candle.jpg"),
        "cg_nohu_attic_cell":    ("阁楼那间「幽禁结核病人」的小室",    "鸦",    "cg_nohu_attic_cell.jpg"),
        "cg_nohu_doll_bridal":    ("「出嫁的替身」——人偶留在家里",    "鸦",    "cg_nohu_doll_bridal.jpg"),
        "cg_nohu_kasumi_cg":    ("千原之丘",    "鸦",    "cg_nohu_kasumi_cg.jpg"),
        "cg_nohu_no_path":    ("「连一条小径都没有」",    "鸦",    "cg_nohu_no_path.jpg"),
        "cg_nohu_ruin_exterior":    ("废屋外观",    "鸦",    "cg_nohu_ruin_exterior.jpg"),
        "cg_nohu_ruin_clean":    ("废屋内几乎一尘不染",    "鸦",    "cg_nohu_ruin_clean.jpg"),
        "cg_nohu_footprints":    ("地板上的小孩脚印",    "鸦",    "cg_nohu_footprints.jpg"),
        "cg_nohu_threecolor":    ("三色房间",    "鸦",    "cg_nohu_threecolor.jpg"),
        "cg_nohu_ruin_kitchen_cg":    ("厨房没有地板／两只窑",    "鸦",    "cg_nohu_ruin_kitchen_cg.jpg"),
        "cg_nohu_jar_well":    ("巨大水瓶与屋檐下的井",    "鸦",    "cg_nohu_jar_well.jpg"),
        "cg_nohu_burial_well":    ("「鬼子服药之后就会被埋葬」",    "鸦",    "cg_nohu_burial_well.jpg"),
        "cg_nohu_firefestival":    ("火祭",    "鸦",    "cg_nohu_firefestival.jpg"),
        "cg_nohu_stairs_top":    ("石阶尽头「类似鸟居却不是鸟居」",    "鸦",    "cg_nohu_stairs_top.jpg"),
        "cg_nohu_courtyard_view":    ("宫殿庭院俯瞰村庄",    "鸦",    "cg_nohu_courtyard_view.jpg"),
        "cg_nohu_noh_stage":    ("能剧舞台与四色菱纹",    "鸦",    "cg_nohu_noh_stage.jpg"),
        "cg_nohu_corridor_sun":    ("宫殿走廊",    "鸦",    "cg_nohu_corridor_sun.jpg"),
        "cg_nohu_matsumushi_moon":    ("松虫月下夜访",    "鸦",    "cg_nohu_matsumushi_moon.jpg"),
        "cg_nohu_kiss":    ("那个吻",    "鸦",    "cg_nohu_kiss.jpg"),
        "cg_nohu_doll_broken":    ("被斧头劈碎的人偶",    "鸦",    "cg_nohu_doll_broken.jpg"),
        "cg_nohu_hidden_door":    ("地板上的暗门与钥匙孔",    "鸦",    "cg_nohu_hidden_door.jpg"),
        "cg_nohu_shaft":    ("竖穴·绳梯",    "鸦",    "cg_nohu_shaft.jpg"),
        "cg_nohu_tunnel":    ("横穴",    "鸦",    "cg_nohu_tunnel.jpg"),
        "cg_nohu_marsh":    ("镜川泥泞湿地",    "鸦",    "cg_nohu_marsh.jpg"),
        "cg_nohu_gate_crest":    ("刻着巨大四格菱纹的大门",    "鸦",    "cg_nohu_gate_crest.jpg"),
        "cg_nohu_model_room":    ("「简直就像是模型屋一般」",    "鸦",    "cg_nohu_model_room.jpg"),
        "cg_nohu_red_green":    ("绿地板上的手印",    "鸦",    "cg_nohu_red_green.jpg"),
        "cg_nohu_maple_road":    ("红叶道路",    "鸦",    "cg_nohu_maple_road.jpg"),
        "cg_nohu_mercator":    ("麦卡托坐在宝座上鼓掌",    "鸦",    "cg_nohu_mercator.jpg"),
        "cg_nohu_riverbed":    ("河床开始流水",    "鸦",    "cg_nohu_riverbed.jpg"),
        "cg_nohu_fire":    ("帘幕点火",    "鸦",    "cg_nohu_fire.jpg"),
        "cg_nohu_knife_no_blood":    ("刀与指尖",    "鸦",    "cg_nohu_knife_no_blood.jpg"),
        "cg_nohu_road_pothole":    ("土路上的坑洞",    "鸦",    "cg_nohu_road_pothole.jpg"),
        "cg_nohu_forged_note":    ("伪造的字条",    "鸦",    "cg_nohu_forged_note.jpg"),
        "cg_nohu_handprint_missing_ringfinger":    ("缺了一指的手印",    "鸦",    "cg_nohu_handprint_missing_ringfinger.jpg"),
        "cg_nohu_naiden_cg":    ("持统院端坐和室",    "鸦",    "cg_nohu_naiden_cg.jpg"),
        # ---- 《鸦》DLC CG（补 4 张未登记素材）----
        "cg_nohu_fourfinger_hand":    ("只剩四指的手",    "鸦",    "cg_nohu_fourfinger_hand.jpg"),
        "cg_nohu_handprint_naganase_wall":    ("墙上的手印",    "鸦",    "cg_nohu_handprint_naganase_wall.jpg"),
        "cg_nohu_massacre":    ("千本家的夜",    "鸦",    "cg_nohu_massacre.jpg"),
        "cg_nohu_semiko_pale":    ("苍白的蝉子",    "鸦",    "cg_nohu_semiko_pale.jpg"),
        # ---- 密室庄包 B 组（2026-10-23）----
        "cg_manor_cement_pour":    ("灌下去的水泥",    "密室庄",    "cg_manor_cement_pour.jpg"),
        "cg_manor_manuscript":    ("那页手稿",    "密室庄",    "cg_manor_manuscript.jpg"),
        "cg_manor_crack_light":    ("墙上的裂缝",    "密室庄",    "cg_manor_crack_light.jpg"),
        "cg_manor_paper_name":    ("还认得的两笔",    "密室庄",    "cg_manor_paper_name.jpg"),
        "cg_manor_sealed_final":    ("补上的那扇门",    "密室庄",    "cg_manor_sealed_final.jpg"),
        "cg_manor_kitchen_night":    ("深夜的厨房",    "密室庄",    "cg_manor_kitchen_night.jpg"),
        "cg_manor_stairs_corridor":    ("没有窗的走廊",    "密室庄",    "cg_manor_stairs_corridor.jpg"),
    }

    ## ---- 角色特写 CG 动态并入（2026-09-15 G-06；主人裁定：376 张 B 类特写进档案）----
    ## 数据源：images/cg/cg_{role}_{NN}.jpg（原伪立绘转正，1057×1400 竖幅，声明在 images_cg_spr.rpy）。
    ## 规则：
    ##   · 严格正则 ^cg_([a-z]+)_(\d{2})\.jpg$ —— 排除场景命名 CG（cg_mansue_05_stereo_dialogue 等）
    ##    与雾中人影（cg_silhouette_* 为场景命名，天然不匹配，不会误入）；
    ##   · 章节分组固定 "角色特写"（档案第 10 页签），角色筛选走 PORTRAIT_ROLE；
    ##   · 解锁 = 画廊全开（特写是转正立绘展示，非剧情 CG 解锁语义；避免 376 处剧本埋点）；
    ##   · CG_CATALOG 为 define dict，运行前扫描并入（init 顺序内 ensure 在 is_cg_unlocked 之前）。
    import os as _os
    import re as _re
    PORTRAIT_NAMES = {
        "kozuki": "香月实朝", "kisarazu": "木更津悠也", "makkato": "麦卡托鲇",
        "ito": "今镜伊都", "arima": "今镜有马", "unebi": "今镜畝傍",
        "sugihiko": "今镜菅彦", "shizuma": "今镜静马", "mitsue": "今镜雾绘",
        "yugao": "今镜夕颜", "shiizuki": "今镜椎月", "hiasa": "日纱",
        "tashima": "今镜多侍摩", "marie": "今镜万里绘", "kanae": "今镜加奈绘",
        "tsujimura": "辻村警部", "horii": "堀井刑警", "yamabe": "山部民生",
        "kawaramachi": "河原町祗圆", "twins": "双胞胎",
    }
    PORTRAIT_ORDER = ["kisarazu", "kozuki", "makkato", "ito", "arima", "unebi",
                      "sugihiko", "shizuma", "mitsue", "yugao", "shiizuki", "hiasa",
                      "tashima", "marie", "kanae", "twins", "tsujimura", "horii",
                      "yamabe", "kawaramachi"]
    PORTRAIT_ROLE = {}     # cg_id -> role code（角色筛选用；也是"特写全开"判定）
    _portrait_pat = _re.compile(r'^cg_([a-z]+)_(\d{2})\.jpg$')
    try:
        for _fn in sorted(_os.listdir(renpy.config.gamedir + "/images/cg")):
            _m = _portrait_pat.match(_fn)
            if not _m:
                continue
            _role, _num = _m.group(1), _m.group(2)
            _cid = "cg_%s_%s" % (_role, _num)
            if _cid in CG_CATALOG:
                continue   # 防御：不覆盖场景 CG 同名
            CG_CATALOG[_cid] = ("%s · %s" % (PORTRAIT_NAMES.get(_role, _role), _num),
                                "角色特写", _fn)
            PORTRAIT_ROLE[_cid] = _role
    except Exception:
        pass   # 目录不可读时特写缺失，不阻断其他功能

    # ---- 缩略图缓存（2026-09-17 性能修复）----
    # cg_id -> (thumb_path, tw, th)：init 一次性预计算，cg_gallery 运行时零
    # renpy.image_size 调用（原先每帧 438 次文件头读取 + 全尺寸缩略图解码）。
    # thumb 由 tools/_gen_cg_thumbs.py 生成（fit 96×88，~2KB/张），缺失时自动回退原图
    #（新加 CG 未跑脚本的兜底，见 cg_gallery 缩略图分支）。
    CG_THUMB = {}
    for _cid, (_n, _ch, _img) in CG_CATALOG.items():
        _tp = "images/cg/thumbs/" + _img
        try:
            # ⚠️ 2026-09-17 探针实测：os.path.exists(相对路径) 相对进程 cwd 而非
            # game 目录 → 恒 False → CG_THUMB 全空。必须拼接 gamedir 绝对路径
            # 做文件系统判断（或 renpy.loadable）。此处用 gamedir 拼接最稳。
            if not _os.path.exists(_os.path.join(renpy.config.gamedir, _tp)):
                continue
            _iw, _ih = renpy.image_size(_tp)
            _sc = min(96.0 / _iw, 88.0 / _ih)
            CG_THUMB[_cid] = (_tp, int(_iw * _sc), int(_ih * _sc))
        except Exception:
            pass   # 单张 thumb 异常则 screen 侧回退原图

    # 章节分组顺序（用于分类页签）
    # 🔄 2026-10-15（EVA）① 章节标签口径＝「内容日」（该 CG 画面所属剧情日，逐条读解锁点上下文定）
    #   —— 修 15 条：dawn_wide→第六日／ossuary_open→第四日／arima_scene·ev_arima_photos→第一日／
    #   makkato_lecture·makkato_dead_scene→第七日／hisae_09→第六日／kane_16→第二日／
    #   kirihe_makkato_19→第五日／horii_kisarazu_03→第四日／arima_twins_17·atmo_02·atmo_04→尾声
    #   （d8＝L4 揭示段，非主线日）／ev_two_letters·kisarazu_01 序幕→序章（标准章节名）。
    #   ② 页签白名单补「重演」「密室庄」——此前白名单外⇒12 张在分类页签不可达，只能'全部'里看。
    CG_CHAPTERS = ["序章", "第一日", "第二日", "第三日", "第四日", "第五日", "第六日", "第七日", "尾声", "重演", "密室庄", "鸦", "角色特写"]

    # ---- 音频目录 ----
    # 每条：(track_id, 显示名, 作者, 分类, 文件路径)
    MUSIC_CATALOG = {
        # OP / ED：键 = 档案 track_id（save 稳定），值 = 文件名；均取 audio_map.rpy 的 CUE 表（换曲只改一处）
        OP_ID:                     ("主菜单主题曲",         "有翼之暗", "主题曲", OP_TRACK),
        ED_ID:                     ("片尾曲",               "有翼之暗", "主题曲", ED_TRACK),
        "bgm_suspense_piano":    ("悬疑钢琴",             "魔王魂",   "BGM",    "bgm_suspense_piano.mp3"),
        "bgm_journey":           ("旅路",                 "魔王魂",   "BGM",    "bgm_journey.mp3"),
        "bgm_hall_gothic":       ("哥特城",               "魔王魂",   "BGM",    "bgm_hall_gothic.mp3"),
        "bgm_hall_gothic_v2":    ("哥特城·变奏",          "魔王魂",   "BGM",    "bgm_hall_gothic_v2.mp3"),
        "bgm_hub_ambient":       ("馆内环境",             "魔王魂",   "BGM",    "bgm_hub_ambient.mp3"),
        "bgm_death_quiet":       ("死之影",               "魔王魂",   "BGM",    "bgm_death_quiet.mp3"),
        "bgm_dark_abyss":        ("深渊",                 "魔王魂",   "BGM",    "bgm_dark_abyss.mp3"),
        "bgm_eerie":             ("异界",                 "魔王魂",   "BGM",    "bgm_eerie.mp3"),
        "bgm_ritual_drums":      ("镇魂",                 "魔王魂",   "BGM",    "bgm_ritual_drums.mp3"),
        "bgm_deduction":         ("试练",                 "魔王魂",   "BGM",    "bgm_deduction.mp3"),
        "bgm_confront":          ("追踪",                 "魔王魂",   "BGM",    "bgm_confront.mp3"),
        "bgm_return":            ("神话",                 "魔王魂",   "BGM",    "bgm_return.mp3"),
        "bgm_twins_creepy":      ("童谣·不気味",          "魔王魂",   "BGM",    "bgm_twins_creepy.mp3"),
        "bgm_lake":              ("湖畔",                 "魔王魂",   "BGM",    "bgm_lake.mp3"),
        "bgm_dawn":              ("朝",                   "魔王魂",   "BGM",    "bgm_dawn.mp3"),
        "bgm_reveal":            ("真実",                 "魔王魂",   "BGM",    "bgm_reveal.mp3"),
        "bgm_church":            ("教会",                 "魔王魂",   "BGM",    "bgm_church.mp3"),
        "bgm_truth_final":       ("終焉·钟",             "魔王魂",   "BGM",    "bgm_truth_final.mp3"),
        "bgm_illusion":          ("幻·迷い",             "魔王魂",   "BGM",    "bgm_illusion.mp3"),
        "bgm_testimony":         ("证词·钢琴",           "魔王魂",   "BGM",    "bgm_testimony.mp3"),
        "bgm_void_mystery":      ("虚无之秘",             "魔王魂",   "BGM",    "bgm_void_mystery.mp3"),
        "bgm_schubert_tod":      ("死神与少女",           "舒伯特",   "BGM",    "bgm_schubert_tod.ogg"),
        "bgm_dvorak_american":   ("美国·第三乐章",        "德沃夏克", "BGM",    "bgm_dvorak_american.flac"),
        "bgm_dual_memory":       ("幻影·空间",            "Incompetech", "BGM", "bgm_dual_memory.mp3"),
        "bgm_dark_branch":       ("山中王",               "Incompetech", "BGM", "bgm_dark_branch.mp3"),
        "bgm_ultimate_confront": ("绝望与凯旋",           "Incompetech", "BGM", "bgm_ultimate_confront.mp3"),
        "bgm_secret_manor":      ("南方哥特",             "Incompetech", "BGM", "bgm_secret_manor.mp3"),
        "bgm_cellar":            ("地窖深渊",             "Incompetech", "BGM", "bgm_cellar.mp3"),
        "bgm_queen":             ("王者之死",             "Incompetech", "BGM", "bgm_queen.mp3"),
        "bgm_lament":            ("哀歌",                 "Incompetech", "BGM", "bgm_lament.mp3"),
        # 2026-10-14 · 觉醒系统两首原创 BGM 入音乐画廊：epilogue.rpy 有 5 处播放
        #   （确实在用），但此前本表无条目 ⇒ 玩家通关后在音乐画廊听不到自己听过的曲目。
        #   标题 ⛔ 不写「觉醒/元层」等机制词（玩家面四不）⇒ 取乐理与画面特征；
        #   作者沿用「有翼之暗」（原创，同 OP/ED 口径）。
        "bgm_meta_space":       ("空五度",               "有翼之暗", "BGM", "bgm_meta_space.flac"),
        "bgm_awakening":        ("白虚空",               "有翼之暗", "BGM", "bgm_awakening.flac"),
        "bgm_piano_horror": ("钢琴惊惶", "Mixkit", "BGM", "bgm_piano_horror.mp3"),
        "bgm_gentle_morning": ("晨光小调", "Incompetech", "BGM", "bgm_gentle_morning.mp3"),
        "bgm_dark_shadows": ("暗影", "Mixkit", "BGM", "bgm_dark_shadows.mp3"),
        "bgm_mystery_escape": ("谜室脱逃", "Incompetech", "BGM", "bgm_mystery_escape.mp3"),
        "bgm_sad_waltz": ("哀婉圆舞", "Incompetech", "BGM", "bgm_sad_waltz.mp3"),
        "bgm_valse_gymnopedie": ("优雅圆舞", "Incompetech", "BGM", "bgm_valse_gymnopedie.mp3"),
        "bgm_warm_waltz": ("暖色圆舞", "Incompetech", "BGM", "bgm_warm_waltz.mp3"),
        "bgm_dark_waltz": ("暗黑圆舞", "Incompetech", "BGM", "bgm_dark_waltz.mp3"),
    }

    ## ---- 音效（「音效」分类，2026-11-07 新增）----
    # 本作形态：音效 id 与文件名单点定义在 data/audio_map.rpy 的 SFX 表（50 个），
    #   统一经 play_sfx / play_sfx_v 播放；此处**只补显示名与来源**，
    #   路径由 SFX 表现拼 ⇒ ⛔ 不在本表手抄文件名（换文件只改 audio_map.rpy，不会漂）。
    # 显示名口径（玩家面）：干冷白描、不带手法/指认暗示（如 blood→「稠液」而非「血溅」），
    #   ⛔ 不写开发者术语，⛔ 不写「未解锁/共 N 个」。
    # ⛔ 不入册的 3 条（2026-11-07 第二轮可达性实测：全库仍无播放入口，且剧本里没有对应场面）
    #    blood_drop（剧本只有「血迹呈滴落状」这种**事后取样**描写，没有「听见滴落」的时刻）、
    #    doorbell（本作是明治末洋馆＋山村，**没有电门铃**这张声音；d2 的「晚餐铃声」是手摇铃，另有 bell_small）、
    #    musicbox_toy（全库无「玩具八音盒」场面）。
    #    ⇒ 硬接＝凭空出声，撞保真度⑤；留库存，等真写到对应场面再加一行即可。
    # 已接进剧本并可达：glass_break（听觉谜题线索真发声）、shoji_slide（《鸦》纸门三处）、
    #    musicbox_lullaby（二周目温室错位声层）、breath_thin（两处「只剩呼吸声」＋《鸦》掐杀段底噪）。
    # 解锁语义＝**听过即解锁**：play_sfx / play_sfx_v / sound_dissonance / sound_absence /
    #    听觉谜题线索 五类播放入口都会调 unlock_music（幂等）。
    SFX_GALLERY_NAMES = {
        # 効果音ラボ（PD）
        "church_bell":      ("教会钟",         "効果音ラボ"),
        "heartbeat":        ("心音",           "効果音ラボ"),
        "clock_tick":       ("秒针",           "効果音ラボ"),
        "slash":            ("刃声",           "効果音ラボ"),
        "glass_break":      ("玻璃碎裂",       "効果音ラボ"),
        "blood":            ("稠液",           "効果音ラボ"),
        "blood_splash":     ("液·溅开",        "効果音ラボ"),
        "book_flip":        ("翻书·急",        "効果音ラボ"),
        "book_close":       ("书合",           "効果音ラボ"),
        "footsteps":        ("足音·室内",      "効果音ラボ"),
        "footsteps_stone":  ("足音·石阶",      "効果音ラボ"),
        "bell_big":         ("大钟",           "効果音ラボ"),
        "bell_small":       ("小钟",           "効果音ラボ"),
        "wind":             ("风·轻",          "効果音ラボ"),
        "thunder":          ("雷",             "効果音ラボ"),
        "bird":             ("鸟鸣",           "効果音ラボ"),
        "water":            ("水流",           "効果音ラボ"),
        "candle":           ("烛火",           "効果音ラボ"),
        "chain":            ("铁链",           "効果音ラボ"),
        "lock":             ("锁",             "効果音ラボ"),
        "rain":             ("雨",             "効果音ラボ"),
        "water_drop":       ("水珠",           "効果音ラボ"),
        "paper":            ("纸页",           "効果音ラボ"),
        "wind_chime":       ("风铃",           "効果音ラボ"),
        "fire":             ("余烬",           "効果音ラボ"),
        # Mixkit（CC0）
        "door_open":        ("门·推开",        "Mixkit"),
        "door_close":       ("门·关上",        "Mixkit"),
        "door_creak":       ("门·吱呀",        "Mixkit"),
        "key_turn":         ("钥匙转动",       "Mixkit"),
        "lock_ancient":     ("古锁",           "Mixkit"),
        "door_knock":       ("叩门",           "Mixkit"),
        "musicbox_short":   ("八音盒·单声",    "Mixkit"),
        "musicbox_lullaby": ("八音盒·摇篮",    "Mixkit"),
        "whisper":          ("低语",           "Mixkit"),
        "page_turn":        ("翻页",           "Mixkit"),
        # 程序合成（自产、零版权）
        "thud":             ("击桌",           "有翼之暗"),
        "crow_cry":         ("鸦鸣",           "有翼之暗"),
        "taiko_hit":        ("太鼓",           "有翼之暗"),
        "hyoshigi":         ("拍子木",         "有翼之暗"),
        "shoji_slide":      ("纸门滑轨",       "有翼之暗"),
        "snow_step":        ("足音·雪地",      "有翼之暗"),
        "doll_creak":       ("关节声",         "有翼之暗"),
        "cicada":           ("蝉声",           "有翼之暗"),
        "breath_thin":      ("气息·薄",        "有翼之暗"),
        # 2026-11-08 补齐：谜题三声（在播但长期没登记）。显示名只写听感，⛔ 不写房间/地点。
        "ambience_footsteps": ("足音·缓行",    "有翼之暗"),
        "dialogue_door":    ("门声·一响",      "有翼之暗"),
        "clock_tower":      ("钟声·三响",      "有翼之暗"),
    }

    # 派生：只有 SFX 表里真有文件的 id 才进目录（缺文件的自然不入册，⛔ 不显示空条目）
    try:
        _sfx_files = dict(SFX)
    except NameError:
        _sfx_files = {}      # audio_map 未先跑时静默降级（不报错、只是本分类为空）
    for _sid in SFX_GALLERY_NAMES:
        _sf_file = _sfx_files.get(_sid)
        if _sf_file:
            _nm, _src = SFX_GALLERY_NAMES[_sid]
            MUSIC_CATALOG[_sid] = (_nm, _src, "音效", "audio/sfx/" + _sf_file)
    del _sfx_files

    MUSIC_CATEGORIES = ["主题曲", "BGM", "音效"]

    ## 解锁函数 ----
    # 🔴 图名改名的旧键别名（2026-10-31）
    #    `persistent.unlocked_cg` 存的是**键名字符串**。图一旦改名，老存档里那个旧键
    #    就匹配不上新键 ⇒ 玩家会看到「明明看过，画廊里却未解锁」。
    #    ✅ 做法：旧名 → 新名映射；读时两处都认，写时同时写旧键（兼容并存分支）。
    CG_ID_ALIASES = {
        "cg_nohu_body": "cg_nohu_yuki_body_at_pond",
        "cg_nohu_body_lighter": "cg_nohu_ebisu_body_by_lighter",
        # ⚠️ 新改名追加于此；⛔ 不要删旧条目（删了老存档丢解锁）。
    }

    def unlock_cg(cg_id):
        """在剧本中调用：标记 CG 已解锁。幂等。"""
        if cg_id in CG_CATALOG:
            persistent.unlocked_cg[cg_id] = True
            for _old, _new in CG_ID_ALIASES.items():
                if _new == cg_id:
                    persistent.unlocked_cg[_old] = True
            # 2026-12-10：成就——第一次在档案里留下一幅画
            try:
                unlock_achievement("first_cg")
            except Exception:
                pass

    def unlock_music(track_id):
        """在剧本中调用：标记音频已解锁。幂等。"""
        if track_id in MUSIC_CATALOG:
            persistent.unlocked_music[track_id] = True

    def is_cg_unlocked(cg_id):
        # 2026-09-15 G-06：角色特写画廊全开（主人裁定 376 张入档；特写是转正立绘
        # 展示，不套用剧情 CG 的"看过才解锁"语义，避免 376 处剧本埋点）。
        if cg_id in PORTRAIT_ROLE:
            return True
        if persistent.unlocked_cg.get(cg_id, False):
            return True
        # 🔴 旧名兼容（改名后老存档存的是旧键）
        for _o, _n in CG_ID_ALIASES.items():
            if _n == cg_id and persistent.unlocked_cg.get(_o, False):
                return True
        return False

    def is_music_unlocked(track_id):
        return persistent.unlocked_music.get(track_id, False)

    ## 全屏预览状态（跨 screen 共享；通过 SetVariable + ShowMenu 组合 action 写入）
    store.cg_fullscreen_id = None

    ## 等比 fit 尺寸计算（显式保持原图比例，不依赖 Transform 的 fit 语义）
    def compute_fit_size(image_path, max_w, max_h):
        """返回 (w, h)：image_path 等比缩放后 fit 到 max_w × max_h 内的实际尺寸。"""
        iw, ih = renpy.image_size(image_path)
        if iw <= 0 or ih <= 0:
            return max_w, max_h
        scale = min(float(max_w) / iw, float(max_h) / ih)
        return int(iw * scale), int(ih * scale)

    ## 音乐鉴赏播放状态（2026-09-13 实现列表/随机自动切曲）
    store.music_cur = None       # 当前播放曲 tid
    store.music_category = "全部"  # 播放入口时的分类（自动切曲按此列表走）
    store.music_loop_mode = "single"

    def music_track_path(tid):
        """条目 → 资源完整路径。
        BGM/主题曲 在目录里只写文件名（旧口径），前缀 audio/bgm/ 由此处补；
        音效（2026-11-07 新增分类）在目录里已是全路径 audio/sfx/…，原样返回。"""
        p = MUSIC_CATALOG[tid][3]
        return p if p.startswith("audio/") else "audio/bgm/" + p

    def music_is_sfx(tid):
        return MUSIC_CATALOG[tid][2] == "音效"

    def music_play_volume(tid):
        """音效按 audio_levels 的系数播（与游戏内 play_sfx 同一响度）；
        BGM 保持旧行为（不加系数），⛔ 不顺手改既有听感。"""
        if not music_is_sfx(tid):
            return 1.0
        try:
            return AUDIO_LEVEL.get(music_track_path(tid), 1.0)
        except Exception:
            return 1.0

    def music_categories_visible():
        """页签列表。音效分类**只在至少听过一条之后才出现**：
        ⛔ 不剧透（未听过的音效名一条都不显示，避免「刃声／液·溅开」这类名字提前泄面）
        ⛔ 零分母（灰条占位会把总数摊在玩家眼前，等于报缺口）
        主题曲 / BGM 保持既有形态（灰条占位 = 2026-09-13 定的口径），⛔ 不顺手改它。"""
        out = []
        for c in MUSIC_CATEGORIES:
            if c == "音效":
                if any(MUSIC_CATALOG[k][2] == c and is_music_unlocked(k) for k in MUSIC_CATALOG):
                    out.append(c)
            else:
                out.append(c)
        return out

    def music_gallery_play(tid, category, loop_mode):
        """音乐鉴赏统一播放入口：记录状态后播放。
        single → loop=True 单曲循环；list/shuffle → loop=False，播完由 timer 自动切曲。"""
        store.music_cur = tid
        store.music_category = category
        store.music_loop_mode = loop_mode
        try:
            _sfx = music_is_sfx(tid)
            renpy.music.play(music_track_path(tid),
                             loop=(loop_mode == "single" and not _sfx),
                             fadein=0.5, relative_volume=music_play_volume(tid))
        except Exception:
            pass

    def music_eof_advance():
        """在定时器执行时检查播放状态，再按当前模式切曲。"""
        if renpy.music.get_playing("music") is not None:
            return
        cur = store.music_cur
        if cur is None or music_is_sfx(cur):
            return
        ids = [tid for tid, *_ in music_by_category(store.music_category)
               if is_music_unlocked(tid) and not music_is_sfx(tid)]
        if not ids:
            return
        if store.music_loop_mode == "shuffle":
            # ⛔ 2026-10-12：改用 renpy.random.choice，随存档/回滚一致（原 Python random 切歌顺序读档后跳变）
            cands = [i for i in ids if i != cur]
            nxt = renpy.random.choice(cands) if cands else renpy.random.choice(ids)
        else:
            nxt = ids[(ids.index(cur) + 1) % len(ids)] if cur in ids else ids[0]
        try:
            renpy.music.play(music_track_path(nxt), loop=False,
                             fadein=0.15, relative_volume=music_play_volume(nxt))
        except Exception:
            return
        store.music_cur = nxt
        renpy.set_screen_variable("sel", nxt, screen="music_gallery")
        renpy.set_screen_variable("playing", nxt, screen="music_gallery")
        renpy.restart_interaction()

    def music_back_to_menu():
        """关闭档案；只有从标题页进入时才恢复 OP 和清理环境音。"""
        if store.main_menu:
            try:
                stop_ambience(fade=1.0)
                play_cue("op", fadein=0.5)
            except Exception:
                pass
        renpy.run(Return())

    # ---- CG 列表（按分类）----
    def cg_by_chapter(chapter, role=None):
        """返回该章节的所有 CG 条目（保持目录顺序）。
        role：仅 "角色特写" 分类生效（None/"全部" = 全部角色；否则按 PORTRAIT_ROLE 过滤）。"""
        result = []
        for cg_id, (name, ch, img) in CG_CATALOG.items():
            if chapter == "全部" or ch == chapter:
                if role is None or role == "全部" or PORTRAIT_ROLE.get(cg_id) == role:
                    result.append((cg_id, name, ch, img))
        return result

    def unlocked_chapters():
        """返回已出现至少 1 张 CG 的章节列表（用于分类页签）。"""
        seen = set()
        for cg_id, (name, ch, img) in CG_CATALOG.items():
            if is_cg_unlocked(cg_id):
                seen.add(ch)
        return [c for c in CG_CHAPTERS if c in seen]

    def portrait_roles_present():
        """返回有特写素材的角色列表（按 PORTRAIT_ORDER 排序）；用于角色选择卡。"""
        present = set(PORTRAIT_ROLE.values())
        return [r for r in PORTRAIT_ORDER if r in present]

    def portrait_rep(role):
        """返回该角色的代表特写 cg_id（最小编号）；无素材返回 None。"""
        cands = sorted(cid for cid, r in PORTRAIT_ROLE.items() if r == role)
        return cands[0] if cands else None

    # ---- 音乐列表（按分类）----
    def music_by_category(cat):
        """返回该分类的所有音频条目。"""
        result = []
        for tid, (name, artist, category, path) in MUSIC_CATALOG.items():
            if cat == "全部" or category == cat:
                result.append((tid, name, artist, category, path))
        return result

    def unlocked_categories():
        seen = set()
        for tid, (name, artist, category, path) in MUSIC_CATALOG.items():
            if is_music_unlocked(tid):
                seen.add(category)
        return [c for c in MUSIC_CATEGORIES if c in seen]

    # ---- 曲目上下切换（供音乐鉴赏屏的 ◀◀/▶▶ 按钮调用）----
    def music_prev_next(tid, cat, direction):
        """
        返回 (prev_tid, next_tid)。direction 仅为兼容签名，返回双向。
        找不到 tid 时返回 (None, None)。
        """
        # 2026-11-07：只在本分类**已解锁**的条目里切换。
        #   原来走全表 ⇒ ◀◀/▶▶ 能跳进没解锁的曲目（BGM 是既有小漏，音效则等于把「听过才出现」作废）；
        #   自动切曲 music_eof_advance 早就只取已解锁 ⇒ 此处对齐，两处口径一致。
        cur_list = [t for t in music_by_category(cat) if is_music_unlocked(t[0])]
        idx = -1
        for i, t in enumerate(cur_list):
            if t[0] == tid:
                idx = i
                break
        if idx < 0:
            return (None, None)
        prev_tid = cur_list[idx - 1][0] if idx > 0 else None
        next_tid = cur_list[idx + 1][0] if idx < len(cur_list) - 1 else None
        return (prev_tid, next_tid)


## ===========================================================================
## OP 主题曲默认解锁（2026-11-07 修复）
## ----------------------------------------------------------------------------
## 症状：MUSIC_CATALOG 第 1 条登记了 OP_ID(="bgm_op")，但全库零 unlock_music 调用
##   ⇒ 音乐鉴赏列表是 `if unlocked:`，未解锁**完全不渲染**（连灰框都没有）
##   ⇒ 玩家在「主题曲」页签里永远看不到主菜单主题曲。
## 依据：OP 是主菜单常驻曲目（每次进主菜单都在放），按"听过"语义属默认拥有；
##   与 ED 区分——ED 仍须结局解锁（epilogue.rpy:2612 unlock_music("bgm_ed")）。
## 口径：幂等 setdefault，不覆盖已有值、不新增其它键；init 5 保证 OP_ID 已定义
##   （OP_ID 在 data/audio_map.rpy 的 init -1 python 里，本文件 init offset = -1）。
## ===========================================================================
init 5 python:
    if not isinstance(persistent.unlocked_music, dict):
        persistent.unlocked_music = {}
    persistent.unlocked_music.setdefault(OP_ID, True)


## ===========================================================================
## 色盲符号兼容（复用 ADR-006 的 cb_label 或降级）
## ===========================================================================
init python:
    def gallery_symbol(kind):
        """色盲模式下返回符号，否则返回空字符串。"""
        if not preferences.colorblind:
            return ""
        symbols = {
            "primary": "●", "secondary": "◆", "tertiary": "▲",
            "neutral": "○", "warning": "△", "square": "□",
        }
        return symbols.get(kind, "")


## ===========================================================================
## CG 鉴赏屏
## ===========================================================================
screen cg_gallery(initial_chapter="全部", initial_role="全部", initial_sel=None):

    tag menu
    modal True

    default chapter = initial_chapter   # 2026-09-15 G-06：直达参数（默认"全部"向后兼容）
    default sel = initial_sel   # 2026-10-15：补直达参数（默认 None 向后兼容）
    default sel_idx = 0
    default role_filter = initial_role   # 角色特写分类的角色筛选（"全部"/role code）

    add Solid("#0a0806")

    ## 顶部栏：CG/Music 切换 + 标题 + 关闭（2026-09-13 修复：xpos 40→100 避开左上角装饰 0-80）
    hbox:
        xpos 100
        ypos 20
        xsize 1780
        spacing 12

        textbutton "CG 鉴赏":
            style "gallery_tab"
            selected True
            action ShowMenu("cg_gallery")

        textbutton "音乐鉴赏":
            style "gallery_tab"
            selected False
            action ShowMenu("music_gallery")


        textbutton "成就":
            style "gallery_tab"
            selected False
            action ShowMenu("achievement_gallery")

        ## DLC 第二功能（2026-09-21）：第 4 页签「结局」——回看中心
        ## （屏在 screens/ending_gallery.rpy；零分母、E7 未达成前不出现在列表）
        textbutton "结局":
            style "gallery_tab"
            selected False
            action ShowMenu("ending_gallery")

        # 🆕 2026-10-09 档案第 5 页签「解答」（屏在 screens/solution_gallery.rpy）
        textbutton "解答":
            style "gallery_tab"
            selected False
            action ShowMenu("solution_gallery")

        null xfill True

        text "有翼之暗 · 档案":
            size 18
            xoffset -156
            color "#8a8075"

    ## Esc 键快捷关闭（2026-09-13 修复：on "key" 语法在 Ren'Py 8.5 无效；
    ## 改用 renpy.Keymap(K_ESCAPE=...)；返回主菜单时恢复 bgm_op（music_back_to_menu））
    add renpy.Keymap(K_ESCAPE=Function(music_back_to_menu))

    ## 分类页签（2026-09-13 修复：显示所有章节，未解锁的 CG 点进去显示锁定状态）
    hbox:
        xpos 100
        ypos 90
        spacing 6

        textbutton gallery_symbol("neutral") + " 全部" action SetScreenVariable("chapter", "全部"):
            style "gallery_tab"
            selected (chapter == "全部")
        for ch in CG_CHAPTERS:
            textbutton gallery_symbol("neutral") + " " + ch action SetScreenVariable("chapter", ch):
                style "gallery_tab"
                selected (chapter == ch)

    null height 10


    ## 主体：左栏缩略图 + 中栏大图 + 右栏信息
    ## 2026-09-13 修复：ypos 130→150，避开分类页签（ypos 90 + 高 ~40 = 130）
    ## 2026-10-15：顶部角色筛选行已删（角色卡阵为唯一入口），主体统一 ypos 150
    hbox:
        xpos 100
        ypos 150
        xsize 1780
        ysize 860
        spacing 20

        ## 左栏：缩略图网格（3 列滚动）
        ## 2026-09-13 修复：viewport 360 宽，滚动条 18（gui.scrollbar_size）浮于右缘；
        ## 缩略图 100 + 间距 12 × 2 = 324 内容宽，末列右缘距滚动条左缘 360-324-18 = 18，不再被遮
        ## 2026-09-13 修复：Frame → Transform(fit="max")，缩略图保持原始比例不变形
        viewport:
            xsize 360
            ysize 880
            scrollbars "vertical"
            mousewheel True
            ## 🆕 2026-10-15：角色特写·全部 ⇒ 左栏显示「角色选择卡」（点卡进入该角色 CG），
            ##   替代原先平铺 376 张特写；顶部角色筛选行已删，本卡阵是唯一入口，
            ##   返回靠右栏信息面板的「← 全部角色」按钮。
            if chapter == "角色特写" and role_filter == "全部":
                vpgrid:
                    cols 3
                    spacing 12
                    for _r in portrait_roles_present():
                        $ _rcid = portrait_rep(_r)
                        button:
                            xsize 100
                            ysize 148
                            action [SetScreenVariable("role_filter", _r), SetScreenVariable("sel", _rcid)]
                            style "gallery_thumb_unlocked"
                            if _rcid is not None:
                                $ _rt = CG_THUMB.get(_rcid)
                                if _rt is not None:
                                    $ _rt_path, _rtw, _rth = _rt
                                else:
                                    $ _rt_path = "images/cg/" + CG_CATALOG[_rcid][2]
                                    $ _rtw, _rth = compute_fit_size(_rt_path, 96, 88)
                                add Transform(_rt_path, xsize=_rtw, ysize=_rth):
                                    xalign 0.5
                                    yalign 0.1
                            text PORTRAIT_NAMES[_r]:
                                size 14
                                color "#ece7dd"
                                xalign 0.5
                                yalign 1.0
            if not (chapter == "角色特写" and role_filter == "全部"):
                vpgrid:
                    cols 3
                    spacing 12
                    for idx, (cg_id, name, ch, img) in enumerate(cg_by_chapter(chapter, role_filter)):
                        $ unlocked = is_cg_unlocked(cg_id)
                        if unlocked:
                            ## 2026-09-17 性能修复：缩略图走预生成 thumb（fit 96×88，~2KB/张）。
                            ## 原先直接引用全尺寸原图（1920×1080 / 1057×1400，平均 272KB），
                            ## Ren'Py 每帧渲染/滚动都解码整张原图并上传 4-8MB GPU 纹理 → 点击/滚动卡。
                            ## CG_THUMB 尺寸为 init 缓存；thumb 缺失时（新加 CG 未跑 _gen_cg_thumbs.py）
                            ## 回退原图路径，功能不变。
                            $ _t = CG_THUMB.get(cg_id)
                            if _t is not None:
                                $ _t_path, _tw, _th = _t
                            else:
                                $ _t_path = "images/cg/" + img
                                $ _tw, _th = compute_fit_size(_t_path, 96, 88)
                            button:
                                xsize 100
                                ysize 148
                                action SetScreenVariable("sel", cg_id)
                                selected (sel == cg_id)
                                style "gallery_thumb_unlocked"
                                add Transform(_t_path, xsize=_tw, ysize=_th):
                                    xalign 0.5
                                    yalign 0.1
                                text name:
                                    size 15
                                    color "#ece7dd"
                                    xalign 0.5
                                    yalign 1.0
                        else:
                            button:
                                xsize 100
                                ysize 148
                                action None
                                style "gallery_thumb_locked"
                                add Solid("#1a140c")
                                text gallery_symbol("square"):
                                    size 36
                                    color "#333"
                                    xalign 0.5
                                    yalign 0.5

        ## 中栏：大图（可点击放大到全屏）
        ## 2026-09-13 修复：Frame → Transform(fit="max") 保持比例不变形；点击/F 进入全屏预览
        frame:
            xsize 900
            ysize 880
            padding (16, 16)
            style "gallery_main_frame"

            if sel is not None and is_cg_unlocked(sel):
                $ _img_path = "images/cg/" + CG_CATALOG[sel][2]
                $ _mw, _mh = compute_fit_size(_img_path, 868, 800)
                button:
                    xsize 868
                    ysize 800
                    action [SetVariable("cg_fullscreen_id", sel), ShowMenu("cg_fullscreen")]
                    style "gallery_zoom_btn"

                    add Transform(_img_path, xsize=_mw, ysize=_mh):
                        xalign 0.5
                        yalign 0.5

                text "▣ 点击大图全屏预览（Esc 返回）":
                    xalign 0.5
                    yalign 1.0
                    size 16
                    color "#6a5f4a"
            else:
                add Solid("#0a0806")
                text "（选择一张查看。）":
                    xalign 0.5
                    yalign 0.5
                    color "#555"
                    size 28

        ## 右栏：信息面板
        frame:
            xsize 340
            ysize 880
            padding (20, 20)
            style "gallery_info_frame"

            vbox:
                spacing 16
                if sel is not None and is_cg_unlocked(sel):
                    $ cn = CG_CATALOG[sel][0]
                    $ ch = CG_CATALOG[sel][1]
                    text cn:
                        size 32
                        color "#ece7dd"
                        font gui.chapter_font
                    text ch:
                        size 22
                        color "#b8924a"
                    null height 8
                    if chapter == "角色特写" and role_filter != "全部":
                        ## 2026-10-15：顶部角色筛选行删除后，这里是返回角色卡阵的唯一入口
                        textbutton "← 全部角色":
                            action SetScreenVariable("role_filter", "全部")
                            style "gallery_tab"
                    text "已解锁":
                        size 20
                        color "#555"
                else:
                    text "":
                        size 28
                        color "#333"

    # 屏幕四角哥特角花（公共领域纹样，染金 #b8924a，2026-09-13）
    add "images/ui/ui_orn_corner_ul.png" xpos 0 ypos 0 size (80, 80)
    add "images/ui/ui_orn_corner_ur.png" xpos 1920 ypos 0 xanchor 1.0 size (80, 80)
    add "images/ui/ui_orn_corner_dl.png" xpos 0 ypos 1080 yanchor 1.0 size (80, 80)
    add "images/ui/ui_orn_corner_dr.png" xpos 1920 ypos 1080 xanchor 1.0 yanchor 1.0 size (80, 80)

    ## 关闭按钮（2026-09-13 修复：放在装饰之后，按钮在装饰之上，xpos 1800 避开右上角装饰 1840-1920）
    textbutton "× 关闭" action Function(music_back_to_menu):
        xpos 1800
        xanchor 1.0
        ypos 20
        style "gallery_close"


## ===========================================================================
## CG 全屏预览（2026-09-13 新增：中栏图片 click / F 键进入）
## ===========================================================================
screen cg_fullscreen():

    tag menu
    modal True

    add Solid("#000000")

    ## Esc 返回 CG 鉴赏列表（F 键保留给窗口全屏快捷键，不占用）
    ## 2026-09-13 修复：on "key" 语法在 Ren'Py 8.5 无效，改用 renpy.Keymap(K_ESCAPE=...)
    add renpy.Keymap(K_ESCAPE=ShowMenu("cg_gallery"))

    if store.cg_fullscreen_id is not None and is_cg_unlocked(store.cg_fullscreen_id):
        ## 全屏图片（compute_fit_size 手动等比 fit，不依赖 Transform.fit 语义；
        ## 16:9 图 fit 到 1900×1020 得 1811×1020，非 16:9 图按短边 fit，两侧黑边，比例绝不拉伸）
        $ _fs_img = "images/cg/" + CG_CATALOG[store.cg_fullscreen_id][2]
        $ _fw, _fh = compute_fit_size(_fs_img, 1900, 1020)
        add Transform(_fs_img, xsize=_fw, ysize=_fh):
            xalign 0.5
            yalign 0.5

        ## 左上角：CG 名 + 章节
        vbox:
            xpos 40
            ypos 20
            spacing 4
            text "《" + CG_CATALOG[store.cg_fullscreen_id][0] + "》":
                size 28
                color "#ece7dd"
                font gui.chapter_font
            text CG_CATALOG[store.cg_fullscreen_id][1]:
                size 20
                color "#b8924a"

        ## 右上角：关闭按钮
        textbutton "× 关闭" action ShowMenu("cg_gallery"):
            xpos 1880
            xanchor 1.0
            ypos 20
            style "gallery_fullscreen_close"

        ## 底部提示
        text "按 Esc 返回档案列表":
            xalign 0.5
            yalign 1.0
            size 18
            color "#6a5f4a"

    else:
        ## 空态：未选 CG 或已锁定
        text "（未选择 CG。）":
            xalign 0.5
            yalign 0.4
            color "#555"
            size 32
        textbutton "× 关闭" action ShowMenu("cg_gallery"):
            xalign 0.5
            yalign 0.55
            style "gallery_fullscreen_close"


style gallery_tab is button
style gallery_tab_text is button_text
style gallery_thumb_unlocked is button
style gallery_thumb_locked is button
style gallery_main_frame is frame
style gallery_info_frame is frame
style gallery_close is button
style gallery_close_text is button_text

style gallery_tab:
    padding (16, 8, 16, 8)
    background Solid("#1a1610")
    hover_background Solid("#2a2218")
    selected_background Solid("#2a2218")

style gallery_tab_text:
    size 24
    color "#9a8f7a"

style gallery_thumb_unlocked:
    background Solid("#1a1815")
    hover_background Solid("#2a2218")
    selected_background Solid("#3a2a18")

style gallery_thumb_locked:
    background Solid("#1a140c")

style gallery_main_frame:
    background Solid("#121009")

style gallery_info_frame:
    background Solid("#121009")

style gallery_close:
    padding (16, 8, 16, 8)

style gallery_close_text:
    size 24
    color "#9a8f7a"

# 2026-09-13 新增：中栏图片点击按钮，完全透明（hover 加轻微金边提示）
style gallery_zoom_btn is button
style gallery_zoom_btn:
    background None
    hover_background Solid("#b8924a33")
    selected_background None

# 2026-09-13 新增：全屏 screen 的关闭按钮
style gallery_fullscreen_close is button
style gallery_fullscreen_close:
    padding (16, 8, 16, 8)
style gallery_fullscreen_close_text is button_text
style gallery_fullscreen_close_text:
    size 24
    color "#b8924a"


## ===========================================================================
## 音乐鉴赏屏
## ===========================================================================
screen music_gallery():

    tag menu
    modal True

    # 打开音乐鉴赏时停止当前 BGM。
    # 2026-09-13 关键修复：必须用 on "show"，不能用 $ 语句。
    # $ 语句在 screen 每次重新实例化时都会执行，而 Play action 播放后会
    # renpy.restart_interaction()（见 00action_audio.rpy Play.__call__），
    # 且 Play.periodic() 每 0.1s 检测 playing≠file 也会 restart —— 导致
    # screen 被反复重实例化 → $ stop 反复执行 → 刚播的音乐立刻被掐断。
    on "show" action Stop("music", fadeout=0.25)

    default category = "全部"
    default sel = None
    default playing = None
    default loop_mode = "single"  # single / list / shuffle
    default autoplay = False      # 2026-09-13：True=播完自动切曲（list/shuffle），手动停止后为 False

    add Solid("#0a0806")

    ## 顶部栏：CG/Music 切换 + 标题 + 关闭（2026-09-13 修复：xpos 40→100 避开左上角装饰）
    hbox:
        xpos 100
        ypos 20
        xsize 1780
        spacing 12

        textbutton "CG 鉴赏":
            style "gallery_tab"
            selected False
            action ShowMenu("cg_gallery")

        textbutton "音乐鉴赏":
            style "gallery_tab"
            selected True
            action ShowMenu("music_gallery")


        textbutton "成就":
            style "gallery_tab"
            selected False
            action ShowMenu("achievement_gallery")

        ## DLC 第二功能（2026-09-21）：第 4 页签「结局」——回看中心
        ## （屏在 screens/ending_gallery.rpy；零分母、E7 未达成前不出现在列表）
        textbutton "结局":
            style "gallery_tab"
            selected False
            action ShowMenu("ending_gallery")

        # 🆕 2026-10-09 档案第 5 页签「解答」（屏在 screens/solution_gallery.rpy）
        textbutton "解答":
            style "gallery_tab"
            selected False
            action ShowMenu("solution_gallery")

        null xfill True

        text "有翼之暗 · 档案":
            size 18
            xoffset -156
            color "#8a8075"

    ## Esc 键快捷关闭（2026-09-13 修复：on "key" 语法在 Ren'Py 8.5 无效；
    ## 改用 renpy.Keymap(K_ESCAPE=...)；返回主菜单时恢复 bgm_op（music_back_to_menu））
    add renpy.Keymap(K_ESCAPE=Function(music_back_to_menu))

    ## 分类页签（2026-09-13 修复：显示所有分类，未解锁的 CG 点进去显示锁定状态）
    hbox:
        xpos 100
        ypos 90
        spacing 6

        textbutton gallery_symbol("neutral") + " 全部" action SetScreenVariable("category", "全部"):
            style "gallery_tab"
            selected (category == "全部")
        for cat in music_categories_visible():
            textbutton gallery_symbol("neutral") + " " + cat action SetScreenVariable("category", cat):
                style "gallery_tab"
                selected (category == cat)

    null height 10

    ## 主体：左栏曲目列表 + 右栏信息+控制
    ## 2026-09-13 修复：ypos 130→150 避开分类页签（同 cg_gallery）；
    ## xpos 40→100 避开左下角装饰（0-80）；xsize 1840→1780
    ## 内容宽 = 700 + 20 + 900 = 1620 < 1780，右缘 100+1620=1720 < 1840 避开右下装饰
    hbox:
        xpos 100
        ypos 150
        xsize 1780
        ysize 860
        spacing 20

        ## 左栏：曲目列表
        viewport:
            xsize 700
            ysize 860
            scrollbars "vertical"
            mousewheel True
            vbox:
                spacing 8
                for idx, (tid, name, artist, cat, path) in enumerate(music_by_category(category)):
                    $ unlocked = is_music_unlocked(tid)
                    if unlocked:
                        # 2026-09-13 修复：用 renpy.music.get_playing() 判断真实播放状态，
                        # 避免 playing 变量与实际状态不同步（Play 失败时变量已置但没响）
                        $ is_playing = (playing == tid and renpy.music.get_playing("music") is not None)
                        button:
                            xsize 660
                            ysize 56
                            # 2026-09-13 修复：Play 会自动替换当前 music 通道的音频，
                            # 不需要先 Stop("music")；Stop 会让 Play 在同一 action 列表中失败。
                            # 2026-09-13：统一走 music_gallery_play（记录状态 + 按 loop_mode 决定循环）
                            action [
                                SetScreenVariable("sel", tid),
                                SetScreenVariable("playing", tid),
                                SetScreenVariable("autoplay", True),
                                Function(music_gallery_play, tid, category, loop_mode),
                            ]
                            selected (sel == tid)
                            style "music_item"
                            hbox:
                                spacing 12
                                xalign 0.0
                                yalign 0.5
                                if is_playing:
                                    text "▶":
                                        size 18
                                        color "#e8cf9a"
                                else:
                                    text gallery_symbol("primary"):
                                        size 18
                                        color "#b8924a"
                                text name:
                                    size 24
                                    color "#ece7dd"
                                    font gui.chapter_font
                                text artist:
                                    size 18
                                    color "#888888"
                    elif not music_is_sfx(tid):
                        # 音效走「未听过整行不渲染」：⛔ 不剧透「有这个音」+ ⛔ 零分母（灰条占位＝把总数摊开）
                        # BGM / 主题曲保持 2026-09-13 定的灰条占位口径，⛔ 不动
                        # 锁定条目与解锁条目完全同构（符号+曲名+艺术家，同字体同字号），
                        # 仅灰化+锁定背景区分；font 必须与解锁一致（gui.chapter_font），否则两行高度不齐
                        button:
                            xsize 660
                            ysize 56
                            action None
                            style "music_item_locked"
                            hbox:
                                spacing 12
                                xalign 0.0
                                yalign 0.5
                                text gallery_symbol("square"):
                                    size 18
                                    color "#3a352c"
                                text name:
                                    size 24
                                    color "#7a6f5e"
                                    font gui.chapter_font
                                text artist:
                                    size 18
                                    color "#5a5248"

        ## 右栏：信息 + 播放控制
        frame:
            xsize 900
            ysize 860
            padding (30, 30)
            style "gallery_info_frame"

            vbox:
                spacing 24
                if sel is not None and is_music_unlocked(sel):
                    $ cn = MUSIC_CATALOG[sel][0]
                    $ ca = MUSIC_CATALOG[sel][1]
                    $ cc = MUSIC_CATALOG[sel][2]
                    text cn:
                        size 40
                        color "#ece7dd"
                        font gui.chapter_font
                    text ca + " · " + cc:
                        size 24
                        color "#888888"
                else:
                    text "":
                        size 28
                        color "#333"
                    null height 120

                ## 播放控制条
                if sel is not None and is_music_unlocked(sel):
                    $ sp = music_track_path(sel)
                    # 2026-09-13 修复：用 renpy.music.get_playing() 判断是否有音频在 music 通道播放，
                    # 避免 playing 变量与实际状态不同步（Play 失败时变量已置但没响）
                    $ cur_is_playing = (renpy.music.get_playing("music") is not None)
                    $ _pn = music_prev_next(sel, category, 0)
                    $ prev_tid = _pn[0]
                    $ next_tid = _pn[1]

                    hbox:
                        xalign 0.5
                        spacing 30
                        yalign 0.5

                        ## 上一曲（2026-09-13：统一走 music_gallery_play，按 loop_mode 决定循环）
                        if prev_tid is not None:
                            textbutton "◀◀":
                                style "music_ctrl_btn"
                                action [
                                    SetScreenVariable("sel", prev_tid),
                                    SetScreenVariable("playing", prev_tid),
                                    SetScreenVariable("autoplay", True),
                                    Function(music_gallery_play, prev_tid, category, loop_mode),
                                ]
                        else:
                            textbutton "◀◀":
                                style "music_ctrl_btn"
                                action None

                        ## 播放 / 停止 双状态
                        if cur_is_playing:
                            textbutton "■ 停止":
                                style "music_ctrl_btn"
                                action [
                                    Stop("music", fadeout=0.3),
                                    SetScreenVariable("playing", None),
                                    SetScreenVariable("autoplay", False),
                                ]
                                selected True
                        else:
                            textbutton "▶ 播放":
                                style "music_ctrl_btn"
                                action [
                                    SetScreenVariable("playing", sel),
                                    SetScreenVariable("autoplay", True),
                                    Function(music_gallery_play, sel, category, loop_mode),
                                ]

                        ## 下一曲（2026-09-13：统一走 music_gallery_play，按 loop_mode 决定循环）
                        if next_tid is not None:
                            textbutton "▶▶":
                                style "music_ctrl_btn"
                                action [
                                    SetScreenVariable("sel", next_tid),
                                    SetScreenVariable("playing", next_tid),
                                    SetScreenVariable("autoplay", True),
                                    Function(music_gallery_play, next_tid, category, loop_mode),
                                ]
                        else:
                            textbutton "▶▶":
                                style "music_ctrl_btn"
                                action None

                    ## 循环模式（2026-09-13 实现：切换模式时若在播，按新模式重播当前曲）
                    hbox:
                        xalign 0.5
                        spacing 16
                        textbutton "单曲":
                            style "music_loop_btn"
                            selected (loop_mode == "single")
                            action [
                                SetScreenVariable("loop_mode", "single"),
                                If(playing is not None, true=Function(music_gallery_play, playing, category, "single"), false=NullAction()),
                            ]
                        textbutton "列表":
                            style "music_loop_btn"
                            selected (loop_mode == "list")
                            action [
                                SetScreenVariable("loop_mode", "list"),
                                If(playing is not None, true=Function(music_gallery_play, playing, category, "list"), false=NullAction()),
                            ]
                        textbutton "随机":
                            style "music_loop_btn"
                            selected (loop_mode == "shuffle")
                            action [
                                SetScreenVariable("loop_mode", "shuffle"),
                                If(playing is not None, true=Function(music_gallery_play, playing, category, "shuffle"), false=NullAction()),
                            ]

    ## 自动切曲检测（2026-09-13 实现列表/随机循环）：
    ## list/shuffle 模式且用户在播（autoplay），音乐自然播完（get_playing None）→ 切下一曲
    ## 2026-11-07：音效分类**不自动切**——音效时长 0.2–2s，自动切会变成闪烁式连播（听得见但听不清）；
    ##   音效一律「点一下放一次」，播完停住。
    if autoplay and loop_mode != "single" and category != "音效":
        timer 0.5 repeat True action Function(music_eof_advance, _update_screens=False)

    ## 底部关闭（2026-09-13 修复：放底部中央 x=960，完全避开四角装饰；
    ## action 用 ShowMenu("main_menu") 代替 MainMenu()，modal screen 可能不允许 MainMenu）
    textbutton "× 关闭" action Function(music_back_to_menu):
        xpos 960
        xanchor 0.5
        ypos 1040
        style "gallery_close"

    # 屏幕四角哥特角花（公共领域纹样，染金 #b8924a，2026-09-13）
    add "images/ui/ui_orn_corner_ul.png" xpos 0 ypos 0 size (80, 80)
    add "images/ui/ui_orn_corner_ur.png" xpos 1920 ypos 0 xanchor 1.0 size (80, 80)
    add "images/ui/ui_orn_corner_dl.png" xpos 0 ypos 1080 yanchor 1.0 size (80, 80)
    add "images/ui/ui_orn_corner_dr.png" xpos 1920 ypos 1080 xanchor 1.0 yanchor 1.0 size (80, 80)

    ## 关闭按钮（2026-09-13 修复：放在装饰之后，按钮在装饰之上，xpos 1800 避开右上角装饰 1840-1920）
    textbutton "× 关闭" action Function(music_back_to_menu):
        xpos 1800
        xanchor 1.0
        ypos 20
        style "gallery_close"


style music_item is button
style music_item_text is button_text
style music_item_locked is button
style music_ctrl_btn is button
style music_ctrl_btn_text is button_text
style music_loop_btn is button
style music_loop_btn_text is button_text

style music_item:
    background Solid("#1a1610")
    hover_background Solid("#2a2218")
    selected_background Solid("#2a2218")

style music_item_text:
    size 24
    color "#ece7dd"

style music_item_locked:
    background Solid("#1a140c")

style music_ctrl_btn:
    padding (20, 10, 20, 10)

style music_ctrl_btn_text:
    size 32
    color "#b8924a"

style music_loop_btn:
    padding (16, 6, 16, 6)
    background Solid("#1a1610")
    hover_background Solid("#2a2218")
    selected_background Solid("#3a2a18")

style music_loop_btn_text:
    size 20
    color "#9a8f7a"
    selected_color "#e8cf9a"


## ===========================================================================
## 章节标题过渡（with 语句） v2 · 2026-09-15
## ---------------------------------------------------------------------------
## P0 升级（原 v1 是黑底+单行+无跳过）：
##   · 纸底 #1a140c（暖黑棕）+ 金线细边 #b8924a
##   · 三行分层：卷号（accent）/ 标题（主）/ 日期·地点（muted）
##   · 打字机逐字（120ms/字）
##   · 白闪开场（0–0.18s 白闪，模拟快门）
##   · 停留 2.5s，任意鼠标按下 → 立即结束（renpy.earlyreturn 不适用 Transition）
##   · 兼容旧签名：chapter_title(num, title, subtitle=None)
##   · 新签名：chapter_title(num, title, date="", place="", subtitle=None)
##   · 铁律：日期用汉字数字（十二日），禁阿拉伯数字分母
## ===========================================================================
init python:
    import os
    import time
    from renpy.display.transition import Transition

    class ChapterTitle(Transition):
        """
        章节标题过渡 v2：白闪 → 打字机三行 → 停留 → 可跳过
        用法：
            with chapter_title("第一日", "第一日 · 赴馆", "十二月二日", "苍鸦城")
            with chapter_title("序章",  "序章 · 侦探事务所", "十二月一日")
        """
        def __init__(self, num, title, date=None, place=None, subtitle=None,
                     old_widget=None, new_widget=None, delay=3.6):
            # 兼容：v1 里第三参是 subtitle；这里保留——如果第三参是字符串且没有 date/place，
            # 就当作 subtitle（老调用不炸）。新调用则 date/place 走各自位。
            super(ChapterTitle, self).__init__(delay)
            self.num = num or ""
            self.title = title or ""
            self.date = date or ""
            self.place = place or ""
            self.subtitle = subtitle
            self.old_widget = old_widget
            self.new_widget = new_widget
            self.events = False

        def render(self, width, height, st, at):
            # ── 结束条件：到点 OR 用户点鼠标 ──
            ctx = renpy.game.context()
            mouse_hit = False
            try:
                mouse_hit = bool(ctx.mousebutton_pressed())
            except Exception:
                mouse_hit = False

            # 用户想跳过：允许，但让白闪+打字机打完再跳（st<0.4 时点鼠标不跳）
            if st >= self.delay or (mouse_hit and st > 0.4):
                self.events = True
                return renpy.render(self.new_widget, width, height, st, at)

            rv = renpy.Render(width, height)
            c = rv.canvas()

            # 1) 纸底
            c.rect("#1a140c", (0, 0, width, height))

            # 2) 金线细边框（双线感：外粗内细）
            # ⚠️ Ren'Py 8.5.3 Canvas.rect 无 radius 参数（圆角用 rounding=...）；lint 查不出，实测 TypeError
            c.rect("#b8924a", (60, 60, width - 60, height - 60))
            c.rect("#3a2a18", (72, 72, width - 72, height - 72))

            # 3) 白闪开场（0–0.18s）
            # ⚠️ Canvas.rect 无 alpha 参数——RGBA 走 4-tuple（Ren'Py 8.5.3 实测）
            if st < 0.18:
                flash_alpha = max(0, 1 - st / 0.18)
                flash_rgb = (255, 255, 255, int(flash_alpha * 255))
                c.rect(flash_rgb, (0, 0, width, height))

            # 4) 三行分层：卷号 / 标题 / 日期·地点
            #    打字机：st 从 0.18s 起，每 0.12s 显一个字
            type_delay = 0.12  # 每字 120ms
            lines = []
            if self.num:
                lines.append((self.num, "#b8924a", 72, "fonts/SourceHanSerifSC-Regular.otf"))
            if self.title:
                lines.append((self.title, "#ece7dd", 56, "fonts/SourceHanSerifSC-Regular.otf"))
            meta = "  ·  ".join(x for x in (self.date, self.place) if x)
            if meta:
                lines.append((meta, "#9a8f7a", 32, "fonts/SourceHanSansCN-Regular.otf"))
            if self.subtitle:
                lines.append((self.subtitle, "#9a8f7a", 32, "fonts/SourceHanSansCN-Regular.otf"))

            # 计算总高度（垂直居中）
            line_heights = []
            total_h = 0
            for txt, color, size, _font in lines:
                lh = size + 24  # 字号 + 行距
                line_heights.append(lh)
                total_h += lh
            if total_h > 0:
                total_h += (len(lines) - 1) * 12  # 行间额外 12px

            # 打字机：白闪结束后从 0.18s 起逐字显示
            # 每行起始时间累加：上一行结束后停 0.15s 再开始下一行
            y = (height - total_h) // 2
            cursor_t = 0.18
            for i, (txt, color, size, font) in enumerate(lines):
                lh = line_heights[i]
                if i > 0:
                    cursor_t += 0.15
                row_start = cursor_t
                row_chars = len(txt)
                # 当前行已打完？
                row_progress = st - row_start
                if row_progress <= 0:
                    visible = ""
                elif row_progress >= row_chars * type_delay:
                    visible = txt
                else:
                    n = max(1, int(row_progress / type_delay) + 1)
                    visible = txt[:n]

                if visible:
                    d = renpy.text.text.Text(visible, color=color, size=size,
                                             text_align=0.5, font=font)
                    tr = renpy.render(d, width, height, st, at)
                    tw, th = tr.get_size()
                    rv.blit(tr, ((width - tw) // 2, y + (lh - th) // 2))

                cursor_t = row_start + row_chars * type_delay
                y += lh + 12

            renpy.display.render.redraw(self, 0)

            # ── 截图钩子（2026-09-15）：环境变量 YYZA_SHOT_CHAPTER 设置时，
            #    在打字机完成后（st≈2.8s）截图一次。生产环境（未设）0 副作用。
            _shot_out = os.environ.get("YYZA_SHOT_CHAPTER")
            if _shot_out:
                # 首帧诊断：确认 transition 真的被执行
                if not getattr(self, "_shot_diag_done", False):
                    self._shot_diag_done = True
                    try:
                        with open(os.path.join(
                            os.path.join(config.basedir, "..", "tools"),
                            "_shot_chapter.log"), "a", encoding="utf-8") as _lf:
                            _lf.write("{} ChapterTitle v2 render 首次调用 st={:.2f} delay={:.2f}\n".format(
                                time.strftime("%H:%M:%S"), st, self.delay))
                    except Exception:
                        pass
                if not getattr(self, "_shot_taken", False) and st >= 2.8:
                    try:
                        _out_dir = os.path.join(config.basedir, "..", "tools")
                        _shot_path = os.path.join(_out_dir, _shot_out)
                        ok = renpy.screenshot(_shot_path)
                        self._shot_taken = True
                        try:
                            with open(os.path.join(_out_dir, "_shot_chapter.log"),
                                      "a", encoding="utf-8") as _lf:
                                _lf.write("{} 截图 chapter_title → {} ok={}\n".format(
                                    time.strftime("%H:%M:%S"), _shot_path, ok))
                        except Exception:
                            pass
                    except Exception as _exc:
                        try:
                            with open(os.path.join(
                                    os.path.join(config.basedir, "..", "tools"),
                                    "_shot_chapter.log"), "a", encoding="utf-8") as _lf:
                                _lf.write("{} chapter_title 截图失败 {!r}\n".format(
                                    time.strftime("%H:%M:%S"), _exc))
                        except Exception:
                            pass

            return rv

    # 保持原调用名 with chapter_title(...) 可用（transition 需 curry 包装）
    # ⚠️ 2026-09-15 实测：Transition.render 返回 Render 对象，Ren'Py 8.5.3 layout.py:909
    #    调 child.place 时崩溃（TypeError: 'str' object is not callable）。内建 Dissolve
    #    靠 rv.operation = DISSOLVE 特殊标志绕过；自绘内容型 Transition 无此通路。
    #    故弃用此过渡，改用 label chapter_title_intro + screen chapter_title_display（下方）。
    chapter_title = renpy.curry(ChapterTitle)


## ===========================================================================
## 章节标题 v3（2026-09-15）· label + screen 方案
## ---------------------------------------------------------------------------
## 弃用 Transition（见上方 chapter_title 注释），改为：
##   label chapter_title_intro(num, title, date, place)  —— 9 处调用点 jump 到这里
##   screen chapter_title_display                          —— 全屏纸底 + 三行分层
## 铁律：日期用汉字数字（十二日），禁阿拉伯数字分母。
## 视觉：纸底 #1a140c + 三行分层（卷号 accent / 标题主 / 日期·地点 muted）
## 动效：dissolve 0.3s 淡入 → 停留 3.3s → 淡出（pause 3.6s 总计）
##       用户点击鼠标可随时跳过（Ren'Py pause 默认行为）
## ===========================================================================
init python:
    import os as _ct_os
    import time as _ct_time

    def _shot_chapter_if_needed():
        """环境变量 YYZA_SHOT_CHAPTER 设置时截图，生产环境（未设）0 副作用。"""
        _out = _ct_os.environ.get("YYZA_SHOT_CHAPTER")
        if not _out:
            return
        try:
            _out_dir = _ct_os.path.join(config.basedir, "..", "tools")
            _path = _ct_os.path.join(_out_dir, _out)
            ok = renpy.screenshot(_path)
            try:
                with open(_ct_os.path.join(_out_dir, "_shot_chapter.log"),
                          "a", encoding="utf-8") as _f:
                    _f.write("{} 截图 chapter_title → {} ok={}\n".format(
                        _ct_time.strftime("%H:%M:%S"), _path, ok))
            except Exception:
                pass
        except Exception as _exc:
            try:
                with open(_ct_os.path.join(
                        _ct_os.path.join(config.basedir, "..", "tools"),
                        "_shot_chapter.log"), "a", encoding="utf-8") as _f:
                    _f.write("{} chapter_title 截图失败 {!r}\n".format(
                        _ct_time.strftime("%H:%M:%S"), _exc))
            except Exception:
                pass


label chapter_title_intro(num, title, date=None, place=None):
    # 惰性偏好设置：仅 YYZA_SHOT_CHAPTER 环境变量设定时生效（生产环境 0 副作用）
    # 背景：--warp = full_restart() 会清空 init 阶段设的 afm_enable / config.skipping，
    #       导致 pause 被 skip 模式跳过。此处重设偏好让 pause 正常等待。
    # 生产环境（未设 YYZA_SHOT_CHAPTER）时 if 块跳过，0 副作用。
    $ _shot_env = os.environ.get("YYZA_SHOT_CHAPTER")
    if _shot_env:
        $ renpy.config.line_log = True
        $ _prefs = renpy.game.preferences
        $ _prefs.afm_enable = True
        $ _prefs.afm_time = 1.0
        $ _prefs.using_afm_enable = False
        $ _prefs.afm_after_click = False
        $ _prefs.text_cps = 0
        $ _prefs.skip_unseen = False
        $ renpy.config.skipping = "skip"

    $ store.ct_num = ""
    $ store.ct_title = ""
    $ store.ct_date = ""
    $ store.ct_place = ""
    # 🔴 打字机 v1（2026-09-18）：逐字显示（P1 打磨项①）。
    #   顺序：卷号 → 标题 → 日期·地点（meta 组合串）；每字 pause 0.05s。
    #   meta 组合提前拼进 ct_date（screen 的 "  ・  ".join((ct_date, ct_place))
    #   在 ct_place="" 时输出 = 完整 meta 串），screen 零改动。
    #   ⛔ 快进（skip）时 renpy.pause 立即返回 → 打字机自然加速，符合预期。
    #   ⛔ 截图钩子保持在全字态之后（等 dissolve + 逐字完成），位置不变。
    show screen chapter_title_display with dissolve
    pause 1.0                              # 等 dissolve 完成（1.0s）
    $ _ct_meta_full = "  ・  ".join(x for x in (date or "", place or "") if x)
    python:
        for _ch in num:                   # 卷号（通常 2 字）
            store.ct_num += _ch
            renpy.pause(0.05)
        for _ch in title:                 # 标题（≤5 字）
            store.ct_title += _ch
            renpy.pause(0.05)
        store.ct_date = ""
        for _ch in _ct_meta_full:         # 日期·地点（≤10 字）
            store.ct_date += _ch
            renpy.pause(0.05)
    $ _shot_chapter_if_needed()            # 截图钩子（打字机已完成，全字态）
    pause 3.1                              # 停留剩余时间（用户可点击跳过）
    hide screen chapter_title_display
    $ store.current_chapter = num
    $ sync_story_day_to_chapter(num)
    $ chapter_autosave(num)
    return


screen chapter_title_display():
    # 全屏纸底
    ## 2026-11-17：screen default 只在 show 时取一次值，打字机随后写 store 收不到
    ## ⇒ 改为屏体逐帧重读（否则 9 处章节卡只剩空框）
    $ _ct_num = getattr(store, "ct_num", "")
    $ _ct_title = getattr(store, "ct_title", "")
    $ _ct_date = getattr(store, "ct_date", "")
    $ _ct_place = getattr(store, "ct_place", "")
    ## 全屏纸底（2026-11-17）：切图可用则铺纸底，缺图回退纯色
    if renpy.loadable("images/ui/ui_chapter_bg.png"):
        add "images/ui/ui_chapter_bg.png"
    else:
        add Solid("#1a140c")

    # 金线外框（60px 边距，用两条 Solid 拼边框线）
    # 上边框
    add Solid("#b8924a"):
        xpos 60
        ypos 60
        xsize 1799
        ysize 2
    # 下边框
    add Solid("#b8924a"):
        xpos 60
        ypos 1018
        xsize 1799
        ysize 2
    # 左边框
    add Solid("#b8924a"):
        xpos 60
        ypos 60
        xsize 2
        ysize 960
    # 右边框
    add Solid("#b8924a"):
        xpos 1858
        ypos 60
        xsize 2
        ysize 960

    # 内圈细线（72px 边距，更暗的金色）
    add Solid("#3a2a18"):
        xpos 72
        ypos 72
        xsize 1775
        ysize 2
    add Solid("#3a2a18"):
        xpos 72
        ypos 1006
        xsize 1775
        ysize 2
    add Solid("#3a2a18"):
        xpos 72
        ypos 72
        xsize 2
        ysize 936
    add Solid("#3a2a18"):
        xpos 1846
        ypos 72
        xsize 2
        ysize 936

    # 三行文本居中
    vbox:
        xalign 0.5
        yalign 0.5
        xfill True
        spacing 16

        if _ct_num:
            text _ct_num:
                size 72
                color "#b8924a"
                font "fonts/SourceHanSerifSC-Regular.otf"
                yalign 0.5
                xalign 0.5

        if _ct_title:
            text _ct_title:
                size 56
                color "#ece7dd"
                font "fonts/SourceHanSerifSC-Regular.otf"
                yalign 0.5
                xalign 0.5

        $ _ct_meta = "  ・  ".join(x for x in (_ct_date, _ct_place) if x)
        if _ct_meta:
            text _ct_meta:
                size 32
                color "#9a8f7a"
                font "fonts/SourceHanSansCN-Regular.otf"
                yalign 0.5
                xalign 0.5


## ===========================================================================
## 主菜单入口（2026-09-13 清理：screens.rpy 直接 ShowMenu("cg_gallery")，label 版本为死代码已删）
## ===========================================================================


## ===========================================================================
## 成就墙（C-3 · P2 · 2026-09-18）
## ---------------------------------------------------------------------------
## 借 persistent 零新基建：所有成就直接读现有 persistent 字段计算，
## 不写新持久化——解锁状态 = 当前 persistent 的派生值。
## 顶部页签接入 cg_gallery / music_gallery 同款 tab 体系。
## ===========================================================================
init python:

    def _ach_count(d):
        """安全计数 dict/list 的已解锁数。"""
        try:
            if d is None:
                return 0
            return len(d)
        except Exception:
            return 0

    def get_achievements():
        """返回成就列表 [(id, 名称, 描述, 已解锁bool, 进度str)]。"""
        pe = persistent
        achievements = []

        # 2026-11-21 主人点名复核「初入洋馆开局即达成」：week 初值 1＝一周目起点
        #  （variables.rpy:173、week.rpy:28-29，d1_arrival.rpy:38 注「初始值 1 正是一周目」）
        #  ⇒ 与设一致，**保留**，不按缺陷处理。
        # --- 周目进度 ---
        w = getattr(pe, "week_ever_reached", 1) or 1
        achievements.append(("first_step", "初入洋馆", "抵达第一日",
                            w >= 1, ""))
        achievements.append(("week2", "双线回忆", "通关一周目，进入二周目",
                            w >= 2, ""))
        achievements.append(("week3", "真相之翼", "通关二周目，进入三周目",
                            w >= 3, ""))

        # --- 结局 ---
        endings = getattr(pe, "achieved_endings", []) or []
        unique_endings = len(set(endings).intersection(range(1, 8)))
        achievements.append(("first_ending", "初见解答", "达成任意结局",
                            unique_endings >= 1, ""))
        achievements.append(("all_endings", "七层全览", "达成全部 7 个结局",
                            unique_endings >= 7, ""))

        # --- 人物 ---
        chars = getattr(pe, "unlocked_chars", {}) or {}
        nc = _ach_count(chars)
        achievements.append(("half_chars", "半壁人物", "邂逅 10 位以上角色",
                            nc >= 10, ""))
        achievements.append(("all_chars", "全馆肖像", "邂逅全部 20 位角色",
                            nc >= 20, ""))

        # --- CG ---
        cgs = getattr(pe, "unlocked_cg", {}) or {}
        ncg = _ach_count(cgs)
        achievements.append(("half_cg", "画中真意", "解锁半数以上 CG",
                            ncg >= 10, ""))
        achievements.append(("all_cg", "画壁全集", "解锁全部 CG",
                            ncg >= 20, ""))

        # --- 音乐 ---
        mus = getattr(pe, "unlocked_music", {}) or {}
        # 2026-11-07：音效鉴赏与曲目共用 persistent.unlocked_music 命名空间，
        #   计数必须排除「音效」分类——否则听够 20 个音效就能拿下「全曲收录」（判据错位）。
        nmus = _ach_count({k: v for k, v in mus.items()
                           if k in MUSIC_CATALOG and MUSIC_CATALOG[k][2] != "音效"})
        achievements.append(("half_music", "旋律之耳", "解锁半数以上曲目",
                            nmus >= 10, ""))
        achievements.append(("all_music", "全曲收录", "解锁全部曲目",
                            nmus >= 20, ""))

        # --- 追记层 ---
        ml = getattr(pe, "max_layer_ever", 0) or 0
        achievements.append(("layer3", "追记者", "追记达到第 3 层",
                            ml >= 3, ""))
        achievements.append(("layer6", "全知之眼", "追记达到第 6 层",
                            ml >= 6, ""))

        # --- 推理链结业挑战（2026-12-19 新增）---
        #   completed_reasoning_chains 为 store 级（随存档）；RC_M_ 为结业挑战链。
        #   判定用集合包含（幂等）；进度字符串不设「X/Y」分母，只报已完成数。
        _rc_done = set(completed_reasoning_chains)
        _rc_m_all = {"RC_M_001", "RC_M_002", "RC_M_003", "RC_M_004", "RC_M_005"}
        _rc_m_first = {"RC_M_001", "RC_M_002"}
        achievements.append(("logic_apprentice", "逻辑学徒", "完成结业挑战前两级",
                            _rc_m_first.issubset(_rc_done),
                            ""))
        achievements.append(("proof_master", "证明大师", "完成结业挑战全部五级",
                            _rc_m_all.issubset(_rc_done),
                            ""))
        # 逻辑完备性：全部非定量推理链完成（含主线链与结业链）＋定量链（RC_QUANT_WINDOW）
        #   新进度读取填空或手帐的完成记录；旧档只有奖励线索，也视作完成。
        _rc_all = set(REASONING_CHAINS.keys())
        _rc_quant = {c for c in _rc_all if REASONING_CHAINS[c].get("puzzle_id")}
        _rc_main = _rc_all - _rc_quant
        _qdone = set(getattr(store, "completed_quant_puzzles", set()) or set())
        _complete_main = _rc_main.issubset(_rc_done)
        _complete_quant = all(
            has(REASONING_CHAINS[c].get("reward_clue") or "") or
            (c in _rc_done) or (c in _qdone)
            for c in _rc_quant
        )
        _complete_all = _complete_main and _complete_quant
        achievements.append(("logical_completeness", "逻辑完备性", "完成全部形式证明",
                            _complete_all,
                            ""))

        return achievements


screen achievement_gallery():
    tag menu
    modal True

    add Solid("#0a0806")

    ## 顶部栏（与 cg_gallery / music_gallery 一致）
    hbox:
        xpos 100
        ypos 20
        xsize 1780
        spacing 12

        textbutton "CG 鉴赏":
            style "gallery_tab"
            selected False
            action ShowMenu("cg_gallery")

        textbutton "音乐鉴赏":
            style "gallery_tab"
            selected False
            action ShowMenu("music_gallery")

        textbutton "成就":
            style "gallery_tab"
            selected True
            action ShowMenu("achievement_gallery")

        ## DLC 第二功能（2026-09-21）：第 4 页签「结局」——回看中心
        ## （屏在 screens/ending_gallery.rpy；零分母、E7 未达成前不出现在列表）
        textbutton "结局":
            style "gallery_tab"
            selected False
            action ShowMenu("ending_gallery")

        # 🆕 2026-10-09 档案第 5 页签「解答」（屏在 screens/solution_gallery.rpy）
        textbutton "解答":
            style "gallery_tab"
            selected False
            action ShowMenu("solution_gallery")

        null xfill True

        text "有翼之暗 · 档案":
            size 18
            color "#8a8075"

        textbutton "× 关闭":
            style "gallery_close"
            action Function(music_back_to_menu)

    add renpy.Keymap(K_ESCAPE=Function(music_back_to_menu))

    ## 进度总览
    $ _ach = get_achievements()
    $ _unlocked = sum(1 for a in _ach if a[3])

    # 🔴 2026-10-10 修（宪法 C3 零分母）：原写
    #   `text "已解锁 {}/{}".format(_unlocked, len(_ach))`
    #   —— x/N 计数，且「已解锁 x」直接暴露缺口（§一·补2 b3.3 第①＋④类）。
    #   ⇒ 改为不带计数的栏目名。下方成就网格本身已按解锁态区分呈现。
    text "档案 · 你留下的痕迹":
        size 22
        color "#b8924a"
        xpos 100
        ypos 90

    ## 成就网格（2列×8行=16格，对齐 get_achievements() 当前16条；
    ##   历史写死 2×7=14，第15/16条直接 Grid overfull 崩屏 —— 2026-10-07 修）
    grid 2 8:
        xpos 100
        ypos 140
        xsize 1780
        ysize 820
        spacing 12

        for _a in _ach:
            $ _aid, _aname, _adesc, _aunlocked, _aprog = _a
            $ _border_col = "#b8924a" if _aunlocked else "#3a3428"
            frame:
                padding (16, 10)
                background (Solid("#2a2015") if _aunlocked else Solid("#141008"))
                has vbox

                hbox:
                    spacing 10
                    text ("●" if _aunlocked else "○"):
                        size 18
                        color ("#b8924a" if _aunlocked else "#3a3428")

                    vbox:
                        text _aname:
                            size 20
                            color ("#e8e0d0" if _aunlocked else "#5a5248")
                        text _adesc:
                            size 14
                            color ("#8a8075" if _aunlocked else "#4a4438")
                        # 2026-11-21：原「text _aprog」（0/7、0/20、0 张、0 题…）
                        # 属 x/N 与计数缺口 ⇒ 按宪法 C3「零分母」整行移除；
                        # 成就页只留 名称＋描述＋实心/空心点。


## ===========================================================================
## 玩家档案 v1（C-4 · P1 · 2026-09-18）
## ---------------------------------------------------------------------------
## 设计核心：玩家自己就是被审判的对象（第六层）。
## ① 作者笔记：随周目/结局解锁，藏在档案页
## ② 心理倾向：三档符号，复用 ADR-006 色盲符号库
## ③ 档案页挂手帐第 6 页签（△ warning 符号）
## ===========================================================================
init python:

    def get_player_profile():
        """返回玩家档案数据：(倾向档, 倾向名, 已解锁笔记列表)。"""
        pe = persistent

        # 心理倾向三档（基于 max_layer_ever）
        ml = getattr(pe, "max_layer_ever", 0) or 0
        if ml >= 5:
            tier = "primary"      # ●
            tier_name = "审判者"
        elif ml >= 2:
            tier = "secondary"    # ◆
            tier_name = "追问者"
        else:
            tier = "neutral"     # ○
            tier_name = "旁观者"

        # 作者笔记（随进度解锁）
        w = getattr(pe, "week_ever_reached", 1) or 1
        endings = getattr(pe, "achieved_endings", []) or []
        unique_endings = len(set(endings).intersection(range(1, 8)))

        notes = []
        if w >= 2:
            notes.append(("note1", "你以为你在推理。其实你只是在读一个已经写好的答案。"))
        if w >= 2:
            notes.append(("note2", "你开始记得了。记得的不是真相——是你自己曾经的选择。"))
        if w >= 3:
            notes.append(("note3", "你就是答案。不是某个人——是读到这里的你。"))
        if unique_endings >= 7:
            notes.append(("note4", "——结束了吗？没有。因为你还在读。"))

        return (tier, tier_name, notes, ml, w, unique_endings)
