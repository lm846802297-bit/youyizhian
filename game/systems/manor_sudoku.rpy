# ============================================================================
# systems/manor_sudoku.rpy —— 洋馆人位置空间数独
# ----------------------------------------------------------------------------
# 灵感：Murdoku（数独×谋杀案）
# 把嫌疑人放到洋馆平面图的房间格子里
# 用逻辑规则推导出谁和死者在同一间密室
# ============================================================================
init offset = -3


# ============================================================================
# 数据：洋馆房间
# ============================================================================
define MANOR_ROOMS = ["书房", "卧室", "厨房", "大厅", "教堂", "绞刑塔"]
define MANOR_SUSPECTS = ["管家", "女仆", "木更津", "香月", "八千代", "雾绘", "夕颜", "山部"]


# ============================================================================
# 状态：位置数独
# ============================================================================
default persistent.manor_placement = {}  # {room: suspect_name}


# ============================================================================
# 函数：放置/移除嫌疑人
# ============================================================================
init python:
    def place_suspect_in_room(room, suspect):
        """把嫌疑人放到房间里。"""
        # 如果房间已经有人，先移出来
        for r, s in persistent.manor_placement.items():
            if s == suspect:
                del persistent.manor_placement[r]
                break

        persistent.manor_placement[room] = suspect

    def remove_suspect_from_room(room):
        """从房间里移除嫌疑人。"""
        if room in persistent.manor_placement:
            del persistent.manor_placement[room]

    def reset_manor_placement():
        """重置所有位置。"""
        persistent.manor_placement = {}


# ============================================================================
# Screen：洋馆平面图
# ============================================================================
screen manor_sudoku_screen():
    modal True
    zorder 100

    add Solid("#1a1a1a", xysize=(1280, 720))

    # 标题
    text "🏠 洋馆人位置 · 空间数独":
        xalign 0.5
        yalign 0.04
        size 26
        color "#cdbfa0"
        bold True

    # 装饰线
    add "#b8924a" xalign 0.5 yalign 0.075 xsize 350 ysize 1

    # 说明
    text "根据不在场证明，把嫌疑人放到正确的房间里——找出谁和死者在同一间密室":
        xalign 0.5
        yalign 0.1
        size 14
        color "#888"

    # 洋馆平面图（2行3列房间）
    frame:
        xalign 0.5
        yalign 0.16
        xsize 800
        ysize 350
        background "#2a2520"
        padding (20, 20, 20, 20)

        grid 3 2:
            spacing 15
            xalign 0.5
            yalign 0.5

            for room in MANOR_ROOMS:
                $ occupant = persistent.manor_placement.get(room, None)

                button:
                    action Return()  # 点击房间选择要放的人（简化版）
                    xsize 220
                    ysize 140
                    background "#3a3530"
                    hover_background "#cdbfa0"

                    vbox:
                        spacing 8
                        xalign 0.5
                        yalign 0.5

                        text "🚪" size 24
                        text room:
                            size 16
                            color "#8b7355"
                            bold True

                        if occupant:
                            text "👤 " + occupant:
                                size 14
                                color "#f3e2bc"
                        else:
                            text "（空）":
                                size 14
                                color "#666"

    # 嫌疑人列表（点击选择）
    frame:
        xalign 0.5
        yalign 0.58
        xsize 800
        ysize 180
        background "#2a2520"
        padding (15, 15, 15, 15)

        has vbox
        text "👥 嫌疑人列表（点击选择，再点房间放置）：":
            size 16
            color "#8b7355"
            bold True

        null height 10

        hbox:
            spacing 10
            xalign 0

            for s in MANOR_SUSPECTS:
                button:
                    action Function(place_suspect_in_room, "书房", s)  # 简化：直接放到书房
                    xsize 90
                    ysize 40
                    background "#3a3530"
                    hover_background "#cdbfa0"

                    text s:
                        xalign 0.5
                        yalign 0.5
                        size 13
                        color "#f3e2bc"

    # 底部按钮
    hbox:
        xalign 0.5
        yalign 0.9
        spacing 30

        textbutton "🔄 重置":
            action Function(reset_manor_placement)
            text_color "#888"
            text_size 14

        textbutton "关闭":
            action Return()
            text_color "#888"
            text_size 14
