# -*- coding: utf-8 -*-
# logic_lesson_ui.rpy
# 逻辑课堂 UI（2026-12-19 落盘）
# ============================================================
# 讲义无角色（《逻辑学讲义》随时可查）；结业「木更津的挑战」
# 走 rc_graduation_from_notebook（reasoning_chain_triggers.rpy）。
# 练习静默判定（对/再想想，不计分、无分母——对齐铁律）。
# ============================================================

init python:
    # ---- 逻辑课堂面板状态（store 级）----
    store.ll_viewing = None          # 当前查看的课 ID
    store.ll_show_answer = False     # 是否已揭晓答案
    store.ll_result = None           # None / "ok" / "retry"
    store.ll_toast_pending = False   # 引导 toast 标记

    def ll_open(lid):
        """打开一课：记录当前课并解锁到该课（幂等）。"""
        store.ll_viewing = lid
        store.ll_show_answer = False
        store.ll_result = None
        if lid in LOGIC_LESSONS:
            logic_lesson_unlock(lid)

    def ll_prev(lid):
        """上一课 id；已是第0课返回 None。"""
        keys = list(LOGIC_LESSONS.keys())
        idx = keys.index(lid) if lid in keys else 0
        return keys[idx - 1] if idx > 0 else None

    def ll_quiz_check(lid, choice_idx):
        """静默判定：对→揭晓答案；错→仅提示「再想想」。不计数、不写统计。"""
        q = LOGIC_LESSONS.get(lid, {}).get("quiz", {})
        if str(q.get("answer", "")) == str(choice_idx):
            store.ll_show_answer = True
            store.ll_result = "ok"
        else:
            store.ll_result = "retry"

    def ll_bootstrap():
        """L2/L3 首次打开引导：置已见标记、解锁第0课、挂 toast。幂等。"""
        if not persistent.logic_lesson_booted:
            persistent.logic_lesson_booted = True
            logic_lesson_unlock("LG_00")
            store.ll_toast_pending = True

# ============================================================
# 逻辑课堂面板（讲义正文 / 例题 / 练习 / 末页挑战）
# ============================================================

screen logic_lesson_panel():
    """逻辑课堂：一课四区 + 上一课/下一课；末页为「木更津的挑战」。"""

    tag logic_panel
    modal True
    zorder 250

    key "K_ESCAPE" action Hide("logic_lesson_panel")

    $ _lid = store.ll_viewing or "LG_00"
    $ _cfg = LOGIC_LESSONS.get(_lid, {})
    $ _keys = list(LOGIC_LESSONS.keys())
    $ _idx = _keys.index(_lid) if _lid in _keys else 0
    $ _prev = _keys[_idx - 1] if _idx > 0 else None
    $ _next = _keys[_idx + 1] if _idx + 1 < len(_keys) else None
    $ _last = (_next is None)   # 末页

    add Solid("#0a0806ee")

    frame:
        xalign 0.5
        yalign 0.5
        xsize 1160
        ysize 700
        background Solid("#14100c")
        padding (40, 30)

        vbox:
            spacing 12

            # ---- 标题 & 关闭 ----
            hbox:
                xfill True
                text _cfg.get("title", "逻辑课堂"):
                    size 30
                    color "#e8e0d0"
                null width 24
                # 🔴 2026-10-10 修（宪法 C3 零分母）：原写
                #   `text "第{}/{}课".format(_idx + 1, len(_keys))`
                #   —— 「第 x / y 课」命中 §一·补2 b3.3 第①类（x/N 计数），
                #      暴露「共几课」＝总数/进度暴露。
                #   ⇒ **整行删除**，⛔ 不另补文本：
                #      `:84` 的 `_cfg.title` 已经显示课名（如「第0课 · 为什么需要逻辑学」），
                #      导航由下方上一课／下一课按钮承担 ⇒ ⛔ 不缺信息。
                #   ⚠️ 我第一版曾改为 `_keys[_idx]`——那是**内部 ID**（"LG_00"），
                #      会违四不（无开发者术语）⇒ 已撤回，改为不显示。
                null width 260
                textbutton "×" action Hide("logic_lesson_panel"):
                    style "nb_tab_btn"
                    text_size 30
                    xalign 1.0

            # ---- 概念 ----
            frame:
                xsize 1080
                background Solid("#1a140c")
                padding (18, 12)
                text _cfg.get("concept", ""):
                    size 16
                    color "#a09588"
                    line_leading 22

            # ---- 讲义正文（可滚动） ----
            frame:
                xsize 1080
                ysize 270
                background Solid("#1a1c14")
                padding (24, 18)
                viewport:
                    xsize 1032
                    ysize 234
                    scrollbars "vertical"
                    vbox:
                        spacing 7
                        for _line in _cfg.get("dialog", []):
                            text _line:
                                size 17
                                color "#d0c8b8"
                                line_leading 25

            # ---- 例题 ----
            frame:
                xsize 1080
                ysize 150
                background Solid("#1a140c")
                padding (18, 12)
                vbox:
                    spacing 5
                    text "【例题】":
                        size 15
                        color "#b8924a"
                    viewport:
                        xsize 1040
                        ysize 100
                        scrollbars "vertical"
                        vbox:
                            spacing 3
                            for _ex in _cfg.get("example", []):
                                text _ex:
                                    size 15
                                    color "#c8bca8"
                                    line_leading 22

            # ---- 练习（静默判定） ----
            $ _q = _cfg.get("quiz", {})
            if _q:
                frame:
                    xsize 1080
                    ysize 150
                    background Solid("#1a1c14")
                    padding (20, 14)
                    vbox:
                        spacing 6
                        text "【练习】":
                            size 15
                            color "#b8924a"
                        text _q.get("prompt", ""):
                            size 15
                            color "#e8e0d0"
                            line_leading 22
                        hbox:
                            spacing 10
                            for _i, _opt in enumerate(_q.get("options", []), 1):
                                button:
                                    xsize 250
                                    ysize 36
                                    background Solid("#2a241c")
                                    hover_background Solid("#3a352c")
                                    action Function(ll_quiz_check, _lid, _i)
                                    text "{}　{}".format(_i, _opt):
                                        xalign 0.5
                                        yalign 0.5
                                        size 15
                                        color "#c8bca8"
                        if store.ll_show_answer:
                            text "（{}）{}".format(_q.get("answer", ""), _q.get("explain", "")):
                                size 14
                                color "#6a8542"
                                line_leading 20
                        elif store.ll_result == "retry":
                            text "（再想想。）":
                                size 14
                                color "#8a8075"

            null height 2

            # ---- 底部导航 ----
            hbox:
                xfill True
                spacing 16
                if _prev:
                    textbutton "← 上一课" action Function(ll_open, _prev):
                        style "nb_tab_btn"
                else:
                    null width 140
                null width 280
                if _next:
                    textbutton "下一课 →" action Function(ll_open, _next):
                        style "nb_tab_btn"
                elif _last:
                    # 用独立交互暂时盖过讲义，返回时不跳过宿主剧情或手帐。
                    textbutton "木更津的挑战" action Function(renpy.call_in_new_context, "rc_graduation_from_notebook"):
                        style "nb_tab_btn"
                        text_color "#b8924a"

# ============================================================
# 逻辑课堂引导 toast（L3 首次打开时显示，三秒自动消失）
# ============================================================

screen ll_toast():
    """「手帐里多了本讲义」——克制提示，不吸引注意。"""

    tag ll_toast
    zorder 300

    if store.ll_toast_pending:
        frame:
            xalign 0.5
            ypos 90
            background Solid("#14100cee")
            padding (26, 14)
            text "（手帐里，多了一本《逻辑学讲义》。看不懂那些符号的话，可以翻一翻。）":
                size 20
                color "#a09588"
        timer 3.0 action SetVariable("ll_toast_pending", False)
