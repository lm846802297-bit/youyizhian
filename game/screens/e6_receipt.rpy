# -*- coding: utf-8 -*-
# ============================================================================
# screens/e6_receipt.rpy —— E6 控诉式收据（L6 的唯一正确实现 · 缺口①）
# ----------------------------------------------------------------------------
# 时机：三周目「不接受」→ 世界崩坏(bg_world_break)之后。
# 它不是结局动画，也不是"正确答案回顾"——是一份可滚动的行为收据：
#   逐条陈列你做过的事（来自 player_behavior.rpy 的真实日志），不评分、不引导。
# 数据：e6_receipt_rows() / e6_receipt_last_line()（systems/player_behavior.rpy）
# 接线：在 E6 不接受分支 label 末尾
#       call open_e6_receipt   （本文件末尾 label）
# 之后：接密室庄入口（§6.7）。结局文本仍统一进 script/endings.rpy。
# ============================================================================

screen e6_receipt():
    modal True
    zorder 250
    add Solid("#050303", xysize=(config.screen_width, config.screen_height))

    # 用 scroll 装下所有行；收据是"摊开的手稿"，长是它的形态
    frame:
        xalign 0.5
        yalign 0.5
        xsize 720
        ysize 600
        background "#0d0b08"
        padding (36, 28, 36, 28)

        vbox:
            spacing 12

            viewport:
                xsize 648
                ysize 474
                scrollbars "vertical"
                mousewheel True
                draggable True
                yinitial 0.0
                vbox:
                    spacing 18
                    xalign 0.5

                    text "控 诉 清 单":
                        size 30
                        color "#f3e2bc"
                        bold True
                        xalign 0.5

                    text "（这不是结案报告。是你翻这本书的时候，做过的事。）":
                        size 12
                        color "#6b5d48"
                        xalign 0.5

                    null height 8
                    add Solid("#b8924a", xsize=560, ysize=1):
                        xalign 0.5

                    # 逐条行为（label —— value）
                    for row in e6_receipt_rows():
                        hbox:
                            xalign 0.5
                            spacing 18
                            text "[row[0]]":
                                size 15
                                color "#cdbfa0"
                                xalign 0.0
                            text "[row[1]]":
                                size 16
                                color "#f5e6c8"
                                bold True
                                xalign 1.0

                    # 剧场前预断明细（无则整段不显示）：你开演前先猜过什么
                    $ _pj = e6_receipt_prejudgment_details()
                    if _pj:
                        null height 6
                        add Solid("#3a3530", xsize=560, ysize=1):
                            xalign 0.5
                        text "—— 你开演前先猜过什么 ——":
                            size 13
                            color "#8b7355"
                            xalign 0.5
                        for p in _pj:
                            $ _pj_line = "、".join(p["blocks"])
                            text "灯亮之前：[_pj_line]":
                                size 13
                                color "#cdbfa0"
                                xalign 0.0

                    # 立场明细：你在哪几处没买账（无则整段不显示）
                    $ _st = e6_receipt_stance_details()
                    if _st:
                        null height 6
                        add Solid("#3a3530", xsize=560, ysize=1):
                            xalign 0.5
                        text "—— 你在哪几处没买账 ——":
                            size 13
                            color "#8b7355"
                            xalign 0.5
                        for s in _st:
                            text "对[s['who']]，你心里[s['how']]":
                                size 13
                                color "#e0b8b8"
                                xalign 0.0

                    # 嘴上表态明细：你真正当众说出口的（无则整段不显示）
                    $ _al = e6_receipt_aloud_details()
                    if _al:
                        null height 6
                        add Solid("#3a3530", xsize=560, ysize=1):
                            xalign 0.5
                        text "—— 你嘴上说出口的 ——":
                            size 13
                            color "#8b7355"
                            xalign 0.5
                        for s in _al:
                            text "对[s['who']]，你[s['how']]":
                                size 13
                                color "#b8c8e0"
                                xalign 0.0

                    # 递证明细：你对质时递过哪些证据（无则整段不显示）
                    $ _rl = e6_receipt_relay_details()
                    if _rl:
                        null height 6
                        add Solid("#3a3530", xsize=560, ysize=1):
                            xalign 0.5
                        text "—— 你在对质里递过的证据 ——":
                            size 13
                            color "#8b7355"
                            xalign 0.5
                        for r in _rl:
                            $ _proof_line = "、".join(r["proofs"]) if r["proofs"] else "（你抢着说了话）"
                            $ _led_mark = " 〔你主导了这次反驳〕" if r["led"] else ""
                            text "[r['scene']][_led_mark]":
                                size 13
                                color "#c8b8d8"
                                xalign 0.0
                            text "    → [_proof_line]":
                                size 12
                                color "#b9a98c"
                                xalign 0.0

                    # 私人推理链明细（无则整段不显示；你当时信了哪句、凭什么否了哪条）
                    $ _details = e6_receipt_judgment_details()
                    if _details:
                        null height 6
                        add Solid("#3a3530", xsize=560, ysize=1):
                            xalign 0.5
                        text "—— 你当时是怎么想的 ——":
                            size 13
                            color "#8b7355"
                            xalign 0.5
                        for d in _details:
                            text "你留下的：":
                                size 13
                                color "#b8924a"
                                xalign 0.0
                            for k in d["kept"]:
                                hbox:
                                    spacing 8
                                    text "留下":
                                        size 12
                                        color "#8fae7a"
                                    text "[k]":
                                        size 13
                                        color "#e8dcc8"
                            for e in d["eliminated"]:
                                hbox:
                                    spacing 8
                                    text "排除":
                                        size 12
                                        color "#8b2635"
                                    text "[e[0]]":
                                        size 13
                                        color "#b9a98c"
                                    if e[1]:
                                        text "（据 [e[1]]）":
                                            size 11
                                            color "#6b5d48"

                    # 私人手札：玩家自己随手写过的猜想（纯记录，零评判）
                    $ _pn = persistent.private_notes or []
                    if _pn:
                        null height 6
                        add Solid("#3a3530", xsize=560, ysize=1):
                            xalign 0.5
                        text "—— 你自己随手写过的猜想 ——":
                            size 13
                            color "#8b7355"
                            xalign 0.5
                        for i, note in enumerate(_pn):
                            $ _n_text, _n_layer, _n_week = note
                            text "（[_n_text!q]）":
                                size 13
                                color "#d8c8a0"
                                xalign 0.0

                    null height 10
                    add Solid("#8b2635", xsize=560, ysize=1):
                        xalign 0.5

                    # 固定最后一行
                    text "[e6_receipt_last_line()]":
                        size 14
                        color "#8b2635"
                        italic True
                        xalign 0.5

            button:
                action Return("finish")
                background "#8b2635"
                hover_background "#a83a48"
                padding (22, 9, 22, 9)
                xalign 0.5
                text "把这份控诉清单，折起来":
                    size 15
                    color "#f5e6c8"
                    bold True


# 剧情 label：call open_e6_receipt
label open_e6_receipt:
    call screen e6_receipt()
    # 收据结束后不做任何真相宣告；由调用方路由去密室庄/无解答结局
    return
