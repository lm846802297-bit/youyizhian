# -*- coding: utf-8 -*-
# retrial_consume.rpy
# P1-4 DLC 重审机制 · UI 消费载体
# ============================================================
#   · rt_toast —— 「有旧结论可重审」提示（三秒自消，镜像 mr_toast；可点击开列表）
#   · rt_entry —— 重审列表（镜像 memory_reconstruction_ui 的「列表→面板」形态）
#
# 镜像 screens/memory_reconstruction_ui.rpy 既有形态（mr_toast / mr 列表→memory_recon_panel）。
# 取数只走 rt_* 引擎公开 API（rt_available_ids / rt_display_name / rt_targets_text /
#   rt_is_completed / rt_open_panel）；⛔ 不渲染 id / anchor / src / correct / concordance。
# 通知位：store.rt_pending_notify（rt_trigger_dlc 置位后 show screen rt_toast）。
# 红线：R-1 真相常量不动｜R-2 不换舞台｜R-4 真解可达不覆盖
#
# 接线：rt_trigger_dlc（retrial_triggers.rpy）置 rt_pending_notify 后 show screen rt_toast
#   ——对齐 memory_triggers.rpy 既有「置 mr_pending_notify 后 show screen mr_toast」口径。
#   「DLC 页签」（notebook_3d 重审 tab）为更大集成，随 DLC 章节内容落地时再挂；当前
#   以 toast 可点击 → rt_entry 列表 → retrial_panel 的自洽通路满足 UI 消费。
# ============================================================


# ============================================================
# rt_toast —— 「有旧结论可重审」提示（镜像 mr_toast）
#   · zorder 300（与 mr_toast 同层；ypos 220 与 mr_toast=150 错开，避免 zorder 300 互盖）
#   · 三秒自消（清 rt_pending_notify，对齐 mr_toast 的 timer 3.0）
#   · 可点击 → Show rt_entry（列表）；toast 自消不影响已开的列表
# ============================================================
screen rt_toast():
    """「有旧结论，似乎可以重审了」——三秒自动消失，零吸引。

    文案守现象层（只提示「有可重审的旧结论」，不点破是哪条、不暗示击穿点）。
    零分母：不显「有几条可重审」。
    """

    tag rt_toast
    zorder 300

    if store.rt_pending_notify:
        button:
            xalign 0.5
            ypos 220          # 与 mr_toast(150) 错开，避免同 zorder 互盖
            background Solid("#14100cee")
            hover_background Solid("#1c1812ee")
            padding (26, 14)
            action Show("rt_entry")
            text "（有旧结论，似乎可以重审了。）":
                size 20
                color "#a09588"
        timer 3.0 action SetVariable("rt_pending_notify", False)


# ============================================================
# rt_entry —— 重审列表（镜像 memory_reconstruction_ui 列表 → memory_recon_panel）
#   · 二周目隐式门控：rt_available_ids() 仅返回 week_lock≥2 + 前置齐的单元（一周目为空）
#   · 点单元 → [Function(rt_open_panel, uid), Show("retrial_panel")]（与 mr 列表同口径）
#   · 已完成单元标灰（rt_is_completed），不可再点
#   · 无可用单元 → 留白提示（零误报）
# ============================================================
screen rt_entry():
    """可重审的旧结论列表——点条目打开既有 retrial_panel（四拍重审）。

    二周目隐式门控（rt_available_ids 为空即不显条目）；无可用单元时留白。
    """

    tag rt_entry
    zorder 250          # 与 memory_recon_panel / retrial_panel 同层（250）
    modal True

    $ _avail = rt_available_ids() or []
    $ _has_any = len(_avail) > 0

    add Solid("#0a0806ee")

    frame:
        xalign 0.5
        yalign 0.5
        xsize 1040
        ysize 560
        background Solid("#14100c")
        padding (36, 24)

        vbox:
            spacing 14

            # ---- 标题 & 关闭 ----
            hbox:
                xfill True
                text "◎ 可重审的旧结论":
                    size 28
                    color "#e8e0d0"
                null xfill True
                textbutton "×" action Hide("rt_entry"):
                    style "nb_tab_btn"
                    text_size 30
                    xalign 1.0

            # ---- 副说明（现象层，零分母）----
            text "——新证据或能推翻旧结论。点条目进入重审。":
                size 15
                color "#8a8075"

            # ---- 列表 ----
            viewport:
                ysize 420
                scrollbars "vertical"
                mousewheel True
                vbox:
                    spacing 10

                    if _has_any:
                        for _uid in _avail:
                            $ _done = rt_is_completed(_uid)
                            $ _name = rt_display_name(_uid)
                            $ _targets = rt_targets_text(_uid) or []
                            $ _icon = "✓" if _done else "○"
                            $ _icon_col = "#6a8542" if _done else "#6a6258"
                            $ _bg = Solid("#1a140c" if not _done else "#1a1c14")
                            $ _hbg = Solid("#2a241c" if not _done else "#2a2c24")

                            button:
                                xfill True
                                ysize 86
                                background _bg
                                hover_background _hbg
                                action (NullAction() if _done else [Function(rt_open_panel, _uid), Show("retrial_panel")])
                                padding (18, 12)

                                hbox:
                                    spacing 14

                                    # 完成状态图标（无数字分母）
                                    text _icon:
                                        size 30
                                        color _icon_col
                                        yalign 0.5

                                    vbox:
                                        spacing 5
                                        yalign 0.5

                                        text _name:
                                            size 21
                                            color ("#e8e0d0" if not _done else "#6a6258")

                                        text (_targets[0] if _targets else "（旧结论待复盘）"):
                                            size 14
                                            color ("#a09588" if not _done else "#4a4438")

                                        if _done:
                                            text "已重审" size 13 color "#6a8542"
                                        else:
                                            text "可重审" size 13 color "#8a8075"

                    else:
                        frame:
                            xalign 0.5
                            yalign 0.5
                            background None
                            text "——（暂无可重审的旧结论。）":
                                size 18
                                color "#4a4438"
                                xalign 0.5
