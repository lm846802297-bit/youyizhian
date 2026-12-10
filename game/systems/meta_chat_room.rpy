# ============================================================================
# systems/meta_chat_room.rpy —— Meta对话室（角色直接对玩家说话）
# 灵感：Ever17 + Jenny LeClue
# 三周目全景视角，角色跳出剧情，直接对屏幕前的你说话
# ============================================================================
init offset = -3

define META_DIALOGUES = [
    {"from": "麦卡托", "unlock_week": 3, "text": "又回到这座宅子了。"},
    {"from": "香月", "unlock_week": 3, "text": "你……是不是，比我更早知道这答案？"},
    {"from": "叙述者", "unlock_week": 3, "text": "这本手帐翻到哪一页，还是由你决定。"},
]

init python:
    def meta_chat_review_lines():
        if not has("R24"):
            return ()
        return tuple(line for line in META_DIALOGUES if week_count >= line["unlock_week"])


screen meta_chat_room_screen():
    modal True
    zorder 250
    key "game_menu" action Hide("meta_chat_room_screen")
    add Solid("#1a1a1a", xysize=(config.screen_width, config.screen_height))

    text "对话室 · 当面说破":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 350 ysize 1
    frame:
        xalign 0.5 yalign 0.4 xsize 850 background "#2a2520" padding (25, 25, 25, 25)
        vbox:
            spacing 18
            for dialogue in meta_chat_review_lines():
                text dialogue["from"] + "：":
                    size 17 color "#b8924a" bold True
                text dialogue["text"]:
                    size 18 color "#f3e2bc"

    textbutton "关闭":
        action Hide("meta_chat_room_screen") xalign 0.5 yalign 0.94 text_color "#888" text_size 14
