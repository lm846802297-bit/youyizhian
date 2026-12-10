# ============================================================================
# data/presence_matrix.rpy —— 文件 22.2 在场者总表（谁在第几天能动手）
# ----------------------------------------------------------------------------
# ★ 定位：真相圣经 §6.3 文件 22 · 22.2「全时刻在场者总表」的游戏内运行时数据层。
#   按 §6.9.2.2 一等矩阵接入契约落地：
#     · 稀疏化：键 (day, person) → {status, note, evidence}；❌ 也存（排除法需要）
#     · 揭示节奏：玩家推进到第 N 天 → 解锁第 N 天整行（对齐 add_timeline_mark）
#     · 证据 token：note 挂 L 行号，格式与文件 25 完全一致
#     · 未揭示格显示「?」，绝不泄露主体/类型
# ★ 日序口径：真相圣经 §0.1 归日法（发现/事件日）。第 1 天子表行凶在前一夜深夜。
# ★ 对称性：本表按 7 案单元（U-1~U-7）组织，对齐 22.2「谁在第几天能动手」。
# ★ 与 22.2 文档差异说明：
#     · 椎月 U-1~U-5 全 ❌（D-23：被囚 20 年，无"事前"可言，R-2 不适用）
#     · 宫古 U-2 已升 ✅（D-08：她是畝傍躯体的发现人，L3561 明示在场）
#     · 多侍摩仅设计者（死于一月前），标「设」（接力型，R-1 规则）
#     · 麦卡托窗口仅 U-5/U-6（第 5 天登场、第 7 天死，16.8 已量化确认）
# ============================================================================
init -1 python:

    # 角色 ID → 显示名（与 attribution_dlc.rpy 的 ATTRIBUTION_DLC_NAMES 同源；
    # 本表独立维护一份，避免跨模块 import 依赖；仅 1/2/3/4/6/7/8/11/12 可用。
    # 5（御诸·三年前死）与 10（欣子·终章登场）在本表恒 ❌，但保留键以对齐 12 人名单。
    PRESENCE_NAMES = {
        1: "香月", 2: "木更津", 3: "麦卡托", 4: "多侍摩", 5: "御诸",
        6: "夕颜", 7: "雾绘", 8: "日纱位", 9: "椎月", 10: "欣子",
        11: "菅彦", 12: "宫古",
    }

    # 全时刻在场者总表（22.2）：键 (day, person) → 状态。
    # status: "ok"＝✅ 可动手｜"warn"＝⚠ 受限（需补丁）｜"no"＝❌ 不可（缺席/死/囚）
    #         "designer"＝多侍摩专属：仅设计者（死于一月前），不占"动手"格
    # day: **日历日**（1/3/4/5/6/7），与手帐 add_timeline_mark(day, slot) 逐日对齐。
    #   T-Table 总览归日法（真相圣经 §0.1）：
    #     日历日 1 ＝ U-1 伊都·有马（行凶在前一夜 3:00–4:00）
    #     日历日 3 ＝ U-2 畝傍（死亡窗口 10:00–10:30）
    #     日历日 4 ＝ U-3 静马（死亡窗口 0:00–1:00）＋ U-4 多侍摩开棺（同日）
    #     日历日 5 ＝ U-5 双子（死亡窗口 13:30–14:30）
    #     日历日 6 ＝ U-6 「日纱」＝椎月（凌晨 2:00）
    #     日历日 7 ＝ U-7 麦卡托·菅彦·雾绘（早晨，L8438）
    #   ⛔ 键域是 {1,3,4,5,6,7}（6 个日历日，等于手帐 TIMELINE_DAYS），不是 U-n 单元号。
    # 仅存"能动手"相关格（稀疏）；恒 ❌ 的（御诸全 ❌、欣子全 ❌、椎月 U-1~U-5 ❌）
    # 仍显式存 "no"，因为排除法需要"知道谁不在"。
    PRESENCE_MATRIX = {
        (1, 1): {"status": "no", "note": "在京都", "evidence": ["L1617"]},
        (1, 2): {"status": "no", "note": "在京都（未到场）", "evidence": ["L1617"]},
        (1, 3): {"status": "no", "note": "未登场", "evidence": []},
        (1, 4): {"status": "designer", "note": "设计者（一月前已死）", "evidence": ["R22"]},
        (1, 5): {"status": "no", "note": "三年前已死", "evidence": ["L2483"]},
        (1, 6): {"status": "ok", "note": "全程在场", "evidence": []},
        (1, 7): {"status": "ok", "note": "全程在场", "evidence": []},
        (1, 8): {"status": "ok", "note": "全程在场（身份位）", "evidence": []},
        (1, 9): {"status": "no", "note": "地牢（被囚 20 年）", "evidence": ["L8366"]},
        (1, 10): {"status": "no", "note": "终章登场", "evidence": []},
        (1, 11): {"status": "ok", "note": "全程在场", "evidence": []},
        (1, 12): {"status": "warn", "note": "定时装置（非共谋）", "evidence": ["L3561"]},
        (3, 1): {"status": "ok", "note": "全程在场", "evidence": []},
        (3, 2): {"status": "ok", "note": "全程在场", "evidence": []},
        (3, 3): {"status": "no", "note": "未登场", "evidence": []},
        (3, 4): {"status": "designer", "note": "设计者", "evidence": ["R22"]},
        (3, 5): {"status": "no", "note": "三年前已死", "evidence": ["L2483"]},
        (3, 6): {"status": "ok", "note": "全程在场", "evidence": []},
        (3, 7): {"status": "ok", "note": "全程在场", "evidence": []},
        (3, 8): {"status": "ok", "note": "全程在场（身份位）", "evidence": []},
        (3, 9): {"status": "no", "note": "地牢（被囚 20 年）", "evidence": ["L8366"]},
        (3, 10): {"status": "no", "note": "终章登场", "evidence": []},
        (3, 11): {"status": "ok", "note": "全程在场", "evidence": []},
        (3, 12): {"status": "ok", "note": "发现人（L3561）", "evidence": ["L3561"]},
        (4, 1): {"status": "ok", "note": "全程在场", "evidence": []},
        (4, 2): {"status": "warn", "note": "开棺后傍晚入山（L5461）", "evidence": ["L5461"]},
        (4, 3): {"status": "no", "note": "未登场", "evidence": []},
        (4, 4): {"status": "designer", "note": "设计者（U-4 开棺本单元●）", "evidence": ["L5457"]},
        (4, 5): {"status": "no", "note": "三年前已死", "evidence": ["L2483"]},
        (4, 6): {"status": "ok", "note": "第一发现人（静马，L4739）", "evidence": ["L4739"]},
        (4, 7): {"status": "ok", "note": "全程在场", "evidence": []},
        (4, 8): {"status": "ok", "note": "全程在场（身份位）", "evidence": []},
        (4, 9): {"status": "no", "note": "地牢（被囚 20 年）", "evidence": ["L8366"]},
        (4, 10): {"status": "no", "note": "终章登场", "evidence": []},
        (4, 11): {"status": "ok", "note": "全程在场", "evidence": []},
        (4, 12): {"status": "warn", "note": "定时装置（非共谋，L3561）", "evidence": ["L3561"]},
        (5, 1): {"status": "ok", "note": "全程在场", "evidence": []},
        (5, 2): {"status": "no", "note": "已离城", "evidence": []},
        (5, 3): {"status": "ok", "note": "本日登场（L5485）", "evidence": ["L5485"]},
        (5, 4): {"status": "designer", "note": "设计者", "evidence": ["R22"]},
        (5, 5): {"status": "no", "note": "三年前已死", "evidence": ["L2483"]},
        (5, 6): {"status": "ok", "note": "全程在场", "evidence": []},
        (5, 7): {"status": "ok", "note": "全程在场", "evidence": []},
        (5, 8): {"status": "ok", "note": "全程在场（身份位）", "evidence": []},
        (5, 9): {"status": "no", "note": "地牢（被囚 20 年）", "evidence": ["L8366"]},
        (5, 10): {"status": "no", "note": "终章登场", "evidence": []},
        (5, 11): {"status": "ok", "note": "全程在场", "evidence": []},
        (5, 12): {"status": "ok", "note": "全程在场", "evidence": []},
        (6, 1): {"status": "ok", "note": "全程在场", "evidence": []},
        (6, 2): {"status": "no", "note": "未归", "evidence": []},
        (6, 3): {"status": "ok", "note": "主持集会（L6580）", "evidence": ["L6580"]},
        (6, 4): {"status": "designer", "note": "设计者", "evidence": ["R22"]},
        (6, 5): {"status": "no", "note": "三年前已死", "evidence": ["L2483"]},
        (6, 6): {"status": "ok", "note": "全程在场", "evidence": []},
        (6, 7): {"status": "ok", "note": "全程在场", "evidence": []},
        (6, 8): {"status": "warn", "note": "本单元死者位", "evidence": ["L6430"]},
        (6, 9): {"status": "no", "note": "本单元死者", "evidence": ["L6430"]},
        (6, 10): {"status": "no", "note": "终章登场", "evidence": []},
        (6, 11): {"status": "ok", "note": "全程在场", "evidence": []},
        (6, 12): {"status": "ok", "note": "全程在场", "evidence": []},
        (7, 1): {"status": "no", "note": "咖啡馆（L8438）", "evidence": ["L8438"]},
        (7, 2): {"status": "ok", "note": "第 7 天归来", "evidence": []},
        (7, 3): {"status": "no", "note": "本单元死者", "evidence": ["L7616"]},
        (7, 4): {"status": "designer", "note": "设计者", "evidence": ["R22"]},
        (7, 5): {"status": "no", "note": "三年前已死", "evidence": ["L2483"]},
        (7, 6): {"status": "warn", "note": "互证（与香月同行）", "evidence": ["L8438"]},
        (7, 7): {"status": "no", "note": "本单元死者", "evidence": ["L8204"]},
        (7, 8): {"status": "ok", "note": "全程在场（身份位）", "evidence": []},
        (7, 9): {"status": "no", "note": "已死（第 6 天）", "evidence": ["L6430"]},
        (7, 10): {"status": "no", "note": "终章登场", "evidence": []},
        (7, 11): {"status": "no", "note": "本单元死者", "evidence": ["L7590"]},
        (7, 12): {"status": "ok", "note": "全程在场", "evidence": []},
    }

    # ── 查询接口 ──────────────────────────────────────────────

    def presence_cell(day, person):
        """返回 (day, person) 单格；不存在返回 None。"""
        try:
            key = (int(day), int(person))
        except (TypeError, ValueError):
            return None
        cell = PRESENCE_MATRIX.get(key)
        return dict(cell) if cell else None

    def presence_day_cells(day):
        """返回第 day 天整行（12 人）；缺失的 person 补 "no"。"""
        out = {}
        for p in range(1, 13):
            c = PRESENCE_MATRIX.get((int(day), p))
            out[p] = dict(c) if c else {"status": "no", "note": "无记录", "evidence": []}
        return out

    def presence_actionable(day, min_status="ok"):
        """返回第 day 天可动手的角色 ID 列表。
        min_status="ok" 只取 ✅；"ok_warn" 取 ✅+⚠；排除多侍摩（designer 不占动手格）。"""
        cells = presence_day_cells(day)
        ok_set = {"ok", "warn"} if min_status == "ok_warn" else {"ok"}
        return sorted(p for p, c in cells.items()
                      if c.get("status") in ok_set)

    def presence_absent(day):
        """返回第 day 天不在场（❌）的角色 ID 列表（排除法核心）。"""
        cells = presence_day_cells(day)
        return sorted(p for p, c in cells.items()
                      if c.get("status") == "no" and int(p) != 5)

    def presence_kg_context(player_text, current_day=1):
        """AI 知识查询：按角色日期过滤；仅注入玩家已推进到的日（未揭示的日后行不泄露）。
        返回文本块；玩家未问"在场/动手/排除"类关键词时返回空串。"""
        if not player_text or not any(k in player_text for k in
                                      ("在场", "动手", "排除", "谁可以", "谁不能", "不在场")):
            return ""
        # 玩家只看到 current_day 及之前已发生的行（揭示节奏对齐 add_timeline_mark）。
        # 未推进到的日：不泄露"谁会在那天动手"（那是剧透）。
        days = sorted({d for (d, _p) in PRESENCE_MATRIX})
        shown = [d for d in days if d <= int(current_day or 1)]
        rows = []
        for d in shown:
            ok = presence_actionable(d, "ok_warn")
            no = presence_absent(d)
            if ok or no:
                ok_txt = "、".join(PRESENCE_NAMES.get(p, str(p)) for p in ok) if ok else "—"
                no_txt = "、".join(PRESENCE_NAMES.get(p, str(p)) for p in no) if no else "—"
                rows.append("第 %d 天：可动手 %s；不在场 %s" % (d, ok_txt, no_txt))
        if not rows:
            return ""
        return "【在场者总表·排除法数据】" + "；".join(rows)
