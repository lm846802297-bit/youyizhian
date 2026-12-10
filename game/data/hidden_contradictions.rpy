# -*- coding: utf-8 -*-
# （原 docstring 注释，.rpy 不支持模块 docstring——lint 判不可达误报）
# 有翼之暗 - 隐性矛盾配置数据
# L3/L4 阶段的隐性矛盾点定义

# 每个隐性矛盾需要玩家结合手帐线索才能发现
# 矛盾等级：
# - yellow（显性）：一读即感异常，现有 L5 六帧
# - orange（隐性）：需结合 1-2 条线索
# - red（深层）：需结合 2-3 条线索 + 二周目知识
# （docstring 尾）

# 隐性矛盾配置字典
# 键 = 矛盾 ID，值 = 配置字典
define HIDDEN_CONTRADICTIONS = {
    
    # ========== L3-M1：木更津证词 - 时间矛盾 ==========
    "L3_kisa_time": {
        "label": "L3_kisa_time",
        "level": "orange",
        "required_clues": ["U15", "H39", "H38"],  # 判据 29ey·补7：原 ["C_kisa_骨室时段","C_kisa_听见响动"] 是全库无注册的死 id（⇒ 该矛盾永远不可捕捉）。映到木更津「看漏的人」簇＋「不上锁的储藏室」的十二点时刻表。
        "title": "木更津的时间感知",
        "description": "木更津说「12:30 进入骨室」，但香月「12:45 听见骨室响动」。如果木更津在场，为何保持沉默？",
        "hint": "结合骨室勘验屏的物证（灵柩状态/血迹分布）思考",
        "unlock_clue": "C_kisa_骨室异常",
        "catch_reward": 15,  # 经验值奖励
        "flavor_text": "时间的缝隙中，藏着什么？"
    },
    
    # ========== L3-M2：日纱陈述 - 地点矛盾 ==========
    "L3_hiasa_location": {
        "label": "L3_hiasa_location",
        "level": "orange",
        "required_clues": ["U13", "H30", "U15"],  # 判据 29ey·补7：原 ["C_hiasa_走廊目击","C_horii_自室时段"] 是死 id。映到日纱自述的楼梯时刻＋额发与身手（位置/身份不可靠）＋山部的看漏清单。
        "title": "日纱的位置矛盾",
        "description": "日纱说「在走廊撞见堀井」，但堀井证词显示「一直在自室」。谁在说谎？",
        "hint": "检查手帐中关于「走廊」的其他线索",
        "unlock_clue": "C_hiasa_证词疑点",
        "catch_reward": 15,
        "flavor_text": "交叉的视线，重叠的空间。"
    },
    
    # ========== L3-M3：香月观察 - 声音来源 ==========
    "L3_kozuki_sound": {
        "label": "L3_kozuki_sound",
        "level": "orange",
        "required_clues": ["H02", "H59", "U59"],  # 判据 29ey·补7：原 ["C_kozuki_听见响动","C_骨室位置","C_声音传播"] 是死 id。映到地狱之门＝密室/伊都私室/灯油耗尽（声音不可能从那一侧来）。
        "title": "声音传播的异常",
        "description": "香月在地狱之门外听见骨室响动，但两地相隔甚远且有厚墙阻隔。声音如何传来？",
        "hint": "骨室与地狱之门的空间关系可能有玄机",
        "unlock_clue": "C_空间结构异常",
        "catch_reward": 20,
        "flavor_text": "穿墙而过的，不只是声音。"
    },
    
    # ========== L4-M1：实施时段 - 时间窗口 ==========
    "L4_execution_window": {
        "label": "L4_execution_window",
        "level": "orange",
        "required_clues": ["H10", "H06", "H34"],  # 判据 29ey·补7：原 ["C_L4实施时段","C_移尸路径","C_时间压力"] 是死 id。映到棺中斩首（必做三件事）＋死亡推定时间＋「死后三十分钟内切脚」的时点范围。
        "title": "尚未厘清的时间",
        "description": "移动尸体、清理与布置现场，可能需要哪些步骤？现有记录能否排除有人协助？",
        "hint": "重新审视「单人作案」的假设",
        "unlock_clue": "C_共犯可能性",
        "catch_reward": 20,
        "flavor_text": "一个人的手，两个人的影子。"
    },
    
    # ========== L4-M2：现场状态 - 血迹矛盾 ==========
    "L4_bloodstain_pattern": {
        "label": "L4_bloodstain_pattern",
        "level": "red",  # 深层矛盾，需要二周目知识
        # 🔴 2026-10-26 修（判据 29ey·补4 · 死数据）：原值 ["C_骨室血迹","C_灵柩血迹","C_移尸方式"]
        #   是**从未被任何代码产出的 id**（全库 grep 只命中这一行本身）⇒ 即使
        #   `can_catch_hidden_contradiction` 去读 `required_clues`，该门控也永远不可能满足
        #   （＝热点永久死）。改为三条**真实可获**、且正是本条推理链前提的线索：
        #     H16 断头台无痕·无血反应 → 骨室血迹呈拖拽状这一反常；
        #     H10 棺中斩首·头经冷冻·腐烂迟缓 → 灵柩内血迹呈滴落状；
        #     H06 死亡推定时间 → 「尸体被搬动过」的时间前提。
        #   三者均 `channel="必看"` ⇒ 读到第四章的玩家必然持有，⛔ 不会把热点锁死成死数据。
        #   ⚠️ 同表另有 5 条的 `required_clues` 同样是 `C_` 死 id（本批未改，已登记待裁定）。
        "required_clues": ["H16", "H10", "H06"],
        "week_lock": 2,  # 二周目才开放
        "title": "血迹分布的矛盾",
        "description": "骨室血迹呈拖拽状，但灵柩内血迹呈滴落状。同一尸体的两种血迹形态？",
        "hint": "死亡时间与移尸时间可能不是你想的那样",
        "unlock_clue": "C_死亡时点疑云",
        "catch_reward": 30,
        "flavor_text": "血的记忆，刻在两个时刻。"
    },
    
    # ========== L4-M3：动机证据 - 心理矛盾 ==========
    "L4_motive_evidence": {
        "label": "L4_motive_evidence",
        "level": "red",  # 深层矛盾
        "required_clues": ["H32", "H43", "R02"],  # 判据 29ey·补7：原 ["C_凶手动机","C_被害人身份","C_家族秘密"] 是死 id。映到慢性的毒（本可轻易早杀）＋三天后的斩首（去而复返）＋斩首的功能（要的不是命）。
        "week_lock": 2,
        "title": "过于充分的动机",
        "description": "凶手对被害人有深仇大恨，但为何选择如此复杂的手法？简单的直接杀害不是更有效？",
        "hint": "真正的目的可能不是杀人本身",
        "unlock_clue": "C_真实意图",
        "catch_reward": 30,
        "flavor_text": "杀戮是手段，仪式才是目的。"
    },
    
}

# 隐性矛盾捕捉奖励等级
define CONTRADICTION_REWARDS = {
    "orange": 15,  # 隐性矛盾
    "red": 30,     # 深层矛盾
}

# 隐性矛盾的视觉提示配置
define CONTRADICTION_VISUAL_HINT = {
    "enabled": True,  # 是否启用视觉提示
    "intensity": 0.15,  # 提示强度（0.0-1.0）
    "type": "edge_flicker",  # 提示类型：edge_flicker（边缘闪烁）/noise（噪点增强）
    "duration": 0.3,  # 闪烁持续时间（秒）
}
