# ============================================================================
# systems/memory_reconstruction.rpy —— 记忆重构引擎（2026-09-21）
# DLC Feature 3
# ============================================================================
# 功能：玩家把一组记忆碎片**排成序**，还原一段时序。
#   与 DLC 1 手帐推理链的分工：
#     · 推理链 rc_*：从池中**选** N 条 → 判定面是**集合**是否命中
#     · 本系统 mr_*：把 M 片**排**成序 → 判定面是**顺序**是否自洽
#   故 order_matters 在本系统恒为真——顺序就是判定本体。
#
# 判定：保序对比例（concordance）而非精确匹配。
#   5-7 片精确排列的组合数是 120-5040，精确匹配会让玩家反复失败；
#   保序比让「差一点」有反馈（追记追问），又不泄露答案。
#
# 接口对齐 DLC 1（systems/reasoning_system.rpy）：
#   复用 has() / add_clue() / current_layer() / add_investigation_exp()，
#   ⛔ 不重复定义，不新增平行状态机。
#
# 纪律：
#   · 零分母——concordance 值只进返回 dict 供探针验算，UI 禁止显示
#   · 静默失败·无惩罚——可无限重试，失败计数 mr_attempts 不进任何 UI
#   · C.3b 追记纪律——hint 只问不答，不点名任何一片的位置
#   · 幂等——mr_record 同场景重复调用不重复发奖
# ============================================================================

# ---- 完成状态（run state，随存档回退）----
default completed_memory_scenarios = set()

# ---- 失败/尝试计数（内部统计；⛔ 不进 UI，零分母）----
default mr_attempts = {}

# ---- 通知标记（新满足条件时置位，剧本检查）----
default mr_pending_notify = False

# ---- 上次巡检时的可用场景快照（基线=空集；首次巡检即发现即通知）----
default _mr_prev_available = set()


init python:
    # ==========================================================
    # 配置读取
    # ==========================================================
    def mr_scenario_meta(sid):
        """取场景配置（不存在返回 None）。"""
        return MEMORY_SCENARIOS.get(sid)

    def mr_display_name(sid):
        """场景显示名（UI / 通知用）。"""
        cfg = MEMORY_SCENARIOS.get(sid, {})
        return cfg.get("name", sid)

    def mr_fragment_ids(sid):
        """场景全部碎片 ID（**引擎内部用**，按 fragments 配置书写序）。
        ⚠ 书写序已被故意打乱（各场景 concordance 0.30–0.33，非真值序），
        ⛔ UI 不要调用本函数——返回值里带 id 就会把顺序语义搬上屏。"""
        cfg = MEMORY_SCENARIOS.get(sid)
        if cfg is None:
            return []
        return [f.get("id") for f in cfg.get("fragments", [])]

    def mr_fragment_lines(sid):
        """UI 安全视图：只给 line 文本，**顺序＝数据书写序（故意乱序）**。
        ⛔ 剔除 anchor / src / id——三者任一上屏都等于摊牌：
            · anchor 是真值时刻
            · id 是「字母+连续数字」，字母序升序 ≈ 真值序（09-22 三层泄漏面）
        返回 list[str]。M4 的排序 UI 必须只从本函数取内容渲染卡片。"""
        cfg = MEMORY_SCENARIOS.get(sid)
        if cfg is None:
            return []
        return [f.get("line", "") for f in cfg.get("fragments", [])]

    def mr_line_index(sid):
        """line → id 反查表（引擎内部用；⛔ UI 勿用）。
        ⛔ 依赖「同一场景内 line 互不重复」——探针块 1 有断言守着。"""
        cfg = MEMORY_SCENARIOS.get(sid)
        if cfg is None:
            return {}
        out = {}
        for f in cfg.get("fragments", []):
            _ln = f.get("line", "")
            if _ln:
                out[_ln] = f.get("id")
        return out

    def mr_derivation(sid):
        return (MEMORY_SCENARIOS.get(sid) or {}).get("derivation", "")

    def mr_hint(sid):
        return (MEMORY_SCENARIOS.get(sid) or {}).get(
            "hint", "（有几点钟，是不会说谎的。）")

    # ==========================================================
    # 门控（层 + 周目 + 前置线索）
    # ==========================================================
    def mr_requirements_met(sid):
        """前置条件全检：层门 + 周目门 + 前置线索。
        ⛔ 不检查是否已完成（调用方自行判定）。零分母：不暴露缺几条。"""
        cfg = MEMORY_SCENARIOS.get(sid)
        if cfg is None:
            return False
        if cfg.get("layer", 1) > current_layer():
            return False
        if cfg.get("week_lock", 1) > int(getattr(store, "week_count", 1)):
            return False
        for c in cfg.get("requires_clues", []):
            if not has(c):
                return False
        return True

    def mr_is_completed(sid):
        return sid in completed_memory_scenarios

    def mr_is_available(sid):
        """该场景当前可重构（条件满足且未完成）。"""
        if mr_is_completed(sid):
            return False
        return mr_requirements_met(sid)

    def mr_available_ids():
        """当前可重构的场景 ID 列表。"""
        return [sid for sid in MEMORY_SCENARIOS if mr_is_available(sid)]

    def mr_pending_count():
        """可重构的场景数（页签存在性判断用，不向 UI 暴露分数）。"""
        return len(mr_available_ids())

    def mr_has_any():
        """手帐「重构」页签是否出现（至少一个可重构或已完成）。"""
        if completed_memory_scenarios:
            return True
        return mr_pending_count() > 0

    # ==========================================================
    # 保序对度量（核心判定）
    # ==========================================================
    def mr_concordance(arrangement, canonical):
        """arrangement 相对 canonical 的保序对比例。
        返回 (fraction, exact)：fraction∈[0,1]，exact=fraction==1.0。
        ⛔ fraction 仅供探针验算，UI 禁止显示（零分母）。"""
        ids_c = list(canonical)
        n = len(ids_c)
        if n == 0:
            # ⛔ 空 canonical 绝不算 exact：数据残缺（0 片碎片）必须判不通过，
            #    不能让"空对空"的空真命题静默过关（探针块 3 有断言守着）
            return (0.0, False)
        if n < 2:
            # 单片：无保序对可比，按长度是否一致判定（1.0 / 0.0）
            return (1.0 if n == len(arrangement) else 0.0,
                    n == len(arrangement))
        rank_c = dict((fid, i) for i, fid in enumerate(ids_c))
        total = n * (n - 1) // 2
        concordant = 0
        for i in range(len(arrangement)):
            a = arrangement[i]
            if a not in rank_c:
                continue
            for j in range(i + 1, len(arrangement)):
                b = arrangement[j]
                if b not in rank_c:
                    continue
                if rank_c[a] < rank_c[b]:
                    concordant += 1
        return (concordant / float(total), concordant == total)

    def mr_concordance_best(arrangement, canonical_orders):
        """多解支持：对每种被接受的排列各算一次，取最优。
        任一解完全命中 → (1.0, True)。
        为「原作确实没给先后」的场景留路（两种排法都算对）。"""
        best = 0.0
        for co in canonical_orders:
            frac, exact = mr_concordance(arrangement, co)
            if exact:
                return (1.0, True)
            if frac > best:
                best = frac
        return (best, False)

    # ==========================================================
    # 完成记录（幂等发放奖励）
    # ==========================================================
    def mr_record(sid):
        """完成一个重构场景：幂等发放奖励并返回成功载荷。
        首完成发奖；重复提交只回读结论（与 DLC 1 rc_try_complete 同型）。"""
        cfg = MEMORY_SCENARIOS.get(sid) or {}
        _first = sid not in completed_memory_scenarios
        completed_memory_scenarios.add(sid)

        _exp = int(cfg.get("reward_exp", 0))
        _reward = cfg.get("reward_clue")
        if _first:
            if _exp > 0:
                add_investigation_exp(_exp)
            if _reward:
                add_clue(_reward)
            persistent.total_memory_scenarios_completed = (
                int(getattr(persistent, "total_memory_scenarios_completed", 0) or 0) + 1)

        return {
            "verdict": "exact",
            "success": True,
            "scenario_id": sid,
            "name": cfg.get("name", ""),
            "derivation": cfg.get("derivation", ""),
            "reward_clue": _reward,
            "reward_exp": _exp if _first else 0,
            "first_time": _first,
            "difficulty": cfg.get("difficulty", 1),
        }

    # ==========================================================
    # 提交判定（唯一入口）
    # ==========================================================
    def mr_try_arrange(sid, arrangement):
        """玩家提交一组排列，判定是否自洽。
        返回 {"verdict": "exact"|"partial"|"failed"|"invalid",
               "success": bool, "message": str, ...}
        · exact   → 完全命中任一 canonical_orders，发奖
        · partial → 保序比 >= concordance_hint 且已失败过 ≥1 次 → 投追记追问
        · failed  → 保序比不足 → 定性否定，不报比例
        · invalid → 数量不符 / 场景不存在 / 已完成 / 前置不齐"""
        cfg = MEMORY_SCENARIOS.get(sid)
        if cfg is None:
            return {"verdict": "invalid", "success": False,
                    "message": "（这段记忆，不在手帐里。）"}
        if mr_is_completed(sid):
            return {"verdict": "invalid", "success": False,
                    "message": "（这段记忆，已经排过了。）"}

        ids = mr_fragment_ids(sid)
        picked = [fid for fid in arrangement if fid in ids]

        # 零分母：数量不符不报「差几片」
        if len(picked) != len(ids) or len(picked) < 2:
            return {"verdict": "invalid", "success": False,
                    "message": "（这些碎片，还凑不成一段完整的记忆。）"}

        # 前置不齐 → 静默不判定（不暴露缺哪一条）
        if not mr_requirements_met(sid):
            return {"verdict": "invalid", "success": False,
                    "message": "（这段记忆，还缺几样东西。）"}

        frac, exact = mr_concordance_best(picked, cfg.get("canonical_orders", []))

        if exact:
            mr_attempts[sid] = mr_attempts.get(sid, 0) + 1
            return mr_record(sid)

        # 失败计数（内部；第 2 次起才投放追问，避免一错就提示）
        mr_attempts[sid] = mr_attempts.get(sid, 0) + 1
        _th = float(cfg.get("concordance_hint", 0.5))
        if frac >= _th and mr_attempts[sid] >= 2:
            return {
                "verdict": "partial",
                "success": False,
                "concordance": frac,   # 仅供探针验算，UI 禁止显示
                "message": mr_hint(sid),
            }
        return {
            "verdict": "failed",
            "success": False,
            "concordance": frac,       # 仅供探针验算，UI 禁止显示
            "message": "（这些碎片，拼不成同一段记忆。）",
        }

    # ==========================================================
    # 提交判定（line 版入口 —— M4 UI 专用）
    # ==========================================================
    def mr_try_arrange_lines(sid, lines):
        """UI 只看得见 line、看不见 id，所以它提交回来的也是 line。
        本函数把 line 反查成 id 后再走 mr_try_arrange 的全部判定逻辑
        （集合去重、数量校验、门控、保序比、发奖——一处不改）。

        ⚠ 为什么必须走这里而不是让 UI 摸 id：mr_fragment_lines 是唯一对 UI
          开放的取数口，返回值里没有 id。UI 想拿到 id 只能自己从数据里读，
          那就把泄漏面重新打开了。这里做收口。
        · 未知 line（不在本场景内）→ 静默丢弃，按实际凑到的片数判定
        · 重复 line → 去重（同一句不可能占两个位置）
        """
        idx = mr_line_index(sid)
        ids = []
        for _ln in (lines or []):
            _fid = idx.get(_ln)
            if _fid and _fid not in ids:
                ids.append(_fid)
        return mr_try_arrange(sid, ids)

    # ==========================================================
    # 剧本触发器（对齐 DLC 1 rc_check_all_newly_available）
    # ==========================================================
    def mr_check_all_newly_available():
        """巡检全部场景，若有新满足条件的 → 置通知位。
        基线=default 空集（首次巡检即发现即通知）。
        返回新增可重构的场景数（0 表示无新增）。"""
        _now = set(mr_available_ids())
        _prev = set(store._mr_prev_available)
        store._mr_prev_available = _now
        _new = _now - _prev
        if _new:
            store.mr_pending_notify = True
        return len(_new)


    # ---- 持久化（⚠ persistent 惰性属性可能已存在但为 None → 规范化）----
    if not (getattr(persistent, "total_memory_scenarios_completed", 0) or 0):
        persistent.total_memory_scenarios_completed = 0
