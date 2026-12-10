# -*- coding: utf-8 -*-
# ============================================================================
# systems/action_system.rpy —— 玩家行动系统（P0 骨架 · 2026-10-10）
# ----------------------------------------------------------------------------
# 定位：把散落各阶段的**玩家行动**统一记录，供终局「行动回顾」与结局判定消费。
#   ⭐ 设计文档：docs/02_系统设计/玩家行动系统_阶段行动_设计方案_20261010.md
#   ⭐ 借鉴总库：docs/02_系统设计/解密推理游戏_全量借鉴总库_20261010.md
#
# 五类行动（方案 §二）：
#   ① 移动/探索   explore   —— 去某地（search_hub／search_* 重访）
#   ② 找人/对话   talk      —— 找某人说话（对质／试探／沉默）
#   ③ 物品动作   item      —— 使用/出示/藏起/拆开某物
#   ④ 立场动作   stance    —— 在众人面前表态/行动
#   ⑤ 演说       speech    —— 对 NPC/众人发表推理（L1 已实装）
#
# ★ 设计纪律（与 player_behavior.rpy 同款）：
#   · 全部幂等；只追加、不删除（回档不丢行动记录）。
#   · 行动记录**永不参与层门判定、永不判对错**——层门只认 Flag（flags.rpy）。
#   · ⛔ 不显示计数与缺口（宪法 C3）：本表只记录，UI 侧不得呈现 x/N。
#   · ⛔ 不剧透后果（宪法 C4）：行动 id 与文案不得暗示通向哪个结局。
#   · 写入函数命名 act_*（action），剧本不要直接 append 这些表。
#   · 本文件**不建 UI**，回顾屏在 screens/。
# ============================================================================
init offset = -2


# ============================================================================
# 运行时状态（随存档；回档不回溯已写下的记录本身）
# ============================================================================

# 行动流水：一次行动一条
default action_log = []
# 来访次数（可重复；供「第 N 次来这里」的差异演出用）
default act_visit_counts = {}

# ══════════════════════════════════════════════════════════════════════
# 调查风格两轴（2026-10-10 · 行动后果强化 · 主人方案）
# ----------------------------------------------------------------------
#   轴一 **主动 ↔ 克制**：追问/凑近/动手  ↔  不追问/不看/算了
#   轴二 **共情 ↔ 冷静**：对人的温度      ↔  只关注事实
#
#   ⭐ 设计纪律（⛔ 逐条守）：
#     · 只**累加**，⛔ 不判定对错、⛔ 不参与层门（同 action_log 纪律）
#     · ⛔ 玩家面**不显示任何数值**（C3 零分母）——只通过 NPC 台词差异体现
#     · 轴值可为负（克制/冷静方向）；初始 0
#     · 供「NPC 记得你是什么样的人」的**台词差分**消费（末期/对质段）
# ══════════════════════════════════════════════════════════════════════
default style_active = 0      # 主动轴（正=主动/追问；负=克制/旁观）
default style_warm = 0        # 共情轴（正=有温度；负=只关注事实）
# {"id": "d3_find_yugao",          # 行动 id（全局唯一）
#  "kind": "talk",                  # 五类之一 explore/talk/item/stance/speech
#  "stage": "d3",                   # 阶段（d1-d7/ending/ch1-ch3）
#  "node": "d3_interview",          # 触发节点 label
#  "choice": "find_yugao_first",    # 玩家选的具体动作
#  "flag": "L5_ACT_FIND_YUGAO",     # 影响的独立 flag（L5_ACT_* 命名空间）
#  "trust": {"kisarazu": 5},        # 信任度影响（可选，⛔ 不显示数值）
#  "week": 1,
#  "text": "（我决定先找夕颜。）"}   # 回顾屏显示文案（第一人称·叙事化）


# ============================================================================
# 写入函数（act_*）
# ============================================================================
init python:

    def act_record(action_id, kind, stage, node, choice="", text="",
                   flag=None, trust=None, stance=None):
        """记录一次玩家行动。幂等：同一 id 在同一周目只记一次。

        action_id —— 全局唯一 id（建议 `<stage>_<verb>_<object>`，如 d3_find_yugao）
        kind      —— explore / talk / item / stance / speech
        stage     —— 阶段（d1-d7 / ch1-ch3 / ending）
        node      —— 触发节点 label
        choice    —— 玩家选的具体动作（同一节点的不同选择用不同 choice）
        text      —— 回顾屏显示文案（第一人称叙事化，⛔ 不含层名/机制词）
        flag      —— 影响的 flag（⛔ 独立命名空间 L5_ACT_*，不占 H/R/U）
        trust     —— 信任度影响 dict，如 {"kisarazu": 5}（⛔ UI 不显示数值）
        stance    —— 立场标记（可选，复用 pb_record_stance 体系）
        """
        try:
            _week = _act_week()
            # 幂等：同一 id 在同一周目不重复记
            for _r in store.action_log:
                if _r.get("id") == action_id and _r.get("week") == _week:
                    return
            store.action_log.append({
                "id": action_id,
                "kind": kind,
                "stage": stage,
                "node": node,
                "choice": choice,
                "flag": flag,
                "trust": dict(trust or {}),
                "stance": stance,
                "week": _week,
                "text": text,
            })
            # 影响的 flag（供结局判定；⛔ 独立命名空间）
            if flag:
                try:
                    setattr(store, flag, True)
                except Exception:
                    pass
            # 信任度（复用 trust_choice 体系）
            # 🔴 2026-10-14 修：原写 `trust_choice("trust", _who, None, None) if _delta > 0 else None`
            #    ⇒ ① **负值被静默丢弃**（else 分支是 None）② `_delta` 的**数值**从头到尾
            #       没被使用——只用了它的符号。
            # ⚠️ 口径订正（同期取证）：`trust_choice()`（`systems/flags.rpy:271`）**只认
            #    `trust_kazuki`（对叙述者香月的信任度，`data/variables.rpy:42`，是唯一有
            #    结局依赖的信任变量——`systems/ending_profile.rpy:44`／`data/ending_variants.rpy:8`）**。
            #    dict 的 key 只被当作 `cid` 传进去当追记锚点，**⛔ 不参与「信任谁」的路由**。
            #    ⇒ 本参数实质＝「对叙述者信任的**符号杠杆**」：正 → +5、负 → −5，
            #      ⛔ 不是「对某个角色的信任度」。
            #    全库唯一调用点＝`script/d5_makkato.rpy:746`（`trust={"kisarazu": 3}`
            #    ⇒ 实际是 `trust_kazuki +5`，与其 `:741` 注释「木更津会记得」不符，已同步订正注释）。
            # ⛔ 「按角色分信任」已裁定**不做**（2026-10-14 主人裁定）：写点仅 1 处、读点 0，
            #    牵连结局判定；将来要做＝单点后果另立规格，⛔ 非按角色信任轴（见规格 §七·二）。
            if trust:
                try:
                    for _who, _delta in trust.items():
                        trust_choice("doubt" if _delta < 0 else "trust", _who, None, None)
                except Exception:
                    pass
        except Exception:
            pass

    def act_done(action_id):
        """该行动是否被做过（任意周目）。供门控用。

        🔴 2026-10-10 改名：原名 act_has 含子串 "has("，
           会被 check_rpy C-06 的 has("X") 正则误判为「引用未定义 flag」⇒ FATAL。
           ⛔ 新增查询函数勿再以 _has( 结尾（同坑）。
        """
        try:
            for _r in store.action_log:
                if _r.get("id") == action_id:
                    return True
        except Exception:
            pass
        return False

    # ⚠️ 2026-10-10 清理（P1）：原 `act_done_this_week()` 与兼容别名
    #   `act_has = act_done` / `act_has_this_week` **已删除**——取证结论：
    #     · 全库**零消费点**（仅定义处引用）；昵称是「改名防撞车」的遗留
    #     · 本周目判定需求已由 `act_count_this_week()` / `action_review_rows()` 承接
    #   ⛔ 若将来需本周目单点判定，请重新加函数（⛔ 勿以 `_has(` 结尾——check_rpy C-06 坑）

    # ────────────────────────────────────────────────────────────────────
    # 来访次数（可重复计数；区别于 action_log 的幂等一次性记录）
    #   用途：「第 N 次来这里」的差异演出——第 2 次起追加一句（⛔ 不与既有旁白重复）
    #   ⛔ 零分母：次数只供内部分支判定，⛔ 不得在玩家面显示「第 N 次」（C3）
    # ────────────────────────────────────────────────────────────────────
    def act_note_visit(action_id):
        """登记一次来访（可重复累加）。返回本次是第几次（1 起）。"""
        try:
            _d = store.act_visit_counts
            _n = int(_d.get(action_id, 0)) + 1
            _d[action_id] = _n
            return _n
        except Exception:
            return 1

    def act_visits(action_id):
        """取某行动的累计来访次数（0＝没去过）。"""
        try:
            return int(store.act_visit_counts.get(action_id, 0))
        except Exception:
            return 0

    # ────────────────────────────────────────────────────────────────────
    # 调查风格两轴（接口）
    # ────────────────────────────────────────────────────────────────────
    def style_note(active=0, warm=0):
        """给两轴打点。active/warm 可正可负，累加。

        ⭐ 用法（剧本在观察型选择的分支内调）：
            $ style_note(active=1)        # 追问、凑近、动手
            $ style_note(active=-1, warm=1)  # 不追问但关心对方
            $ style_note(warm=-1)         # 只关注事实
        ⛔ 不判对错、不进层门、玩家面不显示数值（C3）
        """
        try:
            store.style_active = int(getattr(store, "style_active", 0)) + int(active)
            store.style_warm = int(getattr(store, "style_warm", 0)) + int(warm)
        except Exception:
            pass

    def style_active_level():
        """主动轴档位：-1 克制 / 0 中性 / 1 主动（供台词差分取档）。"""
        try:
            _v = int(getattr(store, "style_active", 0))
            return 1 if _v >= 3 else (-1 if _v <= -3 else 0)
        except Exception:
            return 0

    def style_warm_level():
        """共情轴档位：-1 冷静 / 0 中性 / 1 有温度。"""
        try:
            _v = int(getattr(store, "style_warm", 0))
            return 1 if _v >= 3 else (-1 if _v <= -3 else 0)
        except Exception:
            return 0

    # ────────────────────────────────────────────────────────────────────
    # ⭐ 四象限：两轴组合 ＝ 四种「调查者身份」（2026-10-10 深化）
    #   主动＋共情 ＝ 追问者     ｜ 主动＋冷静 ＝ 审讯者
    #   克制＋共情 ＝ 陪伴者     ｜ 克制＋冷静 ＝ 记录者
    #   ⛔ 纪律：四象限**不判优劣**（都是有效玩法）——只给不同的 NPC 反应与终局总结
    #   ⛔ 玩家面不显示象限名（C3/C4）——只作**内部分支**
    # ────────────────────────────────────────────────────────────────────
    # ────────────────────────────────────────────────────────────────────
    # ⭐ 符号档（2026-10-10 · 可达性审计后新增）
    #   用途：**早期消费点**（剧情前段、打点少）用「倾向」而非「档位」。
    #
    #   🔴 为什么需要（可达性审计发现的真缺陷）：
    #     `style_*_level()` 阈值 ±3，但 D1 只有 9 个打点、共情轴仅能累积 +2
    #     ⇒ 早期用 level/quadrant 的差分**恒不触发**（死分支）。
    #     且 `style_quadrant()` 需**两轴都达档**（＝min），早期更不可能。
    #
    #   ⭐ 判据：**早期看倾向（sign），中后期看档位（level）**
    #     · D1/D2 → sign（玩家刚做几个选择，只能看出偏向）
    #     · D3 起 → level/quadrant（已有足够点数形成风格）
    #   ⛔ 与 level 同纪律：只读不评、不进层门、玩家面不显示
    # ────────────────────────────────────────────────────────────────────
    def style_active_sign():
        """主动轴倾向：+1 偏主动 / 0 无偏向 / −1 偏克制。"""
        try:
            _v = int(getattr(store, "style_active", 0))
            return 1 if _v > 0 else (-1 if _v < 0 else 0)
        except Exception:
            return 0

    def style_warm_sign():
        """共情轴倾向：+1 偏温度 / 0 无偏向 / −1 偏冷静。"""
        try:
            _v = int(getattr(store, "style_warm", 0))
            return 1 if _v > 0 else (-1 if _v < 0 else 0)
        except Exception:
            return 0

    def style_quadrant():
        """返回 'press'（追问者）/ 'interrogate'（审讯者）/
        'company'（陪伴者）/ 'record'（记录者）/ 'neutral'（中性）。

        ⛔ 仅供内部分支取档；⛔ 不得把象限名显示给玩家（C4 无机制词）。
        """
        try:
            _a = style_active_level()
            _w = style_warm_level()
            if _a == 0 or _w == 0:
                return "neutral"
            if _a == 1 and _w == 1:
                return "press"
            if _a == 1 and _w == -1:
                return "interrogate"
            if _a == -1 and _w == 1:
                return "company"
            return "record"
        except Exception:
            return "neutral"

    # 四象限 → 叙事化自述（⛔ 无数字、⛔ 无象限名）
    STYLE_QUAD_LINES = {
        "press": ("（我一直在问。问到最后，有些话是他们主动说的。）",
                  "（我一直没忘他们也是人。）"),
        "interrogate": ("（我问得很紧。有些话是被我问出来的。）",
                        "（我把他们的话记下来，别的不必多想。）"),
        "company": ("（我大多没有说话。我只是在旁边。）",
                    "（他们愿意说的时候，我就在那里。）"),
        "record": ("（我听，我记。我不打扰。）",
                   "（话是话，人是人。我分得清。）"),
    }

    def style_quadrant_lines():
        """四象限的叙事化自述（2 句）。⛔ 中性/未知返回空列表。"""
        try:
            return list(STYLE_QUAD_LINES.get(style_quadrant(), []))
        except Exception:
            return []

    # ⚠️ 2026-10-10 清理（P1）：原 `style_summary_rows()` **已删除**——
    #   已被 `style_quadrant_lines()` **取代**（四象限比两轴逐句更细、更贴玩家）。
    #   ⛔ 勿恢复：两个风格总结接口并存会让消费点分叉（我实测差点误用）。

    # ⚠️ 2026-10-10 修复：`ACT_EXPLORE_IDS` 曾被删除操作**误伤**（正则吃掉了它）——
    #   当时 `_act_explore_count()` 立刻在门禁报错（2 项 FAIL）⇒ 已恢复。
    #   ⭐ 教训（同 35cm 一族）：**删代码块的正则 ⛔ 别跨块贪婪**，
    #      必须用「精确锚点 + 显式终止」；删后**必跑门禁**（本次正是门禁抓到的）。
    # 五个「探索点」（供 p18 看客／p19 勤勉者 的结局判定）
    #   ⛔ 零分母：本表只供内部判定，⛔ 不得在玩家面显示「x/5」（C3）
    ACT_EXPLORE_IDS = (
        "d1_visit_gate",           # 地狱之门
        "d2_visit_ito_room",       # 伊都房间
        "d2_visit_portrait_hall",  # 肖像廊
        "d3_visit_storage",        # 储藏室
        "d5_visit_lakeboat",       # 湖心小船
    )

    def _act_explore_count():
        """主动探索过的不同点数（0-5，仅供结局判定；玩家面不显示）。"""
        try:
            # 正文也会登记来访次数（如储藏室、湖心船），但不算自由调查。
            # 自由调查入口记录独立行动；跨周目仍按地点去重。
            return sum(1 for _i in ACT_EXPLORE_IDS if act_done(_i))
        except Exception:
            return 0

    # ⚠️ 2026-10-10 清理（P1）：原 `act_by_kind(kind)` / `act_by_stage(stage)`
    #   **已删除**——取证结论：全库零消费点，且**专用函数语义更准**：
    #     · 探索点计数 → `_act_explore_count()`（⛔ 不用 act_by_kind("explore")）
    #     · 回顾屏分组 → `action_review_rows_refined()`（内部按 stage 分组）
    #   ⭐ 设计判据：**离散/专用判定优于通用集合查询**（可读、可测、检查器能断言）

    def act_count():
        """⛔ 仅供内部判定用，⛔ 不得在玩家面显示（宪法 C3 零分母）。"""
        try:
            return len(store.action_log)
        except Exception:
            return 0

    def _act_week():
        try:
            return getattr(store, "week_count", 1)
        except Exception:
            return 1


# ============================================================================
# 终局消费（回顾屏取数；纯函数，不判对错、不评分）
# ============================================================================
init python:

    def action_review_rows():
        """终局「行动回顾」屏的数据行。

        返回 [(阶段标签, 文案), ...]，按阶段分组、按记录顺序。
        ⛔ 不含「你做了 N 件事」类计数（宪法 C3）；⛔ 不提示通向哪个结局（C4）。

        🔴 2026-10-10 修正 A（剧透/矛盾审计）：**只取本周目**。
           原因：存在**同周目互斥的行动**（如 d4_trust_kisarazu「我相信他」
           vs d4_verify_ossuary「我要自己去看那口棺」——认同→E1 停下／验证→继续主线，
           同一周目只能选一条）。若不按周目过滤，二周目回顾屏会**同时列出**
           这两句互相矛盾的话 ⇒ 玩家看到自己说了相反的两句话＝出戏。
           ⭐ 判据：回顾屏讲的是「**这一路**」——上周目的事不该出现在本周目的回顾里。
           ⚠️ 与结局门控用的 act_done（任意周目，贴 flag 跨周目继承）**不同口径**：
              门控从宽（做过就算，不惩罚），回顾从严（只讲本周目，不出戏）。
        """
        rows = []
        try:
            _week = _act_week()
            _seen = set()
            for _r in store.action_log:
                if _r.get("week") != _week:
                    continue          # ← 只取本周目（修正 A）
                _txt = _r.get("text") or ""
                if not _txt:
                    continue
                # 同周目去重（同一行动只显一次）
                if _r.get("id") in _seen:
                    continue
                _seen.add(_r.get("id"))
                rows.append((_r.get("stage", ""), _txt))
        except Exception:
            pass
        return rows

    def act_count_this_week():
        """本周目行动数（⛔ 仅供内部判定／门控，⛔ 不得在玩家面显示——C3 零分母）。

        用于终局回顾屏的「是否值得打开」判定：本周目无行动则不打扰玩家。
        """
        try:
            _week = _act_week()
            return sum(1 for _r in store.action_log if _r.get("week") == _week)
        except Exception:
            return 0


    # ────────────────────────────────────────────────────────────────────
    # 回顾屏「精选」（2026-10-10 P0 优化）
    #   🔴 问题：行动接入 131 处后，一周目走满可记录 48 处
    #      ⇒ 回顾屏会列 30+ 行，玩家要滚很久（刷屏）
    #   ⭐ 解法：**按 stage 精选**——每个阶段最多取 N 条（保留最早与最晚，
    #      中间抽样），让回顾读起来像「一路的剪影」而非流水账
    #   ⛔ C3 零分母：⛔ 绝不写「还有 N 条」/「共 N 条」——**静默精选**
    #   ⛔ C17：⛔ 不提示「你漏了什么」
    # ────────────────────────────────────────────────────────────────────
    ACTION_REVIEW_PER_STAGE = 3      # 每阶段最多展示条数（可调）

    def action_review_rows_refined(per_stage=None, stage_filter=None):
        """回顾屏**精选**行：(stage, text) 列表。

        规则：
          · 按 stage 分组，每组最多 `per_stage` 条（默认 ACTION_REVIEW_PER_STAGE=3）
          · 组内取「**首条 ＋ 末条 ＋ 中间等距抽样**」——保留开头与收尾的手感
          · stage_filter 给定时只取该 stage（供密室庄章末回顾用）
        ⛔ 静默精选：玩家**看不到**被省略的条数（C3 零分母）
        """
        try:
            _rows = action_review_rows()
            _n = int(per_stage if per_stage is not None else ACTION_REVIEW_PER_STAGE)
            if _n <= 0:
                return _rows
            _groups = {}
            _order = []
            for _st, _tx in _rows:
                if stage_filter is not None and _st != stage_filter:
                    continue
                if _st not in _groups:
                    _groups[_st] = []
                    _order.append(_st)
                _groups[_st].append(_tx)
            _out = []
            for _st in _order:
                _items = _groups[_st]
                if len(_items) <= _n:
                    _picked = _items
                elif _n == 1:
                    _picked = [_items[0]]
                elif _n == 2:
                    _picked = [_items[0], _items[-1]]
                else:
                    # 首 ＋ 末 ＋ 中间等距（N-2 个）
                    _mid_n = _n - 2
                    _picked = [_items[0]]
                    _step = (len(_items) - 1) / float(_mid_n + 1)
                    for _k in range(1, _mid_n + 1):
                        _picked.append(_items[int(round(_step * _k))])
                    _picked.append(_items[-1])
                for _t in _picked:
                    _out.append((_st, _t))
            return _out
        except Exception:
            return action_review_rows()

    # ⚠️ 2026-10-10 撤销：原计划加 `action_review_rows_stage("manor")` 供密室庄章末回顾，
    # ⚠️ 2026-10-10 撤销：原计划加 `action_review_rows_stage("manor")` 供密室庄章末回顾，
    #   但取证发现**密室庄已有章末回顾**（manor.rpy 章末勘查回响旁白，主人拍板 v5.5；
    #   该处 v5.7 已删隐藏计数阈值）⇒ 再加会重复 ⇒ 撤销。
    #   （保留 `stage_filter` 参数——主线回顾将来若需按阶段取，可直接复用。）

    # ⚠️ 2026-10-10 清理（P1）：原 `action_ending_signature()` **已删除**——
    #   取证：13 个结局分支**用了 0 次**（全用离散判定 `act_done("具体id")` ×17
    #   与 `act_count()` ×5）。⭐ **离散判定是更好的设计**（可读／可测／检查器能断言），
    #   「行动签名集合」属设计期设想，未被采用。
    #   ⛔ 若将来真需要集合视图，请在**明确有消费点**时再加。
