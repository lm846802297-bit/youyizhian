# ============================================================================
# screens/co_conspiracy_player.rpy —— 11.3 解答潜力矩阵（共犯潜力）玩家屏
# ----------------------------------------------------------------------------
# ★ 定位：§6.9.2.1 一等矩阵接入契约——手帐「共犯潜力」入口展开的 modal 屏。
#   与 attribution_matrix_player.rpy 同款结构（12×12 非对称网格 + 选中高亮
#   + 反查 + 类型图例 + 证据反馈），但本表是**对称上三角**（(a,b)==(b,a)），
#   只渲染 a<=b 半边，a>b 的下三角显示镜像提示（「同 (b,a)」）。
# ★ 揭示节奏：COCONSPIRACY_EDGES 只存 ✅/● 已入库格；未揭示格显示「?」，
#   绝不显示 ○/✗ 设计标记（避免泄露"哪些组合是作者没做的"）。
# ★ 类型图例：独=M主执行｜证=互为alibi｜接=接力｜使=指使｜==平等共谋
#            M=主谋执行｜替=顶替｜扮=冒充｜轮=轮演
# ============================================================================

init 64 python:
    # type 短码 → 玩家可读词（数据层 type 仍存单字代号，仅上屏翻译）
    COCONSPIRACY_TYPE_LABEL = {
        "独": "单独", "证": "互证", "接": "接力", "使": "指使",
        "=": "共谋", "M": "主谋", "替": "顶替", "扮": "冒充", "轮": "轮演",
    }
    def _coconspiracy_matrix_ids():
        return co_conspiracy_ids()

screen co_conspiracy_player(_as_overlay=False):
    tag co_conspiracy
    modal True
    zorder 330

    default _ids = _coconspiracy_matrix_ids()
    # 2026-10-07 真渐进：只亮当前推理层该揭示的格（L5 香月系/Q9 二周目彩蛋
    # 在 layer<5 时显示「?」，不再开局全量泄底）。判定见 co_conspiracy_edge_unlocked。
    default _cur_layer = current_layer()
    default _visible = { (a, b): dict(e, subject=a, target=b)
                         for (a, b), e in COCONSPIRACY_EDGES.items()
                         if co_conspiracy_edge_unlocked((a, b), e, _cur_layer) }
    default _sel = None
    default _sel_key = None
    default _subject_filter = None
    default _feedback = ""
    default _tab = "co_tab"   # "co_tab"＝共犯潜力｜"relay_tab"＝死者接力

    key "K_ESCAPE" action (Hide("co_conspiracy") if _as_overlay else [Hide("co_conspiracy"), Return(True)])
    key "dismiss" action (Hide("co_conspiracy") if _as_overlay else [Hide("co_conspiracy"), Return(True)])

    add Solid("#10131ad9")

    vbox:
        xalign 0.5
        yalign 0.03
        spacing 6

        text "谁能和谁搭伙" size 26 color "#e8ddc8" xalign 0.5
        text "行 × 列 ＝ 能搭伙做凶手；? ＝ 尚未揭示" size 14 color "#9a8f78" xalign 0.5
        text "图例：单独·互证·接力·指使·共谋·主谋" size 12 color "#9a8f78" xalign 0.5

        # ── 共犯潜力 / 死者接力 tab 切换（§6.9.2.3）──────────────
        hbox:
            xalign 0.5
            spacing 6
            textbutton "共犯潜力" action SetScreenVariable("_tab", "co_tab"):
                text_size 14
                text_color ("#e8ddc8" if _tab == "co_tab" else "#6b7280")
            textbutton "死者接力" action SetScreenVariable("_tab", "relay_tab"):
                text_size 14
                text_color ("#e8ddc8" if _tab == "relay_tab" else "#6b7280")

        text "有些东西已经对上了。":
            size 13
            color "#8d9a88"
            xalign 0.5

        hbox:
            xalign 0.5
            spacing 4
            text "反查角色：" size 13 color "#9a8f78" yalign 0.5
            for _tid in _ids:
                textbutton COCONSPIRACY_NAMES.get(_tid, str(_tid)):
                    background Solid("#8f6f3b" if _subject_filter == _tid else "#241d15")
                    text_size 11
                    action SetScreenVariable("_subject_filter", _tid)
            textbutton "清除":
                text_size 11
                action SetScreenVariable("_subject_filter", None)
        if _feedback:
            text _feedback size 13 color "#d98a7a" xalign 0.5

        # ── 死者接力 tab 内容（§6.9.2.3）────────────────────────
        if _tab == "relay_tab":
            $ _relay_rows = dead_relay_player_cells(set((getattr(store, "timeline_marks", {}) or {}).keys()))
            text "后面的人，死前能不能对前面的案子动过手" size 13 color "#9a8f78" xalign 0.5
            for _rc in _relay_rows:
                $ _later_name = DEAD_RELAY_LATER_NAMES.get(_rc["later_case"], str(_rc["later_case"]))
                $ _earlier_name = DEAD_RELAY_EARLIER_NAMES.get(_rc["earlier_day"], str(_rc["earlier_day"]))
                text "%s → %s（%s）" % (
                    _later_name, _earlier_name,
                    "只能看着别人布置" if _rc["status"] == "designer" else "生前来得及动手"):
                    size 13
                    color ("#c9b98a" if _rc["status"] == "designer" else "#d8c9a3")
                    xalign 0.5
            if _relay_rows:
                text "多侍摩一个月前就死了，只能看着别人布置；其他后面死的人，死前都来得及对前面的案子动手。" size 12 color "#6b7280" xalign 0.5
            else:
                text "还看不出死者之间的接力，先从前面的案子里找线索。" size 12 color "#6b7280" xalign 0.5
            null height 6
        else:
            hbox:
                xalign 0.5
                spacing 2
                null width 56
                for t in _ids:
                    text COCONSPIRACY_NAMES.get(t, str(t)):
                        size 13
                        color "#b8a27c"
                        xminimum 52
                        xalign 0.5
                        text_align 0.5

            viewport:
                xalign 0.5
                ymaximum 0.55
                mousewheel True
                scrollbars "vertical"
                vbox:
                    spacing 2
                    for s in _ids:
                        hbox:
                            spacing 2
                            text COCONSPIRACY_NAMES.get(s, str(s)):
                                size 13
                                color "#b8a27c"
                                xminimum 56
                                yalign 0.5
                            for t in _ids:
                                if s > t:
                                    # 下三角：对称镜像，不重复渲染，只标「↖」
                                    frame:
                                        xysize (52, 30)
                                        background Solid("#15171c")
                                        text "↖" size 12 color "#3c4250" xalign 0.5 yalign 0.5
                                else:
                                    $ _key = (s, t) if s <= t else (t, s)
                                    $ _unlocked = _key in _visible
                                    $ _known = _key in COCONSPIRACY_EDGES
                                    $ _e = _visible.get(_key) if _unlocked else None
                                    $ _typ = COCONSPIRACY_TYPE_LABEL.get(_e.get("type", "?"), _e.get("type", "?")) if _e else ("?" if _known else "")
                                    $ _selected = _sel_key == _key
                                    $ _filtered = (_subject_filter is None
                                                  or _subject_filter == s or _subject_filter == t)
                                    button:
                                        xysize (52, 30)
                                        background Solid("#b8924a" if _selected else
                                                        ("#2a2620" if _unlocked and _filtered else
                                                         ("#191c22" if _known else "#12151b")))
                                        hover_background Solid("#3a342a")
                                        action ([SetScreenVariable("_sel", dict(_e)),
                                                 SetScreenVariable("_sel_key", _key),
                                                 SetScreenVariable("_feedback",
                                                                    co_conspiracy_guess_feedback(s, t).get("text", ""))]
                                                if _unlocked else
                                                SetScreenVariable("_feedback",
                                                                 co_conspiracy_guess_feedback(s, t).get("text", "")))
                                        if _known or _unlocked:
                                            text _typ:
                                                size 14
                                                color ("#e8ddc8" if _unlocked else "#5c6470")
                                                xalign 0.5
                                                yalign 0.5

        null height 4

        # ── 选中格详情 ────────────────────────────────────────────
        if _sel:
            frame:
                xalign 0.5
                xminimum 520
                background Solid("#1d2129f2")
                padding (16, 10)
                vbox:
                    spacing 4
                    text "%s（类型：%s%s）" % (_sel.get("label", "?"), COCONSPIRACY_TYPE_LABEL.get(_sel.get("type","?"), _sel.get("type","?")),
                                               ("·" + _sel.get("ref")) if _sel.get("ref") else ""):
                        size 17
                        color "#e8ddc8"
                    if _sel.get("evidence"):
                        hbox:
                            spacing 6
                            text "证据：" size 13 color "#9a8f78"
                            for _ev in _sel.get("evidence", []):
                                textbutton str(_ev):
                                    text_size 11
                                    action SetScreenVariable("_feedback",
                                                             co_conspiracy_evidence_message(_ev))
                    text _sel.get("note", "") size 12 color "#6b7280"
        else:
            text "点击已揭示格子查看详情" size 13 color "#5c6470" xalign 0.5

        null height 6

        textbutton "关闭":
            xalign 0.5
            text_size 16
            text_color "#e8ddc8"
            text_hover_color "#ffffff"
            action (Hide("co_conspiracy") if _as_overlay else [Hide("co_conspiracy"), Return(True)])
