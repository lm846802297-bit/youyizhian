# ============================================================================
# systems/nohu_title_card.rpy —— 《鸦》DLC（野户村篇）入场标题
# ----------------------------------------------------------------------------
# 挂点：`script/nohu_ending_main.rpy` 的 `nohu_main` 开头（玩家在小屋推门 /
#       离开苍鸦城之后，正文第一拍「门后」之前）。
# 形态：全黑 → 单字「鸦」缓慢浮现（衬线体：透明度＋微缩放＋上浮）→
#       「野户村篇」淡入 → 整体淡出，交回 `nohu_ch00_prologue` 的门后场景。
#
# 纪律（逐条对过《鸦DLC_开发要求》与十七宪法）：
#   · ⛔ 不写计数／进度／缺口（C3 零分母）——只有一个字与一个篇名。
#   · ⛔ 不点角色、手法、结局（C1 不剧透）；篇名「野户村」是玩家推门后立刻
#     就会看到的地名，不构成提前泄露。
#   · ⛔ 无开发者术语（C4）；⛔ 无情绪结论，只给字形。
#   · 鸦鸣只作氛围（C8：鸦鸣 ⛔ 不得当作「这里有线索」的提示音）。
#   · 可跳过：`pause` 本身可被点击打断；skip 模式自动加速，不拦玩家。
#   · 纯新增、零存档键、零 state 副作用 —— 不进 persistent、不改任何 nohu_* 键。
# ============================================================================

# 「鸦」浮现：从下方 12px、1.06 倍淡入到原位
transform nohu_card_glyph_in:
    xalign 0.5
    yalign 0.42
    alpha 0.0
    zoom 1.06
    yoffset 12
    ease 2.8 alpha 1.0 zoom 1.0 yoffset 0

# 「野户村篇」淡入（比字晚一步，留出呼吸）
transform nohu_card_sub_in:
    xalign 0.5
    yalign 0.60
    alpha 0.0
    ease 1.5 alpha 1.0


label nohu_title_card:

    scene black
    pause 0.9

    ## 单字浮现（衬线体＝全书标题同款字体，⛔ 不引新字体）
    show expression Text("鸦", font=gui.choice_button_text_font, size=210, color="#e7dcc6") as nohu_card_glyph at nohu_card_glyph_in
    $ play_sfx("crow_cry")
    pause 3.4

    show expression Text("野户村篇", font=gui.choice_button_text_font, size=34, color="#b9ac93", kerning=14) as nohu_card_sub at nohu_card_sub_in
    pause 2.8

    hide nohu_card_sub with Dissolve(1.2)
    hide nohu_card_glyph with Dissolve(1.6)
    pause 0.5

    return
