# ============================================================================
# 读法轨迹：只回看本档已到达的读法及亲手提交的判断。
# ============================================================================
init offset = -3

init python:
    def fc_visible_layers():
        reached = current_layer()
        return [item for item in LAYER_TABLE if item[0] <= reached]

    def fc_readings(want):
        readings = []
        for sid, state in (hs_results or {}).items():
            if state in want and hs_visible(sid):
                card = SOLUTION_CARDS[sid]
                readings.append((card.get("case", ""), sid, hs_escape(card.get("title", sid))))
        return sorted(readings)

screen story_flowchart_screen():
    modal True
    zorder 251

    add Solid("#14110d")
    key "game_menu" action Hide("story_flowchart_screen")

    $ _layers = fc_visible_layers()
    $ _blood = fc_readings(("rejected",))
    $ _kept = fc_readings(("verified",))
    $ _hang = fc_readings(("partial",))

    # 标题
    text "读法轨迹 · 你走过的路":
        xalign 0.5
        yalign 0.035
        size 26
        color "#cdbfa0"

    add Solid("#7a6a44", xsize=360, ysize=1):
        xalign 0.5
        yalign 0.072

    text "立住的亮着，没走通的留着印——这些印子，就是你读这本书的路":
        xalign 0.5
        yalign 0.092
        size 14
        color "#8a8270"

    viewport:
        xalign 0.5
        yalign 0.125
        xsize 1040
        ysize 515
        scrollbars "vertical"
        draggable True
        mousewheel True
        spacing 0

        vbox:
            xsize 1000
            xalign 0.5
            spacing 16

            if _layers:
                text "走过的读法" size 17 color "#b8924a"
                add Solid("#3a3328", xsize=1000, ysize=1)
                for _num, _name, _color in _layers:
                    text ("· " + _name) id ("fc_layer_%d" % _num) size 19 color _color
                null height 8

            # ---------- 下半：归因血痕 ----------
            if _blood:
                null height 4
                text "被现实划掉的读法":
                    size 17
                    color "#a85a4e"
                vbox:
                    xsize 1000
                    spacing 7
                    for _case, _sid, _title in _blood:
                        hbox:
                            spacing 10
                            text _case:
                                size 15
                                color "#6e463f"
                            text _title id ("fc_reading_" + _sid):
                                size 15
                                color "#8a3b32"
                            text "驳回":
                                size 13
                                color "#6e463f"

            if _kept:
                null height 6
                text "立住的读法":
                    size 17
                    color "#cdbfa0"
                vbox:
                    xsize 1000
                    spacing 7
                    for _case, _sid, _title in _kept:
                        hbox:
                            spacing 10
                            text _case:
                                size 15
                                color "#8a7d5a"
                            text _title id ("fc_reading_" + _sid):
                                size 15
                                color "#cdbfa0"
                            text "印证":
                                size 13
                                color "#8a7d5a"

            if _hang:
                null height 6
                text "还悬着、没被裁定的读法":
                    size 17
                    color "#7a7468"
                vbox:
                    xsize 1000
                    spacing 7
                    for _case, _sid, _title in _hang:
                        hbox:
                            spacing 10
                            text _case:
                                size 15
                                color "#5d5850"
                            text _title id ("fc_reading_" + _sid):
                                size 15
                                color "#7a7468"
                            text "存疑":
                                size 13
                                color "#5d5850"

            if not (_blood or _kept or _hang):
                null height 10
                text "到这里，还没有你亲手下的判断。":
                    xalign 0.5
                    size 15
                    color "#6a6258"
                text "去手帐的「假设」页，把你此刻信的读法写下来——错了也留着，那也是路。":
                    xalign 0.5
                    size 13
                    color "#5a544c"

            null height 10

    textbutton "合上":
        action Hide("story_flowchart_screen")
        xalign 0.5
        yalign 0.95
        text_size 16
        text_color "#9a8f76"
        text_hover_color "#e0d4b0"
