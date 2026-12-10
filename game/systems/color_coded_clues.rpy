# ============================================================================
# systems/color_coded_clues.rpy —— 分色线索 · 归类
# H/R/U/A 四色编码，一眼看出线索类型
# 🔴 2026-09-18：颜色不再硬编码，改读 systems/clue_colors.rpy 唯一源；
#   新增 A（自证 · 成就型 Flag，靛蓝 ◇）。
#   ⛔ 本屏是**图例演示屏**（只展示少数样例），不是完整线索库；
#     玩家的实际手帐在手帐「线索/推理钥匙/未解之物/自证」各页。
# ============================================================================
init offset = -3

# 图例使用中性例句，不展示未获得的案情。
define COLORED_CLUES = [
    {"text": "桌上放着一盏灯。", "type": "H"},
    {"text": "灯亮过，说明有人来过。", "type": "R"},
    {"text": "是谁点亮了灯？", "type": "U"},
    {"text": "两次目击相隔一刻钟。", "type": "A"},
]

## 图例顺序 = 唯一源的声明顺序（systems/clue_colors.rpy）
define COLORED_CLUE_CATS = ["H", "R", "U", "A"]

screen color_coded_clues_screen():
    modal True
    zorder 100
    key "game_menu" action Hide("color_coded_clues_screen")
    add Solid("#1a1a1a")

    text "—— 线索的四种颜色 ——":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 250 ysize 1
    text "红=你亲眼看到的现象 / 金=你想出来的读法 / 绿=还想不通的谜 / 蓝=你自己算出来的":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 颜色图例（色弱模式开启时并排显示符号）
    hbox:
        xalign 0.5 yalign 0.16 spacing 28
        for _cat in COLORED_CLUE_CATS:
            text cb_label(clue_cat_cbkey(_cat), clue_cat_desc(_cat)):
                size 16 color clue_cat_color(_cat)

    # 线索列表
    frame:
        xalign 0.5 yalign 0.25 xsize 900 ysize 580 background "#2a2520" padding (25, 25, 25, 25)
        vbox spacing 10:
            for clue in COLORED_CLUES:
                frame:
                    xfill True background "#3a3530" padding (12, 12, 12, 12)
                    hbox spacing 15:
                        # 颜色标签（色弱模式叠加符号）
                        # 🔧 2026-09-18 修：初版误用反斜杠续行拼 text 参数，
                        #   Ren'Py screen 语言不支持 → 渲染期抛异常（prepare_screen）。
                        #   改为先入 $ 变量（screen lexer 截断教训，同 notebook_3d 既有写法）。
                        $ _badge = cb_sym(clue_cat_cbkey(clue["type"])) + clue["type"]
                        frame:
                            background clue_cat_color(clue["type"]) padding (5, 5, 5, 5)
                            text _badge:
                                size 14 color "#1a1a1a" bold True
                        # 线索内容
                        text clue["text"]:
                            size 15 color "#f3e2bc"

    textbutton "关闭":
        action Hide("color_coded_clues_screen") xalign 0.5 yalign 0.94 text_color "#888" text_size 14
