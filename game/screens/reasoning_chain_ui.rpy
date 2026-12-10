# -*- coding: utf-8 -*-
# reasoning_chain_ui.rpy
# 手帐推理链 UI（2026-09-21 重写：选择式，无拖拽）
# ============================================================
# ⚠ Playtest 修复：原版依赖 Ren'Py 拖拽（drag 事件在 8.5.3 的
#   button 嵌套中不可靠，且引用虚构 reasoning_chain_states）。
#   重写为「点击线索 → 依序填入槽位 → 提交验证」的选择式交互，
#   交互全部走 store 级状态 + 引擎真实接口（reasoning_system.rpy）。
# ============================================================

init python:
    # ---- 推理链面板状态（store 级，切链/关闭时勿残留）----
    store.rc_viewing = None        # 当前查看的链 ID
    store.rc_sel = []              # 已选线索（按点击顺序）
    store.rc_result = None         # 上次提交结果 dict

    def rc_open(cid):
        """打开推理链面板：记录当前链，清空选择与结果。"""
        store.rc_viewing = cid
        store.rc_sel = []
        store.rc_result = None

    def rc_toggle(cid):
        """点选/取消一条候选线索（依点击顺序入列）。"""
        sel = list(store.rc_sel)
        if cid in sel:
            sel.remove(cid)
        else:
            _req = REASONING_CHAINS.get(store.rc_viewing, {}).get("required_clues", [])
            if len(sel) < len(_req):
                sel.append(cid)
        store.rc_sel = sel

    def rc_clear():
        store.rc_sel = []
        store.rc_result = None

    def rc_submit():
        """提交当前选择，执行推理验证。"""
        if not store.rc_viewing:
            return
        store.rc_result = rc_try_complete(store.rc_viewing, list(store.rc_sel))

    def rc_clue_title(cid):
        """线索显示名（注册表优先，缺省回退 cid）。"""
        info = CLUES.get(cid) or CLUES_H_NEW.get(cid) or {}
        return info.get("title", cid)

# ============================================================
# 推理链面板（从手帐页签点入）
# ============================================================

screen reasoning_chain_panel(_script_call=False):
    """推理链详情：候选线索点选 + 结果反馈。"""

    tag reasoning_panel
    modal True
    # 🔴 2026-09-22 迁挂新账时的必改项：notebook_3d_screen 是 zorder 200，
    #   且自带全屏背板（notebook_3d.rpy:650-651 `add Solid(jbg_color)`）。
    #   本面板原为「对话中弹窗」无 zorder（默认 0），从手帐点入即被整本盖住。
    #   取 250＝高于手帐(200)/quick_menu(100)，低于 toast 层(300)——
    #   与 memory_recon_panel（memory_reconstruction_ui.rpy）同一取值。
    zorder 250

    default _mode = getattr(persistent, "reasoning_mode", "L1")  # 证明视图档位：L1 结论 / L2 推导 / L3 证明
    # 🔴 2026-10-03 优化：推理链面板缓存
    # 缓存键依赖：当前查看的链 ID
    # ⚠️ 2026-10-08 修复：移除 hs_results，避免缓存键异常导致面板空白
    default _rc_cfg_cache = None
    default _rc_cfg_cache_key = 0

    # 剧情入口是 call screen，退出须结束其交互；手帐入口只关自己的浮层。
    $ _rc_close = Return(None) if _script_call else Hide("reasoning_chain_panel")
    key "K_ESCAPE" action _rc_close

    # 🔴 2026-10-03 优化：配置缓存机制
    # 缓存键仅依赖：当前查看的链 ID
    $ _rc_cache_key = store.rc_viewing
    if _rc_cfg_cache is not None and _rc_cfg_cache_key == _rc_cache_key:
        $ _cfg = _rc_cfg_cache
        $ _req = list(_cfg.get("required_clues", []))
        $ _sel = list(store.rc_sel)
        $ _res = store.rc_result
        $ _dif = {1: "◆", 2: "◆◆", 3: "◆◆◆"}.get(_cfg.get("difficulty", 1), "◆")
    else:
        $ _cfg = REASONING_CHAINS.get(store.rc_viewing, {})
        $ _req = list(_cfg.get("required_clues", []))
        $ _sel = list(store.rc_sel)
        $ _res = store.rc_result
        $ _dif = {1: "◆", 2: "◆◆", 3: "◆◆◆"}.get(_cfg.get("difficulty", 1), "◆")
        $ _rc_cfg_cache = _cfg
        $ _rc_cfg_cache_key = _rc_cache_key

    add Solid("#0a0806ee")

    # ---- 逻辑课堂引导 toast（L3 首次打开时，三秒自动消失）----
    # ⚠️ 2026-10-08 修复：ll_toast_pending 可能在 logic_lesson_ui 未加载时不存在
    if getattr(store, "ll_toast_pending", False):
        frame:
            xalign 0.5
            ypos 90
            background Solid("#14100cee")
            padding (26, 14)
            text "（手帐里，多了一本《逻辑学讲义》。看不懂那些符号的话，可以翻一翻。）":
                size 20
                color "#a09588"
        timer 3.0 action SetVariable("ll_toast_pending", False)

    frame:
        xalign 0.5
        yalign 0.5
        xsize 1160
        ysize 700
        background Solid("#14100c")
        padding (40, 30)

        vbox:
            spacing 14

            # ---- 标题 & 关闭 ----
            hbox:
                xfill True
                text _cfg.get("name", "推理链"):
                    size 34
                    color "#e8e0d0"
                null width 24
                text _dif:
                    size 26
                    color "#b8924a"
                null width 300
                textbutton "×" action _rc_close:
                    style "nb_tab_btn"
                    text_size 30
                    xalign 1.0

            # ---- 描述 ----
            frame:
                xsize 1080
                background Solid("#1a140c")
                padding (18, 14)
                text _cfg.get("conclusion_hint", _cfg.get("hint", "")):
                    size 17
                    color "#a09588"
                    line_leading 24

            if store.rc_viewing in completed_reasoning_chains:
                # ---- 已完成态：证明视图（简 / 逻 / 证 三档） ----
                frame:
                    xsize 1080
                    ysize 430
                    background Solid("#1a1c14")
                    padding (24, 20)
                    vbox:
                        spacing 10
                        # 标题行 + 模式切换
                        hbox:
                            xfill True
                            text "◎ 已得出推论":
                                size 18
                                color "#6a8542"
                            null width 20
                            textbutton "结论" action [SetScreenVariable("_mode", "L1"), Function(renpy.restart_interaction)]:
                                style "nb_tab_btn"
                                text_color ("#b8924a" if _mode == "L1" else "#6a6258")
                            textbutton "推导" action [SetScreenVariable("_mode", "L2"), Function(renpy.restart_interaction)]:
                                style "nb_tab_btn"
                                text_color ("#b8924a" if _mode == "L2" else "#6a6258")
                            textbutton "证明" action [SetScreenVariable("_mode", "L3"), Function(renpy.restart_interaction)]:
                                style "nb_tab_btn"
                                text_color ("#b8924a" if _mode == "L3" else "#6a6258")
                        # L1 结论：既有结论（缺省回退）
                        if _mode == "L1":
                            text _cfg.get("conclusion", ""):
                                size 22
                                color "#e8e0d0"
                                line_leading 34
                        # L2 推导：steps 逐条（缺省回退 L1）
                        # v1.1 门槛（2026-10-09 主人拍板）：看过「木更津的挑战」后开放；
                        #   首次点击即 ll_bootstrap 解锁讲义（保持原发现漏斗），再指路末页。
                        elif _mode == "L2":
                            $ ll_bootstrap()
                            $ _steps = _cfg.get("steps", [])
                            if not _steps:
                                text _cfg.get("conclusion", ""):
                                    size 22
                                    color "#e8e0d0"
                                    line_leading 34
                            elif not logic_graduation_viewed():
                                text "（这段推导，留给翻过《逻辑学讲义》末页的人。）":
                                    size 18
                                    color "#8a8075"
                                    line_leading 30
                            else:
                                viewport:
                                    xsize 1032
                                    ysize 320
                                    scrollbars "vertical"
                                    vbox:
                                        spacing 6
                                        for _i, _s in enumerate(_steps, 1):
                                            text "{}　{}".format(_i, _s):
                                                size 17
                                                color "#d0c8b8"
                                                line_leading 22
                        # L3 硬核：proof 形式化（缺省回退 L1）
                        # v1.1 门槛（2026-10-09 主人拍板）：看过「木更津的挑战」后开放
                        elif _mode == "L3":
                            $ ll_bootstrap()   # 首次进入 L2/L3：解锁逻辑课堂第0课 + 引导 toast（幂等）
                            $ _pf = _cfg.get("proof", {})
                            if not _pf:
                                text _cfg.get("conclusion", ""):
                                    size 22
                                    color "#e8e0d0"
                                    line_leading 34
                            elif not logic_graduation_viewed():
                                text "（形式化证明，留给翻过《逻辑学讲义》末页的人。）":
                                    size 18
                                    color "#8a8075"
                                    line_leading 30
                            else:
                                viewport:
                                    xsize 1032
                                    ysize 320
                                    scrollbars "vertical"
                                    vbox:
                                        spacing 5
                                        text "【命题符号】":
                                            size 16
                                            color "#b8924a"
                                        for _k, _v in _pf.get("symbols", {}).items():
                                            text "{} = {}".format(_k, _v):
                                                size 15
                                                color "#c8c0b0"
                                                line_leading 20
                                        text "【公理】":
                                            size 16
                                            color "#b8924a"
                                        for _a in _pf.get("axioms", []):
                                            text _a:
                                                size 15
                                                color "#c8c0b0"
                                                line_leading 20
                                        text "【推导】":
                                            size 16
                                            color "#b8924a"
                                        for _d in _pf.get("derivation", []):
                                            text _d:
                                                size 15
                                                color "#e8e0d0"
                                                line_leading 20
                                        if _pf.get("truth_table"):
                                            text "【真值表】":
                                                size 16
                                                color "#b8924a"
                                            $ _rows = _pf.get("truth_rows", [])
                                            for _r in _rows:
                                                hbox:
                                                    spacing 10
                                                    for _cell in _r.get("cells", []):
                                                        text str(_cell):
                                                            size 15
                                                            color "#c8c0b0"
                                                    $ _mk = _r.get("mark", "")
                                                    text _mk:
                                                        size 15
                                                        color ("#00ff00" if _mk.startswith("✅") else "#ff5555")
                                        null height 4
                                        ## ⚠ 2026-10-09：证明结束符 `∎`（U+220E）在项目全部 4 款
                                        ##   字体里**都缺字形** → 渲染成豆腐块。渲染层映射为
                                        ##   `■`（U+25A0，四款字体全有）。⛔ 数据不改。
                                        text "∴ {}".format(solution_proof_qed(_pf.get("conclusion", "∎"))):
                                            size 16
                                            color "#ffd700"
                        null height 8
                        if _cfg.get("reward_clue"):
                            $ _rt = rc_clue_title(_cfg["reward_clue"])
                            text "新线索已记入手帐：{}".format(_rt):
                                size 17
                                color "#a09588"
                button:
                    xalign 0.5
                    ysize 46
                    background Solid("#2a241c")
                    hover_background Solid("#3a352c")
                    action _rc_close
                    text ("继续" if _script_call else "返回手帐"):
                        xalign 0.5
                        yalign 0.5
                        size 22
                        color "#e8e0d0"
            else:
                # ---- 槽位：所需线索（依序） ----
                frame:
                    xsize 1080
                    background Solid("#1a140c")
                    padding (18, 16)
                    vbox:
                        spacing 10
                        text "所需线索（按序连成一条链）":
                            size 17
                            color "#8a8075"
                        hbox:
                            spacing 14
                            for _i, _cid in enumerate(_req):
                                $ _picked = _cid in _sel
                                $ _pos = _sel.index(_cid) + 1 if _picked else 0
                                $ _slot_txt = "○" if _pos == 0 else str(_pos)
                                $ _slot_col = "#6a8542" if _picked else "#6a6258"
                                $ _slot_title_col = "#c8bca8" if _picked else "#8a8075"
                                $ _slot_bg = Solid("#2a2520" if not _picked else "#3a4520")
                                frame:
                                    xsize 330
                                    ysize 68
                                    background _slot_bg
                                    padding (12, 8)
                                    hbox:
                                        spacing 10
                                        text _slot_txt:
                                            size 24
                                            color _slot_col
                                        text rc_clue_title(_cid):
                                            size 17
                                            color _slot_title_col

                # ---- 已选顺序（点击顺序即填入顺序） ----
                frame:
                    xsize 1080
                    background Solid("#1a140c")
                    padding (18, 12)
                    hbox:
                        spacing 8
                        text "已选：" size 17 color "#8a8075"
                        if not _sel:
                            text "（尚未选择线索）" size 17 color "#4a4438"
                        for _cid in _sel:
                            frame:
                                background Solid("#3a352c")
                                padding (10, 4)
                                text rc_clue_title(_cid):
                                    size 16
                                    color "#e8e0d0"

                # ---- 结果区 ----
                if _res is not None:
                    $ _res_bg = Solid("#1a1c14" if _res["success"] else "#1a140c")
                    frame:
                        xsize 1080
                        background _res_bg
                        padding (20, 16)
                        vbox:
                            spacing 8
                            if _res["success"]:
                                text "◎ 推演成立":
                                    size 19
                                    color "#6a8542"
                                text _res.get("conclusion", ""):
                                    size 20
                                    color "#e8e0d0"
                                    line_leading 30
                                if _res.get("reward_clue"):
                                    $ _rt2 = rc_clue_title(_res["reward_clue"])
                                    text "新线索已记入手帐：{}".format(_rt2):
                                        size 16
                                        color "#a09588"
                                if _res.get("reward_exp"):
                                    text "推理经验 +{}".format(_res["reward_exp"]):
                                        size 16
                                        color "#b8924a"
                            else:
                                text _res.get("message", "（似乎不对。）"):
                                    size 18
                                    color "#8a8075"
                                    line_leading 26

                # ---- 候选线索（点选 toggle） ----
                frame:
                    xsize 1080
                    ysize 170
                    background Solid("#1a140c")
                    padding (18, 14)
                    vbox:
                        spacing 10
                        text "从手帐中依序点选线索：" size 17 color "#8a8075"
                        hbox:
                            spacing 12
                            for _cid in _req:
                                $ _in = _cid in _sel
                                $ _in_txt = "已选" if _in else "未选"
                                $ _in_col = "#6a8542" if _in else "#6a6258"
                                $ _pick_bg = Solid("#2a2520" if not _in else "#3a5520")
                                button:
                                    xsize 330
                                    ysize 74
                                    background _pick_bg
                                    hover_background Solid("#3a3530")
                                    action Function(rc_toggle, _cid)
                                    padding (12, 8)
                                    vbox:
                                        spacing 4
                                        text rc_clue_title(_cid):
                                            size 17
                                            color "#e8e0d0"
                                        text _in_txt:
                                            size 14
                                            color _in_col

                # ---- 操作按钮 ----
                hbox:
                    spacing 16
                    xalign 0.5
                    $ _submit_ok = len(_sel) >= 2
                    $ _submit_bg = Solid("#3a5520") if _submit_ok else Solid("#2a2520")
                    button:
                        ysize 48
                        xsize 220
                        background _submit_bg
                        hover_background Solid("#4a6530")
                        action Function(rc_submit)
                        text "开始推理":
                            xalign 0.5
                            yalign 0.5
                            size 22
                            color "#e8e0d0"
                    button:
                        ysize 48
                        xsize 160
                        background Solid("#2a241c")
                        hover_background Solid("#3a352c")
                        action Function(rc_clear)
                        text "清空":
                            xalign 0.5
                            yalign 0.5
                            size 20
                            color "#a09588"

# ============================================================
# 新推理链通知（克制 toast：剧本触发器置位后显示）
# ============================================================

screen rc_toast():
    """「手帐里多了点东西」——三秒自动消失，不吸引注意。"""

    tag rc_toast
    zorder 300

    if store.rc_pending_notify:
        frame:
            xalign 0.5
            ypos 90
            background Solid("#14100cee")
            padding (26, 14)
            text "（手帐里，似乎多了什么东西。）":
                size 20
                color "#a09588"
        timer 3.0 action SetVariable("rc_pending_notify", False)
