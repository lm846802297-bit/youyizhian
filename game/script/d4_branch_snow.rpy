# -*- coding: utf-8 -*-
# ============================================================================
# script/d4_branch_snow.rpy —— 「追出去」真分支（2026-10-10 · 主人方案；m13008 乙案：追不到人）
# ----------------------------------------------------------------------------
# ⭐ 设计（主人裁定）：
#   · 一周目：**自由分支**——追出去后有多种独立结局（坐在雪地里的人／迷失／死亡／新地点）
#     允许矛盾存在（玩家可操控香月）
#     ⭐ m13008 乙案：「坐在雪地里的人」只是雪地里的一个人，⛔ 不写「找到木更津」——
#       主线事实不变（该夜并未找到任何人），玩家见到的人是谁，不作裁定
#   · 二周目：**meta**——「不知不觉」又回到苍鸦城（是香月自己要回来实施后面的案件）
#
# ★ 分支点：`d4_sizuma.rpy` 的 `search_ossuary` 段末（木更津离开演出之后）
#   L1160「傍晚，木更津为入山苦修，离开了苍鸦城。」
#   L1164 call d4_kisarazu_leave（视频+CG）
#   ⇒ 玩家在「雪还在下」时选择：留在城里 / 追出去
#
# ★ 宪法纪律（逐条守）：
#   · C1 玩家不亲手杀人 —— 死亡结局为**环境致死**（冻/坠），⛔ 非玩家动手
#   · C3 零分母 —— ⛔ 不显示「已解锁 N 种走向」
#   · C4 四不 —— ⛔ 无机制词；分支本身不剧透（选择是中性的）
#   · C5 驳回走现象层 —— 支线内容为现象层
#   · C6 丙型永不裁定 —— 四条结局**都成立**，⛔ 无「对的路」
#   · C7 现象层不可改 —— 🔴 主线事实**完全不动**（支线结束即收场）
#   · C13 层门控 —— 支线⛔ 不解锁层认知
#   · C16 密室庄独立 —— ⛔ 不涉及
#   · C17 不代劳推理 —— ⛔ 不替玩家推理
#
# ★ 素材（全部已核对存在）：
#   BG  bg_birch_trail_night_snow_fog_75b/75c（雪夜白桦小径）
#       bg_birch_trail_dusk_snow_fog_75e / bg_birch_trail_fog_75d
#       bg_castle_ravens_36e / bg_gate_night_snow_11b
#   CG  cg_kisarazu_leave_01/02
#   立绘 spr_kisarazu_01 ＋ 8 表情差分；spr_kozuki（香月）
#   音效 wind / footsteps / heartbeat（SFX 表已有键）
# ============================================================================

# ---------------------------------------------------------------------------
# 分支状态（run state，随存档）
# ---------------------------------------------------------------------------
default d4_snow_path = None       # None / "stay" / "follow"
default d4_snow_step = 0          # 追出去段的进度（内部用，⛔ 不显示）


# ===========================================================================
# [S1] 分支点 —— 主人裁定：**当晚**给选择
# ===========================================================================
label d4_branch_point:
    scene bg_birch_trail_dusk_snow_fog_75e with dissolve
    pause 1.0
    "（雪还在下。）"
    "（他的脚印，正在被雪一点一点填平。）"
    pause 1.2
    "（再晚一点，就找不到了。）"
    pause 1.0
    menu:
        "（留在城里。还有事没做完。）":
            $ d4_snow_path = "stay"
            jump d4_branch_stay
        "（追出去。）":
            $ d4_snow_path = "follow"
            jump d4_snow_follow_start
        # 解锁二周目后，追脚印会回城，循灯仍可抵达原来的小屋。
        "（远处好像有灯光。过去看看。）" if check_week2_unlocked():
            $ d4_snow_path = "follow"
            $ d4_snow_step = 1
            jump d4_snow_ending_newplace
    return


# ===========================================================================
# [分支 A] 留下 —— 回到原主线（⛔ 零改动）
# ===========================================================================
label d4_branch_stay:
    scene bg_castle_ravens_36e with dissolve
    pause 1.0
    "（我在门里站着，一直站到那行脚印看不见。）"
    pause 1.2
    "（然后我转过身，回屋里去。）"
    "（还有事没做完。）"
    pause 1.0
    scene black with fade
    return


# ===========================================================================
# [分支 B] 追出去 —— 真分支（一周目自由 / 二周目 meta）
# ===========================================================================
label d4_snow_follow_start:
    $ play_bg("d4_kisarazu_leave")          # 复用木更津离开同曲（Leaving Home）
    $ play_sfx("wind")
    scene bg_birch_trail_night_snow_fog_75b with fade
    pause 1.2
    "（雪落进领子里，很凉。）"
    "（我顺着脚印走。走了很久。）"
    pause 1.5

    # ⭐ 二周目 meta 先声：玩家会「不知不觉」走回来 —— 但一周目不出现
    if check_week2_unlocked():
        jump d4_snow_meta_first
    jump d4_snow_layer1


# --- 一周目：第一层选择（追法）---
label d4_snow_layer1:
    scene bg_birch_trail_fog_75d with dissolve
    pause 1.0
    "（前面分开了两条。）"
    "（一边是脚印。一边是山脊上一条更窄的路。）"
    pause 1.2
    menu:
        "（跟着脚印走。）":
            $ d4_snow_step = 1
            jump d4_snow_layer2_footprint
        "（抄山脊那条近路。）":
            $ d4_snow_step = 2
            jump d4_snow_layer2_ridge
        "（回头看。也许该回去。）":
            $ d4_snow_step = 0
            jump d4_snow_turn_back


# --- 第二层：沿脚印（那一夜的线）---
label d4_snow_layer2_footprint:
    scene bg_birch_trail_night_snow_fog_75c with dissolve
    pause 1.2
    "（脚印越走越浅。）"
    "（有一段，几乎断了。）"
    pause 1.2
    menu:
        "（脚印走到这里就没了。）":
            jump d4_snow_ending_found
        "（停下来，听一听。）":
            jump d4_snow_ending_found
        "（我总觉得，后面有人。）":
            jump d4_snow_ending_killed
        "（那边好像有灯光。）":
            jump d4_snow_ending_newplace


# --- 第二层：抄山脊（迷失/死亡线）---
label d4_snow_layer2_ridge:
    scene cg_snow_ridge_path with dissolve
    $ unlock_cg("cg_snow_ridge_path")
    pause 1.2
    "（山脊上风更大。）"
    "（脚下的雪，踩下去是空的。）"
    pause 1.2
    menu:
        "（不管了，继续往前。）":
            jump d4_snow_ending_death
        "（找个地方避一避。）":
            jump d4_snow_ending_lost


# --- 「回头」→ 一圈之后回到城里（一周目也允许）---
label d4_snow_turn_back:
    scene bg_castle_ravens_36e with dissolve
    pause 1.2
    "（我往回走。）"
    "（走回去的路，比来时短。）"
    pause 1.0
    scene black with fade
    return


# ===========================================================================
# [S3] 四个结局（一周目自由 · 都成立 · ⛔ 无对的路）
# ===========================================================================

# --- B1 雪地里坐着一个人（m13008 乙案：不是木更津——⛔ 不写「找到他」）---
label d4_snow_ending_found:
    scene cg_snow_seated_figure with dissolve
    $ unlock_cg("cg_snow_seated_figure")
    pause 1.5
    "（雪地里坐着一个人。）"
    pause 1.0
    "（风里像是有声音。我听不清。）"
    pause 1.0
    "（他没有回头。）"
    "（我也没有说话。）"
    pause 1.5
    "（我坐在那里，看着前面只有雪。）"
    pause 1.2
    "（他一直在看前面。前面只有雪。）"
    pause 1.5
    # ⭐ [加深走向 · 2026-10-10] 那一夜之后给「说不说真话」的选择
    #   ⭐ 贴「叙述者＝主谋」：「选择隐瞒」正是主谋的行为（但⛔ 不点破）
    #   ⛔ C7：无论选什么，主线事实不动；两条都回主线
    menu:
        "（我把那件事说了。）":
            jump d4_snow_found_tell
        "（我什么都没说。）":
            jump d4_snow_found_keep


# --- 那一夜·把话说出口 ---
label d4_snow_found_tell:
    pause 1.0
    "（我把那件事说了。）"
    pause 1.5
    "（他很久没有说话。）"
    pause 2.0
    "（雪把他的话盖住了。我只听见最后几个字。）"
    pause 1.5
    "（他站了起来。）"
    pause 1.2
    "（我没有问他要去哪里。）"
    pause 1.5
    "（雪地上只剩我一串脚印。）"
    pause 1.2
    "（后来，我在城门边等到了天亮。）"
    pause 1.5
    scene black with fade
    $ register_rejoin_trace("d4_snow_found")
    jump d4_snow_after_ending_found


# --- 那一夜·什么都不说 ---
label d4_snow_found_keep:
    pause 1.0
    "（我什么都没说。）"
    pause 1.5
    "（他在雪里坐着。）"
    "（我在他旁边坐着。）"
    pause 2.0
    "（那件事，就留在我这里。）"
    pause 1.5
    "（天快亮的时候，他站了起来。）"
    pause 1.2
    "（他朝山里去，没有再回头。）"
    pause 1.5
    "（后来，谁也没有提刚才。）"
    pause 1.5
    "（后来，我在城门边等到了天亮。）"
    pause 1.5
    scene black with fade
    $ register_rejoin_trace("d4_snow_found")
    jump d4_snow_after_ending_found


# --- 那一夜之后：回主线（⛔ 不改既有内容；m13008 乙案：追不到人）---
label d4_snow_after_ending_found:
    "（——那一夜之后，山里只剩下雪。）"
    pause 1.2
    "（天亮的时候，我回了城。山里的路，走不通了。）"
    pause 1.5
    scene black with fade
    return


# --- B5 新地点：跟着灯光走（主人最初列的四选项之一）---
#   ⭐ 设计：雪夜里的一间小屋 → 里面有东西（⛔ 不点破是什么，守 C4）
label d4_snow_ending_newplace:
    scene cg_snow_cabin_interior with dissolve
    $ unlock_cg("cg_snow_cabin_interior")
    pause 1.5
    "（那是一间小屋。门虚掩着。）"
    pause 1.2
    "（我从门缝里往里看。）"
    pause 1.5
    "（里面有人住过。）"
    "（灶灰底下，还有一点红。）"
    pause 1.5
    "（桌上放着一只旧杯子。）"
    "（杯底有一圈干了的水痕。）"
    pause 2.0
    "（这里离城不远。）"
    pause 1.2
    "（可这几天，没有一个人提过它。）"
    pause 2.0
    "（我在门口坐了很久。）"
    pause 1.5

    # 🔴 2026-10-13 新增：《鸦》DLC（野户村篇）入口（主人 m13274 指派）。
    #   ⭐ 为什么设在这里：这一支路本来就是「雪夜里的一间小屋 → 里面有东西」，
    #     而「门后头通到哪里」原作没写 ⇒ 正好当作独立内容的口。
    #   ⭐ 零门禁改动：本支路的 `register_rejoin_trace("d4_snow_newplace")`
    #     与 `return` 都**留在原地**（选「不进」即完全走原路），
    #     故 `check_branch_d4_snow.py` 的 `_rejoin_keys == {d4_snow_found,
    #     d4_snow_newplace, d4_snow_meta}` 断言与 `check_bad_end_handling.py`
    #     的 REJOIN 表第 3 项均不受影响。
    #   ⛔ 进门即不回头（见设计文档 §二）——DLC 有独立终局，⛔ 不回到主线。
    menu:
        "（推门进去。）":
            $ renpy.block_rollback()
            jump nohu_main
        "（在门口坐到天亮，然后回去。）":
            pass

    pause 1.5
    "（天亮了，我才走回去。）"
    pause 1.5
    scene black with fade
    $ register_rejoin_trace("d4_snow_newplace")
    return


# --- B4 被凶手杀死（主人要求 · 2026-10-10）---
#   纪律（照抄 n4_killed_outro 五条）：
#     ① 仅存于本失败周目 ② ⛔ **不点破真凶**（只给看不清的人影）
#     ③ ⛔ 不弹窗解释 ④ 🔴 **⛔ 不调 record_ending / ⛔ 不占任何 E 槽位**
#        （2026-10-11 主人裁定 A：原写 record_ending(1) ⇒ 污染 achieved_endings／
#          max_layer_ever／ending-E1 槽位 ⇒ 玩家面误报「〔E1〕演出说」。
#          现改走独立键 register_bad_end，判据 35dw）
#     ⑤ ⛔ 不污染正典 11 具尸体
#   ⭐ 2026-10-11 主人裁定 B：**补当场收尾屏**（原先只 call show_ending＝纯记账 label，
#      玩家看不到任何终局文案与按钮就黑屏回标题）＋「〔返回选择点〕」精确跳回本层岔口。
#   ⚠️ 原注释「D4 时点玩家最多到 L3」**有误**（实测该时点 store.layer 只到 1）——已删。
label d4_snow_ending_killed:
    $ renpy.block_rollback()   # 回退边界：单向门（同 d4_sizuma.rpy:1516 口径）
    scene bg_birch_trail_night_snow_fog_75c with dissolve
    pause 1.2
    "（我停下来。）"
    "（雪落在树枝上的声音，很轻。）"
    pause 1.2
    $ play_sfx("footsteps")
    "（——有脚步。）"
    pause 1.0
    "（就在我后面。不远。）"
    pause 1.5
    "（我回过头。）"
    pause 1.2
    scene cg_snow_shadow_figure with dissolve
    $ unlock_cg("cg_snow_shadow_figure")
    pause 1.5
    "（树影里站着一个人。雪太大，看不清脸。）"
    pause 1.5
    "（那个人没有动。我也没有动。）"
    pause 1.2
    "（城里的人，我一个也没告诉。）"
    pause 1.5
    $ play_sfx("heartbeat")
    "（他是怎么知道我在这儿？）"
    pause 1.5
    scene black with dissolve
    pause 2.0
    "（雪落在脸上，不凉了。）"
    pause 2.5
    scene black with fade
    pause 1.5
    "（……到这里，就断了。）"
    $ play_sfx("book_close")
    pause 2.0
    scene black with fade
    $ register_bad_end("d4_snow_killed")
    $ _bad_ret = renpy.call_screen("bad_end_screen", bad_id="d4_snow_killed")
    if _bad_ret == "retry":
        jump d4_snow_layer2_footprint
    $ renpy.full_restart()
    return


# --- B2 迷失 ---
label d4_snow_ending_lost:
    scene bg_birch_trail_night_snow_fog_75c with dissolve
    pause 1.5
    "（我躲在一块石头后面。）"
    "（风小了一点。）"
    pause 1.2
    "（等我再站起来的时候，脚印已经完全没有了。）"
    pause 1.5
    "（我朝着一个方向走。走了很久。）"
    "（树还是那些树。雪还是那些雪。）"
    pause 1.5
    "（天亮了。）"
    pause 1.2
    # ⭐ 2026-10-29 挂 CG：此处才是「重复到分不清」的落点——
    #   原文接着「我不知道自己在什么地方」，画面职能＝每个方向都一模一样（⛔ 无路/无脚印/无地标）。
    scene cg_snow_lost_forest with dissolve
    $ unlock_cg("cg_snow_lost_forest")
    pause 1.5
    "（我不知道自己在什么地方。）"
    pause 2.0
    scene black with fade
    $ register_bad_end("d4_snow_lost")
    $ _bad_ret = renpy.call_screen("bad_end_screen", bad_id="d4_snow_lost")
    if _bad_ret == "retry":
        jump d4_snow_layer2_ridge
    $ renpy.full_restart()
    return


# --- B3 死亡 ---
label d4_snow_ending_death:
    scene bg_birch_trail_night_snow_fog_75c with dissolve
    pause 1.2
    "（雪比刚才大了。）"
    "（脚已经没有知觉了。）"
    pause 1.2
    $ play_sfx("heartbeat")
    "（我想停一下。）"
    "（可停下来会更冷。）"
    pause 1.5
    "（我又走了几步。）"
    pause 1.2
    "（然后我就坐下了。）"
    pause 2.0
    # ⭐ 2026-10-29 挂 CG：环境致死（C1），画面＝仰视落雪＋视野收窄，⛔ 无人体/无血。
    scene cg_snow_falling_face_up with dissolve
    $ unlock_cg("cg_snow_falling_face_up")
    pause 1.5
    "（雪落在脸上，不凉了。）"
    pause 2.5
    scene black with fade
    pause 1.5
    "（……到这里，就断了。）"
    $ play_sfx("book_close")
    pause 2.0
    scene black with fade
    $ register_bad_end("d4_snow_death")
    $ _bad_ret = renpy.call_screen("bad_end_screen", bad_id="d4_snow_death")
    if _bad_ret == "retry":
        jump d4_snow_layer2_ridge
    $ renpy.full_restart()
    return


# ===========================================================================
# [S2·meta] 二周目：大部分选择最后都会回到苍鸦城（玩家不知道为什么）
#   ⭐ 真相：是香月自己的选择——他要实施后面的案件
#   ⛔ 不点破（C4 不剧透）；玩家只感到「不对劲」
# ===========================================================================
label d4_snow_meta_first:  # 2026-10-12 m13008：found 路 meta——追不到人，只追到自己
    scene bg_birch_trail_night_snow_fog_75b with fade
    pause 1.2
    "（我顺着脚印走。）"
    "（走了很久。）"
    pause 1.5
    "（前面的雪，好像浅了一些。）"
    pause 1.2
    "（我继续走。）"
    pause 1.5
    scene bg_castle_ravens_36e with dissolve
    pause 2.0
    "（——城门。）"
    pause 1.5
    "（我站在城门前。）"
    pause 1.2
    "（我什么时候回来的？）"
    pause 2.0
    "（……我明明一直在往前走。）"
    pause 1.5
    "（身后没有脚印。）"
    pause 2.5
    scene black with fade
    pause 1.5
    "（天亮的时候，我已经站在城门前。）"
    $ register_rejoin_trace("d4_snow_meta")  # 2026-10-12 m05631①：本段回汇须留痕（手帐【绕远的路】；与 memory_chamber 的 _rejoin_names 双向同步）
    return


# ===========================================================================
# 说明：支线走完后**return 回主线**
# ===========================================================================
# ⭐ 主线在 `call d4_branch_point` 之后自己会继续：
#      call ff_d4
#      if in_investigation_window(): jump search_hub
#      jump ch02_start
#   ⛔ 故此处**不复制**那两个调用——支线 return 即可，避免重复执行 ff_d4。
#   ⛔ 死亡/迷失结局走 `renpy.full_restart()`，⛔ 不 return（游戏就此收场）。