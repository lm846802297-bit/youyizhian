# -*- coding: utf-8 -*-
# memory_triggers.rpy
# 记忆重构触发点（2026-09-21，M5）
# ============================================================
# 对齐 DLC 1 `reasoning_chain_triggers.rpy` 的惯例：剧本只 call 一个巡检 label，
# 由引擎 `mr_check_all_newly_available()` 统一判定「哪些场景此刻新满足条件」。
#
#   ┌ DLC 1 推理链 ──────────── 判「集合」：required_clues 是否齐
#   └ DLC 3 记忆重构 ────────── 判「顺序」：碎片排列的保序对比例
#
# 本文件**不含任何判定点**——判定全在 systems/memory_reconstruction.rpy。
# 三重门控（层 / 周目 / 前置线索）由引擎内部把关，因此：
#   · 在 L3 阶段调 mr_trigger_L3 不会误触发 L4/L5 场景（层门挡住）
#   · 在一周目调 mr_trigger_W2 不会触发二周目场景（周目门挡住）
# 巡检幂等：`_mr_prev_available` 记录上次基线，同一批场景只通知一次。
#
# 通知载体＝`mr_toast`（追记提示，三秒自消）。
# ⛔ 不用剧本台词播提示——台词属原作正文，H27 红线「不替原作补下文」；
#    追记属元层提示，与 DLC 1 的 rc_toast 同性质。文案守现象层（C.3b：只追问，不点破）。
#
# ⚠️ 手帐「重构」页签不在本文件——那是 M4 的 UI 屏（拖拽排序），
#    页签要等 UI 屏落地一起接（否则页签点了是死路）。
# ============================================================

# ========================================
# L1 阶段巡检（d1 发现段毕调用）
# ========================================
# MR_L1_001「九点前后」是 d1 一周目发现时序重构（镜像 MR_L3_001）。
# 玩家在 d1_arrival 集齐 H01（伊都无头尸）+ H03（衣帽架人头）后由该处调用，
# 早于 mr_trigger_L3 → MR_L1_001 先入 _mr_prev_available 基线，L3 阶段巡检时
# 不再被当作「新满足」误报（守块 7b「A L3 阶段仅 MR_L3_001」不变式）。

label mr_trigger_L1:
    # L1 记忆重构巡检：九点前后（MR_L1_001，前置 H01/H03；d1 发现段毕调用，镜像 mr_trigger_L3）。
    $ _n = mr_check_all_newly_available()
    if _n > 0:
        show screen mr_toast
    return

# ========================================
# L3 阶段巡检（问讯段毕调用）
# ========================================

label mr_trigger_L3:
    # L3 记忆重构巡检：十点到十二点（MR_L3_001，前置 H36/H38/H39）。
    $ _n = mr_check_all_newly_available()
    if _n > 0:
        show screen mr_toast
    return

# ========================================
# L4 阶段巡检（骨室勘验后调用）
# ========================================

label mr_trigger_L4:
    # L4 记忆重构巡检：浴室的水（H06/H43）、两点（H25/H26）。
    $ _n = mr_check_all_newly_available()
    if _n > 0:
        show screen mr_toast
    return

# ========================================
# L5 阶段巡检（L3 表决后调用）
# ========================================

label mr_trigger_L5:
    # L5 记忆重构巡检：唱片（MR_L5_001，前置 R09）。
    $ _n = mr_check_all_newly_available()
    if _n > 0:
        show screen mr_toast
    return

# ========================================
# 二周目巡检（终章 R11/R12/R13 全挂后调用）
# ========================================

label mr_trigger_W2:
    # 二周目记忆重构巡检：七日骨架（MR_W2_001，前置 R11/R12/R13 ＋ week_lock=2）。
    #
    # ⛔ 必须挂在 epilogue 的 R13 之后——R11/R12/R13 全库只在 epilogue.rpy 单点挂载，
    #    在此之前三把钥匙不齐，巡检必然返回 0。
    # 一周目调用会被周目门挡住，不会误报。
    $ _n = mr_check_all_newly_available()
    if _n > 0:
        show screen mr_toast
    # ---- P1-4 DLC 重审巡检（接线 · 2026-09-30）----
    # 与 MR 巡检同口径挂在此入口：epilogue 二周目分支已 `call mr_trigger_W2`，
    # 故此处 `call rt_trigger_dlc` 即令重审巡检随二周目 MR 巡检一并触发。
    # 门控由引擎 rt_requirements_met 把关（week_lock≥2 ＋ 前置线索 C_时差七十分钟）；
    # 一周目 / 前置未齐 → rt_has_any()=False → 不置位（幂等、零误报）。
    # ⛔ 不动 epilogue 既有接线（spec §8.2「不动既有脚本」之精神）。
    call rt_trigger_dlc
    return

# ========================================
# 批量巡检（供剧本一处调用，或探针 / debug 用）
# ========================================

label check_all_memory_scenarios:
    # 批量巡检（等价于依次调 mr_trigger_L1/L3/L4/L5/W2）。
    #
    # 幂等：重复调用不会重复通知（`_mr_prev_available` 基线已推进）。
    # L1 在最前——它是最早可满足的（d1 发现段），先入基线以免后续巡检误报。
    call mr_trigger_L1
    call mr_trigger_L3
    call mr_trigger_L4
    call mr_trigger_L5
    call mr_trigger_W2
    return
