# ============================================================================
# data/unit_2d_matrices.rpy —— 文件 22.3 逐单元二维矩阵（7 张）游戏内运行时数据层
# ----------------------------------------------------------------------------
# ★ 定位：真相圣经 §6.3 文件 22 · 22.3「逐单元二维矩阵」的运行时接口。
#   按 §6.9.2.2 一等矩阵接入契约落地：
#     · 稀疏化：键 (unit, a, b)（上三角 a<=b），值 {type, status, label}
#     · 揭示节奏：玩家推进到 U-N → 解锁该单元整张表
#     · 与 22.2 在场者表的分工：22.2 是单人×日历日，本表是双人共犯×单元
# ★ 数据源：tools/gen_unit_2d_matrices.py 从真相圣经 22.3 生成（勿手改常量区）
# ★ 2026-09-29 更新：椎月 54 格已改 ❌（D-23 理由延伸，R-2 不适用）
# ============================================================================

init -1 python:

    # 角色 ID → 显示名（与 presence_matrix.rpy 同源）
    UNIT2D_NAMES = {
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

    # 类型码 → 中文名
    UNIT2D_TYPE_NAMES = {
        "M": "主谋+执行",
        "使": "指使",
        "扮": "身份扮演",
        "接": "接力",
        "替": "替罪",
        "证": "互为alibi",
        "＝": "平等共谋",
        "独": "单人",
        "designer": "设计者",
    }

    # 单元名（U-1 ~ U-7）
    UNIT2D_UNIT_NAMES = {
        1: "U-1（伊都·有马）", 2: "U-2（畝傍）",
        3: "U-3（静马）", 4: "U-4（多侍摩开棺）",
        5: "U-5（双子）", 6: "U-6（日纱＝椎月）",
        7: "U-7（麦卡托·菅彦·雾绘）",
    }

    # 22.3 逐单元二维矩阵（生成器 gen_unit_2d_matrices.py 维护，勿手改）
    UNIT2D_CELLS = {
        (1, 0, 3): {"type": "接", "status": "ok", "label": "香月×多侍摩（接力）"},
        (1, 0, 5): {"type": "证", "status": "warn", "label": "香月×夕颜（互为alibi）"},
        (1, 0, 6): {"type": "M", "status": "warn", "label": "香月×雾绘（主谋+执行）"},
        (1, 0, 7): {"type": "＝", "status": "warn", "label": "香月×日纱位（平等共谋）"},
        (1, 0, 10): {"type": "M", "status": "warn", "label": "香月×菅彦（主谋+执行）"},
        (1, 0, 11): {"type": "使", "status": "warn", "label": "香月×宫古（指使）"},
        (1, 1, 3): {"type": "接", "status": "ok", "label": "木更津×多侍摩（接力）"},
        (1, 1, 5): {"type": "M", "status": "warn", "label": "木更津×夕颜（主谋+执行）"},
        (1, 1, 6): {"type": "M", "status": "warn", "label": "木更津×雾绘（主谋+执行）"},
        (1, 1, 7): {"type": "M", "status": "warn", "label": "木更津×日纱位（主谋+执行）"},
        (1, 1, 10): {"type": "＝", "status": "warn", "label": "木更津×菅彦（平等共谋）"},
        (1, 1, 11): {"type": "M", "status": "warn", "label": "木更津×宫古（主谋+执行）"},
        (1, 2, 3): {"type": "接", "status": "ok", "label": "麦卡托×多侍摩（接力）"},
        (1, 2, 5): {"type": "M", "status": "warn", "label": "麦卡托×夕颜（主谋+执行）"},
        (1, 2, 6): {"type": "M", "status": "warn", "label": "麦卡托×雾绘（主谋+执行）"},
        (1, 2, 7): {"type": "M", "status": "warn", "label": "麦卡托×日纱位（主谋+执行）"},
        (1, 2, 10): {"type": "M", "status": "warn", "label": "麦卡托×菅彦（主谋+执行）"},
        (1, 2, 11): {"type": "M", "status": "warn", "label": "麦卡托×宫古（主谋+执行）"},
        (1, 3, 3): {"type": "designer", "status": "designer", "label": "多侍摩（单人）"},
        (1, 3, 4): {"type": "接", "status": "ok", "label": "多侍摩×御诸（接力）"},
        (1, 3, 5): {"type": "接", "status": "ok", "label": "多侍摩×夕颜（接力）"},
        (1, 3, 6): {"type": "接", "status": "ok", "label": "多侍摩×雾绘（接力）"},
        (1, 3, 7): {"type": "接", "status": "ok", "label": "多侍摩×日纱位（接力）"},
        (1, 3, 8): {"type": "接", "status": "ok", "label": "多侍摩×椎月（接力）"},
        (1, 3, 9): {"type": "接", "status": "ok", "label": "多侍摩×欣子（接力）"},
        (1, 3, 10): {"type": "接", "status": "ok", "label": "多侍摩×菅彦（接力）"},
        (1, 3, 11): {"type": "接", "status": "ok", "label": "多侍摩×宫古（接力）"},
        (1, 4, 5): {"type": "M", "status": "warn", "label": "御诸×夕颜（主谋+执行）"},
        (1, 4, 6): {"type": "M", "status": "warn", "label": "御诸×雾绘（主谋+执行）"},
        (1, 4, 7): {"type": "M", "status": "warn", "label": "御诸×日纱位（主谋+执行）"},
        (1, 4, 10): {"type": "M", "status": "warn", "label": "御诸×菅彦（主谋+执行）"},
        (1, 4, 11): {"type": "M", "status": "warn", "label": "御诸×宫古（主谋+执行）"},
        (1, 5, 5): {"type": "独", "status": "ok", "label": "夕颜（单人）"},
        (1, 5, 6): {"type": "＝", "status": "ok", "label": "夕颜×雾绘（平等共谋）"},
        (1, 5, 7): {"type": "＝", "status": "ok", "label": "夕颜×日纱位（平等共谋）"},
        (1, 5, 9): {"type": "M", "status": "warn", "label": "夕颜×欣子（主谋+执行）"},
        (1, 5, 10): {"type": "＝", "status": "ok", "label": "夕颜×菅彦（平等共谋）"},
        (1, 5, 11): {"type": "M", "status": "ok", "label": "夕颜×宫古（主谋+执行）"},
        (1, 6, 6): {"type": "独", "status": "ok", "label": "雾绘（单人）"},
        (1, 6, 7): {"type": "＝", "status": "ok", "label": "雾绘×日纱位（平等共谋）"},
        (1, 6, 9): {"type": "M", "status": "warn", "label": "雾绘×欣子（主谋+执行）"},
        (1, 6, 10): {"type": "＝", "status": "ok", "label": "雾绘×菅彦（平等共谋）"},
        (1, 6, 11): {"type": "M", "status": "ok", "label": "雾绘×宫古（主谋+执行）"},
        (1, 7, 7): {"type": "独", "status": "ok", "label": "日纱位（单人）"},
        (1, 7, 8): {"type": "扮", "status": "no", "label": "日纱位×椎月（身份扮演）"},
        (1, 7, 9): {"type": "M", "status": "warn", "label": "日纱位×欣子（主谋+执行）"},
        (1, 7, 10): {"type": "＝", "status": "ok", "label": "日纱位×菅彦（平等共谋）"},
        (1, 7, 11): {"type": "M", "status": "ok", "label": "日纱位×宫古（主谋+执行）"},
        (1, 9, 10): {"type": "M", "status": "warn", "label": "欣子×菅彦（主谋+执行）"},
        (1, 9, 11): {"type": "M", "status": "warn", "label": "欣子×宫古（主谋+执行）"},
        (1, 10, 10): {"type": "独", "status": "ok", "label": "菅彦（单人）"},
        (1, 10, 11): {"type": "M", "status": "ok", "label": "菅彦×宫古（主谋+执行）"},
        (1, 11, 11): {"type": "独", "status": "warn", "label": "宫古（单人）"},
        (2, 0, 0): {"type": "独", "status": "ok", "label": "香月（单人）"},
        (2, 0, 1): {"type": "＝", "status": "ok", "label": "香月×木更津（平等共谋）"},
        (2, 0, 2): {"type": "证", "status": "warn", "label": "香月×麦卡托（互为alibi）"},
        (2, 0, 3): {"type": "接", "status": "ok", "label": "香月×多侍摩（接力）"},
        (2, 0, 4): {"type": "M", "status": "warn", "label": "香月×御诸（主谋+执行）"},
        (2, 0, 5): {"type": "证", "status": "ok", "label": "香月×夕颜（互为alibi）"},
        (2, 0, 6): {"type": "M", "status": "ok", "label": "香月×雾绘（主谋+执行）"},
        (2, 0, 7): {"type": "＝", "status": "ok", "label": "香月×日纱位（平等共谋）"},
        (2, 0, 9): {"type": "M", "status": "warn", "label": "香月×欣子（主谋+执行）"},
        (2, 0, 10): {"type": "＝", "status": "ok", "label": "香月×菅彦（平等共谋）"},
        (2, 0, 11): {"type": "使", "status": "ok", "label": "香月×宫古（指使）"},
        (2, 1, 1): {"type": "独", "status": "ok", "label": "木更津（单人）"},
        (2, 1, 2): {"type": "M", "status": "warn", "label": "木更津×麦卡托（主谋+执行）"},
        (2, 1, 3): {"type": "接", "status": "ok", "label": "木更津×多侍摩（接力）"},
        (2, 1, 4): {"type": "M", "status": "warn", "label": "木更津×御诸（主谋+执行）"},
        (2, 1, 5): {"type": "＝", "status": "ok", "label": "木更津×夕颜（平等共谋）"},
        (2, 1, 6): {"type": "＝", "status": "ok", "label": "木更津×雾绘（平等共谋）"},
        (2, 1, 7): {"type": "＝", "status": "ok", "label": "木更津×日纱位（平等共谋）"},
        (2, 1, 9): {"type": "M", "status": "warn", "label": "木更津×欣子（主谋+执行）"},
        (2, 1, 10): {"type": "＝", "status": "ok", "label": "木更津×菅彦（平等共谋）"},
        (2, 1, 11): {"type": "M", "status": "ok", "label": "木更津×宫古（主谋+执行）"},
        (2, 2, 3): {"type": "接", "status": "ok", "label": "麦卡托×多侍摩（接力）"},
        (2, 2, 5): {"type": "M", "status": "warn", "label": "麦卡托×夕颜（主谋+执行）"},
        (2, 2, 6): {"type": "M", "status": "warn", "label": "麦卡托×雾绘（主谋+执行）"},
        (2, 2, 7): {"type": "M", "status": "warn", "label": "麦卡托×日纱位（主谋+执行）"},
        (2, 2, 10): {"type": "M", "status": "warn", "label": "麦卡托×菅彦（主谋+执行）"},
        (2, 2, 11): {"type": "M", "status": "warn", "label": "麦卡托×宫古（主谋+执行）"},
        (2, 3, 3): {"type": "designer", "status": "designer", "label": "多侍摩（单人）"},
        (2, 3, 4): {"type": "接", "status": "ok", "label": "多侍摩×御诸（接力）"},
        (2, 3, 5): {"type": "接", "status": "ok", "label": "多侍摩×夕颜（接力）"},
        (2, 3, 6): {"type": "接", "status": "ok", "label": "多侍摩×雾绘（接力）"},
        (2, 3, 7): {"type": "接", "status": "ok", "label": "多侍摩×日纱位（接力）"},
        (2, 3, 8): {"type": "接", "status": "ok", "label": "多侍摩×椎月（接力）"},
        (2, 3, 9): {"type": "接", "status": "ok", "label": "多侍摩×欣子（接力）"},
        (2, 3, 10): {"type": "接", "status": "ok", "label": "多侍摩×菅彦（接力）"},
        (2, 3, 11): {"type": "接", "status": "ok", "label": "多侍摩×宫古（接力）"},
        (2, 4, 5): {"type": "M", "status": "warn", "label": "御诸×夕颜（主谋+执行）"},
        (2, 4, 6): {"type": "M", "status": "warn", "label": "御诸×雾绘（主谋+执行）"},
        (2, 4, 7): {"type": "M", "status": "warn", "label": "御诸×日纱位（主谋+执行）"},
        (2, 4, 10): {"type": "M", "status": "warn", "label": "御诸×菅彦（主谋+执行）"},
        (2, 4, 11): {"type": "M", "status": "warn", "label": "御诸×宫古（主谋+执行）"},
        (2, 5, 5): {"type": "独", "status": "ok", "label": "夕颜（单人）"},
        (2, 5, 6): {"type": "＝", "status": "ok", "label": "夕颜×雾绘（平等共谋）"},
        (2, 5, 7): {"type": "＝", "status": "ok", "label": "夕颜×日纱位（平等共谋）"},
        (2, 5, 9): {"type": "M", "status": "warn", "label": "夕颜×欣子（主谋+执行）"},
        (2, 5, 10): {"type": "＝", "status": "ok", "label": "夕颜×菅彦（平等共谋）"},
        (2, 5, 11): {"type": "M", "status": "ok", "label": "夕颜×宫古（主谋+执行）"},
        (2, 6, 6): {"type": "独", "status": "ok", "label": "雾绘（单人）"},
        (2, 6, 7): {"type": "＝", "status": "ok", "label": "雾绘×日纱位（平等共谋）"},
        (2, 6, 9): {"type": "M", "status": "warn", "label": "雾绘×欣子（主谋+执行）"},
        (2, 6, 10): {"type": "＝", "status": "ok", "label": "雾绘×菅彦（平等共谋）"},
        (2, 6, 11): {"type": "M", "status": "ok", "label": "雾绘×宫古（主谋+执行）"},
        (2, 7, 7): {"type": "独", "status": "ok", "label": "日纱位（单人）"},
        (2, 7, 8): {"type": "扮", "status": "no", "label": "日纱位×椎月（身份扮演）"},
        (2, 7, 9): {"type": "M", "status": "warn", "label": "日纱位×欣子（主谋+执行）"},
        (2, 7, 10): {"type": "＝", "status": "ok", "label": "日纱位×菅彦（平等共谋）"},
        (2, 7, 11): {"type": "M", "status": "ok", "label": "日纱位×宫古（主谋+执行）"},
        (2, 9, 10): {"type": "M", "status": "warn", "label": "欣子×菅彦（主谋+执行）"},
        (2, 9, 11): {"type": "M", "status": "warn", "label": "欣子×宫古（主谋+执行）"},
        (2, 10, 10): {"type": "独", "status": "ok", "label": "菅彦（单人）"},
        (2, 10, 11): {"type": "M", "status": "ok", "label": "菅彦×宫古（主谋+执行）"},
        (2, 11, 11): {"type": "独", "status": "ok", "label": "宫古（单人）"},
        (3, 0, 0): {"type": "独", "status": "ok", "label": "香月（单人）"},
        (3, 0, 1): {"type": "M", "status": "ok", "label": "香月×木更津（主谋+执行）"},
        (3, 0, 2): {"type": "证", "status": "warn", "label": "香月×麦卡托（互为alibi）"},
        (3, 0, 3): {"type": "接", "status": "ok", "label": "香月×多侍摩（接力）"},
        (3, 0, 4): {"type": "M", "status": "warn", "label": "香月×御诸（主谋+执行）"},
        (3, 0, 5): {"type": "证", "status": "ok", "label": "香月×夕颜（互为alibi）"},
        (3, 0, 6): {"type": "M", "status": "ok", "label": "香月×雾绘（主谋+执行）"},
        (3, 0, 7): {"type": "＝", "status": "ok", "label": "香月×日纱位（平等共谋）"},
        (3, 0, 9): {"type": "M", "status": "warn", "label": "香月×欣子（主谋+执行）"},
        (3, 0, 10): {"type": "＝", "status": "ok", "label": "香月×菅彦（平等共谋）"},
        (3, 0, 11): {"type": "使", "status": "ok", "label": "香月×宫古（指使）"},
        (3, 1, 1): {"type": "独", "status": "warn", "label": "木更津（单人）"},
        (3, 1, 2): {"type": "M", "status": "warn", "label": "木更津×麦卡托（主谋+执行）"},
        (3, 1, 3): {"type": "接", "status": "ok", "label": "木更津×多侍摩（接力）"},
        (3, 1, 4): {"type": "M", "status": "warn", "label": "木更津×御诸（主谋+执行）"},
        (3, 1, 5): {"type": "M", "status": "ok", "label": "木更津×夕颜（主谋+执行）"},
        (3, 1, 6): {"type": "M", "status": "ok", "label": "木更津×雾绘（主谋+执行）"},
        (3, 1, 7): {"type": "M", "status": "ok", "label": "木更津×日纱位（主谋+执行）"},
        (3, 1, 9): {"type": "M", "status": "warn", "label": "木更津×欣子（主谋+执行）"},
        (3, 1, 10): {"type": "＝", "status": "ok", "label": "木更津×菅彦（平等共谋）"},
        (3, 1, 11): {"type": "M", "status": "warn", "label": "木更津×宫古（主谋+执行）"},
        (3, 2, 3): {"type": "接", "status": "ok", "label": "麦卡托×多侍摩（接力）"},
        (3, 2, 5): {"type": "M", "status": "warn", "label": "麦卡托×夕颜（主谋+执行）"},
        (3, 2, 6): {"type": "M", "status": "warn", "label": "麦卡托×雾绘（主谋+执行）"},
        (3, 2, 7): {"type": "M", "status": "warn", "label": "麦卡托×日纱位（主谋+执行）"},
        (3, 2, 10): {"type": "M", "status": "warn", "label": "麦卡托×菅彦（主谋+执行）"},
        (3, 2, 11): {"type": "M", "status": "warn", "label": "麦卡托×宫古（主谋+执行）"},
        (3, 3, 3): {"type": "designer", "status": "designer", "label": "多侍摩（单人）"},
        (3, 3, 4): {"type": "接", "status": "ok", "label": "多侍摩×御诸（接力）"},
        (3, 3, 5): {"type": "接", "status": "ok", "label": "多侍摩×夕颜（接力）"},
        (3, 3, 6): {"type": "接", "status": "ok", "label": "多侍摩×雾绘（接力）"},
        (3, 3, 7): {"type": "接", "status": "ok", "label": "多侍摩×日纱位（接力）"},
        (3, 3, 8): {"type": "接", "status": "ok", "label": "多侍摩×椎月（接力）"},
        (3, 3, 9): {"type": "接", "status": "ok", "label": "多侍摩×欣子（接力）"},
        (3, 3, 10): {"type": "接", "status": "ok", "label": "多侍摩×菅彦（接力）"},
        (3, 3, 11): {"type": "接", "status": "ok", "label": "多侍摩×宫古（接力）"},
        (3, 4, 5): {"type": "M", "status": "warn", "label": "御诸×夕颜（主谋+执行）"},
        (3, 4, 6): {"type": "M", "status": "warn", "label": "御诸×雾绘（主谋+执行）"},
        (3, 4, 7): {"type": "M", "status": "warn", "label": "御诸×日纱位（主谋+执行）"},
        (3, 4, 10): {"type": "M", "status": "warn", "label": "御诸×菅彦（主谋+执行）"},
        (3, 4, 11): {"type": "M", "status": "warn", "label": "御诸×宫古（主谋+执行）"},
        (3, 5, 5): {"type": "独", "status": "ok", "label": "夕颜（单人）"},
        (3, 5, 6): {"type": "＝", "status": "ok", "label": "夕颜×雾绘（平等共谋）"},
        (3, 5, 7): {"type": "＝", "status": "ok", "label": "夕颜×日纱位（平等共谋）"},
        (3, 5, 9): {"type": "M", "status": "warn", "label": "夕颜×欣子（主谋+执行）"},
        (3, 5, 10): {"type": "＝", "status": "ok", "label": "夕颜×菅彦（平等共谋）"},
        (3, 5, 11): {"type": "M", "status": "ok", "label": "夕颜×宫古（主谋+执行）"},
        (3, 6, 6): {"type": "独", "status": "ok", "label": "雾绘（单人）"},
        (3, 6, 7): {"type": "＝", "status": "ok", "label": "雾绘×日纱位（平等共谋）"},
        (3, 6, 9): {"type": "M", "status": "warn", "label": "雾绘×欣子（主谋+执行）"},
        (3, 6, 10): {"type": "＝", "status": "ok", "label": "雾绘×菅彦（平等共谋）"},
        (3, 6, 11): {"type": "M", "status": "ok", "label": "雾绘×宫古（主谋+执行）"},
        (3, 7, 7): {"type": "独", "status": "ok", "label": "日纱位（单人）"},
        (3, 7, 8): {"type": "扮", "status": "no", "label": "日纱位×椎月（身份扮演）"},
        (3, 7, 9): {"type": "M", "status": "warn", "label": "日纱位×欣子（主谋+执行）"},
        (3, 7, 10): {"type": "＝", "status": "ok", "label": "日纱位×菅彦（平等共谋）"},
        (3, 7, 11): {"type": "M", "status": "ok", "label": "日纱位×宫古（主谋+执行）"},
        (3, 9, 10): {"type": "M", "status": "warn", "label": "欣子×菅彦（主谋+执行）"},
        (3, 9, 11): {"type": "M", "status": "warn", "label": "欣子×宫古（主谋+执行）"},
        (3, 10, 10): {"type": "独", "status": "ok", "label": "菅彦（单人）"},
        (3, 10, 11): {"type": "M", "status": "ok", "label": "菅彦×宫古（主谋+执行）"},
        (3, 11, 11): {"type": "独", "status": "warn", "label": "宫古（单人）"},
        (4, 0, 0): {"type": "独", "status": "ok", "label": "香月（单人）"},
        (4, 0, 1): {"type": "＝", "status": "ok", "label": "香月×木更津（平等共谋）"},
        (4, 0, 2): {"type": "证", "status": "warn", "label": "香月×麦卡托（互为alibi）"},
        (4, 0, 3): {"type": "接", "status": "ok", "label": "香月×多侍摩（接力）"},
        (4, 0, 4): {"type": "M", "status": "warn", "label": "香月×御诸（主谋+执行）"},
        (4, 0, 5): {"type": "证", "status": "ok", "label": "香月×夕颜（互为alibi）"},
        (4, 0, 6): {"type": "M", "status": "ok", "label": "香月×雾绘（主谋+执行）"},
        (4, 0, 7): {"type": "＝", "status": "ok", "label": "香月×日纱位（平等共谋）"},
        (4, 0, 9): {"type": "M", "status": "warn", "label": "香月×欣子（主谋+执行）"},
        (4, 0, 10): {"type": "＝", "status": "ok", "label": "香月×菅彦（平等共谋）"},
        (4, 0, 11): {"type": "使", "status": "ok", "label": "香月×宫古（指使）"},
        (4, 1, 1): {"type": "独", "status": "ok", "label": "木更津（单人）"},
        (4, 1, 2): {"type": "M", "status": "warn", "label": "木更津×麦卡托（主谋+执行）"},
        (4, 1, 3): {"type": "接", "status": "ok", "label": "木更津×多侍摩（接力）"},
        (4, 1, 4): {"type": "M", "status": "warn", "label": "木更津×御诸（主谋+执行）"},
        (4, 1, 5): {"type": "＝", "status": "ok", "label": "木更津×夕颜（平等共谋）"},
        (4, 1, 6): {"type": "＝", "status": "ok", "label": "木更津×雾绘（平等共谋）"},
        (4, 1, 7): {"type": "＝", "status": "ok", "label": "木更津×日纱位（平等共谋）"},
        (4, 1, 9): {"type": "M", "status": "warn", "label": "木更津×欣子（主谋+执行）"},
        (4, 1, 10): {"type": "＝", "status": "ok", "label": "木更津×菅彦（平等共谋）"},
        (4, 1, 11): {"type": "＝", "status": "ok", "label": "木更津×宫古（平等共谋）"},
        (4, 2, 3): {"type": "接", "status": "ok", "label": "麦卡托×多侍摩（接力）"},
        (4, 2, 5): {"type": "M", "status": "warn", "label": "麦卡托×夕颜（主谋+执行）"},
        (4, 2, 6): {"type": "M", "status": "warn", "label": "麦卡托×雾绘（主谋+执行）"},
        (4, 2, 7): {"type": "M", "status": "warn", "label": "麦卡托×日纱位（主谋+执行）"},
        (4, 2, 10): {"type": "M", "status": "warn", "label": "麦卡托×菅彦（主谋+执行）"},
        (4, 2, 11): {"type": "M", "status": "warn", "label": "麦卡托×宫古（主谋+执行）"},
        (4, 3, 3): {"type": "designer", "status": "designer", "label": "多侍摩（单人）"},
        (4, 3, 4): {"type": "接", "status": "ok", "label": "多侍摩×御诸（接力）"},
        (4, 3, 5): {"type": "接", "status": "ok", "label": "多侍摩×夕颜（接力）"},
        (4, 3, 6): {"type": "接", "status": "ok", "label": "多侍摩×雾绘（接力）"},
        (4, 3, 7): {"type": "接", "status": "ok", "label": "多侍摩×日纱位（接力）"},
        (4, 3, 8): {"type": "接", "status": "ok", "label": "多侍摩×椎月（接力）"},
        (4, 3, 9): {"type": "接", "status": "ok", "label": "多侍摩×欣子（接力）"},
        (4, 3, 10): {"type": "接", "status": "ok", "label": "多侍摩×菅彦（接力）"},
        (4, 3, 11): {"type": "接", "status": "ok", "label": "多侍摩×宫古（接力）"},
        (4, 4, 5): {"type": "M", "status": "warn", "label": "御诸×夕颜（主谋+执行）"},
        (4, 4, 6): {"type": "M", "status": "warn", "label": "御诸×雾绘（主谋+执行）"},
        (4, 4, 7): {"type": "M", "status": "warn", "label": "御诸×日纱位（主谋+执行）"},
        (4, 4, 10): {"type": "M", "status": "warn", "label": "御诸×菅彦（主谋+执行）"},
        (4, 4, 11): {"type": "M", "status": "warn", "label": "御诸×宫古（主谋+执行）"},
        (4, 5, 5): {"type": "独", "status": "ok", "label": "夕颜（单人）"},
        (4, 5, 6): {"type": "＝", "status": "ok", "label": "夕颜×雾绘（平等共谋）"},
        (4, 5, 7): {"type": "＝", "status": "ok", "label": "夕颜×日纱位（平等共谋）"},
        (4, 5, 9): {"type": "M", "status": "warn", "label": "夕颜×欣子（主谋+执行）"},
        (4, 5, 10): {"type": "＝", "status": "ok", "label": "夕颜×菅彦（平等共谋）"},
        (4, 5, 11): {"type": "＝", "status": "ok", "label": "夕颜×宫古（平等共谋）"},
        (4, 6, 6): {"type": "独", "status": "ok", "label": "雾绘（单人）"},
        (4, 6, 7): {"type": "＝", "status": "ok", "label": "雾绘×日纱位（平等共谋）"},
        (4, 6, 9): {"type": "M", "status": "warn", "label": "雾绘×欣子（主谋+执行）"},
        (4, 6, 10): {"type": "＝", "status": "ok", "label": "雾绘×菅彦（平等共谋）"},
        (4, 6, 11): {"type": "＝", "status": "ok", "label": "雾绘×宫古（平等共谋）"},
        (4, 7, 7): {"type": "独", "status": "ok", "label": "日纱位（单人）"},
        (4, 7, 8): {"type": "扮", "status": "no", "label": "日纱位×椎月（身份扮演）"},
        (4, 7, 9): {"type": "M", "status": "warn", "label": "日纱位×欣子（主谋+执行）"},
        (4, 7, 10): {"type": "＝", "status": "ok", "label": "日纱位×菅彦（平等共谋）"},
        (4, 7, 11): {"type": "＝", "status": "ok", "label": "日纱位×宫古（平等共谋）"},
        (4, 9, 10): {"type": "M", "status": "warn", "label": "欣子×菅彦（主谋+执行）"},
        (4, 9, 11): {"type": "M", "status": "warn", "label": "欣子×宫古（主谋+执行）"},
        (4, 10, 10): {"type": "独", "status": "ok", "label": "菅彦（单人）"},
        (4, 10, 11): {"type": "＝", "status": "ok", "label": "菅彦×宫古（平等共谋）"},
        (4, 11, 11): {"type": "独", "status": "ok", "label": "宫古（单人）"},
        (5, 0, 0): {"type": "独", "status": "ok", "label": "香月（单人）"},
        (5, 0, 1): {"type": "M", "status": "warn", "label": "香月×木更津（主谋+执行）"},
        (5, 0, 2): {"type": "证", "status": "ok", "label": "香月×麦卡托（互为alibi）"},
        (5, 0, 3): {"type": "接", "status": "ok", "label": "香月×多侍摩（接力）"},
        (5, 0, 4): {"type": "M", "status": "warn", "label": "香月×御诸（主谋+执行）"},
        (5, 0, 5): {"type": "证", "status": "ok", "label": "香月×夕颜（互为alibi）"},
        (5, 0, 6): {"type": "M", "status": "ok", "label": "香月×雾绘（主谋+执行）"},
        (5, 0, 7): {"type": "＝", "status": "ok", "label": "香月×日纱位（平等共谋）"},
        (5, 0, 9): {"type": "M", "status": "warn", "label": "香月×欣子（主谋+执行）"},
        (5, 0, 10): {"type": "＝", "status": "ok", "label": "香月×菅彦（平等共谋）"},
        (5, 0, 11): {"type": "使", "status": "ok", "label": "香月×宫古（指使）"},
        (5, 1, 2): {"type": "M", "status": "warn", "label": "木更津×麦卡托（主谋+执行）"},
        (5, 1, 3): {"type": "接", "status": "ok", "label": "木更津×多侍摩（接力）"},
        (5, 1, 5): {"type": "M", "status": "warn", "label": "木更津×夕颜（主谋+执行）"},
        (5, 1, 6): {"type": "M", "status": "warn", "label": "木更津×雾绘（主谋+执行）"},
        (5, 1, 7): {"type": "M", "status": "warn", "label": "木更津×日纱位（主谋+执行）"},
        (5, 1, 10): {"type": "＝", "status": "warn", "label": "木更津×菅彦（平等共谋）"},
        (5, 1, 11): {"type": "M", "status": "warn", "label": "木更津×宫古（主谋+执行）"},
        (5, 2, 2): {"type": "独", "status": "ok", "label": "麦卡托（单人）"},
        (5, 2, 3): {"type": "接", "status": "ok", "label": "麦卡托×多侍摩（接力）"},
        (5, 2, 4): {"type": "M", "status": "warn", "label": "麦卡托×御诸（主谋+执行）"},
        (5, 2, 5): {"type": "＝", "status": "ok", "label": "麦卡托×夕颜（平等共谋）"},
        (5, 2, 6): {"type": "＝", "status": "ok", "label": "麦卡托×雾绘（平等共谋）"},
        (5, 2, 7): {"type": "＝", "status": "ok", "label": "麦卡托×日纱位（平等共谋）"},
        (5, 2, 9): {"type": "M", "status": "warn", "label": "麦卡托×欣子（主谋+执行）"},
        (5, 2, 10): {"type": "＝", "status": "ok", "label": "麦卡托×菅彦（平等共谋）"},
        (5, 2, 11): {"type": "＝", "status": "ok", "label": "麦卡托×宫古（平等共谋）"},
        (5, 3, 3): {"type": "designer", "status": "designer", "label": "多侍摩（单人）"},
        (5, 3, 4): {"type": "接", "status": "ok", "label": "多侍摩×御诸（接力）"},
        (5, 3, 5): {"type": "接", "status": "ok", "label": "多侍摩×夕颜（接力）"},
        (5, 3, 6): {"type": "接", "status": "ok", "label": "多侍摩×雾绘（接力）"},
        (5, 3, 7): {"type": "接", "status": "ok", "label": "多侍摩×日纱位（接力）"},
        (5, 3, 8): {"type": "接", "status": "ok", "label": "多侍摩×椎月（接力）"},
        (5, 3, 9): {"type": "接", "status": "ok", "label": "多侍摩×欣子（接力）"},
        (5, 3, 10): {"type": "接", "status": "ok", "label": "多侍摩×菅彦（接力）"},
        (5, 3, 11): {"type": "接", "status": "ok", "label": "多侍摩×宫古（接力）"},
        (5, 4, 5): {"type": "M", "status": "warn", "label": "御诸×夕颜（主谋+执行）"},
        (5, 4, 6): {"type": "M", "status": "warn", "label": "御诸×雾绘（主谋+执行）"},
        (5, 4, 7): {"type": "M", "status": "warn", "label": "御诸×日纱位（主谋+执行）"},
        (5, 4, 10): {"type": "M", "status": "warn", "label": "御诸×菅彦（主谋+执行）"},
        (5, 4, 11): {"type": "M", "status": "warn", "label": "御诸×宫古（主谋+执行）"},
        (5, 5, 5): {"type": "独", "status": "ok", "label": "夕颜（单人）"},
        (5, 5, 6): {"type": "＝", "status": "ok", "label": "夕颜×雾绘（平等共谋）"},
        (5, 5, 7): {"type": "＝", "status": "ok", "label": "夕颜×日纱位（平等共谋）"},
        (5, 5, 9): {"type": "M", "status": "warn", "label": "夕颜×欣子（主谋+执行）"},
        (5, 5, 10): {"type": "＝", "status": "ok", "label": "夕颜×菅彦（平等共谋）"},
        (5, 5, 11): {"type": "＝", "status": "ok", "label": "夕颜×宫古（平等共谋）"},
        (5, 6, 6): {"type": "独", "status": "ok", "label": "雾绘（单人）"},
        (5, 6, 7): {"type": "＝", "status": "ok", "label": "雾绘×日纱位（平等共谋）"},
        (5, 6, 9): {"type": "M", "status": "warn", "label": "雾绘×欣子（主谋+执行）"},
        (5, 6, 10): {"type": "＝", "status": "ok", "label": "雾绘×菅彦（平等共谋）"},
        (5, 6, 11): {"type": "＝", "status": "ok", "label": "雾绘×宫古（平等共谋）"},
        (5, 7, 7): {"type": "独", "status": "ok", "label": "日纱位（单人）"},
        (5, 7, 8): {"type": "扮", "status": "no", "label": "日纱位×椎月（身份扮演）"},
        (5, 7, 9): {"type": "M", "status": "warn", "label": "日纱位×欣子（主谋+执行）"},
        (5, 7, 10): {"type": "＝", "status": "ok", "label": "日纱位×菅彦（平等共谋）"},
        (5, 7, 11): {"type": "＝", "status": "ok", "label": "日纱位×宫古（平等共谋）"},
        (5, 9, 10): {"type": "M", "status": "warn", "label": "欣子×菅彦（主谋+执行）"},
        (5, 9, 11): {"type": "M", "status": "warn", "label": "欣子×宫古（主谋+执行）"},
        (5, 10, 10): {"type": "独", "status": "ok", "label": "菅彦（单人）"},
        (5, 10, 11): {"type": "＝", "status": "ok", "label": "菅彦×宫古（平等共谋）"},
        (5, 11, 11): {"type": "独", "status": "ok", "label": "宫古（单人）"},
        (6, 0, 0): {"type": "独", "status": "ok", "label": "香月（单人）"},
        (6, 0, 1): {"type": "M", "status": "warn", "label": "香月×木更津（主谋+执行）"},
        (6, 0, 2): {"type": "证", "status": "ok", "label": "香月×麦卡托（互为alibi）"},
        (6, 0, 3): {"type": "接", "status": "warn", "label": "香月×多侍摩（接力）"},
        (6, 0, 4): {"type": "M", "status": "warn", "label": "香月×御诸（主谋+执行）"},
        (6, 0, 5): {"type": "证", "status": "ok", "label": "香月×夕颜（互为alibi）"},
        (6, 0, 6): {"type": "M", "status": "ok", "label": "香月×雾绘（主谋+执行）"},
        (6, 0, 7): {"type": "＝", "status": "ok", "label": "香月×日纱位（平等共谋）"},
        (6, 0, 9): {"type": "M", "status": "warn", "label": "香月×欣子（主谋+执行）"},
        (6, 0, 10): {"type": "＝", "status": "ok", "label": "香月×菅彦（平等共谋）"},
        (6, 0, 11): {"type": "使", "status": "ok", "label": "香月×宫古（指使）"},
        (6, 1, 2): {"type": "M", "status": "warn", "label": "木更津×麦卡托（主谋+执行）"},
        (6, 1, 3): {"type": "接", "status": "warn", "label": "木更津×多侍摩（接力）"},
        (6, 1, 5): {"type": "M", "status": "warn", "label": "木更津×夕颜（主谋+执行）"},
        (6, 1, 6): {"type": "M", "status": "warn", "label": "木更津×雾绘（主谋+执行）"},
        (6, 1, 7): {"type": "M", "status": "warn", "label": "木更津×日纱位（主谋+执行）"},
        (6, 1, 10): {"type": "＝", "status": "warn", "label": "木更津×菅彦（平等共谋）"},
        (6, 1, 11): {"type": "M", "status": "warn", "label": "木更津×宫古（主谋+执行）"},
        (6, 2, 2): {"type": "独", "status": "ok", "label": "麦卡托（单人）"},
        (6, 2, 3): {"type": "接", "status": "warn", "label": "麦卡托×多侍摩（接力）"},
        (6, 2, 4): {"type": "M", "status": "warn", "label": "麦卡托×御诸（主谋+执行）"},
        (6, 2, 5): {"type": "＝", "status": "ok", "label": "麦卡托×夕颜（平等共谋）"},
        (6, 2, 6): {"type": "＝", "status": "ok", "label": "麦卡托×雾绘（平等共谋）"},
        (6, 2, 7): {"type": "M", "status": "ok", "label": "麦卡托×日纱位（主谋+执行）"},
        (6, 2, 9): {"type": "M", "status": "warn", "label": "麦卡托×欣子（主谋+执行）"},
        (6, 2, 10): {"type": "＝", "status": "ok", "label": "麦卡托×菅彦（平等共谋）"},
        (6, 2, 11): {"type": "＝", "status": "ok", "label": "麦卡托×宫古（平等共谋）"},
        (6, 3, 3): {"type": "designer", "status": "designer", "label": "多侍摩（单人）"},
        (6, 3, 4): {"type": "接", "status": "warn", "label": "多侍摩×御诸（接力）"},
        (6, 3, 5): {"type": "接", "status": "warn", "label": "多侍摩×夕颜（接力）"},
        (6, 3, 6): {"type": "接", "status": "warn", "label": "多侍摩×雾绘（接力）"},
        (6, 3, 7): {"type": "接", "status": "warn", "label": "多侍摩×日纱位（接力）"},
        (6, 3, 8): {"type": "接", "status": "warn", "label": "多侍摩×椎月（接力）"},
        (6, 3, 9): {"type": "接", "status": "warn", "label": "多侍摩×欣子（接力）"},
        (6, 3, 10): {"type": "接", "status": "warn", "label": "多侍摩×菅彦（接力）"},
        (6, 3, 11): {"type": "接", "status": "warn", "label": "多侍摩×宫古（接力）"},
        (6, 4, 5): {"type": "M", "status": "warn", "label": "御诸×夕颜（主谋+执行）"},
        (6, 4, 6): {"type": "M", "status": "warn", "label": "御诸×雾绘（主谋+执行）"},
        (6, 4, 7): {"type": "M", "status": "warn", "label": "御诸×日纱位（主谋+执行）"},
        (6, 4, 10): {"type": "M", "status": "warn", "label": "御诸×菅彦（主谋+执行）"},
        (6, 4, 11): {"type": "M", "status": "warn", "label": "御诸×宫古（主谋+执行）"},
        (6, 5, 5): {"type": "独", "status": "ok", "label": "夕颜（单人）"},
        (6, 5, 6): {"type": "＝", "status": "ok", "label": "夕颜×雾绘（平等共谋）"},
        (6, 5, 7): {"type": "M", "status": "ok", "label": "夕颜×日纱位（主谋+执行）"},
        (6, 5, 9): {"type": "M", "status": "warn", "label": "夕颜×欣子（主谋+执行）"},
        (6, 5, 10): {"type": "＝", "status": "ok", "label": "夕颜×菅彦（平等共谋）"},
        (6, 5, 11): {"type": "＝", "status": "ok", "label": "夕颜×宫古（平等共谋）"},
        (6, 6, 6): {"type": "独", "status": "ok", "label": "雾绘（单人）"},
        (6, 6, 7): {"type": "M", "status": "ok", "label": "雾绘×日纱位（主谋+执行）"},
        (6, 6, 9): {"type": "M", "status": "warn", "label": "雾绘×欣子（主谋+执行）"},
        (6, 6, 10): {"type": "＝", "status": "ok", "label": "雾绘×菅彦（平等共谋）"},
        (6, 6, 11): {"type": "＝", "status": "ok", "label": "雾绘×宫古（平等共谋）"},
        (6, 7, 7): {"type": "独", "status": "warn", "label": "日纱位（单人）"},
        (6, 7, 8): {"type": "扮", "status": "no", "label": "日纱位×椎月（身份扮演）"},
        (6, 7, 9): {"type": "M", "status": "warn", "label": "日纱位×欣子（主谋+执行）"},
        (6, 7, 10): {"type": "M", "status": "ok", "label": "日纱位×菅彦（主谋+执行）"},
        (6, 7, 11): {"type": "M", "status": "ok", "label": "日纱位×宫古（主谋+执行）"},
        (6, 9, 10): {"type": "M", "status": "warn", "label": "欣子×菅彦（主谋+执行）"},
        (6, 9, 11): {"type": "M", "status": "warn", "label": "欣子×宫古（主谋+执行）"},
        (6, 10, 10): {"type": "独", "status": "ok", "label": "菅彦（单人）"},
        (6, 10, 11): {"type": "＝", "status": "ok", "label": "菅彦×宫古（平等共谋）"},
        (6, 11, 11): {"type": "独", "status": "ok", "label": "宫古（单人）"},
        (7, 0, 1): {"type": "M", "status": "warn", "label": "香月×木更津（主谋+执行）"},
        (7, 0, 3): {"type": "接", "status": "warn", "label": "香月×多侍摩（接力）"},
        (7, 0, 5): {"type": "证", "status": "warn", "label": "香月×夕颜（互为alibi）"},
        (7, 0, 7): {"type": "＝", "status": "warn", "label": "香月×日纱位（平等共谋）"},
        (7, 0, 11): {"type": "使", "status": "warn", "label": "香月×宫古（指使）"},
        (7, 1, 1): {"type": "独", "status": "ok", "label": "木更津（单人）"},
        (7, 1, 2): {"type": "M", "status": "warn", "label": "木更津×麦卡托（主谋+执行）"},
        (7, 1, 3): {"type": "接", "status": "warn", "label": "木更津×多侍摩（接力）"},
        (7, 1, 4): {"type": "M", "status": "warn", "label": "木更津×御诸（主谋+执行）"},
        (7, 1, 5): {"type": "M", "status": "ok", "label": "木更津×夕颜（主谋+执行）"},
        (7, 1, 6): {"type": "M", "status": "warn", "label": "木更津×雾绘（主谋+执行）"},
        (7, 1, 7): {"type": "＝", "status": "ok", "label": "木更津×日纱位（平等共谋）"},
        (7, 1, 9): {"type": "M", "status": "warn", "label": "木更津×欣子（主谋+执行）"},
        (7, 1, 10): {"type": "＝", "status": "warn", "label": "木更津×菅彦（平等共谋）"},
        (7, 1, 11): {"type": "＝", "status": "ok", "label": "木更津×宫古（平等共谋）"},
        (7, 2, 3): {"type": "接", "status": "warn", "label": "麦卡托×多侍摩（接力）"},
        (7, 2, 5): {"type": "M", "status": "warn", "label": "麦卡托×夕颜（主谋+执行）"},
        (7, 2, 7): {"type": "M", "status": "warn", "label": "麦卡托×日纱位（主谋+执行）"},
        (7, 2, 11): {"type": "M", "status": "warn", "label": "麦卡托×宫古（主谋+执行）"},
        (7, 3, 3): {"type": "designer", "status": "designer", "label": "多侍摩（单人）"},
        (7, 3, 4): {"type": "接", "status": "warn", "label": "多侍摩×御诸（接力）"},
        (7, 3, 5): {"type": "接", "status": "warn", "label": "多侍摩×夕颜（接力）"},
        (7, 3, 6): {"type": "接", "status": "warn", "label": "多侍摩×雾绘（接力）"},
        (7, 3, 7): {"type": "接", "status": "warn", "label": "多侍摩×日纱位（接力）"},
        (7, 3, 8): {"type": "接", "status": "warn", "label": "多侍摩×椎月（接力）"},
        (7, 3, 9): {"type": "接", "status": "warn", "label": "多侍摩×欣子（接力）"},
        (7, 3, 10): {"type": "接", "status": "warn", "label": "多侍摩×菅彦（接力）"},
        (7, 3, 11): {"type": "接", "status": "warn", "label": "多侍摩×宫古（接力）"},
        (7, 4, 5): {"type": "M", "status": "warn", "label": "御诸×夕颜（主谋+执行）"},
        (7, 4, 7): {"type": "M", "status": "warn", "label": "御诸×日纱位（主谋+执行）"},
        (7, 4, 11): {"type": "M", "status": "warn", "label": "御诸×宫古（主谋+执行）"},
        (7, 5, 5): {"type": "独", "status": "warn", "label": "夕颜（单人）"},
        (7, 5, 6): {"type": "M", "status": "warn", "label": "夕颜×雾绘（主谋+执行）"},
        (7, 5, 7): {"type": "M", "status": "ok", "label": "夕颜×日纱位（主谋+执行）"},
        (7, 5, 9): {"type": "M", "status": "warn", "label": "夕颜×欣子（主谋+执行）"},
        (7, 5, 10): {"type": "M", "status": "warn", "label": "夕颜×菅彦（主谋+执行）"},
        (7, 5, 11): {"type": "M", "status": "ok", "label": "夕颜×宫古（主谋+执行）"},
        (7, 6, 7): {"type": "M", "status": "warn", "label": "雾绘×日纱位（主谋+执行）"},
        (7, 6, 11): {"type": "M", "status": "warn", "label": "雾绘×宫古（主谋+执行）"},
        (7, 7, 7): {"type": "独", "status": "ok", "label": "日纱位（单人）"},
        (7, 7, 8): {"type": "扮", "status": "no", "label": "日纱位×椎月（身份扮演）"},
        (7, 7, 9): {"type": "M", "status": "warn", "label": "日纱位×欣子（主谋+执行）"},
        (7, 7, 10): {"type": "M", "status": "warn", "label": "日纱位×菅彦（主谋+执行）"},
        (7, 7, 11): {"type": "＝", "status": "ok", "label": "日纱位×宫古（平等共谋）"},
        (7, 9, 11): {"type": "M", "status": "warn", "label": "欣子×宫古（主谋+执行）"},
        (7, 10, 11): {"type": "M", "status": "warn", "label": "菅彦×宫古（主谋+执行）"},
        (7, 11, 11): {"type": "独", "status": "ok", "label": "宫古（单人）"},
    }

    # ── 查询接口 ──────────────────────────────────────────────

    def unit2d_units():
        """返回 7 个单元号列表。"""
        return sorted({k[0] for k in UNIT2D_CELLS.keys()})

    def unit2d_names():
        """返回 12 人角色名。"""
        return dict(UNIT2D_NAMES)

    def unit2d_cell(unit, a, b):
        """返回单格（a,b 自动归一化为 a<=b）；不存在返回 None。"""
        try:
            unit, a, b = int(unit), int(a), int(b)
        except (TypeError, ValueError):
            return None
        key = (unit, a, b) if a <= b else (unit, b, a)
        cell = UNIT2D_CELLS.get(key)
        return dict(cell) if cell else None

    def unit2d_cells_for_unit(unit):
        """返回指定单元的全部格子。"""
        try:
            unit = int(unit)
        except (TypeError, ValueError):
            return []
        out = []
        for (u, a, b), c in UNIT2D_CELLS.items():
            if u == unit:
                out.append(dict(c, unit=u, a=a, b=b))
        return out

    def unit2d_counts(unit):
        """返回指定单元的 ✅/⚠ 计数。"""
        cells = unit2d_cells_for_unit(unit)
        ok = sum(1 for c in cells if c.get("status") == "ok")
        warn = sum(1 for c in cells if c.get("status") == "warn")
        return {"ok": ok, "warn": warn, "total": len(cells)}

    def unit2d_solo(unit):
        """返回指定单元的对角线（单人）格。"""
        return [c for c in unit2d_cells_for_unit(unit) if c.get("a") == c.get("b")]

    def unit2d_pairs(unit):
        """返回指定单元的上三角（双人共犯）格。"""
        return [c for c in unit2d_cells_for_unit(unit) if c.get("a") != c.get("b")]

    def unit2d_kg_context(player_text, revealed_units=()):
        """AI 知识查询：玩家问"X 和 Y 在 U-N 能不能共犯"时注入。
        revealed_units＝玩家已揭示的单元集合；
        只注入 revealed 单元对应的格，未揭示的不泄露。"""
        if not player_text or not any(k in player_text for k in
          ("共犯", "搭伙", "共谋", "联手", "同谋", "一起", "合作")):
            return ""
        revealed = set(int(u) for u in (revealed_units or ()))
        rows = []
        for (u, a, b), c in UNIT2D_CELLS.items():
            if u not in revealed:
                continue
            name_a = UNIT2D_NAMES.get(a, str(a))
            name_b = UNIT2D_NAMES.get(b, str(b))
            type_name = UNIT2D_TYPE_NAMES.get(c.get("type", ""), c.get("type", ""))
            status_icon = {"ok": "✅", "warn": "⚠", "no": "❌", "designer": "●"}.get(c.get("status"), "?")
            if a == b:
                rows.append(f"{status_icon} {name_a}（单人·{type_name}）")
            else:
                rows.append(f"{status_icon} {name_a}×{name_b}（{type_name}）")
        if not rows:
            return "【共犯可行性·结构知识】你尚未揭示任何单元，继续收集线索。"
        return "【共犯可行性·结构知识】" + "；".join(rows)

    def unit2d_progress_summary():
        """渐进解锁统计。"""
        units = unit2d_units()
        total = len(UNIT2D_CELLS)
        return {
            "total_cells": total,
            "units": units,
        }

# ── 运行时状态 ──────────────────────────────────────────────────────────────
# 已揭示的单元列表（由剧情调用 unit2d_reveal_unit 添加）
default revealed_units = []
