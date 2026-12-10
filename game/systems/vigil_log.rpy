# ============================================================================
# systems/vigil_log.rpy —— 守夜观察日志
# 晚上守夜时记录的观察，能发现白天看不到的细节
# ============================================================================
init offset = -3

# 守夜观察记录
define VIGIL_OBSERVATIONS = [
    {"time": "22:00", "observation": "管家端着茶杯上了二楼", "important": False},
    {"time": "23:00", "observation": "图书室的灯灭了——麦卡托已经睡了？", "important": True},
    {"time": "00:00", "observation": "走廊传来脚步声，但很快就消失了", "important": True},
    {"time": "01:00", "observation": "窗外有黑影闪过——是鸟还是别的？", "important": False},
]

screen vigil_log_screen():
    modal True
    zorder 100
    add Solid("#1a1a1a", xysize=(1280, 720))

    text "🌙 守夜观察日志":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 250 ysize 1
    text "晚上守夜时记录的观察——能发现白天看不到的细节":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 观察记录列表
    frame:
        xalign 0.5 yalign 0.2 xsize 900 ysize 650 background "#2a2520" padding (25, 25, 25, 25)
        vbox spacing 15:
            for obs in VIGIL_OBSERVATIONS:
                frame:
                    xfill True background "#3a3530" padding (15, 15, 15, 15)
                    hbox spacing 20:
                        text "🕐 " + obs["time"]:
                            size 16 color "#8b7355" bold True
                        if obs["important"]:
                            text "⭐ " + obs["observation"]:
                                size 15 color "#ffd93d"
                        else:
                            text obs["observation"]:
                                size 15 color "#f3e2bc"

    textbutton "关闭":
        action Return() xalign 0.5 yalign 0.94 text_color "#888" text_size 14
