# ============================================================
# 手帐推理链系统 - 核心逻辑（2026-09-21 重写适配真实接口）
# DLC Feature
# ============================================================
# 功能：弹丸论破式线索连接推理
# 玩家从已解锁线索中按序选择 N 条，构成推理链 → 推导出新结论，
# 解锁新线索（C_ 注册表）+ 经验值。
#
# ⚠ 2026-09-21 Playtest 修复（原版无法运行）：
#   · unlock_clue / gain_experience / is_clue_unlocked 均不存在 → 改用
#     has() / add_clue() / add_investigation_exp()（本文件补定义）
#   · current_layer 是函数不是变量 → current_layer()
#   · week_count 是 store 变量 → store.week_count（getattr 兜底）
# ============================================================

# ---- 推理链完成状态（存内）----
default completed_reasoning_chains = set()

# ---- 推理链尝试记录（统计用）----
default reasoning_chain_attempts = {}

# ---- 推理链通知标记（新满足条件时置位，剧本检查）----
default rc_pending_notify = False

# ---- 上次巡检时的可用链快照（基线=空集；首次巡检即发现即通知）----
default _rc_prev_available = set()

init python:
    # ==========================================================
    # 兼容包装：经验系统（此前全项目只有调用没有定义）
    #   d3/d4_contradictions、hidden_contradictions 亦复用此函数。
    # ==========================================================
    def add_investigation_exp(n):
        """累计推理经验（幂等；store 级，随存档）。"""
        _cur = int(getattr(store, "investigation_exp", 0))
        store.investigation_exp = _cur + int(n)

    # ==========================================================
    # 兼容包装：解锁线索（与 add_clue 同义；隐名）
    #   d3_contradictions / d4_contradictions 剧本内直接调用。
    # ==========================================================
    def unlock_clue(cid, title=None, text=None, category=None, silent=False):
        """解锁一条线索（幂等包装，见 flags.add_clue）。"""
        add_clue(cid, title=title, text=text, category=category, silent=silent)

    # 兼容别名：推理链触发器历史引用 has_clue
    def has_clue(cid):
        return has(cid)

    # ==========================================================
    # 推理链引擎（真实接口版）
    # ==========================================================

    def rc_chain_meta(cid):
        """取推理链配置（不存在返回 None）。"""
        return REASONING_CHAINS.get(cid)

    def rc_chain_requirements_met(cid):
        """前置条件全检：层级 + 周目 + 线索。
        ⛔ 不检查是否已完成（调用方自行判定）。零分母：不暴露缺几条。"""
        cfg = REASONING_CHAINS.get(cid)
        if cfg is None:
            return False
        # 层级门控
        if cfg.get("layer", 1) > current_layer():
            return False
        # 周目门控（store 级，缺省 1）
        if cfg.get("week_lock", 1) > int(getattr(store, "week_count", 1)):
            return False
        # 前置线索全部持有
        for c in cfg.get("required_clues", []):
            if not has(c):
                return False
        return True

    def rc_is_available(cid):
        """该推理链当前可推理（条件满足且未完成）。"""
        if cid in completed_reasoning_chains:
            return False
        return rc_chain_requirements_met(cid)

    def rc_available_ids():
        """当前可推理的推理链 ID 列表（未完成 + 条件满足）。"""
        return [cid for cid in REASONING_CHAINS if rc_is_available(cid)]

    def rc_pending_count():
        """可推理的推理链条数（页签存在性判断用，不向 UI 暴露分数）。"""
        return len(rc_available_ids())

    def rc_has_any():
        """手帐「推理链」页签是否出现（至少一条可推理或已完成）。"""
        if completed_reasoning_chains:
            return True
        return rc_pending_count() > 0

    def rc_try_complete(cid, selected_clues):
        """玩家提交一组线索，验证是否构成该推理链。
        成功 → 发放奖励（幂等：仅首完成发一次）并返回结论 dict；
        失败 → 返回 failure dict（含提示）。
        返回: {"success": bool, "conclusion": str, "reward_clue": str,
               "reward_exp": int, "message": str}"""
        cfg = REASONING_CHAINS.get(cid)
        if cfg is None:
            return {"success": False, "message": "（这条推理链不存在。）"}
        if cid in completed_reasoning_chains:
            return {"success": False, "message": "（这条推理链，已经得出了结论。）"}

        # 提交时重检层级、周目与持有线索，不相信已打开面板的旧状态。
        if not rc_chain_requirements_met(cid):
            return {"success": False, "message": "（现在还不能完成这条推理。）"}

        required = list(cfg.get("required_clues", []))
        picked = [c for c in selected_clues if has(c)]

        # 数量不符 → 失败（不暴露差几条，零分母）
        if len(picked) != len(required) or len(picked) < 2:
            return {"success": False, "message": "（这些线索，还拼不成一条完整的链。）"}

        chosen_order = picked

        # 顺序敏感：必须与所需顺序一致
        if cfg.get("order_matters", False):
            if chosen_order != required:
                return {
                    "success": False,
                    "message": "（线索之间确实有关联——可顺序，似乎不太对。）",
                }

        # 顺序无关：仅集合相等即可；顺序将按所需顺序归一化
        if set(chosen_order) != set(required):
            return {"success": False, "message": "（这些线索之间，似乎没有直接关联。）"}

        # ---- 验证成功，首次完成发放奖励 ----
        completed_reasoning_chains.add(cid)
        reasoning_chain_attempts[cid] = reasoning_chain_attempts.get(cid, 0) + 1

        _exp = int(cfg.get("reward_exp", 0))
        if _exp > 0:
            add_investigation_exp(_exp)

        _reward = cfg.get("reward_clue")
        if _reward:
            # 从注册表取 title/text（CLUES_H_NEW 已注册 C_）；缺省兜底
            add_clue(_reward)

        # 先发奖励，再检查本链结论与已提交的假设是否对应。
        _linked = _rc_link_hypothesis(cid)

        # 🔴 2026-10-03 优化：推理链完成后清理 reasoning_chain_panel 缓存
        # ⚠️ 2026-10-08 修复：screen default 变量不在 store 上，不能写 store._rc_cfg_cache
        #   必须用 renpy.restart_interaction() 强制刷新屏幕重绘
        try:
            renpy.restart_interaction()
        except Exception:
            pass

        # 统计（⚠ persistent 惰性属性可能返回 None → 用 `or 0` 规范化）
        persistent.total_reasoning_chains_completed = (
            int(getattr(persistent, "total_reasoning_chains_completed", 0) or 0) + 1)

        return {
            "success": True,
            "chain_id": cid,
            "name": cfg.get("name", "推理"),
            "conclusion": cfg.get("conclusion", ""),
            "reward_clue": _reward,
            "reward_exp": _exp,
            "difficulty": cfg.get("difficulty", 1),
            "linked_cards": _linked,
        }

    # 只联动结论已经由玩家亲手推出的卡；同案、共用线索或 ✅ 本身都不构成匹配。
    _RC_CONFIRMED_HYPOTHESES = {
        "RC_L3_006": ("U2-E11", "U2-G4"),  # 先体后头，同一结论的两种索引
        "RC_L3_007": ("U2-G14",),          # 本案故意不做密室
        "RC_L4_001": ("U1-C1",),           # 备用钥匙被取用、覆灰非原状
    }

    def _rc_link_hypothesis(cid):
        """将本链直接证实、玩家已提交且当前可见的假设标为 verified。"""
        _results = getattr(store, "hs_results", None)
        if not _results:
            return 0

        _linked_count = 0
        for _sid in _RC_CONFIRMED_HYPOTHESES.get(cid, ()):
            if _results.get(_sid) not in ("thought", "partial"):
                continue
            if not hs_visible(_sid):
                continue
            _card = SOLUTION_CARDS.get(_sid) or {}
            _nature = str(_card.get("nature", ""))
            if "✅" not in _nature or "不可证伪" in _nature:
                continue
            if not all(has(_clue) for _clue in (_card.get("drive", []) or [])):
                continue
            _results[_sid] = "verified"
            _linked_count += 1

        if _linked_count > 0:
            store.hs_chain_link_toast = True
        return _linked_count

    def rc_check_all_newly_available():
        """剧本触发器：巡检全部链，若有新满足条件的 → 置通知位。
        ⚠ 2026-09-21 修复：基线=default 空集（而非首次调用时建快照
           ——旧实现首次调用恰逢线索已集齐时永不通知）。
        返回新增可推理的链数（0 表示无新增）。"""
        _now = set(rc_available_ids())
        _prev = set(store._rc_prev_available)
        store._rc_prev_available = _now
        _new = _now - _prev
        if _new:
            store.rc_pending_notify = True
        return len(_new)

    def rc_display_title(cid):
        """推理链显示名（UI / 通知用）。"""
        cfg = REASONING_CHAINS.get(cid, {})
        return cfg.get("name", cid)

    def rc_is_completed(cid):
        return cid in completed_reasoning_chains

    # ---- 持久化（⚠ persistent 惰性属性可能已存在但为 None → 规范化）----
    if not (getattr(persistent, "total_reasoning_chains_completed", 0) or 0):
        persistent.total_reasoning_chains_completed = 0