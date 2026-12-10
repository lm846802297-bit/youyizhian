# ============================================================================
# systems/silhouette_gallery.rpy —— 开局剪影编号→逐个揭名
# 灵感：Type Help / 加利宅邸悬案
# 11名涉案者开局只给编号，姓名身份全靠从对话细节里抠
# ============================================================================
init offset = -3

define SUSPECT_SILHOUETTES = [
    {"id": "A", "name": "？？？", "role": "仆人A", "revealed": False},
    {"id": "B", "name": "？？？", "role": "客人B", "revealed": False},
    {"id": "C", "name": "？？？", "role": "医生C", "revealed": False},
    {"id": "D", "name": "？？？", "role": "管家D", "revealed": True, "real_name": "老管家"},
    {"id": "E", "name": "？？？", "role": "女仆E", "revealed": True, "real_name": "小女仆"},
    {"id": "F", "name": "？？？", "role": "长子F", "revealed": False},
    {"id": "G", "name": "？？？", "role": "次子G", "revealed": False},
]

screen silhouette_gallery_screen():
    modal True
    zorder 100
    add Solid("#1a1a1a", xysize=(1280, 720))

    text "👤 人物剪影 · 逐个揭名":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 300 ysize 1
    text "你刚到洋馆，谁都不认识——从对话细节里慢慢认出他们是谁":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 剪影画廊
    frame:
        xalign 0.5 yalign 0.2 xsize 900 ysize 650 background "#2a2520" padding (25, 25, 25, 25)
        grid 3 3 spacing 20:
            for person in SUSPECT_SILHOUETTES:
                frame:
                    xsize 250 ysize 180 background "#3a3530" padding (15, 15, 15, 15)
                    vbox spacing 10 xalign 0.5 yalign 0.5:
                        if person["revealed"]:
                            text "🧑" size 50 color "#cdbfa0"
                            text person["real_name"]:
                                size 16 color "#f3e2bc" bold True
                            text person["role"]:
                                size 12 color "#888"
                        else:
                            text "👤" size 50 color "#666"
                            text "编号 " + person["id"]:
                                size 18 color "#666" bold True
                            text person["role"]:
                                size 12 color "#666"

    textbutton "关闭":
        action Return() xalign 0.5 yalign 0.94 text_color "#888" text_size 14
