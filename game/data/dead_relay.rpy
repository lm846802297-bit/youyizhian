# ============================================================================
# data/dead_relay.rpy —— 文件 22.4 死者接力矩阵（后案死者 → 前案凶手）
# ----------------------------------------------------------------------------
# ★ 定位：真相圣经 §6.3 文件 22 · 22.4「死者接力矩阵」的游戏内运行时数据层。
#   按 §6.9.2.3 一等矩阵接入契约落地：
#     · 稀疏化：键 (later_case, earlier_day) → {status, evidence}；只存 ✅/designer
#     · 揭示节奏：玩家揭示 earlier_day 对应案件真相 → 该格解锁；未揭示显示「?」
#     · 证据 token：designer 格挂 R22（多侍摩生前布置）；ok 格随前案证据
#     · Q3/P4 联动：Q3（接力）/ P4（设计者）解锁时自动点亮对应格
# ★ 与 11.3 上三角的分工：11.3 是"共犯潜力"（生者搭伙），本表是"时间反演轴"
#   （后死者生前也是前案凶手候选）——二者可能同格但含义不同（§25.1 方法论）。
# ★ 键语义：later_case＝后案号（2=畝傍案/日历日3，3=静马案/日历日4，
#   4=多侍摩开棺/日历日4，7=U-7 三死者/日历日7）；earlier_day＝前案日历日。
# ============================================================================
init -1 python:

    # 后案号 → 死者显示名（12 人编号里没有死者接力位，单独维护）
    DEAD_RELAY_LATER_NAMES = {
        2: "畝傍", 3: "静马", 4: "多侍摩", 7: "U-7 死者（麦卡托/菅彦/雾绘）",
    }
    # 前案日历日 → 案件显示名
    DEAD_RELAY_EARLIER_NAMES = {
        1: "U-1（伊都·有马）", 3: "U-2（畝傍）", 4: "U-3（静马）",
        5: "U-5（双子）", 6: "U-6（日纱＝椎月）",
    }

    # 22.4 死者接力矩阵（生成器 gen_dead_relay.py 维护，勿手改）
    DEAD_RELAY_EDGES = {
        (2, 1): {"status": "ok", "evidence": []},
        (3, 1): {"status": "ok", "evidence": []},
        (3, 3): {"status": "ok", "evidence": []},
        (4, 1): {"status": "designer", "evidence": ["R22"]},
        (4, 3): {"status": "designer", "evidence": ["R22"]},
        (4, 4): {"status": "designer", "evidence": ["R22"]},
        (4, 5): {"status": "designer", "evidence": ["R22"]},
        (4, 6): {"status": "designer", "evidence": ["R22"]},
        (7, 1): {"status": "ok", "evidence": []},
        (7, 3): {"status": "ok", "evidence": []},
        (7, 4): {"status": "ok", "evidence": []},
        (7, 5): {"status": "ok", "evidence": []},
        (7, 6): {"status": "ok", "evidence": []},
    }

    # ── 查询接口 ──────────────────────────────────────────────

    def dead_relay_later_names():
        return dict(DEAD_RELAY_LATER_NAMES)

    def dead_relay_earlier_names():
        return dict(DEAD_RELAY_EARLIER_NAMES)

    def dead_relay_cells(later_case=None):
        """返回全部接力格；可按后案号过滤。键归一化为 int。"""
        out = []
        for (later, earlier), c in DEAD_RELAY_EDGES.items():
            if later_case is not None and int(later) != int(later_case):
                continue
            out.append(dict(c, later_case=later, earlier_day=earlier))
        return out

    def dead_relay_player_cells(revealed_days=()):
        """玩家屏：只返回前案日已被玩家揭示（store.timeline_marks 埋点）的接力格。

        与 dead_relay_kg_context 同一口径；未揭示前案不显示——避免开局全量
        泄露「U-6（日纱＝椎月）」身份、U-7 三死者名与时间反演结构。
        """
        rev = set(int(c) for c in (revealed_days or ()))
        out = []
        for (later, earlier), c in DEAD_RELAY_EDGES.items():
            if int(earlier) not in rev:
                continue
            out.append(dict(c, later_case=later, earlier_day=earlier))
        return out

    def dead_relay_covers(later_case, earlier_day):
        """后案死者能否覆盖前案（该格是否 ✅/designer）。"""
        try:
            key = (int(later_case), int(earlier_day))
        except (TypeError, ValueError):
            return False
        cell = DEAD_RELAY_EDGES.get(key)
        return bool(cell and cell.get("status") in ("ok", "designer"))

    def dead_relay_kg_context(player_text, revealed_cases=()):
        """AI 知识查询：玩家问"死者能不能是前案凶手/接力"时注入。
        revealed_cases＝玩家已揭示的案件集合（如 {1, 3}）；
        只注入 revealed 案件对应的接力格，未揭示的前案不泄露。"""
        if not player_text or not any(k in player_text for k in
                                      ("死者", "接力", "后死者", "前案凶手", "生前布置")):
            return ""
        revealed = set(int(c) for c in (revealed_cases or ()))
        rows = []
        for (later, earlier), c in DEAD_RELAY_EDGES.items():
            if earlier not in revealed:
                continue
            later_name = DEAD_RELAY_LATER_NAMES.get(later, str(later))
            earlier_name = DEAD_RELAY_EARLIER_NAMES.get(earlier, str(earlier))
            if c.get("status") == "designer":
                rows.append("%s（仅设计者，%s）" % (later_name, earlier_name))
            else:
                rows.append("%s 可覆盖 %s" % (later_name, earlier_name))
        if not rows:
            return "【死者接力·结构知识】你尚未揭示任何前案的真相，无法核对接力关系。"
        return "【死者接力·结构知识】" + "；".join(rows)
