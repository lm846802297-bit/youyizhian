# ============================================================
# screens/notebook_link_editor.rpy —— 手帐自由关联编辑器
# P5 Feature · 2026-10-04
# ============================================================
# 功能：玩家在手帐「关联」页签中手动建立线索之间的关联
#   · 选择两条线索 → 选择关联类型（因果/对比/补充/疑问）
#   · 纯展示，不影响推理链判定
#   · persistent 跨存档保留
#
# 依据：《奥伯拉丁的回归》跨场景线索交叉借鉴（2026-10-04）
# ============================================================

init offset = -3

init python:
    def _clue_title(cid):
        """安全地获取线索标题（三系并查）。"""
        _candidates = []
        _m = None
        if hasattr(store, 'CLUES_H') and isinstance(store.CLUES_H, dict):
            _m = store.CLUES_H.get(cid)
        if not _m and hasattr(store, 'CLUES_R') and isinstance(store.CLUES_R, dict):
            _m = store.CLUES_R.get(cid)
        if not _m and hasattr(store, 'CLUES_U') and isinstance(store.CLUES_U, dict):
            _m = store.CLUES_U.get(cid)
        return _m.get("title", cid) if _m else cid

screen notebook_link_editor():
    # Keep the notebook and its selection underneath this modal editor.
    modal True
    zorder 10

    key "K_ESCAPE" action Hide("notebook_link_editor")

    default _sel_a = None
    default _sel_b = None
    default _sel_type = "support"
    default _msg = ""

    window:
        xsize 1044
        ysize 584
        background Solid("#0f0c08")

        frame:
            xsize 1000
            ysize 540
            xalign 0.5
            yalign 0.5
            padding (24, 20)
            background None

            vbox:
                spacing 12

                # ---- 标题 ----
                text "线索关联编辑器" size 26 color "#e8e0d0"
                text "（纯展示，不改变推理结果）" size 14 color "#6a6258"

                null height 8

                # ---- 关联列表 ----
                text "已有关联" size 18 color "#c8bfa0"
                viewport:
                    xsize 996
                    ysize 200
                    scrollbars "vertical"
                    mousewheel True
                    vbox:
                        spacing 6
                        if player_links:
                            for _link in player_links:
                                $ _type_info = LINK_TYPES.get(_link["type"], {})
                                $ _type_color = _type_info.get("color", "#888888")
                                $ _from_title = _clue_title(_link["from"])
                                $ _to_title = _clue_title(_link["to"])
                                button:
                                    xsize 960
                                    ysize 40
                                    background Solid("#1a1814", alpha=0.8)
                                    hover_background Solid("#2a2418", alpha=0.9)
                                    padding (12, 8)
                                    action [
                                        Function(remove_player_link_ui, _link["from"], _link["to"]),
                                        SetScreenVariable("_msg", "已删除关联"),
                                    ]
                                    hbox:
                                        spacing 10
                                        text "[_from_title]" size 15 color "#d0c8b8"
                                        text "→" size 15 color "[_type_color]"
                                        text "[_to_title]" size 15 color "#d0c8b8"
                                        text "[_type_info.get('label', '?')]" size 13 color "[_type_color]"
                        else:
                            text "（还没有关联，请在下方创建）" size 14 color "#4a4438"

                null height 8

                # ---- 创建新关联 ----
                text "创建新关联" size 18 color "#c8bfa0"

                hbox:
                    spacing 12

                    # 线索 A
                    vbox:
                        text "线索 A" size 14 color "#a09588"
                        frame:
                            xsize 220
                            ysize 180
                            background Solid("#1c1410")
                            padding (8, 8)
                            viewport:
                                xfill True
                                yfill True
                                scrollbars "vertical"
                                mousewheel True
                                vbox:
                                    spacing 4
                                    for _cid in get_all_clue_ids():
                                        $ _meta = clue_meta.get(_cid, {})
                                        $ _title = _meta.get("title", _cid)
                                        if _sel_a == _cid:
                                            $ _bg = Solid("#2a2c24", alpha=0.95)
                                        else:
                                            $ _bg = Solid("#1a1814", alpha=0.8)
                                        button:
                                            xsize 200
                                            ysize 28
                                            background _bg
                                            hover_background Solid("#2a2820", alpha=0.9)
                                            padding (8, 4)
                                            action SetScreenVariable("_sel_a", _cid)
                                            text "[_title]" size 14 color "#d0c8b8"

                    # 连接线
                    text "—" size 20 color "#6a6258"

                    # 线索 B
                    vbox:
                        text "线索 B" size 14 color "#a09588"
                        frame:
                            xsize 220
                            ysize 180
                            background Solid("#1c1410")
                            padding (8, 8)
                            viewport:
                                xfill True
                                yfill True
                                scrollbars "vertical"
                                mousewheel True
                                vbox:
                                    spacing 4
                                    for _cid in get_all_clue_ids():
                                        $ _meta = clue_meta.get(_cid, {})
                                        $ _title = _meta.get("title", _cid)
                                        if _sel_b == _cid:
                                            $ _bg = Solid("#2a2c24", alpha=0.95)
                                        else:
                                            $ _bg = Solid("#1a1814", alpha=0.8)
                                        button:
                                            xsize 200
                                            ysize 28
                                            background _bg
                                            hover_background Solid("#2a2820", alpha=0.9)
                                            padding (8, 4)
                                            action SetScreenVariable("_sel_b", _cid)
                                            text "[_title]" size 14 color "#d0c8b8"

                null height 8

                # 关联类型选择
                hbox:
                    spacing 8
                    text "类型：" size 14 color "#a09588"
                    for _lt, _info in LINK_TYPES.items():
                        textbutton _info["label"] action SetScreenVariable("_sel_type", _lt):
                            text_size 14
                            text_color ("#e8e0d0" if _sel_type == _lt else "#8a8075")
                            text_hover_color "#f3e2bc"
                            background Solid("#1c1410")
                            hover_background Solid("#2a2418")
                            selected_background Solid("#2a2c24")

                null height 8

                # 操作按钮
                hbox:
                    spacing 12

                    textbutton "创建关联" action [
                        Function(add_player_link_ui, _sel_a, _sel_b, _sel_type, ""),
                        SetScreenVariable("_msg", "关联已创建"),
                    ]:
                        text_size 16
                        text_color "#6a8542"
                        text_hover_color "#8ab060"
                        background Solid("#1a1c14")
                        hover_background Solid("#2a2c24")
                        selected_background Solid("#2a2c24")
                        sensitive _sel_a and _sel_b and (_sel_a != _sel_b)

                    textbutton "清空" action [
                        Function(lambda: setattr(store, "player_links", [])),
                        SetScreenVariable("_msg", ""),
                    ]:
                        text_size 16
                        text_color "#8a5050"
                        text_hover_color "#b06060"
                        background Solid("#1c1410")
                        hover_background Solid("#2a1818")

                    textbutton "关闭" action Hide("notebook_link_editor"):
                        text_size 16
                        text_color "#a09588"
                        text_hover_color "#f3e2bc"
                        background Solid("#1c1410")
                        hover_background Solid("#2a2418")

                null height 8

                # 消息提示
                if _msg:
                    text "[_msg]" size 14 color "#6a8542"
                else:
                    text "选择两条线索后点击「创建关联」" size 14 color "#4a4438"
