# ============================================================================
# screens/overlay_annotation_note.rpy —— 叠加注记框 UI 组件（P0-3 §5.1 共用）
# ----------------------------------------------------------------------------
# ★ 定位：P0-3 §5.1「共用交互 · 叠加注记框」的**UI 组件**（6.0-pre D3 · B2）。
#   P0-2 视图 B 消费本组件渲染底表条目下的注记；P0-3 平面/坐席/三态图
#   未来复用同一组件，⛔ 避免三次实现（P0-3 §5.3 明文）。
# ★ 规格源：
#     · docs/02_系统设计/P0-3_图解作为推理道具_设计规格_20260929.md §5.1-5.2
#     · docs/02_系统设计/P0-2_时间表底表与叠加注记_设计规格_20260929.md §4.2
# ★ 输入契约（annotation dict，字段完全对齐 data/timeline_annotations.rpy）：
#     {"time_anchor"|"x","y": ...}    # 定位（本组件不消费；仅结构完整）
#      "level":      "L1|L2|L3|L4|L5|H|U|P1|P3"   # 来源类型（本组件读此字段）
#      "text":       "≤30 字"                   # 主文本
#      "revealed_by":"H_17"                    # 触发线索（本组件不消费）
#      "reveal_layer":"L2|L3|L4"               # 推理层（本组件不消费）
# ★ 视觉纪律（P0-3 §5.2 · P0-2 §4.1）：
#     · 朱红细描边 #8B2635（与图例 S3 同色，暗示"关键路径"）
#     · 双层 frame 叠 1px（⛔ Ren'Py 8.5.3 frame 不支持 border 参数，见 D2 记录）
#     · text 主行 ＋ 「（来源：LX 推理层）」副行（P0-2 §4.2 明文格式）
# ★ 公平性纪律（P0-2 §4.3 · UX §3.6）：
#     · ⛔ 不主动提示（无 modal / 无浮层 / 无 auto show）
#     · ⛔ 不引用 dark（暗线只走倒带系统）
#     · ⛔ 不引用 add_clue / tl_day_stats / tl_annotation_count（零吸引）
#     · ⛔ 无 store 写入（纯展示组件；本屏无 default 状态，无 SetScreenVariable）
# ★ 编码纪律：LF 无 BOM；⛔ 不用 █/░（U+2588/U+2591）；所有 background 用 Solid(...)
# ★ 消费方：
#     · notebook_timeline_view_b.rpy（P0-2 视图 B，D3 接入）
#     · P0-3 平面图 / 坐席图 / 三态图 UI（6.0 主阶段接入）
# ★ 本组件**不**做：
#     · 点击跳转（P0-3 §5.2 提及"点击注记框跳转至对应线索卡片"）——排 6.0 主阶段
#     · hover tooltip——排 6.0 主阶段（需与手帐 modal 分层配合）
#     · 多注记合并（同一事件多条注记由调用方循环 use，不在组件内聚）
# ============================================================================

init python:

    def _tlb_source_label(lvl):
        """level → 「（来源：XX）」副行文本。非已知值返回空串（不显示副行）。

        ⚠️ 只处理 P0-2 §2.2 / P0-3 §5.1 已定义的 level 值；⛔ 不引 dark。
        非 timeline 载体的 P1/P3 也允许（P0-3 平面图/坐席图来源类型）。
        """
        if not isinstance(lvl, str) or not lvl:
            return ""
        # 推理产物 L1-L5（手帐批注式标签，不暴露层号与机制词）
        if len(lvl) == 2 and lvl[0] == "L" and lvl[1].isdigit():
            return "（推演）"
        # 物证 / 未解
        if lvl == "H":
            return "（物证）"
        if lvl == "U":
            return "（未解之物）"
        # 手法 / 身份
        if lvl == "P1":
            return "（手法）"
        if lvl == "P3":
            return "（身份）"
        return ""


# ============================================================================
# screen overlay_annotation_note
# ----------------------------------------------------------------------------
# 纯展示组件：渲染单条注记为朱红细描边的小框（主文本 + 来源副行）。
# ⛔ 不带 modal（避免与手帐顶层 modal 冲突）；⛔ 无 default 状态（无副作用）。
# ============================================================================
screen overlay_annotation_note(annotation=None):
    # 空输入保护：探针 / 未来调用方可能传 None 或空 dict，⛔ 不能崩
    default _ann = annotation if isinstance(annotation, dict) else {}
    default _txt = _ann.get("text", "") if isinstance(_ann.get("text"), str) else ""
    default _lvl = _ann.get("level", "") if isinstance(_ann.get("level"), str) else ""
    default _src_label = _tlb_source_label(_lvl)

    frame:
        padding (1, 1)                    # ⛔ 必须元组（D2 踩坑：单值 int 渲染期崩）
        background Solid("#8B2635")       # 朱红细描边
        frame:
            padding (10, 8)
            background Solid("#1c1410")   # 内层行底色（比外框深，凸显描边）
            vbox:
                spacing 3
                if _txt:
                    text _txt size 16 color "#fff2f4"
                if _src_label:
                    text _src_label size 12 color "#8f7a55"
