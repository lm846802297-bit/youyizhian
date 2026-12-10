# ============================================================================
# script/d8_l4_reveal_ex.rpy —— EX 过早指认特殊结局
# ----------------------------------------------------------------------------
# ★ 入口　：node_n4 → 无 R11/R12/R13 时选择「香月」
# ★ 结构　：指认 → 证据陈列 → 定罪失败 → 收束独白 → 二周目解锁
# ★ 依据　：P1_EX过早指认完整设计_20260923.md
# ★ 特点　：layer=0 特殊层，不占结局槽位，主题"定罪是修辞行为"
# ============================================================================

label d8_ex_alternative:
    # ⚠️ 2026-10-24 订正说明（本条改的是音频键的语义读法，⛔ 不改音频行为）：
    #   ① play_bg() 是**音频**入口（BGM/SFX/环境音，见 data/audio_map.rpy:498），不切背景；
    #      本段自始至终没有一个 scene，背景沿用上一段（node_n4 的 CG），玩家看不到暗房。
    #   ② 同名背景图已于同日迁出库存（裁定单 §一.① 裁 C：暗房不属本宅结构、剧本零处提及）。
    #   ⇒ 此处的段落键已改名 `d8_ex_abyss`（值仍是 bgm_dark_abyss.mp3，听觉零变化），
    #      原因是旧键名与一张**背景图**同名，会让「库存悬挂引用」门禁误判为背景引用。
    #      ⛔ 行为不变：同一首 BGM、同样的播放点。
    $ play_bg("d8_ex_abyss")
    
    # ---- Phase 1：指认 ----
    "「……香月。」"
    pause 0.5
    "\"……\"。"
    pause 1.0
    "\"证据呢？\""
    
    # ---- Phase 2：证据陈列 ----
    "「他——"
    "『我没有回头』——他在撒谎。"
    "『知情不报』——他早就知道。"
    "『言就是神』——他把自己写进了故事里。」"
    pause 0.5
    "「这些是软证据。」"
    "「但——」"
    "「软证据不足以定罪。」"
    
    # ---- Phase 3：定罪失败 ----
    $ vfx_shake_scene(strength=12.0, duration=1.5)
    $ vfx_noise_on(alpha=0.35)
    pause 0.5
    "\"你以为你在推理。\""
    "\"但实际上，你只是在编故事。\""
    pause 0.5
    "\"你知道凶手是谁。\""
    "\"但你说不清为什么。\""
    pause 0.5
    $ vfx_noise_off()
    $ vfx_shake_stop()
    
    # 黑屏字幕
    scene black with fade
    pause 1.0
    "\"定罪是修辞行为，不是发现行为。\""
    pause 2.0
    # ---- Phase 4：收束独白（场景延续：白闪渐隐至黑 → 黑幕留白 3s，独白压在黑幕上 · 不切图避免硬跳切）----
    scene black with fade
    pause 3.0
    "「你猜对了人。"
    "但你拿不出证据。"
    ""
    "这不是失败。"
    "这是——真相。」"
    
    scene black with fade
    pause 1.5
    "「——EX 终局」"
    pause 2.0
    $(store.ENDING_TRUTH_QUESTION)
    
    # 苍鸦城远景 + 新的真相解锁
    scene bg_exterior_night with fade
    pause 3.0
    "「新的真相，在等你。」"
    pause 1.0
    
    # EX 是特殊事件，不占正式结局槽；按已达层解锁后续周目。
    $ advance_week_for_layer(current_layer())
    
    # 统一终局画面
    $ _ending_ret = renpy.call_screen("ending_screen", layer=0)
    if _ending_ret == "retry":
        # 返回原指认点：剧场结束时是黑场，不重放手帐或覆盖选择点存档。
        scene black with dissolve
        $ play_bg("node_n4")
        jump n4_accusation_menu
    else:
        # 返回标题画面
        return
