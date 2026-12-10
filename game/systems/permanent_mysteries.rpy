# ============================================================================
# systems/permanent_mysteries.rpy —— 永远的问号（U系列永久未解之谜）
# Remember11 + Pentiment：故意留 8 条全结局后仍 "？？？"
# ★ 2026-10-02：屏改读 data/permanent_mysteries.rpy 的 U_PERMANENT_MYSTERIES
#   （圣经真实悬案，每条 id/question/note），删除本文件旧 generic 第二份数据，
#   避免"第二套编号"。去 emoji。
# ============================================================================
init offset = -3

screen permanent_mysteries_screen():
    modal True
    zorder 200
    add Solid("#0a0a0a", xysize=(config.screen_width, config.screen_height))

    text "—— 永远的问号 · 全结局后仍未闭合 ——":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    text "有些谜题，就是用来没有答案的。这一格，叙述者也填不上。":
        xalign 0.5 yalign 0.11 size 14 color "#888"

    frame:
        xalign 0.5 yalign 0.18 xsize 900 ysize 620 background "#15120e" padding (26, 26, 26, 26)
        viewport:
            mousewheel True
            draggable True
            yinitial 0.0
            vbox spacing 16:
                for m in U_PERMANENT_MYSTERIES:
                    frame:
                        xfill True background "#1c1814" padding (14, 10, 14, 10)
                        has vbox
                        text "[m['id']]　[m['question']]":
                            size 16 color "#cdbfa0" bold True
                        text "[m['note']]":
                            size 12 color "#888"

    textbutton "关闭":
        action Return() xalign 0.5 yalign 0.93 text_color "#888" text_size 14
