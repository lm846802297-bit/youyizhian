# -*- coding: utf-8 -*-
# memory_reconstruction_ui.rpy
# 记忆重构 UI（M4 排序屏 + M5 追记提示）
# ============================================================
# 结构（对齐 screens/reasoning_chain_ui.rpy 的既有形态）：
#   · mr_toast            —— M5：追记提示（三秒自消，零吸引）
#   · memory_recon_list   —— 手帐「重构」页签体（可重构在前、已完成在后）
#   · memory_recon_panel  —— 重构详情面板（碎片池点选 + ↑/↓ 调序 + 提交）
#
# ⛔ 无拖拽。Ren'Py 8.5.3 的 Drag / DragGroup 只在 Python 层
#    renpy.display.dragdrop，屏幕语言层完全没有暴露
#    （exports / ast / display/screen.py 零命中）；手写 mouse_start /
#    mouse_move / mouse_up 与 zorder、viewport 有坑。故沿用 DLC1 推理链
#    面板在 2026-09-21 已验证的「选择式、无拖拽」交互：
#      点碎片池里一片 → 追加到次序末尾；
#      点次序里的 ↑/↓ → 就地移一位；点 × → 退回碎片池。
#
# 纪律（与引擎侧一致）：
#   · 零分母——不显「已排 x/y 片」、不显 concordance、不显失败次数
#   · C.3b 追记——partial 只投 mr_hint（追问），不点破任何一片的位置
#   · 取数只走 mr_fragment_lines（返回 list[str]，连 id 都不给）
#   · 提交只走 mr_try_arrange_lines（引擎内部反查 id，判定逻辑一处不改）
#   · ⛔ 禁渲染 id / anchor / src / difficulty 数值 / concordance
# ============================================================

init python:
    # ==========================================================
    # 面板会话状态（store 级）
    # ⛔ 不落 persistent：玩家的排序过程关面板即弃，只有判定成功的
    #    结论才进 completed_memory_scenarios（随存档回退）。
    # ==========================================================
    store.mr_viewing = None      # 当前查看的场景 ID
    store.mr_seq = []            # 已排入次序的 line（按玩家排列顺序）
    store.mr_result = None       # 上次提交结果 dict

    # ---- 页签列表 ----
    def mr_list_ids():
        """手帐「重构」页签的列表顺序：可重构在前，已完成的在后。
        （与 rc 页签同口径；已完成场景留在列表里供回看结论。）"""
        avail = list(mr_available_ids())
        done = sorted(s for s in list(completed_memory_scenarios)
                      if s in MEMORY_SCENARIOS and s not in avail)
        return avail + done

    # ---- 打开 / 关闭 ----
    def mr_open_panel(sid):
        """打开重构面板：记录当前场景，清空次序与结果。"""
        store.mr_viewing = sid
        store.mr_seq = []
        store.mr_result = None

    def mr_panel_done():
        """当前面板的场景是否已完成。"""
        return store.mr_viewing in completed_memory_scenarios

    # ---- 取数（⛔ 唯一出口：mr_fragment_lines，返回体里没有 id）----
    def mr_all_lines():
        """本场景全部 line（数据序——数据层已打乱，故直用即安全）。"""
        return list(mr_fragment_lines(store.mr_viewing) or [])

    def mr_pool_lines():
        """碎片池：数据序中尚未排入次序的 line。"""
        _seq = list(store.mr_seq or [])
        return [ln for ln in mr_all_lines() if ln not in _seq]

    def mr_seq_full():
        """次序是否已凑齐全部碎片。只给布尔，不给数字（零分母）。"""
        return len(list(store.mr_seq or [])) >= len(mr_all_lines())

    # ---- 排序操作 ----
    def mr_take_line(line):
        """点碎片池里一片 → 追加到次序末尾。排动即作废上次判定。
        ⛔ 不收池外 line（池只出数据序内的 line，此处双保险）。"""
        _all = mr_all_lines()
        _seq = list(store.mr_seq or [])
        if line not in _all or line in _seq:
            return
        _seq.append(line)
        store.mr_seq = _seq
        store.mr_result = None

    def mr_drop_line(line):
        """点次序里一片 → 退回碎片池。"""
        store.mr_seq = [ln for ln in (store.mr_seq or []) if ln != line]
        store.mr_result = None

    def mr_move_line(idx, delta):
        """次序内移动一位（delta=-1 上移 / +1 下移）。越界静默不动。"""
        _seq = list(store.mr_seq or [])
        j = idx + delta
        if idx < 0 or idx >= len(_seq) or j < 0 or j >= len(_seq):
            return
        _seq[idx], _seq[j] = _seq[j], _seq[idx]
        store.mr_seq = _seq
        store.mr_result = None

    def mr_reset_seq():
        """清空次序与结果。"""
        store.mr_seq = []
        store.mr_result = None

    def mr_submit_seq():
        """提交当前次序——走引擎 line 版入口，判定逻辑一处不改。"""
        if not store.mr_viewing:
            return None
        store.mr_result = mr_try_arrange_lines(
            store.mr_viewing, list(store.mr_seq or []))
        return store.mr_result

    def mr_submit_seq_ui():
        """按钮封装：⛔ 吞掉 mr_submit_seq 的返回值。

        🔴 2026-10-11 修（35eb 族）：`Function(mr_submit_seq)` 判定成功时返回
        判定 dict ⇒ `behavior.run()` 返回非 None ⇒ `Button.event` 返回非 None ⇒
        Ren'Py 结束当前交互（core.py:2776 `while rv is None:`）。本屏由
        systems/notebook_3d.rpy:2552 `Function(renpy.show_screen,
        "memory_recon_panel")` 打开，属 Show 语境，而判定结果就在**同屏**渲染
        （`store.mr_result` ⇒ 本文件结论区）⇒ 一按「提交次序」屏就关，
        玩家永远看不到自己排得对不对。

        ⚠️ 本函数**不动** mr_submit_seq 的返回语义：`YYZA/game/_mr_probe.rpy:1343/1355/1368`
        直接调它并断言「返回非 None 且为 dict」，必须保留原语义供探针读。
        现按 35dz 薄包装先例加返回 None 的封装供按钮用。
        """
        mr_submit_seq()

# ============================================================
# 手帐「重构」页签体（从 systems/notebook.rpy 的 tab=="recon" 分支 use）
# ============================================================

screen memory_recon_list():
    """可重构在前、已完成的在后。已完成项显示 derivation（结论），
    未完成项只显示 hint（C.3b 追问，不点破）。"""

    viewport:
        xsize 980
        ysize 460
        scrollbars "vertical"
        mousewheel True

        vbox:
            spacing 12

            for _sid in mr_list_ids():
                $ _cfg = MEMORY_SCENARIOS.get(_sid, {})
                $ _is_done = _sid in completed_memory_scenarios
                $ _icon = "✓" if _is_done else "○"
                $ _icon_col = "#6a8542" if _is_done else "#6a6258"
                $ _bg = Solid("#1a140c" if not _is_done else "#1a1c14", alpha=0.9)
                $ _hbg = Solid("#2a241c" if not _is_done else "#2a2c24", alpha=0.95)

                button:
                    xsize 980
                    ysize 92
                    background _bg
                    hover_background _hbg
                    action [Function(mr_open_panel, _sid),
                            Show("memory_recon_panel")]
                    padding (20, 12)

                    hbox:
                        spacing 15

                        # 完成状态图标（无数字分母）
                        text _icon size 32 color _icon_col

                        vbox:
                            spacing 6
                            yalign 0.5

                            text _cfg.get("name", "???") size 22 color "#e8e0d0"

                            text (mr_derivation(_sid) if _is_done else mr_hint(_sid)):
                                size 15 color "#a09588"

                            if _is_done:
                                text "次序已归位" size 14 color "#6a8542"
                            else:
                                text "可重构" size 14 color "#8a8075"

            if not mr_list_ids():
                frame:
                    xalign 0.5
                    yalign 0.5
                    background None

                    text "——（此处留白，等记忆找到彼此的次序。）" size 18 color "#4a4438" xalign 0.5

# ============================================================
# 重构详情面板
# ============================================================

screen memory_recon_panel():
    """碎片池点选 + 次序内 ↑/↓ 调序 + 提交。

    布局：左右两列各一个 viewport（最多 7 片，超出可滚），
    标题与操作按钮固定不参与滚动。

    ⛔ 用 viewport 而不是 scrollwindow：本项目的 Ren'Py 8.5.3 构建里
       renpy.display.displayable 全文没有 scroll（无 ScrollWindow），
       lint 直接报「not a valid child」。项目内滚动一律 viewport +
       scrollbars "vertical" + mousewheel True（见 systems/notebook.rpy）。
    """

    tag recon_panel
    modal True

    # 🔴 2026-09-22 M4 视觉探针实测必修：本面板无 zorder（默认 0），而
    #   systems/notebook_3d.rpy 的 notebook_3d_screen 是 zorder 200 ——
    #   从新账「重构」页点条目弹面板时，面板被手帐整片盖在下面，
    #   玩家点了没反应。_m4_probe.rpy 第 2 轮 6 帧截图 md5 全同即此因。
    #   250 = 高于 notebook_3d(200) 与 quick_menu(100)，低于 mr_toast/rc_toast(300)。
    #   ⚠ DLC1 的 reasoning_chain_panel 同为默认 zorder 0，但只从旧账
    #     systems/notebook.rpy:467 打开（旧账无 zorder → 同序后绘在上，故可用）；
    #     一旦新账要接推理链面板，必须同样补 zorder。
    zorder 250

    default done = mr_panel_done()

    key "K_ESCAPE" action Hide("memory_recon_panel")

    $ _sid = store.mr_viewing
    $ _cfg = MEMORY_SCENARIOS.get(_sid, {})
    $ _seq = list(store.mr_seq or [])
    $ _pool = mr_pool_lines()
    $ _full = mr_seq_full()
    $ _res = store.mr_result
    # ⛔ M4 契约 ③：禁渲染 difficulty（不显数值也不显符号）
    $ _circ = "①②③④⑤⑥⑦⑧⑨⑩"
    $ _full_col = "#e8e0d0" if _full else "#6a6258"
    $ _full_bg = Solid("#2a241c") if _full else Solid("#1a140c")

    add Solid("#0a0806ee")

    frame:
        xalign 0.5
        yalign 0.5
        xsize 1160
        ysize 700
        background Solid("#14100c")
        padding (40, 26)

        vbox:
            spacing 14

            # ---- 标题 & 关闭 ----
            hbox:
                xfill True
                text _cfg.get("name", "记忆重构"):
                    size 34
                    color "#e8e0d0"
                null xfill True
                textbutton "×" action Hide("memory_recon_panel"):
                    style "nb_tab_btn"
                    text_size 30
                    xalign 1.0

            # ---- 描述（未完成=hint 追问；已完成由下方「次序已归位」框承载 derivation）----
            # ⛔ 零分母 + 防重复：有结果时不重复渲染 hint（partial 的 message==hint）
            # 🔴 2026-09-27 视觉验证修正：done 时**不再**在此渲染 derivation——
            #   否则与下方「◎ 次序已归位」框的 derivation **重复两遍**（_m4_probe 06 帧实测）。
            if _res is None and not done:
                frame:
                    xsize 1080
                    background Solid("#1a140c")
                    padding (18, 14)
                    text (mr_derivation(_sid) if done else mr_hint(_sid)):
                        size 17
                        color "#a09588"
                        line_leading 24
            elif not done:
                # partial 结果已含 message，不再重显 hint
                pass

            if done:
                # ---- 已完成态：显示归位后的结论 ----
                frame:
                    xsize 1080
                    ysize 300
                    background Solid("#1a1c14")
                    padding (24, 20)
                    vbox:
                        spacing 10
                        text "◎ 次序已归位":
                            size 18
                            color "#6a8542"
                        text mr_derivation(_sid):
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
                    action Hide("memory_recon_panel")
                    text "返回手帐":
                        xalign 0.5
                        yalign 0.5
                        size 22
                        color "#e8e0d0"
            else:
                # ---- 左：碎片池 ／ 右：已排次序 ----
                hbox:
                    spacing 20

                    # 🔴 2026-09-27 视觉验证修正：原 ysize 300 < 内容（标题＋viewport 280＋padding≈314）
                    #   → viewport 被 frame 裁掉，第 5 片起要滚动。改为 384 / viewport 324（容 5 片，6–7 片仍滚）。
                    frame:
                        xsize 530
                        ysize 384
                        background Solid("#1a140c")
                        padding (16, 12)
                        vbox:
                            spacing 10
                            text "碎片池（点此排入次序）":
                                size 17
                                color "#8a8075"
                            viewport:
                                ysize 324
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
                                            action Function(mr_take_line, _ln)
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
                        ysize 384
                        background Solid("#1a140c")
                        padding (16, 12)
                        vbox:
                            spacing 10
                            text "已排的次序（↑ ↓ 调序　× 退回）":
                                size 17
                                color "#8a8075"
                            viewport:
                                ysize 324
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
                                                textbutton "↑" action Function(mr_move_line, _i, -1):
                                                    text_size 18
                                                    text_color "#cdbfa0"
                                                textbutton "↓" action Function(mr_move_line, _i, 1):
                                                    text_size 18
                                                    text_color "#cdbfa0"
                                                textbutton "×" action Function(mr_drop_line, _ln):
                                                    text_size 18
                                                    text_color "#8a8075"

                # ---- 结果区（失败定性否定 / partial 投追问；不显比例）----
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
                        action Function(mr_reset_seq)
                        text "清空":
                            xalign 0.5
                            yalign 0.5
                            size 20
                            color "#cdbfa0"

                    button:
                        xsize 200
                        ysize 46
                        background _full_bg
                        hover_background Solid("#3a352c")
                        action Function(mr_submit_seq_ui)
                        text "提交次序":
                            xalign 0.5
                            yalign 0.5
                            size 20
                            color _full_col


# ============================================================
# mr_toast —— M5 追记提示（2026-09-21，未改）
# ============================================================

screen mr_toast():
    """「记忆重构多了」——三秒自动消失，不吸引注意。

    文案守现象层（C.3b：只追问，不点破）——只说「还没找到次序」，
    不暗示「你应该按时间排」、不给正确答案。
    零分母：不显示「有几段待重构」。
    """

    tag mr_toast
    zorder 300

    if store.mr_pending_notify:
        frame:
            xalign 0.5
            ypos 150
            background Solid("#14100cee")
            padding (26, 14)
            text "（这几段记忆，似乎还没找到彼此的次序。）":
                size 20
                color "#a09588"
        timer 3.0 action SetVariable("mr_pending_notify", False)
