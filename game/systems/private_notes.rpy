# -*- coding: utf-8 -*-
# ============================================================================
# systems/private_notes.rpy —— 私人手札（玩家自由起草假说·纯记录零判定）
# ----------------------------------------------------------------------------
# 为什么有它：玩家是独立个体，可以不赞同侦探（圣经玩家位）。但系统不评判
#   玩家写得对不对、不卡层门、不影响结局——它只把你自己写过的猜想存下来，
#   E6 收据时摊给你看："你当初是这么想的。"
# 铁律：记录永不参与层门判定（H.5）；零评价；空文本不写。
# 形态：一个可滚动手札屏——上半写新猜想，下半回看自己写过的全部。
# ============================================================================
init offset = -3

default persistent.private_notes = []
default private_note_draft = ""

init python:
    def add_private_note(text):
        """存一句玩家私人猜想。记当时层与周目，不评判对错。"""
        if not text or not text.strip():
            return
        try:
            wk = getattr(store, "week_count", 1)
        except Exception:
            wk = 1
        layer = int(getattr(store, "truth_layer", 1.0))
        persistent.private_notes.append((text.strip(), layer, wk))

    def save_private_note_draft():
        add_private_note(store.private_note_draft)
        store.private_note_draft = ""

    def private_notes_count():
        return len(persistent.private_notes or [])

    def remove_private_note(idx):
        """玩家删掉自己写错/想撕的那一条。纯记录整理，不影响判定。"""
        try:
            del persistent.private_notes[idx]
        except Exception:
            pass


# ============================================================================
# Screen：私人手札（写新 + 回看）
# ============================================================================
screen private_notebook_screen():
    modal True
    zorder 250
    tag private_notebook
    add Solid("#050303", xysize=(config.screen_width, config.screen_height))

    # ESC 关闭（Show 叠加模式用 Hide）
    key "K_ESCAPE" action Hide("private_notebook")

    on "show" action SetVariable("private_note_draft", "")

    frame:
        xalign 0.5
        yalign 0.5
        xsize 680
        ysize 680
        background "#0d0b08"
        padding (32, 24, 32, 24)

        vbox:
            spacing 12
            xalign 0.5

            hbox:
                xfill True
                xalign 0.5
                spacing 8
                text "私 人 手 札":
                    size 26
                    color "#f3e2bc"
                    bold True
                    xalign 0.5
                # × 关闭按钮（右上角）
                textbutton "×" action Hide("private_notebook"):
                    text_size 20
                    text_color "#8b7355"
                    background Solid("#00000000")
                    hover_background Solid("#2a1416")
                    padding (8, 4)
                    xalign 1.0

            text "（写下你自己的猜想。这里没有对错——只是你此刻的想法。）":
                size 11
                color "#6b5d48"
                xalign 0.5

            add Solid("#b8924a", xsize=580, ysize=1):
                xalign 0.5

            # 写新一条：输入框
            text "—— 新的猜想 ——":
                size 12
                color "#8b7355"
                xalign 0.0
            frame:
                xsize 580
                ysize 64
                background "#1a1610"
                padding (10, 6, 10, 6)
                input value VariableInputValue("private_note_draft") length 120

            hbox:
                xalign 0.5
                spacing 16
                textbutton "写下这条" action Function(save_private_note_draft):
                    text_size 14
                    text_color "#e8f0e8"
                    background "#2a5a4a"
                    hover_background "#3a6a5a"
                    padding (16, 6, 16, 6)
                textbutton "合上" action Hide("private_notebook"):
                    text_size 14
                    text_color "#e8dcc0"
                    background "#3a3530"
                    hover_background "#4a4540"
                    padding (16, 6, 16, 6)

            add Solid("#3a3530", xsize=580, ysize=1):
                xalign 0.5

            # 回看：自己写过的全部
            # 🔴 2026-10-10 修（零分母）：原写「—— 你写过的（[private_notes_count()] 条）——」
            #   ——「（N 条）」＝**总数表达**，命中《开发要求》§一·补2 b3.3 第②类。
            #   ⚠️ 甄别：它计的是**玩家自己的产出**（非系统进度/缺口），语义上**不构成剧透**；
            #      但既然字面命中判据、且玩家**不需要**知道条数（往下滚就能看全），
            #      故去计数 ⇒ 与 `systems/notebook.rpy:100-103` 的
            #      「零吸引：不提示、不高亮、无计数」纪律同调。
            text "—— 你写下的 ——":
                size 12
                color "#8b7355"
                xalign 0.0

            frame:
                xsize 580
                ysize 300
                background "#14110d"
                padding (12, 8, 12, 8)
                viewport:
                    mousewheel True
                    draggable True
                    yinitial 1.0  # 新写的在底部，滚到底
                    vbox:
                        spacing 8
                        if not (persistent.private_notes or []):
                            text "（还没写过。想到什么，就写在这里。）":
                                size 13
                                color "#555"
                                xalign 0.5
                        for idx, note in enumerate(persistent.private_notes or []):
                            hbox:
                                spacing 8
                                xfill True
                                text "[note[1]]层·[note[2]]周":
                                    size 11
                                    color "#6b5d48"
                                    xalign 0.0
                                    xsize 90
                                text "[note[0]!q]":
                                    size 14
                                    color "#d8c8a0"
                                    xalign 0.0
                                    xsize 360
                                    hover_color "#f0e0b0"
                                textbutton "撕":
                                    text_size 11
                                    text_color "#8b2635"
                                    hover_background "#2a1416"
                                    xalign 1.0
                                    action Function(remove_private_note, idx)


# 剧情 label（兜底）：直接命令行写一条
label open_private_note:
    centered "—— 私人手札 ——"
    pause 1.0
    $ _pn = renpy.input("你的猜想：", length=120)
    if _pn.strip():
        $ add_private_note(_pn.strip())
        "（记下来了。没人会评价它。）"
        pause 1.0
    return
