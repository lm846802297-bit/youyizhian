# -*- coding: utf-8 -*-
# ============================================================================
# screens/stuck_helper_screen.rpy —— 统一卡关求助屏（三档提示收拢成一处）
# ----------------------------------------------------------------------------
# 为什么有它：原来三档提示是散的——
#   · 元提示方向（「这一环，嫌疑落在谁身」）藏在 notebook_3d 手帐里；
#   · 内心独白（香月按线索数的倾向 OS）逻辑写好却全程没接线（internal_monologue.rpy）；
#   · 教堂物象回顾（原「十块砖」面板，2026-11-06 改粉笔浮现式）是场景固定演出，不是全局卡关入口。
# 本屏把前两档聚合成一个 quick_menu 随时可呼出的轻 overlay。
# 铁律（H.3.4 不代劳）：只给"方向感"，不给凶手名/不给答案；空态不硬撑。
# ============================================================================

screen stuck_helper_screen():
    modal True
    zorder 250
    key "K_ESCAPE" action Hide("stuck_helper_screen")
    add Solid("#050303", xysize=(config.screen_width, config.screen_height))

    frame:
        xalign 0.5
        yalign 0.5
        xsize 640
        ysize 460
        background "#0d0b08"
        padding (32, 24, 32, 24)

        viewport:
            mousewheel True
            draggable True
            vbox:
                spacing 14
                xalign 0.5

                text "卡在哪了？":
                    size 26
                    color "#f3e2bc"
                    bold True
                    xalign 0.5

                text "（不是答案——是香月自己也在犯嘀咕。）":
                    size 12
                    color "#6b5d48"
                    xalign 0.5

                add Solid("#b8924a", xsize=500, ysize=1):
                    xalign 0.5

                # 香月的内心独白倾向（实时按已收集线索数算 lost/pointing/doubting）
                text "［香月心里］":
                    size 12
                    color "#8b7355"
                    xalign 0.0
                $ _stuck_monologue = monologue.on_stuck() if hasattr(store, 'monologue') else "（香月沉默着——他还没想清楚。）"
                text "[_stuck_monologue]":
                    size 15
                    color "#e8dcc0"
                    xalign 0.0

                # 元提示方向（手帐此刻若有「嫌疑落在谁身」格，就一并列出；空则整段不显示）
                $ _mh = mh_rows_for_render()
                if _mh:
                    null height 6
                    text "—— 方向（不是结论）——":
                        size 12
                        color "#8b7355"
                        xalign 0.0
                    for r in _mh:
                        if r["kind"] == "cell":
                            text "· [r['text']]":
                                size 13
                                color "#cdbfa0"
                                xalign 0.0
                        elif r["kind"] == "notice":
                            text "[r['text']]":
                                size 11
                                color "#6b5d48"
                                xalign 0.0

                # 第三档：现场/环境暗示方向（教堂物象、铭牌、唱片翻面——只指方向不代看）
                null height 6
                text "—— 现场（再点一次那些看过一眼的东西）——":
                    size 12
                    color "#8b7355"
                    xalign 0.0
                text "· 铭牌、被翻面的唱片——有没有哪个你扫过一眼、却没停下来想的？":
                    size 13
                    color "#cdbfa0"
                    xalign 0.0

                null height 8
                add Solid("#8b2635", xsize=500, ysize=1):
                    xalign 0.5

                text "系统不替你推理。——真卡住了，再回去翻手帐。":
                    size 11
                    italic True
                    color "#8b7355"
                    xalign 0.5

                null height 14
                button:
                    action Hide("stuck_helper_screen")
                    background "#2a5a4a"
                    hover_background "#3a6a5a"
                    padding (20, 8, 20, 8)
                    xalign 0.5
                    text "继续想":
                        size 14
                        color "#e8f0e8"
                        bold True
