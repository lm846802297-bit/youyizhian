# -*- coding: utf-8 -*-
# ============================================================================
# screens/quant_panel.rpy —— 定量反证 · 填数面板（M-2 / P0-B）
# ----------------------------------------------------------------------------
# 来源：《那种可能性早已料及》借鉴分析 §四 M-2 ＋ §六 P0-B
# 引擎：systems/quant_rebuttal.rpy（quant_check / quant_attempt）
# 数据：data/quant_constraints.rpy（QUANT_CONSTRAINTS）
# 入口：screens/hypothesis_ui.rpy「假设」页 · 定量反证区块（Show("quant_panel")）
#
# ★ 交互：左列选一条**已登记的量** → 右列看题面 → 填一个数 → 提交
#         → 只得到三态之一（说得通／对不上／还不够）。
#
# ⛔ 铁律（与引擎同源）
#   · 只回三态，⛔ 不解释、不指错、不给答案（§0.5 静默纪律）
#   · ⛔ 不显示总数（A.5 神秘感守则）——不报"共 N 条"
#   · ⛔ 不写任何 Flag／层门／hs_results；提交只往 qr_attempts_log 追加
#   · zorder 260 —— 高于 hypothesis_panel(250)，低于 toast 层(300)
#   · overlay 语义：关闭走 Hide()，⛔ 绝不 Return()
# ============================================================================

# ---- 面板会话状态（仅本屏使用；命名 qr_ 前缀，全库无占用）----
default qr_sel = ""
default qr_input = ""
default qr_reply = ""


screen quant_panel():
    default _qr_show_source = False
    modal True
    zorder 260
    key "K_ESCAPE" action Hide("quant_panel")

    frame:
        xalign 0.5
        yalign 0.5
        xsize 1140
        ysize 640
        background Solid("#12100e")
        padding (20, 16)

        vbox:
            spacing 10

            text "定量反证 · 自己填一个数":
                size 21
                color "#c8b98a"

            text "只对着已登记的量作答。系统只回一句，不解释。":
                size 13
                color "#8a8075"

            hbox:
                spacing 14

                # ---- 左列：已登记的量（只列已登记；⛔ 不报总数）----
                vbox:
                    xsize 560
                    spacing 3
                    for _cid in quant_sorted_cids():
                        $ _qc = quant_get(_cid)
                        textbutton "{}".format(_qc.get("label", _cid)):
                            action Function(qr_open, _cid)
                            text_size 15

                # ---- 右列：题面 + 填数 + 提交 + 回执 ----
                vbox:
                    xsize 520
                    spacing 8
                    if quant_question_available(store.qr_sel):
                        $ _qsel = quant_get(store.qr_sel)
                        $ _qsource = quant_source_entry(store.qr_sel)
                        text "{}".format(_qsel.get("prompt", "")):
                            size 16
                            color "#d8cfc0"
                            xmaximum 510
                        hbox:
                            spacing 6
                            input value VariableInputValue("qr_input") length 10
                            text "{}".format(_qsel.get("unit", "")):
                                size 14
                                color "#8a8075"
                        if _qsource.get("text"):
                            textbutton ("收起物证" if _qr_show_source else "翻看物证"):
                                action SetScreenVariable("_qr_show_source", not _qr_show_source)
                            if _qr_show_source:
                                viewport:
                                    xsize 510
                                    ymaximum 170
                                    mousewheel True
                                    draggable True
                                    vbox:
                                        text hs_escape(_qsource.get("title", "")) size 16
                                        text hs_escape(_qsource["text"]) size 15
                        if quant_solved(store.qr_sel):
                            text "（这一条你已经算对了。）":
                                size 14
                                color "#6a8542"
                        textbutton "提交":
                            action Function(qr_submit)
                        if store.qr_reply:
                            text quant_reply_text(store.qr_reply):
                                size 19
                                color quant_reply_color(store.qr_reply)
                    else:
                        text "（先在左边选一条。）":
                            size 15
                            color "#8a8075"

            textbutton "关闭":
                action Hide("quant_panel")
