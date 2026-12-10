# ============================================================
# I2V 真动态过场 · 接线层（2026-10-22 建立）
# ------------------------------------------------------------
# 用途：把 YYZA/game/movie/i2v/ 下的图生视频（I2V）分镜，按段落接入剧本过场。
#
# 素材链路：
#   源片  ：movie/i2v/*.mp4        HEVC 1280x720 24fps 5.06s/镜头（AI 生成，自带环境噪声音轨）
#   播放版：movie/i2v_vp9/*.webm   VP9 · 无音轨（转码脚本 tools/_i2v_to_vp9.py）
#     · 为什么转码：Ren'Py 8.5.3 自带解码器不覆盖 HEVC(hvc1)，而 movie/ 其余 42 个过场全为 VP9。
#     · 为什么去音轨：现有过场 webm 音轨实测 mean=-91dB（＝静音）；i2v 源片音轨
#       mean=-19~-32dB 是 AI 噪声，接上会出戏（宪法 C4 不出戏）。
#
# 接线方式（剧本侧一行）：
#     $ i2v_cutscene("<段落键>", "movie/<旧片>.webm")
#   · 本表该段 enabled=True 且镜头文件齐备 ⇒ 顺序播放 i2v 分镜（可点击跳过）
#   · 否则 ⇒ 回落旧片。⛔ 不做半截播放：任一镜头缺失即整段回落，避免演出被截断。
#   · 🔴 BGM 延续（2026-10-22 主人裁定）：过场一律 `stop_music=False` ⇒ 章节 BGM 不停，
#     过场与前后文听觉连贯。可行前提＝i2v 播放版**无音轨**（见上），⛔ 不会与 BGM 叠音。
#     5 个调用点上方均有章节 BGM（ch1_arrive／ch1_ito／ch3_world_break／search_ossuary），
#     ⛔ 无一处是「刻意静默断裂」设计 ⇒ 延续符合原设计意图。
#
# 后续新镜头生成后：只改本表（补 clips ＋ enabled 置 True），⛔ 不必动剧本。
# 镜头进度表：YYZA/game/movie/i2v/i2v_progress.md
# ============================================================

init python:

    I2V_BASE = "movie/i2v_vp9/"

    I2V_CUTSCENES = {

        # P0 · 赴馆车程（旧片 d1_arrival_road.webm 15.63s ⇒ i2v 4 镜头 20.24s）
        "d1_arrival_road": {
            "enabled": True,
            "clips": [
                "d1_arrival_road_shot1",      # 01
                "02_d1_arrival_road_shot2",   # 02
                "03_d1_arrival_road_shot3",   # 03
                "04_d1_arrival_road_shot4",   # 04
            ],
        },

        # P0 · 苍鸦城初见（旧片 13.42s ⇒ i2v 3 镜头 15.18s）
        "d1_arrival_castle": {
            "enabled": True,
            "clips": [
                "05_d1_arrival_castle_shot1",
                "06_d1_arrival_castle_shot2",
                "07_d1_arrival_castle_shot3",
            ],
        },

        # P0 · 世界崩坏（旧片 13.01s ⇒ i2v 2 镜头 10.12s；进度表只规划 2 个镜头）
        "manor_world_break": {
            "enabled": True,
            "clips": [
                "08_manor_world_break_shot1",
                "09_manor_world_break_shot2",
            ],
        },

        # P0 · 置棺室接近（旧片 19.13s ⇒ i2v 4 镜头 20.24s）
        "d4_ossuary_approach": {
            "enabled": True,
            "clips": [
                "10_d4_ossuary_approach_shot1",
                "11_d4_ossuary_approach_shot2",
                "12_d4_ossuary_approach_shot3",
                "13_d4_ossuary_approach_shot4",
            ],
        },

        # P1 · 伊都无头尸现场（旧片 15.01s ⇒ i2v 3 镜头 15.18s）
        # 2026-11-06：15-16 号已生成转码，3 镜头齐备，启用。
        "d1_ito_crimescene": {
            "enabled": True,
            "clips": [
                "14_d1_ito_crimescene_shot1",
                "15_d1_ito_crimescene_shot2",
                "16_d1_ito_crimescene_shot3",
            ],
        },

        # P1 · 礼拜堂管风琴（旧片 d3_amine_organ.webm 约13s ⇒ i2v 3 镜头 14.37s）
        # 2026-11-06：17-19 号全部生成转码完成，启用。
        # 2026-12-03：19 号首版视频继承了源图水印（仅开场约 0.4s 可见），已裁去前 0.75s
        #   重转 VP9（5.04s ⇒ 4.29s，段合计 15.18s ⇒ 14.37s）；原片留 i2v/_orig_wm/。
        #   待额度恢复后用已去水印的关键帧重制 19 号，恢复满 5.04s。
        "d3_amine_organ": {
            "enabled": True,
            "clips": [
                "17_d3_amine_organ_shot1",
                "18_d3_amine_organ_shot2",
                "19_d3_amine_organ_shot3",
            ],
        },

        # P1 · 湖心雾霭（旧片 d5_lake_mist.webm 约20s ⇒ i2v 4 镜头 20.24s）
        # 2026-11-06：20-23 号全部生成转码完成，启用。
        "d5_lake_mist": {
            "enabled": True,
            "clips": [
                "20_d5_lake_mist_shot1",
                "21_d5_lake_mist_shot2",
                "22_d5_lake_mist_shot3",
                "23_d5_lake_mist_shot4",
            ],
        },

        # P1 · 序章侦探事务所（旧片 d0_detective_intro.webm 约10s ⇒ i2v 2 镜头 10.12s）
        # 2026-11-16：24-25 号生成转码完成，启用。
        # ⛔ 两镜头必须齐备才启用（只有 24 号会把过场从约10s砍到5s）。
        "d0_detective_intro": {
            "enabled": True,
            "clips": [
                "24_d0_detective_intro_shot1",
                "25_d0_detective_intro_shot2",
            ],
        },

        # P1 · 地狱之门初勘（旧片 d1b_hellgate_exploration.webm 约10s ⇒ i2v 2 镜头 10.12s）
        # 2026-11-16：26-27 号生成转码完成，启用。
        # 🔴 本段位于「大理石门开锁之前」：两镜头均只画通道与门扉外壁，
        #    门始终关闭、门内零泄露（门后无头尸/断头台属静态 CG cg_gate，⛔ 绝不入视频）。
        "d1b_hellgate_exploration": {
            "enabled": True,
            "clips": [
                "26_d1b_hellgate_exploration_shot1",
                "27_d1b_hellgate_exploration_shot2",
            ],
        },

        # P1 · N3 孤独收束「我谁的话都不信」（旧片 n3_nobody_ending.webm 2.96MB ⇒ i2v 3 镜头 15.18s）
        # 2026-11-16：31-33 号生成转码完成，启用。
        # 叙事：玩家独自离开空礼拜堂 → 走上雪夜石阶 → 庭院回望。
        # 🔴 32/33 含人物背影（原作关键帧自带），prompt 强压「人物如石像完全静止、
        #    不迈步不转身衣摆不摆」，仅保留飘雪＋门内烛光＋光带缓慢晃动。
        "n3_nobody_ending": {
            "enabled": True,
            "clips": [
                "31_n3_nobody_ending_shot1",
                "32_n3_nobody_ending_shot2",
                "33_n3_nobody_ending_shot3",
            ],
        },

        # P1 · E3 同意结局（旧片 n3_e3_agree_ending.webm 27.01s ⇒ 4 镜头 20.16s）
        # 2026-12-10：37 号（教堂外观·纯环境无人）生成并转码；34／36／38 为 11-16 既有镜。
        # 🔴 35 号（女仆擦拭十字架）＝动作画面，仍待主人裁定 ⇒ 暂不入 clips。
        #    2026-12-10 主人「按你建议做」⇒ 采 B：跳过 35，保持 4 镜 20.16s。
        #    （理由：动作镜石像化易发僵、关键帧需先去水印，收益不抵风险；日后要补随时插回。）
        "n3_e3_agree_ending": {
            "enabled": True,
            "clips": [
                "34_n3_e3_agree_ending_shot1",
                "36_n3_e3_agree_ending_shot3",
                "37_n3_e3_agree_ending_shot4",
                "38_n3_e3_agree_ending_shot5",
            ],
        },
        # ============================================================
        # 2026-12-03 · 39-83 段落「先接线、后启用」
        # ------------------------------------------------------------
        # 🔴 一律 enabled=False：视频尚未生成（额度墙）。启用后 i2v_cutscene 会先做
        #    renpy.loadable() 全量校验，✔ 任一片缺 ⇒ 整段回落旧片 ⇒ 现在接入零行为变化。
        # 启用条件（⛔ 缺一不可）：① 全部 clips 转码就位；② 逐条抽帧核验无水印；
        #    ③ 抽首尾帧目视确认「无人物动作、构图未变」。
        # 时长口径：每片 5.04s（19 号口径 4.29s）；p1-p4 每段 2 片 ≈ 10.08s，旧片 13s／17s
        #    ⇒ 启用后该段会变短，是否改为「合并成单段」见 i2v_progress.md §39-83 接线地图。
        # ============================================================

        # P2 · 岚山漫步（旧片 11.01s ⇒ i2v 3 镜头 15.12s）
        # 2026-12-10：39/40/41 三镜生成转码完成，抽帧核验无水印、画面无人物 ⇒ 启用。
        "d7_arashiyama_walk": {
            "enabled": True,
            "clips": [
                "39_d7_arashiyama_walk_shot1",
                "40_d7_arashiyama_walk_shot2",
                "41_d7_arashiyama_walk_shot3",
            ],
        },

        # P2 · 冬日出街（旧片 09.01s ⇒ i2v 2 镜头 10.08s）
        # 2026-12-10：42 生成转码；43 关键帧与 40 号 MD5 相同（源包即重复）⇒ 直接复用 40 的片子，省一次生成。
        "d7_church_walk": {
            "enabled": True,
            "clips": [
                "42_d7_church_walk_shot1",
                "43_d7_church_walk_shot2",
            ],
        },

        # P2 · 雪夜归途（旧片 11.01s ⇒ i2v 2 镜头 10.08s）
        "d8_snow_return": {
            "enabled": False,
            "clips": [
                "44_d8_snow_return_shot1",
                "45_d8_snow_return_shot2",
            ],
        },

        # P2 · L4 对峙（旧片 14.00s ⇒ i2v 2 镜头 10.08s）
        "d8_l4_confrontation": {
            "enabled": False,
            "clips": [
                "46_d8_l4_confrontation_shot1",
                "47_d8_l4_confrontation_shot2",
            ],
        },

        # P3 · 木更津离去（旧片 11.01s ⇒ i2v 3 镜头 15.12s）
        "d4_kisarazu_departure": {
            "enabled": False,
            "clips": [
                "48_d4_kisarazu_departure_shot1",
                "49_d4_kisarazu_departure_shot2",
                "50_d4_kisarazu_departure_shot3",
            ],
        },

        # P2 · 教会抵达（旧片 11.01s ⇒ i2v 2 镜头 10.08s）
        "d7_church_arrival": {
            "enabled": False,
            "clips": [
                "51_d7_church_arrival_shot1",
                "52_d7_church_arrival_shot2",
            ],
        },

        # P0 · L4 真相揭示（旧片 p1-p4 各 12-13.01s；i2v 每 part 2 镜头 10.08s）
        # 🔴 多 part 组（d8_l4 / d7_church 的 p1-p4；epilogue 的 p1-p3）＝**一次连续演出**：
        #    必须**整组同批启用**。单开某一 part 会让同一段过场里 i2v 与旧片交替，画面风格跳变。
        #    归并成单段（A 案）已评估：8 clips 总时长与 4×2 clips 完全相同（40.32s），
        #    且两次实现都是逐条 movie_cutscene，画面表现无差异 ⇒ 不合并，只守整组启用（2026-12-03）。
        "d8_l4_truth_reveal_p1": {
            "enabled": False,
            "clips": [
                "53_d8_l4_truth_reveal_p1_shot1",
                "54_d8_l4_truth_reveal_p1_shot2",
            ],
        },
        "d8_l4_truth_reveal_p2": {
            "enabled": False,
            "clips": [
                "55_d8_l4_truth_reveal_p2_shot1",
                "56_d8_l4_truth_reveal_p2_shot2",
            ],
        },
        "d8_l4_truth_reveal_p3": {
            "enabled": False,
            "clips": [
                "57_d8_l4_truth_reveal_p3_shot1",
                "58_d8_l4_truth_reveal_p3_shot2",
            ],
        },
        "d8_l4_truth_reveal_p4": {
            "enabled": False,
            "clips": [
                "59_d8_l4_truth_reveal_p4_shot1",
                "60_d8_l4_truth_reveal_p4_shot2",
            ],
        },

        # P1 · 教会真相揭示（旧片 p1-p4 各 13.01s；i2v 每 part 2 镜头 10.08s）
        "d7_church_truth_reveal_p1": {
            "enabled": False,
            "clips": [
                "61_d7_church_truth_reveal_p1_shot1",
                "62_d7_church_truth_reveal_p1_shot2",
            ],
        },
        "d7_church_truth_reveal_p2": {
            "enabled": False,
            "clips": [
                "63_d7_church_truth_reveal_p2_shot1",
                "64_d7_church_truth_reveal_p2_shot2",
            ],
        },
        "d7_church_truth_reveal_p3": {
            "enabled": False,
            "clips": [
                "65_d7_church_truth_reveal_p3_shot1",
                "66_d7_church_truth_reveal_p3_shot2",
            ],
        },
        "d7_church_truth_reveal_p4": {
            "enabled": False,
            "clips": [
                "67_d7_church_truth_reveal_p4_shot1",
                "68_d7_church_truth_reveal_p4_shot2",
            ],
        },

        # P2 · 尾声双线回忆（旧片 p1-p3 各 17.00s；i2v 每 part 2 镜头 10.08s）
        "epilogue_dual_memory_p1": {
            "enabled": False,
            "clips": [
                "69_epilogue_dual_memory_p1_shot1",
                "70_epilogue_dual_memory_p1_shot2",
            ],
        },
        "epilogue_dual_memory_p2": {
            "enabled": False,
            "clips": [
                "71_epilogue_dual_memory_p2_shot1",
                "72_epilogue_dual_memory_p2_shot2",
            ],
        },
        "epilogue_dual_memory_p3": {
            "enabled": False,
            "clips": [
                "73_epilogue_dual_memory_p3_shot1",
                "74_epilogue_dual_memory_p3_shot2",
            ],
        },

        # P1 · 无限回廊（旧片三段各 18.01s；i2v 每段 3 镜头 15.12s）
        "manor_corridor_1": {
            "enabled": False,
            "clips": [
                "75_manor_corridor_1_shot1",
                "76_manor_corridor_1_shot2",
                "77_manor_corridor_1_shot3",
            ],
        },
        "manor_corridor_2": {
            "enabled": False,
            "clips": [
                "78_manor_corridor_2_shot1",
                "79_manor_corridor_2_shot2",
                "80_manor_corridor_2_shot3",
            ],
        },
        "manor_corridor_3": {
            "enabled": False,
            "clips": [
                "81_manor_corridor_3_shot1",
                "82_manor_corridor_3_shot2",
                "83_manor_corridor_3_shot3",
            ],
        },
    }

    def i2v_cutscene(key, fallback=None):
        """播放 I2V 真动态过场；不可用时回落旧片。

        key       —— I2V_CUTSCENES 的段落键
        fallback  —— 旧过场 webm 路径（None 则不回落）
        返回 True ＝ 走了 i2v；False ＝ 走了旧片或什么都没播。
        """
        entry = I2V_CUTSCENES.get(key)

        if entry and entry.get("enabled"):
            clips = entry.get("clips") or []
            paths = [I2V_BASE + c + ".webm" for c in clips]
            # 镜头齐备才切 i2v（⛔ 半截播放＝演出被截断）
            if paths and all(renpy.loadable(p) for p in paths):
                for p in paths:
                    renpy.movie_cutscene(p, stop_music=False)
                return True

        if fallback:
            renpy.movie_cutscene(fallback, stop_music=False)

        return False
