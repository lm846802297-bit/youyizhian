# -*- coding: utf-8 -*-
# ============================================================================
# screens/action_review.rpy —— 终局「行动回顾」屏（P0 骨架 · 2026-10-10）
# ----------------------------------------------------------------------------
# 定位：把玩家这一路上做过的**行动**摊开——不是评分，不是对错回顾，
#       是「我做过这些选择」的现场感。终局＝行动汇总点（方案 §四）。
#   设计文档：docs/02_系统设计/玩家行动系统_阶段行动_设计方案_20261010.md
#   数据：action_review_rows()（systems/action_system.rpy）
#
# ★ 宪法纪律：
#   · C3 零分母 —— ⛔ 不显示「你做了 N 件事」类计数
#   · C4 四不   —— ⛔ 文案不含层名/机制词；⛔ 不暗示通向哪个结局
#   · C17 不代劳 —— 只陈列玩家做过的事，⛔ 不提示「你漏了什么」
#   · C5 现象层 —— 行动文案为第一人称叙事化，⛔ 不给归因结论
# ============================================================================

screen action_review():
    modal True
    zorder 252
    add Solid("#050505", xysize=(config.screen_width, config.screen_height))

    frame:
        xalign 0.5
        yalign 0.5
        xsize 760
        ysize 620
        background "#0b0a08"
        padding (40, 32, 40, 32)

        vbox:
            spacing 12

            viewport:
                xsize 680
                ysize 490
                scrollbars "vertical"
                mousewheel True
                draggable True
                yinitial 0.0
                vbox:
                    spacing 16
                    xalign 0.5

                    text "走 过 的 路":
                        size 30
                        color "#e8dcc8"
                        bold True
                        xalign 0.5

                    text "（在给出回答之前——我想再看一眼，这一路上我都做过什么。）":
                        size 12
                        color "#6b5d48"
                        xalign 0.5

                    null height 10

                    # ── 行动逐条陈列（⭐ 精选 · 每阶段至多 3 条，防刷屏）──
                    #   ⛔ C3 静默精选：玩家看不到被省略的条数
                    $ _acts = action_review_rows_refined()
                    if _acts:
                        python:
                            _cur_stage = None
                        for _stage, _text in _acts:
                            if _stage != _cur_stage:
                                python:
                                    _cur_stage = _stage
                                null height 4
                                add Solid("#3a3530", xsize=600, ysize=1):
                                    xalign 0.5
                            text "[_text]":
                                size 15
                                color "#d8c8a0"
                                xalign 0.0
                                xsize 600
                    else:
                        text "（……什么也没有。）":
                            size 15
                            color "#7a6f56"
                            xalign 0.5

                    null height 12
                    add Solid("#8b7355", xsize=600, ysize=1):
                        xalign 0.5

                    text "（这些，我都还记得。）":
                        size 14
                        color "#b8924a"
                        italic True
                        xalign 0.5

                    # ── 象限总结（🔧 2026-10-10 修：原在 frame **外** ⇒ 会被画到黑底上）──
                    #   ⛔ 无数字／⛔ 无序数／⛔ 不判优劣（C3 + 丙型不裁定）
                    $ _sq = style_quadrant_lines()
                    if _sq:
                        null height 16
                        add Solid("#3a3530", xsize=600, ysize=1):
                            xalign 0.5
                        text "[_sq[0]]":
                            size 14
                            color "#c8b898"
                            xalign 0.0
                            xsize 600
                        text "[_sq[1]]":
                            size 14
                            color "#c8b898"
                            xalign 0.0
                            xsize 600

            button:
                action Return("finish")
                background "#3a3528"
                hover_background "#5a5040"
                padding (24, 10, 24, 10)
                xalign 0.5
                text "（抬起头。）":
                    size 15
                    color "#f0e4cc"
                    bold True


# 剧情 label：call open_action_review
label open_action_review:
    call screen action_review()
    return
