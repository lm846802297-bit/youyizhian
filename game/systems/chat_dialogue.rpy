# ============================================================================
# systems/chat_dialogue.rpy —— Chat式对话系统
# 灵感：流言侦探
# 模拟手机聊天，和角色实时对话
# ============================================================================
init offset = -3

define CHAT_MESSAGES = [
    {"from": "麦卡托", "text": "你到了吗？", "time": "18:30"},
    {"from": "香月", "text": "刚下船，洋馆比我想象的大。", "time": "18:45"},
    {"from": "麦卡托", "text": "小心点，这里不对劲。", "time": "18:46"},
    {"from": "麦卡托", "text": "特别是晚上12点以后，不要去二楼。", "time": "18:47"},
    {"from": "香月", "text": "？为什么？", "time": "18:50"},
    {"from": "麦卡托", "text": "……到时候你就知道了。", "time": "18:51"},
]

screen chat_dialogue_screen():
    modal True
    zorder 100
    key "K_ESCAPE" action Hide("chat_dialogue_screen")
    add Solid("#1a1a1a", xysize=(1280, 720))

    text "💬 手机聊天 · 和麦卡托的对话":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 350 ysize 1

    # 聊天界面
    frame:
        xalign 0.5 yalign 0.15 xsize 500 ysize 650 background "#2a2520" padding (20, 20, 20, 20)
        vbox spacing 12:
            for msg in CHAT_MESSAGES:
                if msg["from"] == "香月":
                    # 自己发的，右对齐
                    frame:
                        xalign 1.0 background "#4a5568" padding (10, 10, 10, 10)
                        has vbox
                        text msg["text"]:
                            size 14 color "#fff"
                        text msg["time"]:
                            size 10 color "#999" xalign 1.0
                else:
                    # 对方发的，左对齐
                    frame:
                        xalign 0.0 background "#3a3530" padding (10, 10, 10, 10)
                        has vbox
                        text msg["from"] + "：":
                            size 12 color "#888"
                        text msg["text"]:
                            size 14 color "#f3e2bc"
                        text msg["time"]:
                            size 10 color "#999"

    textbutton "关闭":
        action Hide("chat_dialogue_screen") xalign 0.5 yalign 0.94 text_color "#888" text_size 14
