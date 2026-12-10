# ============================================================================
# data/colorblind_symbols.rpy —— 色盲模式图形符号映射（EP-02 · S01）
# ----------------------------------------------------------------------------
# 依据：ADR-006《色盲模式（图形符号叠加）》§3.1 符号库 / §3.2 开关
#       production/epics/EP-02_色盲模式.md §三 符号映射表
# 归属：engineering-lead（程基岩）
#
# ★ 方案 C：在 4 类交互点上叠加图形符号（与色相解耦、不新增美术资产）。
# ★ 符号是 Unicode 字符（●◆▲○□△），随 preferences.text_size_scale 缩放
#   （与 ADR-005/main「Serif 不缩放」是两套规则，此处以 ADR-006 为准）。
# ★ 符号与文字「并排」，不替换文字（保持零吸引原则）。
# ★ preferences.colorblind 为 False 时，所有符号消失，UI 与默认零差异。
# ★ 本文件不新增任何美术切图：符号全部用字体覆盖内的文本字形渲染。
# ============================================================================
init offset = -1

## ---- 符号库（ADR-006 §3.1 定稿，实现直接照做；禁止在其它文件硬编码字符）----
default COLORBLIND_SYMBOLS = {
    "primary":   "●",   # 一级 / 主项 / H 栏（案件线索）/ 第 1 选项
    "secondary": "◆",   # 二级 / 次项 / R 栏（推理钥匙）/ 第 2 选项
    "tertiary":  "▲",   # 三级 / 三项 / U 栏（未解之物）/ 第 3 选项
    "neutral":   "○",   # 中性 / 空占位 / 时间轴（第 4 页签）
    "warning":   "△",   # 警示 / 结局标记
    "square":    "□",   # 结构标记 / 分类容器（谱系图层名）
    # 🔴 2026-09-18 新增：A 栏（自证 · 成就型 Flag）专用符号。
    #   为什么需要独立符号：A 与 R 的颜色明度接近（靛蓝 #8ab4ff vs 金 #ffd93d 同属高亮区），
    #   色盲模式下四类明度差异小，光靠颜色不足以区分，必须有形状差异。
    #   选「◇」：空心菱形，与 ◆（实心菱形，R）构成实心/空心的形状对照，
    #   且不像 ●/▲ 那样暗示"等级高低"，符合 A「玩家自算的认知回证」的平级语义。
    #   ⛔ 符号字符只允许出现在本表一处（ADR-006 §3.1 铁律），其他文件用 cb_sym("diamond") 取。
    "diamond":   "◇",   # A 栏（自证 · 成就型 Flag）
}


init python:

    def cb_on():
        """色盲模式是否开启（缺省 False；preferences.colorblind 声明见 gui.rpy）。"""
        return bool(getattr(preferences, "colorblind", False))

    def cb_sym(key):
        """取符号字符；色盲模式关闭时返回空串（用于需要单独渲染符号的场合）。"""
        if not cb_on():
            return ""
        return COLORBLIND_SYMBOLS.get(key, "")

    def cb_label(key, text):
        """开启时在文字前加「符号 + 空格」（并排，不替换文字）；关闭时原样返回。

        关闭分支返回 `text` 本身（而非加空格占位），保证与默认渲染路径
        **完全一致**（EP-02 零差异硬门：禁止用空格占位制造像素差异）。
        """
        if not cb_on():
            return text
        return COLORBLIND_SYMBOLS.get(key, "") + " " + text

    def cb_choice_label(index, caption):
        """选择按钮：前 3 项依次为 ●◆▲，第 4 项起循环（index 取模 3）。"""
        if not cb_on():
            return caption
        keys = ("primary", "secondary", "tertiary")
        return cb_label(keys[index % 3], caption)
