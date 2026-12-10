# -*- coding: utf-8 -*-
# ============================================================================
# screens/evidence_rotate.rpy —— A08 物证 3D 旋转观察浮层（剧情插入镜用）
# ----------------------------------------------------------------------------
#   · 数据单一事实源：EVIDENCE_ROTATE_BY_CG（data/evidence_cards.rpy）
#   · 与勘验屏「物证栏」内的「◆ 旋转观察」按钮共用专用通道 EV_ROTATE_CHANNEL
#   · 用法：剧情物证 CG 展示点 `call evidence_rotate("cg_ev_xxx")`
#   🔴 播放范式：手动 renpy.music.play 到专用 movie 通道 ＋ `add Movie(channel=...)` 纯显示
#      （⛔ 不用 Movie(play=)：屏内收不到 "show" 事件 ⇒ 黑屏；判据 35gj）
#   ⛔ 非 modal：避免「modal 屏 ＋ 交互」挂死（判据 17h）；关闭靠全屏 button 的 Return。
# ============================================================================

screen evidence_rotate_view(cid):
    zorder 210
    key "K_ESCAPE" action Return()
    # 全屏点击层（先声明＝在最底层；Solid/Movie 均不可聚焦 ⇒ 点击穿透至此层）
    button:
        xfill True
        yfill True
        action Return()
    add Solid("#050607f4")
    if get_rotate_video_by_cg(cid):
        add Movie(channel="_ev_rotate", size=(1280, 720)):
            xalign 0.5
            yalign 0.44
    text "（点击任意处关闭）":
        xalign 0.5
        yalign 0.95
        size 14
        color "#666666"


label evidence_rotate(cid):
    # Optional footage must not interrupt the static story scene.
    if not start_rotate_playback(cid):
        return
    call screen evidence_rotate_view(cid)
    $ stop_rotate_playback()
    return
