# -*- coding: utf-8 -*-
# retrial_triggers.rpy
# 重审触发点（P1-4 · DLC 重审机制 · 工程骨架）
# ============================================================
# 对齐 DLC3 `memory_triggers.rpy` 的惯例：剧本只 call 一个入口 label，
# 由引擎 `rt_has_any()` 判定「是否有可重审单元」，置通知位。
#
#   ┌ DLC3 记忆重构 mr_trigger_* ─ 判「顺序」：碎片排列
#   └ DLC 重审     rt_trigger_dlc ─ 判「推翻」：旧结论击穿
#
# ⛔ 原注释「本文件不含剧本接线」已过时——✅ 2026-10-01 核验接线已通：
#    memory_triggers.rpy:93 `call rt_trigger_dlc`（二周目 MR 巡检时一并触发）
#    → rt_trigger_dlc 置位 rt_pending_notify → rt_toast（可点击）→ rt_entry 列表
#    → retrial_panel；手帐侧另有「重审」条件页 + 书签（notebook_3d:467/:721），
#    三路入口齐备（spec §8.2「不动既有脚本」的约束由 memory_triggers 的
#    巡检点天然满足——它本就是 DLC 挂点）。
#    门控（周目 week_lock + 前置线索 requires_clues）由引擎内部把关：
#      · 一周目调用 rt_trigger_dlc → week_count=1 挡住，rt_has_any()=False
#      · 二周目（week_count≥2）+ 前置齐 → 置 rt_pending_notify
# 通知载体＝rt_toast（screens/retrial_consume.rpy 已建，置位后 show screen rt_toast；
#   「DLC 页签」（notebook_3d 重审 tab）随 DLC 章节内容落地时再挂）。
# ============================================================

# ========================================
# DLC 重审入口（二周目 · 终章三钥匙齐后调用）
# ========================================

label rt_trigger_dlc:
    # DLC 重审巡检：若二周目有可重审单元，置通知位。
    #
    # ✅ 已接线（2026-10-01 核验）：memory_triggers.rpy:93（二周目 MR 巡检）call 本 label。
    #    一周目调用会被周目门挡住（rt_requirements_met 检 week_lock≥2）。
    if rt_has_any():
        $ store.rt_pending_notify = True
        show screen rt_toast          # 镜像 memory_triggers：置 notify 后 show toast
    return
