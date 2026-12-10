# 《有翼之暗》音频映射表 + 安全播放 helper
#
# 用法：在 script 的每个 passage label 开头插入 `$ play_bg("<passage>")`。
# 由 tools/_inject_bgm_calls.py 自动注入（已注入 ch01/02/03）。
#
# 设计要点（版权已放宽：个人作品/不流通/不商用，只看氛围）：
#   - MUSIC[passage] = 文件名（位于 game/audio/bgm/）。值为 None 表示「该段静音/停乐」。
#   - 文件缺失时不报错、不崩：play_bg 用 renpy.loadable 先探测，缺失则静默跳过。
#   - 同一曲已在播则不再重启，避免搜查枢纽循环段反复重启。
# 真实文件请按 docs/05_音频/BGM下载清单_20260911.md 取得后放入 game/audio/bgm/ 即自动生效。

# --------------------------------------------------------------------------
# init -1：主题曲（OP / ED）单点定义 —— ⭐ 换曲只改这里
# --------------------------------------------------------------------------
# ⚠ 必须用 `init -1`：本表的 OP/ED 常量被 systems/gallery.rpy 的 init 块
#   （MUSIC_CATALOG）在**初始化期**引用。init 块之间无加载顺序保证，
#   `init -1` 早于所有普通 init 块执行，可消除跨文件顺序依赖（2026-09-14 lint 实证）。
#
# 三字段分工：
#   _ID     档案 track_id（写入 persistent.unlocked_music，跨版本稳定 → 勿改）
#   _TRACK  文件名（audio/bgm/ 下）。换曲 = 只改这一行，_PATH 自动跟随
#   _PATH   派生路径 → 勿手改
# 引用方（不要写字符串字面量，一律走本表）：
#   screens.rpy main_menu        → Function(unlock_music, cue_id("op")) + Function(play_cue, "op")
#   script/epilogue.rpy ED 黑场  → play_cue("ed", loop=False)
#   systems/gallery.rpy          → cue_track("op") / cue_id("op") / play_cue("op")
#   剧本任意段落                  → play_bg("op") / play_bg("ed")

# 密室庄独立稿音频豁免（§6.7）：True 时环境音脱离六层抽离、恢复满档。
default manor_audio_free = False

init -1 python:

    OP_ID    = "bgm_op"        # 档案 track_id（save 兼容）
    OP_TRACK = "bgm_op.mp3"    # v9 占位：Tempting Secrets —— 片头 / 主菜单主题曲
    OP_PATH  = "audio/bgm/" + OP_TRACK
    ED_ID    = "bgm_ed"
    ED_TRACK = "bgm_ed.mp3"    # v9 占位：Angels We Have Heard (piano) —— 片尾曲
    ED_PATH  = "audio/bgm/" + ED_TRACK

    CUE_PATHS  = {"op": OP_PATH,  "ed": ED_PATH}
    CUE_TRACKS = {"op": OP_TRACK, "ed": ED_TRACK}
    CUE_IDS    = {"op": OP_ID,    "ed": ED_ID}

    def cue_path(cue):
        """语义名（'op'/'ed'）→ 可播放路径。未知名返回 None（调用方静默跳过）。"""
        return CUE_PATHS.get(cue)

    def cue_track(cue):
        """语义名 → 文件名（供 gallery MUSIC_CATALOG 引用，保持单一事实源）。"""
        return CUE_TRACKS.get(cue)

    def cue_id(cue):
        """语义名 → 档案 track_id（unlock_music 键，跨版本稳定）。"""
        return CUE_IDS.get(cue)

init python:

    # ------------------------------------------------------------------
    # BGM 映射：passage label 名 -> bgm 文件名（audio/bgm/ 下）
    # None = 该段静音（终局/黑场/故意断裂）
    #
    # 🔖 预留库存（无 live cue 指向 · ⛔ 勿删、勿为挂而挂；审计已白名单）：
    #   · bgm_sad_waltz.mp3 —— Incompetech "Devonshire Waltz Andante"
    #     原为旧 cue `ch3_after_curtain` 的「终章落幕·悲伤华尔兹」。该 label
    #     2026-09-15 更名 `e5_outro` 后，五个收束段统一改走「显式继承父段音乐」
    #     （`play_bg("ch3_final_scene")`＝静；听觉连贯为**刻意设计**，见看板 §Q-04 裁定）
    #     → 2026-09-19 清 7 条旧 label 死 cue 时随旧键一并下架，留库存备后续调用。
    #
    # 🔖 显式继承父段音乐（label 名 ≠ play_bg 名·审计已白名单；看板 §Q-04② 裁定）：
    #   设计意图：结局 e1~e5_outro 与二周目异变点共用父段音乐，达成"听觉连贯"。
    #   `tools/_audio_gap_report.py` 的 INTENTIONAL_INHERITANCE 白名单与本表同源。
    #   ① 五个收束段（09-15 从 *_after_curtain 统一命名而来，均显式继承父段）：
    #     · e1_outro (d4_sizuma.rpy:1175)   → play_bg("n1_accept")       [N1 认同→E1]
    #     · e2_outro (n3_vote.rpy:276)      → play_bg("n2_correct")      [N3 沉默→E2]
    #     · e3_outro (n3_vote.rpy:174)      → play_bg("n3_agree")        [N3 选对→E3]
    #     · e4_outro (d8_l4_reveal.rpy:1273) → play_bg("n4_stuck")       [N4 停层→E4]
    #     · e5_outro (epilogue.rpy:1279)    → play_bg("ch3_final_scene") [L5 闭幕→E5，静+风铃+心跳]
    #   ② d1_arrival.rpy 二周目异变点（共用"异界"基底 bgm_eerie.mp3，叠加 sound_dissonance）：
    #     · search_raven_tower   (d1_arrival.rpy:818) → play_bg("search_gate")
    #     · search_greenhouse    (d1_arrival.rpy:841) → play_bg("search_gate")
    #     · search_rose_pergola  (d1_arrival.rpy:864) → play_bg("search_gate")
    # ------------------------------------------------------------------
    MUSIC = {
        "nohu_ch19_palace_courtyard": "bgm_nohu_shrine_far.ogg",   # bg_nohu_palace_courtyard（自动补全 · nohu_ch19.rpy）
        "nohu_ch19_palace_dusk": "bgm_nohu_shrine_far.ogg",   # bg_nohu_palace_dusk（自动补全 · nohu_ch19.rpy）
        "nohu_ch19_senbon_kitchen": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon_kitchen（自动补全 · nohu_ch19.rpy）
        "nohu_ch20_senbon_kitchen": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon_kitchen（自动补全 · nohu_ch20.rpy）
        "nohu_ch21_villagers_gather": "bgm_nohu_confront_low.ogg",   # bg_nohu_villagers_gather（自动补全 · nohu_ch21.rpy）
        "nohu_ch21_villagers_lane": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_lane（自动补全 · nohu_ch21.rpy）
        "nohu_ch21_senbon_veranda": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon_veranda（自动补全 · nohu_ch21.rpy）
        "nohu_ch22_ruin": "bgm_nohu_ruin.ogg",   # bg_nohu_ruin（自动补全 · nohu_ch22.rpy）
        "nohu_ch22_mountain_path": "bgm_nohu_mountain.ogg",   # bg_nohu_mountain_path（自动补全 · nohu_ch22.rpy）
        "nohu_ch23_sakura_riverbank": "bgm_nohu_sakura.ogg",   # bg_nohu_sakura_riverbank（自动补全 · nohu_ch23.rpy）
        "nohu_ch23_riverbed": "bgm_nohu_water_still.ogg",   # cg_nohu_riverbed（自动补全 · nohu_ch23.rpy）
        "nohu_ch23_senbon_veranda": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon_veranda（自动补全 · nohu_ch23.rpy）
        "nohu_ch23_village": "bgm_nohu_village_calm.ogg",   # bg_nohu_village（自动补全 · nohu_ch23.rpy）
        "nohu_ch24_ruin": "bgm_nohu_ruin.ogg",   # bg_nohu_ruin（自动补全 · nohu_ch24.rpy）
        "nohu_ch24_senbon_living_ruin": "bgm_nohu_ruin.ogg",   # bg_nohu_senbon_living_ruin（自动补全 · nohu_ch24.rpy）
        "nohu_ch25_ruin": "bgm_nohu_ruin.ogg",   # bg_nohu_ruin（自动补全 · nohu_ch25.rpy）
        "nohu_ch25_palace": "bgm_nohu_shrine_far.ogg",   # bg_nohu_palace（自动补全 · nohu_ch25.rpy）
        "nohu_ch25_palace_naiden": "bgm_nohu_mirror.ogg",   # bg_nohu_palace_naiden（自动补全 · nohu_ch25.rpy）
        "nohu_ch26_gate_crest": "bgm_nohu_mirror.ogg",   # cg_nohu_gate_crest（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_noh_stage": "bgm_nohu_kagura.ogg",   # cg_nohu_noh_stage（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_riverbed": "bgm_nohu_water_still.ogg",   # cg_nohu_riverbed（自动补全 · nohu_ch26.rpy）
        "nohu_ch12_kasumi": "bgm_nohu_forest.ogg",   # bg_nohu_kasumi（自动补全 · nohu_ch12.rpy）
        "nohu_ch13_senbon_veranda": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon_veranda（自动补全 · nohu_ch13.rpy）
        "nohu_ch13_road_end": "bgm_nohu_dread.ogg",   # bg_nohu_road_end（自动补全 · nohu_ch13.rpy）
        "nohu_ch13_village_night": "bgm_nohu_night_creep.ogg",   # bg_nohu_village_night（自动补全 · nohu_ch13.rpy）
        "nohu_ch14_villagers_paddy": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_paddy（自动补全 · nohu_ch14.rpy）
        "nohu_ch14_senbon_room": "bgm_nohu_unease.ogg",   # bg_nohu_senbon_room（自动补全 · nohu_ch14.rpy）
        "nohu_ch15_senbon_room": "bgm_nohu_unease.ogg",   # bg_nohu_senbon_room（自动补全 · nohu_ch15.rpy）
        "nohu_ch15_slatted_room": "bgm_nohu_ruin.ogg",   # bg_nohu_slatted_room（自动补全 · nohu_ch15.rpy）
        "nohu_ch15_village": "bgm_nohu_village_calm.ogg",   # bg_nohu_village（自动补全 · nohu_ch15.rpy）
        "nohu_ch15_senbon": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon（自动补全 · nohu_ch15.rpy）
        "nohu_ch16_villagers_lane": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_lane（自动补全 · nohu_ch16.rpy）
        "nohu_ch16_backyard": "bgm_nohu_village_calm.ogg",   # bg_nohu_backyard（自动补全 · nohu_ch16.rpy）
        "nohu_ch16_kouyou_road": "bgm_nohu_mountain.ogg",   # bg_nohu_kouyou_road（自动补全 · nohu_ch16.rpy）
        "nohu_ch16_east_hill_house": "bgm_nohu_memory.ogg",   # bg_nohu_east_hill_house（自动补全 · nohu_ch16.rpy）
        "nohu_ch16_south_ruin_mansion": "bgm_nohu_ruin.ogg",   # bg_nohu_south_ruin_mansion（自动补全 · nohu_ch16.rpy）
        "nohu_ch17_attic": "bgm_nohu_night_creep.ogg",   # bg_nohu_attic（自动补全 · nohu_ch17.rpy）
        "nohu_ch17_storehouse": "bgm_nohu_doll.ogg",   # bg_nohu_storehouse（自动补全 · nohu_ch17.rpy）
        "nohu_ch17_village": "bgm_nohu_village_calm.ogg",   # bg_nohu_village（自动补全 · nohu_ch17.rpy）
        "nohu_ch18_river": "bgm_nohu_water_still.ogg",   # bg_nohu_river（自动补全 · nohu_ch18.rpy）
        "nohu_ch18_dorm_exterior": "bgm_nohu_night_creep.ogg",   # bg_nohu_dorm_exterior（自动补全 · nohu_ch18.rpy）
        "nohu_ch0001_mountain_path": "bgm_nohu_mountain.ogg",   # bg_nohu_mountain_path（自动补全 · nohu_ch00-01.rpy）
        "nohu_ch04_backyard": "bgm_nohu_village_calm.ogg",   # bg_nohu_backyard（自动补全 · nohu_ch04.rpy）
        "nohu_ch04_heron_pond": "bgm_nohu_water_still.ogg",   # bg_nohu_heron_pond（自动补全 · nohu_ch04.rpy）
        "nohu_ch04_mountain_path": "bgm_nohu_mountain.ogg",   # bg_nohu_mountain_path（自动补全 · nohu_ch04.rpy）
        "nohu_ch05_villagers_paddy": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_paddy（自动补全 · nohu_ch05.rpy）
        "nohu_ch05_senbon_kitchen": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon_kitchen（自动补全 · nohu_ch05.rpy）
        "nohu_ch06_villagers_lane": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_lane（自动补全 · nohu_ch06.rpy）
        "nohu_ch07_senbon_room": "bgm_nohu_unease.ogg",   # bg_nohu_senbon_room（自动补全 · nohu_ch07.rpy）
        "nohu_ch07_attic": "bgm_nohu_night_creep.ogg",   # bg_nohu_attic（自动补全 · nohu_ch07.rpy）
        "nohu_ch08_villagers_lane": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_lane（自动补全 · nohu_ch08.rpy）
        "nohu_ch11_senbon_veranda": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon_veranda（自动补全 · nohu_ch11.rpy）
        "nohu_ch11_senbon_room": "bgm_nohu_unease.ogg",   # bg_nohu_senbon_room（自动补全 · nohu_ch11.rpy）
        "nohu_ch02_senbon_veranda": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon_veranda（自动补全 · nohu_ch02.rpy）
        "nohu_ch02_childhood_flashback": "bgm_nohu_memory.ogg",   # cg_nohu_childhood_flashback（自动补全 · nohu_ch02.rpy）
        "nohu_ch02_highschool_reversal": "bgm_nohu_unease.ogg",   # cg_nohu_highschool_reversal（自动补全 · nohu_ch02.rpy）
        "nohu_ch02_heron_pond": "bgm_nohu_water_still.ogg",   # bg_nohu_heron_pond（自动补全 · nohu_ch02.rpy）
        "nohu_ch03_village": "bgm_nohu_village_calm.ogg",   # bg_nohu_village（自动补全 · nohu_ch03.rpy）
        "nohu_ch03_river": "bgm_nohu_water_still.ogg",   # bg_nohu_river（自动补全 · nohu_ch03.rpy）
        "nohu_ch09_senbon": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon（自动补全 · nohu_ch09.rpy）
        "nohu_ch0001_senbon_veranda_2": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon_veranda（自动补全 · nohu_ch00-01.rpy）
        "nohu_ch02_village_in_2": "bgm_nohu_village_calm.ogg",   # bg_nohu_village_in（自动补全 · nohu_ch02.rpy）
        "nohu_ch02_villagers_lane_2": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_lane（自动补全 · nohu_ch02.rpy）
        "nohu_ch03_ruin_kitchen_2": "bgm_nohu_ruin.ogg",   # bg_nohu_ruin_kitchen（自动补全 · nohu_ch03.rpy）
        "nohu_ch03_ruin_lab_2": "bgm_nohu_ruin.ogg",   # bg_nohu_ruin_lab（自动补全 · nohu_ch03.rpy）
        "nohu_ch03_ruin_lab_3": "bgm_nohu_ruin.ogg",   # bg_nohu_ruin_lab（自动补全 · nohu_ch03.rpy）
        "nohu_ch03_ruin_2": "bgm_nohu_ruin.ogg",   # bg_nohu_ruin（自动补全 · nohu_ch03.rpy）
        "nohu_ch03_ruin_lab_4": "bgm_nohu_ruin.ogg",   # bg_nohu_ruin_lab（自动补全 · nohu_ch03.rpy）
        "nohu_ch04_senbon_2": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon（自动补全 · nohu_ch04.rpy）
        "nohu_ch05_sakura_riverbank_2": "bgm_nohu_sakura.ogg",   # bg_nohu_sakura_riverbank（自动补全 · nohu_ch05.rpy）
        "nohu_ch07_storehouse_2": "bgm_nohu_doll.ogg",   # bg_nohu_storehouse（自动补全 · nohu_ch07.rpy）
        "nohu_ch07_palace_naiden_2": "bgm_nohu_mirror.ogg",   # bg_nohu_palace_naiden（自动补全 · nohu_ch07.rpy）
        "nohu_ch07_kamiyashiro_stage_2": "bgm_nohu_kagura.ogg",   # bg_nohu_kamiyashiro_stage（自动补全 · nohu_ch07.rpy）
        "nohu_ch07_kamiyashiro_stage_3": "bgm_nohu_kagura.ogg",   # bg_nohu_kamiyashiro_stage（自动补全 · nohu_ch07.rpy）
        "nohu_ch07_kamiyashiro_stage_4": "bgm_nohu_kagura.ogg",   # bg_nohu_kamiyashiro_stage（自动补全 · nohu_ch07.rpy）
        "nohu_ch08_storehouse_2": "bgm_nohu_doll.ogg",   # bg_nohu_storehouse（自动补全 · nohu_ch08.rpy）
        "nohu_ch08_senbon_veranda_2": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon_veranda（自动补全 · nohu_ch08.rpy）
        "nohu_ch09_mountain_path_2": "bgm_nohu_mountain.ogg",   # bg_nohu_mountain_path（自动补全 · nohu_ch09.rpy）
        "nohu_ch09_attic_2": "bgm_nohu_night_creep.ogg",   # bg_nohu_attic（自动补全 · nohu_ch09.rpy）
        "nohu_ch13_villagers_paddy_2": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_paddy（自动补全 · nohu_ch13.rpy）
        "nohu_ch14_storehouse_2": "bgm_nohu_doll.ogg",   # bg_nohu_storehouse（自动补全 · nohu_ch14.rpy）
        "nohu_ch14_backyard_night_2": "bgm_nohu_night_creep.ogg",   # bg_nohu_backyard_night（自动补全 · nohu_ch14.rpy）
        "nohu_ch17_senbon_veranda_2": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon_veranda（自动补全 · nohu_ch17.rpy）
        "nohu_ch18_villagers_lane_2": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_lane（自动补全 · nohu_ch18.rpy）
        "nohu_ch20_senbon_room_2": "bgm_nohu_unease.ogg",   # bg_nohu_senbon_room（自动补全 · nohu_ch20.rpy）
        "nohu_ch23_river_2": "bgm_nohu_water_still.ogg",   # bg_nohu_river（自动补全 · nohu_ch23.rpy）
        "nohu_ch26_river_rain_2": "bgm_nohu_funeral_rain.ogg",   # bg_nohu_river_rain（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_river_rain_3": "bgm_nohu_funeral_rain.ogg",   # bg_nohu_river_rain（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_palace_naiden_2": "bgm_nohu_mirror.ogg",   # bg_nohu_palace_naiden（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_river_5": "bgm_nohu_water_still.ogg",   # bg_nohu_river（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_river_2": "bgm_nohu_water_still.ogg",   # bg_nohu_river（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_river_3": "bgm_nohu_water_still.ogg",   # bg_nohu_river（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_river_4": "bgm_nohu_water_still.ogg",   # bg_nohu_river（自动补全 · nohu_ch26.rpy）
        "nohu_ch13_senbon_room": "bgm_nohu_unease.ogg",   # bg_nohu_senbon_room（自动补全 · nohu_ch13.rpy）
        "nohu_ch24_kouyou_road": "bgm_nohu_mountain.ogg",   # bg_nohu_kouyou_road（自动补全 · nohu_ch24.rpy）
        "nohu_ch0001_senbon_room": "bgm_nohu_unease.ogg",   # bg_nohu_senbon_room（自动补全 · nohu_ch00-01.rpy）
        "nohu_ch0001_senbon_room_winter": "bgm_nohu_unease.ogg",   # bg_nohu_senbon_room_winter（自动补全 · nohu_ch00-01.rpy）
        "nohu_ch0001_courtyard_view": "bgm_nohu_village_calm.ogg",   # cg_nohu_courtyard_view（自动补全 · nohu_ch00-01.rpy）
        "nohu_ch0001_senbon_veranda": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon_veranda（自动补全 · nohu_ch00-01.rpy）
        "nohu_ch02_senbon": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon（自动补全 · nohu_ch02.rpy）
        "nohu_ch02_villagers_paddy": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_paddy（自动补全 · nohu_ch02.rpy）
        "nohu_ch02_villagers_lane": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_lane（自动补全 · nohu_ch02.rpy）
        "nohu_ch02_village_in": "bgm_nohu_village_calm.ogg",   # bg_nohu_village_in（自动补全 · nohu_ch02.rpy）
        "nohu_ch03_villagers_paddy": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_paddy（自动补全 · nohu_ch03.rpy）
        "nohu_ch03_ruin_lab": "bgm_nohu_ruin.ogg",   # bg_nohu_ruin_lab（自动补全 · nohu_ch03.rpy）
        "nohu_ch03_sakura_riverbank": "bgm_nohu_sakura.ogg",   # bg_nohu_sakura_riverbank（自动补全 · nohu_ch03.rpy）
        "nohu_ch03_villagers_lane": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_lane（自动补全 · nohu_ch03.rpy）
        "nohu_ch03_village_in": "bgm_nohu_village_calm.ogg",   # bg_nohu_village_in（自动补全 · nohu_ch03.rpy）
        "nohu_ch04_crows": "bgm_nohu_crows_swarm.ogg",   # cg_nohu_crows（自动补全 · nohu_ch04.rpy）
        "nohu_ch04_senbon": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon（自动补全 · nohu_ch04.rpy）
        "nohu_ch04_otsukuni_workshop": "bgm_nohu_workshop.ogg",   # cg_nohu_otsukuni_workshop（自动补全 · nohu_ch04.rpy）
        "nohu_ch04_palace_stairs": "bgm_nohu_mountain.ogg",   # bg_nohu_palace_stairs（自动补全 · nohu_ch04.rpy）
        "nohu_ch04_palace_courtyard": "bgm_nohu_shrine_far.ogg",   # bg_nohu_palace_courtyard（自动补全 · nohu_ch04.rpy）
        "nohu_ch04_backyard_night": "bgm_nohu_night_creep.ogg",   # bg_nohu_backyard_night（自动补全 · nohu_ch04.rpy）
        "nohu_ch05_sakura_riverbank": "bgm_nohu_sakura.ogg",   # bg_nohu_sakura_riverbank（自动补全 · nohu_ch05.rpy）
        "nohu_ch05_village_night": "bgm_nohu_night_creep.ogg",   # bg_nohu_village_night（自动补全 · nohu_ch05.rpy）
        "nohu_ch06_senbon_room": "bgm_nohu_unease.ogg",   # bg_nohu_senbon_room（自动补全 · nohu_ch06.rpy）
        "nohu_ch06_senbon": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon（自动补全 · nohu_ch06.rpy）
        "nohu_ch07_gate_crest": "bgm_nohu_mirror.ogg",   # cg_nohu_gate_crest（自动补全 · nohu_ch07.rpy）
        "nohu_ch07_kamiyashiro_stage": "bgm_nohu_kagura.ogg",   # bg_nohu_kamiyashiro_stage（自动补全 · nohu_ch07.rpy）
        "nohu_ch07_villagers_gather": "bgm_nohu_confront_low.ogg",   # bg_nohu_villagers_gather（自动补全 · nohu_ch07.rpy）
        "nohu_ch07_palace_naiden": "bgm_nohu_mirror.ogg",   # bg_nohu_palace_naiden（自动补全 · nohu_ch07.rpy）
        "nohu_ch07_naiden_cg": "bgm_nohu_mirror.ogg",   # cg_nohu_naiden_cg（自动补全 · nohu_ch07.rpy）
        "nohu_ch07_noh_stage": "bgm_nohu_kagura.ogg",   # cg_nohu_noh_stage（自动补全 · nohu_ch07.rpy）
        "nohu_ch07_massacre": "bgm_nohu_massacre.ogg",   # cg_nohu_massacre（自动补全 · nohu_ch07.rpy）
        "nohu_ch07_backyard_night": "bgm_nohu_night_creep.ogg",   # bg_nohu_backyard_night（自动补全 · nohu_ch07.rpy）
        "nohu_ch07_old_well": "bgm_nohu_well.ogg",   # bg_nohu_old_well（自动补全 · nohu_ch07.rpy）
        "nohu_ch07_storehouse": "bgm_nohu_doll.ogg",   # bg_nohu_storehouse（自动补全 · nohu_ch07.rpy）
        "nohu_ch07_village_in": "bgm_nohu_village_calm.ogg",   # bg_nohu_village_in（自动补全 · nohu_ch07.rpy）
        "nohu_ch08_senbon_veranda": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon_veranda（自动补全 · nohu_ch08.rpy）
        "nohu_ch08_heron_pond_dawn": "bgm_nohu_water_still.ogg",   # bg_nohu_heron_pond_dawn（自动补全 · nohu_ch08.rpy）
        "nohu_ch08_senbon_room": "bgm_nohu_unease.ogg",   # bg_nohu_senbon_room（自动补全 · nohu_ch08.rpy）
        "nohu_ch08_storehouse": "bgm_nohu_doll.ogg",   # bg_nohu_storehouse（自动补全 · nohu_ch08.rpy）
        "nohu_ch08_village_night": "bgm_nohu_night_creep.ogg",   # bg_nohu_village_night（自动补全 · nohu_ch08.rpy）
        "nohu_ch09_senbon_gate_rain": "bgm_nohu_funeral_rain.ogg",   # bg_nohu_senbon_gate_rain（自动补全 · nohu_ch09.rpy）
        "nohu_ch09_senbon_courtyard_rain": "bgm_nohu_funeral_rain.ogg",   # bg_nohu_senbon_courtyard_rain（自动补全 · nohu_ch09.rpy）
        "nohu_ch09_rain_funeral": "bgm_nohu_funeral_rain.ogg",   # cg_nohu_rain_funeral（自动补全 · nohu_ch09.rpy）
        "nohu_ch09_senbon_veranda_rain": "bgm_nohu_funeral_rain.ogg",   # bg_nohu_senbon_veranda_rain（自动补全 · nohu_ch09.rpy）
        "nohu_ch09_senbon_rain": "bgm_nohu_funeral_rain.ogg",   # bg_nohu_senbon_rain（自动补全 · nohu_ch09.rpy）
        "nohu_ch09_senbon_veranda": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon_veranda（自动补全 · nohu_ch09.rpy）
        "nohu_ch09_attic": "bgm_nohu_night_creep.ogg",   # bg_nohu_attic（自动补全 · nohu_ch09.rpy）
        "nohu_ch09_senbon_room": "bgm_nohu_unease.ogg",   # bg_nohu_senbon_room（自动补全 · nohu_ch09.rpy）
        "nohu_ch09_mountain_path": "bgm_nohu_mountain.ogg",   # bg_nohu_mountain_path（自动补全 · nohu_ch09.rpy）
        "nohu_ch09_palace_corridor": "bgm_nohu_deduction.ogg",   # bg_nohu_palace_corridor（自动补全 · nohu_ch09.rpy）
        "nohu_ch09_mask_corridor": "bgm_nohu_noh_mask.ogg",   # bg_nohu_mask_corridor（自动补全 · nohu_ch09.rpy）
        "nohu_ch09_ruin_snow": "bgm_nohu_death.ogg",   # bg_nohu_ruin_snow（自动补全 · nohu_ch09.rpy）
        "nohu_ch09_rock_garden": "bgm_nohu_shrine_far.ogg",   # bg_nohu_rock_garden（自动补全 · nohu_ch09.rpy）
        "nohu_ch10_kasumi": "bgm_nohu_forest.ogg",   # bg_nohu_kasumi（自动补全 · nohu_ch10.rpy）
        "nohu_ch10_senbon_veranda": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon_veranda（自动补全 · nohu_ch10.rpy）
        "nohu_ch10_villagers_lane": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_lane（自动补全 · nohu_ch10.rpy）
        "nohu_ch10_river": "bgm_nohu_water_still.ogg",   # bg_nohu_river（自动补全 · nohu_ch10.rpy）
        "nohu_ch10_heron_pond_rain": "bgm_nohu_funeral_rain.ogg",   # bg_nohu_heron_pond_rain（自动补全 · nohu_ch10.rpy）
        "nohu_ch10_palace_clock": "bgm_nohu_mirror.ogg",   # bg_nohu_palace_clock（自动补全 · nohu_ch10.rpy）
        "nohu_ch10_heron_pond_dusk": "bgm_nohu_dread.ogg",   # bg_nohu_heron_pond_dusk（自动补全 · nohu_ch10.rpy）
        "nohu_ch11_bookstore_kayoko": "bgm_nohu_memory.ogg",   # cg_nohu_bookstore_kayoko（自动补全 · nohu_ch11.rpy）
        "nohu_ch11_beyond_fence": "bgm_nohu_unease.ogg",   # cg_nohu_beyond_fence（自动补全 · nohu_ch11.rpy）
        "nohu_ch12_mountain_path": "bgm_nohu_mountain.ogg",   # bg_nohu_mountain_path（自动补全 · nohu_ch12.rpy）
        "nohu_ch12_palace_naiden": "bgm_nohu_mirror.ogg",   # bg_nohu_palace_naiden（自动补全 · nohu_ch12.rpy）
        "nohu_ch12_underfloor_stream": "bgm_nohu_well.ogg",   # cg_nohu_underfloor_stream（自动补全 · nohu_ch12.rpy）
        "nohu_ch12_palace_corridor": "bgm_nohu_deduction.ogg",   # bg_nohu_palace_corridor（自动补全 · nohu_ch12.rpy）
        "nohu_ch12_palace": "bgm_nohu_shrine_far.ogg",   # bg_nohu_palace（自动补全 · nohu_ch12.rpy）
        "nohu_ch13_village": "bgm_nohu_village_calm.ogg",   # bg_nohu_village（自动补全 · nohu_ch13.rpy）
        "nohu_ch13_villagers_paddy": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_paddy（自动补全 · nohu_ch13.rpy）
        "nohu_ch14_riverbed": "bgm_nohu_water_still.ogg",   # cg_nohu_riverbed（自动补全 · nohu_ch14.rpy）
        "nohu_ch14_river": "bgm_nohu_water_still.ogg",   # bg_nohu_river（自动补全 · nohu_ch14.rpy）
        "nohu_ch14_village_night": "bgm_nohu_night_creep.ogg",   # bg_nohu_village_night（自动补全 · nohu_ch14.rpy）
        "nohu_ch14_villagers_lane": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_lane（自动补全 · nohu_ch14.rpy）
        "nohu_ch14_backyard_night": "bgm_nohu_night_creep.ogg",   # bg_nohu_backyard_night（自动补全 · nohu_ch14.rpy）
        "nohu_ch14_backyard_cg": "bgm_nohu_night_creep.ogg",   # cg_nohu_backyard_cg（自动补全 · nohu_ch14.rpy）
        "nohu_ch14_storehouse": "bgm_nohu_doll.ogg",   # bg_nohu_storehouse（自动补全 · nohu_ch14.rpy）
        "nohu_ch14_village_night_cg": "bgm_nohu_night_creep.ogg",   # cg_nohu_village_night_cg（自动补全 · nohu_ch14.rpy）
        "nohu_ch14_body_lighter": "bgm_nohu_death.ogg",   # cg_nohu_body_lighter（自动补全 · nohu_ch14.rpy）
        "nohu_ch15_road_end": "bgm_nohu_dread.ogg",   # bg_nohu_road_end（自动补全 · nohu_ch15.rpy）
        "nohu_ch15_river": "bgm_nohu_water_still.ogg",   # bg_nohu_river（自动补全 · nohu_ch15.rpy）
        "nohu_ch15_ruin_exterior": "bgm_nohu_ruin.ogg",   # cg_nohu_ruin_exterior（自动补全 · nohu_ch15.rpy）
        "nohu_ch15_ruin_clean": "bgm_nohu_ruin.ogg",   # cg_nohu_ruin_clean（自动补全 · nohu_ch15.rpy）
        "nohu_ch15_ruin_lab": "bgm_nohu_ruin.ogg",   # bg_nohu_ruin_lab（自动补全 · nohu_ch15.rpy）
        "nohu_ch15_threecolor": "bgm_nohu_ruin.ogg",   # cg_nohu_threecolor（自动补全 · nohu_ch15.rpy）
        "nohu_ch15_ruin_kitchen": "bgm_nohu_ruin.ogg",   # bg_nohu_ruin_kitchen（自动补全 · nohu_ch15.rpy）
        "nohu_ch15_jar_well": "bgm_nohu_well.ogg",   # cg_nohu_jar_well（自动补全 · nohu_ch15.rpy）
        "nohu_ch15_ruin_well": "bgm_nohu_well.ogg",   # bg_nohu_ruin_well（自动补全 · nohu_ch15.rpy）
        "nohu_ch15_villagers_gather": "bgm_nohu_confront_low.ogg",   # bg_nohu_villagers_gather（自动补全 · nohu_ch15.rpy）
        "nohu_ch16_palace_corridor": "bgm_nohu_deduction.ogg",   # bg_nohu_palace_corridor（自动补全 · nohu_ch16.rpy）
        "nohu_ch16_river_dusk": "bgm_nohu_water_still.ogg",   # bg_nohu_river_dusk（自动补全 · nohu_ch16.rpy）
        "nohu_ch16_south_ruin_mansion_dusk": "bgm_nohu_dread.ogg",   # bg_nohu_south_ruin_mansion_dusk（自动补全 · nohu_ch16.rpy）
        "nohu_ch16_gate_wrongroom": "bgm_nohu_dread.ogg",   # bg_nohu_gate_wrongroom（自动补全 · nohu_ch16.rpy）
        "nohu_ch16_senbon": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon（自动补全 · nohu_ch16.rpy）
        "nohu_ch17_senbon_veranda": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon_veranda（自动补全 · nohu_ch17.rpy）
        "nohu_ch17_river": "bgm_nohu_water_still.ogg",   # bg_nohu_river（自动补全 · nohu_ch17.rpy）
        "nohu_ch17_burial_well": "bgm_nohu_well.ogg",   # cg_nohu_burial_well（自动补全 · nohu_ch17.rpy）
        "nohu_ch17_senbon_room": "bgm_nohu_unease.ogg",   # bg_nohu_senbon_room（自动补全 · nohu_ch17.rpy）
        "nohu_ch18_villagers_lane": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_lane（自动补全 · nohu_ch18.rpy）
        "nohu_ch18_dorm_mirror_crest": "bgm_nohu_mirror.ogg",   # bg_nohu_dorm_mirror_crest（自动补全 · nohu_ch18.rpy）
        "nohu_ch18_gate_crest": "bgm_nohu_mirror.ogg",   # cg_nohu_gate_crest（自动补全 · nohu_ch18.rpy）
        "nohu_ch19_village": "bgm_nohu_village_calm.ogg",   # bg_nohu_village（自动补全 · nohu_ch19.rpy）
        "nohu_ch19_crows": "bgm_nohu_crows_swarm.ogg",   # cg_nohu_crows（自动补全 · nohu_ch19.rpy）
        "nohu_ch19_senbon_room": "bgm_nohu_unease.ogg",   # bg_nohu_senbon_room（自动补全 · nohu_ch19.rpy）
        "nohu_ch20_senbon_room": "bgm_nohu_unease.ogg",   # bg_nohu_senbon_room（自动补全 · nohu_ch20.rpy）
        "nohu_ch20_senbon": "bgm_nohu_village_calm.ogg",   # bg_nohu_senbon（自动补全 · nohu_ch20.rpy）
        "nohu_ch20_villagers_lane": "bgm_nohu_village_calm.ogg",   # bg_nohu_villagers_lane（自动补全 · nohu_ch20.rpy）
        "nohu_ch20_river": "bgm_nohu_water_still.ogg",   # bg_nohu_river（自动补全 · nohu_ch20.rpy）
        "nohu_ch20_village_in": "bgm_nohu_village_calm.ogg",   # bg_nohu_village_in（自动补全 · nohu_ch20.rpy）
        "nohu_ch21_senbon_room": "bgm_nohu_unease.ogg",   # bg_nohu_senbon_room（自动补全 · nohu_ch21.rpy）
        "nohu_ch21_attic": "bgm_nohu_night_creep.ogg",   # bg_nohu_attic（自动补全 · nohu_ch21.rpy）
        "nohu_ch22_ruin_kitchen": "bgm_nohu_ruin.ogg",   # bg_nohu_ruin_kitchen（自动补全 · nohu_ch22.rpy）
        "nohu_ch22_ruin_lab": "bgm_nohu_ruin.ogg",   # bg_nohu_ruin_lab（自动补全 · nohu_ch22.rpy）
        "nohu_ch23_strangle_from_behind": None,   # cg_nohu_strangle_from_behind（自动补全 · nohu_ch23.rpy）
        "nohu_ch24_maple_road": "bgm_nohu_mountain.ogg",   # cg_nohu_maple_road（自动补全 · nohu_ch24.rpy）
        "nohu_ch24_senbon_rain": "bgm_nohu_funeral_rain.ogg",   # bg_nohu_senbon_rain（自动补全 · nohu_ch24.rpy）
        "nohu_ch24_body": "bgm_nohu_death.ogg",   # cg_nohu_body（自动补全 · nohu_ch24.rpy）
        "nohu_ch24_storehouse": "bgm_nohu_doll.ogg",   # bg_nohu_storehouse（自动补全 · nohu_ch24.rpy）
        "nohu_ch24_attic": "bgm_nohu_night_creep.ogg",   # bg_nohu_attic（自动补全 · nohu_ch24.rpy）
        "nohu_ch24_shaft": "bgm_nohu_well.ogg",   # cg_nohu_shaft（自动补全 · nohu_ch24.rpy）
        "nohu_ch24_well_bottom": "bgm_nohu_well.ogg",   # bg_nohu_well_bottom（自动补全 · nohu_ch24.rpy）
        "nohu_ch24_tunnel": "bgm_nohu_well.ogg",   # cg_nohu_tunnel（自动补全 · nohu_ch24.rpy）
        "nohu_ch24_well_woman": "bgm_nohu_well.ogg",   # cg_nohu_well_woman（自动补全 · nohu_ch24.rpy）
        "nohu_ch25_riverbed": "bgm_nohu_water_still.ogg",   # cg_nohu_riverbed（自动补全 · nohu_ch25.rpy）
        "nohu_ch25_river": "bgm_nohu_water_still.ogg",   # bg_nohu_river（自动补全 · nohu_ch25.rpy）
        "nohu_ch25_gate_crest": "bgm_nohu_mirror.ogg",   # cg_nohu_gate_crest（自动补全 · nohu_ch25.rpy）
        "nohu_ch25_palace_corridor": "bgm_nohu_deduction.ogg",   # bg_nohu_palace_corridor（自动补全 · nohu_ch25.rpy）
        "nohu_ch25_jar_well": "bgm_nohu_well.ogg",   # cg_nohu_jar_well（自动补全 · nohu_ch25.rpy）
        "nohu_ch26_palace_naiden": "bgm_nohu_mirror.ogg",   # bg_nohu_palace_naiden（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_palace_corridor": "bgm_nohu_deduction.ogg",   # bg_nohu_palace_corridor（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_palace": "bgm_nohu_shrine_far.ogg",   # bg_nohu_palace（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_palace_fire": "bgm_nohu_fire.ogg",   # cg_nohu_palace_fire（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_river": "bgm_nohu_water_still.ogg",   # bg_nohu_river（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_threecolor": "bgm_nohu_ruin.ogg",   # cg_nohu_threecolor（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_palace_dusk": "bgm_nohu_shrine_far.ogg",   # bg_nohu_palace_dusk（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_river_rain": "bgm_nohu_funeral_rain.ogg",   # bg_nohu_river_rain（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_jar_well": "bgm_nohu_well.ogg",   # cg_nohu_jar_well（自动补全 · nohu_ch26.rpy）
        "nohu_ch26_riverbed_end": "bgm_nohu_death.ogg",   # cg_nohu_riverbed_end（自动补全 · nohu_ch26.rpy）
        # ---- 《鸦》DLC（野户村篇 · 2026-10-13）：passage 前缀 nohu_；文件缺失时 play_bg 静默跳过 ----
        "nohu_crows":          "bgm_ritual_drums.mp3",     # 开场鸦群袭击（鼓·急促）
        "nohu_village":        "bgm_gentle_morning.mp3",   # 村中日常（夏末晨光，照原作 L147「安详平和」）
        "nohu_palace":         "bgm_truth_final.mp3",      # 大镜宫殿·帘幕（终局揭示）
        "nohu_well":           "bgm_dark_abyss.mp3",       # 井底·横穴
        "nohu_end":            "bgm_death_quiet.mp3",      # 终局共通收束（河床）

        # ============================================================================
        # 《鸦》DLC 全篇配乐（2026-10-25 · 主人 m「全做，追求最高完整度」）
        # ----------------------------------------------------------------------------
        # 改造前：nohu_ch02~ch26 共 25 章零音频调用、MUSIC 表仅 5 条 nohu 键
        #   ⇒ play_bg「表外保持上一曲」导致从 ch01 进村到 ch26 终局前一直是同一首
        #     晨光田园曲，包括 ch23 樱花掐死啄雅的整段（最严重体验事故）。
        # 改造后：每章按段（A/B/C…）建 passage，见 docs/05_音频/鸦DLC_配乐蓝图_20261025.md
        # 曲目来源：bgm_nohu_*.ogg 全部由 tools/synth_nohu_audio.py 程序化合成（自产零版权），
        #   因项目既有 42 首都节律/西洋哥特风，直接复用会让鸦听起来像主线。
        # ============================================================================
        # ---- 序 ＋ 第一章 ----
        "nohu_ch00_gate":          "bgm_dark_shadows.mp3",     # 都市门卫室·雪夜：冷疏离
        "nohu_ch00_mountain":      "bgm_nohu_mountain.ogg",    # 山路：旅途渐入封闭
        "nohu_ch01_road":          "bgm_suspense_piano.mp3",   # 路面坑洞：违和
        "nohu_ch01_black":         None,                       # 黑场：静（换幕）
        "nohu_ch01_veranda":       "bgm_nohu_village_calm.ogg",# 缘侧庭院：夏末日常
        "nohu_ch01_toi":           "bgm_nohu_unease.ogg",      # 头仪登场：被审视
        # ---- 第二章 ----
        "nohu_ch02_veranda":       "bgm_nohu_village_calm.ogg",
        "nohu_ch02_flashback":     "bgm_nohu_memory.ogg",      # 童年闪回：暖中带涩
        "nohu_ch02_reversal":      "bgm_nohu_unease.ogg",      # 高中反转：违和
        "nohu_ch02_paddy":         "bgm_nohu_village_calm.ogg",
        "nohu_ch02_footprints":    "bgm_suspense_piano.mp3",
        "nohu_ch02_palace_far":    "bgm_nohu_shrine_far.ogg",  # 远望宫殿：远方权威
        "nohu_ch02_heron":         "bgm_nohu_water_still.ogg", # 鹭之池：静水不祥
        "nohu_ch02_semiko":        "bgm_nohu_unease.ogg",
        "nohu_ch02_return":        "bgm_nohu_village_calm.ogg",
        # ---- 第三章 · 村侧 ----
        "nohu_ch03_morning":       "bgm_nohu_village_calm.ogg",
        "nohu_ch03_lane":          "bgm_nohu_village_calm.ogg",
        "nohu_ch03_ruin":          "bgm_nohu_ruin.ogg",        # 野长濑废屋：腐坏
        "nohu_ch03_ruin_kitchen":  "bgm_nohu_ruin.ogg",
        "nohu_ch03_body":          "bgm_nohu_death.ogg",       # 尸体
        "nohu_ch03_knife":         "bgm_nohu_dread.ogg",       # 刀·无血：恐怖逼近
        "nohu_ch03_sakura":        "bgm_nohu_sakura.ogg",      # 樱花·河堤：少年压抑
        # ---- 第四章 ----
        "nohu_ch04_city":          "bgm_nohu_memory.ogg",      # 都市回忆
        "nohu_ch04_otsukuni":      "bgm_nohu_workshop.ogg",    # 乙骨工作室：匠人人偶
        "nohu_ch04_mercator":      "bgm_nohu_mercator.ogg",    # 麦卡托：名侦探异质
        "nohu_ch04_palace":        "bgm_nohu_shrine_far.ogg",
        "nohu_ch04_ushimitsu":     "bgm_nohu_dread.ogg",       # 丑三时：深夜不祥
        # ---- 第五章 ----
        "nohu_ch05_hill":          "bgm_nohu_village_calm.ogg",
        "nohu_ch05_rumor":         "bgm_nohu_unease.ogg",
        "nohu_ch05_dream":         "bgm_nohu_sakura.ogg",
        "nohu_ch05_madara":        "bgm_nohu_unease.ogg",
        "nohu_ch05_dinner":        "bgm_nohu_village_calm.ogg",
        # ---- 第六章 ----
        "nohu_ch06_gate_open":     "bgm_nohu_unease.ogg",      # 不锁门的村子
        "nohu_ch06_endo":          "bgm_nohu_confront_low.ogg",# 远臣闯门：压迫
        "nohu_ch06_semiko":        "bgm_nohu_unease.ogg",
        "nohu_ch06_atsuro":        "bgm_nohu_confront_low.ogg",# 笃郎责难
        "nohu_ch06_kagura_announce":"bgm_nohu_ritual_build.ogg", # 宣布薪能：祭仪前兆
        # ---- 第七章 · 薪能祭典 ----
        "nohu_ch07_stage":         "bgm_nohu_kagura.ogg",      # 薪能开场：祭仪太鼓
        "nohu_ch07_crowd":         "bgm_nohu_kagura.ogg",
        "nohu_ch07_mirror":        "bgm_nohu_mirror.ogg",      # 本殿开门·大镜：神圣威压
        "nohu_ch07_okina":         "bgm_nohu_noh_mask.ogg",    # 「翁」白色尉面具：能面诡异
        "nohu_ch07_crows":         "bgm_nohu_crows_swarm.ogg", # 🔴 F 鸦群袭来：群袭
        "nohu_ch07_home":          "bgm_nohu_unease.ogg",
        "nohu_ch07_cry":           "bgm_nohu_night_creep.ogg", # 夜里的啜泣·潜入仓库
        "nohu_ch07_attic_woman":   "bgm_nohu_doll.ogg",        # 阁楼上那个「女人」
        # ---- 第八章 ----
        "nohu_ch08_death_news":    "bgm_nohu_death.ogg",       # 远臣死讯
        "nohu_ch08_kids":          "bgm_nohu_sakura.ogg",      # 村侧三小孩结盟
        "nohu_ch08_doll_day":      "bgm_nohu_doll.ogg",        # 白天的人偶
        "nohu_ch08_toi":           "bgm_nohu_confront_low.ogg",# 头仪逼问
        # ---- 第九章 ----
        "nohu_ch09_funeral":       "bgm_nohu_funeral_rain.ogg",# 雨中的葬礼
        "nohu_ch09_grief":         "bgm_nohu_grief.ogg",       # 蝉子憔悴／笃郎拦路
        "nohu_ch09_doll_night":    "bgm_nohu_doll.ogg",        # 仓库的夜·烛光人偶
        "nohu_ch09_kisarazu":      "bgm_nohu_deduction.ogg",   # 菅平家·芹槻对谈
        # ---- 第十章 ----
        "nohu_ch10_basket":        "bgm_nohu_village_calm.ogg",# 村侧编竹笼
        "nohu_ch10_report":        "bgm_nohu_unease.ogg",      # 废屋里的报告
        "nohu_ch10_rope":          "bgm_nohu_water_still.ogg", # 鹭之池畔的绳
        "nohu_ch10_mercator":      "bgm_nohu_mercator.ogg",    # 麦卡托背对夕阳
        "nohu_ch10_dusk_red":      "bgm_nohu_dread.ogg",       # 血红的暮色
        # ---- 第十一章 ----
        "nohu_ch11_flashback":     "bgm_nohu_memory.ogg",      # 闪回·卖场白光
        "nohu_ch11_minookiya":     "bgm_nohu_unease.ogg",      # 蓑绪屋·中庭
        "nohu_ch11_kuzu":          "bgm_nohu_grief.ogg",       # 葛·松虫婚约
        # ---- 第十二章 ----
        "nohu_ch12_climb":         "bgm_nohu_mountain.ogg",    # 传召上山
        "nohu_ch12_corridor":      "bgm_nohu_shrine_far.ogg",  # 前殿与长廊
        "nohu_ch12_tsuchimikado":  "bgm_nohu_deduction.ogg",   # 持统院对谈
        # ---- 第十三章 ----
        "nohu_ch13_doll_room":     "bgm_nohu_doll.ogg",        # 幽暗房间·姊姊人偶
        "nohu_ch13_hill":          "bgm_nohu_village_calm.ogg",# 千原之丘
        "nohu_ch13_no_path":       "bgm_nohu_dread.ogg",       # 道路尽头·没有小径
        "nohu_ch13_stone":         "bgm_nohu_dread.ogg",       # 当夜投石
        # ---- 第十四章 ----
        "nohu_ch14_islet":         "bgm_nohu_water_still.ogg", # 镜川中州三人
        "nohu_ch14_sakura":        "bgm_nohu_sakura.ogg",      # 樱花·芋头田
        "nohu_ch14_quilt":         "bgm_nohu_unease.ogg",      # 棉被外的那一趟
        "nohu_ch14_hand":          "bgm_nohu_dread.ogg",       # 隔间门后的一只手
        "nohu_ch14_note":          "bgm_nohu_dread.ogg",       # 纸门外的字条
        # ---- 第十五章 ----
        "nohu_ch15_body":          "bgm_nohu_death.ogg",       # 尸体
        "nohu_ch15_kisarazu":      "bgm_nohu_deduction.ogg",   # 芹槻和室问话
        "nohu_ch15_lab":           "bgm_nohu_ruin.ogg",        # 废屋·红蓝绿
        "nohu_ch15_yokusankai":    "bgm_nohu_confront_low.ogg",# 南桥·翼赞会
        "nohu_ch15_reveal":        "bgm_nohu_truth.ogg",       # 揭穿蝉子：揭示
        # ---- 第十六章 ----
        "nohu_ch16_bucket":        "bgm_nohu_sakura.ogg",      # 村侧水桶旁
        "nohu_ch16_corridor":      "bgm_nohu_unease.ogg",      # 蓑绪屋后院回廊
        "nohu_ch16_torizo":        "bgm_nohu_forest.ogg",      # 橡木林·鸟藏
        "nohu_ch16_fujinomiya":    "bgm_nohu_confront_low.ogg",# 藤之宫家
        "nohu_ch16_mercator":      "bgm_nohu_mercator.ogg",    # 龙树家废屋与麦卡托
        # ---- 第十七章 ----
        "nohu_ch17_moon":          "bgm_nohu_doll.ogg",        # 满月之夜·仓库松虫
        "nohu_ch17_toi_candle":    "bgm_nohu_dread.ogg",       # 头仪持烛闯入
        "nohu_ch17_lock":          "bgm_nohu_unease.ogg",      # 隔晨的锁·堵住葛
        "nohu_ch17_madness":       "bgm_nohu_dread.ogg",       # 「松虫是鬼子」与妄界
        "nohu_ch17_end":           "bgm_nohu_grief.ogg",       # 回程·玄关头仪
        # ---- 第十八章 ----
        "nohu_ch18_islet":         "bgm_nohu_water_still.ogg", # 中州商量
        "nohu_ch18_festival":      "bgm_nohu_matsuri.ogg",     # 火祭与木祭·空街
        "nohu_ch18_dorm":          "bgm_nohu_night_creep.ogg", # 宿舍土间
        "nohu_ch18_board":         "bgm_nohu_mirror.ogg",      # 菱形板·背面大镜
        "nohu_ch18_talk":          "bgm_nohu_deduction.ogg",   # 对谈·火祭竹笼信
        # ---- 第十九章 ----
        "nohu_ch19_growth":        "bgm_nohu_memory.ogg",      # 成长·对象是母亲
        "nohu_ch19_palace":        "bgm_nohu_shrine_far.ogg",  # 宫殿·筐雪与持统院
        "nohu_ch19_doctrine":      "bgm_nohu_mirror.ogg",      # 教义·大镜与鬼子
        "nohu_ch19_descent":       "bgm_nohu_dread.ogg",       # 下山·暗红云
        "nohu_ch19_sakura_night":  "bgm_nohu_sakura.ogg",      # 村侧·樱花的夜
        # ---- 第二十章 ----
        "nohu_ch20_bandage":       "bgm_nohu_unease.ogg",      # 缠到手腕的布条
        "nohu_ch20_mother":        "bgm_nohu_grief.ogg",       # 村侧·母亲的声音
        # ---- 第二十一章 ----
        "nohu_ch21_confront":      "bgm_nohu_confront_low.ogg",# 门外怒吼·笃郎对峙
        "nohu_ch21_street":        "bgm_nohu_unease.ogg",      # 换上和服·街上三人
        "nohu_ch21_farewell":      "bgm_nohu_grief.ogg",       # 仓库二楼·告别
        "nohu_ch21_rice":          "bgm_nohu_dread.ogg",       # 门前头仪·十个饭团
        # ---- 第二十二章 ----
        "nohu_ch22_first_night":   "bgm_nohu_night_creep.ogg", # 废屋第一夜
        "nohu_ch22_visitor":       "bgm_nohu_mercator.ogg",    # 隔天的访客
        "nohu_ch22_closet":        "bgm_nohu_dread.ogg",       # 第二个脚步声·壁橱
        "nohu_ch22_kikka":         "bgm_nohu_sakura.ogg",      # 橘花
        "nohu_ch22_dream":         "bgm_nohu_grief.ogg",       # 橘花的梦想
        # ---- 第二十三章 · 掐杀（🔴 宪法 C1：零操作权）----
        "nohu_ch23_river":         "bgm_nohu_water_still.ogg", # 河堤深呼吸：最后的平静
        "nohu_ch23_dream":         "bgm_nohu_sakura.ogg",      # 叔叔的梦想·中州四方形
        "nohu_ch23_door":          "bgm_nohu_unease.ogg",      # 家门口的哥哥
        "nohu_ch23_forest":        "bgm_nohu_forest.ogg",      # 森林中的钓鱼场
        # 🔴 E 段掐杀：静默。音乐会把暴力审美化；本项目死亡演出法一贯走静
        #   （对照 n1_wrong／accept_ending 均为 None）。⛔ 此处不得加任何交互反馈音（C1/C17）。
        "nohu_ch23_strangle":      None,
        "nohu_ch23_after":         "bgm_nohu_death.ogg",       # 死后：静→极轻死亡曲
        # ---- 第二十四章 ----
        "nohu_ch24_night":         "bgm_nohu_night_creep.ogg", # 夜·废屋·虫鸣
        "nohu_ch24_think":         "bgm_nohu_deduction.ogg",   # 通宵思索
        "nohu_ch24_maple":         "bgm_nohu_mountain.ogg",    # 清晨红叶之道
        "nohu_ch24_rain":          "bgm_nohu_funeral_rain.ogg",# 中午雨
        "nohu_ch24_message":       "bgm_nohu_dread.ogg",       # 橘花冒雨报信
        "nohu_ch24_massacre":      "bgm_nohu_massacre.ogg",    # 千本家惨案
        "nohu_ch24_last":          "bgm_nohu_death.ogg",       # 头仪与葛断气
        "nohu_ch24_semiko":        "bgm_nohu_grief.ogg",       # 蝉子死在怀中
        # ---- 第二十五章 ----
        "nohu_ch25_reflect":       "bgm_nohu_grief.ogg",       # 蝉子与松虫的省思
        "nohu_ch25_wetland":       "bgm_nohu_water_still.ogg", # 雨停·河岸湿地
        "nohu_ch25_palace_gate":   "bgm_nohu_shrine_far.ogg",  # 宫殿门前
        "nohu_ch25_tsuchimikado":  "bgm_nohu_mirror.ogg",      # 五坪房间·持统院
        "nohu_ch25_accuse":        "bgm_nohu_truth.ogg",       # 自陈与指控
        "nohu_ch25_colors":        "bgm_nohu_deduction.ogg",   # 辨红绿
        "nohu_ch25_well":          "bgm_nohu_well.ogg",        # 井底密室与弟弟
        "nohu_ch25_recap":         "bgm_nohu_mirror.ogg",      # 远臣与乙骨复盘
        # ---- 第二十六章 · 终局 ----
        "nohu_ch26_doll":          "bgm_nohu_doll.ogg",        # 无脸人偶
        "nohu_ch26_fire":          "bgm_nohu_fire.ogg",        # 点火·宫殿火海
        "nohu_ch26_past":          "bgm_nohu_memory.ogg",      # 大镜已死·半年前雪夜
        "nohu_ch26_turn":          "bgm_nohu_grief.ogg",       # 转变的契机·断指
        "nohu_ch26_two":           "bgm_nohu_deduction.ogg",   # 两个知情者
        "nohu_ch26_truth":         "bgm_nohu_truth.ogg",       # 人偶替身与乌鸦·真相


        # ---- 第一章（序章 → N1）----
        "prologue":            "bgm_hub_ambient.mp3",     # 2026-09-14 改：序章是事务所日常闲聊（香月来玩/木更津笑嘻嘻），紧张感为0；悬疑曲留给 prologue_look（看委托信+恐吓信）
        "prologue_look":       "bgm_suspense_piano.mp3",
        "ch1_arrive":          "bgm_journey.mp3",          # 魔王魂 旅路 ; Incompetech Leaving Home
        "ch1_hall":            "bgm_hall_gothic.mp3",      # 魔王魂 城/荘厳 ; Incompetech Path of the Goblin King
        "ch1_hall_look":       "bgm_hub_ambient.mp3",      # DOVA 環境音楽（館）
        "ch1_ito":             "bgm_death_quiet.mp3",      # 魔王魂 死の影 ; Incompetech Funeral
        "ch1_arima":           "bgm_dark_abyss.mp3",       # 魔王魂 深淵 ; Incompetech Ghostpocalypse-1
        "search_hub":          "bgm_hub_ambient.mp3",
        "search_ito":          "bgm_hub_ambient.mp3",
        "search_hisae":        "bgm_hub_ambient.mp3",   # d6日纱自室搜查（复用环境氛围）
        "search_gate":         "bgm_eerie.mp3",            # 魔王魂 異界 ; Incompetech Path of the Goblin King
        "search_arima":        "bgm_hub_ambient.mp3",
        "search_ossuary":      "bgm_mystery_escape.mp3",  # Incompetech Magic Escape Room 82bpm；2026-09-15 改：墓穴→神秘迷宫
        "deduce_r01":          "bgm_deduction.mp3",        # 魔王魂 試練 ; Incompetech Cipher
        "timeline":            None,                       # 系统手帐，不配乐
        "night_lv1":           "bgm_journey.mp3",            # DOVA 夜/癒し ; Incompetech Night of the Raven
        "node_n1":             "bgm_confront.mp3",   # 魔王魂 追跡 ; Incompetech Horror Leading
        "n1_correct":          "bgm_journey.mp3",          # 释然上行（复用 Leaving Home）
        "n1_wrong":            None,                       # 黑屏终局：静
        "accept_ending":       None,                       # 静
        "show_genealogy":      "bgm_void_mystery.mp3",     # DOVA 神秘的
        "ch01_start":          None,                       # 标题/静

        # ---- 第二章（第七章 → N2）----
        "ch02_start":          None,
        "ch2_d5_arrive":       "bgm_return.mp3",     # 魔王魂 暗殺/登場 ; Incompetech Crusade（复用 bgm_return）
        "ch2_makkato_talk":    "bgm_confront.mp3",         # 魔王魂 対決/疑惑
        "ch2_twins":           "bgm_twins_creepy.mp3",     # 魔王魂 童謡/不気味
        "ch2_lake_invite":     "bgm_lake.mp3",             # DOVA 自然（湖）
        "ch2_lake_scene":      "bgm_death_quiet.mp3",      # 复用 death
        "ch2_lake_boat":       "bgm_lake.mp3",
        "ch2_lake_shore":      "bgm_journey.mp3",    # DOVA 癒し/ピアノ ; Incompetech Leaving Home（复用 bgm_journey）
        "ch2_hisae_grief":     "bgm_suspense_piano.mp3",            # 魔王魂 悲哀 ; Incompetech Sad Angel
        "ch2_d5_evening":      "bgm_journey.mp3",
        "ch2_blank_lv2":       None,                       # 故意静默（断裂感）
        "ch2_d6_dawn":         "bgm_dawn.mp3",             # DOVA 朝 ; Incompetech Wonderland/Frost Waltz
        "ch2_hisae_room":      "bgm_schubert_tod.ogg",     # PD 古典 A面《死神与少女》
        "ch2_record_b":        "bgm_dvorak_american.flac",  # PD 古典 B面 德沃夏克《美国》（Commons Musopen flac）
        "ch2_identity":        "bgm_reveal.mp3",           # 魔王魂 真実
        "ch2_after_identity":  "bgm_hub_ambient.mp3",
        "ch2_forehead":        "bgm_suspense_piano.mp3",   # DOVA ピアノ(懐かし) ; Incompetech Moonlight Hall（复用 bgm_suspense_piano）
        "ch2_d7_return":       "bgm_return.mp3",           # 魔王魂 神話 ; Incompetech Crusade
        "ch2_makkato_lecture": "bgm_deduction.mp3",        # 复用
        "ch2_l2_note":         "bgm_illusion.mp3",         # 魔王魂 幻/迷い
        "ch2_makkato_dead":    "bgm_death_quiet.mp3",  # 魔王魂 終焉 ; Incompetech Funeral(eerie)（复用 bgm_death_quiet）
        "ch2_hat_testimony":   "bgm_testimony.mp3",        # DOVA ピアノ
        "node_n2":             "bgm_confront.mp3",   # 复用（高压）
        "n2_correct":          "bgm_journey.mp3",
        "n2_wrong":            None,
        "ch2_accept_ending":   None,
        "ch2_show_genealogy":  "bgm_void_mystery.mp3",

        # ---- 第三章（第九章 → 尾声）----
        "ch03_start":          None,
        "ch3_church_arrive":   "bgm_church.mp3",           # 魔王魂 聖/異界 ; Incompetech Agnus Dei
        "ch3_makkato_explanation": "bgm_deduction.mp3",
        "ch3_makkato_conclusion":  "bgm_reveal.mp3",
        "ch3_truth_reveal":    "bgm_truth_final.mp3",      # 魔王魂 終焉 ; Incompetech Ghostpocalypse-6 + 鐘
        "ch3_epilogue":        "bgm_suspense_piano.mp3",         # DOVA ピアノ(温かみ) ; Incompetech Moonlight Hall
        "ch3_final_scene":     None,                       # 黑场字幕：静（接 ED）

        # ---- 第三章·对质段（epilogue.rpy · v10 扩库 · 2026-09-12）----
        # 主人拍板"尽量丰富"后扩库，每段专属曲避免听觉疲劳
        "ch3_dual_memory":             "bgm_dual_memory.mp3",      # Phantom from Space（Eerie+Mysterious，幻影意象）
        "ch3_dual_memory_play":        "bgm_dual_memory.mp3",      # 同段复用（同情绪链）
        "ch3_dual_memory_f7_entry":    "bgm_dual_memory.mp3",      # 分支入口
        "ch3_dual_memory_seg4":        "bgm_dual_memory.mp3",      # 段 4
        "ch3_dual_memory_scene_3_dark": "bgm_dark_branch.mp3",     # Hall of the Mountain King（Dark+Driving+Epic+Intense）
        "ch3_ultimate_confront":       "bgm_ultimate_confront.mp3",# Despair and Triumph（Dark+Mysterious+Somber，极真对决）

        # ---- 第三章·密室庄（manor.rpy · v10 扩库）----
        "ch3_secret_manor":            "bgm_secret_manor.mp3",     # Southern Gothic（Dark+Grooving+Mysterious，唯一真哥特）
        "ch3_secret_manor_cellar":     "bgm_cellar.mp3",           # Shadowlands 6 - The Pit（Eerie+Intense+Unnerving，深渊意象）
        "ch3_secret_manor_investigate": "bgm_dark_shadows.mp3",    # Mixkit #64 Dark Shadows；2026-09-15 差异化：二楼和室独自推理
        "ch3_secret_manor_debate":     "bgm_piano_horror.mp3",     # Mixkit #671 Piano Horror；2026-09-15：辩论/心理对峙，piano+horror 差异化
        "ch3_secret_manor_queen":      "bgm_queen.mp3",            # Death of Kings（Dark+Epic+Somber，王室/终结）
        "ch3_secret_manor_choice1":    "bgm_secret_manor.mp3",
        "ch3_secret_manor_choice2":    "bgm_secret_manor.mp3",
        "ch3_secret_manor_end":        "bgm_truth_final.mp3",      # 复用终曲（情绪链闭环）
        "ch3_receipt_e6":              "bgm_secret_manor.mp3",
        "ch3_no_answer":               "bgm_ritual_drums.mp3",  # 魔王魂 鎮魂；2026-09-15 改：停层结算→镇魂鼓（空茫虚无）

        # ---- 零散场景（v10 扩库）----
        "ch3_wall_materials":          "bgm_church.mp3",           # 第 7 日教堂墙面材料，复用 church
        "node_n1_retry":               "bgm_lament.mp3",           # Lamentation（Somber，对质失败）
        "node_n1_success":             "bgm_journey.mp3",          # 复用 journey（释然链主题曲）
        "ch3_world_break":             "bgm_dark_waltz.mp3",
        "ch3_break_corridor":         "bgm_dark_shadows.mp3",   # 2026-10-07 补：崩坏走廊段原 play_bg 无定义→静默；配 Mixkit 暗影（贴走廊）
        # ⚠️ 2026-10-24：本键原名为 bg_darkroom，与一张**背景图**同名 ⇒ 被
        #   check_bg_stock_dangling 误判为「背景引用指向库存」。改名 d8_ex_abyss
        #   （值不变，听觉零变化）；调用点 d8_l4_ex 已同步。
        "d8_ex_abyss":                "bgm_dark_abyss.mp3",    # d8_ex_alternative 暗室段；配深渊  # Incompetech Grand Dark Waltz Moderato 92bpm（2026-09-15 改：世界崩塌→黑暗华尔兹）
        "start":                       None,                       # Ren'Py 入口标签，跳 splashscreen

        # ---- 第 3 日章节（d3_* · 复用现有曲，保持叙事一致性）----
        "d3_start":                    "bgm_hall_gothic_v2.mp3",  # 2026-09-15 改：用 v2 版本，解决孤儿
        "d3_amine_case":               "bgm_dark_abyss.mp3",       # 安明案件（暗黑悬疑）

        # ---- L4 陈词章（d8 · 第十章 香月陈词 →「——闭幕。」）----
        # 曲语沿用全库既有约定：node_n* = bgm_confront（高压表决/指认）；
        # 揭示 = bgm_reveal / bgm_truth_final；推理 = bgm_deduction；
        # 交锋 = bgm_ultimate_confront；收束 = bgm_death_quiet；结算 = None（静音）。
        # ⚠ 只列实际调用了 play_bg 的 label；ch10_l4_motive_gate / ch10_l4_variant_note
        #   无 play_bg 调用（短闸门/短批注，故意继承上一段曲目，避免 2-4 行插一次淡入）。
        "ch10_l4_start":               "bgm_truth_final.mp3",      # 陈词开场·生死之门（沿用 ch3_truth_reveal 揭示语）
        "node_n4":                     "bgm_confront.mp3",         # 指认节点（沿用 node_n1/n2 高压）
        "n4_correct":                  "bgm_reveal.mp3",           # 指认确认（沿用 ch2_identity 真実）
        "ch10_l4_rest_a":              "bgm_deduction.mp3",        # L4 解答主体·推理（天才/畝傍/伪凶手）
        "ch10_l4_anastasia":           "bgm_dark_abyss.mp3",       # 安娜斯塔西亚身世·深淵
        "ch10_l4_motive":              "bgm_suspense_piano.mp3",   # 动机解答·镇魂曲→大屠杀
        "ch10_l4_repartee":            "bgm_ultimate_confront.mp3",# 遗产交锋（拉斯普京→「呵呵」）
        "ch10_l4_lastcard":            "bgm_ultimate_confront.mp3",# 最后王牌·「你不是神」
        "ch10_l4_leave":               "bgm_death_quiet.mp3",      # 起身告别·「我没有回头」→「——闭幕。」
        "e4_close":                    None,                       # E4 结局结算：静音（沿用 ch2_accept_ending）
        "n4_stuck":                    None,                       # N4 停层结算：静音

        # ---- 新结局（2026-10-02 补配乐）----
        "e_makkato_outro":   "bgm_void_mystery.mp3",  # 信麦卡托栽赃木更津→麦卡托当夜死、案子挂起：空洞/错信
        "n4_unresolved_outro": "bgm_dark_branch.mp3",  # 尾声没推出凶手、案子悬着收束：不安/悬而未决
        "n4_killed_outro":   "bgm_piano_horror.mp3",   # 指错人被灭口：钢琴恐怖（家政妇抬头/稿断）
        # 🔴 2026-10-10 P1 试点①：误判密室坏结局（U1-A4 丝线机关说·玩家坚持）——与 n4_killed 同家族（都是"你错了"）
        "d1_gate_wrong":     "bgm_piano_horror.mp3",   # 把丝线机关写进结案→误判密室：钢琴恐怖（同 n4_killed）
        "e3_elegy":          "bgm_sad_waltz.mp3",      # E3 裂缝后淡入：几十亿分之一谁也不信→葬礼/宅子上锁的怅然收束
        "e2_death":          "bgm_death_quiet.mp3",    # E2 麦卡托被灭口、解答随他而死：死之影（替原 n2_correct 释然上行）
        "maid_kill":         "bgm_piano_horror.mp3",   # 隐藏灭口线（夜里门没锁）收尾淡入：与 n4_killed 同家族——都是被家政妇灭口


        # ---- L4 补充：绢代起居室 + 真容揭穿（2026-09-15）----
        "ch10_l4_true_face":       "bgm_death_quiet.mp3",      # 九十岁揭穿：寂静/沉重
        "ch10_l4_kinuyo_study":    "bgm_return.mp3",           # 走向起居室：回归/回忆

        # ---- N3 表决（d7 收尾 · 三态分岔）----
        "node_n3":                     "bgm_confront.mp3",         # 表决节点（沿用 node_n1/n2 高压）
        "n3_oppose":                   "bgm_confront.mp3",         # 反对成立 → L4 上升
        "n3_agree":                    None,                       # 附和 → E3 停层结算：静音（沿用 ch2_accept_ending）
        "n3_stuck":                    None,                       # 皆无 → E2 自然停层：静音

        # ---- 标题 / 片尾（OP·ED 已接线；2026-09-14 单点化）----
        # 换曲 → 改下方 CUE 单点定义；剧本任意段落 play_bg("op") / play_bg("ed") 可复用。
        # ---- P2：按日重切 label（2026-09-14 · 40 条）----
        "prologue_background":              "bgm_valse_gymnopedie.mp3",  # Incompetech Valse Gymnopedie 77bpm；2026-09-15 改：今镜家秘史→优雅钢琴
        "d1s03_gate":              "bgm_suspense_piano.mp3",  # 2026-09-15 改：现场搜查→悬疑
        "d1s04_salon":              "bgm_hub_ambient.mp3",   # 会客室
        "d1s05_case":              "bgm_eerie.mp3",           # 2026-09-15 改：案件调查→诡异
        "d1s06_case":              "bgm_suspense_piano.mp3",  # 2026-09-15 改：案件调查→悬疑
        "d2_morning":              "bgm_gentle_morning.mp3",  # Incompetech Morning 60bpm；2026-09-15 改：清晨→温柔晨曲
        "d2_portraits":              "bgm_eerie.mp3",   # 肖像画：夕颜登场，黑玫瑰/白鸦
        "d2_mitsue":              "bgm_testimony.mp3",   # 雾绘初次对话：咳嗽/私生女伏笔
        "d2_gate_search":              "bgm_suspense_piano.mp3",   # 十字架雕画：第二层伏笔段
        "d2_dinner":              "bgm_hub_ambient.mp3",   # 第2日收束
        "d3_church":              "bgm_church.mp3",   # 教堂段：雾绘/巴赫/11月28日
        "d3_family_history":              "bgm_deduction.mp3",   # 今镜家变迁史：木更津讲解
        "d3_interview":              "bgm_testimony.mp3",   # 问讯段：山部/日纱/遗属
        "d3_storage":              "bgm_suspense_piano.mp3",   # 储藏室现场：定时装置
        "d3_sugihiko":              "bgm_testimony.mp3",   # 菅彦访谈：梅德韦杰夫
        "d4_morning":              "bgm_hub_ambient.mp3",   # 第4日清晨：恐吓信分析
        "d4_bath":              "bgm_eerie.mp3",   # 浴室凶案：静马死，头身分离
        "d4_yugao_testimony":              "bgm_testimony.mp3",   # 夕颜目击证词：十二月的幽灵
        "d4_legenova":              "bgm_eerie.mp3",   # 勒克纳诺瓦书：耶稣孪生说
        "d4_lecture":              "bgm_deduction.mp3",   # 木更津讲义：藏木于林→开棺动机
        "d4_kisarazu_leave":       "bgm_journey.mp3",   # 2026-09-19 补：木更津离城·雪径黄昏空镜。原继承 search_ossuary 的 bgm_mystery_escape（神秘迷宫），与「安静的告别空镜」声画相抵；改用 Incompetech Leaving Home（与 ch1_arrive 赴馆同曲＝首尾呼应）。下游 ch02_start 的 MUSIC=None 接静默章题卡。
        "n1_accept":              "bgm_confront.mp3",   # N1 认同→E1
        "d5_yugao_room":              "bgm_illusion.mp3",   # 夕颜房间：等到太阳落山
        "d5_corridor_warning":              "bgm_suspense_piano.mp3",   # 走廊警告：日本第一号侦探
        "d5_hint":              "bgm_illusion.mp3",        # 2026-09-15 改：麦卡托暗示→幻惑
        "d7_reunion":              "bgm_lake.mp3",              # 2026-09-15 改：重逢→户外
        "d7_night":              "bgm_dark_abyss.mp3",   # 月色癫狂：活祭说
        "d7_date":              "bgm_warm_waltz.mp3",        # Incompetech Devonshire Waltz Moderato 93bpm；2026-09-15 改：约会场景→暖色华尔兹
        "d7_report":              "bgm_deduction.mp3",   # 报告段
        "d7_lecture2":              "bgm_deduction.mp3",   # 讲义2
        "d7_lecture3":              "bgm_deduction.mp3",   # 讲义3
        "n3_oppose_continue":              "bgm_confront.mp3",   # N3 反对后继续
        "n3_end_forever":              "bgm_death_quiet.mp3",   # 永久结束
        "ch10_l4_motive_gate":              "bgm_suspense_piano.mp3",   # L4 动机门
        "ch10_l4_variant_note":              "bgm_suspense_piano.mp3",  # 2026-09-15 改：L4注释→悬疑
    }

    # ------------------------------------------------------------------
    # SFX 映射：音效名 -> sfx 文件名（audio/sfx/ 下）
    # v10 扩库（2026-09-12）：3 → 25 个。文件名对应效果音ラボ PD 库编号（括号内）。
    # ⚠ 当前网络环境下 SFX 源 DNS 故障（效果音ラボ/Wikimedia/GitHub 均不通），
    #   SFX 文件需主人后续手动下载后放入 audio/sfx/ 即自动生效。
    #   play_sfx 已实现"文件缺失静默跳过"，无文件不报错、不崩。
    # ------------------------------------------------------------------
    SFX = {
        # ---- 已就位（3 个，效果音ラボ直链已下）----
        "church_bell":  "sfx_church_bell.mp3",   # 効果音ラボ 鐘（教会鐘）223
        "heartbeat":    "sfx_heartbeat.mp3",     # 効果音ラボ 心音 177
        "clock_tick":   "sfx_clock_tick.mp3",    # 効果音ラボ 時計 174

        # ---- v10 预留（22 个，需后续手动下载）----
        "slash":        "sfx_slash.wav",            # 効果音ラボ 斬撃 259
        "glass_break":  "sfx_glass_break.wav",      # 効果音ラボ 玻璃破碎 318
        "blood":        "sfx_blood.wav",            # 効果音ラボ 血液 169
        "blood_drop":   "sfx_blood_drop.wav",       # 効果音ラボ 血滴 188 ｜⛔ 留库存：全库无场面对应（只有「血迹呈滴落状」的事后描写，没有「听见滴落」的时刻）
        "blood_splash": "sfx_blood_splash.wav",     # 効果音ラボ 血溅 168
        "book_flip":    "sfx_book_flip.ogg",
        "book_close":   "pfx_book_close.wav",    # 2026-10-07 补：d8_l4_reveal:1705 书合拟音原 play_sfx 无定义→不响；文件已存在未映射        # 効果音ラボ 翻书 213
        "footsteps":    "sfx_footsteps.mp3",        # 効果音ラボ 脚步-室内 156
        "footsteps_stone": "sfx_footsteps_stone.wav", # 効果音ラボ 脚步-石阶 264
        "bell_big":     "sfx_bell_big.ogg",         # 効果音ラボ 钟-大 223
        "bell_small":   "sfx_bell_small.ogg",       # 効果音ラボ 钟-小 174
        "wind":         "sfx_wind.ogg",             # 効果音ラボ 风-轻 154
        "thunder":      "sfx_thunder.ogg",          # 効果音ラボ 雷 222
        "bird":         "sfx_bird.wav",             # 効果音ラボ 鸟鸣 179
        "water":        "sfx_water.ogg",            # 効果音ラボ 水流 211
        "candle":       "sfx_candle.wav",           # 効果音ラボ 蜡烛火苗 218
        "chain":        "sfx_chain.wav",            # 効果音ラボ 铁链 163
        "lock":         "sfx_lock.wav",             # 効果音ラボ 锁 209
        "doorbell":     "sfx_doorbell.wav",         # 効果音ラボ 门铃 212 ｜⛔ 留库存：明治末洋馆/山村无电门铃（d2 晚餐铃声是手摇铃 bell_small）
        "rain":         "sfx_rain.ogg",             # 効果音ラボ 雨 229
        "water_drop":   "sfx_water_drop.ogg",       # 効果音ラボ 水珠 268
        "paper":        "sfx_paper.mp3",            # 纸张翻动（2026-09-14 由 77.95s ogg 裁剪而来，变体 _01/_02）
        "wind_chime":   "sfx_wind_chime.ogg",       # 効果音ラボ 风铃 215
        "fire":         "sfx_fire.ogg",             # 壁炉/茶炊余烬（2026-09-15 解决孤儿）

        # ---- Mixkit CC0（2026-09-15，VPN 直下 preview.mp3）----
        "door_open":      "sfx_door_open.mp3",      # Mixkit #190 Scary wooden door opening
        "door_close":     "sfx_door_close.mp3",     # Mixkit #189 Creaky closing wood door
        "door_creak":     "sfx_door_creak.mp3",     # Mixkit #193 Old church door open
        "key_turn":       "sfx_key_turn.mp3",       # Mixkit #2842 Door key in door lock
        "lock_ancient":   "sfx_lock_ancient.mp3",   # Mixkit #187 Old medieval door lock
        "door_knock":     "sfx_door_knock.mp3",     # Mixkit #197 Knocking on thick wooden
        "musicbox_lullaby": "sfx_musicbox_lullaby.mp3", # Mixkit #697 Japanese music box notif；🔖 预留：原 ch3_after_curtain「终章落幕后的八音盒（余韵/悼念）」用；09-15 该段更名 e5_outro 改走静音继承（见上方 MUSIC 表头预留登记），键保留勿删
        "musicbox_short":   "sfx_musicbox_short.mp3",   # Mixkit #699 Greeting music box tone
        "musicbox_toy":     "sfx_musicbox_toy.mp3",     # Mixkit #700 Baby toy music box lullaby ｜⛔ 留库存：全库无玩具八音盒场面
        "whisper":        "sfx_whisper.mp3",        # Mixkit #302 Male conspiracy voices whispers
        "page_turn":      "sfx_page_turn.mp3",      # Mixkit #1104 Page turn single
        "thud":           "thud.wav",              # 拍桌「异议！」专用——2026-10-02 程序合成（90Hz 低频撞击+180Hz 桌面共鸣+0.02s 噪声拍头，0.38s）；如日后拿到更真的实木桌采样，替换本文件同名即可

        # ---- 《鸦》DLC 专属 SFX（2026-10-25 · tools/synth_nohu_audio.py 程序合成，自产零版权）----
        # 为什么自产：日式音效（拍子木/障子滑轨/雪地/人偶关节）在 CC0 库里几乎找不到，
        #   而免费站多为「不可商用」或需逐条署名；自产可保证音色统一且无授权风险。
        "crow_cry":       "sfx_crow_cry.wav",     # 鸦叫（C8：仅氛围）
        "taiko_hit":      "sfx_taiko_hit.wav",    # 太鼓单击（祭仪）
        "hyoshigi":       "sfx_hyoshigi.wav",     # 拍子木（能乐开场）
        "shoji_slide":    "sfx_shoji_slide.wav",  # 障子纸门滑动（≠西洋门）
        "snow_step":      "sfx_snow_step.wav",    # 雪地脚步（≠石板）
        "doll_creak":     "sfx_doll_creak.wav",   # 人偶关节干涩声（人偶意象的声音签名）
        "cicada":         "sfx_cicada.wav",       # 蝉声齐鸣（时间流逝感）
        # ch23 掐杀段的空气底噪（2026-10-25 P0）。⛔ 不进 SFX_CALLS：它由脚本
        # 直接 renpy.sound.play 起、并在 F 段前 stop，不用 passage 触发（需精确控制起止）。
        "breath_thin":    "sfx_breath_thin.wav",  # 峰值 -26dBFS/RMS -42dBFS，近不可闻

        # ---- 补齐：**在播但长期没登记**的谜题三声（2026-11-08）----
        # 这三个文件一直被 systems/audio_reasoning.rpy 的线索按 bare 文件名直呼（sound_name），
        # 从来没有进过本表 ⇒ ① play_sfx 引用不到；② 音效鉴赏永远看不到；
        #   ③ 线索播完 unlock_sfx_file 也查不到 id。
        # ⛔ 显示名一律中性（只说「听感」，不写房间/地点 —— 那会替玩家解题）。
        "ambience_footsteps": "ambience_footsteps.wav",  # 24s 缓行脚步底噪（谜题 c1）
        "dialogue_door":      "dialogue_door.wav",       # 一次门扉开合（谜题 c2）
        "clock_tower":        "clock_tower.wav",         # 三响钟声（谜题 c4；由 sfx_church_bell.mp3 拼接，5.50s）
    }

    # 🔴 2026-11-07（音效鉴赏）· SFX **文件名 → id 反查**表。
    #   为什么需要：全库有若干个**绕开 play_sfx 的播放入口**，它们只拿到文件名：
    #     · sound_dissonance(layer) → DISSONANCE_LAYERS[文件]
    #     · sound_absence(keep=id)  → SFX[id] 后直呼 renpy.sound.play
    #     · systems/audio_reasoning.rpy 的听觉谜题线索（sound_name ＝ 文件名）
    #     · 剧本里少量 `renpy.sound.play("audio/sfx/xxx.wav")` 直呼
    #   ⇒ 只给上面这些入口补「听过即解锁」，否则那些真正响过的音效永远进不了鉴赏。
    _SFX_FILE2ID = {v: k for k, v in SFX.items()}

    def unlock_sfx_file(fname):
        """按**文件名**解锁音效条目（绕开词典的入口用）。未入册/无此文件 ⇒ 静默。"""
        try:
            sid = _SFX_FILE2ID.get(fname)
            if sid:
                unlock_music(sid)
        except Exception:
            pass

    # ------------------------------------------------------------------
    # passage -> 需叠加的一次性音效（与 BGM 独立）
    # v10 扩库：4 → 28 条。绑到关键剧情点。文件缺失时 play_sfx 静默跳过。
    # ------------------------------------------------------------------
    SFX_CALLS = {
        "nohu_ch0001_senbon_room_winter": "snow_step",   # 自动补全：物件动作音效
        "nohu_ch02_village_in": "door_open",   # 自动补全：物件动作音效
        "nohu_ch03_village_in": "door_open",   # 自动补全：物件动作音效
        "nohu_ch04_crows": "crow_cry",   # 自动补全：物件动作音效
        "nohu_ch06_gate_open": "door_open",   # 自动补全：物件动作音效
        "nohu_ch07_kamiyashiro_stage": "taiko_hit",   # 自动补全：物件动作音效
        "nohu_ch07_kamiyashiro_stage_2": "taiko_hit",   # 自动补全：物件动作音效
        "nohu_ch07_kamiyashiro_stage_3": "taiko_hit",   # 自动补全：物件动作音效
        "nohu_ch07_kamiyashiro_stage_4": "taiko_hit",   # 自动补全：物件动作音效
        "nohu_ch07_old_well": "water_drop",   # 自动补全：物件动作音效
        "nohu_ch07_storehouse": "doll_creak",   # 自动补全：物件动作音效
        "nohu_ch07_storehouse_2": "doll_creak",   # 自动补全：物件动作音效
        "nohu_ch07_village_in": "door_open",   # 自动补全：物件动作音效
        "nohu_ch08_storehouse": "doll_creak",   # 自动补全：物件动作音效
        "nohu_ch08_storehouse_2": "doll_creak",   # 自动补全：物件动作音效
        "nohu_ch09_attic": "doll_creak",   # 自动补全：物件动作音效
        "nohu_ch09_attic_2": "doll_creak",   # 自动补全：物件动作音效
        "nohu_ch09_ruin_snow": "snow_step",   # 自动补全：物件动作音效
        "nohu_ch10_palace_clock": "lock",   # 自动补全：物件动作音效
        "nohu_ch14_note": "paper",   # 自动补全：物件动作音效
        "nohu_ch14_storehouse": "doll_creak",   # 自动补全：物件动作音效
        "nohu_ch14_storehouse_2": "doll_creak",   # 自动补全：物件动作音效
        "nohu_ch15_jar_well": "water_drop",   # 自动补全：物件动作音效
        "nohu_ch15_ruin_well": "water_drop",   # 自动补全：物件动作音效
        "nohu_ch17_burial_well": "water_drop",   # 自动补全：物件动作音效
        "nohu_ch17_lock": "lock",   # 自动补全：物件动作音效
        "nohu_ch19_crows": "crow_cry",   # 自动补全：物件动作音效
        "nohu_ch20_village_in": "door_open",   # 自动补全：物件动作音效
        "nohu_ch21_attic": "doll_creak",   # 自动补全：物件动作音效
        "nohu_ch24_attic": "doll_creak",   # 自动补全：物件动作音效
        "nohu_ch24_shaft": "water_drop",   # 自动补全：物件动作音效
        "nohu_ch24_storehouse": "doll_creak",   # 自动补全：物件动作音效
        "nohu_ch24_tunnel": "water_drop",   # 自动补全：物件动作音效
        "nohu_ch24_well_bottom": "water_drop",   # 自动补全：物件动作音效
        "nohu_ch24_well_woman": "water_drop",   # 自动补全：物件动作音效
        "nohu_ch25_jar_well": "water_drop",   # 自动补全：物件动作音效
        "nohu_ch26_jar_well": "water_drop",   # 自动补全：物件动作音效
        # ============================================================================
        # 《鸦》DLC 一次性音效（2026-10-25）
        # ----------------------------------------------------------------------------
        # 纪律（《鸦DLC_开发要求》§一）：
        #   · C8：鸦鸣 ⛔ 只作氛围，⛔ 不得作为「这里有线索」的提示音
        #   · C17：任何音效 ⛔ 不得承担提示器职能（听到一声就该去看某处 = 替玩家推理）
        #   · C1：ch23 掐杀段 ⛔ 无任何交互反馈音（该段在 MUSIC 表亦为 None）
        # ============================================================================
        "nohu_crows":              "crow_cry",      # 开场鸦群（C8：氛围）
        "nohu_ch07_crows":         "crow_cry",      # 薪能 F 段鸦群袭来
        "nohu_ch07_stage":         "hyoshigi",      # 薪能开场·拍子木
        "nohu_ch18_festival":      "taiko_hit",     # 火祭木祭·太鼓
        "nohu_ch06_kagura_announce":"taiko_hit",    # 宣布薪能·一声太鼓
        "nohu_ch01_veranda":       "cicada",        # 缘侧·夏末蝉鸣
        "nohu_ch02_paddy":         "cicada",        # 稻田·蝉
        "nohu_ch16_torizo":        "crow_cry",      # 橡木林（林中鸦声，氛围）
        "nohu_ch09_doll_night":    "doll_creak",    # 烛光里的人偶
        "nohu_ch07_attic_woman":   "doll_creak",    # 阁楼那个「女人」
        "nohu_ch08_doll_day":      "doll_creak",    # 白天的人偶
        "nohu_ch13_doll_room":     "doll_creak",    # 姊姊的人偶
        "nohu_ch17_moon":          "doll_creak",    # 满月仓库·松虫
        "nohu_ch26_doll":          "doll_creak",    # 无脸人偶
        "nohu_well":               "water_drop",    # 井底滴水
        "nohu_ch25_well":          "water_drop",    # 井底密室
        "nohu_ch00_gate":          "snow_step",     # 都市雪夜脚步

        # ---- 第一章（序章 → N1）----
        "prologue":         None,
        "ch1_arrive":       "door_open",      # 2026-09-15：抵达事务所，门开声引入
        "ch1_hall":         "footsteps",        # 走廊脚步
        "ch1_hall_look":    None,
        "ch1_ito":          "slash",            # 斩首（原作核心恐怖意象）
        "ch1_arima":        "footsteps",        # 走廊脚步
        "search_hub":       None,
        "search_ito":       None,
        "search_hisae":     None,
        "search_gate":      "thunder",          # 门后异响
        "search_arima":     None,
        "search_ossuary":   "door_open",        # 2026-09-15：进入骨堂门开（阴森木门）
        "deduce_r01":       "paper",            # 翻书（推理）
        "timeline":         None,
        "night_lv1":        "wind",             # 夜间环境风
        "node_n1":          "heartbeat",        # 对质心跳
        "n1_correct":       "bird",             # 对质成功：鸟鸣（释然）
        "n1_wrong":         "heartbeat",        # 对质失败：心跳（紧张）
        "accept_ending":    None,
        "show_genealogy":   None,
        "ch01_start":       None,

        # ---- 第二章（第七章 → N2）----
        "ch02_start":       None,
        "ch2_d5_arrive":    None,
        "ch2_makkato_talk": "heartbeat",        # 对质心跳
        "ch2_twins":        "wind",             # 湖畔风
        "ch2_lake_invite":  None,
        "ch2_lake_scene":   "water",            # 水声
        "ch2_lake_boat":    None,
        "ch2_lake_shore":   "wind",             # 湖畔风
        "ch2_hisae_grief":  None,
        "ch2_d5_evening":   "wind",             # 傍晚风
        "ch2_blank_lv2":    "clock_tick",       # 故意静默 + 时钟
        "ch2_d6_dawn":      "bird",             # 清晨鸟鸣
        "ch2_hisae_room":   None,
        "ch2_record_b":     "paper",            # 记录翻纸
        "ch2_identity":     "bell_small",       # 身份揭示钟声
        "ch2_after_identity": None,
        "ch2_forehead":     "heartbeat",        # 额头紧张
        "ch2_d7_return":    None,
        "ch2_makkato_lecture": "paper",         # 解说翻纸
        "ch2_l2_note":      "paper",
        "ch2_makkato_dead": "blood_splash",     # 血溅（高潮）
        "ch2_hat_testimony": "paper",
        "node_n2":          "heartbeat",
        "n2_correct":       "bird",
        "n2_wrong":         "heartbeat",
        "ch2_accept_ending": None,
        "ch2_show_genealogy": None,

        # ---- 第三章（第九章 → 尾声）----
        "ch03_start":       None,
        "ch3_church_arrive": "bell_big",        # 教堂钟声
        "ch3_makkato_explanation": "paper",     # 解说翻纸
        "ch3_makkato_conclusion": None,
        "ch3_truth_reveal": "church_bell",      # 真相钟声（现有）
        "ch3_epilogue":     "clock_tick",       # 尾声时钟
        "ch3_final_scene":  "wind_chime",       # 片尾风铃

        # ---- 第三章·对质段（v10）----
        "ch3_dual_memory":       "heartbeat",        # 双记忆心跳
        "ch3_dual_memory_play":  "whisper",     # 2026-09-15：双记忆播放段 → 幽灵低语
        "ch3_dual_memory_f7_entry": None,
        "ch3_dual_memory_seg4":  "heartbeat",
        "ch3_dual_memory_scene_3_dark": "thunder",   # 暗黑分支雷
        "ch3_ultimate_confront": "heartbeat",        # 极真对决心跳

        # ---- 第三章·密室庄（v10）----
        "ch3_secret_manor":            "footsteps",        # 密室脚步
        "ch3_secret_manor_cellar":     "chain",            # 地窖铁链
        "ch3_secret_manor_investigate": "paper",           # 调查翻纸
        "ch3_secret_manor_debate":     "whisper",         # 2026-09-15：辩论/心理对峙，幽灵低语（替代脚步声）
        "ch3_secret_manor_queen":      "bell_small",       # 王室钟声
        "ch3_secret_manor_choice1":    "door_knock",      # 2026-09-15：手稿"敲了敲"意象，选择前门响（心理暗示）
        "ch3_secret_manor_choice2":    None,
        "ch3_secret_manor_end":        "wind_chime",       # 密室结尾风铃
        "ch3_receipt_e6":              None,
        "ch3_no_answer":               "clock_tick",       # 「没有凶手」：时钟（空茫）

        # ---- 零散（v10）----
        "ch3_wall_materials":          "paper",        # 翻材料
        "node_n1_retry":               "heartbeat",    # 对质失败心跳
        "node_n1_success":             "bird",         # 对质成功鸟鸣
        "ch3_world_break":             "whisper",    # 2026-09-15：世界崩塌的幻听低语
        "start":                       None,

        # ---- L4 陈词章（d8）----
        # 沿用既有惯例：真相钟声 = church_bell（ch3_truth_reveal）；
        # 表决/指认/交锋心跳 = heartbeat（node_n1/n2、ch3_ultimate_confront）；
        # 推理翻材料 = paper（deduce_r01）；收束时钟 = clock_tick（ch3_epilogue）。
        "ch10_l4_start":               "church_bell",  # 陈词开场·真相钟声
        "node_n4":                     "heartbeat",    # 指认心跳
        "n4_correct":                  "bell_small",   # 指认确认（沿用 ch2_identity）
        "ch10_l4_rest_a":              "paper",        # 翻材料（推理）
        "ch10_l4_anastasia":           "paper",
        "ch10_l4_motive":              "paper",
        "ch10_l4_repartee":            "heartbeat",    # 遗产交锋
        "ch10_l4_lastcard":            "heartbeat",    # 最后王牌
        "ch10_l4_leave":               "clock_tick",   # 收束时钟
        "e4_close":                    None,           # 结局结算静音
        "n4_stuck":                    None,           # 停层结算静音

        # ---- N3 表决 ----
        "node_n3":                     "heartbeat",    # 表决心跳
        "n3_oppose":                   None,           # 过渡段，继承 node_n3
        "n3_agree":                    None,           # 停层静音
        "n3_stuck":                    "clock_tick",   # 「礼拜堂里只有沉默」：时钟（空茫，沿用 ch3_no_answer）
        # ---- P2：按日重切 label（2026-09-14 · 40 条）----
        "prologue_background":             None,           # 序章背景
        "d1s03_gate":             "paper",       # 现场搜查：有马左手钥匙
        "d1s04_salon":             None,           # 会客室
        "d1s05_case":             "paper",       # 案件调查
        "d1s06_case":             "paper",       # 案件调查
        "d2_morning":             "clock_tick",       # 第2日清晨：独处，舒伯特即兴曲
        "d2_portraits":             None,           # 肖像画：夕颜登场，黑玫瑰/白鸦
        "d2_mitsue":             None,           # 雾绘初次对话：咳嗽/私生女伏笔
        "d2_gate_search":             None,           # 十字架雕画：第二层伏笔段
        "d2_dinner":             None,           # 第2日收束
        "d3_church":             "church_bell",       # 教堂段：雾绘/巴赫/11月28日
        "d3_family_history":             "paper",       # 今镜家变迁史：木更津讲解
        "d3_interview":             None,           # 问讯段：山部/日纱/遗属
        "d3_storage":             None,           # 储藏室现场：定时装置
        "d3_sugihiko":             None,           # 菅彦访谈：梅德韦杰夫
        "d4_morning":             "clock_tick",       # 第4日清晨：恐吓信分析
        "d4_bath":             "slash",       # 浴室凶案：静马死，头身分离
        "d4_yugao_testimony":             None,           # 夕颜目击证词：十二月的幽灵
        "d4_legenova":             "paper",       # 勒克纳诺瓦书：耶稣孪生说
        "d4_lecture":             "paper",       # 木更津讲义：藏木于林→开棺动机
        "n1_accept":             "heartbeat",       # N1 认同→E1
        "d5_yugao_room":             None,           # 夕颜房间：等到太阳落山
        "d5_corridor_warning":             "footsteps",       # 走廊警告：日本第一号侦探
        "d5_hint":             None,           # 提示段：视野要更开阔
        "d7_reunion":             None,           # 重逢段
        "d7_night":             None,           # 月色癫狂：活祭说
        "d7_date":             None,           # 岚山/四条咖啡馆：我们结婚吧
        "d7_report":             "paper",       # 报告段
        "d7_lecture2":             "paper",       # 讲义2
        "d7_lecture3":             "paper",       # 讲义3
        "n3_oppose_continue":             "heartbeat",       # N3 反对后继续
        "n3_end_forever":             None,           # 永久结束
        "ch10_l4_motive_gate":             "heartbeat",       # L4 动机门
        "ch10_l4_variant_note":             "paper",       # L4 变体注释

        # ---- 补充：d8 新 label + d3/prologue 缺 SFX（2026-09-15）----
        "ch10_l4_true_face":             "candle",       # 九十岁揭穿：蜡烛燃烧
        "ch10_l4_kinuyo_study":          "fire",         # 起居室：壁炉余烬
        "d3_start":                      "bird",         # 第3日清晨：山鸟鸣叫
        "d3_amine_case":                 "slash",        # 畝傍案：斩首（莎乐美意象）
        "prologue_look":                 "page_turn",    # 2026-09-15：读委托信/恐吓信 → 翻页声（比 paper 更贴切）
    }

    # ------------------------------------------------------------------
    # 安全播放 helper
    # ------------------------------------------------------------------
    def _bgm_path(track):
        return "audio/bgm/" + track

    # 章节开头/结尾触发 UI 音效的 passage 集合（2026-09-16）
    # 集中定义，play_bg 入口自动触发 UI_SFX；剧本零改动
    CHAPTER_START_PASSES = {"prologue", "ch01_start", "ch02_start", "ch03_start",
                            # ---- 《鸦》DLC（2026-10-25）：改造前 27 章一次章首音效都没响过 ----
                            "nohu_ch00_gate", "nohu_ch02_veranda", "nohu_ch03_morning",
                            "nohu_ch04_city", "nohu_ch05_hill", "nohu_ch06_gate_open",
                            "nohu_ch07_stage", "nohu_ch08_death_news", "nohu_ch09_funeral",
                            "nohu_ch10_basket", "nohu_ch11_flashback", "nohu_ch12_climb",
                            "nohu_ch13_doll_room", "nohu_ch14_islet", "nohu_ch15_body",
                            "nohu_ch16_bucket", "nohu_ch17_moon", "nohu_ch18_islet",
                            "nohu_ch19_growth", "nohu_ch20_bandage", "nohu_ch21_confront",
                            "nohu_ch22_first_night", "nohu_ch23_river", "nohu_ch24_night",
                            "nohu_ch25_reflect", "nohu_ch26_doll"}
    CHAPTER_ENDING_PASSES = {
        "accept_ending",       # N1 接受 → 谱系图
        "ch2_accept_ending",   # N2 接受 → 谱系图
        "n3_agree",            # N3 附和 → 结局 3 层
        "n3_stuck",            # N3 停层 → 结局 2 层
        "e4_close",            # E4 收束 → 尾声
        "n4_stuck",            # N4 停层
        "n2_wrong",            # N2 失败（非结局，但紧张峰值）
    }

    def play_bg(passage, record_sfx_unlock=True):
        """段落入口：BGM ＋ 一次性音效 ＋ 环境音层 ＋ UI 章节音效。

        BGM 解析顺序：CUE 语义名（'op'/'ed'）→ MUSIC 表 → 表外则静默跳过（保持上一曲）。
        值为 None 则停乐；文件缺失则静默跳过（不报错、不崩）；
        同曲已在播则不重启，避免枢纽循环段反复淡入。

        2026-09-14：SFX_CALLS 并入本入口。此前剧本 125 处全调 play_bg、
        play_bgm_and_ambience 全项目 0 调用 → 76 条音效映射从未生效（死表）。
        注意 SFX 段在 BGM 分支**之外**：passage 不在 MUSIC 表、或 MUSIC=None 时
        音效仍照常触发（例：ch3_no_answer 静音 + clock_tick，本就是设计意图）。
        无 SFX 表项的段落行为与旧版完全一致。

        2026-09-14：AMBIENCE_CALLS 并入本入口。策略＝「停旧启新」：
        play_bg 是每段唯一入口，进段即比对 AMBIENCE_CALLS 目标值与当前播放值，
        不同则先 stop_ambience(fade=1.5) 再 play_ambience（新值 None → 只停不启）。
        同名不重启（避免枢纽循环段反复淡入）。
        ✅ 2026-10-08 核实：epilogue 12 处 play_bg 全部正常——
        ch3_epilogue / ch3_dual_memory / ch3_dual_memory_play / ch3_dual_memory_scene_3_dark /
        ch3_ultimate_confront / ch3_final_scene 均已登记在 MUSIC 表与 AMBIENCE_CALLS 表。
        「幽灵 play_bg」系 09-14 初版残留注释，MUSIC 表后续填充后注释未同步清理，现已删除警告。

        2026-09-16：UI 章节音效并入本入口。passage ∈ CHAPTER_START_PASSES → play_ui_sfx("chapter_start")；
        passage ∈ CHAPTER_ENDING_PASSES → play_ui_sfx("ending_reveal")。
        🔄 2026-11-08 订正：本入口**只覆盖**上表 passage（prologue/ch01_start/ch02_start/ch03_start ＋ 鸦 DLC）；
        主线章首的 passage（d2_morning/d3_start/d4_morning/ch2_blank_lv2/ch2_d7_return）**不在**表内 ⇒ 那 7 处
        原写作 play_sfx("chapter_start")（查 SFX 表、无此 id ⇒ no-op、章首提示音全程不响），已改为 play_ui_sfx。
        """
        p = None
        if passage in CUE_PATHS:
            p = CUE_PATHS[passage]
        elif passage in MUSIC:
            if MUSIC[passage] is None:
                renpy.music.stop(channel="music", fadeout=1.5)
            else:
                p = _bgm_path(MUSIC[passage])
        if p:
            if not renpy.loadable(p):
                pass
            elif renpy.music.get_playing(channel="music") != p:
                # [2026-10-25 音量系数表] 42 条 BGM 集成响度原为 -10.3 ~ -34.7 LUFS（差 24.4dB），
                # 按 audio_levels.rpy 的系数拉到 -18 LUFS 附近；⛔ 不改音频文件本身（保真度优先）
                #
                # [2026-10-26 加 fadeout（主人选 D「先真机实测再定」，实测后定案）]
                # 实测方法（tools/probe_cut_masking.py）：构造「旧曲尾 + 接缝 + 新曲头」
                # 合成信号，量接缝 |Δ| / 局部 ±100ms RMS，阈值 <1.41 不易闻 / >2.0 明显。
                # 结果（6 组真实切换对，各 150 次随机相位）：
                #   · 硬切（无 fadeout）：平均 **1.74**（临界），最差 village_calm→unease **2.47**
                #   · 加 0.2s 过渡：平均 **0.10**（降低 17 倍，完全不可闻）
                #   · 加 0.5s 过渡：0.11（与 0.2s 相当，但听感更"拖"，故取 0.2）
                # 另经真机探针确认引擎内部确实有过渡期（play 新曲后 get_playing 仍返回旧曲，
                # 0.5s 后才切换），但该过渡**不足以**把阶跃压到掩蔽阈值以下。
                # ⇒ 显式给 fadeout=0.2，把「临界可闻」压到「不可闻」。
                renpy.music.play(p, channel="music", loop=True, fadein=1.0,
                                 fadeout=0.2,
                                 relative_volume=AUDIO_LEVEL.get(p, 1.0))

        # 一次性音效（与 BGM 独立；无表项 → no-op）
        sfx_name = SFX_CALLS.get(passage)
        if sfx_name:
            play_sfx(sfx_name, record_unlock=record_sfx_unlock)

        # UI 章节音效（章节开始 / 结尾揭示）
        if passage in CHAPTER_START_PASSES:
            play_ui_sfx("chapter_start")
        elif passage in CHAPTER_ENDING_PASSES:
            play_ui_sfx("ending_reveal")

        # 环境音层：停旧启新（passage 不在 AMBIENCE_CALLS → 视为 None，只停不启）
        amb_name = AMBIENCE_CALLS.get(passage)
        if amb_name != _ambience_current.get("name"):
            if _ambience_current.get("name"):
                stop_ambience(fade=1.5)
            if amb_name:
                play_ambience(amb_name)

    def play_cue(cue, loop=True, fadein=1.0):
        """播放主题曲（语义名 'op'/'ed'）。换曲只改上方 CUE 定义，此处不用动。

        与 play_bg 的差异：支持 loop / fadein 参数（ED 需 loop=False），
        且不查 MUSIC 表 —— 供标题画面、终章黑场、档案返回主菜单等直接调用。
        """
        p = cue_path(cue)
        if not p or not renpy.loadable(p):
            return
        if renpy.music.get_playing(channel="music") == p:
            return
        renpy.music.play(p, channel="music", loop=loop, fadein=fadein)

    def sfx_variant_pool(fname):
        """返回「基文件 + 连续兄弟变体」的候选路径列表（相对 audio/sfx/）。

        变体约定：sfx_x.ext 的兄弟 sfx_x_01.ext / _02.ext…，编号须连续（断档即止）。
        基文件不存在 → 返回空列表（调用方静默跳过，防御原则）。
        单点实现在此处，play_sfx 与 systems/audio_system.rpy 的 play_sfx_v 共用。
        """
        base = "audio/sfx/" + fname
        if not renpy.loadable(base):
            return []
        stem, ext = fname.rsplit(".", 1)
        pool = [base]
        for i in range(1, 10):
            v = "audio/sfx/%s_%02d.%s" % (stem, i, ext)
            if renpy.loadable(v):
                pool.append(v)
            else:
                break
        return pool

    def play_sfx(name, record_unlock=True):
        """播放一次性音效；文件缺失则静默跳过。
        变体感知（2026-09-14）：存在兄弟变体时从池中随机挑一个，
        消除连续播放同一音效的机械感；无变体时行为与旧版完全一致。"""
        f = SFX.get(name)
        if not f:
            return
        pool = sfx_variant_pool(f)
        if not pool:
            return
        _chosen = renpy.random.choice(pool)
        # [2026-10-25 音量系数表] audio_levels.rpy：sfx 只压不抬，未超峰值阈值为 1.0 ⇒ 无表项＝原样
        renpy.sound.play(_chosen, channel="sound",
                         relative_volume=AUDIO_LEVEL.get(_chosen, 1.0))
        # 「音效鉴赏」（2026-11-07）：听过即解锁。unlock_music 内已判「是否在目录里」，
        #   不在目录＝静默跳过（幂等、不写档、不报错）。
        if record_unlock:
            try:
                unlock_music(name)
            except Exception:
                pass

    def stop_bg(fade=2.0):
        renpy.music.stop(channel="music", fadeout=fade)

    # ------------------------------------------------------------------
    # P0-1 声音缺席（2026-09-20 · 三类AVG玩法借鉴落地）
    # 参照音响小说祖传手法：恐惧峰值前不是加一声响，而是把声音抽掉。
    # 工程上是 CUE 编排不是新功能——复用现有 stop/play 通道操作。
    # ------------------------------------------------------------------
    # 声音缺席状态（记录抽空前的 BGM 路径，供恢复时判断是否同曲）
    _sound_absence_state = {"active": False, "bgm_before": None, "amb_before": None}

    def sound_absence(keep="clock_tick", fade=1.5, mono_volume=0.25):
        """声音缺席：爆点前抽空 BGM 与环境音，只留一个单声道元素。

        参数：
          keep        —— 保留的单声道音效名（查 SFX 表）；None 表示完全静默。
                         候选："clock_tick"（钟表，默认）／"heartbeat"（心跳）／None
          fade        —— BGM/环境音淡出时长（秒），默认 1.5
          mono_volume —— 保留音效的相对音量，默认 0.25（极轻，似有若无）

        用法（剧本爆点前 1-2 句）：
          $ sound_absence(keep="clock_tick")    # 抽空＋留钟表
          $ sound_absence(keep=None)             # 完全静默
          # ... 爆点画面 ...
          # 下一段 play_bg() 自动恢复（fadein=1.0 自然回满，不立刻回满）

        纪律（P0-1 红线）：
          - 不做突响（sting）吓人；声音缺席服务「每次死人的时候我都不在」，不服务惊吓反射。
          - 爆点后不立刻回满——由下一段 play_bg 的 fadein 自然恢复，制造「余震」感。
          - 只动 music/ambience 通道，不碰 sound/ui 通道（一次性音效仍可正常触发）。
        """
        # 记录抽空前状态（供调试/幂等判断）
        _sound_absence_state["bgm_before"] = renpy.music.get_playing(channel="music")
        _sound_absence_state["amb_before"] = _ambience_current.get("name")
        _sound_absence_state["active"] = True

        # 抽空 BGM
        renpy.music.stop(channel="music", fadeout=fade)
        # 抽空环境音
        if _ambience_current.get("name"):
            stop_ambience(fade=fade)

        # 保留单声道元素（走 sound 通道，一次性播放；若需循环则调用方自行 play_sfx 多次）
        if keep and keep in SFX:
            # 单声道音效用极低音量，似有若无
            f = SFX[keep]
            p = "audio/sfx/" + f
            if renpy.loadable(p):
                renpy.sound.play(p, channel="sound", relative_volume=mono_volume)
                # 音效鉴赏（2026-11-07）：保留声也是真响过的音效 ⇒ 听过即解锁。
                unlock_sfx_file(f)

    def restore_sound(fade=1.0):
        """从声音缺席中恢复（一般不需要手动调用——下一段 play_bg 自动恢复）。

        仅在「爆点后紧接的段落没有 play_bg 调用」时使用（极少见）。
        恢复时不立刻回满，用 fade 渐变。
        """
        if not _sound_absence_state["active"]:
            return
        _sound_absence_state["active"] = False
        # BGM 恢复由调用方 play_bg 处理；这里只确保环境音可被下一段接管
        # （不自动恢复环境音，因为下一段 play_bg 会按 AMBIENCE_CALLS 重新设置）

    # ------------------------------------------------------------------
    # P0-2 红字断言演出（2026-09-20）
    # 参照《海猫鸣泣之时》红字真实——不可违逆的断言压场。
    # trust_choice 数据层已在，缺的是演出层的仪式感。
    # ------------------------------------------------------------------
    if not hasattr(store, "assertion_level"):
        store.assertion_level = 0

    def start_assertion(level=1):
        """开启红字断言演出模式。level: 1=N4轻, 2=N5中, 3=N6′重。"""
        store.assertion_level = max(0, min(3, int(level)))
        fade_map = {1: 1.0, 2: 1.5, 3: 2.0}
        sound_absence(keep="clock_tick", fade=fade_map.get(store.assertion_level, 1.5))

    def end_assertion():
        """结束红字断言演出模式，恢复正常对话样式。"""
        store.assertion_level = 0

    def bgm_is_ready(passage):
        """调试用：该 passage 的 BGM 文件是否已就位。"""
        track = MUSIC.get(passage)
        if track is None:
            return True  # 静音节段，无需文件
        return renpy.loadable(_bgm_path(track)) if track else False

    # ------------------------------------------------------------------
    # 环境音层（v10 · 2026-09-12）：叠在 BGM 之上的氛围循环
    # 使用独立 channel（"ambience"），音量控制在 0.3，不与 BGM 抢频段
    # 文件缺失时静默跳过，框架就位后等文件到位即生效
    # ------------------------------------------------------------------
    AMBIENCE = {
        "wind":         "ambience_wind.wav",       # 户外/湖畔/夜间风
        "rain":         "ambience_rain.mp3",       # 雨夜环境（Mixkit #1247 Long rain ambience）
        "heartbeat":    "ambience_heartbeat.wav",  # 对质/紧张极轻心跳
        "footsteps":    "ambience_footsteps.wav",  # 室内脚步循环
        "fireplace":    "ambience_fireplace.mp3",  # 壁炉/篝火噼啪（Mixkit #1329 Campfire burning crackles）
        # ---- 《鸦》DLC 专属环境层（2026-10-25，程序化合成，见 tools/synth_nohu_audio.py）----
        "cicada":       "ambience_cicada.ogg",        # 夏末蝉鸣（鸦的主基调）
        "night_insects":"ambience_night_insects.ogg", # 夜虫·铃虫/松虫（本章核心意象）
        "crowd_festival":"ambience_crowd_festival.ogg",# 祭典人声远景（不可辨识，⛔ 不做具体台词）
        "water_well":   "ambience_water_well.ogg",    # 井底滴水·幽闭
        "stream":       "ambience_stream.ogg",        # 开阔河岸·溪流（river 挂点）
        "indoor_air":   "ambience_indoor_air.ogg",    # 室内空气层（极轻，-34dBFS；C17：无可辨识事件）
    }

    # 场景 -> 环境音层名字（None 表示无环境音）
    AMBIENCE_CALLS = {
        "nohu_ch19_palace_courtyard": "wind",   # bg_nohu_palace_courtyard
        "nohu_ch19_palace_dusk": "wind",   # bg_nohu_palace_dusk
        "nohu_ch21_villagers_lane": "cicada",   # bg_nohu_villagers_lane
        "nohu_ch21_senbon_veranda": "cicada",   # bg_nohu_senbon_veranda
        "nohu_ch22_ruin": "wind",   # bg_nohu_ruin
        "nohu_ch22_mountain_path": "wind",   # bg_nohu_mountain_path
        "nohu_ch23_sakura_riverbank": "wind",   # bg_nohu_sakura_riverbank
        "nohu_ch23_riverbed": "wind",   # cg_nohu_riverbed
        "nohu_ch23_senbon_veranda": "wind",   # bg_nohu_senbon_veranda｜⛔ 2026-11-08 秋景改风（原 cicada）
        "nohu_ch23_village": "wind",   # bg_nohu_village｜⛔ 2026-11-08 秋景改风（原 cicada）
        "nohu_ch24_ruin": "wind",   # bg_nohu_ruin
        "nohu_ch25_ruin": "wind",   # bg_nohu_ruin
        "nohu_ch25_palace": "wind",   # bg_nohu_palace
        "nohu_ch26_noh_stage": "crowd_festival",   # cg_nohu_noh_stage
        "nohu_ch26_riverbed": "wind",   # cg_nohu_riverbed
        "nohu_ch12_kasumi": "wind",   # bg_nohu_kasumi
        "nohu_ch13_senbon_veranda": "wind",   # bg_nohu_senbon_veranda｜⛔ 2026-11-08 秋景改风（原 cicada）
        "nohu_ch13_road_end": "wind",   # bg_nohu_road_end
        "nohu_ch13_village_night": "night_insects",   # bg_nohu_village_night
        "nohu_ch14_villagers_paddy": "cicada",   # bg_nohu_villagers_paddy
        "nohu_ch15_village": "wind",   # bg_nohu_village｜⛔ 2026-11-08 秋景改风（原 cicada）
        "nohu_ch15_senbon": "wind",   # bg_nohu_senbon｜⛔ 2026-11-08 秋景改风（原 cicada）
        "nohu_ch16_villagers_lane": "cicada",   # bg_nohu_villagers_lane
        "nohu_ch16_backyard": "cicada",   # bg_nohu_backyard
        "nohu_ch16_kouyou_road": "wind",   # bg_nohu_kouyou_road
        "nohu_ch16_south_ruin_mansion": "wind",   # bg_nohu_south_ruin_mansion
        "nohu_ch17_attic": "night_insects",   # bg_nohu_attic
        "nohu_ch17_village": "wind",   # bg_nohu_village｜⛔ 2026-11-08 秋景改风（原 cicada）
        "nohu_ch18_river": "wind",   # bg_nohu_river
        "nohu_ch18_dorm_exterior": "night_insects",   # bg_nohu_dorm_exterior
        "nohu_ch0001_mountain_path": "wind",   # bg_nohu_mountain_path
        "nohu_ch04_backyard": "cicada",   # bg_nohu_backyard
        "nohu_ch04_heron_pond": "wind",   # bg_nohu_heron_pond
        "nohu_ch04_mountain_path": "wind",   # bg_nohu_mountain_path
        "nohu_ch05_villagers_paddy": "cicada",   # bg_nohu_villagers_paddy
        "nohu_ch06_villagers_lane": "cicada",   # bg_nohu_villagers_lane
        "nohu_ch07_attic": "night_insects",   # bg_nohu_attic
        "nohu_ch08_villagers_lane": "cicada",   # bg_nohu_villagers_lane
        "nohu_ch11_senbon_veranda": "cicada",   # bg_nohu_senbon_veranda
        "nohu_ch02_senbon_veranda": "cicada",   # bg_nohu_senbon_veranda
        "nohu_ch02_heron_pond": "wind",   # bg_nohu_heron_pond
        "nohu_ch03_village": "cicada",   # bg_nohu_village
        "nohu_ch03_river": "wind",   # bg_nohu_river
        "nohu_ch09_senbon": "cicada",   # bg_nohu_senbon
        "nohu_ch16_gate_wrongroom": "indoor_air",   # bg_nohu_gate_wrongroom 室内
        "nohu_end": "stream",   # 终局河床（水岸语境「让我到河里吧」+原文「河水潺潺流动」→ 连续水流比 wind 贴）
        "nohu_ch03_knife": "wind",   # 按实际背景 bg_nohu_ruin 补
        "nohu_ch10_dusk_red": "night_insects",   # 按实际背景 bg_nohu_village_night 补
        "nohu_ch10_mercator": "wind",   # 按实际背景 bg_nohu_heron_pond_dusk 补
        "nohu_ch10_report": "indoor_air",   # 按实际背景 bg_nohu_ruin_lab 补
        "nohu_ch10_rope": "wind",   # 按实际背景 bg_nohu_heron_pond 补
        "nohu_ch0001_senbon_room": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch03_ruin_kitchen": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch03_ruin_lab": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch04_otsukuni_workshop": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch06_senbon_room": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch07_naiden_cg": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch07_palace_naiden": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch08_senbon_room": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch09_mask_corridor": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch09_palace_corridor": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch09_senbon_room": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch12_palace_corridor": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch12_palace_naiden": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch13_senbon_room": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch15_ruin_kitchen": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch15_ruin_lab": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch16_palace_corridor": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch17_senbon_room": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch19_senbon_room": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch20_senbon_room": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch21_senbon_room": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch22_ruin_kitchen": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch22_ruin_lab": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch25_palace_corridor": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch26_palace_corridor": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch26_palace_naiden": "indoor_air",   # 真室内：极轻空气层（C17 无可辨识事件）
        "nohu_ch07_gate_crest": "crowd_festival",   # 户外漏配补全
        "nohu_ch07_villagers_gather": "crowd_festival",   # 户外漏配补全
        "nohu_ch15_villagers_gather": "crowd_festival",   # 户外漏配补全
        "nohu_ch18_gate_crest": "night_insects",   # 户外漏配补全
        "nohu_ch25_gate_crest": "wind",   # 户外漏配补全
        "nohu_ch03_ruin": "wind",   # 自动补全：按 passage 语义推断空间
        "nohu_ch07_storehouse": "night_insects",   # 自动补全：按 passage 语义推断空间
        "nohu_ch08_storehouse": "night_insects",   # 自动补全：按 passage 语义推断空间
        "nohu_ch10_palace_clock": "wind",   # 自动补全：按 passage 语义推断空间
        "nohu_ch14_storehouse": "night_insects",   # 自动补全：按 passage 语义推断空间
        "nohu_ch15_ruin_clean": "wind",   # 自动补全：按 passage 语义推断空间
        "nohu_ch18_dorm_mirror_crest": "night_insects",   # 自动补全：按 passage 语义推断空间
        "nohu_ch19_palace": "wind",   # 自动补全：按 passage 语义推断空间
        "nohu_ch24_storehouse": "night_insects",   # 自动补全：按 passage 语义推断空间
        "nohu_palace": "wind",   # 自动补全：按 passage 语义推断空间
        "nohu_ch24_kouyou_road": "wind",   # bg_nohu_kouyou_road
        "nohu_ch0001_courtyard_view": "cicada",   # cg_nohu_courtyard_view
        "nohu_ch0001_senbon_veranda": "cicada",   # bg_nohu_senbon_veranda
        "nohu_ch02_senbon": "cicada",   # bg_nohu_senbon
        "nohu_ch02_villagers_paddy": "cicada",   # bg_nohu_villagers_paddy
        "nohu_ch02_villagers_lane": "cicada",   # bg_nohu_villagers_lane
        "nohu_ch02_village_in": "cicada",   # bg_nohu_village_in
        "nohu_ch03_villagers_paddy": "cicada",   # bg_nohu_villagers_paddy
        "nohu_ch03_sakura_riverbank": "wind",   # bg_nohu_sakura_riverbank
        "nohu_ch03_villagers_lane": "cicada",   # bg_nohu_villagers_lane
        "nohu_ch03_village_in": "cicada",   # bg_nohu_village_in
        "nohu_ch04_senbon": "cicada",   # bg_nohu_senbon
        "nohu_ch04_palace_stairs": "wind",   # bg_nohu_palace_stairs
        "nohu_ch04_palace_courtyard": "wind",   # bg_nohu_palace_courtyard
        "nohu_ch04_backyard_night": "night_insects",   # bg_nohu_backyard_night
        "nohu_ch05_sakura_riverbank": "wind",   # bg_nohu_sakura_riverbank
        "nohu_ch05_village_night": "night_insects",   # bg_nohu_village_night
        "nohu_ch06_senbon": "cicada",   # bg_nohu_senbon
        "nohu_ch07_kamiyashiro_stage": "crowd_festival",   # bg_nohu_kamiyashiro_stage
        "nohu_ch07_noh_stage": "crowd_festival",   # cg_nohu_noh_stage
        "nohu_ch07_backyard_night": "night_insects",   # bg_nohu_backyard_night
        "nohu_ch07_old_well": "water_well",   # bg_nohu_old_well
        "nohu_ch07_village_in": "cicada",   # bg_nohu_village_in
        "nohu_ch08_senbon_veranda": "cicada",   # bg_nohu_senbon_veranda
        "nohu_ch08_heron_pond_dawn": "wind",   # bg_nohu_heron_pond_dawn
        "nohu_ch08_village_night": "night_insects",   # bg_nohu_village_night
        "nohu_ch09_senbon_gate_rain": "rain",   # bg_nohu_senbon_gate_rain
        "nohu_ch09_senbon_courtyard_rain": "rain",   # bg_nohu_senbon_courtyard_rain
        "nohu_ch09_rain_funeral": "rain",   # cg_nohu_rain_funeral
        "nohu_ch09_senbon_veranda_rain": "rain",   # bg_nohu_senbon_veranda_rain
        "nohu_ch09_senbon_rain": "rain",   # bg_nohu_senbon_rain
        "nohu_ch09_senbon_veranda": "cicada",   # bg_nohu_senbon_veranda
        "nohu_ch09_attic": "night_insects",   # bg_nohu_attic
        "nohu_ch09_mountain_path": "wind",   # bg_nohu_mountain_path
        "nohu_ch09_ruin_snow": "wind",   # bg_nohu_ruin_snow
        "nohu_ch09_rock_garden": "wind",   # bg_nohu_rock_garden
        "nohu_ch10_kasumi": "wind",   # bg_nohu_kasumi
        "nohu_ch10_senbon_veranda": "wind",   # bg_nohu_senbon_veranda｜⛔ 2026-11-08 秋景改风（原 cicada）
        "nohu_ch10_villagers_lane": "wind",   # bg_nohu_villagers_lane｜⛔ 2026-11-08 秋景改风（原 cicada）
        "nohu_ch10_river": "wind",   # bg_nohu_river
        "nohu_ch10_heron_pond_rain": "rain",   # bg_nohu_heron_pond_rain
        "nohu_ch10_heron_pond_dusk": "wind",   # bg_nohu_heron_pond_dusk
        "nohu_ch11_beyond_fence": "cicada",   # cg_nohu_beyond_fence
        "nohu_ch12_mountain_path": "wind",   # bg_nohu_mountain_path
        "nohu_ch12_underfloor_stream": "water_well",   # cg_nohu_underfloor_stream
        "nohu_ch12_palace": "wind",   # bg_nohu_palace
        "nohu_ch13_village": "wind",   # bg_nohu_village｜⛔ 2026-11-08 秋景改风（原 cicada）
        "nohu_ch13_villagers_paddy": "wind",   # bg_nohu_villagers_paddy｜⛔ 2026-11-08 秋景改风（原 cicada）
        "nohu_ch14_riverbed": "wind",   # cg_nohu_riverbed
        "nohu_ch14_river": "wind",   # bg_nohu_river
        "nohu_ch14_village_night": "night_insects",   # bg_nohu_village_night
        "nohu_ch14_villagers_lane": "cicada",   # bg_nohu_villagers_lane
        "nohu_ch14_backyard_night": "night_insects",   # bg_nohu_backyard_night
        "nohu_ch14_backyard_cg": "night_insects",   # cg_nohu_backyard_cg
        "nohu_ch14_village_night_cg": "night_insects",   # cg_nohu_village_night_cg
        "nohu_ch15_road_end": "wind",   # bg_nohu_road_end
        "nohu_ch15_river": "wind",   # bg_nohu_river
        "nohu_ch15_ruin_exterior": "wind",   # cg_nohu_ruin_exterior
        "nohu_ch15_jar_well": "water_well",   # cg_nohu_jar_well
        "nohu_ch15_ruin_well": "water_well",   # bg_nohu_ruin_well
        "nohu_ch16_river_dusk": "wind",   # bg_nohu_river_dusk
        "nohu_ch16_south_ruin_mansion_dusk": "wind",   # bg_nohu_south_ruin_mansion_dusk
        "nohu_ch16_senbon": "cicada",   # bg_nohu_senbon
        "nohu_ch17_senbon_veranda": "wind",   # bg_nohu_senbon_veranda｜⛔ 2026-11-08 秋景改风（原 cicada）
        "nohu_ch17_river": "wind",   # bg_nohu_river
        "nohu_ch17_burial_well": "water_well",   # cg_nohu_burial_well
        "nohu_ch18_villagers_lane": "wind",   # bg_nohu_villagers_lane｜⛔ 2026-11-08 秋景改风（原 cicada）
        "nohu_ch19_village": "cicada",   # bg_nohu_village
        "nohu_ch20_senbon": "cicada",   # bg_nohu_senbon
        "nohu_ch20_villagers_lane": "cicada",   # bg_nohu_villagers_lane
        "nohu_ch20_river": "wind",   # bg_nohu_river
        "nohu_ch20_village_in": "cicada",   # bg_nohu_village_in
        "nohu_ch21_attic": "night_insects",   # bg_nohu_attic
        "nohu_ch24_maple_road": "wind",   # cg_nohu_maple_road
        "nohu_ch24_senbon_rain": "rain",   # bg_nohu_senbon_rain
        "nohu_ch24_attic": "night_insects",   # bg_nohu_attic
        "nohu_ch24_shaft": "water_well",   # cg_nohu_shaft
        "nohu_ch24_well_bottom": "water_well",   # bg_nohu_well_bottom
        "nohu_ch24_tunnel": "water_well",   # cg_nohu_tunnel
        "nohu_ch24_well_woman": "water_well",   # cg_nohu_well_woman
        "nohu_ch25_riverbed": "wind",   # cg_nohu_riverbed
        "nohu_ch25_river": "wind",   # bg_nohu_river
        "nohu_ch25_jar_well": "water_well",   # cg_nohu_jar_well
        "nohu_ch26_palace": "wind",   # bg_nohu_palace
        "nohu_ch26_palace_fire": "fireplace",   # cg_nohu_palace_fire
        "nohu_ch26_river": "wind",   # bg_nohu_river
        "nohu_ch26_palace_dusk": "wind",   # bg_nohu_palace_dusk
        "nohu_ch26_river_rain": "rain",   # bg_nohu_river_rain
        "nohu_ch26_jar_well": "water_well",   # cg_nohu_jar_well
        "nohu_ch26_riverbed_end": "wind",   # cg_nohu_riverbed_end
        # ============================================================================
        # 《鸦》DLC 环境音层（2026-10-25）
        # ----------------------------------------------------------------------------
        # 策略（play_bg 内「停旧启新」）：进段即比对目标值，不同则先停旧的再启新的。
        # ⚠️ 键一旦出现就代表「本段声明了环境音」；要表达「本段无环境音」须显式写 None，
        #    整条删除会让 play_bg 退回「表外」语义（⛔ 别删键）。
        # ============================================================================
        # ---- 夏末蝉鸣：村落日常段 ----
        "nohu_village":            "cicada",
        "nohu_ch10_basket":        "wind",      # ⛔ 2026-11-08 秋景改风（原 cicada）
        # ---- 夜虫：夜间段 ----
        # ---- 祭典人声远景 ----
        # ---- 风：户外/山路/林中 ----
        "nohu_ch02_palace_far":    "wind",
        "nohu_ch23_river":         "wind",
        # ---- 雨 ----
        # ---- 井底滴水 ----
        "nohu_well":               "water_well",
        # ---- 极轻心跳（对质/威胁段；⛔ 掐杀段不叠，见下方 ch23_strangle）----
        # 🔴 ch23 掐杀段：⛔ 不叠心跳。心跳会把「死亡」变成可计时的紧张游戏，
        #   且本段 BGM 已为 None（见 MUSIC 表），此处须显式 None 声明「本段无环境音」。
        "nohu_ch23_strangle":      None,

        # ---- 户外/湖畔场景叠风 ----
        "ch2_twins":      "wind",
        "ch2_lake_invite": "wind",
        "ch2_lake_boat":  "wind",
        "ch2_lake_shore": "wind",
        "ch2_d5_evening": "wind",

        # ---- search_agency 现为「回看昨日·事务所」（2026-10-11 m02843 甲方案）----
        #   原为 2026-10-07「26b」雨夜段 ⇒ "rain"；改回原作场面后**无雨** ⇒ 显式 None
        #   （⛔ 键不可整条删除：play_bg 靠它声明本段无环境音，见本文件 :544-550「停旧启新」）。
        #   ⚠️ 连带：AMBIENCE["rain"]＝ambience_rain.mp3 从此零消费者（留档，⛔ 文件不删）。
        "search_agency":  None,

        # ---- 对质高压段叠心跳 ----
        "node_n1":            "heartbeat",
        "node_n2":            "heartbeat",
        "ch3_dual_memory":         "heartbeat",
        "ch3_dual_memory_play":    "heartbeat",   # 子序列（双记忆播放段），继承父 label 心跳
        "ch3_ultimate_confront": "heartbeat",
        "ch2_makkato_talk":   "heartbeat",

        # ---- 密室庄叠脚步 / 壁炉 ----
        "ch3_secret_manor":           "footsteps",       # 初入主厅（脚步声引入）
        "ch3_secret_manor_investigate": "footsteps",     # 二楼和室探索
        "ch3_secret_manor_debate":    "fireplace",       # 室内对峙（烛火噼啪·Mixkit #1329）
        "ch3_secret_manor_queen":     "fireplace",       # 麦卡托讲《没有答案的绘本》（壁炉边讲述）
        "ch3_secret_manor_cellar":    "footsteps",       # 地窖石阶（脚步回声）

        # ---- 2026-09-15 环境音扩面（按日 · 场景内容明确支撑者才映射）----
        # d1：赴馆车程 / 地狱之门（塔内箭眼漏风）/ 会客室冬夜 / 户外大门 / 尸块现场
        "ch1_arrive":                 "wind",            # 第一章·赴馆车程（十二月苍鸦城郊外）
        "d1s03_gate":                 "wind",            # 地狱之门初勘（无窗圆塔·箭眼漏风）
        "d1s04_salon":                "fireplace",       # 会客室等候/菅彦委托（冬夜室内·壁炉）
        "search_gate":                "wind",            # 地狱之门搜查（户外大门）
        "ch1_ito":                    "heartbeat",       # 伊都房间·头颅现场（命案节点）
        # d2：晚宴 / 户外门搜查 / 两间房间搜查 / 肖像画廊
        "d2_dinner":                  "fireplace",       # 第二章·晚宴（长桌夜话）
        "d2_gate_search":             "wind",            # 大门搜查（户外）
        "search_arima":               "footsteps",       # 有马房间搜查
        "search_ito":                 "footsteps",       # 伊都房间搜查
        "d2_portraits":               "footsteps",       # 肖像画廊（回廊脚步）
        # d3：仓库探索 / 畝傍案现场
        "d3_storage":                 "footsteps",       # 第三章·仓库（杂物间探索）
        "d3_amine_case":              "heartbeat",       # 畝傍命案现场（命案节点）
        # d5/d6：户外迎接 / 黎明
        "ch2_d5_arrive":              "wind",            # 麦卡托抵达（户外迎接）
        "ch2_d6_dawn":                "wind",            # 第六章黎明（清晨寒气）
        # d7：约会 / 归途车程 / 麦卡托之死 / 九章真相揭示
        "d7_date":                    "wind",            # 第七章·木更津约会（户外）
        "ch2_d7_return":              "wind",            # 返程车程（户外）
        "ch2_makkato_dead":           "heartbeat",       # 麦卡托死亡（命案节点）
        "ch3_truth_reveal":           "heartbeat",       # 九章真相揭示（揭示段）
        # epilogue：双记忆链 / L5 收束链补连续（修幽灵 stop——此前这三段 play_bg
        #   因无表项会把父段心跳层静默停掉，链内断裂）
        "ch3_dual_memory_scene_3_dark": "heartbeat",     # 双记忆·暗色子段（链内延续）
        "ch3_final_scene":            "heartbeat",       # L5 终幕·闭幕链（R13 锚点段）
        "theater_l1":                 "wind",            # 剧场·第一幕（F.4 规格：无 BGM，只留环境音）
        "theater_l2":                 "wind",            # 剧场·第二幕（无 BGM，只留环境音）
        "theater_l3":                 "wind",            # 剧场·第三幕（无 BGM，只留环境音）
        "theater_l4":                 "wind",            # 剧场·第四幕（无 BGM，只留环境音）
        "theater_l5":                 "wind",            # 剧场·第五幕（无 BGM，只留环境音）
        # ---- N3 反对后·独自走暗道去对质（2026-11-07 真机连拍补）----
        #   取证：tools/_n3seq_run_go_fixhall_20261107（260 帧全链路）。
        #   此前本段在 AMBIENCE_CALLS 里没有条目 ⇒ 进段「停旧启新」时目标为 None，
        #   全程只剩 SFX 表那一记单声心音（实测 t=3.0 一次，暗道两分钟再无心跳）。
        #   白描写的是「独自走暗道去对质的紧张感」，声量上却只有一记开场重音 ⇒ 补循环层。
        #   ⛔ 下一段 ch10_l4_start 不在本表 ⇒ 进段自动停，无需手写 fade。
        #   ⛔ 单响那一记保留（SFX 表）：开场一记重音 ＋ 全程极轻底噪，有层次。
        "n3_oppose_continue":         "heartbeat",       # N3 反对后·暗道对质（连续紧张感）
    }

    # 环境音层当前播放的 channel（避免重复播放）
    _ambience_current = {}

    def play_ambience(name, volume=0.3):
        """播放环境音层；文件缺失静默跳过；同名不重复播。"""
        if name is None:
            return
        f = AMBIENCE.get(name)
        if not f:
            return
        p = "audio/sfx/" + f
        if not renpy.loadable(p):
            return
        if _ambience_current.get("name") == name:
            return
        _ambience_current["name"] = name
        _ambience_current["vol"] = volume
        # mixer 兜底：老 persistent 无 "ambience" 音量键时补 1.0（否则静默 0 音量）
        try:
            _ensure_ambience_mixer()
        except Exception:
            pass
        # [2026-09-14 音频系统 v1.0] volume= → relative_volume=（8.5.3 play 无 volume 参数，旧写法文件就位即 TypeError）
        # [2026-10-25 音量系数表] 环境层 5 条响度原为 -54.1 ~ -20.5 LUFS ⇒ 在基准 volume 之上乘系数
        renpy.music.play(p, channel="ambience", loop=True, fadein=2.0,
                         relative_volume=volume * AUDIO_LEVEL.get(p, 1.0))
        # 听觉畸变兜底：换段重新播放后，通道音量仍按当前真相层系数（高层环境音抽离）
        try:
            set_channel_volume("ambience", amb_layer_coef(), delay=0.0)
        except Exception as e:                                  # noqa: BLE001
            renpy.log("[audio_map] 环境音通道音量兜底失败: %r" % (e,))
        # 空间听感（systems/audio_space.rpy v1.0）：按环境音名自动挂混响/低通/带通。
        # 与上面的音量抽离互补——音量管「多响」，滤波管「多远、多闷」。
        try:
            apply_ambience_space(name)
        except Exception as e:                                  # noqa: BLE001
            renpy.log("[audio_map] 空间听感施加失败 name=%r: %r" % (name, e))

    def stop_ambience(fade=2.0):
        """停止环境音层。"""
        renpy.music.stop(channel="ambience", fadeout=fade)
        _ambience_current.clear()
        # 空间听感一并复位：否则下一段若换到不带空间的环境音，会继承上一场的混响尾音
        try:
            clear_space(fade=min(fade, 1.5))
        except Exception as e:                                  # noqa: BLE001
            renpy.log("[audio_map] 空间听感复位失败: %r" % (e,))

    # ------------------------------------------------------------------
    # 听觉畸变（弟切草借鉴 · 2026-10-06）：环境床音随真相层抽离
    # ------------------------------------------------------------------
    # 与 layer_visual_distortion（视觉色罩）同构，只作用于 ambience 环境床通道，
    # 不碰 music/BGM（BGM 仍由 play_bg/set_mood 按段管）。
    #  ⚠️ 2026-10-25 订正：旧注释「Ren'Py 8 无实时低通/失真」**已实证为误**——
    #  引擎自 8.x 起内置 renpy.audio.filter（Cython，16 类滤波器），调用口
    #  renpy.music.set_audio_filter()。「声音变远、发闷」现由 systems/audio_space.rpy
    #  按层叠 Lowpass 真实现（本文件管音量抽离，两者互补、互不替代）。
    #  仍做不到的只剩「失真跳帧」：需素材或逐帧音量重排，尚未做。
    # 系数乘在通道总线（relative_volume=0.3 的播放基准不动）：
    #   L1 木更津演出   1.00  正常夜雨壁炉
    #   L2 麦卡托状况   0.66  冷、声音像隔着距离
    #   L3 木更津比拟   0.85  不安回来一点（红粉层的躁动）
    #   L4 香月绢代     0.55  叙述者显形，环境音开始退场
    #   L5 读者之位     0.28  几乎抽干，只剩一点（配合照片质感）
    #   L6 玩家收据     0.00  全静——世界被合上，只剩读稿的人
    LAYER_AMB_DUCK = {1: 1.00, 2: 0.66, 3: 0.85, 4: 0.55, 5: 0.28, 6: 0.00}

    def apply_layer_audio(n, fade=2.5):
        """过层门时调（唯一挂接点 flags.set_layer）：把环境床音抽到本层系数。
        L6 直接停掉环境层；其余只渐变通道音量，不换正在播的循环。"""
        try:
            n = int(n)
        except (TypeError, ValueError):
            return
        n = max(1, min(6, n))
        coef = LAYER_AMB_DUCK.get(n, 1.0)
        try:
            if coef <= 0.001:
                renpy.music.stop(channel="ambience", fadeout=fade)
                set_channel_volume("ambience", 0.0, delay=fade)
                clear_space(fade=fade)
            else:
                set_channel_volume("ambience", coef, delay=fade)
                # 「变远、发闷」那一半：音量之外再按层压低通（audio_space v1.0）
                refresh_ambience_filter(fade=min(fade, 1.5))
        except Exception as e:                                  # noqa: BLE001
            renpy.log("[audio_map] 过层环境音处理失败 layer=%r: %r" % (n, e))

    def amb_layer_coef():
        """当前整数层对应的环境音系数（供 play_ambience 换段后兜底，防通道音量被重置）。"""
        # 密室庄是 E6 之后的独立稿（§6.7），不受六层畸变约束，环境音恢复满档。
        if getattr(store, "manor_audio_free", False):
            return 1.0
        return LAYER_AMB_DUCK.get(int(getattr(store, "layer", 1) or 1), 1.0)

    def set_manor_audio_free(on):
        """密室庄入口调 True（恢复环境音、脱离六层抽离）；独立稿专用。"""
        store.manor_audio_free = bool(on)
        try:
            set_channel_volume("ambience", 1.0 if on else amb_layer_coef(), delay=2.0)
        except Exception:
            pass

    def reconcile_layer_audio():
        """读档后按当前层 / 密室庄状态对齐环境床音量。

        修一个边界 bug：apply_layer_audio 只在「真正升层」时调，读档回到低层后，
        高层抽干的通道音量不会自动回退（要等下次换段才被 play_ambience 兜底纠正）。
        after_load 调本函数；Ren'Py 读档已恢复存档时的通道播放状态，这里只校音量。
        """
        try:
            if getattr(store, "manor_audio_free", False):
                set_channel_volume("ambience", 1.0, delay=1.0)
                return
            _n = int(getattr(store, "layer", 1) or 1)
            _coef = LAYER_AMB_DUCK.get(_n, 1.0)
            if _coef <= 0.001:
                renpy.music.stop(channel="ambience", fadeout=1.0)
                set_channel_volume("ambience", 0.0, delay=1.0)
            else:
                set_channel_volume("ambience", _coef, delay=1.0)
        except Exception:
            pass

    def play_bgm_and_ambience(passage):
        """统一入口：同时触发 BGM + 环境音层 + 音效。"""
        play_bg(passage)
        play_ambience(AMBIENCE_CALLS.get(passage))
        sfx_name = SFX_CALLS.get(passage)
        if sfx_name:
            play_sfx(sfx_name)

    # ------------------------------------------------------------------
    # UI 音效（v10 · 2026-09-12 定义；2026-09-16 接线完毕）
    # 使用 "ui" channel（独立于 music/ambience/sound），音量 0.6
    # 文件缺失时静默跳过（loadable 探测）—— 4/4 文件已就位（2026-09-14 下载）
    #
    # 已接线（screens.rpy navigation screen · 12 个按钮）：
    #   · click → 主菜单/游戏内菜单按钮点击（action Compound 首项）
    #   · hover → 悬停（on "hovered" action Function(play_ui_sfx, "hover")）
    #
    # 未接线（文件就位，需 script label 埋点）：
    #   · chapter_start → 建议在 play_bg 或剧本 prologue/ch01_start/ch02_start/ch03_start 处调用
    #   · ending_reveal → 建议在结局 label 处调用（accept_ending / e4_close / n1_wrong 等）
    # ------------------------------------------------------------------
    UI_SFX = {
        "click":           "sfx_click.wav",           # 按钮点击（已接线）
        "hover":           "sfx_hover.wav",           # 菜单移动（已接线）
        "chapter_start":   "sfx_chapter_start.wav",   # 章节开始提示（待 script 埋点）
        "ending_reveal":   "sfx_ending_reveal.wav",   # 结局揭示（待 script 埋点）
        # --- 调查阶段体验升级（2026-09-20 打磨3：物证交互三档音效）---
        "evidence_hit":    "sfx_lock.wav",            # 物证使用成功：低沉机械确认（金属轻合）
        "evidence_miss":   "sfx_click.wav",           # 物证用在无效处：极轻闷响（低音量，几乎无感）
        "evidence_combine":"sfx_musicbox_short.mp3",  # 现场组合成功：极短八音盒（灵光一现，克制）
        "investigate_done":"sfx_bell_small.ogg",      # 勘验完成收束：一声闷钟
    }

    def play_ui_sfx(name, volume=0.6):
        """播放 UI 音效；文件缺失静默跳过。"""
        f = UI_SFX.get(name)
        if not f:
            return
        p = "audio/sfx/" + f
        if not renpy.loadable(p):
            return
        # [2026-09-14 音频系统 v1.0] volume= → relative_volume=（同 play_ambience 修复）
        renpy.sound.play(p, channel="ui", relative_volume=volume)


# ==============================================================================
# 预留 BGM 映射参考（2026-09-12 · v10 扩库）
# ==============================================================================
# 磁盘上有 433 张 bg + 21 张 cg，剧本目前只用了 16 种 bg + 16 种 cg。
# 下面按图片主题分类预留 BGM 建议，供剧本扩写（第 3-6 章）时参考。
# 注意：这些 label 在剧本里还不存在，不会触发；等剧本扩写后按需添加到 MUSIC 表。
# ==============================================================================

# ---- bg 图片主题分类 → 推荐 BGM（按文件名前缀）----
# room_* (33 张)           → bgm_hub_ambient.mp3      室内环境通用
# hall_* (16 张)           → bgm_hall_gothic.mp3      大厅/门厅
# courtyard_* (14 张)      → bgm_lake.mp3             庭院/户外
# servant_* (14 张)        → bgm_hub_ambient.mp3      仆人房间
# spire_* (13 张)          → bgm_dark_abyss.mp3       尖塔/幽深
# exterior_* (12 张)       → bgm_lake.mp3             外部场景
# chapel_* (11 张)         → bgm_church.mp3           教堂/礼拜堂
# lake_* (11 张)           → bgm_lake.mp3             湖畔
# corridor2f_* (9 张)      → bgm_hub_ambient.mp3      二楼走廊
# dining_* (9 张)          → bgm_hub_ambient.mp3      餐厅
# carriage_* (8 张)        → bgm_hall_gothic.mp3      马车/车厢
# greenhouse_* (8 张)      → bgm_lake.mp3             温室
# dungeon_* (7 张)         → bgm_dark_abyss.mp3       地牢
# valley_* (7 张)          → bgm_lake.mp3             山谷
# cistern_* (6 张)         → bgm_dark_abyss.mp3       蓄水池
# grand_* (6 张)           → bgm_hall_gothic.mp3      大礼堂
# hell_* (6 张)            → bgm_dark_abyss.mp3       地狱意象
# portrait_* (6 张)        → bgm_hub_ambient.mp3      画像室
# birch_* (5 张)           → bgm_lake.mp3             白桦林
# crypt_* (5 张)           → bgm_dark_abyss.mp3       墓穴
# dressing_* (5 张)        → bgm_hub_ambient.mp3      更衣室
# fountain_* (5 张)        → bgm_lake.mp3             喷泉
# gate_* (5 张)            → bgm_hub_ambient.mp3      大门
# ossuary_* (5 张)         → bgm_dark_abyss.mp3       停尸房
# police_* (5 张)          → bgm_hub_ambient.mp3      警局/警察
# salon_* (5 张)           → bgm_hub_ambient.mp3      沙龙/客厅
# spiral_* (5 张)          → bgm_dark_abyss.mp3       螺旋楼梯
# stairs_* (5 张)          → bgm_hub_ambient.mp3      楼梯
# train_* (5 张)           → bgm_hub_ambient.mp3      火车
# underground_* (5 张)     → bgm_dark_abyss.mp3       地下空间

# ---- cg 图片（21 张 silhouette_* 剪影系列）→ 推荐 BGM ----
# 全部 silhouette_* 系列 → bgm_reveal.mp3 或 bgm_illusion.mp3（神秘/幻影氛围）
# 具体场景细分：
#   silhouette_avenue_*       → bgm_reveal.mp3        街道
#   silhouette_boat_*         → bgm_lake.mp3          船/湖上
#   silhouette_cell_*         → bgm_dark_abyss.mp3    牢房
#   silhouette_chapel_*       → bgm_church.mp3        教堂
#   silhouette_coffin_*       → bgm_dark_abyss.mp3    棺材
#   silhouette_corridor_*     → bgm_hub_ambient.mp3   走廊
#   silhouette_cradle_*       → bgm_illusion.mp3      摇篮
#   silhouette_funeral_*      → bgm_dark_abyss.mp3    葬礼
#   silhouette_gallery_*      → bgm_hub_ambient.mp3   画廊
#   silhouette_harbin_*       → bgm_reveal.mp3        哈尔滨/街道
#   silhouette_inverted_*     → bgm_illusion.mp3      倒转空间
#   silhouette_koma_*         → bgm_illusion.mp3      鬼哭
#   silhouette_pavilion_*     → bgm_lake.mp3          亭子
#   silhouette_piano_*        → bgm_suspense_piano.mp3 钢琴
#   silhouette_pond_*         → bgm_lake.mp3          池塘
#   silhouette_pond_shore_*   → bgm_lake.mp3          湖畔
#   silhouette_redhall_*      → bgm_hall_gothic.mp3   红厅
#   silhouette_spiral_*       → bgm_dark_abyss.mp3    螺旋
#   silhouette_spire_*        → bgm_dark_abyss.mp3    尖塔
#   silhouette_threads_*      → bgm_illusion.mp3      线/命运
#   silhouette_twins_*        → bgm_twins_creepy.mp3  双胞胎

# ---- 剧本扩写时的添加示例 ----
# 当剧本新增 label d3_amine_case 时，在 MUSIC 表添加：
#   "d3_amine_case": "bgm_dark_abyss.mp3",  # 安明案件（暗黑悬疑）
# 当剧本新增 label d3_start 时，添加：
#   "d3_start": "bgm_hall_gothic.mp3",  # 第 3 日开场（大厅氛围）
# ==============================================================================


# ------------------------------------------------------------------
# P0-B 声音错位（2026-09-20 · 纸嫁衣设计融合）
#   与P0-1声音缺席（抽声）形成双轨：缺席=把声音抽掉，错位=把声音放错。
#   目标是"玩家不确定是否真的听到了"，不是惊吓反射。
#   复用现有SFX库存（whisper/musicbox/heartbeat/clock/wind），0新资产。
# ------------------------------------------------------------------
init python:
    DISSONANCE_LAYERS = {
        "whisper":   "sfx_whisper.mp3",           # Mixkit #302 男性低语
        "musicbox":  "sfx_musicbox_lullaby.mp3",  # Mixkit #697 八音盒（预留库存）
        "heartbeat": "ambience_heartbeat.wav",     # 极轻心跳
        "clock":     "sfx_clock_tick.mp3",         # 钟表
        "wind":      "ambience_wind.wav",          # 风
    }

    _sound_dissonance_state = {"active": False, "layer": None}

    def sound_dissonance(layer="whisper", volume=0.12, fade=3.0):
        """声音错位：在正常BGM/环境音之下，混入一个"不该出现"的极低声层。
        参数：
          layer   —— 错位声层类型（查DISSONANCE_LAYERS表）
          volume  —— 相对音量，默认0.12（极轻，似有若无）
          fade    —— 淡入时长（秒），默认3.0（缓慢渗入）
        纪律：音量≤0.15，淡入≥2.0s；目标是"不确定是否听到了"，不是惊吓。
        """
        if _sound_dissonance_state["active"]:
            stop_dissonance(fade=0.5)
        track = DISSONANCE_LAYERS.get(layer)
        if not track:
            return
        p = "audio/sfx/" + track
        if not renpy.loadable(p):
            return
        _sound_dissonance_state["active"] = True
        _sound_dissonance_state["layer"] = layer
        renpy.music.play(p, channel="dissonance", loop=True, fadein=fade, relative_volume=volume)
        # 音效鉴赏（2026-11-07）：错位层也是真响过的音效 ⇒ 听过即解锁（如二周目温室的八音盒）。
        unlock_sfx_file(track)

    def stop_dissonance(fade=2.0):
        """停止声音错位层。"""
        if not _sound_dissonance_state["active"]:
            return
        renpy.music.stop(channel="dissonance", fadeout=fade)
        _sound_dissonance_state["active"] = False
        _sound_dissonance_state["layer"] = None
