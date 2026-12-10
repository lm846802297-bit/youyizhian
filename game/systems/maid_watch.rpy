#=============================================================================
# systems/maid_watch.rpy — 「她察觉到有人在看她」隐藏灭口线
#-----------------------------------------------------------------------------
# 设计：非推理节点的隐藏分支。玩家在前两天对家政妇日纱的三次回应
#   累积成 store.maid_attention。普通玩家视若无睹（+0），照常通关；
#   反复只留意她、几乎不亲近其他人的玩家会在第三日开始前触发灭口线。
#
# 不剧透纪律：
#   · 埋点伪装成普通寒暄（"辛苦您了"/"点点头"），不写"她很可疑"；
#   · 死了也不弹窗解释"因为你发现了她是凶手"——只给结果，留谜；
#   · 阈值高（>=3），一周目随手点"点点头"的玩家根本碰不到；
#   · 真凶=日纱=绢代，本结局不指认、不点破，只是"你死于被她察觉"。
#
# 接入：
#   · 埋点：d1_arrival 第一次回应、d2 双胞胎离场、d2 晚餐通知前共三处。
#   · 检查：d3_start 开头调用 maid_watched()，满足隐藏条件时跳 maid_kill。
#   · 灭口场景收束时留下 maid_watched 历史标记，并登记独立失败结局；读取侧只在
#     真正达成 L4 后显示该标记。⛔ 不调用 record_ending(4)，因而不会提前解锁 L4。
#=============================================================================

init -1 python:
    # 触发画像（主人 2026-10-02 最终版）：不是"你对她客气过几次"，而是——
    #   你**一屋子人谁都不搭理，眼睛却反复只黏在那个家政妇身上**。
    # 真正会被她（宅子里的"眼睛"）察觉的，正是这种反常的孤立注视；
    #   对谁都客客气气的礼貌客，哪怕顺便也对她道辛苦，她不会在意——宅子里多的是这样的人。
    # 判定＝两维度叠加：
    #   维度一 maid_attention>=3：你三次都盯她（d1道辛苦 / d2回头看背影 / d2门口多问，三点全中）；
    #   维度二 others_warmed<=1 ：到 d3 检查点为止，你对别人几乎没靠近过（四个温度 flag 至多中一个）。
    # 为什么 others 只算这四个：检查点在 d3_start，"关心雾绘/菅彦"两处温度点在 d3 后半段
    #   才发生，此刻尚未生效；故只算 d1+d2 能拿到的木更津/辻村/双胞胎/夕颜四个。
    # 天然互斥：d1"道辛苦"与"追上木更津"三选一；d2"回头看她"与"对孩子挥手"三选一
    #   ——选了盯她的人，这两个温度 flag 自然拿不到。
    def maid_watched():
        watched = getattr(store, "maid_attention", 0) >= 3
        others_warmed = sum([
            getattr(store, "walked_with_kisarazu", False),  # d1 追上木更津
            getattr(store, "greeted_tsujimura", False),     # d1 对辻村挥手
            getattr(store, "waved_at_twins", False),        # d2 对双胞胎挥手
            getattr(store, "talked_to_yugao", False),       # d2 对夕颜多说一句
        ])
        return watched and others_warmed <= 1

label maid_kill:
    $ renpy.block_rollback()
    # 声音设计：先抽空（sound_absence），只留极轻心跳——恐惧峰值前不加一声响，
    #   只让你听见自己的心跳和门外那串拖鞋。最后黑场才淡入钢琴恐怖收尾。
    $ sound_absence(keep="heartbeat", fade=1.2, mono_volume=0.2)
    scene black with fade
    pause 2.5
    "那天夜里，我被一点很轻的声音弄醒。"
    pause 1.2
    # 拖鞋蹭过走廊地板（用室内脚步，轻、断续）
    $ play_sfx("footsteps")
    "不是风。是拖鞋蹭过走廊地板的声音，在我门口停住了。"
    pause 1.5
    "我想坐起来。"
    pause 1.2
    # 门轴极轻一响＝门没锁、被轻轻推开
    $ play_sfx("door_creak")
    "——门没锁。"
    pause 2.0
    scene black
    pause 2.0
    "门开着。一道影子，立在我床边。"
    pause 1.5
    "我想看清那是谁——"
    pause 1.5
    "——"
    pause 2.5
    scene black with fade
    # 收尾淡入钢琴恐怖（与 n4_killed 同家族，都是被她灭口）
    $ play_bg("maid_kill")
    # 跨周目留痕；分支标记只在未来真正达成 L4 后显示，不会解锁 L4。
    $ persistent.maid_killed_before = True
    $ persistent.l4_variants = list(set((persistent.l4_variants or []) + ["maid_watched"]))
    $ register_bad_end("maid_watched")
    $ _bad_ret = renpy.call_screen("bad_end_screen", bad_id="maid_watched", allow_retry=False)
    $ renpy.full_restart()
    return
