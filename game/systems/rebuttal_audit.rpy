# ============================================================================
# systems/rebuttal_audit.rpy —— 反证一致性审计引擎（M-1 / P0-A）
# ----------------------------------------------------------------------------
# 来源：《那种可能性早已料及》借鉴分析 §四 M-1「否定的否定」＋ §六 P0-A
# 数据：data/rebuttal_premises.rpy（REBUTTAL_PREMISES / REBUTTAL_AUDIT_GROUPS）
# UI  ：screens/hypothesis_ui.rpy（手帐「假设」页 · 反证一致性批注框）
#
# ★ 它做什么：
#   扫描玩家**已经给出的否定**（hs_results），按"共享同一条现象/Flag"把它们
#   并置陈列，让玩家看见自己踩掉了哪几块砖。
#
# ⛔⛔ 五条铁律（改本文件前必读）
#   ① 【只陈列，不判定】——本引擎**不判矛盾、不判对错、不给结论**。
#      ⛔ 违反即违反命题二（解答没有对错，只有覆盖率与层位）。
#   ② 【只陈述，不指路】——批注只说"你用了同一条 X 否掉了 A 和 B"，
#      ⛔ 不说"应该改哪一条"（那是代劳，§0.5／H.3.4 代劳纪律）。
#   ③ 【不跨组】——只在同一 group 内比较。跨组＝跨层，而本作的层间关系
#      恰恰是"互相推翻且全部合法"，⛔ 跨组审计会撞碎六层结构。
#   ④ 【只读，不写】——⛔ 绝不修改 hs_results／hs_retries／层门／任何 Flag。
#      本引擎是**审计**不是**判分**（与 hypothesis_system 既有纪律一致）。
#   ⑤ 【静默】——无命中时不显示、不提示、不计数（§0.5 第 0 档；A.5 不显示总数）。
#
# ★ 与既有 hs_conflict_pairs() 的关系（⛔ 不要混淆）
#   hs_conflict_pairs() = 计数式（同 case+fam ≥2 张 rejected 即两两标 ⚡），无语义。
#   本引擎           = 语义式（按"共享哪条现象"分组，给出可读的关系陈述）。
#   二者**并存不替换**——⚡ 标记不动，本引擎在其下方追加一条批注。
# ============================================================================

init python:

    def rba_premises():
        """取关系表（延迟读取，避开 init 顺序问题）。

        Returns:
            dict —— REBUTTAL_PREMISES；表不存在或为空时返回 {}（零副作用）。
        """
        return dict(getattr(store, "REBUTTAL_PREMISES", None) or {})

    def rba_groups():
        """取审计组白名单。"""
        return dict(getattr(store, "REBUTTAL_AUDIT_GROUPS", None) or {})

    def rba_active_sids():
        """玩家本 run 已经提交过（hs_results 有记录）的 sid 集合。

        ⛔ 只读，不写任何状态。
        """
        _res = getattr(store, "hs_results", None) or {}
        return set(str(_s) for _s in _res.keys())

    def rba_rejected_sids():
        """玩家本 run 已经**否掉**（rejected）的 sid 集合。"""
        _res = getattr(store, "hs_results", None) or {}
        return set(str(_s) for _s, _v in _res.items() if _v == "rejected")

    def rba_audit():
        """反证一致性审计（主入口）。

        扫描玩家已提交的卡，按 REBUTTAL_PREMISES 的关系分组；
        同一 group 内命中 ≥2 个 member 的关系 → 产出一条**陈列**条目。

        Returns:
            list of dict，每项：
              rid        关系 ID
              kind       "shared" | "exclusive"
              axis       共享的现象/Flag 编号
              axis_name  该现象的名字
              group      审计组
              sids       玩家碰到的 member sid 列表（已排序）
              titles     对应卡片标题
              roles      对应 member 的角色（negate/support）
              note       玩家可见批注（只陈述，不指路）
              basis      卡库原文依据（⛔ 不对玩家展示，仅供开发核对）
            ⛔ 无命中时返回 []（静默，不提示、不计数）。
        """
        _prem = rba_premises()
        if not _prem:
            return []
        _groups = rba_groups()
        _active = rba_active_sids()
        if not _active:
            return []
        _cards = getattr(store, "SOLUTION_CARDS", None) or {}

        _out = []
        for _rid in sorted(_prem.keys()):
            _item = _prem.get(_rid) or {}
            _kind = str(_item.get("kind", ""))
            if _kind not in ("shared", "exclusive"):
                continue
            _grp = str(_item.get("group", ""))
            # 铁律 ③：组必须在白名单内（未登记 = 拒绝跨组比较）
            if _grp not in _groups:
                continue
            _members = dict(_item.get("members", {}) or {})
            _hit = [_s for _s in _members.keys() if _s in _active]
            # 铁律 ⑤：命中 <2 → 静默，不产出
            if len(_hit) < 2:
                continue
            _hit.sort()
            _titles = []
            _roles = []
            for _s in _hit:
                _c = _cards.get(_s) or {}
                _titles.append(str(_c.get("title", _s)))
                _roles.append(str(_members.get(_s, "")))
            _out.append({
                "rid": _rid,
                "kind": _kind,
                "axis": str(_item.get("axis", "")),
                "axis_name": str(_item.get("axis_name", "")),
                "group": _grp,
                "sids": _hit,
                "titles": _titles,
                "roles": _roles,
                "note": str(_item.get("note", "")),
                "basis": str(_item.get("basis", "")),
            })
        return _out

    def rba_conflicts():
        """互斥通道（kind="exclusive"）。

        ⛔ 当前 REBUTTAL_PREMISES 中**无任何 exclusive 条目**（考据结论：本作
        同层内无可用 sid 表达的互斥对，详见数据文件头"为什么 exclusive 留空"）。
        故本函数恒返回 []，零副作用；将来填入真实数据即自动生效。

        Returns:
            list —— 恒为 []（当前）。
        """
        return [_i for _i in rba_audit() if _i.get("kind") == "exclusive"]

    def rba_negation_conflicts():
        """★★「否定的否定」通道（kind="negation_conflict"）——M-1 的核心形态。

        书中那一击的构造：从你**已经给出的多个否定**里各抽它依赖的前提，
        拼成不相容——**攻击的不是解答，是你的证明方法本身**。

        本作落地为：
          前提 = 卡库 `drive` 字段（"驳回这张卡所需的 Flag"，⛔ 非本文件发明）
          攻击 = 一对**命题互斥**的卡，被玩家用**同一条 drive** 同时否掉
             （例：用 H05 既否掉「死后斩首」又否掉「活体斩首」——
               同一条证据推出两个相反结论）

        ⛔ 三条约束（与 rba_audit 同源，改前必读）
          · 两张卡必须**都已 rejected**（只提交过不算"否定"）
          · 两张卡必须**共享至少一条 drive**（否则不是"同一条证据"）
          · group 必须在白名单内（不越界比较）
        ⛔ 只陈述这个操作事实，⛔ 不说该信哪一个（不指路／不代劳／不判分）。

        Returns:
            list of dict（rid／axis／axis_name／group／sids／titles／note／basis）
        """
        _prem = rba_premises()
        _rej = rba_rejected_sids()
        if not _prem or not _rej:
            return []
        _groups = rba_groups()
        _cards = getattr(store, "SOLUTION_CARDS", None) or {}

        _out = []
        for _rid in sorted(_prem.keys()):
            _it = _prem.get(_rid) or {}
            if str(_it.get("kind", "")) != "negation_conflict":
                continue
            if str(_it.get("group", "")) not in _groups:
                continue
            for _pair in (_it.get("pairs", []) or []):
                if not isinstance(_pair, (list, tuple)) or len(_pair) != 2:
                    continue
                _a, _b = str(_pair[0]), str(_pair[1])
                # 两张都必须已被玩家否掉（"否定"≠"提交过"）
                if _a not in _rej or _b not in _rej:
                    continue
                # 共享 drive 校验（数据漂移保险：不共享则不算同一条证据）
                _da = set((_cards.get(_a) or {}).get("drive", []) or [])
                _db = set((_cards.get(_b) or {}).get("drive", []) or [])
                if not (_da & _db):
                    continue
                _out.append({
                    "rid": _rid,
                    "kind": "negation_conflict",
                    "axis": str(_it.get("axis", "")),
                    "axis_name": str(_it.get("axis_name", "")),
                    "group": str(_it.get("group", "")),
                    "sids": [_a, _b],
                    "titles": [str((_cards.get(_s) or {}).get("title", _s))
                               for _s in (_a, _b)],
                    "roles": ["negate", "negate"],
                    "note": str(_it.get("note", "")),
                    "basis": str(_it.get("basis", "")),
                })
        return _out

    def rba_has_negation_conflict():
        """是否存在「否定的否定」命中（UI 用它决定是否显示）。"""
        return len(rba_negation_conflicts()) > 0

    def rba_note_line(item):
        """把一条审计结果渲染成**玩家可见**的一行文本。

        ⛔ 铁律 ②：只陈述"你做了什么"，不评价、不指路、不揭答案。
        ⛔ 不得出现"你应该""建议""正确的是""矛盾"等引导/判定词。
        """
        _titles = list(item.get("titles", []) or [])
        _note = str(item.get("note", ""))
        if not _note:
            return ""
        if not _titles:
            return _note
        _joined = "、".join("「{}」".format(_t) for _t in _titles)
        return "{}（涉及 {}）".format(_note, _joined)

    def rba_has_any():
        """是否有可陈列的条目（UI 用它决定是否显示区块）。"""
        return len(rba_audit()) > 0
