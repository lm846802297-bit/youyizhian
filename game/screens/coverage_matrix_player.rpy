# ============================================================================
# screens/coverage_matrix_player.rpy -- 玩家「归因覆盖」面板（2026-10-07 重做）
# ----------------------------------------------------------------------------
# ★ 定位（对齐 docs/02_系统设计/推理游戏借鉴机制总报告.md §3.1）：
#   只读面板，展示「你的归因解释了 7 个单元中的几个」——
#   ⛔ 不显示真解、不显示层号、不显示覆盖率百分比、不显示 official answer（避免封闭答案）。
# ★ 数据源：systems/hypothesis_system.rpy 的 hs_player_unit_coverage_list()
#   （由假设提交结果 hs_results 推出的**玩家侧**覆盖）。
# ★ 旧版说明：本屏曾直接渲染 data/coverage_matrix.rpy 的 COVERAGE_CANDIDATES /
#   DEPTH_TABLE / LAYER_GATES（**设计者分析数据**：英文凶手名、"Kuroda (official answer)"、
#   层号 L1–L5、分母 4.5/7）——等于把「六层结构＋每层答案」显示给玩家，2026-10-07 弃用。
#   那三个数据表本身保留（其它工具/圣经口径仍用），只是不再上屏。
# ============================================================================

init -1 python:
    COVC_COLORS = {
        "ok": "#8fbf8a",
        "warn": "#d9b87a",
        "no": "#c97a7a",
        "na": "#3a3d44",
        "title": "#e8ddc8",
        "sub": "#9a8f78",
    }

style coverage_matrix_text is default:
    font "fonts/SourceHanSansCN-Regular.otf"

style coverage_matrix_button_text is button_text:
    font "fonts/SourceHanSansCN-Regular.otf"

screen coverage_matrix_player(_as_overlay=False):
    tag coverage
    modal True
    zorder 330
    style_prefix "coverage_matrix"

    key "K_ESCAPE" action (Hide("coverage") if _as_overlay else [Hide("coverage"), Return(True)])
    key "dismiss" action (Hide("coverage") if _as_overlay else [Hide("coverage"), Return(True)])

    add Solid("#10131ad9")

    $ _cm_units = hs_player_unit_coverage_list()
    $ _cm_n = len([_u for _u in _cm_units if _u])

    vbox:
        xalign 0.5
        yalign 0.3
        spacing 10

        text "你的归因":
            font "fonts/SourceHanSansCN-Regular.otf" size 24 color COVC_COLORS["title"] xalign 0.5
        text "这一路，你亲手圆上了多少。":
            font "fonts/SourceHanSansCN-Regular.otf" size 14 color COVC_COLORS["sub"] xalign 0.5

        null height 6

        # 逐处（匿名）：圆上＝实格，还空着＝空格
        hbox:
            xalign 0.5
            spacing 12
            for _u in _cm_units:
                frame:
                    xsize 56
                    ysize 56
                    background Solid("#2a2620" if _u else "#191c22")
                    text ("✓" if _u else "·"):
                        xalign 0.5
                        yalign 0.5
                        size 24
                        color (COVC_COLORS["ok"] if _u else "#4a463f")

        null height 8

        text ("圆上了 %d 处。" % _cm_n):
            font "fonts/SourceHanSansCN-Regular.otf" size 17 color COVC_COLORS["title"] xalign 0.5

        null height 12

        textbutton "关闭":
            xalign 0.5
            text_size 15
            text_color "#e8ddc8"
            text_hover_color "#ffffff"
            action (Hide("coverage") if _as_overlay else [Hide("coverage"), Return(True)])
