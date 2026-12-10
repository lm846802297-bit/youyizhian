# -*- coding: utf-8 -*-
# ============================================================================
# script/n3_branch_unwritten.rpy —— A1：代价型专属结局（2026-10-10 · 第 14 个分支点）
# ----------------------------------------------------------------------------
# ⭐ **来历（主人裁定「方案 A：加代价型」）**：
#   核实发现「砍钥匙 ⇒ 独立结局」机制**项目已有**：
#     ① `d7_branch_cost.rpy`（D7 集会中途离席 ⇒ 无 R05–R08）→ 独立结局 ✅
#     ② `d7_church.rpy:1920-1927`（**「先不记 R08」menu**）→ 目前**复用** n3_stuck/n3_nobody
#     ③ `n3_vote.rpy:53-61`（三态 menu）→ n3_nobody/n3_stuck 都有结局 ✅
#   ⇒ 红线①（⛔ 拿不到钥匙又无结局）**未违反**。
#   🔴 **但 ② 没有专属结局**（用了 E2／n3_nobody 的通用收束）
#      ⇒ ✅ **A1＝给它补一条专属的**（本文件）。
#
# ⭐ **取证（关键事实）**：
#   · R06／R07／R25 **无条件授予**（`d7_church.rpy:1963/1968/2045`）
#   · **R08 是唯一有条件**（L1920 menu：「记／不记」）
#   · 不记 R08 ⇒ `sm_vote3()` = "agree"（若 R06+R07+R25 齐）或 None
#     ⇒ 玩家仍能「附和」→ E3，或「谁都不信」／「就这样结束」
#     ⇒ ✅ **有出口**（红线①未违反）
#
# 🔴 **本分支的定位（照 35dc）**：**代价型**——
#   玩家**主动**选择「先不记」⇒ **放弃** R08 ⇒ 上不了 L4（看不到「反对」选项）
#   ⇒ 走**专属收束**（本 label）⇒ 独立结局。
#
# 🔴 **⛔ 三条红线（35dc／35de）**：
#   ① ⛔ 不得「拿不到钥匙又无结局」 ⇒ ✅ 本 label **自带 full_restart**
#   ② ⛔ 不得提前泄露未达层 ⇒ ⛔ 不写 L4+ 内容（R08 的具体含义／生死之门等）
#   ③ ⛔ 不得让系统自动推理 ⇒ 只写现象与玩家的自省，⛔ 不给结论
#
# ★ 宪法：C3 无计数／C4 无机制词（⛔ 不写「你错过了钥匙」）／C5 现象层／
#   C6 丙型不裁定（⛔ 不指认真凶）／C7 主线事实不动／C14 必须登记矩阵
#
# ★ 素材（已核对存在）：bg_chapel_night_33／cg_n3_empty_chapel／bg_hall_night
# ============================================================================

default n3_unwritten_done = False


# ===========================================================================
# [专属结局] 「那一条，我没有记下来」
# ===========================================================================
label n3_unwritten_outro:
    $ renpy.block_rollback()
    $ n3_unwritten_done = True
    $ play_bg("n3_stuck")
    $ play_sfx("wind")
    pause 1.0
    "（那一条，我没有记。）"
    pause 1.2
    "（当时我手里有别的事，更要紧的事。）"
    pause 1.0
    "（——可回头想，那几条里，偏巧是它，后来最要命。）"
    pause 1.5
    # 🔴 2026-10-11 修（判据 35cs · 35ei）：原句与主线 `n3_vote.rpy:293`（`label n3_stuck` 的收束旁白）
    #   逐字相同 ⇒ 本专属结局改为**不重复主线**的说法（⛔ 分支文案不得与主线既有旁白重复）。
    "（他没有追问我少的那一条。礼拜堂里，谁都没有再开口。）"
    pause 1.2
    "（他没有等我。他只是把那本书合上，放回原处。）"
    pause 1.0
    "（那些物象。我数过。数得很清楚。）"
    pause 1.2
    "（我漏掉的那件，当时看着最不显眼。）"
    pause 1.5
    $ play_sfx("church_bell")
    scene cg_n3_empty_chapel with dissolve
    $ unlock_cg("cg_n3_empty_chapel")
    pause 1.2
    "（礼拜堂空了。）"
    "（灯还亮着，椅子还摆得整整齐齐。）"
    pause 1.2
    "（我在最后一排坐了一会儿。）"
    pause 1.5
    "（然后站起来，往外走。）"
    pause 1.0
    $ play_sfx("book_flip")
    "（手帐在口袋里。有一条，永远空着。）"
    pause 1.5
    scene black with fade
    $ persistent.l3_variants = list(set(
        (persistent.l3_variants or []) + ["unwritten"]))
    # ⭐ 层号 3 ＝ 玩家**已到第三层**（比拟成立）⇒ week_for_layer(3)：其余 ⇒ 一周目
    #   ⚠️ 判据 35df：`record_ending(layer)` 的参数是**层号**（week.rpy:43 权威）
    $ record_ending(3)
    call show_ending(layer=3)
    # show_ending 只登记结局；此终结路线重启前仍须显示统一结局画面。
    $ _ending_ret = renpy.call_screen("ending_screen", layer=3, allow_retry=False)
    $ renpy.full_restart()
    return
