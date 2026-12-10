# -*- coding: utf-8 -*-
# _mr_playtest_helper.rpy
# M6b 交互 Playtest 直达入口（调试用，仅 warp 触发，正常游戏不调用）
# ============================================================
# 用途：M6b 真机 Playtest 须真人在环，但正常进排序 UI 需走「手帐 → 重构页
#       → 点条目」，且场景受层门 / 周目门 / 前置线索三重门控。本文件提供
#       「1 步进任意场景真实排序 UI」的 warp label，自动绕过门控（直接
#       mr_open_panel，该函数本就不查门控），让 Playtest 聚焦「交互手感
#       + 归因泄漏」而非剧情推进与线索收集。
#
# ⛔ 仅调试：本文件不参与正常游戏流程；label 只在被
#   "renpy.exe YYZA run --warp _mr_playtest_helper.rpy:<行号>" 时进入。
#   --warp 只认行号（给 label 名 → ValueError），详见
#   docs/_work/M6b真机执行指南_就绪版.md §3 附录。
#
# 设计要点：
#   · 进前 _mr_pt_reset 清掉该场景完成态 + 尝试计数 → 每次进来都是「可重构」
#     态，可无限重试（exact 后会变 completed，清掉才能再试）。
#   · 宿主屏 _mr_pt_screen 透明、zorder 300（> 面板 250），负责挂起脚本 +
#     弹真实面板 + 提供退出出口；面板的 ×/ESC 只 Hide 面板自身，宿主的
#     退出按钮/F12 才让 call screen 真正 Return，回到游戏主循环。
#   · 前缀 _mr_pt_ 全局唯一，避免与现有 _mr_probe / memory_recon_* 冲突。
# ============================================================

init python:
    def _mr_pt_reset(sid):
        """清掉某场景完成态 + 尝试计数，保证 Playtest 进来是可重构态。"""
        completed_memory_scenarios.discard(sid)
        store.mr_attempts.pop(sid, None)

screen _mr_pt_screen(sid):
    # 显示时：设状态（不查门控）+ 弹真实排序面板（与手帐点条目同一链路）。
    on "show" action [Function(mr_open_panel, sid), Show("memory_recon_panel")]
    modal True
    zorder 300
    # 退出出口（宿主 zorder 高于面板，落在面板交互区外，必可点）：
    #   先 Hide 面板，再 Return 让 call screen 返回，脚本回到主循环。
    key "K_F12" action [Hide("memory_recon_panel"), Return()]
    textbutton "退出调试 F12" action [Hide("memory_recon_panel"), Return()] pos (24, 24) xsize 200 ysize 40

label mr_pt_L3:
    # M6b 直达：MR_L3_001 十点到十二点（5 片，layer3，前置 H36/H38/H39）。
    $ _mr_pt_reset("MR_L3_001")
    call screen _mr_pt_screen("MR_L3_001")
    return

label mr_pt_L4a:
    # M6b 直达：MR_L4_001 浴室的水（4 片，layer4，前置 H06/H43）。
    $ _mr_pt_reset("MR_L4_001")
    call screen _mr_pt_screen("MR_L4_001")
    return

label mr_pt_L4b:
    # M6b 直达：MR_L4_002 两点（4 片，layer4，前置 H25/H26）。
    $ _mr_pt_reset("MR_L4_002")
    call screen _mr_pt_screen("MR_L4_002")
    return

label mr_pt_L5:
    # M6b 直达：MR_L5_001 唱片（3 片，layer5，前置 R09）。
    $ _mr_pt_reset("MR_L5_001")
    call screen _mr_pt_screen("MR_L5_001")
    return

label mr_pt_W2:
    # M6b 直达：MR_W2_001 七日骨架（7 片，layer5，week_lock=2，前置 R11/R12/R13）。
    $ _mr_pt_reset("MR_W2_001")
    call screen _mr_pt_screen("MR_W2_001")
    return

label mr_pt_reset_all:
    # M6b 调试：清空全部记忆重构完成态（重跑整轮 Playtest 前用）。
    $ completed_memory_scenarios.clear()
    $ store.mr_attempts.clear()
    "（记忆重构：全部重置。）"
    return
