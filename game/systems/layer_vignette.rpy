# -*- coding: utf-8 -*-
# ============================================================================
# systems/layer_vignette.rpy —— 真相层渐晕（vignette）· 分层视觉畸变轻量重做
# ----------------------------------------------------------------------------
# 2026-10-07 主人裁定：取代已删的常驻全屏色罩 systems/layer_visual_distortion.rpy。
# 设计（三不铁律：不剧透 / 不出戏 / 不影响观看）：
#   · 中心 58% 半径全透明 —— CG / 立绘 / 对话零遮挡，玩家始终看得清画面。
#   · 仅四边径向微暗（vignette），颜色取 data/layer_gates.rpy LAYER_TABLE 辉光管色，
#     无新编造色，层越高边缘越暗越向外扩。
#   · L1 完全无（无图 = 纯净画面）；L2-L4 弱（alpha 40-56）；L5-L6 强（72-80）。
#   · ⛔ 禁全屏 Solid；⛔ 禁挂 config.overlay_screens 的常驻全屏层（合成读数不可靠，§42）。
#   · 升层瞬间用 renpy.with_statement(Fade(...)) 短闪 0.3s（§42 判据：这条读数才可靠）。
# 挂载方式：show_screen/hide_screen 到 layer="screens"（自绘层，不占 overlay 槽）。
# ============================================================================

init python:

    def _layer_vignette_file(n):
        """整数层号 → 渐晕图路径。L1 返回 None（完全无）。"""
        i = int(n)
        if i <= 1:
            return None
        return "images/vignette/l%d.png" % min(i, 6)

    def _apply_layer_vignette(n=0):
        """按当前 truth_layer 更新渐晕层。传入 0 时自动读 store.truth_layer。"""
        cur = getattr(store, "truth_layer", 1.0) if n == 0 else n
        f = _layer_vignette_file(cur)
        if f is None:
            renpy.hide_screen("layer_vignette_overlay", layer="screens")
        else:
            renpy.show_screen("layer_vignette_overlay", _img=f, layer="screens")

    def layer_flash_transition(new_layer=None):
        """升层瞬闪转场：过层门时短闪 0.3s。L1 不需要转场（纯净画面）。"""
        if new_layer is None:
            new_layer = getattr(store, "truth_layer", 1.0)
        c = _layer_vignette_file(new_layer)
        if c is None:
            return None
        return Fade(0.15, 0.05, 0.15, color="#1a1a1a")


# 氛围渐晕屏：四边径向微暗、中心透明。2026-10-07 主人裁定：不持续挂（全程淡色调＝
#   出戏）。reach_truth_layer 跨整数层门时只触发 layer_flash_transition() 的 0.3s 黑闪
#   ＝层门仪式；本屏 _apply_layer_vignette 保留备用，仅在指定演出节点显式调用，平时画面干净。
screen layer_vignette_overlay(_img="images/vignette/l2.png"):
    zorder 40
    add _img
