# ============================================================================
# systems/npc_schedule.rpy —— NPC日程表+偷听
# ----------------------------------------------------------------------------
# 灵感：凶影疑云 / 极乐迪斯科
# 每个NPC有自己的日程，你可以在不同时间点蹲守、偷听对话
# ============================================================================
init offset = -3


# ============================================================================
# 数据：NPC日程
# ============================================================================
define NPC_SCHEDULES = {
    "管家": [
        {"time": "早上8点", "location": "厨房", "what": "在准备早餐"},
        {"time": "中午12点", "location": "大厅", "what": "在收拾餐桌"},
        {"time": "晚上10点", "location": "走廊", "what": "偷偷在打电话……"},
    ],
}


# ============================================================================
# Screen：NPC日程表
# ============================================================================
screen npc_schedule_screen():
    modal True
    zorder 100

    add Solid("#1a1a1a", xysize=(1280, 720))

    # 标题
    text "🕐 NPC日程表 · 偷听对话":
        xalign 0.5
        yalign 0.05
        size 26
        color "#cdbfa0"
        bold True

    # 装饰线
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 350 ysize 1

    # 说明
    text "根据日程蹲守NPC，偷听他们的私下对话":
        xalign 0.5
        yalign 0.115
        size 14
        color "#888"

    # 日程列表
    frame:
        xalign 0.5
        yalign 0.18
        xsize 800
        ysize 550
        background "#2a2520"
        padding (25, 25, 25, 25)

        has vbox
        vbox:
            spacing 20
            xalign 0

            for npc_name, schedule in NPC_SCHEDULES.items():
                text "👤 [npc_name] 的一天：":
                    size 18
                    color "#cdbfa0"
                    bold True

                null height 10

                for slot in schedule:
                    frame:
                        xfill True
                        background "#3a3530"
                        padding (12, 12, 12, 12)

                        hbox:
                            spacing 15
                            xalign 0

                            text "🕐" size 18
                            text slot["time"]:
                                size 16
                                color "#f3e2bc"
                                bold True
                            text "在" + slot["location"]:
                                size 15
                                color "#888"

        null height 15

        text "💡 提示：晚上10点去走廊，可以听到管家的秘密电话……":
            size 14
            color "#b8924a"
            xalign 0.5

    # 关闭按钮
    textbutton "关闭":
        action Return()
        xalign 0.5
        yalign 0.93
        text_color "#888"
        text_size 14
