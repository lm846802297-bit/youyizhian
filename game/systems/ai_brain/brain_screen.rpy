# ============================================================================
# systems/ai_brain/brain_screen.rpy —— AI 角色对话 UI（2026-09-18 原型）
# ----------------------------------------------------------------------------
# ★ 布局（1920x1080 基准，随分辨率缩放）：
#   左侧＝角色立绘＋名牌；右侧＝对话历史（viewport 滚动）；底部＝输入区。
# ★ Ren'Py 8.5.3 坑遵守：坐标全 int；text 渲染一律过 ai_esc（[ 转义）；
#   timer 只驱动纯函数（ai_poll / ai_try_focus），不驱动 $/ATL 状态。
# ★ 名牌色复用 data/characters.rpy 的 who_color（单一事实源）。
# ============================================================================
init -1 python:

    def ai_who_color(char):
        """取角色名牌色（characters.rpy 单一事实源）。
        ⚠️ 8.5.3 实测：Character 无 who_color 属性——该参数经 split_properties
        拆进 who_args，键名为 "color"。"""
        try:
            c = getattr(store, char)
            args = getattr(c, "who_args", None)
            if args and "color" in args:
                return args["color"]
        except Exception:
            pass
        return "#FFFFFF"

    def ai_display_name(char):
        return AI_CHARACTERS.get(char, {}).get("display", char)

# ────────────────────────────────────────────────────────────────────────
# 对话 screen
# ────────────────────────────────────────────────────────────────────────
screen ai_chat_screen(char):

    tag menu
    zorder 500

    default _ab_vadj = _AIRuntime.vadj
    default _ab_first = True

    # 背景：半透明深色遮罩
    add Solid("#101018EE")

    # ── 左侧：角色立绘 ──
    add AI_CHARACTERS.get(char, {}).get("spr", "") at ab_spr_left

    # 立绘名牌（左下）
    frame:
        xpos 24
        ypos 1010
        padding (16, 6)
        background Solid("#20202ADD")
        text ai_display_name(char):
            color ai_who_color(char)
            size 26

    # ── 顶部：标题条 ──
    frame:
        xpos 780
        ypos 40
        xsize 1060
        padding (20, 10)
        background Solid("#1C1C24EE")
        hbox:
            spacing 12
            text "与「" + ai_display_name(char) + "」对话":
                color "#F0F0F0"
                size 24
            if _AIRuntime.pending.get(char, False):
                text "思考中……":
                    color "#8AB8D8"
                    size 22
                    yalign 0.5
            else:
                text "可以自由提问":
                    color "#8890A0"
                    size 20
                    yalign 0.5

    # ── 中部：对话历史（viewport 滚动）──
    frame:
        xpos 780
        ypos 100
        xsize 1060
        ysize 760
        background Solid("#15151CEE")
        viewport id "ai_vp":
            yadjustment _ab_vadj
            mousewheel True
            draggable True
            vbox:
                spacing 10
                for msg in ai_sessions.get(char, []):
                    hbox:
                        xsize 1020
                        spacing 8
                        if msg.get("role") == "user":
                            text ai_esc("香月"):
                                color "#CCCCCC"
                                size 20
                                xsize 126
                            text ai_esc(msg.get("text", "")):
                                color "#E8E8E8"
                                size 21
                                xsize 886
                        else:
                            text ai_esc(ai_display_name(char)):
                                color ai_who_color(char)
                                size 20
                                xsize 126
                            hbox:
                                xsize 886
                                spacing 4
                                # D6 · C4：layer 模式指示器（回读变义）
                                if msg.get("layer_mode") == "inner":
                                    text "·内层":
                                        color "#8B2635"
                                        size 16
                                        yalign 0.5
                                elif msg.get("layer_mode") == "surface":
                                    text "·表层":
                                        color "#8890A0"
                                        size 16
                                        yalign 0.5
                                text ai_esc(msg.get("text", "")):
                                    color "#F5F5F0"
                                    size 21

    # ── 底部：输入区 ──
    frame:
        xpos 780
        ypos 880
        xsize 1060
        ysize 160
        background Solid("#1C1C24EE")
        hbox:
            spacing 10
            xpos 16
            ypos 40
            input id "chat_input":
                value VariableInputValue("ai_input_buffer")
                xsize 830
                length 80
                size 24
                color "#FFFFFF"
            textbutton "发送" action [Function(ai_submit_ui, char), Function(ai_try_focus)]:
                xsize 90
                ysize 56
                style "ai_style_button"
            textbutton "离开" action Return():
                xsize 90
                ysize 56
                style "ai_style_button"

    # Enter 提交（input 焦点内；8.5.3 无 input_enter_says 键名，实测报错）
    key "K_RETURN" action Function(ai_submit_ui, char)
    key "K_KP_ENTER" action Function(ai_submit_ui, char)

    # 先处理已完成布局的消息，再取新回复；新回复会在下次计时滚动。
    timer 0.2 repeat True action [Function(ai_scroll_latest, char), Function(ai_poll, char)]

    # 首次显示后聚焦输入框
    if _ab_first:
        timer 0.01 action [SetScreenVariable("_ab_first", False), Function(ai_try_focus)]

# ────────────────────────────────────────────────────────────────────────
# 样式与变换
# ────────────────────────────────────────────────────────────────────────
transform ab_spr_left:
    yalign 1.0
    xalign 0.0
    zoom 0.72

style ai_style_button is button:
    background Solid("#3A4A5A")
    hover_background Solid("#4A5A6A")
    padding (10, 10)
    size 22

style ai_style_button_text is button_text:
    color "#FFFFFF"
    size 22
    xalign 0.5
    yalign 0.5
