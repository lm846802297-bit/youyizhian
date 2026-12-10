# ============================================================================
# systems/quant_rebuttal.rpy —— 定量反证引擎（M-2 / P0-B）
# ----------------------------------------------------------------------------
# 来源：《那种可能性早已料及》借鉴分析 §四 M-2 ＋ §六 P0-B
# 数据：data/quant_constraints.rpy（QUANT_CONSTRAINTS / QUANT_AXES）
# UI  ：screens/quant_panel.rpy（填数面板）· screens/hypothesis_ui.rpy（入口）
#
# ★ 它做什么：
#   玩家对着**已登记的量**自己填一个数（"伊都的双脚是死后多久被切下的？"），
#   系统只回三态之一——说得通／对不上／还不够。**不解释、不给答案。**
#
# ⛔⛔ 五条铁律（改本文件前必读）
#   ① 【只扫已登记量】——未登记的 cid／未登记的 axis → 一律 "insufficient"。
#      ⛔ 绝不近似、绝不外推、绝不猜（MEMORY §三：原作没给的数字不发明）。
#   ② 【只回三态，不说哪里错】——回执文本只有"说得通／对不上／还不够"，
#      ⛔ 不指出错在哪个数、不给正确值、不给提示（§0.5 第 0 档静默纪律）。
#   ③ 【只读，不判分】——⛔ 绝不修改 hs_results／Flag／层门／任何进度。
#      本引擎只往 `qr_attempts_log` 追加一条**无评价**的尝试记录。
#   ④ 【不是升层钥匙】——定量反证是**同一层内的排除工具**，
#      ⛔ 不得用它推翻 L1–L5 任一层（与 P0-A「审计不是判分」同纪律）。
#   ⑤ 【不显示总数】——面板不报"共 N 条"（A.5 神秘感守则）。
#
# ★ 与既有 P0-A（rebuttal_audit）的分工（⛔ 不要混淆）
#   P0-A = 陈列式：把玩家**已经给出的否定**并置（"同一条现象你碰了不止一次"）。
#   P0-B = 作答式：让玩家**填一个数**，用原作明示的量去卡这个数。
#   二者互不依赖、并存。
# ============================================================================

# ---- 「量钥匙」解锁记录（本 run；只记录，不判分、不改任何 Flag/层门）----
default qr_solved = {}


init python:

    # ---------------- 数据读取（延迟读取，避开 init 顺序）----------------

    def quant_constraints():
        """取约束表。

        Returns:
            dict —— QUANT_CONSTRAINTS；表不存在或为空时返回 {}（零副作用）。
        """
        return dict(getattr(store, "QUANT_CONSTRAINTS", None) or {})

    def quant_get(cid):
        """取单条约束；不存在时返回 {}（⛔ 不抛异常、不猜测）。"""
        return dict(quant_constraints().get(str(cid)) or {})

    def quant_registered_axes():
        """已登记判定轴集合。"""
        _ax = getattr(store, "QUANT_AXES", None) or {}
        return set(str(_k) for _k in _ax.keys())

    def quant_is_registered(cid):
        """该 cid 是否已登记。"""
        return str(cid) in quant_constraints()

    def quant_sorted_cids():
        """面板用：已登记 cid 的稳定顺序。"""
        return sorted(quant_constraints().keys())

    def quant_has_any():
        """是否存在已登记约束（UI 用它决定是否显示入口）。"""
        return len(quant_constraints()) > 0

    def quant_question_available(cid):
        """Only clues actually visible in this run may open a question."""
        clue = quant_get(cid).get("clue")
        return bool(clue and has(clue) and clue in (getattr(store, "clue_order", None) or []))

    def quant_available_cids():
        return [cid for cid in quant_sorted_cids() if quant_question_available(cid)]

    def quant_source_entry(cid):
        if not quant_question_available(cid):
            return {}
        clue = quant_get(cid).get("clue")
        return (getattr(store, "clue_meta", None) or {}).get(clue, {}) or {}

    # ---------------- 数值化（⛔ 不猜：非数值一律 None）----------------

    def quant_to_number(value):
        """把玩家输入转成 float；任何非数值一律返回 None。

        ⛔ 铁律 ①：**不做中文数字转换、不做近似**——原作原文是中文数字，
        但玩家作答用阿拉伯数字；若填"三十"则视为 insufficient，不替玩家翻译。
        """
        if value is None:
            return None
        if isinstance(value, bool):
            return None
        if isinstance(value, (int, float)):
            return float(value)
        _s = str(value).strip()
        if not _s:
            return None
        try:
            return float(_s)
        except Exception:
            return None

    # ---------------- 主判定（三态）----------------

    def quant_check(cid, value):
        """定量反证判定。

        Args:
            cid   约束 ID（QUANT_CONSTRAINTS 的键）
            value 玩家填入的数（数字或数字串）

        Returns:
            "consistent"   与已登记量相容
            "violated"     与已登记量冲突
            "insufficient" 未登记／非数值／kind 非法（⛔ 一律不猜）
        """
        _c = quant_get(cid)
        if not _c:
            return "insufficient"                      # ⛔ 未登记 → 不猜
        if str(_c.get("axis", "")) not in quant_registered_axes():
            return "insufficient"                      # ⛔ 轴未登记 → 不猜
        _v = quant_to_number(value)
        if _v is None or not (float("-inf") < _v < float("inf")):
            return "insufficient"
        if _c.get("whole_number") and not _v.is_integer():
            return "insufficient"
        _kind = str(_c.get("kind", ""))
        try:
            if _kind == "leq":
                return "consistent" if _v <= float(_c.get("value")) else "violated"
            if _kind == "geq":
                return "consistent" if _v >= float(_c.get("value")) else "violated"
            if _kind == "eq":
                return "consistent" if _v == float(_c.get("value")) else "violated"
            if _kind == "range":
                _lo = float(_c.get("lo"))
                _hi = float(_c.get("hi"))
                return "consistent" if _lo <= _v <= _hi else "violated"
        except Exception:
            return "insufficient"
        return "insufficient"                          # kind 非法 → 不猜

    # ---------------- 尝试记录（只记录，不判分）----------------

    def quant_attempt(cid, value):
        """记一次尝试并返回三态。

        ⛔ 铁律 ③：只往 `qr_attempts_log` 追加**无评价**的记录；
        ⛔ 绝不改 hs_results／Flag／层门。失败也不抛异常。
        ⭐ 三态为 consistent 时另记 `qr_solved[cid]`（「量钥匙」解锁依据，见下）。
        """
        _r = quant_check(cid, value)
        try:
            _log = getattr(store, "qr_attempts_log", None)
            if _log is None:
                _log = []
                store.qr_attempts_log = _log
            _log.append({
                "cid": str(cid),
                "value": str(value),
                "result": str(_r),
            })
            if _r == "consistent":
                quant_mark_solved(cid)
        except Exception:
            pass
        return _r

    def quant_attempts():
        """读回尝试记录（只读副本）。"""
        return list(getattr(store, "qr_attempts_log", None) or [])

    def quant_attempt_count(cid=None):
        """某条（或全部）的尝试次数——仅供开发核对，⛔ 不在 UI 显示总数。"""
        _all = quant_attempts()
        if cid is None:
            return len(_all)
        return len([_a for _a in _all if _a.get("cid") == str(cid)])

    # ---------------- 「量钥匙」：让"自己算对了"成为否掉某张卡的前提 ----------------
    # 数据：data/quant_constraints.rpy → QUANT_CARD_LOCKS（sid → cid）
    # ⛔ 纪律：只锁 ⭕ 伪解答卡；只拦 UI 提交；不改 hs_results／层门；算错静默。

    def quant_card_locks():
        """取「量钥匙」登记表；不存在或为空时返回 {}（零副作用）。"""
        return dict(getattr(store, "QUANT_CARD_LOCKS", None) or {})

    def quant_card_lock(sid):
        """该卡登记的「量钥匙」cid；未登记返回 ""。

        ⛔ 未登记 ⇒ 不锁（返回 ""）——⛔ 绝不为没登记的量造依赖。
        """
        return str(quant_card_locks().get(str(sid), "") or "")

    def quant_has_lock(sid):
        """该卡是否登记了「量钥匙」。"""
        return bool(quant_card_lock(sid))

    def quant_solved(cid):
        """本 run 是否已把该约束算对（只读）。"""
        return str(cid) in (getattr(store, "qr_solved", None) or {})

    def quant_mark_solved(cid):
        """记下"这一条算对了"。

        ⛔ 只写 `qr_solved`——不改 hs_results／Flag／层门，不判分、不揭示任何反证。
        """
        _s = getattr(store, "qr_solved", None)
        if _s is None:
            _s = {}
            store.qr_solved = _s
        _s[str(cid)] = True

    def quant_card_ready(sid):
        """该卡是否已满足「量钥匙」前提。

        Returns:
            True  —— 未登记量钥匙，或已算对（可正常提交）
            False —— 已登记但尚未算对（UI 应把提交改为"先算一算"）
        """
        _cid = quant_card_lock(sid)
        if not _cid:
            return True
        return quant_solved(_cid)

    def quant_lock_line(sid):
        """未满足时的玩家可见一行独白。

        ⛔ 铁律 ②：不得出现数字、不得指出该算什么、不得暗示答案——
        只说"这笔数得我自己先算出来"（香月第一人称，与既有独白同调）。
        """
        if not quant_has_lock(sid) or quant_card_ready(sid):
            return ""
        return "（在否掉它之前，有一笔数得我自己先算出来。）"

    # ---------------- 回执文案（⛔ 只说三态，不解释）----------------

    def quant_reply_text(result):
        """三态 → 玩家可见一行。

        ⛔ 铁律 ②：不得出现数字、不得出现"正确／错误／应该／因为"等
        解释或引导词——玩家只该知道自己"被卡住了"，不该知道答案。
        """
        return {
            "consistent": "说得通。",
            "violated": "对不上。",
            "insufficient": "还不够。",
        }.get(str(result), "还不够。")

    def quant_reply_color(result):
        """三态 → 回执颜色（沿用假设面板既有色系：金／红／灰）。"""
        return {
            "consistent": "#b8924a",
            "violated": "#c07a7a",
            "insufficient": "#8a8075",
        }.get(str(result), "#8a8075")

    # ---------------- 面板会话状态（仅 UI 用）----------------

    def qr_open(cid):
        """选中一条约束，清空上一轮输入与回执。"""
        store.qr_sel = str(cid) if quant_question_available(cid) else ""
        store.qr_input = ""
        store.qr_reply = ""

    def qr_submit():
        """提交当前输入 → 记录一次尝试 → 存回执（三态）。"""
        if not quant_question_available(getattr(store, "qr_sel", "")):
            store.qr_reply = ""
            return
        store.qr_reply = quant_attempt(store.qr_sel, getattr(store, "qr_input", ""))
