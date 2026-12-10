# ============================================================================
# screens/nohu_scene_screen.rpy —— 《鸦》DLC（野户村）· 地点勘验屏
# ----------------------------------------------------------------------------
# 出处：docs/02_系统设计/鸦DLC_野户村篇_探索玩法设计方案_20261012.md §三·3.3
#
# 手感沿用主线勘验屏（screens.rpy:2815 `screen investigation`）的三条：
#   ① 环境旁白（ambient）**先画**，可收集的（N）后画 ⇒ 后画的在上层，
#      否则 ambient 会抢走中心点击区（判据同主线 :2872-2874）
#   ② 收过的 N 类变成暗淡的「✓」，⛔ 不显示「x/N」
#   ③ 环境旁白不投放任何东西
#
# ⛔ 玩家面不给「这里还有几个没看」类提示（零分母）。
#
# 出口（判据 35fm）：`Return("hot:<hid>")` / `Return("leave")` /
#                    `Return("act:<label>")`（act 类热点直接交出 label 名）
# ============================================================================


screen nohu_scene_screen(pid):
    modal True
    zorder 230

    $ _site = nohu_site(pid) or {}
    $ _bg = nohu_site_bg(pid)

    add _bg

    ## 地点名（现象层地名，⛔ 不带「现场／案发地」这类判定词）
    $ _pname = nohu_locate_name(pid)
    text _pname:
        xpos 40 ypos 26 size 24 color "#e8dcc0"

    ## 底部提示（⛔ 无计数）
    $ _hint = "（看过的，会留在这里。）"
    text _hint:
        xalign 0.5 ypos 660 size 16 color "#8a8075"

    textbutton "（离开）":
        xalign 1.0 xoffset -40 ypos 26
        text_size 19 text_color "#cfc3a8"
        action Return("leave")

    ## ---- 热点（ambient 在下层，N/act 在上层）----
    for _hs in nohu_sorted_hotspots(pid):
        $ _t = str(_hs.get("type", "N")).lower()
        $ _hx = _hs.get("x", 0.5)
        $ _hy = 0.12 + _hs.get("y", 0.5) * 0.74
        $ _hid = _hs.get("id", "")
        $ _seen = nohu_looked_at(pid, _hid)

        if _t == "ambient":
            button:
                xpos _hx ypos _hy
                xanchor 0.5 yanchor 0.5
                xysize (160, 90)
                background None
                hover_background Solid("#ffffff14")
                action Return("hot:%s" % _hid)

                if not _seen:
                    add Solid("#b8924a99"):
                        xalign 0.5 yalign 0.5
                        xysize (10, 10)

        elif _t == "act":
            button:
                xpos _hx ypos _hy
                xanchor 0.5 yanchor 0.5
                xpadding 14 ypadding 8
                background Solid("#2a2a2aaa")
                hover_background Solid("#3f3728cc")
                action Return("act:%s" % _hs["label"])

                text "（走近些）":
                    size 16 color "#e0d3b4"

        else:
            ## N 类：已收集 ⇒ 暗淡「✓」；未收集 ⇒ 可点
            if _seen:
                text "✓":
                    xpos _hx ypos _hy
                    xanchor 0.5 yanchor 0.5
                    size 22 color "#6a6258"
            else:
                button:
                    xpos _hx ypos _hy
                    xanchor 0.5 yanchor 0.5
                    xysize (160, 90)
                    background None
                    hover_background Solid("#ffffff14")
                    action Return("hot:%s" % _hid)

                    add Solid("#d8cbb8cc"):
                        xalign 0.5 yalign 0.5
                        xysize (12, 12)

# ------------------------------------------------------------------
# screen nohu_closeup_overlay —— 鸦勘验特写 lightbox
#   2026-10-23 新增：对标主篇 investigation_closeup_overlay（screens.rpy:3117）。
#   此前鸦 30 个热点点击后**只有文字**、无任何图（互动层配图缺失）。
#   ⛔ 玩家面：只显示图＋现象层 caption，⛔ 不加解释／机制词／总数。
# ------------------------------------------------------------------
screen nohu_closeup_overlay():
    if store.nohu_closeup:
        $ _ncu = store.nohu_closeup
        button:
            xfill True
            yfill True
            background Solid("#050607f4")
            action [Function(nohu_close_closeup), Return(True)]
        add _ncu["image"]:
            fit "contain"
            xsize 1280
            ysize 780
            xalign 0.5
            yalign 0.44
        text _ncu["caption"]:
            xalign 0.5
            yalign 0.86
            xsize 1500
            text_align 0.5
            size 22
            color "#cfcfcf"
        text "（点击任意处继续）":
            xalign 0.5
            yalign 0.95
            size 14
            color "#666666"

