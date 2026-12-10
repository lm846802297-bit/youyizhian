# ============================================================================
# screens/attribution_matrix_player.rpy —— 玩家嫁祸关系图（player_dlc 子模块）
# ----------------------------------------------------------------------------
# ★ 定位：给玩家看的"嫁祸方向矩阵"。行列均为角色，单元格 = 方向边（行→列）。
#   已解锁边显示类型字（替/设/影/接/共/互/借/指/误）与方向标签；未解锁边
#   一律显示「?」，不泄露类型与对象。
# ★ 数据源：data/attribution_dlc.rpy（persistent 跨周目记录层）；
#   全量骨架来自 data/attribution_matrix.rpy 的 ATTRIBUTION_EDGES（只读）。
# ★ 打开方式：show screen attribution_matrix_player / call screen ...；
#   ESC、右键 dismiss、底部「关闭」按钮均可退出（Return(True)）。
# ============================================================================

init -1 python:
    # 矩阵出现的角色集合：静态矩阵与持久记录的并集，稳定排序
    def _attribution_dlc_matrix_ids():
        # 玩家图固定展示文件25的12个角色位；持久化异常边不扩展UI骨架。
        return list(range(1, 13))

    ATTRIBUTION_DLC_TYPE_COLORS = {
        "替": "#d98a7a", "设": "#c9a35c", "影": "#9a86c8", "接": "#7fa8c9",
        "共": "#8fbf8a", "互": "#c98ab0", "借": "#a8a06a", "指": "#c97a4a",
        "误": "#8a8a8a", "?": "#777777",
    }

screen attribution_matrix_player(_as_overlay=False):
    tag attribution_dlc
    modal True
    zorder 320

    default _ids = _attribution_dlc_matrix_ids()
    default _visible = { (e["subject"], e["target"]): e for e in attribution_dlc_visible_edges() }
    default _sel = None
    default _sel_key = None
    default _target_filter = None
    default _feedback = ""

    key "K_ESCAPE" action (Hide("attribution_dlc") if _as_overlay else [Hide("attribution_dlc"), Return(True)])
    key "dismiss" action (Hide("attribution_dlc") if _as_overlay else [Hide("attribution_dlc"), Return(True)])

    add Solid("#10131ad9")

    vbox:
        xalign 0.5
        yalign 0.03
        spacing 6

        text "嫁祸关系图（跨周目）" size 26 color "#e8ddc8" xalign 0.5
        text "行 → 列 ＝ 嫁祸方向；? ＝ 尚未揭示" size 14 color "#9a8f78" xalign 0.5
        text "类型图例：替 设 影 接 共 互 借 指 误" size 12 color "#9a8f78" xalign 0.5

        # 🔴 2026-10-11 修（宪法 C3·不暴露计数与缺口）：
        #   原文＝「已解锁 %s/%s 条关系｜来源周目：%s」。其中 total 的数据源
        #   是 len(ATTRIBUTION_EDGES)（data/attribution_dlc.rpy:155），**恒为 19**
        #   ⇒ 玩家一开屏就被告知「全矩阵共 19 条」；且 unlocked/total 本身即
        #   **x/N 计数比**（b3.3 第 1 条）+ 总数表达（第 2 条）+ 缺口表达（第 4 条）。
        #   ✅ 按 b3.4「未达成 → 不占位」：一条边都没揭示时**整行不渲染**
        #      （靠数据源过滤，⛔ 不靠 UI 技巧）；有揭示时只陈述「来源周目」
        #      （＝世界内属性，同 35ag 判据里已裁定豁免的手帐页码那一类），
        #      ⛔ 不报任何计数、⛔ 不报总量。
        if attribution_dlc_visible_edges():
            text "来源周目：%s" % (
                ", ".join(str(w) for w in attribution_dlc_progress_summary().get("weeks", [])) or "—"):
                size 13
                color "#8d9a88"
                xalign 0.5

        hbox:
            xalign 0.5
            spacing 4
            text "反查对象：" size 13 color "#9a8f78" yalign 0.5
            for _tid in _ids:
                textbutton ATTRIBUTION_DLC_NAMES.get(_tid, str(_tid)):
                    background Solid("#8f6f3b" if _target_filter == _tid else "#241d15")
                    text_size 11
                    action SetScreenVariable("_target_filter", _tid)
            textbutton "清除":
                text_size 11
                action SetScreenVariable("_target_filter", None)
        if _target_filter:
            text "对象%s：%s" % (
                ATTRIBUTION_DLC_NAMES.get(_target_filter, str(_target_filter)),
                attribution_dlc_unlock_hint(_target_filter)):
                size 13
                color "#c9b98a"
                xalign 0.5
        if _feedback:
            text _feedback size 13 color "#d98a7a" xalign 0.5

        hbox:
            xalign 0.5
            spacing 2
            # 左上角空位 + 列头
            null width 56
            for t in _ids:
                text ATTRIBUTION_DLC_NAMES.get(t, str(t)):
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
                        text ATTRIBUTION_DLC_NAMES.get(s, str(s)):
                            size 13
                            color "#b8a27c"
                            xminimum 56
                            yalign 0.5
                        for t in _ids:
                            if s == t:
                                frame:
                                    xysize (52, 30)
                                    background Solid("#1a1d24")
                                    text "―" size 13 color "#444a55" xalign 0.5 yalign 0.5
                            else:
                                $ _unlocked = (s, t) in _visible
                                $ _known = (s, t) in ATTRIBUTION_EDGES
                                $ _e = _visible.get((s, t)) if _unlocked else None
                                $ _typ = _e.get("type", "?") if _e else ("?" if _known else "")
                                $ _selected = _sel_key == (s, t)
                                $ _filtered = (_target_filter is None or _target_filter == t)
                                button:
                                    xysize (52, 30)
                                    background Solid("#b8924a" if _selected else ("#2a2620" if _unlocked and _filtered else ("#191c22" if _known else "#12151b")))
                                    hover_background Solid("#3a342a")
                                    action ([SetScreenVariable("_sel", dict(_e)), SetScreenVariable("_sel_key", (s, t)), SetScreenVariable("_feedback", attribution_guess_feedback(s, t).get("text", ""))] if _unlocked else SetScreenVariable("_feedback", attribution_guess_feedback(s, t).get("text", "")))
                                    if _known or _unlocked:
                                        text _typ:
                                            size 14
                                            color (ATTRIBUTION_DLC_TYPE_COLORS.get(_typ, "#e8ddc8") if _unlocked else "#5c6470")
                                            xalign 0.5
                                            yalign 0.5

        null height 4

        # ── 选中边详情 ────────────────────────────────────────────
        if _sel:
            frame:
                xalign 0.5
                xminimum 520
                background Solid("#1d2129f2")
                padding (16, 10)
                vbox:
                    spacing 4
                    text "%s（类型：%s）" % (_sel.get("label", "?"), _sel.get("type", "?")):
                        size 17
                        color ATTRIBUTION_DLC_TYPE_COLORS.get(_sel.get("type", "?"), "#e8ddc8")
                    if _sel.get("evidence"):
                        hbox:
                            spacing 6
                            text "证据：" size 13 color "#9a8f78"
                            for _ev in _sel.get("evidence", []):
                                textbutton str(_ev):
                                    text_size 11
                                    action SetScreenVariable("_feedback", attribution_dlc_evidence_message(_ev))
                    text "记录于第 %s 周目" % _sel.get("week", "?") size 12 color "#6b7280"
        else:
            text "点击已解锁格子查看详情" size 13 color "#5c6470" xalign 0.5

        null height 4

        # ── 已解锁边一览（按来源周目分组） ───────────────────────
        $ _groups = attribution_dlc_visible_edges_by_week()
        for _week, _week_rows in _groups.items():
            text "第 %s 周目" % _week size 12 color "#c9b98a"
            hbox:
                xalign 0.5
                spacing 10
                for _e in _week_rows:
                    text "%s（%s）" % (_e.get("label", "?"), _e.get("type", "?")) size 12 color ATTRIBUTION_DLC_TYPE_COLORS.get(_e.get("type", "?"), "#9a8f78")
        null height 6

        if config.developer:
            textbutton "编剧查表":
                xalign 0.5
                text_size 14
                text_color "#b8a27c"
                text_hover_color "#ffffff"
                action Show("attribution_matrix_editor")
        textbutton "关闭":
            xalign 0.5
            text_size 16
            text_color "#e8ddc8"
            text_hover_color "#ffffff"
            action (Hide("attribution_dlc") if _as_overlay else [Hide("attribution_dlc"), Return(True)])
