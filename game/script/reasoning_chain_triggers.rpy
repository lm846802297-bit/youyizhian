# -*- coding: utf-8 -*-
# reasoning_chain_triggers.rpy
# 推理链触发点（2026-09-21 重写：真实接口版）
# ============================================================
# ⚠ Playtest 修复：原版调用不存在的 has_clue()/unlock_reasoning_chain()/
#   "L3_motive" 等虚构 ID → 全部改为巡检引擎 rc_check_all_newly_available()。
#   label 名保持不变（剧本 d3/d4/n3 的 call 已接入，无需改动剧本）。
# ============================================================

# ========================================
# L3 阶段巡检（问讯段后调用）
# ========================================

label rc_trigger_L3:
    # L3 推理链巡检：木更津/两封信/行凶余裕（全部 9 条链按前置条件筛选）。
    $ _n = rc_check_all_newly_available()
    if _n > 0:
        $ persistent.seen_rc = True
        show screen rc_toast
    return

# ========================================
# L4 阶段巡检（骨室勘验后调用）
# ========================================

label rc_trigger_L4:
    # L4 推理链巡检（覆灰的钥匙 / 额发之后的身份 / 死亡时点）。
    $ _n = rc_check_all_newly_available()
    if _n > 0:
        show screen rc_toast
    return

# ========================================
# L5 阶段巡检（L5 揭示前调用）
# ========================================

label rc_trigger_L5:
    # L5 推理链巡检（动机三角 / 主谋的痕迹 / 真相全貌）。
    $ _n = rc_check_all_newly_available()
    if _n > 0:
        show screen rc_toast
    return

# ========================================
# 兼容别名：原三阶段 label 名（剧本历史引用；收敛到统一巡检）
# ========================================

label rc_trigger_L3_motive:
    call rc_trigger_L3
    return

label rc_trigger_L3_timeline:
    call rc_trigger_L3
    return

label rc_trigger_L4_method:
    call rc_trigger_L4
    return

label rc_trigger_L4_identity:
    call rc_trigger_L4
    return

label rc_trigger_L5_truth:
    call rc_trigger_L5
    return

label rc_trigger_L5_why:
    call rc_trigger_L5
    return

label check_all_reasoning_chains:
    # 批量巡检（供剧本一处调用，或 debug 探针）
    call rc_trigger_L3
    call rc_trigger_L4
    call rc_trigger_L5
    return

# ========================================
# 结业挑战（RC_M_001-005 · 木更津出题 · 2026-12-19）
#   入口1：剧情节点（木更津在场日）call rc_trigger_graduation
#   入口2：讲义末页「木更津的挑战」call rc_graduation_from_notebook（随时可入）
#   流程：发放 M_ 系教学线索（幂等）→ 按顺序打开未完成的题 →
#        每题完成由木更津点评 → 五题全过收尾。
#   ⚠ 木更津台词＝反问+引导+冷幽默；题目全部中性（零本作素材）。
# ========================================

label rc_trigger_graduation:
    # 结业挑战入口（剧情触发：木更津在场日当面出题）。
    python:
        _grant = ["M_A01", "M_B01", "M_C01", "M_D01",
                  "M_A02", "M_B02", "M_C02",
                  "M_A03", "M_B03", "M_C03", "M_D03",
                  "M_A04", "M_B04", "M_C04", "M_D04",
                  "M_A05", "M_B05", "M_C05"]
        for _cid in _grant:
            if not has(_cid):
                _info = CLUES_H_NEW.get(_cid, {})
                # [M_A01]–[M_C05] 木更津讲义五题 17 张卡（结业/讲义入口批量发放 · category=M）
                add_clue(_cid, title=_info.get("title", _cid),
                         text=_info.get("text", ""), category="M", silent=True)
    call rc_graduation_flow
    return

label rc_graduation_from_notebook:
    # 讲义末页「木更津的挑战」入口（随时可入，自动从第一个未完成的题继续）。
    python:
        _grant = ["M_A01", "M_B01", "M_C01", "M_D01",
                  "M_A02", "M_B02", "M_C02",
                  "M_A03", "M_B03", "M_C03", "M_D03",
                  "M_A04", "M_B04", "M_C04", "M_D04",
                  "M_A05", "M_B05", "M_C05"]
        for _cid in _grant:
            if not has(_cid):
                _info = CLUES_H_NEW.get(_cid, {})
                # [M_A01]–[M_C05] 木更津讲义五题 17 张卡（结业/讲义入口批量发放 · category=M）
                add_clue(_cid, title=_info.get("title", _cid),
                         text=_info.get("text", ""), category="M", silent=True)
    narrator "（讲义末页，木更津的字迹。他留了五道题。）"
    call rc_graduation_flow
    return

label rc_graduation_flow:
    # 五题顺序流程：已完成则跳过；每题打开面板→完成则点评。
    # 剧情模式的面板会 Return：提交结果在关闭后再读。未完成即暂停，
    # 重新打开时按原有顺序跳过本周目已完成的题。
    # v1.1 门槛（2026-10-09 主人拍板）：看过结业考试 → 解锁推理链「推导/证明」视图。
    #   两个入口（剧情触发 / 讲义末页）均汇入本 label，入口即视为「查看过」。
    $ persistent.logic_graduation_viewed = True
    if "RC_M_001" not in completed_reasoning_chains:
        kisarazu "「第一题，最古老的那种。有人留了张便条，说自己藏在家里某个地方。四条命题，一条逻辑式。你去找。——出处是一部叫《恋与禁忌的述语论理》的小说。好小说。」"
        $ rc_open("RC_M_001")
        call screen reasoning_chain_panel(_script_call=True)
        if "RC_M_001" in completed_reasoning_chains:
            kisarazu "「找着了。约束越紧，唯一解越清楚。这就是逻辑最漂亮的地方。」"
        else:
            jump rc_graduation_summary
    if "RC_M_002" not in completed_reasoning_chains:
        kisarazu "「第二题。甲和乙，官方档案说是两个人。可档案也会说谎。如果甲 = 乙，那么对同一把备用钥匙，同一时刻说『甲持有』和说『乙持有』，是什么关系呢？」"
        $ rc_open("RC_M_002")
        call screen reasoning_chain_panel(_script_call=True)
        if "RC_M_002" in completed_reasoning_chains:
            kisarazu "「等价。两个名字，一个人。名字能替换；至于他到底拿没拿钥匙，档案还得经得起核对嘛。」"
        else:
            jump rc_graduation_summary
    if "RC_M_003" not in completed_reasoning_chains:
        kisarazu "「第三题。证人信誓旦旦：『他十点整离开的。』可监控显示九点五十。差了十分钟。这十分钟，能毁掉一整个不在场证明吗？」"
        $ rc_open("RC_M_003")
        call screen reasoning_chain_panel(_script_call=True)
        if "RC_M_003" in completed_reasoning_chains:
            kisarazu "「这份不在场证明站不住了。可九点五十之后他去了哪儿？那得另找证据。」"
        else:
            jump rc_graduation_summary
    if "RC_M_004" not in completed_reasoning_chains:
        kisarazu "「第四题。有个装置，只有持执照的人能操作。某人被指控操作了它。假设他真的操作了——他得先有执照。可他没有。这说明了什么？」"
        $ rc_open("RC_M_004")
        call screen reasoning_chain_panel(_script_call=True)
        if "RC_M_004" in completed_reasoning_chains:
            kisarazu "「他没操作。归谬法砍下去，假设自己断成两截。」"
        else:
            jump rc_graduation_summary
    if "RC_M_005" not in completed_reasoning_chains:
        kisarazu "「第五题。理发师悖论，听说过吗？一个理发师，给且只给不给自己理发的人理发。理发师自己也是村民。那他到底给不给自己理发呢？把两种情况都试一遍吧。」"
        $ rc_open("RC_M_005")
        call screen reasoning_chain_panel(_script_call=True)
        if "RC_M_005" in completed_reasoning_chains:
            kisarazu "「两边都撞上规则。不是你少找了一张牌，是村里根本没有这样的理发师——这下明白了吧？」"
        else:
            jump rc_graduation_summary
label rc_graduation_summary:
    python:
        _all = all(cid in completed_reasoning_chains
                   for cid in ["RC_M_001", "RC_M_002", "RC_M_003", "RC_M_004", "RC_M_005"])
    if _all:
        kisarazu "「五题全过。你够格了。——下一道题，在案发现场等你。」"
    else:
        kisarazu "「剩下的，想好了再来。讲义就放在手帐里。」"
    return
