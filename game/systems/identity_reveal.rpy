# ============================================================================
# systems/identity_reveal.rpy —— 身份反转对比
# 灵感：Type Help / 加利宅邸悬案
# 玩家自己也是局中人——左边是你以为的身份，右边是真实身份
# ============================================================================
init offset = -3

screen identity_reveal_screen():
    modal True
    zorder 100
    add Solid("#1a1a1a", xysize=(1280, 720))

    text "🎭 你到底是谁？":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 350 ysize 1
    text "你不是外来侦探——你本来就在局中":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 左右对比
    hbox:
        xalign 0.5 yalign 0.25 spacing 40

        # 左边：你以为的
        frame:
            xsize 350 ysize 400 background "#2a2520" padding (25, 25, 25, 25)
            vbox spacing 15 xalign 0.5:
                text "❓ 你以为的你":
                    size 20 color "#888" bold True
                null height 20
                text "🕵️" size 60 color "#666"
                null height 15
                text "香月":
                    size 22 color "#666" bold True
                text "外来侦探":
                    size 16 color "#666"
                text "受邀来查案的外人":
                    size 14 color "#666"

        # 对阵
        text "对阵":
            size 32 color "#b8924a" bold True yalign 0.4

        # 右边：真实的
        frame:
            xsize 350 ysize 400 background "#2a2520" padding (25, 25, 25, 25)
            vbox spacing 15 xalign 0.5:
                text "✨ 真实的你":
                    size 20 color "#cdbfa0" bold True
                null height 20
                text "🔮" size 60 color "#cdbfa0"
                null height 15
                text "木更津":
                    size 22 color "#cdbfa0" bold True
                text "案件的中心人物":
                    size 16 color "#f3e2bc"
                text "你本来就是这桩案子的因果链里的一环":
                    size 14 color "#f3e2bc"

    textbutton "关闭":
        action Return() xalign 0.5 yalign 0.94 text_color "#888" text_size 14
