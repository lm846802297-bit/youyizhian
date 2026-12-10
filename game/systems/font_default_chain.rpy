################################################################################
## 默认字体链修复（2026-11-04）
##
## 根因（_fontdiag2_probe / _fontdiag_probe 实测取证）：
##   · gui.text_font（SourceHanSansCN + 100 条字形 remap 的 FontGroup）在 init -2 即就绪，
##     store.gui.text_font type=FontGroup ✔
##   · 但引擎内建 renpy/common/00style.rpy:139 在 init 0 设 style default: font "DejaVuSans.ttf"。
##     本项目 screens.rpy 声明 `init offset = -1`，其 style default（若写 font）跑在 init -1
##     —— 早于 init 0 ⇒ 被 00style.rpy 覆盖回 DejaVuSans。
##   · DejaVuSans 无汉字字形 ⇒ 凡不显式写 font 的文本（手帐线索/地点视图、大量 UI）全变豆腐块。
##   · 实测：gui_text / input / button_text 走 is default 继承，default.font 一旦是 DejaVuSans，
##     这些派生 style 的 .font 也全是 "DejaVuSans.ttf"。
##
## 修法：本文件不声明 init offset（真实优先级＝编号本身），用 init 1 —— 晚于 00style.rpy 的
##   init 0 ⇒ 把 default.font 强制设回中文 FontGroup。init 期赋值已由探针第 6 步证明生效
##   （强制后 default.font is gui.text_font = True）。
##
## 注意：⛔ 不可改回 style default 块内写法（会被 init 0 覆盖，_fontdiag_probe 已证）。
## 影响面：只覆盖「不写 font 走默认链」的文本；显式写 font 的（名牌 Serif、章节 Serif、
##   skip_triangle 的 ▸ 等）不受影响，仍走各自指定字体。
################################################################################

init 1 python:
    # 把默认字体链指回中文字体 FontGroup（gui.rpy 的 gui.text_font）。
    # 幂等：重复 reload 不叠加。
    renpy.style.get_style("default").font = gui.text_font
    renpy.style.build_styles()
