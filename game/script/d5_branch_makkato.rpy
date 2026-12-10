# -*- coding: utf-8 -*-
# ============================================================================
# script/d5_branch_makkato.rpy —— D5 真分支（2026-10-10 · 第 2 个分支点）
# ----------------------------------------------------------------------------
# ⭐ 设计（延续 D4 雪夜的做法）：
#   · 分支点：麦卡托「华丽地一甩斗篷上楼去了」之后
#     —— 香月独自站在玄关，有**半天空档**（麦卡托说「等会儿我会来问候大家」）
#   · 玩家**明确选择**：这半天做什么（互斥）
#   · 三条路**都汇回** `ch2_makkato_talk`（⛔ 不破链）
#
# ★ 主人裁定的框架（35dc）：
#   ① 玩家明确选择 ② 选项互斥 ③ 后续内容不同（⛔ 非「只追加 1 句旁白」）
#   ★ 措辞贴**既有选择框架**＝「**香月自己做什么**」（⛔ 非「跟谁走」）
#   ★ 一周目自由（可有独立结局）／二周目 meta（趋向回城）
#
# ★ 宪法纪律：
#   · C4 ⛔ 无机制词；选择文案中性
#   · C3 ⛔ 无计数
#   · C7 🔴 主线事实完全不动（三条都回主线）
#   · C17 ⛔ 不替玩家推理（三条都不给结论）
#
# ★ 素材（全部已核对存在）：
#   BG  bg_gate_noon_11d（门前）／bg_hall／bg_corridor／bg_storage_room
#       bg_lake（湖·栈桥·小船，与主线湖心段同图）／bg_castle_ravens_36e   # 2026-10-12 m04769：撤「结冰的湖」（原作同日湖面为水 L5848/L5850）
#   立绘 spr_kozuki（香月）／spr_makkato_01
# ============================================================================

default d5_branch_path = None       # None / "tail" / "lake" / "wait"
default d5_makkato_go = False


# ===========================================================================
# [分支点] 麦卡托上楼之后 —— 这半天做什么
# ===========================================================================
label d5_branch_point:
    scene bg_gate_noon_11d with dissolve
    pause 1.2
    "（雪停了。）"
    "（他上楼之后，玄关一下子静下来。）"
    pause 1.5
    "（他说过，等会儿会来问候大家。）"
    pause 1.0
    menu:
        "（跟上楼去。他刚才那副样子，我要再看看。）":
            $ d5_branch_path = "tail"
            jump d5_branch_tail
        "（去湖边看看。风停了。）":
            $ d5_branch_path = "lake"
            jump d5_branch_lake
        "（留在原地。就在这儿站一会儿。）":
            $ d5_branch_path = "wait"
            jump d5_branch_wait


# ===========================================================================
# [路 1] 跟上楼 —— 观察麦卡托（贴「他一个新来的人却像在自家」）
# ===========================================================================
label d5_branch_tail:
    scene bg_corridor with dissolve
    pause 1.2
    "（我上了楼。）"
    "（走廊里没有人。）"
    pause 1.2
    # ⭐ 二周目 meta：这一条也会「不知不觉」变成另一件事
    if check_week2_unlocked():
        $ play_sfx("footsteps")
        "（走到一半，我停下来了。）"
        pause 1.5
        "（我为什么会在这儿？）"
        pause 2.0
        "（……想不起来了。）"
        pause 1.5
        jump d5_branch_rejoin
    # 一周目
    # ⭐ 2026-10-29 挂 CG：只给走廊与门缝的暗，⛔ 不画房间内部、⛔ 不画桌上那张纸（剧透）。
    scene cg_door_ajar_corridor with dissolve
    $ unlock_cg("cg_door_ajar_corridor")
    pause 1.2
    "（有一扇门开着一条缝。）"
    pause 1.2
    "（里面没有声音。）"
    pause 1.5
    menu:
        "（推门看看。）":
            jump d5_branch_tail_enter
        "（算了，这不是我该做的事。）":
            jump d5_branch_tail_back


label d5_branch_tail_enter:
    scene bg_corridor with dissolve
    pause 1.2
    "（我推开门。）"
    pause 1.0
    "（房间里没有人。）"
    "（桌上摊着一张纸。）"
    pause 1.5
    "（上面是几行字。字迹很小。）"
    pause 2.0
    "（门在我身后响了一声。）"
    pause 1.2
    "（我退出去，把门带上了。）"
    pause 1.5
    jump d5_branch_rejoin


label d5_branch_tail_back:
    pause 1.2
    "（我把手收回来。）"
    "（走廊里还是没有人。）"
    pause 1.5
    # 🆕 2026-11-12 扩分第二批：收回手之后给一次态度选择——
    #   下楼 ⇒ 保持现状（汇回主线）；就站在走廊不下去 ⇒ 🆕 独立结局 d5_makkato_hall。
    #   C13：⛔ 不点破字条内容（那是主线物证）；C6：⛔ 不判对错。
    menu:
        "（我下了楼。）":
            jump d5_makkato_go_on_down
        "（就站在走廊上。不下去。）":
            jump d5_makkato_ending_hall
    pause 1.2
    jump d5_branch_rejoin


# --- 🆕 2026-11-13 扩分第二批·补后续：下楼（收回手站过之后，这一稿接着下楼）---
label d5_makkato_go_on_down:
    $ d5_makkato_go = True   # [go_on 前进档 · 2026-11-13] 状态变量：本分支后续被主线回响读取（判据 35do）
    pause 1.2
    "（我最后看了一眼走廊尽头那扇门。）"
    "（门把手的凉意，还留在掌心。）"
    "（还是想不起来自己为什么上来。）"
    pause 2.0
    "（可身体记得路。）"
    "（我顺着楼梯往下走，一级，一级。）"
    "（木阶比来时响。）"
    pause 2.0
    "（玄关那边的声音，一点一点近了。）"
    pause 1.2
    jump d5_branch_rejoin


# --- 🆕 独立结局：停在走廊（停在空白记忆处，不看那张字条，这一稿到此为止）---
label d5_makkato_ending_hall:
    $ renpy.block_rollback()   # 回退边界：单向门
    scene black with fade
    pause 1.5
    "（我没有下楼。）"
    pause 1.5
    "（我为什么上来的——还是想不起来。）"
    pause 2.0
    "（走廊尽头那扇门，还开着一条缝。）"
    pause 2.0
    "（我背对着它站着。）"
    pause 2.0
    "（玄关那边的声音，离得很远。）"
    pause 2.0
    scene black with fade
    pause 1.5
    "（……到这里，就断了。）"
    $ play_sfx("book_close")
    pause 2.0
    scene black with fade
    $ register_bad_end("d5_makkato_hall")
    $ _bad_ret = renpy.call_screen("bad_end_screen", bad_id="d5_makkato_hall")
    if _bad_ret == "retry":
        scene cg_door_ajar_corridor with dissolve
        jump d5_branch_tail_back
    $ renpy.full_restart()
    return


# ===========================================================================
# [路 2] 去湖边 —— 独处（⛔ 2026-10-12 m04769：原作湖未结冰，全链改水面）
# ===========================================================================
label d5_branch_lake:
    $ play_bg("ch2_lake_shore")
    $ play_sfx("wind")
    scene bg_lake with dissolve
    pause 1.5
    "（湖面平得像一面镜子。）"
    "（风停了，水上没有一点波纹。）"
    pause 2.0
    "（我没有走近。）"
    pause 1.2
    "（从水面上过来的风，比城里冷得多。）"
    pause 1.5
    menu:
        "（走近一点，看看岸边。）":
            jump d5_branch_lake_boat
        "（就在岸边站着。）":
            jump d5_branch_lake_shore


label d5_branch_lake_boat:
    pause 1.2
    "（我走到栈桥前。）"
    # ⭐ 2026-10-29 挂 CG：本文件 46 句台词、零 CG。原文「湖面平得像一面镜子」「几艘小船系在木桩上」
    #   ⚠️ m04769：原作湖**未结冰** ⇒ 图必须是水面（有倒影），⛔ 不是冰面。
    scene cg_lake_still_boats_snow with dissolve
    $ unlock_cg("cg_lake_still_boats_snow")
    pause 1.5
    "（几艘小船系在木桩上。）"
    pause 1.5
    "（船板上落了薄薄一层雪。）"
    pause 1.5
    "（我看了很久。）"
    pause 1.5
    "（我往回走。）"
    pause 1.2
    jump d5_branch_rejoin


label d5_branch_lake_shore:
    pause 1.2
    "（我站在岸边。）"
    "（风一直吹。）"
    pause 1.5
    "（这几天的事，一件一件在我脑子里过去。）"
    pause 1.2
    "（我什么都没想明白。）"
    pause 1.5
    "（我往回走。）"
    pause 1.2
    jump d5_branch_rejoin


# ===========================================================================
# [路 3] 留在原地 —— 不动（贴「主谋：什么都不做也是一种做」）
# ===========================================================================
label d5_branch_wait:
    scene bg_gate_noon_11d with dissolve
    pause 1.5
    "（我就站在玄关。）"
    "（没有动。）"
    pause 2.0
    # ⭐ 2026-10-29 挂 CG：两行并排、无人、无第三行——「什么都不做」的视觉化。
    scene cg_two_footprint_lines_snow with dissolve
    $ unlock_cg("cg_two_footprint_lines_snow")
    pause 1.5
    "（雪地上有两行脚印。）"
    "（一行是他的。一行是我的。）"
    pause 2.0
    "（等风把这两行都填平，我就走。）"
    pause 1.5
    "（后来风把这两行都填平了。）"
    pause 1.2
    jump d5_branch_rejoin


# ===========================================================================
# 汇回主线（⛔ 三条都回同一点；⛔ 不改既有内容）
# ===========================================================================
# ⭐ 主线在 `call d5_branch_point` 之后自己继续（jump ch2_makkato_talk）
#   ⇒ 本分支只 `return`，⛔ 不 jump（避免留悬空调用帧）
label d5_branch_rejoin:
    return

