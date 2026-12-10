# -*- coding: utf-8 -*-
# （原 docstring 注释，.rpy 不支持模块 docstring——lint 判不可达误报）
# 有翼之暗 - L4 阶段隐性矛盾插入点（二周目深层矛盾）
# P3-3 扩展：为第4日（骨室揭示）添加深层矛盾捕捉点

# 2026-09-21 实施
# （docstring 尾）

# ============================================================
# L4-M5: 血迹分布矛盾（二周目专属）
# 在骨室勘验屏中作为特殊热点
# ============================================================
label l4_contradiction_bloodstain:
    # （原 docstring 注释 · 矛盾检测点说明）
    # 血迹分布矛盾（二周目深层）：
    # - 骨室血迹呈拖拽状
    # - 灵柩内血迹呈滴落状
    # - 矛盾：同一尸体的两种血迹形态？死亡时间与移尸时间的秘密
    
    # 二周目门控
    if getattr(store, "week_count", 1) < 2:
        return

    # 🔴 2026-10-29 修（C-2 · 主人裁定 B：改用现成资产，不动共用函数）：
    #   原实现把 `scene cg_ossuary_bloodstain` 放在 **menu 选项内部**（捕捉成功之后），
    #   造成**时序倒置**：玩家在勘验屏看到的是站点底图 `cg_ossuary_body`
    #   （竖幅棺内特写，`fit="contain"` ⇒ 屏幕可见区 x≈0.288–0.712，画面里**没有地面**），
    #   却被要求「发现地面拖拽纹 vs 柩内滴落纹的矛盾」——**没看见就要推**。
    #   ⇒ 把「看地面」提到**推理之前**：点热点即先上血迹特写，再进 menu。
    #   资产复用：`cg_ossuary_bloodstain.jpg`（1920×1080，已注册于 `images_cg.rpy:608`，
    #   本 label 原本就用到它）＝铺石地面血泊＋喷溅＋向外拖拽条痕，与旁白「地面的血迹」
    #   完全吻合；实测血色占比 2.51%、质心 (0.525,0.420)。
    #   ⛔ 不改 `investigation_sites.rpy` 的站点底图：`ossuary` 是勘验站，棺内特写是主体，
    #      换底图会让 obs_head／obs_hands 的 closeup 与站位全失效（代价远大于收益）。
    #   ⛔ 不碰 `systems/flags.rpy` 的 `hidden_contradiction` 分支（该分支不读 `closeup`；
    #      若给它加 closeup 支持，`close_investigation_closeup()` 会二次触发
    #      `force_investigation_finishing`，free_mode 站点的收束语义需重验 ⇒ 本轮绕开）。
    scene cg_ossuary_bloodstain with dissolve
    "（你俯身看向棺材旁的地面。）"
    
    python:
        if check_hidden_contradiction_available("L4_bloodstain_pattern"):
            renpy.show("contradiction_hint_edge", at_list=[contradiction_edge_flicker])
            renpy.pause(0.6, hard=False)
            renpy.hide("contradiction_hint_edge")
    
    menu:
        "（这两处血迹的形态……为什么如此不同？）" if check_hidden_contradiction_available("L4_bloodstain_pattern"):
            $ catch_hidden_contradiction("L4_bloodstain_pattern")
            
            "（这两处血迹的形态……为什么如此不同？）"
            "骨室的血迹是拖拽留下的——尸体在这里被移动过。"
            "但灵柩内的血迹是滴落状——仿佛尸体是在柩内流血。"
            "同一具尸体，怎么可能留下两种截然不同的血迹？"
            "除非……"
            "死亡时间与移尸时间，根本不是你以为的那样。"
            
            # 🔴 2026-10-26 修（判据 29ey·补4 接线同批 · 玩家面防腐）：
            #   `C_死亡时点疑云` **从未在 data/clues.rpy 注册**（全库 `unlock_clue("C_…")`
            #   共 5 处，而 clues.rpy 里 `"C_` 计数＝0）⇒ add_clue 对未知 id 会落一条
            #   标题＝原始 id、正文为空的手帐条目 ⇒ 玩家面直接出现「C_死亡时点疑云」
            #   这种开发 id（撞硬红线「无开发者术语」）。本热点原先**不可达**所以没人看见；
            #   接线后可点了 ⇒ 必须先堵。
            #   处理：注册了才解锁；没注册则只留手帐追记（矛盾描述已由
            #   `catch_hidden_contradiction` → `add_journal_note` 落盘，内容不丢、id 不外泄）。
            python:
                if "C_死亡时点疑云" in CLUES:
                    unlock_clue("C_死亡时点疑云")
                    _unc_ok = True
                else:
                    add_journal_note(
                        "L4_bloodstain_pattern",
                        "骨室血迹呈拖拽状、灵柩内血迹呈滴落状——同一具尸体出现两种血迹形态，"
                        "死亡时间与移尸时间需要重估。")
                    _unc_ok = False
            if _unc_ok:
                "【线索解锁】死亡时点疑云"
            else:
                "（手帐里已经记下了这条推论。）"
            
            $ add_investigation_exp(30)
            "+ 30 推理经验（深层矛盾）"
            
            pause 1.5
        
        "（暂时无法解释）":
            pass
    
    return


# ============================================================
# L4-M6: 动机证据矛盾（二周目专属）
# ============================================================
label l4_contradiction_motive:
    # （原 docstring 注释 · 矛盾检测点说明）
    # 动机证据矛盾（二周目深层）：
    # - 凶手对被害人有深仇大恨
    # - 但为何选择如此复杂的手法？
    # - 矛盾：真正的目的可能不是杀人本身，而是仪式
    
    # 二周目门控
    if getattr(store, "week_count", 1) < 2:
        return
    
    python:
        if check_hidden_contradiction_available("L4_motive_evidence"):
            renpy.show("contradiction_hint_edge", at_list=[contradiction_edge_flicker])
            renpy.pause(0.6, hard=False)
            renpy.hide("contradiction_hint_edge")
    
    menu:
        "（如果动机如此充分……为何要用这么复杂的手法？）" if check_hidden_contradiction_available("L4_motive_evidence"):
            $ catch_hidden_contradiction("L4_motive_evidence")
            
            scene bg_ossuary with dissolve
            "你看出了更本质的矛盾。"
            "凶手有充分的动机杀死被害人——仇恨、利益、恐惧……"
            "但如果只是为了杀人，为什么要设计如此繁复的手法？"
            "斩首、移尸、布置现场、伪装身份……"
            "每一步都充满风险，每一步都可能暴露。"
            "也许……"
            "杀戮只是手段，仪式才是真正的目的。"
            "凶手想要完成的，远不止夺取一条生命。"
            
            $ _unc_ok = unlock_clue_if_registered("C_真实意图")
            if _unc_ok:
                "【线索解锁】凶手的真实意图"
            else:
                "（这处矛盾的推理已经写进手帐了。）"
            
            $ add_investigation_exp(30)
            "+ 30 推理经验（深层矛盾）"
            
            pause 1.5
        
        "（也许只是为了掩盖身份）":
            pass
    
    return


# ============================================================
# 便捷调用：在骨室勘验屏中嵌入血迹矛盾热点
# ============================================================
label ossuary_bloodstain_hotspot:
    # （原 docstring 注释）骨室勘验屏中的血迹热点 / 二周目玩家点击血迹时触发
    
    "你仔细观察骨室地面的血迹。"
    "拖拽的痕迹清晰可见……"
    
    # 触发血迹矛盾检测
    call l4_contradiction_bloodstain
    
    return


# ============================================================
# 便捷调用：在 L4 真相揭示前嵌入动机矛盾检测
# ============================================================
label l4_reveal_motive_check:
    # （原 docstring 注释）L4 真相揭示前的动机审视 / 二周目玩家在揭示真相前的最后思考
    
    "在揭开真相之前，你再次审视整个案件。"
    "动机、手法、时机……一切都已明了。"
    "但总觉得还有什么不对劲……"
    
    # 触发动机矛盾检测
    call l4_contradiction_motive
    
    return
