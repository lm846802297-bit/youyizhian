# attribution_matrix.rpy -- 文件25运行时结构化接口
# 矩阵本身来自真相圣经文件25；这里只保留运行时需要的稀疏✅边。
init -1 python:
    import re

    ATTRIBUTION_EDGES = {
        (1, 3): {"type": "共", "label": "香月→麦卡托", "evidence": ["R08", "R14", "U06"]},
        (1, 6): {"type": "共", "label": "香月→夕颜", "evidence": ["H30", "H20", "R20"]},
        (1, 7): {"type": "替", "label": "香月→雾绘", "evidence": ["11.2"]},
        (1, 8): {"type": "替", "label": "香月→日纱位", "evidence": ["11.6"]},
        (1, 9): {"type": "影", "label": "香月→椎月", "evidence": ["L8368"]},
        (1, 11): {"type": "共", "label": "香月→菅彦", "evidence": ["L2"]},
        (1, 12): {"type": "误", "label": "香月→宫古", "evidence": ["L3561", "L3565"]},
        (3, 1): {"type": "互", "label": "麦卡托→香月", "evidence": ["R08", "R14"]},
        (3, 2): {"type": "指", "label": "麦卡托→木更津", "evidence": ["L2"]},
        (3, 7): {"type": "共", "label": "麦卡托→雾绘", "evidence": ["L8096"]},
        (4, 1): {"type": "接", "label": "多侍摩→香月", "evidence": ["R22"]},
        (4, 2): {"type": "借", "label": "多侍摩→木更津", "evidence": ["L8390"]},
        (4, 3): {"type": "借", "label": "多侍摩→麦卡托", "evidence": ["R22"]},
        (4, 7): {"type": "替", "label": "多侍摩→雾绘", "evidence": ["11.2"]},
        (4, 8): {"type": "替", "label": "多侍摩→日纱位", "evidence": ["L4"]},
        (4, 9): {"type": "设", "label": "多侍摩→椎月", "evidence": ["L8368"]},
        (4, 11): {"type": "共", "label": "多侍摩→菅彦", "evidence": ["L2"]},
        (8, 1): {"type": "设", "label": "日纱位→香月", "evidence": ["L5"]},
        (8, 9): {"type": "影", "label": "日纱位→椎月", "evidence": ["D-20", "L8368"]},
    }

    # 生成产物提供类型与证据；手工层仅保留运行时标签和P卡绑定。
    _generated_edges = globals().get("ATTRIBUTION_EDGES_GENERATED", {})
    if _generated_edges:
        if set(_generated_edges) != set(ATTRIBUTION_EDGES):
            raise RuntimeError("文件25生成边与运行时边集合不一致")
        for _key, _generated in _generated_edges.items():
            ATTRIBUTION_EDGES[_key]["type"] = _generated.get("type")
            ATTRIBUTION_EDGES[_key]["evidence"] = list(_generated.get("evidence") or [])

    ATTRIBUTION_P_CARD_EDGES = {
        "P1": [(1, 3)], "P2": [(1, 6)], "P3": [(4, 9), (8, 9)],
        "P11": [(4, 1), (8, 1), (3, 1)],
    }

    def attribution_edge(subject, target):
        """返回一条方向边的副本；不存在时返回 None。"""
        edge = ATTRIBUTION_EDGES.get((int(subject), int(target)))
        return dict(edge) if edge else None

    def attribution_edges_for_card(card_id):
        """返回 P 卡对应的嫁祸边，供 UI/演出/审计共用。"""
        return [dict(ATTRIBUTION_EDGES[key], subject=key[0], target=key[1])
                for key in ATTRIBUTION_P_CARD_EDGES.get(card_id, [])
                if key in ATTRIBUTION_EDGES]

    def attribution_guess_feedback(subject, target, guessed_type=None):
        """玩家归因提交反馈：区分方向不存在、类型错误、关系成立但尚未揭示。"""
        try:
            key = (int(subject), int(target))
        except (TypeError, ValueError):
            return {"ok": False, "kind": "invalid", "text": "这不是有效的角色方向。"}
        if key not in ATTRIBUTION_EDGES:
            return {"ok": False, "kind": "direction", "text": "文件25不支持这条嫁祸方向：主体或对象资格不成立。"}
        edge = ATTRIBUTION_EDGES[key]
        if guessed_type and guessed_type != edge.get("type"):
            return {"ok": False, "kind": "type", "text": "方向成立，但类型判断不对：请区分替罪、设计、影子身份与接力。"}
        if not attribution_dlc_is_unlocked(*key):
            return {"ok": False, "kind": "locked", "text": "这条关系存在，但当前剧情证据尚未揭示。"}
        return {"ok": True, "kind": "confirmed", "text": "归因成立：" + edge.get("label", "?")}

    def attribution_p3_is_trap():
        """P3 的硬保护：只能作为陷阱/误导，不能成为正式解答终点。"""
        return True

    def attribution_p11_ready():
        """P11 的矩阵接口门控；证据仍由既有 U04/U05/U06 提供。"""
        try:
            return (current_layer() >= 5 and has("U04") and has("U05") and has("U06")
                    and all(attribution_edge(*edge) for edge in ATTRIBUTION_P_CARD_EDGES["P11"]))
        except Exception:
            return False

    def attribution_kg_context(player_text, current_day=1, collected_flags=None, subject=None):
        """AI知识查询：按角色、日期、Flag分层过滤；仅注入本周目已揭示（attribution_dlc_is_unlocked）
        的边，未揭示的边不泄露主体/类型/证据，只给中性提示。"""
        if not player_text or not any(k in player_text for k in ("嫁祸", "替罪", "甩锅", "误导")):
            return ""
        have = set(collected_flags or ())
        rows = []
        locked_count = 0
        for (edge_subject, target), edge in ATTRIBUTION_EDGES.items():
            if subject is not None and int(subject) != edge_subject:
                continue
            if edge_subject not in (1, 3, 4, 8) or edge["type"] not in ("替", "设", "影", "接", "共", "互"):
                continue
            evidence = edge.get("evidence", [])
            if int(current_day or 1) < int(edge.get("min_day", 4)):
                continue
            flag_tokens = [ev for ev in evidence if re.match(r"^[HRU]\d{2}$", ev)]
            if flag_tokens and have and not any(ev in have for ev in flag_tokens):
                continue
            # 没有任何证据Flag时，仅在高层开放结构性文字支点。
            if flag_tokens and not have and current_day < 5:
                continue
            # 文件25红线：只有玩家本周目已揭示（记录进 persistent）的边，
            # 才允许把主体/类型/证据注入 AI 对话流；未揭示的只计数、不泄露内容。
            if not attribution_dlc_is_unlocked(edge_subject, target):
                locked_count += 1
                continue
            rows.append(edge["label"] + "（" + edge["type"] + "，证据=" + ",".join(evidence) + "）")
        if not rows and locked_count:
            return "【嫁祸关系·结构知识】你尚未揭示任何一条确切的嫁祸方向，继续收集线索。"
        return "【嫁祸关系·结构知识】" + "；".join(rows) if rows else ""