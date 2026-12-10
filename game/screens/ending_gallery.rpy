# ============================================================================
# screens/ending_gallery.rpy —— 结局回看中心（DLC 第二功能 · M3）
# ----------------------------------------------------------------------------
# ★ 归属：docs/02_系统设计/DLC_多结局分支系统设计_20260921.md
#   数据源：systems/ending_profile.rpy（ending_achieved_list / ending_line_text /
#           ending_review_annotations）＋ data/ending_variants.rpy
# ★ 两张屏：
#     ending_gallery  —— 档案第 4 页签「结局」；列出已达成结局（E1→E7 保序）
#     ending_review   —— 点选后黑底重读终局文案 ＋ 该线追加的追问（只读）
# ★ 接入范式：与 cg_gallery / music_gallery / achievement_gallery 完全一致
#   （tag menu ＋ ShowMenu 切换 ＋ K_ESCAPE 返回）。参考 systems/gallery.rpy
#   的 cg_fullscreen（ShowMenu 打开的 tag-menu 子屏）。
# ★ 三条铁律（与设计文档 §二 对齐）：
#     1) 零分母 —— 全文件不出现「x/N」「未解锁」「锁定」；未达成层不占位。
#     2) E7 隐藏性 —— 未达成前不在列表出现（隐藏不靠 UI 技巧维持，靠数据源）。
#     3) 回看 ≠ 重玩 —— 不提供〔返回选择点〕，只有〔合上手帐〕。
# ★ 写作纪律（Ren'Py 8.5.3 screen 语法实测坑，全部规避）：
#     · text / background 内禁用三元 if/else → 一律预计算为 `$ _var`
#     · text 内 ASCII 左方括号＝插值符 → 全部文案避用
#     · yalign 与 yanchor 禁同块（整局无法启动）→ 只用 yalign 或 ypos＋yanchor
#     · 位置值必须 int（xpos / ypos / xpadding / spacing 等）
#     · button 内不用 if/elif 赋 background；跳转只用 ShowMenu，不用 Jump/Call
# ============================================================================


## ---- 档案第 4 页签：结局回看中心 ----
screen ending_gallery():
    tag menu
    modal True

    add Solid("#0a0806")

    ## 顶部栏（与 cg_gallery / music_gallery / achievement_gallery 一致）
    hbox:
        xpos 100
        ypos 20
        xsize 1780
        spacing 12

        textbutton "CG 鉴赏":
            style "gallery_tab"
            selected False
            action ShowMenu("cg_gallery")

        textbutton "音乐鉴赏":
            style "gallery_tab"
            selected False
            action ShowMenu("music_gallery")

        textbutton "成就":
            style "gallery_tab"
            selected False
            action ShowMenu("achievement_gallery")

        textbutton "结局":
            style "gallery_tab"
            selected True
            action ShowMenu("ending_gallery")

        # 🆕 2026-10-09 档案第 5 页签「解答」——24 条无卡证明（L 系 4＋H 系 20）
        textbutton "解答":
            style "gallery_tab"
            selected False
            action ShowMenu("solution_gallery")

        null xfill True

        text "有翼之暗 · 档案":
            size 18
            color "#8a8075"

        textbutton "× 关闭":
            style "gallery_close"
            action Function(music_back_to_menu)

    ## Esc 返回主菜单（与其余三页签同口径；恢复 bgm_op）
    add renpy.Keymap(K_ESCAPE=Function(music_back_to_menu))

    ## ---- 列表数据（只读；未达成层不出现，E7 未达成前不出现在列表）----
    $ _endings = ending_achieved_list()

    ## 结局列表和二周目索引用同一滚动区；已达成条目增多时不会覆盖索引。
    viewport:
        xpos 100
        ypos 120
        xsize 1720
        ysize 890
        scrollbars "vertical"
        mousewheel True
        draggable True

        vbox:
            xfill True
            spacing 26

            if not _endings:
                text "——":
                    size 30
                    color "#4a4239"
                    xalign 0.5
            else:
                vbox:
                    spacing 16

                    text "你抵达过的结局":
                        size 22
                        color "#b8924a"

                    for _lv, _title, _body, _wk in _endings:
                        $ _lbl = "〔E{}〕　{}".format(_lv, _title)
                        $ _lbl = _lbl + "　　第{}周目".format(_wk) if _wk is not None else _lbl

                        textbutton _lbl:
                            text_size 26
                            text_color "#d8cbb8"
                            xalign 0.0
                            xfill True
                            action ShowMenu("ending_review", layer=_lv)

            ## 二周目解答索引：只显示已体验的条目，未体验不占位。
            if getattr(persistent, "week_ever_reached", 1) >= 2:
                $ _l5_index = l5_collection_index()
                if _l5_index:
                    vbox:
                        spacing 8
                        text "走过的路":
                            size 20
                            color "#8d7a5a"
                        for _iname, _idone in _l5_index:
                            text "·　{}".format(_iname):
                                size 20
                                color "#d8cbb8"



## ---- 结局重读（只读；回看 ≠ 重玩）----
screen ending_review(layer=0):
    tag menu
    modal True
    zorder 50

    ## 全部显示串预计算（screen 语法内禁用三元 if/else）
    $ _lv = int(layer)
    $ _head = "〔E{}〕 {}".format(_lv, ENDING_TITLES.get(_lv, ""))
    $ _body = ending_line_text(_lv)
    $ _annos = ending_review_annotations(_lv)

    add Solid("#050403")

    ## 长篇追问和跨周目记录只在阅读区滚动，返回入口保持可见。
    viewport:
        xpos 200
        ypos 85
        xsize 1520
        ysize 825
        scrollbars "vertical"
        mousewheel True
        draggable True

        vbox:
            xfill True
            spacing 44

            text _head:
                size 30
                color "#b8924a"

            text _body:
                size 26
                color "#d8cbb8"
                line_spacing 8

            ## 该线收束时追加的追问（trust 流为空＝不显示此块）
            if _annos:
                vbox:
                    spacing 14
                    for _t in _annos:
                        text _t:
                            size 22
                            color "#8d7a5a"
                            italic True

            ## 本结局曾收束过的变体（跨周目累积 · 只列已触发 · 零分母 · 2026-10 E 轮）
            ##   数据源 ending_variant_seen_list（persistent 记录层）；
            ##   从未触发的变体不出现在此（无占位、无 N/11、无「未解锁」）。
            $ _vseen = ending_variant_seen_list(_lv)
            if _vseen:
                vbox:
                    spacing 10
                    text "这一结局，曾这样收束：":
                        size 18
                        color "#6a6258"
                    for _vn, _vw in _vseen:
                        $ _vrow = "·　{}　　第{}周目".format(_vn, _vw)
                        text _vrow:
                            size 20
                            color "#8d7a5a"

            ## 分支结案版本：这一层你**走的是哪一版**（跨周目累积 · 只列已留痕 · 零分母）
            ##   🔴 2026-10-11 补**读取侧**（判据 35dw：写了 ≠ 读得到）——
            ##   数据源 `ending_branch_marks`（systems/ending_profile.rpy），读 persistent 的
            ##   `l3_variants` / `l4_variants`（此前全库零消费者/仅读档屏单字标记）。
            ##   ⛔ 与上面「曾这样收束」分轨：那一段＝画像类变体（接纳/追问），本段＝分支身份。
            $ _bmarks = ending_branch_marks(_lv)
            if _bmarks:
                vbox:
                    spacing 10
                    text "你交出的，是这一版：":
                        size 18
                        color "#6a6258"
                    for _bm in _bmarks:
                        $ _brow = "·　{}".format(_bm)
                        text _brow:
                            size 20
                            color "#8d7a5a"

    textbutton "（合上手帐）":
        xpos 200
        ypos 956
        text_size 20
        text_color "#8a8075"
        action ShowMenu("ending_gallery")

    ## Esc 直接回列表
    add renpy.Keymap(K_ESCAPE=ShowMenu("ending_gallery"))
