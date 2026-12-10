# -*- coding: utf-8 -*-
# ============================================================================
# screens/hypothesis_ui.rpy —— 解答假设面板（手帐新玩法页 · 2026-09-29）
# ----------------------------------------------------------------------------
# 数据源：data/solution_cards.rpy（SOLUTION_CARDS）；判定走
#   systems/hypothesis_system.rpy（hs_visible / hs_drive_state / hs_submit）。
# 入口：systems/notebook_3d.rpy「假设」条件页（照「推理链」迁挂模式）。
#
# 结构（HSYS-01 任务书）：
#   顶部案别筛选（全部 / U1…U7 / P）→ 左列卡列表（仅 hs_visible 卡，
#   title＋nature 短标＋已提交标记）→ 右侧详情（title/nature/proposer/
#   summary/反证逐条）＋「提交这个假设」按钮。
# 提交结果着色：rejected 红调 / verified 青调 / partial 金调 / thought 灰调。
#
# ⛔ 铁律与既有规范：
#   · zorder 250 —— 高于 notebook_3d_screen(200)/quick_menu(100)，
#     低于 toast 层(300)（同 reasoning_chain_panel / memory_recon_panel 取值）
#   · 零分母：不显「共 N 张」「还有 N 条」（手帐铁律 A）
#   · 卡面文本一律过 hs_escape（防插值/标签注入＋剥 ** 标记）
#   · 提交动作走 hs_submit_ui（吞返回值，防 end_interaction）
#   · ESC / × 关闭（overlay 语义，绝不 Return()）
# ============================================================================

init python:
    # ---- 提交结果的着色/标记（key = result 类型）----
    def hs_result_color(result):
        if result == "rejected":
            return "#c07a7a"    # 红调：被证据驳回
        if result == "verified":
            return "#7fb8b8"    # 青调：随剧情层证实
        if result == "partial":
            return "#b8924a"    # 金调：还差些证据
        return "#a09588"        # 灰调：仅是记下的念头

    def hs_result_mark(result):
        return {"rejected": "✗", "verified": "✓", "partial": "△"}.get(result, "・")

    def hs_card_conflict_mark(sid):
        """该卡是否与另一已提交驳回卡矛盾？返回 ⚡ 或空串。"""
        for _pair in hs_conflict_pairs():
            if sid in _pair:
                return "⚡"
        return ""

    def hs_submit_button_label(sid):
        """根据当前状态动态生成提交按钮文案。"""
        _r = (hs_results or {}).get(sid)
        if _r == "rejected":
            _rev, _tot, _done = hs_revealed_rebuttals(sid)
            if _tot == 0:
                return "提交这个假设"
            if _done:
                return "再次提交（执念）"
            return "继续撞"
        if _r == "partial":
            return "再来一次"
        if _r == "thought":
            return "用证据撞它"
        return "提交这个假设"

    def hs_result_text(sid, result):
        """获取渐进式揭示的提交结果文本（含已揭示反证）。"""
        if result == "rejected":
            _rev, _tot, _done = hs_revealed_rebuttals(sid)
            if not _rev:
                return "（你撞到了它的软肋——但远不止于此。）"
            _lines = [hs_escape(hs_player_text(str(_r))) for _r in _rev]
            if not _done and _tot > len(_rev):
                _lines.append("（还有没亮出来的。）")
            return "\n".join(_lines)
        elif result == "partial":
            return "（你的证据还差些关键一环，尚不足以戳破它。）"
        elif result == "verified":
            return "✓ 已被证实"
        return "・记下的念头"

    def hs_panel_tool_toggle(mode, activate):
        # Clicking the active tool returns to the card view.
        if getattr(store, "hs_" + mode + "_mode"):
            _hs_set_mode(None)
        else:
            activate()

screen hypothesis_panel(initial_sel=None, initial_proof=False):
    """解答假设面板：案别筛选 + 卡列表 + 详情 + 提交（手帐同风格覆盖层）。

    ⚠️ 两个**可选**参数（2026-10-09 加，供真机截图探针用）：
       · initial_sel   初始选中的卡 sid（默认 None＝原行为「未选卡」）
       · initial_proof 初始展开证明（默认 False＝原行为「折叠」）
       ⛔ 生产路径不传，行为与加参数前**完全一致**（向后兼容）。
    """

    tag hypothesis_panel
    modal True
    zorder 250

    default hs_case = "all"   # 案别筛选："all" / hs_cases() 中的值
    default hs_sel = initial_sel      # 当前查看的卡 sid（可被探针预设）
    default _show_proof = initial_proof  # 逻辑证明展开态（A+ · solution_proofs · 2026-10-09）

    # 阅读字号随设置变化；顶部筛选与工具条保留固定尺寸以保持可点击。
    $ _hs_scale = preferences.text_size_scale

    $ _hs_close = [Function(_hs_set_mode, None), Hide("hypothesis_panel")]
    key "K_ESCAPE" action _hs_close

    # Re-evaluate storefront visibility after rollback/load even if submitted IDs did not change.
    $ _cards = [(_sid, SOLUTION_CARDS[_sid]) for _sid in SOLUTION_CARDS
                 if hs_visible(_sid)
                 and (hs_case == "all" or SOLUTION_CARDS[_sid].get("case") == hs_case)]

    add Solid("#0a0806ee")

    frame:
        xalign 0.5
        yalign 0.5
        xsize 1350
        ysize 1000
        background Solid("#14100c")
        padding (40, 30)

        vbox:
            spacing 14

            # ---- 标题 & 关闭 ----
            hbox:
                xfill True
                text "解答假设":
                    size 34
                    color "#e8e0d0"
                null width 300
                textbutton "×" action _hs_close:
                    style "nb_tab_btn"
                    text_size 30
                    xalign 1.0

            # ---- 案件进度总览（P0 #11）----
            $ _case_prog = hs_case_progress()
            if _case_prog:
                frame:
                    xfill True
                    background Solid("#14100c")
                    padding (10, 6)
                    hbox:
                        spacing 10
                        for _cp in _case_prog:
                            $ _rate = _cp["rate"]
                            $ _bar_col = hs_progress_bar_color(_rate)
                            # 🔴 2026-10-03 修复：容器 xsize 60，原写 int(_rate*0.8) 在
                            #   rate>75 时填充条(最大 80px)溢出 60px 背景 → 改 *0.6（100→60 正好满格）
                            $ _bar_w = int(_rate * 0.6) if _rate > 0 else 0
                            frame:
                                background Solid("#1c1810")
                                padding (8, 4)
                                hbox:
                                    spacing 6
                                    text _cp["case"]:
                                        size 13
                                        color "#a09588"
                                    # 进度条背景
                                    frame:
                                        xsize 60
                                        ysize 10
                                        background Solid("#2a2520")
                                        # 进度条填充
                                        if _bar_w > 0:
                                            frame:
                                                xsize _bar_w
                                                ysize 10
                                                background _bar_col
                                    # 百分比
                                    # 🔴 2026-10-03 修复：原写 "[{_rate}%]"——[...] 内是
                                    #   Python 插值，`{_rate}%` 恒为非法语法 → 只要进度块
                                    #   渲染（rate>0，即该案件提交过 ≥1 张卡）即 SyntaxError
                                    #   崩溃。rate 为 0-100 整数（hs_case_progress），改
                                    #   `[_rate]%` = 插值后接字面 %。
                                    if _rate > 0:
                                        text "[_rate]%":
                                            size 11
                                            color _bar_col
                                    else:
                                        text "—":
                                            size 11
                                            color "#4a4438"
                                    # 难度标记（P3 #23）
                                    $ _diff = hs_case_difficulty(_cp["case"])
                                    if _diff[0]:
                                        text _diff[0]:
                                            size 10
                                            color _diff[1]

            # ---- 案别筛选（全部 / U1…U7 / P）+ 组合模式开关 ----
            hbox:
                spacing 8
                $ _cases = ["all"] + hs_cases()
                for _c in _cases:
                    $ _lbl = "全部" if _c == "all" else hs_case_label(_c)
                    $ _on = (hs_case == _c)
                    $ _bg = Solid("#3a5520" if _on else "#2a2520")
                    $ _fg = "#f3e2bc" if _on else "#a09588"
                    # 热度指示器（仅非"全部"时显示）
                    $ _heat = hs_case_heat(_c) if _c != "all" else 0
                    $ _heat_bar = ""
                    $ _heat_color = "#404040"
                    if _c != "all" and _heat > 0:
                        $ _heat_color = hs_case_heat_color(_heat)
                        $ _heat_bar = " {}%".format(_heat)
                    button:
                        background _bg
                        hover_background Solid("#3a3530")
                        padding (14, 6)
                        # Do not leave an off-filter card selected or submittable.
                        action ([SetScreenVariable("hs_case", _c), SetScreenVariable("hs_sel", None), SetScreenVariable("_show_proof", False)] if hs_sel is not None and _c != "all" and SOLUTION_CARDS.get(hs_sel, {}).get("case") != _c else SetScreenVariable("hs_case", _c))
                        hbox:
                            spacing 4
                            text _lbl:
                                size 18
                                color _fg
                            if _heat_bar:
                                text _heat_bar:
                                    size 12
                                    color _heat_color
            # 工具与案别分行，避免按钮挤成竖排或超出画面。
            hbox:
                spacing 8
                $ _tl_on = store.hs_timeline_mode
                $ _tl_bg = Solid("#253040") if _tl_on else Solid("#2a2520")
                $ _tl_fg = "#6a9ab8" if _tl_on else "#8a8075"
                button:
                    background _tl_bg
                    hover_background Solid("#3a3530")
                    padding (14, 6)
                    action Function(hs_panel_tool_toggle, "timeline", hs_timeline_toggle)
                    text "📅 推理时间线":
                        size 16
                        color _tl_fg
                null width 8
                $ _notes_on = store.hs_notes_mode
                $ _notes_bg = Solid("#302a20") if _notes_on else Solid("#2a2520")
                $ _notes_fg = "#b8a070" if _notes_on else "#8a8075"
                button:
                    background _notes_bg
                    hover_background Solid("#3a3530")
                    padding (14, 6)
                    action Function(hs_panel_tool_toggle, "notes", hs_notes_toggle)
                    text "📝 推理笔记":
                        size 16
                        color _notes_fg
                null width 8
                $ _replay_on = store.hs_replay_mode
                $ _replay_bg = Solid("#2a2030") if _replay_on else Solid("#2a2520")
                $ _replay_fg = "#b87ab8" if _replay_on else "#8a8075"
                button:
                    background _replay_bg
                    hover_background Solid("#3a3530")
                    padding (14, 6)
                    action Function(hs_panel_tool_toggle, "replay", hs_replay_toggle)
                    text "📊 推理回放":
                        size 16
                        color _replay_fg
                null width 8
                $ _graph_on = store.hs_graph_mode
                $ _graph_bg = Solid("#203030") if _graph_on else Solid("#2a2520")
                $ _graph_fg = "#6ab8b8" if _graph_on else "#8a8075"
                button:
                    background _graph_bg
                    hover_background Solid("#3a3530")
                    padding (14, 6)
                    action Function(hs_panel_tool_toggle, "graph", hs_graph_toggle)
                    text "🕸 关联图":
                        size 16
                        color _graph_fg
                null width 8
                $ _echo_on = store.hs_echo_mode
                $ _echo_bg = Solid("#202a30") if _echo_on else Solid("#2a2520")
                $ _echo_fg = "#80a8b8" if _echo_on else "#8a8075"
                button:
                    background _echo_bg
                    hover_background Solid("#3a3530")
                    padding (14, 6)
                    action Function(hs_panel_tool_toggle, "echo", hs_echo_toggle)
                    text "📖 手帐回响":
                        size 16
                        color _echo_fg
                null width 8
                $ _route_on = store.hs_route_mode
                $ _route_bg = Solid("#2a3020") if _route_on else Solid("#2a2520")
                $ _route_fg = "#90b860" if _route_on else "#8a8075"
                button:
                    background _route_bg
                    hover_background Solid("#3a3530")
                    padding (14, 6)
                    action Function(hs_panel_tool_toggle, "route", hs_route_toggle)
                    text "🗺 路线图":
                        size 16
                        color _route_fg
                null width 8
                $ _combo_on = store.hs_combo_mode and not store.hs_timeline_mode
                $ _combo_bg = Solid("#3a3520") if _combo_on else Solid("#2a2520")
                $ _combo_fg = "#e8b84a" if _combo_on else "#8a8075"
                button:
                    background _combo_bg
                    hover_background Solid("#3a3530")
                    padding (14, 6)
                    action Function(hs_panel_tool_toggle, "combo", hs_combo_toggle)
                    text "⊕ 组合推理":
                        size 16
                        color _combo_fg
                # ---- 成就通知 ----
                if store.hs_achievement_toast:
                    $ _ach_names = hs_achievement_names()
                    if _ach_names:
                        text "◎ {}（已解锁 {}）".format(_ach_names[-1], len(_ach_names)):
                            size 14
                            color "#6a8542"
                        timer 4.0 action SetVariable("hs_achievement_toast", "")

            # 反思摘要可以越来越长；独立滚动，不把下方的卡片和提交按钮推出画面。
            viewport:
                id "hs_summary_scroll"
                xsize 1220
                ysize 210
                scrollbars "vertical"
                mousewheel True
                draggable True
                vbox:
                    spacing 8
                    # ---- 跨卡矛盾总览（提交过 >=2 张被驳卡且互相矛盾时显现）----
                    $ _conflict_pairs = hs_conflict_pairs()
                    if _conflict_pairs:
                        $ _cp_list = sorted(_conflict_pairs, key=lambda p: min(p))
                        frame:
                            xfill True
                            background Solid("#1c1410")
                            padding (12, 8)
                            hbox:
                                spacing 8
                                text "⚡ {} 组矛盾".format(len(_cp_list)):
                                    size 16
                                    color "#e8b84a"
                                text "（同案同族的判断互相打架——重新审视你的推理。）":
                                    size 14
                                    color "#8a8075"

                    # ---- 反证一致性审计（M-1 / P0-A · 2026-10-03 实装）----
                    # ★ 与上方 ⚡ 跨卡矛盾总览**并存不替换**：
                    #   ⚡ = 计数式（同案同族 ≥2 张被驳卡）；本区块 = 语义式（共享同一条现象）。
                    # ⛔ 铁律：只陈列不判定——不写"矛盾"、不指路、不评价、不显示总数（A.5）。
                    $ _rba_items = rba_audit()
                    if _rba_items:
                        frame:
                            xfill True
                            background Solid("#141a1c")
                            padding (12, 8)
                            vbox:
                                spacing 6
                                text "◎ 同一条现象，你碰了不止一次":
                                    size 16
                                    color "#7fb8b8"
                                for _rba_it in _rba_items:
                                    text rba_note_line(_rba_it):
                                        size 14
                                        color "#9a9285"
                                        xmaximum 1040

                    # ⛔ 「否定的否定」判定区块已于 2026-10-03 撤除
                    #    理由：**互斥命题同时为假不是矛盾**；且本作层间是"同一现象的多层异读且全部合法"，
                    #    判定式会把异读误判为玩家自相矛盾、撞碎六层结构。
                    #    🔴 2026-10-03 更正：勿再用『verified 无产生路径＝死代码』论证——
                    #    reasoning_system.rpy:184 会随推理链完成自动置 verified。结论不变。
                    #    故"两张互斥命题都被否掉"在本作**不构成矛盾**（两个都可只是"不完整"）。
                    #    判定通道数据已清空；引擎保留，待将来出现真正的"判定为假"语义再启用。
                    #    完整考据见 data/rebuttal_premises.rpy 文末。
                    # ✅ 保留的只有上方的**陈列**区块（只呈现关系，不判定任何东西）。

                    # ---- 定量反证（M-2 / P0-B · 2026-10-03 实装）----
                    # ★ 与上方 P0-A 陈列并存、互不依赖：
                    #   P0-A 陈列"同一条现象你碰了几次"；本区块让玩家**自己填一个数**，
                    #   系统只回三态之一（说得通／对不上／还不够），⛔ 不解释、不给答案。
                    # ⛔ 它不是升层钥匙：不碰层门、不判分、不显示总数（A.5 神秘感守则）。
                    if quant_has_any():
                        frame:
                            xfill True
                            background Solid("#1a1712")
                            padding (12, 8)
                            hbox:
                                spacing 10
                                text "◎ 定量反证":
                                    size 16
                                    color "#c8b98a"
                                textbutton "填一个数":
                                    action Show("quant_panel")
                                    text_size 14

                    # ---- 推理链联动通知 ----
                    if hs_chain_link_toast:
                        frame:
                            xfill True
                            background Solid("#141c14")
                            padding (12, 8)
                            hbox:
                                spacing 8
                                text "◎ 推理链完成":
                                    size 16
                                    color "#6a8542"
                                text "（某些判断的颜色变了。）":
                                    size 14
                                    color "#a09588"
                        timer 3.0 action SetVariable("hs_chain_link_toast", False)

                    # ---- 线索-假设关联提示（≥3 次提交后显现）----
                    $ _clue_hints = hs_clue_hints()
                    if _clue_hints:
                        frame:
                            xfill True
                            background Solid("#141820")
                            padding (12, 6)
                            for _hint, _hid in _clue_hints[:2]:
                                text _hint:
                                    size 14
                                    color "#7a9ab8"

                    # ---- 侦探风格标签（≥5 次提交后显现）----
                    if store.hs_style_label:
                        frame:
                            xfill True
                            background Solid("#1c1814")
                            padding (12, 6)
                            hbox:
                                spacing 8
                                text "{}: {}".format(store.hs_style_label, store.hs_style_desc):
                                    size 14
                                    color "#b8a070"

                    # ---- AI角色反应（P1 #15）----
                    if store.hs_style_reaction:
                        frame:
                            xfill True
                            background Solid("#14141c")
                            padding (12, 6)
                            text store.hs_style_reaction:
                                size 14
                                color "#8a80b8"
                                italic True

                    # ---- 共振通知 ----
                    if store.hs_resonance_toast:
                        frame:
                            xfill True
                            background Solid("#1a1c14")
                            padding (12, 6)
                            text store.hs_resonance_toast:
                                size 15
                                color "#6a8542"
                        timer 5.0 action SetVariable("hs_resonance_toast", "")

                    # ---- 假设残响（P1 #13）----
                    if store.hs_resonance_text:
                        frame:
                            xfill True
                            background Solid("#14141c")
                            padding (12, 6)
                            text store.hs_resonance_text:
                                size 15
                                color "#8a80b8"
                                italic True
                        timer 5.0 action SetVariable("hs_resonance_text", "")

            # ---- 主体：左列卡列表 + 右侧详情 ----
            hbox:
                spacing 16

                # ===== 左：卡列表（仅 hs_visible 卡）=====
                vbox:
                    spacing 6
                    if not _cards:
                        text "——（这里还没有可写下的假设。）":
                            size 17
                            color "#4a4438"
                    else:
                        viewport:
                            xsize 380
                            ysize 500
                            scrollbars "vertical"
                            mousewheel True
                            vbox:
                                spacing 6
                                for _sid, _cd in _cards:
                                    $ _r = hs_results.get(_sid)
                                    $ _mark = (hs_result_mark(_r) + " ") if _r else ""
                                    $ _mark_col = hs_result_color(_r) if _r else "#a09588"
                                    # 排除三态角标（Portopia §1 P1）：excluded/revisited 静默加角标
                                    $ _ex_st = hs_exclusion_state(_sid)
                                    if _ex_st == "revisited":
                                        $ _mark = _mark + "◈"
                                    elif _ex_st == "excluded":
                                        $ _mark = _mark + "◌"
                                    $ _cmark = hs_card_conflict_mark(_sid)
                                    $ _in_combo = _sid in (store.hs_combo_sel or [])
                                    $ _bg = Solid("#2a2520" if (hs_sel != _sid and not _in_combo) else "#3a4520")
                                    $ _action = Function(hs_combo_select, _sid) if store.hs_combo_mode else SetScreenVariable("hs_sel", _sid)
                                    $ _txt_col = "#e8b84a" if _cmark else _mark_col
                                    button:
                                        xfill True
                                        background _bg
                                        hover_background Solid("#3a3530")
                                        padding (12, 8)
                                        action _action
                                        vbox:
                                            spacing 2
                                            hbox:
                                                spacing 6
                                                text "[_mark][_cmark]":
                                                    size 17
                                                    color _txt_col
                                                text hs_escape(_cd.get("title", _sid)):
                                                    size 18
                                                    color "#e8e0d0"
                                            text hs_escape(hs_short_nature(_cd.get("nature", ""))):
                                                size 13
                                                color "#8a8075"

                # ===== 右：详情（时间线模式 / 组合模式 / 单卡模式）=====
                frame:
                    xsize 660
                    ysize 500
                    background Solid("#1a140c")
                    padding (20, 16)

                    # 工具统一使用固定高度的阅读区；长回放/回响也能翻到末尾。
                    $ _hs_tool = next((k for k in ("replay", "graph", "echo", "route", "notes", "timeline", "combo") if getattr(store, "hs_" + k + "_mode")), None)
                    for _tool_identity index _tool_identity in ([_hs_tool] if _hs_tool else []):
                        viewport:
                            id ("hs_tool_" + _hs_tool)
                            xsize 600
                            ysize 460
                            scrollbars "vertical"
                            mousewheel True

                            # ---- 终局推理回放（P1 #14）----
                            if store.hs_replay_mode:
                                $ _rep = hs_replay_summary()
                                vbox:
                                    spacing 12
                                    text "📊 推理回放":
                                        size int(24 * _hs_scale)
                                        color "#b87ab8"
                                    $ _rating = hs_replay_rating(_rep["total_submitted"], _rep["total_visible"])
                                    text "推理深度：{}".format(_rating):
                                        size int(18 * _hs_scale)
                                        color "#b8a070"
                                    # 综合评分（P3 #22）
                                    $ _overall = hs_overall_rating()
                                    text "综合评级：{}".format(_overall[0]):
                                        size int(22 * _hs_scale)
                                        color "#e8b84a"
                                    text _overall[1]:
                                        size int(14 * _hs_scale)
                                        color "#a09080"
                                    # 统计
                                    if _rep["total_submitted"] > 0:
                                        frame:
                                            xfill True
                                            background Solid("#1c1820")
                                            padding (12, 8)
                                            hbox:
                                                spacing 20
                                                text "✗ 驳回 {}".format(_rep["rejected"]):
                                                    size int(15 * _hs_scale)
                                                    color "#c07a7a"
                                                text "✓ 证实 {}".format(_rep["verified"]):
                                                    size int(15 * _hs_scale)
                                                    color "#7fb8b8"
                                                text "△ 部分 {}".format(_rep["partial"]):
                                                    size int(15 * _hs_scale)
                                                    color "#b8924a"
                                    null height 4
                                    # 风格
                                    if _rep["style_label"]:
                                        frame:
                                            xfill True
                                            background Solid("#1c1814")
                                            padding (12, 8)
                                            text "{}: {}".format(_rep["style_label"], _rep["style_desc"]):
                                                size int(15 * _hs_scale)
                                                color "#b8a070"
                                    # 成就
                                    if _rep["achievements"]:
                                        frame:
                                            xfill True
                                            background Solid("#141c14")
                                            padding (12, 8)
                                            vbox:
                                                spacing 4
                                                text "◎ 已解锁成就：":
                                                    size int(15 * _hs_scale)
                                                    color "#6a8542"
                                                for _ach in _rep["achievements"]:
                                                    text "  · {}".format(_ach):
                                                        size int(14 * _hs_scale)
                                                        color "#6a8542"
                                    # 推理模式（P2 #17）
                                    if _rep.get("mode_label"):
                                        frame:
                                            xfill True
                                            background Solid("#1c1c14")
                                            padding (12, 8)
                                            text "🗺 {}: {}".format(_rep["mode_label"], _rep["mode_desc"]):
                                                size int(15 * _hs_scale)
                                                color "#90a060"
                                    # 推理速度（P2 #20）
                                    if _rep.get("speed_label"):
                                        frame:
                                            xfill True
                                            background Solid("#141c1c")
                                            padding (12, 8)
                                            text "⏱ {}: {}".format(_rep["speed_label"], _rep["speed_desc"]):
                                                size int(15 * _hs_scale)
                                                color "#60a8a0"
                                    # 共振
                                    if _rep["resonance_cases"]:
                                        frame:
                                            xfill True
                                            background Solid("#1a1c14")
                                            padding (12, 8)
                                            # 🔴 2026-10-10 修（宪法 C3 零分母）：原写
                                            #   `"◎ 共振事件：{} 个案件（{}）".format(len(...), ...)`
                                            #   —— `len()` 是**动态总数**，玩家面出现「N 个案件」
                                            #   ＝暴露计数（违「不暴露计数与缺口」）。
                                            #   ⇒ 去掉计数，只列**哪几个**案件共振（信息量不减，
                                            #      因为没有"共几个"的缺口暗示）。
                                            text "◎ 共振事件：{}".format("、".join(_rep["resonance_cases"])):
                                                size int(15 * _hs_scale)
                                                color "#6a8542"
                                    # 时间线/笔记
                                    hbox:
                                        spacing 20
                                        text "📅 时间线：{} 条记录".format(_rep["timeline_count"]):
                                            size int(14 * _hs_scale)
                                            color "#6a9ab8"
                                        text "📝 推理笔记：{} 份".format(_rep["notes_count"]):
                                            size int(14 * _hs_scale)
                                            color "#b8a070"

                            # ---- 案件关联图（P2 #16）----
                            elif store.hs_graph_mode:
                                $ _conn_lines = hs_graph_connections_text()
                                vbox:
                                    spacing 12
                                    text "🕸 案件关联图":
                                        size int(24 * _hs_scale)
                                        color "#6ab8b8"
                                    if not _conn_lines:
                                        text "（还没有跨案关联——提交更多案件，关联会自动浮现。）":
                                            size int(17 * _hs_scale)
                                            color "#4a4438"
                                    else:
                                        text "（案件之间的关联——你的推理正在编织网络。）":
                                            size int(14 * _hs_scale)
                                            color "#8a8075"
                                        vbox:
                                            spacing 6
                                            for _line in _conn_lines:
                                                frame:
                                                    xfill True
                                                    background Solid("#141818")
                                                    padding (10, 6)
                                                    text _line:
                                                        substitute False
                                                        size int(15 * _hs_scale)
                                                        color "#6ab8b8"

                            # ---- 手帐回响页（P2 #18）----
                            elif store.hs_echo_mode:
                                $ _echo_text = hs_echo_generate()
                                vbox:
                                    spacing 12
                                    text "📖 手帐回响":
                                        size int(24 * _hs_scale)
                                        color "#80a8b8"
                                    # PATTERN 演出重演入口（决策 6-B；觉醒阈值 >= 10 时显示）
                                    if len(store.hs_reflect_fired) >= 10:
                                        textbutton "⟳ 重演这段演出":
                                            xalign 0.5
                                            text_size 16
                                            text_color "#b8924a"
                                            text_bold True
                                            text_font "fonts/SourceHanSerifSC-Regular.otf"
                                            background None
                                            hover_background Solid("#1a1a1a")
                                            action Function(_pattern_echo_trigger)
                                    frame:
                                        xfill True
                                        background Solid("#141820")
                                        padding (16, 12)
                                        text _echo_text:
                                            id "hs_echo_body"
                                            size int(16 * _hs_scale)
                                            color "#c8d8e0"
                                            line_leading 28

                            # ---- 推理复盘路线图（P3 #24）----
                            elif store.hs_route_mode:
                                $ _route_lines = hs_route_generate()
                                vbox:
                                    spacing 12
                                    text "🗺 推理复盘路线图":
                                        size int(24 * _hs_scale)
                                        color "#90b860"
                                    frame:
                                        xfill True
                                        background Solid("#141c14")
                                        padding (16, 12)
                                        vbox:
                                            spacing 6
                                            for _line in _route_lines:
                                                text _line:
                                                    substitute False
                                                    size int(15 * _hs_scale)
                                                    color "#c8d8a0"
                                                    line_leading 24

                            # ---- 推理笔记（P0 #12）----
                            elif store.hs_notes_mode:
                                $ _notes = dict(store.hs_case_notes)
                                vbox:
                                    spacing 12
                                    text "📝 推理笔记":
                                        size int(24 * _hs_scale)
                                        color "#b8a070"
                                    if not _notes:
                                        text "（还没有案件的推理足够深入——继续深挖案件，笔记会自动浮现。）":
                                            size int(17 * _hs_scale)
                                            color "#4a4438"
                                    else:
                                        text "（这些笔记是你判断的切片——案件的面貌正在成形。）":
                                            size int(14 * _hs_scale)
                                            color "#8a8075"
                                        vbox:
                                            spacing 10
                                            for _ncase in sorted(_notes.keys()):
                                                frame:
                                                    xfill True
                                                    background Solid("#1c1810")
                                                    padding (12, 8)
                                                    text hs_escape(_notes[_ncase]):
                                                        size int(15 * _hs_scale)
                                                        color "#c8bca8"
                                                        line_leading 24

                            # ---- 推理时间线 ----
                            elif store.hs_timeline_mode:
                                $ _tl = hs_timeline_get()
                                vbox:
                                    spacing 12
                                    text "📅 推理时间线":
                                        size int(24 * _hs_scale)
                                        color "#6a9ab8"
                                    if not _tl:
                                        text "（还没有提交过任何假设——时间线还是空白的。）":
                                            size int(17 * _hs_scale)
                                            color "#4a4438"
                                    else:
                                        text "（你写下判断的先后顺序——每个选择都在塑造案件的面貌。）":
                                            size int(14 * _hs_scale)
                                            color "#8a8075"
                                        vbox:
                                            spacing 8
                                            for _entry in _tl:
                                                $ _ord = _entry.get("order", 0)
                                                $ _sid = _entry.get("sid", "")
                                                $ _ttl = _entry.get("title", "")
                                                $ _res = _entry.get("result", "")
                                                $ _case = _entry.get("case", "")
                                                $ _is_combo = _sid.startswith("combo:")
                                                $ _rc = hs_result_color(_res)
                                                $ _rm = hs_result_mark(_res) if not _is_combo else ""
                                                $ _rtype = {"synergy": "◎ 互补", "conflict": "⚡ 矛盾", "progression": "→ 递进", "isolated": "・孤立"}.get(_res, "") if _is_combo else ""
                                                frame:
                                                    xfill True
                                                    background Solid("#141820")
                                                    padding (10, 6)
                                                    hbox:
                                                        spacing 10
                                                        # 序号
                                                        # 🔴 2026-10-03 修复：原写 "[{_ord:>3}]"
                                                        #   ——同 L153 病因（[...] 内非法插值），
                                                        #   时间线视图一旦有条目（提交即入时间线）
                                                        #   渲染即 SyntaxError 崩溃。改为预先格式化。
                                                        $ _ord_s = "{:>3}".format(_ord)
                                                        text "[_ord_s]":
                                                            size int(14 * _hs_scale)
                                                            color "#4a4438"
                                                        # 结果标记
                                                        if _rm:
                                                            text _rm:
                                                                size int(18 * _hs_scale)
                                                                color _rc
                                                        if _rtype:
                                                            text _rtype:
                                                                size int(16 * _hs_scale)
                                                                color _rc
                                                        # 标题
                                                        text hs_escape(_ttl):
                                                            size int(16 * _hs_scale)
                                                            color "#e8e0d0"
                                                            xfill True
                                                        # 案件标签
                                                        if _case and _case != "combo":
                                                            text _case:
                                                                size int(12 * _hs_scale)
                                                                color "#5a5048"

                            # ---- 组合模式详情 ----
                            elif store.hs_combo_mode:
                                $ _combo_sel = hs_combo_visible_selection()
                                $ _combo_res = hs_combo_visible_result()
                                vbox:
                                    spacing 12
                                    text "⊕ 组合推理":
                                        size int(24 * _hs_scale)
                                        color "#e8b84a"
                                    text "（从左侧选 2-3 张卡，看看它们放在一起会说什么。）":
                                        size int(15 * _hs_scale)
                                        color "#8a8075"
                                    if not _combo_sel:
                                        text "（尚未选择卡片。）":
                                            size int(17 * _hs_scale)
                                            color "#4a4438"
                                    else:
                                        text "已选 {} 张：".format(len(_combo_sel)):
                                            size int(16 * _hs_scale)
                                            color "#a09588"
                                        for _csid in _combo_sel:
                                            $ _ctitle = hs_escape(SOLUTION_CARDS.get(_csid, {}).get("title", _csid))
                                            text "  · {}".format(_ctitle):
                                                size int(16 * _hs_scale)
                                                color "#e8e0d0"
                                    if _combo_res:
                                        $ _type = _combo_res.get("type", "")
                                        $ _rtext = _combo_res.get("text", "")
                                        $ _rcolor = {"synergy": "#7fb8b8", "conflict": "#c07a7a", "progression": "#b8924a", "isolated": "#8a8075"}.get(_type, "#a09588")
                                        $ _rtype = {"synergy": "◎ 互补", "conflict": "⚡ 矛盾", "progression": "→ 递进", "isolated": "・孤立"}.get(_type, "・")
                                        text "[_rtype]":
                                            size int(20 * _hs_scale)
                                            color _rcolor
                                        text _rtext:
                                            size int(16 * _hs_scale)
                                            color _rcolor
                                            line_leading 26
                                    hbox:
                                        spacing 10
                                        $ _can_submit = len(_combo_sel) >= 2
                                        $ _combo_bg = Solid("#4a6530") if _can_submit else Solid("#2a2520")
                                        button:
                                            xsize 180
                                            ysize 42
                                            background _combo_bg
                                            hover_background Solid("#5a7540")
                                            action Function(hs_combo_submit)
                                            sensitive _can_submit
                                            text "分析组合":
                                                xalign 0.5
                                                yalign 0.5
                                                size 18
                                                color "#e8e0d0"
                                        button:
                                            xsize 120
                                            ysize 42
                                            background Solid("#2a241c")
                                            hover_background Solid("#3a352c")
                                            action Function(hs_combo_clear)
                                            text "清空":
                                                xalign 0.5
                                                yalign 0.5
                                                size 16
                                                color "#a09588"
                    # ---- 单卡模式详情 ----
                    $ _hs_selected_visible = any(_sid == hs_sel for _sid, _card in _cards)
                    if not _hs_tool and not _hs_selected_visible:
                        text "（挑一张卡，看看你想过什么。）":
                            size int(18 * _hs_scale)
                            color "#4a4438"
                    elif not _hs_tool:
                        $ _cd = SOLUTION_CARDS[hs_sel]
                        $ _r = hs_results.get(hs_sel)
                        # 🔴 2026-10-09 真机截图发现的缺陷修复（两次迭代）：
                        #   ① 详情区原为**裸 vbox**，外层 frame 固定 `ysize 500` ⇒
                        #      内容（尤其展开证明后）超出即被**裁掉且无滚动条**。
                        #   ② 首次修复用 `yfill True` ⇒ viewport **撑出 frame**，
                        #      滚动条轨道被画到面板外（实测 y 529..1006，面板底边≈870）。
                        #   ✅ 正解＝**显式高度**，且须与左列卡列表 viewport（ysize 500）
                        #      对齐——hbox 内两者等高，详情区实际可用≈500。
                        #      取 460（留滚动条与内边距；430 时内容仍显拥挤）。
                        viewport:
                            id "hs_card_detail"
                            xsize 600
                            ysize 460
                            scrollbars "vertical"
                            mousewheel True
                            vbox:
                                spacing 10

                                # ---- 标题 / 性质 / 提出者 ----
                                text hs_escape(_cd.get("title", hs_sel)):
                                    id "hs_detail_title"
                                    size int(26 * _hs_scale)
                                    color "#e8e0d0"
                                text hs_escape(hs_short_nature(_cd.get("nature", ""))):
                                    size int(16 * _hs_scale)
                                    color "#b8924a"
                                text hs_escape(hs_proposer(_cd.get("proposer", ""))):
                                    size int(14 * _hs_scale)
                                    color "#8a8075"

                                # ---- 概述 ----
                                text hs_escape(hs_player_text(_cd.get("summary", ""))):
                                    size int(17 * _hs_scale)
                                    color "#c8bca8"
                                    line_leading 26

                                # ---- 逻辑证明（A+ · data/solution_proofs.rpy · 2026-10-09）----
                                #   AP 卡按 ID 直取 proof；P-P/U 卡无 proof → 整块不出现（零杂讯）。
                                #   门槛＝看过「木更津的挑战」（logic_graduation_viewed）；首次点击
                                #   仍 ll_bootstrap 解锁讲义——与推理链 L3 视图同规（接入设计 §3.4 B3）。
                                #   kind 驱动的措辞已内嵌在 conclusion 文本中（C.3b 合规）。
                                $ _spf = solution_proof(hs_sel)
                                if _spf:
                                    hbox:
                                        spacing 8
                                        xfill True
                                        textbutton ("〔收起证明〕" if _show_proof else "〔看它的逻辑证明 →〕"):
                                            action [SetScreenVariable("_show_proof", not _show_proof), Function(renpy.restart_interaction)]
                                            style "nb_tab_btn"
                                            text_color ("#b8924a" if _show_proof else "#6a8542")
                                            text_hover_color "#b8924a"
                                    if _show_proof:
                                        $ ll_bootstrap()
                                        if not logic_graduation_viewed():
                                            text "（这份证明，留给翻过《逻辑学讲义》末页的人——讲义就在手帐里。）":
                                                size int(14 * _hs_scale)
                                                color "#8a8075"
                                                line_leading 24
                                        else:
                                            frame:
                                                xfill True
                                                background Solid("#1a1c14")
                                                padding (12, 8)
                                                vbox:
                                                    spacing 5
                                                    ## 🆕 2026-10-09（主人要求）：
                                                    ##   **先自然语言、后逻辑符号**——
                                                    ##   「这个证明过程不要只有逻辑学的证明，
                                                    ##     自然语言的推理过程也要有，不然玩家看不懂」。
                                                    ##   数据源＝proof 的 `steps` 字段（总集 §17）。
                                                    ##   ⛔ 无 steps 的条目不显示该段（零占位）。
                                                    if _spf.get("steps"):
                                                        text "【推理过程】":
                                                            size int(15 * _hs_scale)
                                                            color "#b8924a"
                                                        for _s in _spf.get("steps", []):
                                                            text solution_proof_player_step(_s):
                                                                size int(14 * _hs_scale)
                                                                color "#d8cbb8"
                                                                line_leading 24
                                                        null height 6
                                                        text "—— 以下是同一推理的形式化表达 ——":
                                                            size int(13 * _hs_scale)
                                                            color "#6a6258"
                                                        null height 6
                                                    text "【命题符号】":
                                                        size int(15 * _hs_scale)
                                                        color "#b8924a"
                                                    for _k, _v in _spf.get("symbols", {}).items():
                                                        text "{} = {}".format(_k, hs_escape(solution_proof_player_text(_v))):
                                                            size int(14 * _hs_scale)
                                                            color "#c8c0b0"
                                                            line_leading 22
                                                    text "【公理】":
                                                        size int(15 * _hs_scale)
                                                        color "#b8924a"
                                                    for _a in _spf.get("axioms", []):
                                                        text hs_escape(solution_proof_player_text(_a)):
                                                            size int(14 * _hs_scale)
                                                            color "#c8c0b0"
                                                            line_leading 22
                                                    text "【推导】":
                                                        size int(15 * _hs_scale)
                                                        color "#b8924a"
                                                    for _d in _spf.get("derivation", []):
                                                        text hs_escape(solution_proof_player_text(_d)):
                                                            size int(14 * _hs_scale)
                                                            color "#d0c8b8"
                                                            line_leading 22
                                                    ## ⚠ 结论行过**玩家面术语清洗**（2026-10-09）：
                                                    ##   实测 67 条 proof 中 23 条的 conclusion 含
                                                    ##   §3.5.4／is_step／classified(...) 等开发者术语，
                                                    ##   直接上屏违反「玩家可见面四不」红线。
                                                    ##   ⛔ 数据不改（保留规范锚点）——只在渲染层清洗。
                                                    text "∴ " + hs_escape(solution_proof_player_conclusion(_spf)):
                                                        size int(15 * _hs_scale)
                                                        color "#ffd700"
                                                        line_leading 24

                                null height 2

                                # ---- 跨卡矛盾警告 ----
                                $ _cmark = hs_card_conflict_mark(hs_sel)
                                if _r == "rejected" and _cmark:
                                    frame:
                                        background Solid("#1c1410")
                                        padding (10, 6)
                                        text "⚡ 另一张同族卡也被驳回了——你的判断在互相打架。":
                                            size int(14 * _hs_scale)
                                            color "#e8b84a"

                                # ---- 排除三态追记（Portopia §1 P1）----
                                #   revisited 态且该卡有定稿追记文本（D-20 P3 特例）时浮现一行
                                #   ⛔ 只写追问/现象层（C.3b）；角标不可点击、无计数（A.5）
                                $ _ex_note = hs_revisited_note(hs_sel)
                                if _ex_note:
                                    text _ex_note:
                                        size int(14 * _hs_scale)
                                        color "#8a8075"

                                # ---- 提交结果区（渐进式揭示）----
                                if _r:
                                    $ _rc = hs_result_color(_r)
                                    $ _rev, _tot, _done = hs_revealed_rebuttals(hs_sel)
                                    if _r == "rejected":
                                        text "✗ 被驳回" + (f"（{_tot - len(_rev)} 条未揭示）" if not _done and _tot > 0 else ""):
                                            size int(18 * _hs_scale)
                                            color _rc
                                        # 已揭示的反证逐条显示
                                        for _rb in _rev:
                                            text hs_escape(hs_player_text(str(_rb))):
                                                size int(15 * _hs_scale)
                                                color _rc
                                                line_leading 24
                                        if not _done and _tot > 0:
                                            text "（还有反证没亮出来——再撞一次。）":
                                                size int(14 * _hs_scale)
                                                color "#6a6258"
                                    elif _r == "verified":
                                        text "✓ 已被证实":
                                            size int(18 * _hs_scale)
                                            color _rc
                                    elif _r == "partial":
                                        text "△ 还差些证据":
                                            size int(18 * _hs_scale)
                                            color _rc
                                        text "（你的证据还差些关键一环，尚不足以戳破它。）":
                                            size int(15 * _hs_scale)
                                            color _rc
                                    else:
                                        text "・记下的念头":
                                            size int(18 * _hs_scale)
                                            color _rc
                                else:
                                    # 未提交：反证区留白（零剧透——驳回要点提交后才揭示）
                                    text "（还没有用证据去撞过它。）":
                                        size int(15 * _hs_scale)
                                        color "#4a4438"

                                null height 4

                                # ---- 假设镜像（P2 #19）----
                                $ _mirrors = hs_mirror_get(hs_sel) if _r == "rejected" else []
                                if _mirrors:
                                    frame:
                                        xfill True
                                        background Solid("#141820")
                                        padding (12, 8)
                                        vbox:
                                            spacing 4
                                            text "◐ 同一案子，你推理出来的另一说——":
                                                size int(15 * _hs_scale)
                                                color "#6ab8b8"
                                            for _m in _mirrors:
                                                text "  ✓ {} — {}".format(_m["title"], hs_escape(hs_player_text(_m["text"]))):
                                                    size int(14 * _hs_scale)
                                                    color "#7fb8b8"
                                                    line_leading 22

                                # ---- 「量钥匙」提示（P0-B 接线 · 2026-10-03）----
                                # ⛔ 只提示"有一笔数得自己算"，不给数字、不指路、不代劳（§0.5）。
                                $ _q_lock = quant_card_lock(hs_sel)
                                $ _q_ready = quant_card_ready(hs_sel)
                                if _q_lock and not _q_ready:
                                    frame:
                                        xfill True
                                        background Solid("#1a1712")
                                        padding (12, 8)
                                        text quant_lock_line(hs_sel):
                                            size int(15 * _hs_scale)
                                            color "#c8b98a"

                                # ---- 提交按钮（动态文案 + 渐进揭示）----
                                # 🔴 P0-B 接线：若该卡登记了「量钥匙」且尚未算对 → 按钮改为
                                #    「先算一算」，点它打开填数面板并预选该条约束。
                                #    ⛔ 只拦 UI 提交；不改 hs_results／不判分／算错静默。
                                $ _btn_txt = hs_submit_button_label(hs_sel)
                                $ _btn_bg = Solid("#3a5520")
                                $ _btn_actions = Function(hs_submit_ui, hs_sel)
                                if _q_lock and not _q_ready:
                                    $ _btn_txt = "先算一算"
                                    $ _btn_bg = Solid("#3a3a20")
                                    if quant_question_available(_q_lock):
                                        $ _btn_actions = [Function(qr_open, _q_lock), Show("quant_panel")]
                                    else:
                                        $ _btn_txt = "还缺相关物证"
                                        $ _btn_actions = NullAction()
                                elif _r == "rejected" and not (hs_revealed_rebuttals(hs_sel)[2]):
                                    $ _btn_bg = Solid("#4a6530")
                                elif _r == "rejected":
                                    $ _btn_bg = Solid("#2a4520")
                                button:
                                    xsize 260
                                    ysize 46
                                    background _btn_bg
                                    hover_background Solid("#4a6530")
                                    action _btn_actions
                                    sensitive not (_q_lock and not _q_ready and not quant_question_available(_q_lock))
                                    text _btn_txt:
                                        xalign 0.5
                                        yalign 0.5
                                        size 20
                                        color "#e8e0d0"
