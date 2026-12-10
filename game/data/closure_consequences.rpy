# ============================================================================
# data/closure_consequences.rpy —— #3 结案后果数据层
# ----------------------------------------------------------------------------
# ★ 需求：报告 §三·四（#3 结案后果 P2）—— 玩家写完结案文书后"世界会回应他的
#   判断"。现状：layer_closure_report.rpy open_closure_report 提交回调后"世界不变"
#   （报告 L279：文书成了作文不是判决）。本表补 Pentiment 式"代价"现象层。
# ★ 分叉键：活跃层 L1/L3/L4/L5（L6 无活跃入口·manor.rpy:476）。键 = "<层>:<分叉值>"，
#   分叉值 = closure_answers 里该 field 的选中值（人名/身份/纯现象）。
#
# 🔴🔴 三条铁律（缺一条即退回"作文"，宪法席 §C 一票否决清单全部执行）：
#   ① ⛔ 只写现象零评价（宪法 C4）——不许出现"你错了/判断很准/可惜不是他"任一类。
#      报告 C-6 方向写反：只写现象是**合宪安全解**，违宪的是它的反面（夹带评价）。
#   ② ⛔ 不给正确答案作对照（宪法 C6+C1）——永不告知，E6 收据后不补"其实真凶是 X"。
#   ③ 🔴 判据 35le：不给已死/缺席角色写"第二天反应"。**数据层直接禁止** focus 指向
#      status=="no"（宪法席 §C-4），presence_matrix 校验仅第二道网（checker 写期扫）。
#
# ⭐ "ok ≠ 可写反应"（叙事席 B 表裁定）：ok 角色允许**现象层后果**（环境/物件/旁人
#   动作），⛔ 不写该角色本人表情/语气/表态（变相递线索违 C-5）。缺席/已死选项给
#   **纯氛围**（风雨光声），不给该角色相关物。
#
# ★ focus 字段：该条后果聚焦的角色名（对应 PRESENCE_NAMES），None=不指名（纯氛围）。
#   数据写入时凡 focus 命中 PRESENCE_MATRIX[(day,person)].status=="no" ⇒ 该键不创建。
# ============================================================================
init python:

    # 各层后果表：键 "<层>:<分叉值>"，分叉值须与 CLOSURE_REPORT_DATA fields options 逐字对齐
    CLOSURE_CONSEQUENCES = {

        # ── L1（d1b 章末，日历日 1）───────────────────────────────
        # fields cause_of_death/beheading_meaning/locked_room_guess 均无人物分叉
        # ⇒ L1 不设人物后果键，只走兜底纯现象
        # ⛔ 木更津 p2 d1"在京都（未到场）"：若未来启用木更津分叉，给纯氛围不给相关物

        # ── L3（第九章 N3 表决前，日历日 3）───────────────────────
        # true_culprit fields options=[日纱婆婆, 雾绘, 麦卡托, 香月]
        # ⛔ 麦卡托 p3 d3"未登场"（status=no）⇒ 不创建 L3:麦卡托 键（数据层禁止）
        "L3:雾绘": {
            "focus": "雾绘",  # p7 d3 ok，但 ok≠可写本人反应
            "lines": [
                "礼拜堂的长椅上，多了一道被指甲划过的浅痕。",
                "烛火摇了一下，没人去扶。",
            ],
        },
        "L3:香月": {
            "focus": "香月",  # p1 d3 ok
            "lines": [
                "走廊尽头那盏灯，在你合上笔的时候灭了。",
            ],
        },
        "L3:日纱婆婆": {
            "focus": None,  # 日纱位 p8 d3 ok 但身份位高危（evidence_present.rpy:390 纪律）
            # ⇒ 不写日纱本人任何现象，纯氛围
            "lines": [
                "那条走廊的灯，照旧亮到了天明。",
            ],
        },

        # ── L4（第十章 n4_correct 升层后，约日历日 4）──────────────
        # identity_replacement options=[没有这种事, 日纱其实是椎月, 雾绘其实是加奈绘, 香月不是香月]
        # ⛔ 日纱其实是椎月：椎月 p9 d4"地牢（被囚20年）"status=no ⇒ 不创建该键（数据层禁止）
        # ⛔ 雾绘其实是加奈绘：加奈绘表外无键＋雾绘 p7 d7 亡 ⇒ 不创建该键
        "L4:香月不是香月": {
            "focus": "香月",  # p1 d4 ok，但 ok≠可写本人反应（现象层环境）
            "lines": [
                "香月把茶杯转了半圈，没有喝。",
            ],
        },
        "L4:没有这种事": {
            "focus": None,  # 玩家未指名任何人
            "lines": [
                "窗外的风停了，屋里只剩笔尖划过纸的声响。",
            ],
        },

        # ── L5（二周目伪结局后，日历日 7+）───────────────────────
        # narrator_truth 走批注总览（无 fields 四选一），本表不设 L5 人物分叉
        # ⇒ L5 后果挂批注总览层（见工程席 A-1 L341 l5_annotation_overview），本文件不覆盖

        # ── L6（无活跃入口·manor.rpy:476）───────────────────────
        # your_choice options=[木更津, 麦卡托, 香月, 你自己]
        # ⛔ L6 不在正典流程（收据屏即终点）⇒ 全部不创建（数据层禁止）
        # 若未来启用 L6：木更津 p2 d7"归来"=ok，麦卡托 p3 d7"亡"=no，
        #   香月 p1 d7"咖啡馆"=no（缺席·不在屏），你自己=focus None
    }

    # 兜底：任何层无指名/未匹配分叉时的纯现象
    CLOSURE_CONSEQUENCE_FALLBACK = {
        "focus": None,
        "lines": [
            "窗外的天光，不知什么时候换了色。",
        ],
    }

    def closure_consequence_lines(layer_key, selected_value):
        """纯函数：查 "<层>:<分叉值>" → CLOSURE_CONSEQUENCES.get → FALLBACK。
        无副作用，可在无栈环境直测（工程席 D 探针要求）。
        @param layer_key: "L1"/"L3"/... （不传层号前缀，由调用方拼键）
        @param selected_value: 玩家选中的 field value（如 "香月"）
        @return list[str] 现象句列表
        """
        import renpy.store as store
        ccs = store.CLOSURE_CONSEQUENCES
        key = "%s:%s" % (layer_key, selected_value)
        entry = ccs.get(key, None)
        if entry is None:
            return store.CLOSURE_CONSEQUENCE_FALLBACK["lines"]
        return entry.get("lines", store.CLOSURE_CONSEQUENCE_FALLBACK["lines"])

    def closure_consequence_focus(layer_key, selected_value):
        """查 focus（人名/None），供写期 lint 与未来扩展用。"""
        import renpy.store as store
        ccs = store.CLOSURE_CONSEQUENCES
        key = "%s:%s" % (layer_key, selected_value)
        entry = ccs.get(key, None)
        if entry is None:
            return None
        return entry.get("focus", None)

