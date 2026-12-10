# -*- coding: utf-8 -*-
## 图解资源声明 —— P0-3 图解作为推理道具（类型 A 平面图 / 类型 C 坐席图）
## 规格源：docs/02_系统设计/P0-3_图解作为推理道具_设计规格_20260929.md
## 状态：6.0 主阶段集成（2026-10-01）
## B-1/B-2 三态底稿与 P1-3 D1 道具特写已接入
init offset = 0

# ============================================================================
# 平面图（类型 A）—— 空间关系与密室布局
# ============================================================================

# 大宅一楼平面图
image plan_mansion_1f = "images/diagrams/mansion_1f.svg"

# 大宅二楼平面图
image plan_mansion_2f = "images/diagrams/mansion_2f.svg"

# ============================================================================
# 坐席图（类型 C）—— 人物位置与现场关系
# ============================================================================

# Day1 晚餐坐席图
image seat_dinner_d1 = "images/diagrams/dinner_d1.svg"

# B-1 断头台活体斩首三态
image diagram_b1_guillotine = "images/diagrams/b1_guillotine_tri.svg"

# B-2 备用钥匙使用三态
image diagram_b2_spare_key = "images/diagrams/b2_spare_key_tri.svg"

# P2 图解资产
image diagram_a3_mephisto_4f = "images/diagrams/mephisto_4f_legend.svg"
image diagram_b3_wig_head_swap = "images/diagrams/b3_wig_head_swap_tri.svg"
image diagram_b4_ash_restore = "images/diagrams/b4_ash_restore_tri.svg"
image seat_funeral_c2 = "images/diagrams/seat_c2_funeral.svg"

# ⚠️ 2026-10-01 裁定：**不接 AI 厚涂版** —— 原 4 条 `image diagram_*_ai` 声明与查看器
#    风格切换按钮已全部移除，图解恒走 SVG。AI 产物保留在
#    `generated-images/triptych_20261001/`（未接入）。

# P1-3 D1 道具特写（正式程序化SVG）
image prop_d1_brocade_book = "images/cg/d1_brocade_book.svg"
image prop_d1_spare_key = "images/cg/d1_spare_key.svg"

# ============================================================================
# 墨水画风三态变体（P1-3 D2 剧场专用）
# ---------------------------------------------------------------------------
# 分工：手账「平面图解」页保持**图解风**（上列 *_tri.svg，几何化冷色）；
#       推理剧场 D2 三态改用**墨水画风**（*_tri_ink.svg，暖墨笔触）。
#       两者共享同一布局底稿（1600×480 / 三格 500×480 / 同状态语义）。
# ⚠️ renpy.show() 收的是**图像名**，非文件路径，故必须显式声明。
# ============================================================================
image diagram_b1_guillotine_ink = "images/diagrams/b1_guillotine_tri_ink.svg"
image diagram_b2_spare_key_ink = "images/diagrams/b2_spare_key_tri_ink.svg"
image diagram_b3_wig_head_swap_ink = "images/diagrams/b3_wig_head_swap_tri_ink.svg"
image diagram_b4_ash_restore_ink = "images/diagrams/b4_ash_restore_tri_ink.svg"

# P1-3 D3 剪影（正式程序化SVG）
# ⚠️ renpy.show() 的参数是**图像名**而非文件路径；自动扫描
#    （00images.rpy _scan_images_directory）按「小写 basename 去扩展名」注册，
#    故此处显式声明同名图像，供 theater_l2/l5 D3 挂点引用。
image d3_corridor_shadow = "images/cg/d3_corridor_shadow.svg"
image d3_underground_shadow = "images/cg/d3_underground_shadow.svg"

