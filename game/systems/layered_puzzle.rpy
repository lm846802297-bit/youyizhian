# ============================================================================
# systems/layered_puzzle.rpy —— 拼图碎片叙事
# 灵感：Gorogoa
# 拖拽图片图层重叠，触发新剧情
# ============================================================================
init offset = -3

screen layered_puzzle_screen():
    modal True
    zorder 100
    add Solid("#1a1a1a", xysize=(1280, 720))

    text "🖼️ 图层拼图 · 重叠触发剧情":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 350 ysize 1
    text "把两张图片拖到一起重叠——就会发现隐藏的联系":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 拼图区域
    frame:
        xalign 0.5 yalign 0.2 xsize 900 ysize 600 background "#2a2520" padding (25, 25, 25, 25)
        has vbox
        grid 2 2 spacing 20:
            for i in range(4):
                frame:
                    xsize 380 ysize 250 background "#3a3530" padding (15, 15, 15, 15)
                    vbox spacing 10 xalign 0.5 yalign 0.5:
                        text "🖼️" size 50 color "#666"
                        text "图片 [i+1]":
                            size 16 color "#888"

        null height 20
        text "💡 试试把【窗户的图】和【密室的图】叠在一起——会发现窗户其实就是密室的出口！":
            size 14 color "#b8924a" xalign 0.5

    textbutton "关闭":
        action Return() xalign 0.5 yalign 0.94 text_color "#888" text_size 14
