# ============================================================================
# systems/apx_parallel.rpy —— AP 案「并列读法」视图（2026-10-25）
# ----------------------------------------------------------------------------
# 由来：主人「按你建议」——AP 案（绢代之棺）已有 6 张「🔵 创作性解答（不可证伪）」
#   X 卡（AP-X1~X6），但混在 332 张卡池里，玩家看不出"这是一组并列读法"。
#   本屏只做**呈现**：把它们并排摊开，⛔ 不判定、⛔ 不排序、⛔ 不标哪个更对。
#
# 🔴 三条纪律（写入实现，防以后走偏）：
#   ① C6 丙型永不裁定 —— 这些读法**不可证伪**，系统⛔ 永不给裁决。
#      故本屏**没有"正确"标记、没有提交、没有对错反馈**。
#   ② C3 零分母 —— ⛔ 不显示"共 N 条""已读 M 条"。玩家能看见的，
#      就是他已具备条件的那几张（沿用 hs_visible 的 drive 门槛）。
#   ③ C4 四不 —— ⛔ 不出现"范式/创作性解答/不可证伪"等开发术语。
#      玩家看到的只有：这是个还没定论的谜团，有几种说法都说得通。
#
# ⚠️ 与 hypothesis_panel 的关系：**独立屏**，⛔ 不改动既有假设面板。
#   入口由调用方决定（建议挂手帐 AP 案相关处），本文件不擅自接线。
# ============================================================================
init offset = -3

init python:
    APX_CASE = "AP"
    APX_FAMILY = "X"

    # ---- 分档（2026-10-26）：忌火起草「少而深」的应用 ----
    # ⛔ 判据是"能不能回答 谁/为什么/怎么"，⛔ 不是标题长短、⛔ 不是优劣排序。
    # ⛔ 分档结果**不显示**给玩家看数量；只用于决定陈列方式（整段 / 补块）。
    APX_FULL_READINGS = ("AP-X1", "AP-X4", "AP-X6")

    def apx_is_full(sid):
        return str(sid) in APX_FULL_READINGS

    def apx_cards():
        """返回当前**可呈现**的 X 族卡（已过 hs_visible 的 drive/层门/⛔ 过滤）。

        ⛔ 不做数量统计、不排序（保持卡库定义顺序＝原始谱序）。
        """
        _out = []
        for _sid, _cd in SOLUTION_CARDS.items():
            if _cd.get("case") != APX_CASE:
                continue
            if str(_cd.get("fam", "")) != APX_FAMILY:
                continue
            try:
                if not hs_visible(_sid):
                    continue
            except Exception:
                continue
            _out.append((_sid, _cd))
        return _out

    def apx_cards_grouped():
        """按"整段说法 / 只补一块"分组返回，保持卡库定义顺序。

        ⛔ 不返回任何计数、⛔ 不排序（顺序＝原始谱序）。
        """
        _full, _part = [], []
        for _sid, _cd in apx_cards():
            (_full if apx_is_full(_sid) else _part).append((_sid, _cd))
        return _full, _part

    def apx_has_any():
        return len(apx_cards()) > 0


screen apx_parallel_screen():
    """并列读法：同一个谜团的几种说法，并排陈列，无判定。"""
    tag apx_parallel
    modal True
    zorder 250

    default _apx_sel = None

    key "K_ESCAPE" action Hide("apx_parallel_screen")

    $ _apx = apx_cards()

    add Solid("#0a0806ee")

    frame:
        xalign 0.5
        yalign 0.5
        xsize 1180
        ysize 860        # 2026-10-26：分两组后内容变长，760 会裁掉下组末条 → 860
        background Solid("#15120e")
        padding (34, 26, 34, 26)

        vbox:
            spacing 14

            # ---- 标题（⛔ 无数量、无进度）----
            text "—— 那口棺，到现在也没定论 ——":
                size 26
                color "#cdbfa0"

            text "同一个地方，几种说法都说得通。哪一种都不是定论。":
                size 16
                color "#8a8075"

            null ysize 6

            if not _apx:
                # 一条都还没到时机：⛔ 不说"0 条""还差几条"
                text "（关于那口棺，你还没有想到什么。）":
                    size 17
                    color "#4a4438"
            else:
                hbox:
                    spacing 18

                    # ===== 左：并列列表（等宽并排，不用竖排列表＝刻意不做"清单感"）=====
                    # 🔴 2026-10-25 正解（曾 470/500 都裁掉末条＝内容丢失）：
                    #    ⛔ 不用固定 ysize（那是"估高度"，估小就丢内容）；
                    #    ✅ 用 ymaximum 表达"最多长这么高"，内容不足时**自然收缩**、超出才滚动。
                    viewport:
                        xsize 430
                        ymaximum 640     # 同上：分组后需更高；⛔ 仍用 ymaximum（内容少时自然收缩）
                        scrollbars "vertical"
                        mousewheel True
                        vbox:
                            spacing 12
                            $ _g_full, _g_part = apx_cards_grouped()

                            # ---- 甲组：说成了一整段的 ----
                            # ⛔ 「说成一整段」是描述它**能回答多少**，不是评价它更对（C6）
                            if _g_full:
                                hbox:
                                    spacing 8
                                    add Solid("#8a7a5a", xysize=(18, 1)) yalign 0.5
                                    text "说成了一整段":
                                        size 13
                                        color "#9a8a70"
                                for _sid, _cd in _g_full:
                                    $ _sel = (_apx_sel == _sid)
                                    button:
                                        xfill True
                                        background Solid("#2a2520" if not _sel else "#3a3528")
                                        hover_background Solid("#332e26")
                                        padding (14, 10)
                                        action SetScreenVariable("_apx_sel", _sid)
                                        vbox:
                                            spacing 4
                                            text hs_escape(_cd.get("title", _sid)):
                                                size 18
                                                color "#e8e0d0"
                                            # ⛔ 不显示 nature（开发术语）
                                            text "—— 一种说法":
                                                size 14
                                                color "#8a8075"

                            # ---- 乙组：只补了一块的 ----
                            # ⛔ 「只补了一块」同样不是贬低——它本就不打算自成一段
                            if _g_part:
                                null ysize 6
                                hbox:
                                    spacing 8
                                    add Solid("#4a453c", xysize=(18, 1)) yalign 0.5
                                    text "只补上了一块":
                                        size 13
                                        color "#6a6258"
                                for _sid, _cd in _g_part:
                                    $ _sel = (_apx_sel == _sid)
                                    button:
                                        xfill True
                                        background Solid("#221e19" if not _sel else "#3a3528")
                                        hover_background Solid("#2c2721")
                                        padding (14, 10)
                                        action SetScreenVariable("_apx_sel", _sid)
                                        vbox:
                                            spacing 4
                                            text hs_escape(_cd.get("title", _sid)):
                                                size 17
                                                color "#ddd6c8"
                                            text "—— 补一块":
                                                size 13
                                                color "#7a7060"

                    # ===== 右：详情（只有正文，⛔ 无"提交/采纳/正确"按钮）=====
                    frame:
                        xsize 640
                        ymaximum 640          # 与左栏对齐；空态时自然收缩，不撑满空洞
                        background Solid("#1c1814")
                        padding (20, 16, 20, 16)

                        if _apx_sel is None:
                            vbox:
                                spacing 10
                                text "（左边挑一种说法看看。）":
                                    size 18
                                    color "#8a8075"
                                text "这些说法彼此之间，谁也不能把谁驳倒。":
                                    size 15
                                    color "#6a6258"
                        else:
                            $ _card = SOLUTION_CARDS.get(_apx_sel, {})
                            vbox:
                                spacing 10
                                text hs_escape(_card.get("title", "")):
                                    size 21
                                    color "#cdbfa0"
                                null ysize 4
                                viewport:
                                    xsize 620
                                    ymaximum 540
                                    scrollbars "vertical"
                                    mousewheel True
                                    vbox:
                                        spacing 8
                                        text hs_escape(_card.get("summary", "")):
                                            size 17
                                            color "#d8d0c0"

                                # ⛔ C6：明写"不是定论"，但**不给裁决**
                                text "（这只是其中一种说法。它和另外几种一样，都没法被证实，也没法被推翻。）":
                                    size 14
                                    color "#7a7060"

            null ysize 4
            textbutton "合上":
                action Hide("apx_parallel_screen")
                text_size 16
                text_color "#8a8075"
                xalign 1.0
