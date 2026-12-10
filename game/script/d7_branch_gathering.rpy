# -*- coding: utf-8 -*-
# ============================================================================
# script/d7_branch_gathering.rpy —— D7 真分支（2026-10-10 · 第 3 个分支点）
# ----------------------------------------------------------------------------
# ⭐ 分支点：麦卡托「多谢大家在此聚集」正式开始演讲**之前**（`ch2_makkato_lecture` 内）
#   —— 玩家已经在靠后的位置坐下，离他开口还有一会儿
#      （2026-10-12 m05631③ 订正：原注「最后一排」系集会底＝会客厅之前的旧文案，
#        同批 `d7_church.rpy:113` 已改为「（我在靠后的位置坐下。）」）
#
# ★ 设计（延续 D4/D5 做法 · 判据 35dc）：
#   ① 玩家**明确选择** ② 选项**互斥** ③ 后续内容**不同**
#   ★ 措辞贴既有框架＝「**香月自己做什么**」
#   ★ 三条路**都汇回**演讲（⛔ 不破链——演讲是主线，⛔ 不可跳过）
#
# ★ 宪法纪律：
#   · C3 ⛔ 无计数  · C4 ⛔ 无机制词（⛔ 不预告演讲内容）
#   · C7 🔴 主线事实完全不动（三条都回演讲）
#   · C17 ⛔ 不替玩家推理
#
# ★ 素材（全部已核对存在）：
#   BG bg_hall／bg_corridor（2026-10-12 m05631③ 订正：集会底＝原作「一楼会客厅」L6584）
#   立绘 spr_kozuki
# ============================================================================

default d7_branch_path = None


# ===========================================================================
# [分支点] 演讲开始之前 —— 这一会儿做什么
# ===========================================================================
label d7_branch_point:
    pause 1.2
    "（人还在陆陆续续地进来。）"
    "（离他开口，还有一会儿。）"
    pause 1.5
    menu:
        "（就在这儿坐着，等他开口。）":
            $ d7_branch_path = "sit"
            jump d7_branch_sit
        "（出去走走。屋里太闷了。）":
            $ d7_branch_path = "out"
            jump d7_branch_out
        "（看看周围的人。）":
            $ d7_branch_path = "watch"
            jump d7_branch_watch
        # 🆕 2026-11-12 独立分支：不等演讲开场，趁人没注意先离席
        #   C6：四条都成立，⛔ 不判对错；C7：截断式，⛔ 不动主线事实（演讲照开）。
        #   🔴 C13：⛔ 结局不点破演讲内容（不泄露未达层）。
        "（不等了。趁人没注意，先离席。）":
            $ d7_branch_path = "leave"
            jump d7_branch_ending_leave


# ===========================================================================
# [路 1] 坐着等 —— 什么都不做
# ===========================================================================
label d7_branch_sit:
    pause 1.2
    "（我坐着。）"
    "（椅子很硬。）"
    pause 1.5
    "（前面几排的人，一个也没有回头。）"
    pause 2.0
    "（我就这样坐着，直到他开口。）"
    pause 1.5
    jump d7_branch_rejoin


# ===========================================================================
# [路 2] 出去走走
# ===========================================================================
label d7_branch_out:
    scene bg_corridor with dissolve
    pause 1.2
    "（我出去了。）"
    "（走廊里没有人。）"
    pause 1.5
    "（窗台上落了一层雪。）"
    pause 1.2
    menu:
        "（就在走廊上站一会儿。）":
            jump d7_branch_out_hall
        "（去看一眼日纱婆婆的房间。）":
            jump d7_branch_out_hisae


label d7_branch_out_hall:
    pause 1.5
    "（走廊比屋里冷。）"
    "（远处有人在说话，听不清。）"
    pause 2.0
    "（我站了一会儿，就回去了。）"
    pause 1.2
    jump d7_branch_rejoin


label d7_branch_out_hisae:
    scene bg_corridor with dissolve
    pause 1.2
    "（那扇门关着。）"
    pause 1.5
    # ⛔ 2026-10-12 m05631④ 下屏：原句「（门把手上还挂着那块布条。）」——悬空指代＋新造道具（布条全库仅 2 处，其一为地下监狱；原作零命中）；1:1 换注释保行号。
    pause 1.2
    "（我没有推门。）"
    pause 2.0
    "（门里没有声音。）"
    pause 1.5
    "（然后我回了会场。）"
    pause 1.2
    jump d7_branch_rejoin


# ===========================================================================
# [路 3] 看周围的人
# ===========================================================================
label d7_branch_watch:
    pause 1.2
    "（我往前面看。）"
    pause 1.5
    "（最前排坐着雾绘。）"
    "（她一直看着前面。）"
    pause 2.0
    "（旁边一排的人，坐得都很直。）"
    pause 1.5
    "（再往后，是菅彦先生。）"
    "（他坐得笔直，眼睛一直盯着前面。）"
    pause 2.0
    "（没有一个人在看别人。）"
    pause 1.5
    # ⭐ 二周目 meta：这一条也会「不知不觉」走到另一处
    if check_week2_unlocked():
        "（……）"
        pause 1.5
        "（我刚才在看什么？）"
        pause 2.0
        "（想不起来了。）"
        pause 1.5
    jump d7_branch_rejoin


# --- 🆕 独立结局：先离席（演讲开场前走了，这一稿没听到他说什么）---
#   语义：cost 型变体（同 d7_cost_skip——没听演讲⇒主线断）；
#     区别＝cost_skip 是「中途离席」、本稿是「开场前就走」，两稿不同路径。
#   🔴 C13：⛔ 不点破演讲内容；⛔ 不写「你错过了四把钥匙」这类机制话（C4）。
#   ⛔ 出席成立（既有旁白「出席者…和我，共六人」在前）⇒ 只是没听完，⛔ 不矛盾。
#   ⛔ 无新素材（走廊底 bg_corridor 已核对存在）。
label d7_branch_ending_leave:
    $ renpy.block_rollback()   # 回退边界：单向门
    scene bg_corridor with dissolve
    pause 1.5
    "（我趁人没注意，从侧门出去了。）"
    pause 1.5
    "（走廊里比屋里冷。）"
    pause 2.0
    "（我靠着墙站了一会儿，又走开。）"
    pause 1.5
    "（不知道过了多久，会客厅那头传来椅子挪动的声音。）"
    pause 2.0
    "（人散了。我没有再进去。）"
    pause 2.5
    scene black with fade
    pause 1.5
    "（那天他说了什么，我再没机会知道。）"
    $ play_sfx("book_close")
    pause 2.0
    scene black with fade
    $ register_bad_end("d7_gather_leave")
    $ _bad_ret = renpy.call_screen("bad_end_screen", bad_id="d7_gather_leave")
    if _bad_ret == "retry":
        scene bg_hall with dissolve
        show expression spr_fit_alpha("spr_tsujimura_01_ne") as spr_tsujimura at sprite_right
        show expression spr_fit_alpha("spr_sugihiko_01_ne") as spr_sugihiko at sprite_left
        jump d7_branch_point
    $ renpy.full_restart()
    return


# ===========================================================================
# 汇回主线（⛔ 三条都回演讲；⛔ 不改既有内容）
# ===========================================================================
# ⭐ 主线在 `call d7_branch_point` 之后自己继续（演讲正文）
#   ⇒ 本分支只 `return`，⛔ 不 jump（避免留悬空调用帧）
label d7_branch_rejoin:
    return