# -*- coding: utf-8 -*-
# ============================================================================
# systems/estate_explore.rpy —— 苍鸦城馆内地图 · 移动核心（B 方案试点）
# ----------------------------------------------------------------------------
# 职责：**只做状态与规则**，⛔ 不含任何文案、⛔ 不开屏（同 `systems/nohu_explore.rpy` 分工）。
#
# 🔴 本轮范围（2026-10-23 主人批「可以，但主线也是按日推进的啊，不应该很相容吗」）：
#   **只做地图屏 ＋ 相邻移动，⛔ 不做时段推进**。理由（已向主人说明并获批）：
#     · 「日」是叙事单位（外层容器，`current_day` 1–7），「时段」是**日内容量**（内层）——
#       两层相容，但**额度语义是新增的**：主体现在一天内**不消耗时间**（窗内可无限重访），
#       而时段一上来就把重访变成有限次。
#     · 主线事件（发现尸体／家人对话／指认）发生在「日」粒度上、**没有时刻字段**；
#       若让主线事件也占时段，就要给 7 天全部节点重标时刻（且会与既有剧情顺序打架）。
#   ⇒ 时段将来只作为**调查窗内额度**接入（主线事件 ⛔ 不占时段），届时 7 天主线一行不改。
#   ⇒ 本轮先把「移动」单独跑通，把耦合点留在可见处：移动要不要花时间，等手感出来再定。
#
# ⛔ 隔离与零分母：
#   · ⛔ 不写 `collected`／`add_clue()`（移动本身不产线索；线索仍由各地点原有勘验屏产出）
#   · ⛔ 不写任何 `persistent.*` 记账键（`achieved_endings`／`e_rejoin_traces`／`e_bad_ends` 一律不碰）
#   · ⛔ 不显示「已去过 x/N」「未解锁」「还剩 N 处」（C3 零分母）：去过的点只**压暗显示**，
#     未到达且不可去的点**根本不画**（靠 `stranded` 过滤，⛔ 不灰显占位）
# ============================================================================
init offset = -3


# ---------------------------------------------------------------------------
# 状态（存档内；`default` 走 Ren'Py 正规通道，旧存档缺键自动补）
# ---------------------------------------------------------------------------
default estate_here = "hall"          # 当前所在地点 id
default estate_time = "早"            # 日内容量：早／昼／黄昏／夜（每走一步推进一格）
default estate_cast_seen = []         # 已播过的 NPC 遭遇 id（第 4 件套·幂等；进图清空）
# 🔴 2026-10-23 注销 `estate_visited`（判据 35lk：死 flag 零读者 → 注销不补接，当场改注释）：
#   原用途＝屏上把「去过但此刻走不过去」的点压暗显示。A 阶段屏改由 `estate_visible_places()`
#   驱动（同源卡片窗 earliest_day）后，**全仓零读取**——只剩写入点，等于每次移动都在给
#   一个没人看的列表追加。⛔ 不保留「以后可能用得上」的死状态（会让后来者以为它在生效）。
#   ⚠️ 旧存档里该键仍在（Ren'Py `default` 删除后旧存档字段无害），⛔ 无需迁移。
default estate_from_map = False       # 「本次是从地图走进来的」——供既有地点 label 收尾分流


# ---------------------------------------------------------------------------
# 场景 label 对照（该地点走进去之后要演哪一段既有剧情）
#   ⚠️ 只登记**纯氛围、不投放线索、不记账**的三处（`d1_arrival.rpy:1121/1144/1167`，
#      头注均写明「产出：无（纯氛围，不投放线索，不影响判定）」）。
#   ✅ `lakeboat` 已登记（2026-10-23 第 5 件套开放）：剧透闸由 `estate_card_days()`
#      同源兜住——`INVESTIGATION_MAP` 的 `earliest_day=5` ⇒ 第 5 日后才上地图（C1）；
#      回汇分流已接（`d5_makkato.rpy:779` `if estate_from_map:` 前置，门禁 ⑨ 锁定）。
# ---------------------------------------------------------------------------
define ESTATE_SCENE_LABELS = {
    "raven_tower": "search_raven_tower",
    "greenhouse": "search_greenhouse",
    "rose_pergola": "search_rose_pergola",
}

# ---------------------------------------------------------------------------
# 时段序（日内容量 · 2026-10-23 加）
#   ⭐ 语义：**时段＝日内容量**，与主线的「按日推进」不是同一层——
#      日由 `dX` 剧情 label 硬切（叙事单位），时段只在地图里流动（走一步推进一格）。
#      ⇒ **主线事件 ⛔ 不占时段**，7 天主线一字不改。
#   ⛔ 零分母（C3）：玩家面 **只显示时段名**（早／昼／黄昏／夜），
#      ⛔ 绝不出现「还剩 N 格／已用 x/y／第 k 段」这类计数或缺口表达。
# ---------------------------------------------------------------------------
define ESTATE_TIME_ORDER = ["早", "昼", "黄昏", "夜"]


init python:
    def estate_place(pid=None):
        """取地点数据（⛔ 返回副本：调用方改不到数据表）。"""
        _p = pid if pid is not None else getattr(store, "estate_here", "hall")
        return dict(ESTATE_PLACES.get(_p) or {})

    # ---- 可见性（🔴 A 阶段·同源机制 · 2026-10-23）----
    def estate_card_days():
        """从卡片窗推导 `place_id → 最早可感知日`（同一地点多天重复 ⇒ 取 min）。

        ⭐ **单一事实源＝`INVESTIGATION_MAP`**：地图 ⛔ 不另存一份 earliest_day。
        """
        _out = {}
        try:
            _tbl = INVESTIGATION_MAP
        except NameError:
            return _out
        for _cards in _tbl.values():
            for _c in _cards:
                _pid = _c.get("id")
                if not _pid:
                    continue
                try:
                    _e = int(_c.get("earliest_day", 1) or 1)
                except Exception:
                    _e = 1
                if _pid not in _out or _e < _out[_pid]:
                    _out[_pid] = _e
        return _out

    def estate_current_day():
        try:
            return int(ai_config.get("current_day", 1) or 1)
        except Exception:
            return 1

    def estate_visible_places(day=None):
        """当前可见的地点集（＝地图上能被画出来、也能被走到的集合）。

        两类来源，都必须落在 `ESTATE_PLACES` 里：
          A. **卡片窗地点** ⇒ 可见 ⇔ `earliest_day ≤ day`（读的就是卡片窗那一份数据）
          B. **非卡片窗地点** ⇒ 必须登记在 `ESTATE_OFFCARD`（gate：always／week2／day）
        ⛔ `agency`（京都事务所）不在 `ESTATE_PLACES` 里 ⇒ 天然排除。
        """
        _d = estate_current_day() if day is None else int(day)
        _vis = set()
        for _pid, _e in estate_card_days().items():
            if _pid in ESTATE_PLACES and _e <= _d:
                _vis.add(_pid)
        for _pid, _spec in getattr(store, "ESTATE_OFFCARD", {}).items():
            if _pid not in ESTATE_PLACES:
                continue
            _g = _spec.get("gate")
            if _g == "always":
                _vis.add(_pid)
            elif _g == "week2":
                try:
                    if check_week2_unlocked():
                        _vis.add(_pid)
                except Exception:
                    pass
            elif _g == "day":
                try:
                    if _d >= int(_spec.get("day", 1)):
                        _vis.add(_pid)
                except Exception:
                    pass
        return _vis

    def estate_adj(pid):
        """该点的全部邻居（不分可见性；连通性算全图）。"""
        _out = []
        for _a, _b in ESTATE_EDGES:
            if _a == pid and _b not in _out:
                _out.append(_b)
            elif _b == pid and _a not in _out:
                _out.append(_a)
        return _out

    def estate_neighbors(pid=None):
        """**可去**的邻居＝相邻 ∩ 可见集。
        ⛔ 不可见的邻居**不显示**——否则等于把未开放地点摊在玩家眼前（剧透面，C1）。
        """
        _p = pid if pid else getattr(store, "estate_here", "hall")
        _vis = estate_visible_places()
        return [_x for _x in estate_adj(_p) if _x in _vis]

    def estate_can_move(pid):
        return bool(pid) and pid in estate_neighbors()

    # ---- 时段（日内容量；⛔ 玩家面无计数／无分母）----
    def estate_time_index():
        _t = getattr(store, "estate_time", ESTATE_TIME_ORDER[0])
        return ESTATE_TIME_ORDER.index(_t) if _t in ESTATE_TIME_ORDER else 0

    def estate_advance_time(steps=1):
        """推进 n 格，**到「夜」为止**（⛔ 不往后滚：没有第二天，那会让「日」这层被地图偷偷推进）。"""
        _i = min(estate_time_index() + max(1, int(steps)), len(ESTATE_TIME_ORDER) - 1)
        store.estate_time = ESTATE_TIME_ORDER[_i]
        return store.estate_time

    def estate_time_label():
        """玩家面时段名（⛔ 不含「还剩／已用／第几段」）。"""
        return getattr(store, "estate_time", ESTATE_TIME_ORDER[0])

    def estate_time_out():
        """是否已到「夜」。到了就不再允许移动 —— 但**出口永远可走**（⛔ 不把玩家困在某个地点）。"""
        return estate_time_index() >= len(ESTATE_TIME_ORDER) - 1

    def estate_enter_map(start="hall"):
        """从主线进入地图：落点复位、时段归「早」、清「来自地图」标记。

        ⭐ 「每次进图都从早开始」＝主人裁定的**允许重访**（重进可以再逛），
        但每次都要重新走 ⇒ 时段给的是**节奏**，⛔ 不是不可逆的消耗。
        """
        store.estate_here = start
        store.estate_time = ESTATE_TIME_ORDER[0]
        store.estate_from_map = False
        store.estate_cast_seen = []
        estate_note_visit(start)

    def estate_note_visit(pid):
        """把「走过某地」记进**同一份**行为史（`day_window_order`，判据 35lz：⛔ 另存第二份）。

        🔴 2026-10-23 补：原先地图移动**零留痕**——`day_window_order` 只由卡片窗写，
        地图走过的地方在二周目重读里等于没去过。这层记录本来就该覆盖「玩家到过哪」，
        地图是同一个玩家在同一天的另一条走法 ⇒ 并入 `record_window_visit`，不新建事实源。
        ⛔ 纯现象层：只记「到过 X」，不判「X 意味着什么」（铁律 3）／⛔ 不影响任何判定链。
        """
        try:
            record_window_visit(estate_current_day(), pid)
        except Exception:
            pass

    def estate_move_to(pid):
        """走一步：相邻才可走、天黑了不走；走成功才推进一格时段。

        ⛔ 非相邻／天黑一律返回 False —— **不静默允许跳点**（那是选单，不是探索），
        ⛔ 也不弹机制话术（玩家面由屏的脚注承担：那几句氛围话）。
        """
        if not estate_can_move(pid):
            return False
        if estate_time_out():
            return False
        store.estate_here = pid
        estate_note_visit(pid)
        estate_advance_time()
        return True

    def estate_scene_label(pid=None):
        """该地点「走进去演哪一段」。空串＝没接线，只给一行所见。

        ⭐ **同源**：卡片窗地点直接用卡片自己的 `jump_label`（⛔ 不再抄一遍）。
        ⛔ 但只有 `ESTATE_WIRED` 里的地点才允许返回 label —— 没做回汇分流就跳进去，
           走完会 `jump search_hub`（丢掉地图上下文）或 fallthrough 穿透到下一段
           （`search_hisae` 就是 C 类）。⛔ 拿「有 jump_label」当「可进」是错的。
        """
        _p = pid if pid else getattr(store, "estate_here", "")
        if not _p or _p not in getattr(store, "ESTATE_WIRED", []):
            return ""
        try:
            for _cards in INVESTIGATION_MAP.values():
                for _c in _cards:
                    if _c.get("id") == _p:
                        _jl = _c.get("jump_label") or ""
                        if _jl:
                            return _jl
        except NameError:
            pass
        return ESTATE_SCENE_LABELS.get(_p, "")

    def estate_here_name():
        return estate_place().get("name", "")

    def estate_here_desc():
        return estate_place().get("desc", "")

    def estate_site_id(pid=None):
        """该地点有没有**氛围勘验站**（`ESTATE_SITES`，纯 ambient 零线索）。

        空串＝没有。⭐ 与 `estate_scene_label` 分工：那边给「演一段剧情」，
        这边给「进屏自由看」——通路点只有后者（它们没有、也不该有专属剧情段）。
        """
        _p = pid if pid else getattr(store, "estate_here", "")
        return (getattr(store, "ESTATE_SITES", {}) or {}).get(_p or "", "")

    # ---- NPC 遭遇（第 4 件套 · 数据在 data/estate_cast.rpy）----
    def estate_cast_here(who=None):
        """当前（第几天, 时段, 地点）上有没有未播过的 NPC 遭遇 ⇒ 返回该条或 None。

        `who` 为空＝任意一人；给了 who＝只认这个人（2026-10-23 第 5 件套：点谁的立绘
        就听谁的场 —— 判定时机从「到达」挪到「点击」，判据不变）。

        ⛔ 地图屏不得读本表（无预知提示——进到场景里才看得见人，门禁 ⑫ 卡这条）。
        """
        _seen = getattr(store, "estate_cast_seen", None) or []
        for _c in ESTATE_CAST:
            if _c["id"] in _seen:
                continue
            if who is not None and _c.get("who") != who:
                continue
            if _c["day"] != estate_current_day():
                continue
            if _c["time"] != estate_time_label():
                continue
            if _c["place"] != estate_here:
                continue
            return _c
        return None

    def estate_cast_seen_mark(eid):
        """记下播过的遭遇 id（幂等）。"""
        _s = getattr(store, "estate_cast_seen", None)
        if _s is None:
            _s = []
            store.estate_cast_seen = _s
        if eid not in _s:
            _s.append(eid)

    def estate_cast_speaker(who):
        """遭遇说话人映射（无 Character 的 NPC ⇒ None 纯旁白）。

        ⚠️ 门禁 ⑫「who 可解析」**直接从本函数体解析合法键**（⛔ 不另抄一份白名单，35lz）
        ⇒ 加 NPC 只需在这里加一行，门禁自动跟着认。
        """
        return {
            "hisae": hisae,
            "yamabe": yamabe,
            "tsujimura": tsujimura,
            "shizuma": shizuma,
            "marie": marie,
            "kanae": kanae,
            "kisarazu": kisarazu,
            "makkato": makkato,
            "horii": horii,
            # 宫古（伙房女佣）：角色集 §十六 明载「仅动作描写（尖叫）／无直接台词」
            #   ⇒ 无 Character 对象，刻意不给值 ⇒ .get() 返回 None ⇒ 纯旁白。
            #   ⚠️ 本键仍须登记：门禁 ⑫「who 可解析」直接解析本字典的键，
            #      不登记 ⇒ 判幽灵键（立绘能上屏但点击无响应＝死交互）。
            "miyako": None,
        }.get(who)
