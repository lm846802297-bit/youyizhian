# ============================================================================
# systems/nohu_title_card.rpy —— 《鸦》DLC（野户村篇）入场标题
# ----------------------------------------------------------------------------
# 挂点：`script/nohu_ending_main.rpy` 的 `nohu_main` 开头（玩家在小屋推门 /
#       离开苍鸦城之后，正文第一拍「门后」之前）。
# 形态：全黑（叠一张 4K 纸纹／墨晕底）→ 单字「鸦」缓慢浮现（衬线体：透明度
#       ＋微缩放＋上浮）→ 长停 → 淡淡退去，交回 `nohu_ch00_prologue` 的门后场景。
#       2026-12-10：⛔ 去掉了原来那行「野户村篇」副题——点明地名会把黑场里的
#       不确定感说破，恐怖氛围当场漏气。只剩一个字。
# 二次进入：`persistent.nohu_card_seen` 已置位时只播 1.5 秒短卡（不做浮现、
#       不响鸦鸣），⛔ 不重复整卡。
#
# 纪律（逐条对过《鸦DLC_开发要求》与十七宪法）：
#   · ⛔ 不写计数／进度／缺口（C3 零分母）——只有一个字。
#   · ⛔ 不点角色、手法、结局（C1 不剧透）；⛔ 连地名也不点（2026-12-10 主人
#     裁定：出现「野户村篇」会破恐怖氛围）。
#   · ⛔ 无开发者术语（C4）；⛔ 无情绪结论，只给字形。
#   · 鸦鸣只作氛围（C8：鸦鸣 ⛔ 不得当作「这里有线索」的提示音）。
#   · 可跳过：`pause` 本身可被点击打断；skip 模式自动加速，不拦玩家。
#   · `persistent.nohu_card_seen` 只存「这张卡放过一次」的布尔，⛔ 不记次数、
#     不参与任何剧情/推理判定、不进存档键；纯演出记忆，删档不影响本体。
# ============================================================================

default persistent.nohu_card_seen = False

## 4K 纸纹／墨晕底（程序生成，3840x2160 RGB 约 2MB；生成器 tools/gen_nohu_card_paper.py）
## ⚠️ 舞台基准 1920x1080（gui.init）——Ren'Py ⛔ 不自动缩图，缩放放在
##    `nohu_card_paper_in` / `_quick_in` 的 zoom 0.5 上（⛔ 不在 image 语句里套
##    Transform：本机实测会让 `renpy lint` 直接 0xC0000005 崩溃）。
image nohu_card_paper = "images/ui/nohu_card_paper.png"

# 整卡：纸纹先起，比字早一步
transform nohu_card_paper_in:
    zoom 0.5
    alpha 0.0
    ease 1.2 alpha 1.0

# 短卡：纸纹快起
transform nohu_card_paper_quick_in:
    zoom 0.5
    alpha 0.0
    ease 0.35 alpha 1.0

# 「鸦」浮现：从下方 12px、1.06 倍淡入到原位
transform nohu_card_glyph_in:
    xalign 0.5
    yalign 0.42
    alpha 0.0
    zoom 1.06
    yoffset 12
    ease 2.8 alpha 1.0 zoom 1.0 yoffset 0

# 短卡落位：不做浮现
transform nohu_card_glyph_still:
    xalign 0.5
    yalign 0.42
    alpha 1.0


label nohu_title_card:

    ## 整卡期间压掉底栏与对话框（同 script/epilogue.rpy first_week_l4_outro 的做法）：
    ## 一行「回退／自动／…／标题」压在纯黑底部，恐怖感当场泄掉。
    $ _nohu_card_qm_prev = quick_menu
    $ quick_menu = False
    window hide

    if persistent.nohu_card_seen:
        call nohu_title_card_quick
    else:
        $ persistent.nohu_card_seen = True
        call nohu_title_card_full

    ## 还原：底栏按进入前的状态恢复；window auto 让紧随的 prologue 旁白重新出框。
    $ quick_menu = _nohu_card_qm_prev
    window auto
    return


label nohu_title_card_full:

    scene black
    show nohu_card_paper at nohu_card_paper_in
    pause 0.9

    ## 单字浮现（衬线体＝全书标题同款字体，⛔ 不引新字体）
    show expression Text("鸦", font=gui.choice_button_text_font, size=210, color="#e7dcc6") as nohu_card_glyph at nohu_card_glyph_in
    $ play_sfx("crow_cry")
    pause 3.6

    ## 长停之后只留退场，⛔ 不加任何说明性文字
    hide nohu_card_glyph with Dissolve(2.0)
    hide nohu_card_paper with Dissolve(1.2)
    pause 0.5

    return


label nohu_title_card_quick:
    ## 二次进入：约 1.5 秒收束（字直接落位，不响鸦鸣）
    scene black
    show nohu_card_paper at nohu_card_paper_quick_in
    show expression Text("鸦", font=gui.choice_button_text_font, size=210, color="#e7dcc6") as nohu_card_glyph at nohu_card_glyph_still
    pause 1.05

    hide nohu_card_glyph
    hide nohu_card_paper with Dissolve(0.45)

    return
