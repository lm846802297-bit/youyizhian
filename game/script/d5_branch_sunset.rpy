# -*- coding: utf-8 -*-
# ============================================================================
# script/d5_branch_sunset.rpy —— D5 真分支（2026-10-10 · 第 4 个分支点）
# ----------------------------------------------------------------------------
# ⭐ 分支点取证（原作台词**自己给的**空档）：
#   d5_makkato.rpy:246-249（夕颜房间）：
#       kozuki "……我们去湖那边吧。"
#       yugao "好的……不过，请你再等一下。**等到太阳落山为止**。"
#       kozuki "我会等的。然后……如果我等累了，我会来叫你。"
#       "（直到走出房间，我仍不明白自己的冲动言行目的何在。）"
#       jump d5_corridor_warning
#   ⇒ **香月有整个下午的空档**（等太阳落山）
#
# ★ 分类（主人要求）：
#   · **B 类｜对主线无影响**：在走廊等／在自己房间等 ⇒ 汇回 `d5_corridor_warning`
#   · **A 类｜不等了，自己去湖那边** ⇒ 🔴 **2026-10-10 汇回审计修正（P5）**：
#     ⚠️ 原头注释称「独立支线」，但 `d5_sunset_lake_end` **实际 `return` 汇回主线**
#     （⇒ 见文件末），⛔ 无 `record_ending`／`show_ending`／`full_restart`
#     ⇒ ✅ **口径订正为「B 类｜汇回」**（与走廊等／房间等同类）
#     ⭐ 且**已有下游回响**：`d5_makkato.rpy:361-364`（`d5_sunset_path == "lake"`
#       ⇒ 麦卡托「夕颜小姐让你等太阳落山，你没等住吧。」）
#     ⭐ 时间对照 ✅：本分支整体把时间推到**傍晚**，与主线
#       `d5_makkato.rpy:404`「是这一天傍晚四点过后的事」一致
#       （走廊等／房间等的回响「等了一下午？」亦同）
#
# ★ 设计（判据 35dc）：①玩家明确选择 ②互斥 ③内容不同 ④**都汇回**（B 类）
#   ⭐ 措辞贴既有框架＝「香月自己做什么」
#
# ★ 宪法：C3 无计数／C4 无机制词／**C7 主线事实完全不动**／C17 不代劳推理
#   ⭐ **最后一句话是既有的**（原作台词「如果我等累了，我会来叫你」）
#     ⇒ 分支正是从这句话**自然长出**的，⛔ 不是我硬加
#
# ★ 素材（全部已核对存在）：
#   bg_hall／bg_corridor／bg_room／bg_lake_dusk_09b   # 2026-10-12 m04769：撤 bg_lake_freeze_09c（原作湖未结冰）
# ============================================================================

default d5_sunset_path = None


# ===========================================================================
# [分支点] 夕颜说「等到太阳落山」之后 —— 这个下午做什么
# ===========================================================================
label d5_sunset_point:
    scene bg_corridor with dissolve
    pause 1.2
    "（我出了她的房间。）"
    "（离太阳落山，还有一整个下午。）"
    pause 1.5
    # ⭐ 既有台词的回响（⛔ 不改原文，只是叙述化——「如果我等累了，我会来叫你」）
    "（我说过，等累了会来叫她。）"
    pause 1.0
    menu:
        "（就在走廊上等。）":
            $ d5_sunset_path = "corridor"
            jump d5_sunset_corridor
        "（回自己房间等。）":
            $ d5_sunset_path = "room"
            jump d5_sunset_room
        "（不等了。我自己去湖那边。）":
            $ d5_sunset_path = "lake"
            jump d5_sunset_lake


# ===========================================================================
# [B 类] 在走廊上等 —— 汇回主线
# ===========================================================================
label d5_sunset_corridor:
    pause 1.2
    "（我靠着走廊的墙。）"
    "（窗外，太阳慢慢低下去。）"
    pause 2.0
    "（有人从我旁边过去，没有停。）"
    pause 1.5
    "（我一直站着，站到腿发麻。）"
    pause 2.0
    "（然后太阳落山了。）"
    pause 1.5
    jump d5_sunset_rejoin


# ===========================================================================
# [B 类] 回自己房间等 —— 汇回主线
# ===========================================================================
label d5_sunset_room:
    scene bg_room with dissolve
    pause 1.2
    "（我回了房间。）"
    "（坐在床边。）"
    pause 2.0
    "（房间里很静。）"
    "（窗外的光一寸一寸挪过去。）"
    pause 1.5
    "（我一直在看那道光。）"
    pause 2.0
    "（等它从墙上消失的时候，太阳已经落山了。）"
    pause 1.5
    jump d5_sunset_rejoin


# ===========================================================================
# [A 类] 不等了，自己去湖那边 —— ⭐ 独立支线（整个下午）
# ===========================================================================
label d5_sunset_lake:
    $ play_bg("ch2_lake_shore")
    $ play_sfx("wind")
    scene bg_lake_dusk_09b with dissolve
    pause 1.5
    "（我一个人去了湖边。）"
    "（太阳还高。）"
    pause 1.5
    "（湖面很平，平得像一面镜子。）"
    pause 2.0
    "（没有风的时候，这里静得不像话。）"
    pause 1.5
    menu:
        "（沿着岸边走一走。）":
            jump d5_sunset_lake_walk
        "（就坐在岸边等。）":
            jump d5_sunset_lake_sit


label d5_sunset_lake_walk:
    scene bg_lake_dusk_09b with dissolve
    pause 1.2
    "（我沿着岸边走。）"
    "（沿着岸边走到尽头，又走回来。）"
    pause 2.0
    "（雪地上只有一行脚印。）"
    pause 1.5
    "（尽头是栈桥。水面上泛着细碎的光。）"
    pause 2.0
    "（我站住了。）"
    pause 2.0
    "（天光越来越少，水面成了灰白色。）"
    pause 1.5
    jump d5_sunset_lake_end


label d5_sunset_lake_sit:
    scene bg_lake_dusk_09b with dissolve
    pause 1.2
    "（我在岸边坐下。）"
    "（雪是干的，不凉。）"
    pause 2.0
    "（太阳一点一点沉到山后面去。）"
    pause 1.5
    "（我一直没有动。）"
    pause 2.0
    "（湖面上的光，一点点收走了。）"
    pause 1.5
    jump d5_sunset_lake_end


label d5_sunset_lake_end:
    pause 1.2
    "（天色暗了。）"
    pause 1.5
    # 🆕 2026-11-12 独立分支：湖边独处后给一次态度选择——
    #   回城 ⇒ 保持现状（register_rejoin_trace 汇回主线）；
    #   不回去 ⇒ 🆕 独立结局 d5_sunset_stay（错过走廊遭遇 d5_corridor_warning，这一稿到此为止）。
    #   C6：两条都成立，⛔ 不判对错；C7：截断式，⛔ 不动主线事实。
    menu:
        "（天暗了，回城里去。）":
            jump d5_sunset_lake_back
        "（就待在这儿。不回去了。）":
            jump d5_sunset_ending_stay


# --- 回城（保持现状：汇回主线）---
label d5_sunset_lake_back:
    pause 1.2
    "（我站起来，往回走。）"
    pause 1.5
    "（身后湖面的光，已经收得差不多了。）"
    "（回城的路上没有灯，只有雪映着的一点天色。）"
    pause 1.5
    "（我踩着自己的影子，一步一步往城里走。）"
    pause 1.2
    scene black with fade
    $ register_rejoin_trace("d5_sunset_alone")
    return


# --- 🆕 独立结局：湖边滞留（错过走廊遭遇，这一稿到此为止）---
label d5_sunset_ending_stay:
    $ renpy.block_rollback()   # 回退边界：单向门（同 d4_snow_ending_* 口径）
    scene bg_lake_dusk_09b with dissolve
    pause 1.2
    "（我没有站起来。）"
    pause 1.5
    "（天彻底暗下去，湖面和夜融成一片。）"
    pause 2.0
    "（城里这个时候，大概已经开席了。）"
    pause 1.5
    "（可我没有动。）"
    pause 2.0
    scene black with fade
    pause 1.5
    "（……到这里，就断了。）"
    $ play_sfx("book_close")
    pause 2.0
    scene black with fade
    $ register_bad_end("d5_sunset_stay")
    $ _bad_ret = renpy.call_screen("bad_end_screen", bad_id="d5_sunset_stay")
    if _bad_ret == "retry":
        scene bg_lake_dusk_09b with dissolve
        jump d5_sunset_lake_end
    $ renpy.full_restart()
    return


# ===========================================================================
# 汇回主线（⛔ B 类两条都回同一处）
# ===========================================================================
# ⭐ 主线在 `call d5_sunset_point` 之后自己继续（`jump d5_corridor_warning`）
#   ⇒ 本分支只 `return`，⛔ 不 jump（避免留悬空调用帧）
label d5_sunset_rejoin:
    return