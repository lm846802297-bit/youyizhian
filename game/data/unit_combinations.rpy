# ============================================================================
# data/unit_combinations.rpy -- 文件 22.8/22.9 共犯穷举组合数据层
# ============================================================================
# 定位: 真相圣经 6.3 文件 22 · 22.8/22.9 的运行时接口
#   - 22.8: 三人共犯穷举 (C(10,3)=120 组)
#   - 22.9: 四人共犯穷举 (C(10,4)=210 组)
# 数据源: tools/gen_unit_combinations.py 从真相圣经生成 (勿手改)
# 2026-09-29 更新: 宫古 U-2 已升 ok (cover 5/7), 穷举结果已重算
# ============================================================================

init -1 python:

    # 角色 ID -> 显示名 (与 unit_2d_matrices 同源)
    COMBO_NAMES = {
        0: "香月",
        1: "木更津",
        2: "麦卡托",
        3: "多侍摩",
        4: "御诸",
        5: "夕颜",
        6: "雾绘",
        7: "日纱位",
        8: "椎月",
        9: "欣子",
        10: "菅彦",
        11: "宫古",
    }

    # 可参与共犯的角色 (排除御诸, 椎月, 欣子)
    COMBO_ACTIVE_CHARS = [0, 1, 2, 5, 6, 7, 8, 9, 10, 11]

    # 每个角色的 cover 集合 (能覆盖哪些单元 U-1 到 U-7, 仅计 ok)
    COMBO_COVER = {
        0: [2, 3, 4, 5, 6],
        1: [2, 4, 7],
        2: [5, 6],
        5: [1, 2, 3, 4, 5, 6],
        6: [1, 2, 3, 4, 5, 6],
        7: [1, 2, 3, 4, 5, 7],
        8: [],
        9: [],
        10: [1, 2, 3, 4, 5, 6],
        11: [2, 4, 5, 6, 7],
    }

    # -- 22.8.2 满覆盖二人组 (cover=7/7) --
    COMBO_PAIRS_7 = [
        (0, 7),  # 香月x日纱位
        (1, 5),  # 木更津x夕颜
        (1, 6),  # 木更津x雾绘
        (1, 10),  # 木更津x菅彦
        (2, 7),  # 麦卡托x日纱位
        (5, 7),  # 夕颜x日纱位
        (5, 11),  # 夕颜x宫古
        (6, 7),  # 雾绘x日纱位
        (6, 11),  # 雾绘x宫古
        (7, 10),  # 日纱位x菅彦
        (7, 11),  # 日纱位x宫古
        (10, 11),  # 菅彦x宫古
    ]

    # -- 22.8.3 抗单点失效三人组 (robust=7/7) --
    COMBO_TRIPLES_ROBUST = [
        (5, 7, 11),  # 夕颜x日纱位x宫古
        (6, 7, 11),  # 雾绘x日纱位x宫古
        (10, 7, 11),  # 菅彦x日纱位x宫古
    ]

    # -- 22.8.2 满覆盖三人组数量 (cover=7/7) --
    COMBO_TRIPLES_7_COUNT = 66

    # -- 22.9.1 四人组 (robust1=7, robust2=6) --
    COMBO_QUADS_ROBUST = [
        (0, 1, 5, 7),  # 香月x木更津x夕颜x日纱位
        (0, 1, 6, 7),  # 香月x木更津x雾绘x日纱位
        (0, 1, 7, 10),  # 香月x木更津x日纱位x菅彦
        (0, 5, 7, 11),  # 香月x夕颜x日纱位x宫古
        (0, 6, 7, 11),  # 香月x雾绘x日纱位x宫古
        (0, 7, 10, 11),  # 香月x日纱位x菅彦x宫古
        (1, 5, 6, 7),  # 木更津x夕颜x雾绘x日纱位
        (1, 5, 7, 10),  # 木更津x夕颜x日纱位x菅彦
        (1, 6, 7, 10),  # 木更津x雾绘x日纱位x菅彦
        (5, 6, 7, 11),  # 夕颜x雾绘x日纱位x宫古
        (5, 7, 10, 11),  # 夕颜x日纱位x菅彦x宫古
        (6, 7, 10, 11),  # 雾绘x日纱位x菅彦x宫古
    ]

    # -- 22.9.1 满覆盖四人组数量 (cover=7/7) --
    COMBO_QUADS_7_COUNT = 160

    # -- 查询接口 --

    def combo_names():
        """返回角色名映射。"""
        return dict(COMBO_NAMES)

    def combo_pairs_7():
        """返回 12 满覆盖二人组。"""
        return list(COMBO_PAIRS_7)

    def combo_triples_robust():
        """返回 3 robust=7/7 三人组。"""
        return list(COMBO_TRIPLES_ROBUST)

    def combo_quads_robust():
        """返回 12 (robust1=7, robust2=6) 四人组。"""
        return list(COMBO_QUADS_ROBUST)

    def combo_stats():
        """返回穷举统计。"""
        return {
            "pairs_total": 45,
            "pairs_cover7": 12,
            "triples_total": 120,
            "triples_cover7": 66,
            "triples_robust7": 3,
            "quads_total": 210,
            "quads_cover7": 160,
            "quads_robust76": 12,
        }

    def combo_kg_context(player_text, revealed_units=None):
        """AI knowledge injection for conspiracy queries."""
        if revealed_units is None:
            revealed_units = []
        hits = []
        if "共犯" in player_text or "团伙" in player_text or "几人" in player_text:
            # Match the notebook's week-two gate: exposing the full co-conspirator
            # enumeration during a first playthrough gives away its structure.
            if not check_week2_unlocked():
                return ""
            stats = combo_stats()
            hits.append(
                "【共犯穷举·结构知识】二人组共 {pairs_total} 组，其中满覆盖 {pairs_cover7} 组；"
                "三人组共 {triples_total} 组，其中满覆盖 {triples_cover7} 组"
                "（抗单点失效者仅 {triples_robust7} 组）；"
                "四人组共 {quads_total} 组，其中满覆盖 {quads_cover7} 组".format(**stats)
            )
        return "；".join(hits) if hits else ""