# ============================================================================
# systems/bookmark_system.rpy —— 三色书签标注系统
# 灵感：诡计×逻辑 1-2
# 绿色=有点在意，红色=非常在意，三周目回放高亮
# ============================================================================
init offset = -3

default persistent.bookmarks = []
default new_bookmark_text = ""

init python:
    def add_bookmark(color):
        """添加书签"""
        entry = new_bookmark_text.strip()
        if entry:
            persistent.bookmarks.append({
                "text": entry,
                "color": color,
            })
            store.new_bookmark_text = ""
            try: unlock_achievement("bookmark_added")
            except Exception: pass
            renpy.notify("书签记下了。")
            renpy.save_persistent()


screen bookmark_system_screen():
    modal True
    zorder 100
    add Solid("#1a1a1a")

    text "三色书签":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 300 ysize 1
    text "用不同颜色记下你在意的剧情点，之后可在这里翻看。":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 添加新书签
    frame:
        xalign 0.5 yalign 0.18 xsize 700 ysize 150 background "#2a2520" padding (20, 20, 20, 20)
        has vbox
        text "添一条书签：":
            size 16 color "#8b7355" bold True
        null height 10

        input:
            id "bookmark_input"
            value VariableInputValue("new_bookmark_text")
            xalign 0.5
            xsize 500
            ysize 35
            color "#f3e2bc"

        null height 15

        hbox:
            xalign 0.5 spacing 20
            textbutton "🟢 绿色（有点在意）":
                action Function(add_bookmark, "green")
                text_color "#cdbfa0" text_size 14
            textbutton "🔴 红色（非常在意）":
                action Function(add_bookmark, "red")
                text_color "#ff6b6b" text_size 14

    # 当前书签列表
    frame:
        xalign 0.5 yalign 0.52 xsize 700 ysize 400 background "#2a2520" padding (20, 20, 20, 20)
        # 🔴 2026-10-10 修（宪法 C3 零分母）：原写
        #   `"📑 你贴过的书签（共[len(persistent.bookmarks)]个）："` —— 「共 N 个」暴露总数。
        #   ⇒ 去掉计数，只留"你贴过的书签"。
        has vbox
        text "📑 你贴过的书签：":
            size 16 color "#8b7355" bold True
        null height 15

        if len(persistent.bookmarks) == 0:
            text "还没有书签——在上面添加第一个吧！":
                size 14 color "#888" xalign 0.5 yalign 0.5
        else:
            viewport:
                xsize 640
                ysize 310
                mousewheel True
                draggable True
                scrollbars "vertical"
                vbox spacing 10:
                    for bookmark in persistent.bookmarks:
                        frame:
                            xfill True background "#3a3530" padding (10, 10, 10, 10)
                            hbox spacing 12:
                                if bookmark["color"] == "red":
                                    text "🔴" size 18
                                else:
                                    text "🟢" size 18
                                text bookmark["text"].replace("{", "{{"):
                                    substitute False
                                    size 14 color "#f3e2bc"

    textbutton "关闭":
        action Hide("bookmark_system_screen") xalign 0.5 yalign 0.94 text_color "#888" text_size 14

    key "game_menu" action Hide("bookmark_system_screen")
