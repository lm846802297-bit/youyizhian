# -*- coding: utf-8 -*-
# ============================================================================
# data/solution_unlock.rpy —— 档案「解答」逐条解锁判据（2026-10-09）
# ----------------------------------------------------------------------------
# ★ 主人需求：「档案里的推理解答应该得有解锁门槛，要游戏里玩家得出这个推理才能解锁」
# ★ 设计文档：docs/02_系统设计/档案解答逐条解锁门槛_设计方案_20261009.md
#
# ★ 67 条 proof 分三类，判据各不相同（实测分类见设计文档 §一）：
#   A. 有卡 43 条（A-P-* 37 ＋ A-X* 6）→ hs_results[card] 有值
#   B. L 系 4 条（L1–L4）           → RC 链 / 结案记录
#   C. H 系 20 条（H1–H20）         → 结案文书的玩家主张（answers）
#
# ★ 为什么 C 类用「结案文书主张」而不是别的（设计文档 §二 C-2）：
#   · ⛔ C-1（复用 ATTRIBUTION_EDGES.evidence）已证伪——它的 evidence 混了
#     L8368（原作行号）／11.2（章节号）／L2（层号），**不是游戏内可收集的线索**；
#   · ✅ persistent.closure_history 记录的是**玩家亲手写下的「你此刻相信的解释」**
#     （layer_closure_report.rpy:296），**这正是"玩家得出了这个推理"的直接证据**。
#
# ★ 结案文书的可选答案（layer_closure_report.rpy:16-115，⛔ 原样引用勿改）：
#   L1: cause_of_death  = 斩首/毒杀/溺死/刺杀
#       beheading_meaning = 演给在场众人看的/毁尸灭迹、让人认不出/凶手一时失控/某种宗教仪式
#       locked_room_guess = 像搭好的舞台布景，先存疑/凶手用了某种机械机关/凶手从窗户出入/门其实根本没锁
#   L2: lock_room_type  = 内部门锁/窗户逃走/钥匙调换/心理密室
#       culprit_position = 外来者/馆内人/死者自己/叙述者
#   L3: true_culprit    = 日纱婆婆/雾绘/麦卡托/香月
#       motive          = 复仇/灭口/遗产/信仰
#   L4: identity_replacement = 没有这种事/日纱其实就是椎月/雾绘其实是加奈绘/香月不是香月
#       core_truth           = 复仇杀人/身份替换/诅咒杀人/遗产争夺
#   L5: narrator_truth  = 香月是清白的/香月是共犯/香月就是凶手/香月不存在
#
# ★ 🔴 零分母铁律：⛔ 不出现「已解锁 N/67」；未解锁**不占位**（与现状同规）。
# ★ 🔴 反剧透：未解锁条目的**标题也不显示**——否则「香月单独主谋说」这标题本身就是剧透。
# ============================================================================

init -1 python:

    # ========================================================================
    # C 类：H1–H20 → 结案文书主张（玩家亲手写下的归因）
    # ------------------------------------------------------------------------
    # 结构：proof_id → [(layer_key, field_key, 可接受的答案 tuple)]
    # 语义：玩家在**任一**对应层写下**任一**可接受答案 ⇒ 解锁该条 proof
    # ⚠️ 逐条依据见每行注释（引总集 §17 H 系表 L1858-1879 的「假说」列）
    # ========================================================================
    SOLUTION_UNLOCK_CLAIMS = {
        # H1 香月单独主谋 → 玩家在 L5 写下「香月就是凶手」
        #   （⛔ 不在 L3 解锁：L3 的 true_culprit 选项里「香月」是**错的**那一项，
        #     但玩家有权选错——故 L3 也接受，见下）
        "H1": [("L5", "narrator_truth", ("香月就是凶手",)),
               ("L3", "true_culprit", ("香月",))],

        # H2 香月·椎月共谋 → L4 的「日纱其实就是椎月」＋ L5 的「香月是共犯」
        "H2": [("L5", "narrator_truth", ("香月是共犯",)),
               ("L4", "identity_replacement", ("日纱其实就是椎月",))],

        # H3 夕颜真凶 → L3 写下「真凶＝雾绘」（雾绘＝夕颜位）
        "H3": [("L3", "true_culprit", ("雾绘",))],

        # H4 第二层未被推翻（事实陈述）→ ⛔ 玩家不可能"得出"一个事实陈述
        #   设计文档 §三④ 推荐：改为「读到即解锁」⇒ 见 SOLUTION_UNLOCK_ALWAYS
        "H4": [],

        # H5 木更津布局／共犯 → L3 写下「真凶＝麦卡托」或 L4 的「香月不是香月」
        #   ⚠️ 无直接对应主张 ⇒ 用 L2 的 culprit_position（叙述者）作弱判据
        "H5": [("L2", "culprit_position", ("叙述者",))],

        # H6 椎月／日纱真凶 → L3 写下「真凶＝日纱婆婆」
        "H6": [("L3", "true_culprit", ("日纱婆婆",))],

        # H7 叙述者不可靠 → L2 的 culprit_position「叙述者」或 L5 的「香月就是凶手」
        "H7": [("L2", "culprit_position", ("叙述者",)),
               ("L5", "narrator_truth", ("香月就是凶手", "香月不存在"))],

        # H8 无限循环阶梯（元假说）→ 无可对应主张（元层）⇒ 归 ALWAYS
        "H8": [],

        # H9 清原被收买 → 无对应主张（该角色不在结案选项内）⇒ 归 ALWAYS
        "H9": [],

        # H10 奎因式挑战读者 → L1 的 beheading_meaning「演给在场众人看的」
        #   （互文层——玩家选了这个＝接受了"这是摆给读者看的"）
        "H10": [("L1", "beheading_meaning", ("演给在场众人看的",))],

        # H11 比拟由香月所设 → L3 的 motive「信仰」
        "H11": [("L3", "motive", ("信仰",))],

        # H12 绢代主谋·他人执行 → L4 的 identity_replacement「日纱其实就是椎月」
        "H12": [("L4", "identity_replacement", ("日纱其实就是椎月",))],

        # H13 苍鸦＝死神／有马案再还原 → L1 的 cause_of_death「斩首」＋ locked_room_guess「机械机关」
        "H13": [("L1", "locked_room_guess", ("凶手用了某种机械机关",))],

        # H14 香月操纵木更津 → L4 的 core_truth「复仇杀人」
        "H14": [("L4", "core_truth", ("复仇杀人",))],

        # H15 绢代＝安娜斯塔西娅外传脑补 → L4 的 identity_replacement「香月不是香月」
        "H15": [("L4", "identity_replacement", ("香月不是香月",))],

        # H16 彻底无解（元命题）→ 无对应主张 ⇒ 归 ALWAYS
        "H16": [],

        # H17 香月·夕颜共谋 → L3 的 true_culprit「雾绘」＋ L5「香月是共犯」
        "H17": [("L5", "narrator_truth", ("香月是共犯",))],

        # H18 静马局部参与 → 无对应主张 ⇒ 归 ALWAYS
        "H18": [],

        # H19 麦卡托布局 → L3 的 true_culprit「麦卡托」
        "H19": [("L3", "true_culprit", ("麦卡托",))],

        # H20 伊都自导 → L1 的 locked_room_guess「门其实根本没锁」
        "H20": [("L1", "locked_room_guess", ("门其实根本没锁",))],
    }

    # ========================================================================
    # 「读到即解锁」清单（设计文档 §三④ 推荐）
    # ------------------------------------------------------------------------
    # 这些条目**玩家不可能"得出"**——它们是元命题／事实陈述／不在任何结案选项内。
    # ⛔ 强制要求玩家"得出"＝永久锁死（不可达）。
    # 判据：看过《逻辑学讲义》末页（＝全局门槛）即可见。
    # ========================================================================
    SOLUTION_UNLOCK_ALWAYS = ("H4", "H8", "H9", "H16", "H18")

    # ========================================================================
    # B 类：L1–L4 的判据
    # ------------------------------------------------------------------------
    # L1 → 有 L1 结案记录
    # L2 → 有 L2 结案记录（⚠️ L2 无独立文书，用 L1 记录 ＋ 读到事实 ⇒ 归 ALWAYS 更稳）
    # L3 → 完成任一 RC_L3_* 链
    # L4 → 完成任一 RC_L4_* 链
    # ⚠️ L2 特例：设计文档 §三④ 已定「读到即解锁」⇒ 放 SOLUTION_UNLOCK_ALWAYS
    # ========================================================================
    SOLUTION_UNLOCK_LAYERS = {
        "L1": ("L1",),          # closure_history 含 layer=="L1"
        "L3": ("RC_L3_",),      # completed_reasoning_chains 含此前缀
        "L4": ("RC_L4_",),
    }

    # L2 归入「读到即解锁」（事实陈述，玩家不可能"得出"）
    SOLUTION_UNLOCK_ALWAYS = SOLUTION_UNLOCK_ALWAYS + ("L2",)

    # ========================================================================
    # 判据函数
    # ========================================================================

    def _su_closure_hits():
        """把 persistent.closure_history 摊平成 {(layer, field): 答案} 集合。

        ⛔ 纯只读：不改任何状态、不写 persistent。
        ⚠️ 跨周目累积（persistent 天然如此）——本周目没写、上周目写过，也算解锁。
           这是**有意为之**：主人要的是"玩家得出过这个推理"，不是"本周目得出"。
        """
        _hits = set()
        for _rec in (getattr(persistent, "closure_history", None) or []):
            if not isinstance(_rec, dict):
                continue
            _layer = str(_rec.get("layer", ""))
            _ans = _rec.get("answers", {}) or {}
            if not isinstance(_ans, dict):
                continue
            for _k, _v in _ans.items():
                _hits.add((_layer, str(_k), str(_v)))
        return _hits

    def su_claim_unlocked(pid, _hits=None):
        """C 类：玩家是否在结案文书里写下过该 proof 对应的主张。"""
        _need = SOLUTION_UNLOCK_CLAIMS.get(str(pid))
        if not _need:
            return False
        if _hits is None:
            _hits = _su_closure_hits()
        for _layer, _field, _answers in _need:
            for _a in _answers:
                if (_layer, _field, _a) in _hits:
                    return True
        return False

    def su_layer_unlocked(pid):
        """B 类：L1 看结案记录；L3／L4 看推理链完成情况。"""
        _need = SOLUTION_UNLOCK_LAYERS.get(str(pid))
        if not _need:
            return False
        _prefix = _need[0]
        if _prefix.startswith("RC_"):
            _done = getattr(store, "completed_reasoning_chains", None) or set()
            return any(str(_c).startswith(_prefix) for _c in _done)
        # 结案记录：closure_history 里出现过该层
        _hist = getattr(persistent, "closure_history", None) or []
        return any(isinstance(_r, dict) and str(_r.get("layer", "")) == _prefix
                   for _r in _hist)

    def su_card_submitted(pid):
        """A 类：玩家是否提交过该 proof 对应的假设卡。

        判据（设计文档 §二 A）：hs_results[card] 有值
          · verified／partial／rejected → ✅ 解锁（被否掉的读法更该让玩家看到为什么错）
          · thought → ✅ 解锁（玩家至少"提出过"这个念头——设计文档 §三③ 推荐档）
          · 无记录 → ⛔ 不解锁
        ⚠️ hs_results 是 per-run（随周目重置）——与卡系统同口径。
        """
        _cards = globals().get("SOLUTION_CARDS", {}) or {}
        _res = getattr(store, "hs_results", None) or {}
        # proof id → 卡 id（A-P-A1 → AP-A1；A-X1 → AP-X1）
        _cid = ""
        if str(pid).startswith("A-P-"):
            _cid = "AP-" + str(pid)[4:]
        elif str(pid).startswith("A-X"):
            _cid = "AP-" + str(pid)[2:]
        if not _cid or _cid not in _cards:
            return False
        return str(_res.get(_cid, "")) != ""

    def sg_unlocked(sid):
        """档案「解答」的**逐条解锁判据**（2026-10-09 · 主人裁定加门槛）。

        三类分流（设计文档 §四 推荐方案）：
          · ALWAYS 清单（元命题／事实陈述／无对应主张）→ 全局门槛过了即可见
          · A 类（有卡 43 条）→ 提交过该卡
          · B 类（L 系）      → 结案记录／推理链
          · C 类（H 系 20 条）→ 结案文书的玩家主张

        ⛔ 纯只读，不改任何状态。
        ⛔ 零分母：本函数只回答「这一条可不可见」，⛔ 不提供任何计数。
        """
        _sid = str(sid)
        if _sid in SOLUTION_UNLOCK_ALWAYS:
            return True
        if _sid in SOLUTION_UNLOCK_LAYERS:
            return su_layer_unlocked(_sid)
        if _sid in SOLUTION_UNLOCK_CLAIMS:
            return su_claim_unlocked(_sid)
        # 其余＝A 类有卡条目
        return su_card_submitted(_sid)
