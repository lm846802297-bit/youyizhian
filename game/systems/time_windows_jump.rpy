# ============================================================================
# systems/time_windows_jump.rpy —— 小时级时间窗 + JUMP跨线解锁
# ⛔⛔ 已封版（2026-10-02）——428 模板（同一天切多个时间窗、多人物线 JUMP 跨线），
#   本作是单线六层演说、无跨线跳转；工具箱入口已注释隐藏。勿接入口。
# 灵感：428被封锁的涩谷
# 同一天切成6-8个时间窗，橙色关键词点击跨线跳转
# ============================================================================
init offset = -3

define TIME_WINDOWS = [
    {"time": "20:00", "xgetsu_done": False, "mc_done": False, "servant_done": False},
    {"time": "22:00", "xgetsu_done": False, "mc_done": False, "servant_done": False},
    {"time": "00:00", "xgetsu_done": False, "mc_done": False, "servant_done": False},
    {"time": "02:00", "xgetsu_done": False, "mc_done": False, "servant_done": False},
    {"time": "04:00", "xgetsu_done": False, "mc_done": False, "servant_done": False},
]

screen time_windows_jump_screen():
    modal True
    zorder 100
    add Solid("#1a1a1a", xysize=(1280, 720))

    text "⏰ 时间窗 · JUMP跨线":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 300 ysize 1
    text "同一天夜里切成5个时间窗——某条线读不下去时，橙色关键词点击跳去另一条线":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 时间轴
    frame:
        xalign 0.5 yalign 0.2 xsize 1000 ysize 200 background "#2a2520" padding (25, 25, 25, 25)
        hbox spacing 20 xalign 0.5:
            for win in TIME_WINDOWS:
                vbox spacing 8 xalign 0.5:
                    text win["time"]:
                        size 18 color "#cdbfa0" bold True
                    frame:
                        xsize 120 ysize 80 background "#3a3530" padding (8, 8, 8, 8)
                        vbox spacing 4:
                            text "香月：⬜" size 11 color "#888"
                            text "麦卡托：⬜" size 11 color "#888"
                            text "佣人：⬜" size 11 color "#888"

    # 说明
    frame:
        xalign 0.5 yalign 0.55 xsize 800 ysize 300 background "#2a2520" padding (25, 25, 25, 25)
        has vbox
        text "🔀 JUMP机制说明：":
            size 18 color "#cdbfa0" bold True
        null height 15
        vbox spacing 10:
            text "· 某条线读不下去时，文本里会冒出橙色关键词" size 14 color "#f3e2bc"
            text "· 点击关键词，立刻跳转到另一条主角线的对应位置" size 14 color "#f3e2bc"
            text "· 原来香月看到的那件事，在麦卡托这边是这个原因！" size 14 color "#f3e2bc"
            null height 10
            text "💡 示例：" size 14 color "#8b7355" bold True
            text "香月线：\"走廊传来脚步声……\"" size 14 color "#f3e2bc"
            text "      ↓ 点击【脚步声】JUMP" size 14 color "#b8924a"
            text "麦卡托线：\"我刚从厨房出来，走廊里的脚步声就是我。\"" size 14 color "#f3e2bc"

    textbutton "关闭":
        action Return() xalign 0.5 yalign 0.94 text_color "#888" text_size 14
