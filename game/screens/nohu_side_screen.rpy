# ============================================================================
# screens/nohu_side_screen.rpy —— 《鸦》DLC（野户村篇）· 村侧子地图屏
# ----------------------------------------------------------------------------
# 形态同探索地图屏（nohu_map_screen.rpy）的节点布局，但：
#   · 只出示村侧道路表的相邻节点（data/nohu_side.rpy）
#   · ⛔ 不调时段推进；走动零耗时
#   · 「看看这里」只在当前节点还有未拿的 NC 线索时出现（⛔ 不显示计数）
#
# ⚠️ 坑（判据见 skill renpy-dev-troubleshooting）：
#   ① text 插值不认函数调用 ⇒ 先 `$` 算好再插变量
#   ② 节点坐标屏幕相对 0–1 ⇒ 直接挂 screen 下，⛔ 不套 yalign frame
#
# 出口（判据 35fm）：Return("move:<pid>") / Return("look") / Return("leave")
# ============================================================================


screen nohu_side_screen():
    modal True
    zorder 235

    $ _at = store.nohu_side_at
    $ _np = NOHU_SIDE_NODES.get(_at, {})
    $ _nb = nohu_side_neighbors(_at)
    $ _bg = _np.get("bg", "bg_nohu_village")
    $ _here_line = "（橘花站在：%s）" % _np.get("name", "")
    $ _show_look = not nohu_side_clue_taken_here()

    add _bg

    text _here_line:
        xalign 0.5 ypos 26 size 20 color "#e8dcc0"

    for _pid in _nb:
        $ _q = NOHU_SIDE_NODES.get(_pid, {})
        button:
            xpos _q.get("x", 0.5) ypos (0.10 + _q.get("y", 0.5) * 0.78)
            xanchor 0.5 yanchor 0.5
            xpadding 12 ypadding 8
            background Solid("#1a1a1a88")
            hover_background Solid("#3a3222cc")
            action Return("move:%s" % _pid)

            vbox:
                spacing 2
                xalign 0.5
                text _q.get("name", ""):
                    xalign 0.5 size 19 color "#d8cbb8"
                text "（往这边走）":
                    xalign 0.5 size 13 color "#b8924a"

    hbox:
        xalign 0.5 ypos 630 spacing 40

        if _show_look:
            textbutton "（看看这里。）":
                text_size 19 text_color "#cfc3a8"
                action Return("look")

        textbutton "（就到这里，回去。）":
            text_size 19 text_color "#cfc3a8"
            action Return("leave")
