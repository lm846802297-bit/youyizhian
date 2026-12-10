# -*- coding: utf-8 -*-
# ============================================================================
# save_polish.rpy —— 存档／容错 5 项加固（2026-10-25 · task-2 · 零素材）
# ----------------------------------------------------------------------------
# 🔴 本文件所有结论都带引擎源码行号（SDK 8.5.3 实测，路径相对
#    C:\Renpy\renpy-8.5.3-sdk）——
#    ① renpy/exports/rollbackexports.py:29   def roll_forward_info()
#    ② renpy/exports/rollbackexports.py:103  def checkpoint(data=None, ...)
#    ③ renpy/rollback.py:723-734             RollbackLog.forward_info()（回放读回点）
#    ④ renpy/rollback.py:780-793             checkpoint(data) 把 data 写进 log 节点 forward
#    ⑤ renpy/rollback.py:1010                rollback 时 Forward(rb.context.current, rb.forward, …)
#    ⑥ renpy/exports/rollbackexports.py:144  def suspend_rollback(flag)
#    ⑦ renpy/rollback.py:797-803             suspend_checkpointing：挂起期 hard 被降级为 soft
#    ⑧ renpy/ast.py:1151-1152                run_callbacks(config.label_callbacks, name, abnormal)
#    ⑨ renpy/config.py:379                   label_callbacks = []
#    ⑩ renpy/loadsave.py:213-218             for i in config.save_json_callbacks: i(json)
#        renpy/loadsave.py:203-209            已有键 _save_name/_renpy_version/_version/
#                                             _game_runtime/_ctime
#        systems/autosave.rpy:142             项目已有的 extra_json={"chapter": …}
#
# ⚠️ 订正一条任务书里的说法（有源码取证，供主控决定是否采用）：
#    `config.after_load_callbacks` 在 8.5.3 **存在**——
#    renpy/common/00start.rpy:57 定义 `config.after_load_callbacks = [ ]`，
#    renpy/common/00start.rpy:116 在 `label _after_load` 里逐个调用。
#    本文件仍按任务书要求用 `config.label_callbacks` 实现「读档后回调」
#    （读档必经 `label _after_load`，所以 label 回调一定会被调用一次），
#    只把它当**兜底复位**的候选手段记录在此，⛔ 未额外注册。
#
# ⛔ 不含任何玩家面文字：本文件只有系统层代码，改文案的那 2 条在 gui.rpy 末尾。
# ⛔ 不改 systems/autosave.rpy（主控在改）、不改 script/、不改 tools/。
# ============================================================================

init python:

    SAVE_POLISH_VERSION = 1

    ## ------------------------------------------------------------------
    ## 2) 关键演出期锁回退（⛔ 不用 config.rollback_enabled = False ——
    ##    那是全局关，会连主菜单/存档界面的回退一起废掉；这里只挂起
    ##    检查点，回退会「跳过」这些演出段落，演出外的回退完全不受影响）
    ## ------------------------------------------------------------------
    ## 语义：进白名单 label 时挂起，离开（进任何非白名单 label，含
    ##        `_after_load`）时恢复 ⇒ 最坏情况是「早一点恢复」，绝不永久锁死。
    ##
    ## 🔴 闭包设计（35ur · 2026-10-25）——**锁必须覆盖整段演出，不能中途松手**：
    ##    旧实现只收 `e1_outro` / `e2_outro`（自带闭包的两种），把 `e4_close` /
    ##    `e_makkato_outro` **排除在外**，理由是它们内部 `call show_ending(...)`
    ##    ⇒ 进子 label 时回调会把锁放开（**fail-open**：不坏存档，但后半段可回退）。
    ##    ✅ 现改为「**把子 label 也收进白名单**」，于是整条链都在锁内：
    ##      · `e4_close`（d8_l4_reveal.rpy:1593）
    ##          → `call show_ending(layer=4)` → `call p24_crossfire_l4` → `jump ch3_epilogue`
    ##      · `e_makkato_outro`（d7_church.rpy:2245，另自带 block_rollback）
    ##          → `call show_ending(layer=2)` → `jump n3_end_forever`
    ##      ⇒ 叶子 `ch3_epilogue` / `n3_end_forever` ⛔ **不在**白名单 ＝ 回到正常剧情
    ##        即解锁（这是「不会永久锁死」的保证）。
    ##    · `show_ending`（systems/stage.rpy:880）是**共用**收尾屏（20 个调用点，全是
    ##      结局/失败结局）⇒ 收进来不会误锁正常剧情，只让「结束画面」本身不可回退。
    ##    · `p24_crossfire_l4` 是 e4_close 的**私有**后置回响（仅此一处 call）⇒ 一并锁。
    ##    ⚠️ 别再把「会 call 子 label 的演出」排除在外——那正是 fail-open 的来源；
    ##       要加就**连子 label 一起加**，并确认叶子是正常剧情 label。
    SAVE_POLISH_LOCK_LABELS = frozenset((
        "e1_outro",
        "e2_outro",
        "e4_close",
        "e_makkato_outro",
        "p24_crossfire_l4",
        "show_ending",
    ))

    _save_polish_last_label = ""

    def save_polish_lock():
        """进入关键演出：挂起回退检查点（依据 ⑥⑦）。"""
        renpy.suspend_rollback(True)

    def save_polish_unlock():
        """离开关键演出：恢复回退检查点。"""
        renpy.suspend_rollback(False)

    def save_polish_rollback_locked():
        """当前回退检查点是否处于挂起态。

        读的是**引擎权威字段** renpy.game.log.checkpointing_suspended
        （rollback.py:797 写入），不另建自维护状态——自建状态会随回滚
        一起回滚，跟引擎真实状态对不上。
        """
        try:
            return bool(renpy.game.log.checkpointing_suspended)
        except Exception:
            return False

    ## ------------------------------------------------------------------
    ## 1) 回滚重放不重掷：checkpoint(data) + roll_forward_info()
    ## ------------------------------------------------------------------
    def save_polish_stable(key, factory):
        """在 checkpoint 边界取一次值；回退重放时读回同一值，不重掷。

        用法（剧本 `python:` 块内，**一条交互边界一次**）：
            $ _d = save_polish_stable("ending_line", lambda: renpy.random.choice(POOL))
        `factory` 只在该语句第一次执行时调用；回退到这条语句再放行时，
        直接用存入 log 的 data（依据 ①③④⑤）⇒ 玩家反复回退看到的是同一句，
        堵住「回退刷随机结果」的口子。

        ⚠️ 契约：必须在 **python 块**（语句边界）里调用，
            ⛔ 不要在 screen 的 Function(...) 里调 —— checkpoint 要求
            「调用后当前语句不再与玩家交互」（rollbackexports.py:107-109）。
        """
        data = renpy.roll_forward_info()
        if isinstance(data, dict) and key in data:
            return data[key]

        value = factory()
        merged = dict(data) if isinstance(data, dict) else {}
        merged[key] = value
        renpy.checkpoint(data=merged)
        return value

    ## ------------------------------------------------------------------
    ## 4) 读档后回调：config.label_callbacks
    ## ------------------------------------------------------------------
    ## 引擎在**每次控制转移到 label** 时调用（⑧），参数 (name, abnormal)。
    ## 读档时引擎必然走 `label _after_load`（loadsave.py:638
    ## `log.unfreeze(roots, label="_after_load")`）⇒ 本回调读档后必被调一次，
    ## 这就是「读档后回调」的真等价物。
    ## 顺带做两件事：
    ##   a) 记住最近进入的 label（供 ⑩ 的 json 键 yyza_label，⛔ 不上玩家面）
    ##   b) 维护 ② 的回退锁：白名单内挂起、离开即恢复，`_after_load` 强制复位
    ##      （防玩家在锁定态存档 → 读档后回退被永久锁死）
    def _save_polish_on_label(name, abnormal):
        global _save_polish_last_label

        try:
            _save_polish_last_label = name
        except Exception:
            pass

        try:
            # 读档链实测（8.5.3 真机）：引擎先走 `label _after_load`
            # （00start.rpy:102），其末尾 `if renpy.has_label("after_load"):
            # jump expression "after_load"`（:139-140）——本项目在
            # systems/player_behavior.rpy:475 有自己的 `label after_load:`，
            # 所以回调会被调两次：名字分别是 `_after_load` 与 `after_load`。
            # ⇒ 判据用**去前导下划线**的归一名，两种写法都能命中。
            _norm = name.lstrip("_")
            want = (_norm in SAVE_POLISH_LOCK_LABELS) and (_norm != "after_load")
            if want != save_polish_rollback_locked():
                renpy.suspend_rollback(want)
            if _norm == "after_load":
                renpy.log("[save_polish] after load: rollback lock reset (locked=%r)"
                          % (save_polish_rollback_locked(),))
        except Exception:
            # 回调里任何异常都不许把剧本流程带崩（这是存档/读档路径）
            pass

    config.label_callbacks.append(_save_polish_on_label)

    ## ------------------------------------------------------------------
    ## 5) 存档 json 自定义键：config.save_json_callbacks
    ## ------------------------------------------------------------------
    ## ⚠️ 只加 yyza_ 前缀的**新**键，⛔ 不碰既有键：
    ##      _save_name/_renpy_version/_version/_game_runtime/_ctime（⑩）
    ## chapter 保持既有读取键；extra_json 若提供仍由引擎在回调后覆盖。
    ## 周目另写 yyza_week，不覆盖引擎的 _save_name。
    def _save_polish_json(json):
        try:
            json["yyza_meta_v"] = SAVE_POLISH_VERSION
            json["yyza_label"] = _save_polish_last_label or ""
            week = getattr(store, "week_count", 1)
            json["yyza_week"] = _WEEK_CN.get(week, "第{}周".format(week))
            chapter = getattr(store, "current_chapter", "")
            if chapter:
                json["chapter"] = chapter
        except Exception:
            pass

    config.save_json_callbacks.append(_save_polish_json)
