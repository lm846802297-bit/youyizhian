# -*- coding: utf-8 -*-
# retrial_ui.rpy
# 重审面板（P1-4 · DLC 重审机制 · 工程骨架）
# ============================================================
# 结构（对齐 screens/memory_reconstruction_ui.rpy 既有形态）：
#   · retrial_panel —— 重审详情面板
#       拍1 旧结论复盘（rt_targets_text）
#       拍2 新证据碎片排序（复用 mr_fragment_lines 取数 + ↑/↓ 调序）
#       拍3 推翻点选择（rt_overturn_options，2-3 选 1，零剧透）
#       拍4 重结（rt_reconclusion；⛔ 不点破真凶）
#
# 纪律（与引擎侧一致）：
#   · 零分母——不显 concordance / 不显对错计数 / 不显失败次数
#   · C.3b 追记——partial 只投定性追问，不点破击穿点
#   · 取数只走 rt_evidence_lines（→ mr_fragment_lines，返回 list[str]，无 id）
#   · 提交只走 rt_try_retrial_lines（引擎内部反查 id，判定逻辑一处不改）
#   · ⛔ 禁渲染 id / anchor / src / difficulty / concordance / correct 字段
# 红线：R-1 真相常量不动｜R-2 不换舞台｜R-4 真解可达不覆盖
# ============================================================

init python:
    # ==========================================================
    # 面板会话状态（store 级）
    # ⛔ 不落 persistent：玩家的排序/选择过程关面板即弃，只有判定成功的
    #    重结才进 completed_retrials（随存档回退）。
    # ==========================================================
    store.rt_viewing = None       # 当前重审单元 ID
    store.rt_seq = []             # 已排入次序的 line（按玩家排列顺序）
    store.rt_overturn_pick = None # 玩家选中的击穿点 id（None=未选）
    store.rt_result = None        # 上次提交结果 dict

    # ---- 打开 / 关闭 ----
    def rt_open_panel(uid):
        """打开重审面板：记录当前单元，清空次序/选择/结果。"""
        store.rt_viewing = uid
        store.rt_seq = []
        store.rt_overturn_pick = None
        store.rt_result = None

    def rt_panel_done():
        """当前面板的重审单元是否已完成。"""
        return store.rt_viewing in completed_retrials

    # ---- 取数（⛔ 唯一出口：rt_evidence_lines → mr_fragment_lines，无 id）----
    def rt_all_lines():
        """本单元新证据全部 line（数据序——数据层已打乱，故直用即安全）。"""
        return list(rt_evidence_lines(store.rt_viewing) or [])

    def rt_pool_lines():
        """碎片池：数据序中尚未排入次序的 line。"""
        _seq = list(store.rt_seq or [])
        return [ln for ln in rt_all_lines() if ln not in _seq]

    def rt_seq_full():
        """次序是否已凑齐全部碎片。只给布尔，不给数字（零分母）。"""
        return len(list(store.rt_seq or [])) >= len(rt_all_lines())

    # ---- 排序操作 ----
    def rt_take_line(line):
        """点碎片池里一片 → 追加到次序末尾。排动即作废上次判定。"""
        _all = rt_all_lines()
        _seq = list(store.rt_seq or [])
        if line not in _all or line in _seq:
            return
        _seq.append(line)
        store.rt_seq = _seq
        store.rt_result = None

    def rt_drop_line(line):
        """点次序里一片 → 退回碎片池。"""
        store.rt_seq = [ln for ln in (store.rt_seq or []) if ln != line]
        store.rt_result = None

    def rt_move_line(idx, delta):
        """次序内移动一位（delta=-1 上移 / +1 下移）。越界静默不动。"""
        _seq = list(store.rt_seq or [])
        j = idx + delta
        if idx < 0 or idx >= len(_seq) or j < 0 or j >= len(_seq):
            return
        _seq[idx], _seq[j] = _seq[j], _seq[idx]
        store.rt_seq = _seq
        store.rt_result = None

    def rt_reset_seq():
        """清空次序、选择与结果。"""
        store.rt_seq = []
        store.rt_overturn_pick = None
        store.rt_result = None

    def rt_set_pick(op_id):
        """选中一个击穿点。选动即作废上次判定。"""
        store.rt_overturn_pick = op_id
        store.rt_result = None

    def rt_submit():
        """提交（碎片排列 + 击穿点指认）——走引擎 line 版入口，判定逻辑一处不改。"""
        if not store.rt_viewing or not store.rt_overturn_pick:
            return None
        store.rt_result = rt_try_retrial_lines(
            store.rt_viewing,
            list(store.rt_seq or []),
            store.rt_overturn_pick)
        return store.rt_result

    def rt_submit_ui():
        """按钮封装：⛔ 吞掉 rt_submit 的返回值。

        🔴 2026-10-11 修（35eb 族）：同 memory_reconstruction_ui.rpy 的
        mr_submit_seq_ui——判定成功时返回判定 dict ⇒ `behavior.run()` 返回
        非 None ⇒ `Button.event` 返回非 None ⇒ Ren'Py 结束当前交互
        （core.py:2776）。本屏由 systems/notebook_3d.rpy:2603
        `Function(renpy.show_screen, "retrial_panel")` 打开，属 Show 语境，
        判定结果在同屏渲染 ⇒ 一按「提交重审」屏就关，玩家看不到判定。

        ⚠️ 不动 rt_submit 原返回语义（供探针/其它调用方读判定）。
        """
        rt_submit()


# ============================================================
# 重审详情面板
# ============================================================

screen retrial_panel():
    """旧结论复盘 + 新证据碎片排序 + 推翻点选择 + 重结。

    布局：左列碎片池／右列已排次序（最多 7 片，超出可滚），
    下方推翻点选择，标题与操作按钮固定不参与滚动。
    """

    tag retrial_panel
    modal True
    # 250 = 高于 notebook_3d(200)，低于 mr_toast/rc_toast(300)（对齐 memory_recon_panel）
    zorder 250

    default done = rt_panel_done()

    key "K_ESCAPE" action Hide("retrial_panel")

    $ _uid = store.rt_viewing
    $ _cfg = RETRIAL_UNITS.get(_uid, {})
    $ _seq = list(store.rt_seq or [])
    $ _pool = rt_pool_lines()
    $ _full = rt_seq_full()
    $ _pick = store.rt_overturn_pick
    $ _res = store.rt_result
    $ _can_submit = bool(_full and _pick and not done)
    $ _circ = "①②③④⑤⑥⑦⑧⑨⑩"
    $ _full_col = "#e8e0d0" if _full else "#6a6258"
    $ _pick_col = "#b8924a"

    add Solid("#0a0806ee")

    frame:
        xalign 0.5
        yalign 0.5
        xsize 1160
        ysize 700
        background Solid("#14100c")
        padding (40, 26)

        vbox:
            spacing 12

            # ---- 标题 & 关闭 ----
            hbox:
                xfill True
                text _cfg.get("name", "重审"):
                    size 34
                    color "#e8e0d0"
                null xfill True
                textbutton "×" action Hide("retrial_panel"):
                    style "nb_tab_btn"
                    text_size 30
                    xalign 1.0

            # ---- 拍1 · 旧结论复盘（被推翻的旧结论；⛔ 中间结论，非真解）----
            if not done:
                frame:
                    xsize 1080
                    background Solid("#1a140c")
                    padding (18, 14)
                    vbox:
                        spacing 6
                        text "◎ 旧结论复盘":
                            size 17
                            color "#8a8075"
                        for _claim in rt_targets_text(_uid):
                            text _claim:
                                size 18
                                color "#a09588"
                                line_leading 24

            if done:
                # ---- 拍4 · 重结（已完成态）----
                frame:
                    xsize 1080
                    ysize 300
                    background Solid("#1a1c14")
                    padding (24, 20)
                    vbox:
                        spacing 10
                        text "◎ 重结":
                            size 18
                            color "#6a8542"
                        text rt_reconclusion(_uid):
                            size 22
                            color "#e8e0d0"
                            line_leading 34
                        null height 8
                        $ _rw = _cfg.get("reward_clue")
                        if _rw:
                            text "新线索已记入手帐：{}".format(rc_clue_title(_rw)):
                                size 17
                                color "#a09588"
                button:
                    xalign 0.5
                    ysize 46
                    background Solid("#2a241c")
                    hover_background Solid("#3a352c")
                    action Hide("retrial_panel")
                    text "返回":
                        xalign 0.5
                        yalign 0.5
                        size 22
                        color "#e8e0d0"
            else:
                # ---- 拍2 · 左：碎片池 ／ 右：已排次序 ----
                hbox:
                    spacing 20

                    frame:
                        xsize 530
                        ysize 300
                        background Solid("#1a140c")
                        padding (16, 12)
                        vbox:
                            spacing 10
                            text "新证据·碎片池（点此排入次序）":
                                size 17
                                color "#8a8075"
                            viewport:
                                ysize 240
                                scrollbars "vertical"
                                mousewheel True
                                vbox:
                                    spacing 8
                                    if not _pool:
                                        text "（碎片都已排入。）" size 16 color "#4a4438"
                                    for _ln in _pool:
                                        button:
                                            xfill True
                                            background Solid("#2a2520")
                                            hover_background Solid("#3a352c")
                                            action Function(rt_take_line, _ln)
                                            padding (14, 10)
                                            hbox:
                                                spacing 12
                                                text "○":
                                                    size 20
                                                    color "#6a6258"
                                                text _ln:
                                                    size 18
                                                    color "#e8e0d0"
                                                    xfill True

                    frame:
                        xsize 530
                        ysize 300
                        background Solid("#1a140c")
                        padding (16, 12)
                        vbox:
                            spacing 10
                            text "已排的次序（↑ ↓ 调序　× 退回）":
                                size 17
                                color "#8a8075"
                            viewport:
                                ysize 240
                                scrollbars "vertical"
                                mousewheel True
                                vbox:
                                    spacing 8
                                    if not _seq:
                                        text "（尚未排入任何碎片。）" size 16 color "#4a4438"
                                    for _i, _ln in enumerate(_seq):
                                        frame:
                                            xfill True
                                            background Solid("#2a241c")
                                            padding (12, 8)
                                            hbox:
                                                spacing 8
                                                text _circ[_i]:
                                                    size 22
                                                    color "#b8924a"
                                                text _ln:
                                                    size 17
                                                    color "#e8e0d0"
                                                    xfill True
                                                textbutton "↑" action Function(rt_move_line, _i, -1):
                                                    text_size 18
                                                    text_color "#cdbfa0"
                                                textbutton "↓" action Function(rt_move_line, _i, 1):
                                                    text_size 18
                                                    text_color "#cdbfa0"
                                                textbutton "×" action Function(rt_drop_line, _ln):
                                                    text_size 18
                                                    text_color "#8a8075"

                # ---- 拍3 · 推翻点选择（2-3 选 1，零剧透；⛔ 不渲染 correct）----
                frame:
                    xsize 1080
                    background Solid("#1a140c")
                    padding (18, 14)
                    vbox:
                        spacing 8
                        text "◎ 指认：旧结论的哪一条被新证据击穿？":
                            size 17
                            color "#8a8075"
                        for _op_id, _op_label in rt_overturn_options(_uid):
                            $ _sel = (_op_id == _pick)
                            $ _bg = Solid("#3a2c1c") if _sel else Solid("#2a241c")
                            $ _hbg = Solid("#3a2c1c")
                            button:
                                xfill True
                                background _bg
                                hover_background _hbg
                                action Function(rt_set_pick, _op_id)
                                padding (14, 10)
                                hbox:
                                    spacing 12
                                    text ("●" if _sel else "○"):
                                        size 20
                                        color _pick_col
                                    text _op_label:
                                        size 18
                                        color "#e8e0d0"
                                        xfill True

                # ---- 结果区（失败定性否定 / partial 投追问；不显比例；不显对错计数）----
                if _res is not None:
                    $ _r_ok = bool(_res.get("success"))
                    $ _r_col = "#6a8542" if _r_ok else "#8a8075"
                    $ _r_bg = Solid("#1a1c14") if _r_ok else Solid("#1a140c")
                    frame:
                        xsize 1080
                        background _r_bg
                        padding (20, 16)
                        text _res.get("message", ""):
                            size 18
                            color _r_col
                            line_leading 26

                # ---- 操作按钮 ----
                hbox:
                    spacing 16
                    xalign 0.5

                    button:
                        xsize 160
                        ysize 46
                        background Solid("#2a241c")
                        hover_background Solid("#3a352c")
                        action Function(rt_reset_seq)
                        text "清空":
                            xalign 0.5
                            yalign 0.5
                            size 20
                            color "#cdbfa0"

                    button:
                        xsize 220
                        ysize 46
                        background (Solid("#2a3c1c") if _can_submit else Solid("#2a241c"))
                        hover_background Solid("#3a352c")
                        action (Function(rt_submit_ui) if _can_submit else NullAction())
                        text "提交重审":
                            xalign 0.5
                            yalign 0.5
                            size 20
                            color (_full_col if _can_submit else "#6a6258")
