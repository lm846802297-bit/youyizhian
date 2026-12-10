# -*- coding: utf-8 -*-
# ============================================================================
# screens/manuscript_rewrite.rpy —— 「表态被推翻」演出（弟切草借鉴 · 文字层）
# ----------------------------------------------------------------------------
# 用途：终局「表态被推翻」时，让玩家眼前的一句话被压灰、
#       换成新的表态落下（如 E5「我认同」→「我不接受」）。
#       2026-10-10 子项B：回档=改稿母题作废 → 手稿划改皮改为「决议推翻」皮。
#
# 形态（纯程序、零新素材）：
#   近黑底 + 中央一张暖纸；旧表态以淡色淡入 → 一道红线划过去 →
#   旧表态压灰 → 新表态在下方淡入（被推翻 / 新表态并置，不覆盖——
#   旧表态不删，只被否掉，新表态落在下一行）。
#
# 用法（剧本在「推翻」节点 call；old/new 文案由编剧定，不凭空改正文）：
#   call open_manuscript_rewrite(
#       old="「……我认同。」",
#       new="「……我不接受。」", title="上一票")
#
# 纪律：
#   · 只做演出，不改任何 Flag / 物证 / H 原文；
#   · 不替玩家下结论，旧表态新表态都是「落定的话」，对错交给层门与批注；
#   · 玩家点击/按键才继续，不自动跳走（避免没看完）。
# ============================================================================

# ---- 时序（秒）：集中在一处，便于调音 ----
default _mr_t_old_in = 0.5      # 旧句淡入
default _mr_t_hold_old = 1.1    # 旧句停留
default _mr_t_strike = 0.35     # 红线划过
default _mr_t_new_in = 0.6      # 新句淡入

# 旧句：淡入 → 停留 → 被划后压灰（不消失，原文恒在）
transform manuscript_rewrite_old_line:
    alpha 0.0
    linear 0.5 alpha 1.0
    pause 1.1
    linear 0.3 alpha 0.40

# 红线：等旧句落定后从左扫到右
transform manuscript_rewrite_redline:
    xsize 0
    pause 1.6
    linear 0.35 xsize 860
    pause 0.2

# 新句：红线划完后再以新墨淡入
transform manuscript_rewrite_new_line:
    alpha 0.0
    pause 2.15
    linear 0.6 alpha 1.0

# 「继续」提示：新句出现后才淡入
transform manuscript_rewrite_hint:
    alpha 0.0
    pause 2.9
    linear 0.5 alpha 1.0


screen manuscript_rewrite(old, new, title="手稿"):
    modal True
    zorder 260

    # 近黑底（与 e6_receipt 收据屏同色系）
    add Solid("#0a0907", xysize=(config.screen_width, config.screen_height))

    key "dismiss" action Return()
    key "game_menu" action Return()

    # 中央一张暖手稿纸
    frame:
        xalign 0.5
        yalign 0.5
        xsize 1000
        ysize 380
        background "#e9e2cf"
        padding (70, 56)

        fixed:
            xfill True
            yfill True

            # 页眉小标
            text "[title] · 落定":
                xpos 0 ypos 0
                size 20
                color "#9a8f76"
                font serif_font("normal", preferences.text_size_scale)

            # 旧表态（淡色）
            text old:
                xpos 0 ypos 78
                xsize 860
                size 34
                line_leading 12
                color "#5d5648"
                font serif_font("normal", preferences.text_size_scale)
                at manuscript_rewrite_old_line

            # 红线（从左扫过；y 对齐旧表态首行中线附近）
            add Solid("#a8322d", xsize=860, ysize=5):
                xpos 0 ypos 100
                at manuscript_rewrite_redline

            # 新表态（在下方另起一行——推翻而非抹除）
            text new:
                xpos 0 ypos 196
                xsize 860
                size 34
                line_leading 12
                color "#1c1a16"
                font serif_font("normal", preferences.text_size_scale)
                at manuscript_rewrite_new_line

            # 点击继续
            textbutton "（点击，继续）":
                xalign 0.5
                ypos 252
                text_size 20
                text_color "#7a6f56"
                text_hover_color "#3a352a"
                at manuscript_rewrite_hint
                action Return()


# ---- 剧本唯一入口：call open_manuscript_rewrite(old=..., new=...) ----
label open_manuscript_rewrite(old="", new="", title="手稿"):
    call screen manuscript_rewrite(old, new, title)
    return
