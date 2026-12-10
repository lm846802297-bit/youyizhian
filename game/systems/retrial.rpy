# ============================================================================
# systems/retrial.rpy —— 重审引擎（P1-4 · DLC 重审机制）
# ----------------------------------------------------------------------------
# 功能：一周目已结的旧结论（中间结论/伪解答），在 DLC 新章节以新证据
#   「部分推翻」→ 重结收束。重结须与真解自洽（R-4：深化非取代）。
#
# 与 DLC3 记忆重构（systems/memory_reconstruction.rpy）的分工：
#   · MR mr_*：把 M 片排成序，判顺序自洽（产出 C_ 时序推论）
#   · 重审 rt_*：用新证据击中旧结论漏洞，判结论推翻（产出 C_ 翻案推论）
#   重审的「新证据」= 一组新记忆碎片（evidence_sid 指向 MEMORY_SCENARIOS
#   二周目场景）。重审用 **mr_concordance_best（纯函数，不触完成态）** 做碎片
#   排序判定——不复用 mr_try_arrange（它会登记 MR 完成态，导致二周目玩家
#   先在重构页签排过之后重审流程被「已经排过了」卡死）。排序通过后**追加
#   一拍**「推翻判定」：玩家须指认旧结论的哪一条被新证据击穿。
#
# 纪律（全部继承记忆重构引擎）：
#   · 零分母——concordance / 对错计数只进返回 dict 供探针验算，UI 禁显示
#   · 静默失败·无惩罚——可无限重试，rt_attempts 不进任何 UI
#   · C.3b 追记——partial 只投定性追问，不点破击穿点
#   · 幂等——rt_record 同单元重复调用不重复发奖
# 红线：
#   · R-1 真相常量不动——targets 只能是中间结论/伪解答
#   · R-2 不换舞台/不引入第二案
#   · R-4 真解可达不覆盖——reconclusion 须与真解自洽
# ============================================================================
# 规格源：docs/02_系统设计/P1-4_双案件互扣DLC重审机制_设计规格_20261001.md §四
# ============================================================================

# ---- 完成状态（run state，随存档回退）----
default completed_retrials = set()

# ---- 失败/尝试计数（内部统计；⛔ 不进 UI，零分母）----
default rt_attempts = {}

# ---- 通知标记（新满足条件时置位，剧本检查；对齐 mr_pending_notify）----
default rt_pending_notify = False


init python:
    # ==========================================================
    # 配置读取
    # ==========================================================
    def rt_unit_meta(uid):
        """取重审单元配置（不存在返回 None）。"""
        return RETRIAL_UNITS.get(uid)

    def rt_display_name(uid):
        cfg = RETRIAL_UNITS.get(uid, {})
        return cfg.get("name", uid)

    def rt_evidence_sid(uid):
        """新证据场景 ID（指向 MEMORY_SCENARIOS）。"""
        cfg = RETRIAL_UNITS.get(uid)
        if cfg is None:
            return None
        return cfg.get("evidence_sid")

    # ==========================================================
    # 门控（周目 + 前置线索；复用 has()，与 mr_requirements_met 同型）
    # ==========================================================
    def rt_is_reserved(uid):
        """该单元是否为**预留位**（内容未落地，⛔ 永不可触发）。

        🔴 2026-10-01 新增：d5／d6 重审单元已建表占位，但真相圣经侧
           META-1／META-2 未补（叙事锚点与不泄边界未定），故内容字段全空。

        ⚠️ 为什么必须有这道闸：**空 `requires_clues` 列表不阻断**——
           下方 for 循环零次迭代会直接 return True，导致预留位
           出现在 rt_available_ids() / 手帐重审页签上。
           判据＝**内容字段为空**（不靠 requires_clues，那不是可靠的占位信号）。
        """
        cfg = RETRIAL_UNITS.get(uid) or {}
        return not (cfg.get("targets") or cfg.get("overturn_points")
                    or cfg.get("reconclusion") or cfg.get("evidence_sid"))

    def rt_requirements_met(uid):
        """前置条件全检：周目门 + 前置线索。
        ⛔ 不检查是否已完成（调用方自行判定）。零分母：不暴露缺几条。
        🔴 预留位直接判 False（见 rt_is_reserved）。"""
        cfg = RETRIAL_UNITS.get(uid)
        if cfg is None:
            return False
        if rt_is_reserved(uid):
            return False
        if cfg.get("week_lock", 2) > int(getattr(store, "week_count", 1)):
            return False
        for c in cfg.get("requires_clues", []):
            if not has(c):
                return False
        return True

    def rt_is_completed(uid):
        return uid in completed_retrials

    def rt_is_available(uid):
        """该重审单元当前可进行（条件满足且未完成）。"""
        if rt_is_completed(uid):
            return False
        return rt_requirements_met(uid)

    def rt_available_ids():
        """当前可进行的重审单元 ID 列表。"""
        return [uid for uid in RETRIAL_UNITS if rt_is_available(uid)]

    def rt_has_any():
        return bool(completed_retrials) or bool(rt_available_ids())

    # ==========================================================
    # 新证据碎片取数（复用 MR 的 UI 安全视图）
    # ==========================================================
    def rt_evidence_lines(uid):
        """新证据碎片的 line 视图（顺序＝数据书写序，故意乱序）。
        复用 mr_fragment_lines——返回 list[str]，不含 id/anchor/src。"""
        sid = rt_evidence_sid(uid)
        if sid is None:
            return []
        return list(mr_fragment_lines(sid) or [])

    def rt_targets_text(uid):
        """被推翻的旧结论文案（供「旧结论复盘」拍渲染）。"""
        cfg = RETRIAL_UNITS.get(uid) or {}
        out = []
        for t in cfg.get("targets", []):
            out.append(t.get("claim", ""))
        return out

    def rt_overturn_options(uid):
        """推翻点选项（供玩家指认）。返回 [(id, label)]，顺序保持配置序。
        ⛔ 不暴露 correct 字段给 UI（零分母）。"""
        cfg = RETRIAL_UNITS.get(uid) or {}
        return [(op.get("id"), op.get("label", ""))
                for op in cfg.get("overturn_points", [])]

    def rt_reconclusion(uid):
        return (RETRIAL_UNITS.get(uid) or {}).get("reconclusion", "")

    # ==========================================================
    # 完成记录（幂等发放奖励）
    # ==========================================================
    def rt_record(uid):
        """完成一个重审单元：幂等发放奖励并返回成功载荷。
        首完成发奖；重复提交只回读重结（与 mr_record 同型）。"""
        cfg = RETRIAL_UNITS.get(uid) or {}
        _first = uid not in completed_retrials
        completed_retrials.add(uid)

        _exp = int(cfg.get("reward_exp", 0))
        _reward = cfg.get("reward_clue")
        if _first:
            if _exp > 0:
                add_investigation_exp(_exp)
            if _reward:
                add_clue(_reward)
            persistent.total_retrials_completed = (
                int(getattr(persistent, "total_retrials_completed", 0) or 0) + 1)

        return {
            "verdict": "exact",
            "success": True,
            "unit_id": uid,
            "name": cfg.get("name", ""),
            "reconclusion": cfg.get("reconclusion", ""),
            "reward_clue": _reward,
            "reward_exp": _exp if _first else 0,
            "first_time": _first,
        }

    # ==========================================================
    # 提交判定（唯一入口 · id 版）
    # ==========================================================
    def rt_try_retrial(uid, arrangement, overturn_pick):
        """玩家提交（碎片排列 + 击穿点指认），判定是否翻案成功。
        返回 {"verdict": "exact"|"partial"|"failed"|"invalid",
               "success": bool, "message": str, ...}
        · exact   → 碎片排序命中 + 击穿点正确 → 发奖 + 重结
        · partial → 碎片排序命中但击穿点选错 → 静默追问（不指错因）
        · failed  → 碎片排序未命中 → 定性否定
        · invalid → 单元不存在 / 已完成 / 前置不齐"""
        cfg = RETRIAL_UNITS.get(uid)
        if cfg is None:
            return {"verdict": "invalid", "success": False,
                    "message": "（这段重审，不在手帐里。）"}
        if rt_is_completed(uid):
            return {"verdict": "invalid", "success": False,
                    "message": "（这段重审，已经做过了。）"}

        # 前置不齐 → 静默不判定（不暴露缺哪一条）
        if not rt_requirements_met(uid):
            return {"verdict": "invalid", "success": False,
                    "message": "（这段重审，还缺几样东西。）"}

        sid = cfg.get("evidence_sid")
        _mrcfg = MEMORY_SCENARIOS.get(sid)
        if _mrcfg is None:
            # 新证据场景未注册——数据残缺，静默不判
            return {"verdict": "invalid", "success": False,
                    "message": "（这段重审，还缺几样东西。）"}

        # ---- 拍 2：碎片排序判定（用纯函数 mr_concordance_best，不触 MR 完成态）----
        ids_all = mr_fragment_ids(sid)
        picked = [fid for fid in arrangement if fid in ids_all]
        if len(picked) != len(ids_all) or len(picked) < 2:
            return {"verdict": "failed", "success": False,
                    "message": "（这些碎片，还凑不成一段完整的记忆。）"}

        frac, exact = mr_concordance_best(picked, _mrcfg.get("canonical_orders", []))

        if not exact:
            # 排序未过——失败计数（内部），第 2 次起可投追问
            rt_attempts[uid] = rt_attempts.get(uid, 0) + 1
            return {"verdict": "failed", "success": False,
                    "concordance": frac,   # 仅供探针验算，UI 禁显示
                    "message": "（这些碎片，拼不成同一段记忆。）"}

        # ---- 拍 3：推翻判定（击穿点指认）----
        rt_attempts[uid] = rt_attempts.get(uid, 0) + 1
        _correct = False
        for op in cfg.get("overturn_points", []):
            if op.get("id") == overturn_pick and op.get("correct"):
                _correct = True
                break

        if not _correct:
            # 击穿点选错——静默拒绝，不指错因（零分母）；可重选
            return {"verdict": "partial", "success": False,
                    "message": "（旧结论里，还有一处先后没对上。）"}

        # ---- 拍 4：重结 ----
        return rt_record(uid)

    # ==========================================================
    # 提交判定（line 版入口 —— UI 专用，与 mr_try_arrange_lines 同型）
    # ==========================================================
    def rt_try_retrial_lines(uid, lines, overturn_pick):
        """UI 只看得见 line、看不见 id，所以它提交回来的也是 line。
        本函数把 line 反查成 id 后再走 rt_try_retrial 的全部判定逻辑
        （门控、保序比、击穿点、发奖——一处不改）。
        复用 mr_line_index（引擎内部用，line→id 反查）。
        · 未知 line（不在本场景内）→ 静默丢弃
        · 重复 line → 去重"""
        sid = rt_evidence_sid(uid)
        if sid is None:
            return {"verdict": "invalid", "success": False,
                    "message": "（这段重审，不在手帐里。）"}
        idx = mr_line_index(sid)
        ids = []
        for _ln in (lines or []):
            _fid = idx.get(_ln)
            if _fid and _fid not in ids:
                ids.append(_fid)
        return rt_try_retrial(uid, ids, overturn_pick)

    # ---- 持久化（⚠ persistent 惰性属性可能已存在但为 None → 规范化）----
    if not (getattr(persistent, "total_retrials_completed", 0) or 0):
        persistent.total_retrials_completed = 0
