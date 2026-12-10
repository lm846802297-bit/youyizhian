# ============================================================================
# screens/unit_2d_matrices_player.rpy —— 玩家共犯可行性矩阵（22.3 七张）
# ----------------------------------------------------------------------------
# ★ 定位：给玩家看的"逐单元双人共犯可行性"矩阵。行列均为角色，
#   单元格 = 共犯类型（接/证/M/替/＝/使/扮）× 可行性（✅/⚠/❌）。
#   对角线 = 单人可行性。
# ★ 数据源：data/unit_2d_matrices.rpy 的 UNIT2D_CELLS（只读）。
# ★ 揭示节奏：玩家推进到 U-N → 解锁该单元整张表；未解锁显示「?」。
# ============================================================================

init -1 python:
    # 类型码颜色
    UNIT2D_TYPE_COLORS = {
        "接": "#7fa8c9",
        "证": "#c98ab0",
        "M":  "#d98a7a",
        "替": "#c9a35c",
        "＝": "#8fbf8a",
        "使": "#c97a4a",
        "扮": "#9a86c8",
        "独": "#e8ddc8",
        "designer": "#8a8a8a",
        "?": "#5c6470",
    }

    # 状态图标
    UNIT2D_STATUS_ICONS = {
        "ok": "✅",
        "warn": "⚠",
        "no": "❌",
        "designer": "●",
    }

    # 12 个角色 ID（0-11）
    def _unit2d_player_ids():
        return list(range(12))

    # 获取指定单元已揭示的格子集合
    def _unit2d_player_revealed_cells():
        """从 store 变量读取已揭示的单元列表。"""
        revealed = getattr(store, "revealed_units", []) or []
        return set(int(u) for u in revealed)

    # 添加单元到已揭示集合（由剧情调用）
    def unit2d_reveal_unit(unit):
        """将指定单元标记为已揭示（由剧情调用）。"""
        try:
            units = getattr(store, "revealed_units", []) or []
            units.append(int(unit))
            store.revealed_units = units
        except Exception:
            pass

    # 清除已揭示集合（新游戏时调用）
    def unit2d_clear_revealed():
        """清除已揭示的单元列表。"""
        try:
            store.revealed_units = []
        except Exception:
            pass

screen unit_2d_matrices_player(_as_overlay=False):
    tag unit2d
    modal True
    zorder 320

    default _ids = _unit2d_player_ids()
    default _current_unit = getattr(store, "_u2d_current_unit", 1)
    default _revealed = _unit2d_player_revealed_cells()
    default _sel = getattr(store, "_u2d_sel", None)
    default _feedback = ""

    key "K_ESCAPE" action (Hide("unit2d") if _as_overlay else [Hide("unit2d"), Return(True)])
    key "dismiss" action (Hide("unit2d") if _as_overlay else [Hide("unit2d"), Return(True)])

    add Solid("#10131ad9")

    vbox:
        xalign 0.5
        yalign 0.02
        spacing 4

        # ── 标题 ──────────────────────────────────────────────
        text "谁能和谁搭得上手" size 24 color "#e8ddc8" xalign 0.5
        text "每行每列都是一个人；两个人交叉的那格，就是他们能不能合伙作案" size 13 color "#9a8f78" xalign 0.5
        text "格子里：✅合得上　⚠有点勉强　❌凑不到一块" size 12 color "#9a8f78" xalign 0.5

        # ── 单元选择器 ────────────────────────────────────────
        hbox:
            xalign 0.5
            spacing 4
            for _u in [1, 2, 3, 4, 5, 6, 7]:
                $ _unit_name = UNIT2D_UNIT_NAMES.get(_u, "U-" + str(_u))
                $ _is_revealed = _u in _revealed
                $ _is_current = _u == _current_unit
                if _is_current:
                    $ _unit_text_color = "#e8ddc8"
                elif _is_revealed:
                    $ _unit_text_color = "#b8a27c"
                else:
                    $ _unit_text_color = "#5c6470"
                textbutton _unit_name:
                    text_size 12
                    background Solid(
                        "#8f6f3b" if _is_current
                        else ("#2a3a2a" if _is_revealed else "#191c22")
                    )
                    text_color _unit_text_color
                    hover_background Solid("#3a342a")
                    action SetScreenVariable("_current_unit", _u)

        # ── 统计 ──────────────────────────────────────────────
        # 🔴 2026-10-11 修（宪法 C3·不暴露计数与缺口）：
        #   原文＝「U-N：✅ok / ⚠warn / 共total格」，是三部分计数叠加——
        #     「✅N ⚠N」⇒ x/N 计数比（b3.3 禁止清单第 1 条）
        #     「共 N 格」⇒ 总数表达（第 2 条）
        #     ok＋warn＋剩余＝total ⇒ 间接报缺口（第 4 条）
        #   且本屏**当前玩家可达**（手帐「共犯可行性」页 → unit2d_entry → Show 本屏；
        #   发放点 d1/d3/d4/d5/d6/d7 六处 unit2d_reveal_unit(N) 全在 live）
        #   ⇒ 属**现网违规**，⛔ 不是 latent。
        #   ✅ 按 b3.4「未达成 → 不占位、靠数据源过滤」：已揭示时只陈述「这一组已经摊开」，
        #      ⛔ 连「✅N ⚠N」也不写——网格本身已把每格摆出来，玩家自己看即可，
        #      ⛔ 系统不代玩家数数 / 代报数量（同 C17「系统不得代劳推理」）。
        #      ⇒ `_counts`（含 ok/warn/total）因此不再被本屏消费，一并移除（⛔ 不留死代码）。
        if _current_unit in _revealed:
            $ _stat_text = "U-" + str(_current_unit) + "：这一组的组合已摊在眼前"
            text _stat_text:
                size 13
                color "#c9b98a"
                xalign 0.5
        else:
            $ _locked_text = "U-" + str(_current_unit) + "：尚未揭示"
            text _locked_text:
                size 13
                color "#5c6470"
                xalign 0.5

        # ── 矩阵网格 ──────────────────────────────────────────
        # 列头
        hbox:
            xalign 0.5
            spacing 1
            null width 50
            for _t in _ids:
                $ _short = UNIT2D_NAMES.get(_t, str(_t))[:2]
                text _short:
                    size 11
                    color "#b8a27c"
                    xminimum 38
                    xalign 0.5
                    text_align 0.5

        viewport:
            xalign 0.5
            ymaximum 0.5
            mousewheel True
            scrollbars "vertical"
            vbox:
                spacing 1
                for _s in _ids:
                    hbox:
                        spacing 1
                        $ _short = UNIT2D_NAMES.get(_s, str(_s))[:2]
                        text _short:
                            size 11
                            color "#b8a27c"
                            xminimum 50
                            yalign 0.5
                        for _t in _ids:
                            $ _cell = unit2d_cell(_current_unit, _s, _t) if _current_unit in _revealed else None
                            $ _known = unit2d_cell(_current_unit, _s, _t) is not None
                            $ _unlocked = _current_unit in _revealed
                            $ _selected = _sel and _sel.get("a") == min(_s, _t) and _sel.get("b") == max(_s, _t)
                            if _s == _t:
                                # 对角线
                                if _cell:
                                    $ _icon = UNIT2D_STATUS_ICONS.get(_cell.get("status", ""), "?")
                                    $ _color = UNIT2D_TYPE_COLORS.get(_cell.get("type", "独"), "#e8ddc8") if _unlocked else "#5c6470"
                                    button:
                                        xysize (38, 26)
                                        background Solid("#b8924a" if _selected else ("#2a2620" if _unlocked else "#191c22"))
                                        hover_background Solid("#3a342a")
                                        action ([SetScreenVariable("_sel", dict(_cell, a=_s, b=_t)), SetScreenVariable("_feedback", _cell.get("label", "?"))] if _unlocked else SetScreenVariable("_feedback", "U-" + str(_current_unit) + " 尚未揭示"))
                                        text _icon:
                                            size 12
                                            color _color
                                            xalign 0.5
                                            yalign 0.5
                                else:
                                    frame:
                                        xysize (38, 26)
                                        background Solid("#1a1d24")
                                        text "❌" size 11 color "#444a55" xalign 0.5 yalign 0.5
                            else:
                                # 上三角
                                if _cell:
                                    $ _icon = UNIT2D_STATUS_ICONS.get(_cell.get("status", ""), "?")
                                    $ _type = _cell.get("type", "?")
                                    $ _color = UNIT2D_TYPE_COLORS.get(_type, "#e8ddc8") if _unlocked else "#5c6470"
                                    button:
                                        xysize (38, 26)
                                        background Solid("#b8924a" if _selected else ("#2a2620" if _unlocked else "#191c22"))
                                        hover_background Solid("#3a342a")
                                        action ([SetScreenVariable("_sel", dict(_cell, a=min(_s,_t), b=max(_s,_t))), SetScreenVariable("_feedback", _icon + " " + _cell.get("label", "?"))] if _unlocked else SetScreenVariable("_feedback", "U-" + str(_current_unit) + " 尚未揭示"))
                                        text (_type if _unlocked else "?"):
                                            size 11
                                            color _color
                                            xalign 0.5
                                            yalign 0.5
                                else:
                                    # 下三角或空
                                    frame:
                                        xysize (38, 26)
                                        background Solid("#1a1d24")
                                        text "—" size 11 color "#444a55" xalign 0.5 yalign 0.5

        null height 3

        # ── 选中详情 ──────────────────────────────────────────
        if _sel:
            frame:
                xalign 0.5
                xminimum 400
                background Solid("#1d2129f2")
                padding (12, 8)
                vbox:
                    spacing 3
                    $ _icon = UNIT2D_STATUS_ICONS.get(_sel.get("status", ""), "?")
                    $ _type_name = UNIT2D_TYPE_NAMES.get(_sel.get("type", ""), _sel.get("type", "?"))
                    $ _detail_text = _icon + " " + _sel.get("label", "?")
                    text _detail_text:
                        size 15
                        color UNIT2D_TYPE_COLORS.get(_sel.get("type", "?"), "#e8ddc8")
                    $ _meta_text = "类型：" + _type_name + "    状态：" + _sel.get("status", "?")
                    text _meta_text:
                        size 12
                        color "#9a8f78"
        else:
            text "点击格子查看详情" size 12 color "#5c6470" xalign 0.5

        null height 3

        # ── 反馈 ──────────────────────────────────────────────
        if _feedback:
            text _feedback size 12 color "#d98a7a" xalign 0.5

        null height 4

        # ── 关闭 ──────────────────────────────────────────────
        textbutton "关闭":
            xalign 0.5
            text_size 15
            text_color "#e8ddc8"
            text_hover_color "#ffffff"
            action (Hide("unit2d") if _as_overlay else [Hide("unit2d"), Return(True)])
