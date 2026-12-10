# -*- coding: utf-8 -*-
# （原 docstring 注释，.rpy 不支持模块 docstring——lint 判不可达误报）
# 有翼之暗 - L3 阶段隐性矛盾插入点
# P3-3 扩展：为第3日（畝傍案）添加隐性矛盾捕捉点

# 2026-09-21 实施
# （docstring 尾）

# ============================================================
# L3-M1: 木更津时间矛盾检测点
# 在 d3_amine.rpy 的适当位置 call 此 label
# ============================================================
label l3_contradiction_kisa_time:
    # （原 docstring 注释 · 矛盾检测点说明）
    # 木更津时间矛盾：
    # - 木更津说在某个时间段经过骨室附近
    # - 但香月的证词显示在那个时间听到骨室有响动
    # - 矛盾：如果木更津在场，为何保持沉默？
    
    python:
        # 检查是否满足触发条件
        if check_hidden_contradiction_available("L3_kisa_time"):
            # 显示视觉提示
            renpy.show("contradiction_hint_edge", at_list=[contradiction_edge_flicker])
            renpy.pause(0.6, hard=False)
            renpy.hide("contradiction_hint_edge")
    
    menu:
        "（木更津的时间……和之前听到的证词对不上？）" if check_hidden_contradiction_available("L3_kisa_time"):
            $ catch_hidden_contradiction("L3_kisa_time")
            
            scene bg_hall with dissolve
            "【矛盾捕捉】"
            "你注意到木更津陈述的时间线存在矛盾。"
            "如果他真的在那个时间段经过骨室附近……"
            "为什么对香月提到的异响只字不提？"
            "也许，他隐瞒了什么。"
            
            $ _unc_ok = unlock_clue_if_registered("C_kisa_骨室异常")
            if _unc_ok:
                "【线索解锁】木更津的骨室异常"
            else:
                "（这处矛盾的推理已经写进手帐了。）"
            
            $ add_investigation_exp(15)
            "+ 15 推理经验"
            
            pause 1.0
        
        "（先继续听下去）":
            pass
    
    return


# ============================================================
# L3-M2: 日纱地点矛盾检测点
# ============================================================
label l3_contradiction_hiasa_location:
    # （原 docstring 注释 · 矛盾检测点说明）
    # 日纱地点矛盾：
    # - 日纱说在走廊撞见堀井
    # - 但堀井证词显示一直在自室
    # - 矛盾：谁在说谎？或者时间记忆有误？
    
    python:
        if check_hidden_contradiction_available("L3_hiasa_location"):
            renpy.show("contradiction_hint_edge", at_list=[contradiction_edge_flicker])
            renpy.pause(0.6, hard=False)
            renpy.hide("contradiction_hint_edge")
    
    menu:
        "（日纱说在走廊见到堀井……但堀井的证词是？）" if check_hidden_contradiction_available("L3_hiasa_location"):
            $ catch_hidden_contradiction("L3_hiasa_location")
            
            scene bg_corridor with dissolve
            "【矛盾捕捉】"
            "日纱的陈述与堀井的证词存在明显矛盾。"
            "两个人的位置记忆完全对不上。"
            "是记忆错误，还是有人在撒谎？"
            
            $ _unc_ok = unlock_clue_if_registered("C_hiasa_证词疑点")
            if _unc_ok:
                "【线索解锁】日纱的证词疑点"
            else:
                "（这处矛盾的推理已经写进手帐了。）"
            
            $ add_investigation_exp(15)
            "+ 15 推理经验"
            
            pause 1.0
        
        "（暂时相信她的说法）":
            pass
    
    return


# ============================================================
# L3-M3: 香月声音来源矛盾检测点
# ============================================================
label l3_contradiction_kozuki_sound:
    # （原 docstring 注释 · 矛盾检测点说明）
    # 香月声音来源矛盾：
    # - 香月在地狱之门外听见骨室响动
    # - 但两地相隔甚远且有厚墙阻隔
    # - 矛盾：声音如何传播？空间结构有玄机？
    
    python:
        if check_hidden_contradiction_available("L3_kozuki_sound"):
            renpy.show("contradiction_hint_edge", at_list=[contradiction_edge_flicker])
            renpy.pause(0.6, hard=False)
            renpy.hide("contradiction_hint_edge")
    
    menu:
        "（骨室与地狱之门相隔那么远……声音怎么传过来的？）" if check_hidden_contradiction_available("L3_kozuki_sound"):
            $ catch_hidden_contradiction("L3_kozuki_sound")
            
            scene bg_hell_gate_exterior with dissolve
            "【矛盾捕捉】"
            "你意识到声音传播的异常。"
            "骨室与地狱之门之间隔着厚重的石墙和漫长的走廊。"
            "普通的声音不可能穿透这样的距离。"
            "除非……空间结构另有玄机。"
            
            $ _unc_ok = unlock_clue_if_registered("C_空间结构异常")
            if _unc_ok:
                "【线索解锁】空间结构异常"
            else:
                "（这处矛盾的推理已经写进手帐了。）"
            
            $ add_investigation_exp(20)
            "+ 20 推理经验"
            
            pause 1.0
        
        "（也许是回声的关系）":
            pass
    
    return


# ============================================================
# 【测试】双证矛盾指认系统（#03）
# 调用方式：call test_contradiction_match_demo
# ============================================================
label test_contradiction_match_demo:
    scene bg_room with dissolve
    "【测试：双证矛盾指认系统】"
    "接下来你会看到两份记录并排显示。"
    "请找出互相矛盾的两句话。"
    pause 1.5

    # 启动双证指认界面
    $ start_contradiction_match("L3H1_yamabe_time")

    "——测试结束——"
    return
