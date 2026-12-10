# -*- coding: utf-8 -*-
# ============================================================================
# systems/player_behavior.rpy —— 玩家行为记录中心（L6/E6 收据的数据来源）
# ----------------------------------------------------------------------------
# 合并三个本手册收敛出的小缺口（v2.1 新增，2026-10-02）：
#   ① 剧场前预断     pre_judgments   —— F.4 剧场无交互是定稿，本表只记"剧场前你怎么想"
#   ② 立场双轨       stance_records —— 说出口的态度(said_aloud) vs 手帐真实立场(inner_stance)
#   ③ 递证日志       relay_log      —— 对质时你递了什么/扣了什么/有没有自主反驳
#   ④ 读档记录       revision_log   —— 每次读档＝重来一次（回档=拒绝，圣经附 G.1）
#
# ★ 设计纪律（与 flags.rpy 同款）：
#   · 全部幂等；只追加、不删除（回档不丢行为记录——这正是 E6 收据的前提）。
#   · 这里的记录**永不参与层门判定、永不判对错**；层门只认 Flag（flags.rpy）。
#   · persistent 跨周目汇总（不可回退，ADR-004）；逐条流水 revision_log 随存档。
#   · 写入函数命名 pb_*（player behavior），剧本不要直接 append 这些表。
#   · 本文件**不建 UI**，UI 在 screens/（pre_judgment.rpy / e6_receipt.rpy）。
# ============================================================================
init offset = -2

# ============================================================================
# 运行时状态（随存档；回档不回溯已写下的记录本身）
# ============================================================================

# ① 预断：一场一条
default pre_judgments = []
# {"theater_id":"L1","unit":"U-1","week":1,"layer":1,
#  "blocks":["馆内人","心理密室"],"skipped":False}

# ② 立场：剧场/口头结论后一条（表面态度与内心立场分离）
default stance_records = []
# {"theater_id":"L1","speaker":"kisarazu","layer":1,"week":1,
#  "said_aloud":"agree|silence|object",
#  "inner_stance":"agree|doubt|oppose",
#  "linked_card":None}

# ③ 递证：对质一场一条
default relay_log = []
# {"scene":"d7_church","relayed":["H12"],"withheld":["R06"],"player_led":False}

# ④ 改稿流水：一次读档一条
default revision_log = []
# {"at_label":"...","choice_was":"...","changed_to":"...","week":1}

# ⑤ 玩家自己的判断（密室讲义树保留下来的解释；不是现象 Flag，不参与任何层门判定）
default player_judgments = []
# {"unit":"U-1","week":1,"kept":["心理密室——证词本身做了手脚", ...]}


# ============================================================================
# persistent 跨周目汇总（不可回退；E6 收据"厚度"的来源，对应 R23）
# ============================================================================
init python:
    if not hasattr(persistent, "pb_total_revisions"):
        persistent.pb_total_revisions = 0       # 总改稿（读档）次数
    if not hasattr(persistent, "pb_self_overturns"):
        persistent.pb_self_overturns = 0       # 自己推翻过自己结论的次数
    if not hasattr(persistent, "pb_disagreements"):
        persistent.pb_disagreements = 0        # 内心对立(oppose)次数
    if not hasattr(persistent, "pb_refusal_layers"):
        persistent.pb_refusal_layers = []       # 写下保留意见的层（list，可持久化）
    if not hasattr(persistent, "pb_player_led"):
        persistent.pb_player_led = 0           # 玩家主导反驳次数


# ============================================================================
# 写入函数（剧本唯一入口；幂等、护栏）
# ============================================================================
init python:

    def pb_record_prejudgment(theater_id, unit, layer, blocks, skipped=False):
        """剧场前预断。blocks 为词块列表（可空＝'我还看不出来'，合法）。"""
        try:
            store.pre_judgments.append({
                "theater_id": theater_id, "unit": unit,
                "layer": layer, "week": _pb_week(),
                "blocks": list(blocks or []), "skipped": bool(skipped),
            })
        except Exception:
            pass

    def pb_record_stance(theater_id, speaker, layer, said_aloud, inner_stance, linked_card=None):
        """剧场/结论后立场。said_aloud∈agree/silence/object；inner_stance∈agree/doubt/oppose。"""
        try:
            store.stance_records.append({
                "theater_id": theater_id, "speaker": speaker,
                "layer": layer, "week": _pb_week(),
                "said_aloud": said_aloud, "inner_stance": inner_stance,
                "linked_card": linked_card,
            })
            if inner_stance == "oppose":
                persistent.pb_disagreements += 1
        except Exception:
            pass

    def pb_record_relay(scene, relayed=None, withheld=None, player_led=False):
        """对质递证。relayed/withheld 为 H/R id 列表；player_led＝玩家自主举证反驳。"""
        try:
            store.relay_log.append({
                "scene": scene, "relayed": list(relayed or []),
                "withheld": list(withheld or []), "player_led": bool(player_led),
            })
            if player_led:
                persistent.pb_player_led += 1
        except Exception:
            pass

    def pb_log_revision(at_label, choice_was="", changed_to=""):
        """一次读档/改稿。通常由 after_load 自动调，关键抉择点也可手动打点。"""
        try:
            store.revision_log.append({
                "at_label": at_label, "choice_was": choice_was,
                "changed_to": changed_to, "week": _pb_week(),
            })
            persistent.pb_total_revisions += 1
        except Exception:
            pass

    def pb_note_overturn():
        """玩家亲手推翻自己之前的说法/假设卡（在 hypothesis_system 替换旧卡时调）。"""
        try:
            persistent.pb_self_overturns += 1
        except Exception:
            pass

        # 2026-12-10：成就——第一次推翻自己先前的结论
        try:
            unlock_achievement("self_overturn")
        except Exception:
            pass

    def pb_note_refusal(layer):
        """结案文书写了'保留意见/我不完全认同'。layer 为层号(1..5)。"""
        try:
            _l = int(layer)
            if _l not in persistent.pb_refusal_layers:
                persistent.pb_refusal_layers.append(_l)
        except Exception:
            pass

    def pb_record_judgment(unit, kept, eliminated=None):
        """密室讲义树结束：玩家为某单元留下的私人推理链。
        kept      —— 保留下来的解释文本列表；
        eliminated—— 排除项及其依据 H 的列表 [(候选文本, 依据H或None), ...]，可空。
        只留痕、供 E6 收据与回看；不污染现象 Flag 库、不判对错。"""
        try:
            store.player_judgments.append({
                "unit": unit, "week": _pb_week(),
                "kept": list(kept or []),
                "eliminated": list(eliminated or [])
            })
        except Exception:
            pass

    def _pb_week():
        try:
            return getattr(store, "week_count", 1)
        except Exception:
            return 1

    # ---- after_load：每次读档自动记一笔"改稿"（回档=改稿，圣经附 G.1）----
    def _pb_on_after_load():
        try:
            _name = renpy.get_name() or "（存档点）"
            pb_log_revision(_name, "(本次载入)", "(回到此处重写)")
        except Exception:
            pass


# ============================================================================
# E6 收据取数（纯函数；不判对错、不评分，只把行为摊开）
# ============================================================================
init python:

    def e6_receipt_rows():
        """返回收据屏要逐条陈列的行（list of (label, value)）。

        全部来自真实行为日志，无一条编造。没有'正确答案回顾'、没有评分。
        """
        rows = []
        try:
            revs = store.revision_log
            rows.append(("你一共重来了多少次", str(persistent.pb_total_revisions)))
            # 零分母铁律：无打点来源/为 0 的行整行不显示，不写"0 次"占位
            if persistent.pb_self_overturns:
                rows.append(("其中，你亲手推翻过自己的说法",
                             str(persistent.pb_self_overturns) + " 次"))
            rows.append(("在侦探面前，你内心其实并不认同",
                          str(persistent.pb_disagreements) + " 次"))
            if persistent.pb_refusal_layers:
                _n = len(persistent.pb_refusal_layers)
                rows.append(("你写下的结案文书里，附过保留意见", str(_n) + " 份"))
            if persistent.pb_player_led:
                rows.append(("对质时你主导过的反驳",
                             str(persistent.pb_player_led) + " 次"))

            # 预断与"最终被众人接受的结论"是否一致——只陈列，不评对错
            pj = [p for p in store.pre_judgments if not p.get("skipped")]
            if pj:
                rows.append(("你曾在开演前先下过判断", str(len(pj)) + " 场"))

            # 递证里"该递没递"的
            withheld_total = sum(len(r.get("withheld", [])) for r in store.relay_log)
            if withheld_total:
                rows.append(("有证据，你当时选择没有递出去", str(withheld_total) + " 次"))

            # 玩家亲手筛出来的密室解释（密室讲义树 kept；非空才显示）
            _pj_kept = [j for j in store.player_judgments if j.get("kept")]
            if _pj_kept:
                _n_kept = sum(len(j["kept"]) for j in _pj_kept)
                rows.append(("你亲手筛出来的密室解释", str(_n_kept) + " 条"))
            # 玩家亲手排除过、并挑了现场作依据的不成立解释（私人推理链；非空才显示）
            _n_elim = sum(len(j.get("eliminated", [])) for j in store.player_judgments)
            if _n_elim:
                rows.append(("你亲手排除过的不成立解释", str(_n_elim) + " 条"))

            # 待人接物：你这七天对哪几个人动过心/留过心（态度回响的来源；非空才显示）
            _touched = e6_receipt_people_touched()
            if _touched:
                rows.append(("在这七天里，你对这些人动过心", "、".join(_touched)))
        except Exception:
            pass
        return rows

    def e6_receipt_last_line():
        """收据最后一行固定文案位（圣经 A.5/H.5.6 规格）。不宣称真相，把矛头留给读的人。"""
        return "—— 纸写到这儿，没有下一句了。读它的人是谁，你比谁都清楚。"

    def e6_receipt_people_touched():
        """待人接物：你这七天对哪几个人动过心/留过心（态度回响的来源）。
        返回可读短句 list[str]；空列表则收据整行不显示。
        这些 flag 由各 script 的待人接物 menu 埋点写入（store.*），不判对错、不参与层门。
        ⭐ [剧本杀借鉴 · 2026-10-12] 新增「咽下去的话」族：把"没说出口"也算作待人接物的一笔
        ——剧本杀的私人信息不对称在本作落在行动面（说/不说）而非数据面（可见性）。
        数据源 = act_done(id)（action_system.rpy:114，任意周目做过即 True），⛔ 不用新 flag、
        ⛔ 不判对错、⛔ 不与层门/线索挂钩；文案为玩家面收据体（同族既有形态 :234）。"""
        touched = []
        try:
            if getattr(store, "walked_with_kisarazu", False):
                touched.append("你追上过木更津")
            if getattr(store, "greeted_tsujimura", False):
                touched.append("你跟辻村打过招呼")
            if getattr(store, "waved_at_twins", False):
                touched.append("你对那对双胞胎挥过手")
            if getattr(store, "talked_to_yugao", False):
                touched.append("你听完了夕颜的话")
            if getattr(store, "cared_for_mitsue", False):
                touched.append("你问过雾绘累不累")
            if getattr(store, "softened_for_sugihiko", False):
                touched.append("你懂得了菅彦这个父亲")
            if getattr(store, "suspected_makkato", False):
                touched.append("你一开始就留心了麦卡托")
            # 咽下去的话：只说"没说"，不说"该不该说"（⛔ C5 禁归因措辞）
            if act_done("d2_say_nothing"):
                touched.append("有句话，你没有说出口")
            if act_done("d3_let_it_go"):
                touched.append("山部那个下午，你没有追下去")
            # [剧本杀借鉴 · P2-a · 2026-10-13] L4 动机段「不再追问」也算一笔
            #   ⛔ 只说"停在哪儿"，不说"该不该问"（C5）；⛔ 收据体非角色台词
            if act_done("d8_stop_asking"):
                touched.append("那个动机，你停在了半路上")
            # [剧本杀借鉴 · P3 · 2026-10-14] 与上成对的「追问到底」一支（:1066 → ch10_l4_motive ✅ 可达收据屏）
            #   ⛔ 同样只写"停在哪／问到哪"，不写该不该（C5）
            if act_done("d8_press_motive"):
                touched.append("那个动机，你追问到了底")
            # ⛔ 灭口分叉两支（d8_pretend_unaware → n4_unresolved_outro / d8_steal_a_glance → n4_killed_outro）
            #   两个结局都以 full_restart 收尾，永远到不了本收据屏
            #   ⇒ ⛔ 两支都不登记，免留永不出现的空行（判据 35gm：登记前先反向走可达性）
            # [剧本杀借鉴 · P3 · 2026-10-14] 姊妹支已成对的三处「没留心／没追问」：
            #   d3_watch_yamabe（p2 门控）／d4_ask_about_book（p2 门控）／d3_ask_about_fable（收据+p2）
            #   均已消费 ⇒ 这里补「没做」的那一支，⛔ 零归因只写做过没做过
            if act_done("d3_watch_yamabe_off"):
                touched.append("山部那串时辰，你没有留那个心")
            if act_done("d4_listen_about_book"):
                touched.append("那本书的来路，你没有先问")
            if act_done("d3_let_her_talk"):
                touched.append("夕颜讲的那个寓言，你没有追问下去")
            # [剧本杀借鉴 · P3-1 · 2026-10-13]「问过／陪过」的正面配对：
            #   只记"你做过"，不记"你做对了"（⛔ C5 归因层禁）
            if act_done("d3_ask_about_fable"):
                touched.append("夕颜讲的那个寓言，你追问过")
            if act_done("d1_sit_and_wait"):
                touched.append("他等的那阵子，你陪着一起等过")
        except Exception:
            pass
        return touched

    def e6_receipt_judgment_details():
        """私人推理链明细（供 E6 收据屏展开回看；空列表则外层整段不显示）。
        返回 [{"unit","kept":[...],"eliminated":[(候选文本, 依据可读名 or None)]}, ...]。
        排除依据存的是 H 的 cid，这里翻成 clue_meta 里的标题；翻不回就显示原 cid。"""
        out = []
        try:
            cm = store.clue_meta or {}
            for j in (store.player_judgments or []):
                kept = [str(k) for k in (j.get("kept") or [])]
                elim = []
                for e in (j.get("eliminated") or []):
                    if isinstance(e, (list, tuple)) and len(e) >= 1:
                        cand = str(e[0])
                        why = e[1] if len(e) >= 2 else None
                        why_name = None
                        if why:
                            why_name = (cm.get(why) or {}).get("title") or str(why)
                        elim.append((cand, why_name))
                if kept or elim:
                    out.append({"unit": j.get("unit", "?"), "kept": kept, "eliminated": elim})
        except Exception:
            pass
        return out

    def e6_receipt_prejudgment_details():
        """剧场前预断明细（与推理链明细对称；空列表则外层整段不显示）。
        返回 [{"layer": x, "blocks": [...]}]，跳过玩家主动"跳过"的场。"""
        out = []
        try:
            for p in (store.pre_judgments or []):
                if p.get("skipped"):
                    continue
                blocks = [str(b) for b in (p.get("blocks") or [])]
                if blocks:
                    out.append({"layer": p.get("layer", "?"), "blocks": blocks})
        except Exception:
            pass
        return out

    def e6_receipt_stance_details():
        """立场明细：只挑你"没买账"的场（内心反对 oppose / 存疑 doubt），agree 不列。
        返回 [{"layer":x, "who":"木更津", "how":"反对/存疑"}]，按发生顺序。空则外层整段不显示。"""
        # 🔴 2026-10-11 补「nobody」：N3「谁都不信」版记的是 speaker="nobody"
        #   （`script/n3_vote.rpy:341`），⛔ 原样落进本映射缺口 ⇒ 玩家面直接打出英文 id
        #   「nobody」（四不：⛔ 无开发者术语）。判据 35dw 同族「写入侧有值 ≠ 读侧有名字」，
        #   由 `tools/check_ending_variant_marks.py` ⑧ 固化（断言全库 speaker 字面量 ⊆ 本表）。
        _who = {"kisarazu": "木更津", "makkato": "麦卡托", "kazuki": "香月",
                "narrator": "叙述者", "nobody": "两位侦探"}
        _how = {"oppose": "没买账", "doubt": "存疑"}
        out = []
        try:
            for s in (store.stance_records or []):
                inner = s.get("inner_stance")
                if inner not in ("oppose", "doubt"):
                    continue
                out.append({
                    "layer": s.get("layer", "?"),
                    "who": _who.get(s.get("speaker"), str(s.get("speaker", "?"))),
                    "how": _how.get(inner, inner),
                })
        except Exception:
            pass
        return out

    def e6_receipt_relay_details():
        """递证明细：列出你在对质里实际递过证据、或主导过反驳的场次。
        返回 [{"scene":..., "proofs":[已递证据可读名...], "led":bool}]，空则外层整段不显示。
        证据 cid 翻 clue_meta 标题；翻不回显示原 cid。"""
        out = []
        try:
            cm = store.clue_meta or {}
            for r in (store.relay_log or []):
                relayed = r.get("relayed") or []
                led = bool(r.get("player_led"))
                if not relayed and not led:
                    continue
                proofs = []
                for c in relayed:
                    proofs.append((cm.get(c) or {}).get("title") or str(c))
                out.append({"scene": r.get("scene", "?"), "proofs": proofs, "led": led})
        except Exception:
            pass
        return out

    def e6_receipt_aloud_details():
        """嘴上表态明细：只挑香月真正当众说出口的（said_aloud 非 silence）。
        内心独白屏里 said_aloud 恒 silence，不列；只列对质等真开了口的地方。
        返回 [{"layer","who","how"}]。空则外层整段不显示。"""
        # 「nobody」同 `e6_receipt_stance_details()`（N3「谁都不信」版，⛔ 不留英文 id）
        _who = {"kisarazu": "木更津", "makkato": "麦卡托", "kazuki": "香月",
                "narrator": "叙述者", "nobody": "两位侦探"}
        _how = {"object": "嘴上没有示弱", "doubt": "嘴上含糊带过", "agree": "嘴上应了下来"}
        out = []
        try:
            for s in (store.stance_records or []):
                said = s.get("said_aloud")
                if said in (None, "", "silence"):
                    continue
                out.append({
                    "layer": s.get("layer", "?"),
                    "who": _who.get(s.get("speaker"), str(s.get("speaker", "?"))),
                    "how": _how.get(said, said),
                })
        except Exception:
            pass
        return out


# ============================================================================
# 旧存档存量迁移：Flag 键名归一（2026-09-18 A 系列改名配套）
# ----------------------------------------------------------------------------
# ⛔ 为什么需要：flags.resolve_flag_id() 只在**写入时**（add_clue / has）归一键名，
#   而**旧存档的 collected / clue_order / clue_meta 里已经存着旧键**，
#   不经过写入路径 → 不会被迁移。实测后果（旧档模拟探针 _a_flag_save_probe）：
#     · 手帐「自证」条件页取不到条目（clues_by_cat("A") 为空）→ 整页不出现；
#     · 旧键不在 CLUES 合并表 → 条目渲染缺字段；
#     · L4 批注（CLUE_ANNOTATIONS 按新键登记）取不到。
#   ⇒ 必须在读档时补一次**存量迁移**。
#
# ⛔ 纪律：只搬键名，不改内容、不删条目、不动层门；
#   幂等（第二次调用无操作）；全程 try 护栏，迁移失败不得阻断读档。
# ============================================================================
init python:

    def migrate_legacy_flag_ids():
        """把存量容器里的旧键名迁移为当前 canonical 键名。幂等。

        返回迁移条数（仅供探针断言）。
        """
        moved = 0
        try:
            aliases = dict(CLUES_R_LEGACY_ALIASES)
        except Exception:
            return 0
        if not aliases:
            return 0

        # ---- collected：就地替换，保持出现顺序 ----
        try:
            _new = []
            for _c in store.collected:
                if _c in aliases:
                    _nc = aliases[_c]
                    if _nc not in _new:
                        _new.append(_nc)
                        moved += 1
                elif _c not in _new:
                    _new.append(_c)
            store.collected[:] = _new
        except Exception:
            pass

        # ---- clue_order：就地替换 ----
        try:
            _no = []
            for _c in store.clue_order:
                if _c in aliases:
                    _nc = aliases[_c]
                    if _nc not in _no:
                        _no.append(_nc)
                elif _c not in _no:
                    _no.append(_c)
            store.clue_order[:] = _no
        except Exception:
            pass

        # ---- clue_meta：搬字典，并把 category 从旧类纠正为新类 ----
        try:
            _nm = {}
            for _c, _meta in store.clue_meta.items():
                _nc = aliases.get(_c, _c)
                if _nc != _c and _nc not in _nm:
                    _nm[_nc] = dict(_meta)
                    # ⚠️ 关键：旧档把该条目标成 R，改名后必须纠正为 A，
                    #    否则 clues_by_cat("A") 仍取不到、自证页不出现。
                    _nm[_nc]["category"] = _nc[:1]
                elif _nc not in _nm:
                    _nm[_nc] = _meta
            store.clue_meta.clear()
            store.clue_meta.update(_nm)
        except Exception:
            pass

        return moved


# ============================================================================
# after_load：Ren'Py 8 无 config.after_load 钩子（同工程 brain_core.rpy 已注明），
# 改用特殊 label `after_load`——读档后引擎自动 call 它。全工程此 label 唯一。
#
# 2026-09-18：先跑存量迁移（旧键名归一），再记改稿流水。
#   顺序要点：迁移必须先于 pb_log_revision()，
#   否则收据里可能把"旧键"当作一条未识别的行为记进去。
# ============================================================================
init python:
    def _restore_d4_snow_return():
        # This legacy statement was the call to ff_d4 after the snow branch.
        # Match only the measured old return address; leave unrelated frames intact.
        legacy = ("game/script/d4_sizuma.rpy", 1345875967, 11907)
        stack = renpy.get_return_stack()
        if legacy in stack:
            renpy.set_return_stack([
                "d4_snow_return_to_ossuary" if node == legacy else node
                for node in stack
            ])
            renpy.block_rollback()

label before_main_menu:
    # Apply legacy progression repairs before menus and galleries read persistent data.
    $ _ensure_week_persistent()
    $ record_r_key_achievement_ids()
    return

label after_load:
    # Restore legacy week progress before loaded story state evaluates week gates.
    $ _ensure_week_persistent()
    $ ai_reset_after_load()
    $ _restore_d4_snow_return()
    $ restore_story_day()
    $ restore_evidence_rotate_after_load()
    $ migrate_legacy_flag_ids()
    $ record_r_key_achievement_ids()
    $ restore_guillotine_clue_after_load()
    # 老存档兼容（2026-11-16 乙方案）：对进入过、可能提前离开的现场静默补齐 required。
    #   必须在迁移之后（旧键已归一）；不记仪式点击、不弹 toast、不播完成音。
    $ _backfill_visited_required()
    $ restore_selected_evidence_after_load()
    $ refresh_hisae_evidence_text_after_load()
    $ _pb_on_after_load()
    # 听觉畸变兜底：读档回低层后，把环境床音量对齐到当前层（修高层抽音不回退）
    $ reconcile_layer_audio()
    return
