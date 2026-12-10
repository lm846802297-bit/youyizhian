# -*- coding: utf-8 -*-
# ============================================================
# 双对抗演出 UI（P1-2 §4.2 舞台视觉 / §4.3 文本规格）
# 2026-09-30 落地
# ============================================================
# 架构：纯展示层。所有状态判定都走 dual_opposition_engine.rpy 的公开
#   接口（do_beat_current / do_snap / do_rebuttal_candidates /
#   do_submit_rebuttal / do_advance_after_rebuttal / do_is_completed）。
#   UI 层不读 DUAL_OPPOSITIONS 原始数据、不判断拍数、不判断正解。
#
# 舞台位置（P1-2 §4.2）：
#   · A 陈词（拍 1）      → 舞台左（观众视角）
#   · B 驳斥（拍 2）      → 舞台右（观众视角）
#   · A 再驳（拍 3）      → 舞台左（保留 A 的位）
#   · 侦探终审（拍 4）    → 舞台正中（画外音/终幕）
#
# 时序：每次发言前短暂静默（0.5s）+ 画面聚焦当前发言人
#   → 用 Ren'Py 内建 `at (dissolve(0.5))` 实现（视觉静默 + 焦点切换）。
#
# 交互：
#   · 拍 1 / 2 / 3 / 4 由玩家点「下一拍」推进（也可由剧本用
#     StoreVariable + SetVariable 自动推进，供 P1-5 假高潮插入用）。
#   · 拍 2 播完后 UI 自动进入「玩家反驳」窗口（引擎 do_is_at_rebuttal）；
#     玩家从 2 候选中选 1（含证据 chip）；选错 → 引擎静默拒绝 + 计数；
#     选对 → do_advance_after_rebuttal 解锁拍 3。
#
# 层级（对齐 reasoning_chain_ui.rpy）：
#   · modal True + zorder 250 —— 高于手帐(200)/quick_menu(100)，
#     低于 toast(300)。双对抗是**演出**层，必须盖住整本手帐。
#   · ESC 关闭（不重置演出状态，剧本可用 do_reset 显式复位）。
#
# 数据驱动：色值/字号/布局全部取自 DUAL_OPPOSITION_STYLE
#   （data/dual_opposition_data.rpy），本文件零硬编码色值。
# ============================================================

init python:

    # ---- 演出会话状态（store 级，UI 私有；⛔ 不写引擎 DO_STAGES）----
    store.do_current_pid = None        # 当前 pilot ID
    store.do_beat_current = 0          # 当前正在演的拍编号（0 = 尚未开场）
    store.do_silent = False            # 静默拒绝后的短暂提示
    store.do_closed = True             # UI 面板是否可见

    def do_clue_title(cid):
        """线索显示名（与 reasoning_chain_ui.rc_clue_title 同义）。"""
        info = CLUES.get(cid) or CLUES_H_NEW.get(cid) or {}
        return info.get("title", cid)

    def do_open(pid):
        """打开双对抗演出面板。剧本调用入口。

        做两件事：
        1) 引擎侧 do_init(pid)：确保 DO_STAGES 里有该 pilot 的状态；
        2) UI 侧：重置本次会话的展示位置与提示标志。

        ⚠ 引擎状态用 do_init(pid)（不 force）—— 已初始化则幂等保留，
        供剧本分支回滚时用 do_reset(pid) 显式清理。
        """
        do_init(pid)
        store.do_current_pid = pid
        store.do_beat_current = 0
        store.do_silent = False
        store.do_closed = False

    def do_close():
        """关闭面板（保留引擎状态，剧本可决定后续走向）。"""
        store.do_closed = True
        store.do_silent = False

    def do_next_beat():
        """推进到下一拍（引擎驱动，UI 只记录展示位置）。

        返回 True 表示有新一拍可显示；False 表示已到终态或反驳窗口。
        """
        pid = store.do_current_pid
        if pid is None:
            return False
        # 反驳窗口内：do_play_next 会返回 None（引擎已挡），UI 忽略
        snap = do_play_next(pid)
        if snap is None:
            return False
        store.do_beat_current = snap.get("index", store.do_beat_current)
        return True

    def do_next_beat_ui():
        """按钮封装：⛔ 吞掉 do_next_beat 的布尔返回值。

        🔴 2026-10-11 修（35eb 族）：`Function(do_next_beat)` 的 callable 返回
        True/False ⇒ `behavior.run()` 返回非 None（behavior.py:394 明言
        "Returns the result of the last action to return a value."）⇒
        `Button.event` 把它当交互结果返回（behavior.py:1113-1114）⇒ Ren'Py
        结束当前交互（core.py:2776 `while rv is None:`）。

        本屏由剧本 `show screen dual_opposition_panel` 打开（script/
        d1b_ch3.rpy:749、script/n3_vote.rpy:48），属 Show 语境且其后紧跟 say，
        点「下一拍」＝关屏＋把紧跟的独白推进掉，破坏既定演出节拍。

        现按 35dz 的薄包装先例（extract_keywords_ui / hs_submit_ui /
        diagram_system.rpy:208）改走返回 None 的封装；引擎语义与返回值不变。
        """
        do_next_beat()

    def do_pick_rebuttal(choice_id):
        """玩家提交反驳候选。选对→解锁拍 3；选错→静默拒绝 + 计数。"""
        pid = store.do_current_pid
        if pid is None:
            return
        res = do_submit_rebuttal(pid, choice_id)
        if res.get("accepted"):
            # 选对：立即解锁拍 3（引擎推进 stage），UI 记录展示位置
            snap3 = do_advance_after_rebuttal(pid)
            if snap3 is not None:
                store.do_beat_current = snap3.get("index", 3)
            store.do_silent = False
        else:
            # 选错：静默拒绝，不指出错因、不重置进度
            store.do_silent = True

    def do_clear_silent():
        """3 秒后清除静默提示（Ren'Py timer action 回调）。"""
        store.do_silent = False

    def do_current_style_key():
        """按拍编号返回角色样式 key（供 UI 查 DUAL_OPPOSITION_STYLE）。"""
        return {
            1: "role_a",
            2: "role_b",
            3: "role_a",           # A 再驳（仍在 A 位）
            4: "role_detector",
        }.get(store.do_beat_current, "role_a")

    def do_current_panel_key():
        """按拍编号返回面板底色 key。"""
        return {
            1: "role_a_panel",
            2: "role_b_panel",
            3: "role_a_panel",
            4: "role_detector_panel",
        }.get(store.do_beat_current, "role_a_panel")

    def do_current_xalign():
        """按拍编号返回舞台横向锚点（P1-2 §4.2 舞台位置）。"""
        st = DUAL_OPPOSITION_STYLE
        return {
            1: st["beat_xpos_a"],
            2: st["beat_xpos_b"],
            3: st["beat_xpos_a"],
            4: st["beat_xpos_detector"],
        }.get(store.do_beat_current, st["beat_xpos_detector"])

    def do_current_font_size():
        """按拍编号返回正文字号（P1-2 §4.3 文本规格）。"""
        st = DUAL_OPPOSITION_STYLE
        return {
            1: st["size_claim"],
            2: st["size_counter"],
            3: st["size_rebuttal"],
            4: st["size_final"],
        }.get(store.do_beat_current, st["size_counter"])

    def do_current_opponent_role():
        """返回当前拍的角色显示名（从 pilot 数据读，UI 不硬编码人名）。"""
        pid = store.do_current_pid
        if pid is None:
            return ""
        cfg = DUAL_OPPOSITIONS.get(pid, {})
        n = store.do_beat_current
        if n == 1 or n == 3:
            return cfg.get("antagonist", "")
        if n == 2:
            return cfg.get("protagonist", "")
        if n == 4:
            return cfg.get("detector", "")
        return ""

# ============================================================
# 双对抗演出面板
# ============================================================

transform do_beat_fade:
    alpha 0.0
    linear 0.5 alpha 1.0


screen dual_opposition_panel():
    """双对抗剧场演出：4 拍 + 玩家反驳窗口（挂 P0-2 推理剧场之前）。"""

    tag dual_opposition_panel
    modal True
    zorder 250

    $ _pid = store.do_current_pid
    $ _st = DUAL_OPPOSITIONS.get(_pid, {})
    $ _style = DUAL_OPPOSITIONS_STYLE_REF()
    $ _cur = store.do_beat_current
    $ _cfg_pid = _pid

    if not store.do_closed and _pid is not None and do_has(_pid):
        # 🔴 2026-10-12 修（判据 35fw）：原为两条同键 key "K_ESCAPE" ⇒ 合成一条按序动作
        key "K_ESCAPE" action [Hide("dual_opposition_panel"), Function(do_close)]

        # ---- 舞台背板（暗调剧场氛围）----
        add Solid(_style["stage_bg"])

        # ---- 舞台外框 ----
        frame:
            xalign 0.5
            yalign 0.5
            xsize _style["w_stage"]
            ysize _style["h_stage"]
            background Solid(_style["frame_bg"])
            padding (40, 30)

            vbox:
                spacing 16

                # ---- 顶部标题栏 ----
                hbox:
                    xfill True
                    text "双对抗剧场":
                        size _style["size_title"]
                        color _style["text_main"]
                    null width 24
                    # 拍号已在舞台区显示，标题栏不再重复；pilot ID 属开发者术语不外露
                    null width 200
                    button:
                        xsize 60
                        ysize 44
                        background Solid(_style["chip_bg"])
                        hover_background Solid(_style["chip_hover"])
                        action [Hide("dual_opposition_panel"), Function(do_close)]
                        text "×":
                            xalign 0.5
                            yalign 0.5
                            size 26
                            color _style["text_main"]

                # ---- 舞台演出区（占中央）----
                frame:
                    xsize _style["w_stage"] - 80
                    ysize 380
                    background Solid(_style["stage_vignette"])
                    padding (30, 26)

                    if _cur == 0:
                        # ---- 开场：暗场，仅一行提示 ----
                        vbox:
                            yalign 0.5
                            xalign 0.5
                            spacing 14
                            text "（舞台漆黑。只听见脚步声。）":
                                size 20
                                color _style["text_faint"]
                            button:
                                xalign 0.5
                                xsize 320
                                ysize 54
                                background Solid(_style["chip_bg"])
                                hover_background Solid(_style["chip_hover"])
                                action Function(do_next_beat_ui)
                                text "（拉开帷幕）":
                                    xalign 0.5
                                    yalign 0.5
                                    size 22
                                    color _style["text_main"]

                    elif do_is_completed(_pid) and _cur >= _style["beat_total"]:
                        # ---- 落幕 ----
                        vbox:
                            yalign 0.5
                            xalign 0.5
                            spacing 12
                            text "（灯光熄灭。）":
                                size 22
                                color _style["text_dim"]
                            button:
                                xalign 0.5
                                ysize 48
                                background Solid(_style["chip_bg"])
                                hover_background Solid(_style["chip_hover"])
                                action [Hide("dual_opposition_panel"), Function(do_close)]
                                text "（散场）":
                                    xalign 0.5
                                    yalign 0.5
                                    size 20
                                    color _style["text_main"]

                    else:
                        # ---- 已播过的拍：回看（暗调，非当前拍）----
                        $ _shown_list = []
                        $ _info = do_stage_info(_pid)
                        if _info is not None:
                            $ _shown_list = list(_info.get("shown", []))

                        # ---- 当前拍的陈词块（聚焦 + 淡入 0.5s）----
                        $ _snap = do_snap(_pid)
                        $ _col = _style.get(do_current_style_key(), _style["text_main"])
                        $ _pcol = _style.get(do_current_panel_key(), _style["panel_bg"])
                        $ _xal = do_current_xalign()
                        $ _fs = do_current_font_size()
                        $ _role = do_current_opponent_role()

                        frame:
                            xalign _xal
                            yalign 0.5
                            xsize 820
                            background Solid(_pcol)
                            padding (24, 20)
                            at do_beat_fade  # P1-2 §4.2：陈词块淡入 0.5s
                            if _snap is not None:
                                vbox:
                                    spacing 10
                                    hbox:
                                        spacing 12
                                        text _role:
                                            size _style["size_role"]
                                            color _col
                                        text "· 第 {} 拍".format(_snap.get("index", _cur)):
                                            size 15
                                            color _style["text_faint"]
                                    text _snap.get("text", ""):
                                        size _fs
                                        color _style["text_main"]
                                        line_leading _fs + 12
                                    if _snap.get("evidence_ref"):
                                        hbox:
                                            spacing 8
                                            for _cid in _snap["evidence_ref"]:
                                                frame:
                                                    background Solid(_style["chip_bg"])
                                                    padding (8, 3)
                                                    text "{}：{}".format(_cid, do_clue_title(_cid)):
                                                        size _style["size_evidence"]
                                                        color _style["chip_text"]

                        # ---- 上一拍回看（暗调，可折叠）----
                        if _cur > 1 and _snap is not None:
                            $ _prev = do_get_beat(_pid, _cur - 1)
                            if _prev is not None:
                                frame:
                                    xalign 0.5
                                    yalign 1.0
                                    xsize 620
                                    background Solid(_style["panel_bg"])
                                    padding (14, 10)
                                    vbox:
                                        spacing 4
                                        text "（前文）":
                                            size 13
                                            color _style["text_faint"]
                                        text _prev.get("text", ""):
                                            size 14
                                            color _style["text_faint"]
                                            line_leading 20

                # ---- 玩家反驳窗口（拍 2 后自动出现）----
                if _cur >= 2 and do_is_at_rebuttal(_pid):
                    frame:
                        xsize _style["w_stage"] - 80
                        background Solid(_style["panel_bg"])
                        padding (20, 16)
                        vbox:
                            spacing 10
                            # ---- 举证规则（M-5 先行半步 · 2026-10-03）----
                            # 演出层 UI 文案，⛔ 非剧情台词。源自《那种可能性早已料及》P86/P92：
                            # 否定方必须基于确实存在的事实或证言——玩家在此即"否定方"。
                            # ⛔ 只陈述规则，不指路、不评价（§0.5）。
                            text "举证规则 · 反驳必须基于你已掌握的事实——凭空的怀疑，不算数。":
                                size _style["size_evidence"]
                                color _style["text_faint"]
                            text _style["rebuttal_prompt"]:
                                size _style["size_hint"]
                                color _style["accent_gold"]
                            if store.do_silent:
                                text _style["rebuttal_silent"]:
                                    size 16
                                    color _style["text_faint"]
                                timer 3.0 action Function(do_clear_silent)
                            hbox:
                                spacing 14
                                xfill True
                                for _opt in do_rebuttal_candidates(_pid):
                                    $ _is_no_evid = (_opt.get("kind") == "no_evidence")
                                    frame:
                                        xfill True
                                        background Solid(
                                            _style["chip_muted"] if _is_no_evid else _style["chip_bg"])
                                        padding (16, 12)
                                        button:
                                            xfill True
                                            action Function(do_pick_rebuttal, _opt["id"])
                                            vbox:
                                                spacing 6
                                                text _opt.get("text", ""):
                                                    size _style["size_rebuttal"]
                                                    color _style["text_muted" if _is_no_evid else "text_main"]
                                                    text_align 0.0
                                                if not _is_no_evid:
                                                    hbox:
                                                        spacing 8
                                                        $ _eid = _opt.get("evidence", "")
                                                        text "证据 {}：{}".format(
                                                                _eid,
                                                                do_clue_title(_eid)):
                                                            size _style["size_evidence"]
                                                            color _style["chip_done_text"]

                # ---- 底栏：下一拍 / 状态提示 ----
                if not do_is_completed(_pid) and _cur > 0:
                    hbox:
                        xalign 0.5
                        spacing 16
                        if do_is_at_rebuttal(_pid):
                            text "（此刻轮到你开口。）":
                                size 17
                                color _style["text_dim"]
                        else:
                            $ _next_label = "（继续下一拍）"
                            button:
                                xsize 260
                                ysize 48
                                background Solid(_style["chip_bg"])
                                hover_background Solid(_style["chip_hover"])
                                action Function(do_next_beat_ui)
                                text _next_label:
                                    xalign 0.5
                                    yalign 0.5
                                    size 20
                                    color _style["text_main"]


    # ============================================================
    # 样式数据引用（避免每次渲染 dict.get 的重复开销；数据驱动别名）
    # ============================================================

init python:
    def DUAL_OPPOSITIONS_STYLE_REF():
        """UI 内取 DUAL_OPPOSITION_STYLE 的便捷别名（保持调用点简短）。"""
        return DUAL_OPPOSITION_STYLE
