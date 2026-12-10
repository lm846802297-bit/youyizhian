# ============================================================================
# screens/notebook_evidence_view_d.rpy —— 手帐时间轴页 · 视图 D「线索清单」组件
#                                    （#5 两视图 · E-4 · 2026-11-03 A1+B1）
# ----------------------------------------------------------------------------
# ★ 规格（主人裁定 E-4）：**只排已掌握、彻底无序号**。
#   · 数据源＝notebook_mastered_clues()（notebook.rpy），只列 store.clue_order
#     内已掌握者——未掌握的线索连占位都不画（零分母，不说出缺口）。
#   · ⛔ 彻底无序号：既不显示 cid（H01/R08…），也不显示 1.2.3. 序号，
#     也不显示总数——玩家无法从中数出"全案有多少线索"。
#   · ⛔ 零分母（约束 #3）：页头不带任何计数；不写"共 N 条"。
#   · ⛔ 现象层（约束 #5）：只列 title + text（中性描述），不给归因、不给评价。
# ★ UI 惯例（逐字对齐 notebook_timeline_view_b.rpy）：
#   · 纯展示组件，⛔ 不自带滚动（滚动容器由调用方承载）。
#   · 所有 background 用 Solid(...)，⛔ 裸颜色字符串给 button/textbutton。
#   · 朱红细描边＝双层 frame 叠 1px（⛔ frame 不支持 border/border_color）。
#   · ⛔ padding 必须元组（单值 int 在 layout.py:1357 崩）。
#   · 本组件不设 modal（被 use 调用，modal 只属最外层 screen）。
#   · 不用 █/░（旧字体缺字形）；中点 ・ / 实心 ■ 沿用既有惯例。
# ★ 编码纪律：LF 无 BOM（与 data/*.rpy 家规一致）。
# ============================================================================

screen notebook_evidence_view_d():
    tag notebook_timeline_d

    # ── 取数（纯读取，⛔ 无 store 写入）──────────────────────────────
    # 用 default：screen 构建时求值一次，避免每次 redraw 重复求值。
    default _rows = notebook_mastered_clues()

    vbox:
        spacing 8

        # ── 页头：只写视图名，⛔ 不带任何计数 ─────────────────────────
        hbox:
            spacing 10
            xalign 0.0
            text "·　已记下的线索" size 15 color "#8f7a55"

        null height 6

        # ── 已掌握线索列表（按披露序；彻底无序号）─────────────────────
        if _rows:
            for _ev in _rows:
                $ _title = _ev.get("title", "")
                $ _text = _ev.get("text", "")
                $ _cat = _ev.get("cat", "")
                frame:
                    padding (10, 6)
                    background Solid("#1c1410")
                    vbox:
                        spacing 2
                        text _title size 18 color "#f3e7cf"
                        if _text:
                            text _text size 14 color "#a5865e"
                        # 分类用中性符号前缀，⛔ 不显示 cid、不计数
                        if _cat == "R":
                            text "推理钥匙" size 12 color "#6b5f4e"
                        elif _cat == "U":
                            text "未解之物" size 12 color "#6b5f4e"
                null height 3
        else:
            # 空态（无可显示内容时不说话）。只画中性分隔，不向玩家说
            # "这里本该有东西"，不暗示还有未掌握线索。
            frame:
                padding (10, 14)
                background Solid("#17120c")
                hbox:
                    xalign 0.5
                    yalign 0.5
                    text "　" size 14 color "#3a2f22"
