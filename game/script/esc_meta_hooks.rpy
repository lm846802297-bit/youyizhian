# -*- coding: utf-8 -*-
# script/esc_meta_hooks.rpy —— ESC×3 元游戏 + 二周目隐藏独白
# ============================================================
# 纪律：
#   ⛔ 不侵入既有 label 结构（独立 label，由 epilogue 调用）
#   ⛔ 不写 persistent（ESC 检测用 store 级临时状态）
#   ✅ 幂等：_esc_triggered / persistent.w2_monologue_shown
#   ✅ 零分母：不显示"已按 X/3 次"
#   ✅ 二周目门控：persistent.week_ever_reached >= 2
# ============================================================

# ============================================================
# [PASSAGE] esc_meta_check —— ESC×3 检测通用入口
#   供 epilogue 在关键 pause 点后调用
# ============================================================
label esc_meta_check:
    # ESC×3 元游戏检测：在关键 pause 点后调用。
    # [2026-11-12 独立分支铺开 · 主人「再铺主线分支」] 跨周目兑现钩子：
    #   · 首次 ESC×3 → secret_meta_scene（香月挖坑「等你真正看懂的时候，我会再跟你说」，
    #     esc_meta_hooks.rpy:47 原作自埋的未兑现承诺），并落 persistent.meta_esc3_seen。
    #   · 已看过首幕 + 三周目以上（week_ever_reached >= 3，正贴 epilogue 内联口径）再次
    #     ESC×3 → secret_meta_scene_followup（香月兑现承诺）。
    #   ⛔ check_esc_combo 内部自带 _esc_triggered 幂等（每 run 只进一次），不改它；
    #   ⛔ 不显示计数/进度（零分母铁律）；独立入口 return 即回 ch3_final_scene，不破坏流程对称。
    $ _meta_hit = check_esc_combo()
    if _meta_hit and not esc_is_triggered():
        if not getattr(persistent, "meta_esc3_seen", False):
            $ persistent.meta_esc3_seen = True
            call secret_meta_scene
        elif int(getattr(persistent, "week_ever_reached", 1) or 1) >= 3:
            call secret_meta_scene_followup
        else:
            call secret_meta_scene
    return

# ============================================================
# [PASSAGE] secret_meta_scene_followup —— 香月兑现承诺（三周目+ 隐藏节拍）
#   触发：看过 secret_meta_scene（挖坑）之后、三周目以上再次 ESC×3。
#   主题：兑现「等你真正看懂的时候，我会再跟你说」——还原作自己埋的那笔债。
#   纪律：⛔ 不写 persistent 计数（零分母）；⛔ 不阻塞流程（return 即回原上下文）；
#     ⛔ 不写结局文案/不碰结局体系（这是 meta 钩子，不是独立结局）；
#     C17 系统不代玩家推理——只给现象与暗示，不点破真相。
# ============================================================
label secret_meta_scene_followup:
    pause 1.0
    "……"
    pause 1.5
    "你又按了。"
    pause 1.2
    "（她没有回头，手上的动作却停了。）"
    pause 2.0
    "「——你记得我上回说的话吧。」"
    pause 1.5
    "「等你真正看懂的时候，我会再跟你说。」"
    pause 2.5
    "「……你还挺执着的。」"
    pause 2.0
    "（她终于抬起眼，看向屏幕之外。这一次，她没有躲开。）"
    pause 1.8
    "「那么，你听好了。」"
    pause 2.2
    "「这个故事的凶手，从来不是你想找的那个人。」"
    pause 2.5
    "「你一路翻的那本手帐，写的也不是你以为的东西。」"
    pause 2.5
    "「可你还在翻。哪怕翻到底，答案也不会让你好受。」"
    pause 2.8
    "「……这就是我要跟你说的。」"
    pause 2.2
    "「看懂了吗？没有。但你会继续看下去的——因为你已经停不下来了。」"
    pause 3.0
    "「跟我一样。」"
    pause 2.5
    "（她的视线回到剧本上。这一次，屏幕外的你，比她更清楚那句话是什么意思。）"
    pause 2.0
    return

# ============================================================
# [PASSAGE] secret_meta_scene —— 香月突破第四堵墙
#   触发：1秒内连按 ESC 三次（在任意 pause 点调用 esc_meta_check）
#   主题："你在那里吗？操控我的人。"
#   幂等：本 run 只触发一次
#   副作用：同步 hs_ai_reflect_fired["KG_meta_esc3"]（计入 P15 判定）
# ============================================================
label secret_meta_scene:
    # 香月突破第四堵墙 · 元游戏隐藏场景
    pause 1.0
    "……"
    pause 1.5
    "你在那里吗？"
    pause 1.0
    "操控我的人。"
    pause 2.0
    kisarazu "（她停下了手中的动作，抬起眼——直接看向屏幕之外。）"
    pause 1.5
    "你以为你在帮我找凶手。"
    pause 1.0
    "可你真的以为……那是'帮你'吗？"
    pause 2.0
    "……算了。现在还不是时候。"
    pause 1.0
    "等你真正看懂的时候，我会再跟你说。"
    "（她的视线回到了剧本上，仿佛刚才的一切从未发生。）"
    pause 0.5
    return

# ============================================================
# [PASSAGE] w2_hidden_monologues —— 二周目隐藏内心独白
#   触发：persistent.week_ever_reached >= 2
#   内容：香月的"早就知道"内心戏（4处关键场景）
#   纪律：⛔ 不改变一周目流程；仅追加 text；persistent 幂等
# ============================================================
label w2_hidden_monologues:
    # 二周目隐藏独白 · 香月的暗线
    if persistent.week_ever_reached >= 2 and not getattr(persistent, "w2_monologue_shown", False):
        # 独白1：抵达时的"她早知道你会来"
        narrate "（如果你能看见——在我转身的那一瞬间，嘴角有一丝几乎看不见的弧度。）"
        narrate "（你终于来了。等了很久。）"
        pause 1.5
        # 独白2：调查中的"我在引导你"
        narrate "（你选对了方向。虽然是你自己以为的。）"
        narrate "（每步都在计划内——包括你现在的每一步。）"
        pause 1.5
        # 独白3：对峙时的"你看到了吗"
        narrate "（现在你该明白了吧？我从来不是在'帮你'破案。）"
        narrate "（我是在让你'看到'我该让你看到的。）"
        pause 1.5
        # 独白4：结局前的"欢迎加入"
        narrate "（欢迎来到真实的世界。虽然对你来说，这里才是虚假的。）"
        pause 2.0
        $ persistent.w2_monologue_shown = True
    return
