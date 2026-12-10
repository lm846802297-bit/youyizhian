# ============================================================================
# data/attribution_dlc.rpy —— 跨周目嫁祸对象一致性接口（player_dlc 子模块）
# ----------------------------------------------------------------------------
# ★ 定位：在既有 data/attribution_matrix.rpy（单周目静态矩阵 ATTRIBUTION_EDGES）
#   之上，提供"跨周目持久化"的嫁祸边记录层。同一玩家多周目里"谁嫁祸了谁"
#   必须一致——本周目记录的边写入 persistent，下周目可用于校验与回放。
# ★ 只读不改静态矩阵；新增状态全部落在 persistent.attribution_dlc_edges，
#   属于 Ren'Py 跨存档持久区，天然跨周目、且不影响旧档（旧档该键不存在 →
#   安全初始化为空 dict，绝不写回覆盖其他 persistent 键）。
# ★ 数据结构（persistent.attribution_dlc_edges）：
#     { "1_3": {"subject":1, "target":3, "type":"共", "label":"香月→麦卡托",
#               "unlocked":True, "week":1, "evidence":[...] } , ... }
#   键为 "subject_target"，避免 persistent 里存元组带来的兼容性问题。
# ============================================================================
init -1 python:

    # 角色 ID → 显示名（独立维护，避免依赖 Character 对象；仅用于本模块 UI/校验日志）
    ATTRIBUTION_DLC_NAMES = {
        1: "香月", 2: "木更津", 3: "麦卡托", 4: "多侍摩", 5: "未登记", 6: "夕颜",
        7: "雾绘", 8: "日纱位", 9: "椎月", 10: "未登记", 11: "菅彦", 12: "宫古",
    }

    def _attribution_dlc_key(subject, target):
        return "%s_%s" % (int(subject), int(target))

    def attribution_dlc_ensure():
        """安全初始化：persistent 键缺失或类型损坏时重建为空 dict。
        幂等，可反复调用；绝不触碰其他 persistent 键，旧存档零影响。"""
        try:
            if not hasattr(persistent, "attribution_dlc_edges"):
                persistent.attribution_dlc_edges = {}
            elif not isinstance(persistent.attribution_dlc_edges, dict):
                persistent.attribution_dlc_edges = {}
        except Exception:
            # persistent 不可写的极端环境（如回放）下静默降级
            pass
        return persistent.attribution_dlc_edges if hasattr(persistent, "attribution_dlc_edges") else {}

    def attribution_dlc_record_edge(subject, target, etype=None, label=None,
                                    evidence=None, unlocked=True, week=None):
        """记录/更新一条跨周目嫁祸边。返回边的副本；参数非法时返回 None。
        - subject/target：角色 ID（int 可转换）
        - etype：嫁祸类型（替/设/影/接/共/互/借/指/误）；缺省时回查静态矩阵
        - unlocked：是否已在本周目对玩家解锁（关系图可见）
        - week：来源周目；缺省用 persistent 内既有周目计数或 1
        幂等：同一 (subject,target) 重复记录只更新，不制造重复边。"""
        try:
            subject = int(subject)
            target = int(target)
        except (TypeError, ValueError):
            return None
        if subject == target:
            return None
        base = ATTRIBUTION_EDGES.get((subject, target))
        if not base:
            return None
        store = attribution_dlc_ensure()
        key = _attribution_dlc_key(subject, target)
        old = store.get(key) or {}
        entry = {
            "subject": subject,
            "target": target,
            "type": (etype if etype is not None else old.get("type") or base.get("type", "?")),
            "label": (label if label is not None else old.get("label") or base.get("label")
                      or "%s→%s" % (ATTRIBUTION_DLC_NAMES.get(subject, str(subject)),
                                    ATTRIBUTION_DLC_NAMES.get(target, str(target)))),
            "evidence": list(evidence) if evidence is not None else list(old.get("evidence") or base.get("evidence") or []),
            "unlocked": bool(unlocked if unlocked is not None else old.get("unlocked", False)),
            "week": week if week is not None else old.get("week", 1),
            "weeks": sorted(set(list(old.get("weeks", [])) + [week if week is not None else old.get("week", 1)])),
        }
        store[key] = entry
        return dict(entry)

    def attribution_dlc_record_card(card_id, week=None):
        """按 P 卡映射批量记录已揭示边；未知卡安全返回空列表。"""
        rows = []
        for subject, target in getattr(ATTRIBUTION_P_CARD_EDGES, "get", lambda *_: [])(card_id, []):
            edge = attribution_dlc_record_edge(subject, target, week=week, unlocked=True)
            if edge:
                rows.append(edge)
        return rows

    def attribution_dlc_validate_consistency(strict=False):
        """跨周目一致性校验：对照静态矩阵 ATTRIBUTION_EDGES，检查 persistent
        里已记录的边是否存在冲突。返回 dict：
          {"ok": bool, "conflicts": [(key, 持久值, 矩阵值), ...],
           "extra": [不在静态矩阵里的键], "count": 记录边数}
        strict=False（默认）时仅报告不修改；调用方据此告警/修剧情。"""
        store = attribution_dlc_ensure()
        conflicts = []
        extra = []
        subject_targets = {}
        for key, entry in list(store.items()):
            try:
                s, t = int(entry.get("subject")), int(entry.get("target"))
            except (TypeError, ValueError, AttributeError):
                conflicts.append((key, "损坏的记录", None))
                continue
            base = ATTRIBUTION_EDGES.get((s, t))
            if base is None:
                extra.append(key)
                continue
            if entry.get("type") != base.get("type"):
                conflicts.append((key, entry.get("type"), base.get("type")))
            subject_targets.setdefault(s, set()).add(t)
        for subject, targets in subject_targets.items():
            if len(targets) > 1:
                conflicts.append(("subject_%s" % subject, sorted(targets), "单一主体多对象，需人工裁定"))
        return {"ok": not conflicts, "conflicts": conflicts,
                "extra": extra, "count": len(store)}

    def attribution_dlc_visible_edges():
        """玩家关系图数据源：仅返回静态矩阵中已解锁且结构完整的边。"""
        store = attribution_dlc_ensure()
        rows = []
        for e in store.values():
            if not isinstance(e, dict):
                continue
            try:
                s, t = int(e.get("subject")), int(e.get("target"))
            except (TypeError, ValueError):
                continue
            base = ATTRIBUTION_EDGES.get((s, t))
            if not base or not e.get("unlocked"):
                continue
            row = dict(e)
            row["subject"], row["target"] = s, t
            rows.append(row)
        rows.sort(key=lambda e: (e["subject"], e["target"]))
        return rows

    def attribution_dlc_is_unlocked(subject, target):
        """单边查询：该方向边是否已解锁可见。"""
        try:
            entry = attribution_dlc_ensure().get(_attribution_dlc_key(subject, target))
        except (TypeError, ValueError):
            return False
        return bool(entry and entry.get("unlocked"))

    def attribution_dlc_reverse_candidates(target):
        """按被嫁祸对象反查：只返回本周目已解锁的合法主体边。"""
        try:
            target = int(target)
        except (TypeError, ValueError):
            return []
        return [dict(e) for e in attribution_dlc_visible_edges()
                if int(e.get("target", -1)) == target]

    def attribution_dlc_progress_summary():
        """返回关系图渐进解锁统计；不把未知静态边泄露为已知。"""
        visible = attribution_dlc_visible_edges()
        return {
            "unlocked": len(visible),
            "total": len(ATTRIBUTION_EDGES),
            "weeks": sorted({w for e in visible for w in e.get("weeks", [])
                              if isinstance(w, int)}),
        }

    def attribution_dlc_visible_edges_by_week():
        """按来源周目分组已揭示边；兼容旧档/非法周目且不泄露锁定证据。"""
        grouped = {}
        for edge in attribution_dlc_visible_edges():
            raw = edge.get("weeks", []) or [edge.get("week", 1)]
            weeks = []
            for week in raw:
                try:
                    week = int(week)
                except (TypeError, ValueError):
                    continue
                if week > 0 and week not in weeks:
                    weeks.append(week)
            for week in weeks or [1]:
                grouped.setdefault(week, []).append(dict(edge))
        for week in grouped:
            grouped[week].sort(key=lambda e: (int(e.get("subject", 0)), int(e.get("target", 0))))
        return dict((week, grouped[week]) for week in sorted(grouped))

    def attribution_evidence_jump_target(token):
        """将证据 token 转为可由上层解析的安全跳转目标；不虚构剧情 label。"""
        if token is None:
            return None
        token = str(token).strip()
        if not token:
            return None
        kind = "chapter" if re.match(r"^11\.\d+$", token) else (
            "decision" if re.match(r"^D-\\d+$", token) else (
            "label" if re.match(r"^(?:[HRUL]\\d+|L\\d+)$", token) else "evidence_id"))
        return {"kind": kind, "id": token}

    def attribution_dlc_evidence_targets(edge):
        """返回已揭示边证据的跳转目标列表；锁定/非法边返回空。"""
        if not isinstance(edge, dict) or not edge.get("unlocked"):
            return []
        return [target for target in
                (attribution_evidence_jump_target(token) for token in edge.get("evidence", []))
                if target]

    def attribution_dlc_evidence_message(token):
        target = attribution_evidence_jump_target(token)
        if not target:
            return "该证据来源暂无可用定位。"
        return "证据来源 %s（%s）暂未接入剧情跳转。" % (target.get("id"), target.get("kind"))

    def attribution_dlc_unlock_hint(target):
        """返回反推提示文本；仅描述对象，不泄露尚未发现的主体。"""
        rows = attribution_dlc_reverse_candidates(target)
        if not rows:
            return "目前没有已确认的嫁祸主体。"
        names = [e.get("label", "?").split("→", 1)[0] for e in rows]
        return "已确认的嫁祸主体：" + "、".join(names)

    def attribution_dlc_reset():
        """新周目/调试用：清空跨周目记录。只清本模块键，不动其他 persistent。"""
        attribution_dlc_ensure()
        persistent.attribution_dlc_edges = {}

    # 启动时安全初始化（init -1 阶段 persistent 已可用）
    attribution_dlc_ensure()
