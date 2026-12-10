# ============================================================================
# systems/ai_brain/brain_select.rpy —— AI 角色选择屏（2026-09-18 新增）
# ----------------------------------------------------------------------------
# ★ 用途：搜证场景中点击立绘选人，替代 menu 列表
# ★ 使用：调用 ai_select_character label，然后检查 ai_selected_char
# ★ 布局：横向排列可点击立绘缩略图，点击后进入对话
# ★ 立绘路径：images/spr/{char_id}_01.png
# ============================================================================

init -1 python:
    # 当前场景可选角色列表（由调用方在 call 前设置）
    ai_available_chars = ["kisarazu"]

screen ai_character_select():
    tag menu
    zorder 500

    # 半透明遮罩
    add Solid("#101018CC")

    # 标题
    text "和谁谈谈？" at select_title_pos:
        color "#F0F0F0"
        size 28

    # 角色立绘区域（横向排列，居中）
    hbox:
        xalign 0.5
        ypos 260
        spacing 60
        for char_id in ai_available_chars:
            if char_id in AI_CHARACTERS:
                $ char_info = AI_CHARACTERS[char_id]
                $ display_name = char_info.get("display", char_id)
                $ who_color = ai_who_color(char_id)
                # 🔴 用 AI_CHARACTERS 的 image 声明名（如 "spr_kisarazu_01"）——
                #   ⛔ 勿拼文件路径 "images/spr/xxx.png"：实际立绘是 images/spr/spr_xxx.jpg
                #   （png 版在 images_spr_png.rpy 声明），拼路径必 FileNotFoundError。
                $ spr_name = char_info.get("spr", "")
                # 带边框的立绘按钮
                frame:
                    xsize 200
                    ysize 380
                    background Solid("#2A2A35DD")
                    hover_background Solid("#3A4A5ADD")
                    padding (8, 8)
                    vbox:
                        spacing 6
                        add spr_name:
                            xalign 0.5
                            zoom 0.17
                        text display_name:
                            xalign 0.5
                            color who_color
                            size 20
                        textbutton "谈话" action Return(char_id):
                            xalign 0.5
                            style "ai_style_button"

    # 退出按钮
    textbutton "取消，继续搜查" action Return(None):
        at select_cancel_pos
        style "ai_style_button"

transform select_title_pos:
    xalign 0.5
    ypos 80

transform select_cancel_pos:
    xalign 0.5
    ypos 880

# 全局变量
default ai_selected_char = None

# 供外部调用者设置的辅助函数
init python:
    def ai_set_available_chars(chars):
        """在 call ai_select_character 前调用，设置本场景可选角色。"""
        global ai_available_chars
        ai_available_chars = chars

label ai_select_character:
    $ ai_selected_char = None
    call screen ai_character_select
    $ ai_selected_char = _return
    return

# 保留旧存档跳转锚点。选人只交回角色，由原调用方统一打开对话。
label ai_enter_chat:
    # 旧存档可能仍在角色选择屏后跳到这里；保留旧版的对话续接语义。
    if ai_selected_char:
        call ai_chat(ai_selected_char)
    return

label ai_skip_chat:
    return


# ============================================================================
# label start_evidence_present —— 出示物证问询入口（轻井泽借鉴 #1/#2/#3 · 2026-10-10）
#   用法：窗内交互点 `call start_evidence_present("d3", ["yamabe", "hisae"])`
#   流程：① P2 二次追问（PERSON_REVISIT_LINES[scene][person]，门控满足逐条播现象层口供）
#        ② call screen evidence_present_screen（选人→选物证→命中反应表播口供/未命中静默）
#   ⛔ 纪律：① 口供只给现象层（谁在哪/谁做过什么），归因永不出口；
#            ② 未命中静默零提示（#9）；③ 零分母（A.5）。
# ============================================================================
label start_evidence_present(scene_id, persons):
    # ---- 清残留物证选中（与 start_investigation_phase 一致；防跨系统残留）----
    $ clear_evidence_selection()
    # 🔴 Bug#18 修正：skip/auto 下直接返回（防 menu 自动选"出示物证"→ call_screen 卡死）
    #   与 start_investigation_phase（flags.rpy:952）同款保护；skip 快进不应进交互屏。
    if renpy.is_skipping():
        return
    # ---- P2 二次追问（现象层口供；软保底=次日仍可达）----
    $ _persons = persons if isinstance(persons, list) else [persons]
    $ _rl_all = collect_person_revisits(scene_id, _persons)
    if _rl_all:
        $ _line_idx = 0
        while _line_idx < len(_rl_all):
            $ _l = _rl_all[_line_idx]
            "[_l]"
            $ _line_idx += 1
    # ---- 出示物证屏（选人→选物证→播反应/静默）----
    $ renpy.retain_after_load()
    call screen evidence_present_screen(scene_id, _persons)
    return
