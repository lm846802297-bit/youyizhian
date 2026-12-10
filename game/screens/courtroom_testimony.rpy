# -*- coding: utf-8 -*-
# ============================================================================
# screens/courtroom_testimony.rpy —— 麦卡托证言 · 逆转裁判式法庭轻量 UI
# ----------------------------------------------------------------------------
# 落点：麦卡托集会演说（d7_church lecture3）关键证言句（2026-10-12 m05631③：集会底＝会客厅）。
# 形式感：半透明暗底压在现场背景上；证言大字居中；底部「追问 / 异议！」两钮。
#   · 追问（press）：逼麦卡托多解释一句，不扣分、不判对错。
#   · 异议（objection）：仅 allow_objection=True（玩家攒够 R）时亮红可点；
#     点了弹「异议！」大字屏，剧本再接麦卡托压回来——不真驳倒。
# 接线（剧本侧）：
#   $ _ret = renpy.call_screen("testimony_church", line="……", allow_objection=(n>=3))
#   if _ret[0] == "objection": call screen objection_popup() ; ...
# ============================================================================

screen testimony_church(line, allow_objection):
    modal True
    zorder 260
    add Solid("#000000b8", xysize=(config.screen_width, config.screen_height))

    # 顶部小标签
    text "证言":
        size 13
        color "#8a7a5a"
        xalign 0.5
        yalign 0.30

    # 证言大字
    text "[line]":
        size 24
        color "#ece0c2"
        xalign 0.5
        yalign 0.42
        text_align 0.5
        line_leading 38
        xsize 1100

    # 底部操作钮
    hbox:
        xalign 0.5
        yalign 0.72
        spacing 22

        button:
            action Return(("press",))
            background "#2a2520"
            hover_background "#3d362c"
            padding (30, 12, 30, 12)
            text "追问":
                size 18
                color "#cdbfa0"

        button:
            if allow_objection:
                action Return(("objection",))
                background "#5a1818"
                hover_background "#7a2424"
            else:
                action Return(("noop",))
                background "#1c1c1c"
                hover_background "#1c1c1c"
            padding (30, 12, 30, 12)
            text "异议！":
                size 18
                color ("#ff7a6a" if allow_objection else "#4a4a4a")


# 「异议！」大字弹屏（自消）。拍桌那一下的视觉锤。
transform objection_hit:
    on show:
        xalign 0.5 yalign 0.5
        xoffset 0
        linear 0.06 xoffset -14
        linear 0.06 xoffset 12
        linear 0.06 xoffset -8
        linear 0.06 xoffset 4
        linear 0.05 xoffset 0

screen objection_popup():
    modal False
    zorder 400
    add Solid("#00000000", xysize=(config.screen_width, config.screen_height))
    text "异议！":
        size 92
        color "#e02020"
        outlines [(3, "#ffffff", 0, 0)]
        text_align 0.5
        at objection_hit
