# ============================================================================
# systems/pattern_theatre_chain_viz.rpy —— 清算链可视化（Phase 4+）
# ----------------------------------------------------------------------------
# 用于觉醒演出中展示 W1 连锁清算链的红箭头连接动画
# 插入在 Act 3 排除演出之后、Act 4 合页之前
#
# 数据来源：W1_CHAIN_VIZ（从 data/w_series.rpy 导入）
# 数据格式：[(unit, day, killer), ...]
# ============================================================================


## ===========================================================================
## 清算链节点坐标配置
## ===========================================================================
init python:
    # 清算链节点布局（7环，水平排列，居中）
    # 屏幕宽度 1920，节点间距 240px，中心偏移
    CHAIN_LAYOUT = []
    _chain_start_x = 240  # 第一个节点起始 x
    _chain_spacing = 240  # 节点间距
    _node_y = 540         # 节点垂直居中（1080p 高度的一半）

    for _i, (_unit, _day, _killer) in enumerate(W1_CHAIN_VIZ):
        _x = _chain_start_x + _i * _chain_spacing
        CHAIN_LAYOUT.append({
            "index": _i,
            "unit": _unit,
            "day": _day,
            "killer": _killer,
            "x": _x,
            "y": _node_y,
        })

    # 箭头连接配置（从节点 i 到节点 i+1）
    CHAIN_ARROWS = []
    for _i in range(len(CHAIN_LAYOUT) - 1):
        _from = CHAIN_LAYOUT[_i]
        _to = CHAIN_LAYOUT[_i + 1]
        CHAIN_ARROWS.append({
            "from_index": _i,
            "to_index": _i + 1,
            "start_x": _from["x"] + 60,   # 节点右边缘
            "start_y": _from["y"],
            "end_x": _to["x"] - 60,       # 节点左边缘
            "end_y": _to["y"],
        })


## ===========================================================================
## ATL 动画：箭头绘制
## ===========================================================================
# 箭头从起点逐渐延伸到终点（模拟红箭头连接效果）
transform chain_arrow_draw(duration=0.8):
    # 使用 xsize 控制箭头的绘制进度
    xsize 0
    linear duration xsize 120  # 箭头总长度约 120px（从起点到终点）


## ===========================================================================
## ATL 动画：节点淡入
## ===========================================================================
transform chain_node_fadein(delay=0.0):
    alpha 0.0
    pause delay
    linear 0.4 alpha 1.0


## ===========================================================================
## Screen · 清算链可视化（Act 3.5）
## ===========================================================================
screen pattern_theatre_chain_screen():
    zorder 100
    modal True

    # 深色背景
    frame:
        xfill True
        yfill True
        background Solid("#0a0806")

    # 标题
    text "连环清算 · 觉醒揭示":
        xpos 0.5 xanchor 0.5
        ypos 80 yanchor 0.0
        size 32
        color "#b8924a"
        bold True
        font "fonts/SourceHanSerifSC-Regular.otf"

    # 副标题
    text "每一桩命案的凶手，都死在下一桩里":
        xpos 0.5 xanchor 0.5
        ypos 130 yanchor 0.0
        size 16
        color "#8a7d6b"
        font "fonts/SourceHanSerifSC-Regular.otf"

    # 清算链节点和箭头（动态生成）
    for _arrow in CHAIN_ARROWS:
        $ _from_idx = _arrow["from_index"]
        $ _to_idx = _arrow["to_index"]
        $ _delay = _from_idx * 0.6  # 每个箭头延迟出现

        # 箭头线（红色）
        add Solid("#a04030"):
            xpos _arrow["start_x"]
            ypos _arrow["start_y"]
            xsize 0
            ysize 4
            at chain_arrow_draw(0.8)

        # 箭头尖端（三角形）
        add Solid("#a04030"):
            xpos _arrow["end_x"] - 10
            ypos _arrow["start_y"] - 6
            xsize 12
            ysize 12
            at chain_node_fadein(_delay + 0.8)

    # 节点（圆形 + 文字）
    for _node in CHAIN_LAYOUT:
        $ _delay = _node["index"] * 0.6

        # 节点圆圈（金色）
        add Solid("#b8924a"):
            xpos _node["x"] - 30
            ypos _node["y"] - 30
            xsize 60
            ysize 60
            at chain_node_fadein(_delay)

        # 节点编号（白色）
        text _node["unit"]:
            xpos _node["x"] xanchor 0.5
            ypos _node["y"] yanchor 0.5
            size 18
            color "#ffffff"
            bold True
            font "fonts/SourceHanSerifSC-Regular.otf"
            at chain_node_fadein(_delay)

        # 日期标签（金色小字）
        text "Day %d" % _node["day"]:
            xpos _node["x"] xanchor 0.5
            ypos _node["y"] + 50 yanchor 0.0
            size 14
            color "#d4b886"
            font "fonts/SourceHanSerifSC-Regular.otf"
            at chain_node_fadein(_delay + 0.2)

        # 凶手信息（白色小字）
        $ _killer_short = _node["killer"][:10] if len(_node["killer"]) > 10 else _node["killer"]
        text _killer_short:
            xpos _node["x"] xanchor 0.5
            ypos _node["y"] - 50 yanchor 1.0
            size 12
            color "#d4c5a9"
            font "fonts/SourceHanSerifSC-Regular.otf"
            at chain_node_fadein(_delay + 0.2)


## ===========================================================================
## Label · 清算链演出入口
## ===========================================================================
label pattern_theatre_chain:
    # 检查是否有清算链数据
    if not W1_CHAIN_VIZ:
        # 降级：直接跳到 Act 4
        jump pattern_theatre_act4

    # 显示清算链屏幕
    show screen pattern_theatre_chain_screen
    play sound "audio/sfx/sfx_chain.wav" fadein 0.5

    # 等待动画完成（7个节点 × 0.6s + 动画时间）
    pause 6.0

    # 隐藏屏幕
    hide screen pattern_theatre_chain_screen
    pause 0.5

    # 进入 Act 4
    jump pattern_theatre_act4


## ===========================================================================
## 修改 Act 3 结束逻辑：插入清算链演出
## ===========================================================================
# 在 pattern_theatre_act3 label 的最后添加分支：
#   if w_series_p7b_gate():
#       jump pattern_theatre_chain
#   else:
#       jump pattern_theatre_act4
#
# 注意：这需要修改 pattern_theatre.rpy 中的 Act 3 结束逻辑
# 见 pattern_theatre.rpy 第 348-350 行
