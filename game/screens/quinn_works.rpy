# -*- coding: utf-8 -*-
# ============================================================================
# screens/quinn_works.rpy —— 国名系列·十部作品卡（§5.2）
# ----------------------------------------------------------------------------
# 入口：工具箱「国名系列」。只读，不可改。
# 未到 reveal_layer 的卡是墨点（？？？），到了才翻出作品名与本案比拟点。
# ============================================================================

screen quinn_works_screen(focus_id=None):
    modal True
    zorder 120
    key "game_menu" action Hide("quinn_works_screen")

    add Solid("#0e0c08f2", xysize=(config.screen_width, config.screen_height))

    frame:
        xalign 0.5
        yalign 0.5
        xsize 900
        ysize 620
        background "#1a1712"
        padding (28, 22, 28, 22)

        vbox:
            spacing 10
            xalign 0.5

            text "国名系列 · 十部" size 24 color "#cdbfa0" bold True xalign 0.5
            add "#8b7355" xalign 0.5 yalign 0.07 xsize 300 ysize 1
            text "这宅子的十天，照着十部旧书排下来——每一本，都收着一条人命。" size 13 color "#8b7355" xalign 0.5

            viewport:
                xsize 840
                ysize 480
                scrollbars "vertical"
                vbox:
                    spacing 8
                    for w in QUINN_WORKS:
                        $ _unlocked = getattr(persistent, "max_layer_ever", 0) >= w["reveal_layer"]
                        frame:
                            xfill True
                            background "#241f18"
                            padding (14, 10, 14, 10)
                            if _unlocked:
                                hbox:
                                    spacing 16
                                    text "[w['title']]" size 18 color "#cdbfa0" bold True xsize 200
                                    vbox:
                                        spacing 2
                                        text "——[w['victim']]" size 14 color "#b8924a"
                                        text "[w['device']]" size 14 color "#9a8f78"
                            else:
                                hbox:
                                    spacing 16
                                    text "？？？" size 18 color "#4a443c" bold True xsize 200
                                    text "（还翻不到这一本）" size 14 color "#4a443c"

            if focus_id is not None:
                text "↑ 就是这一本。" size 12 color "#b8924a" xalign 0.5

            textbutton "合上":
                action Hide("quinn_works_screen")
                text_color "#8b7355" text_size 14 xalign 0.5
