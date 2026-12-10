# ============================================================================
# data/layer_color_scheme.rpy —— 分层场景视觉畸变配色方案
# 每深入一层，洋馆的色调变化：暖黄→冷蓝→红绿对比→黑白→纯白
# ============================================================================
init offset = -10

# 螺旋六层配色方案
define LAYER_COLOR_SCHEMES = {
    1: {
        "name": "L1 · 表象层",
        "background": "#f5e6c8",      # 暖黄色羊皮纸
        "text_color": "#2a2a2a",
        "accent": "#b8924a",          # 金色装饰线
        "atmosphere": "温暖的黄昏洋馆，一切看起来都很正常",
    },
    2: {
        "name": "L2 · 转折层",
        "background": "#d4dce8",      # 冷蓝色调
        "text_color": "#1a2a3a",
        "accent": "#5a7a9a",
        "atmosphere": "夜晚的洋馆，灯光变冷，阴影变长",
    },
    3: {
        "name": "L3 · 对峙层",
        "background": "#e8d4d4",      # 红绿对比开始
        "text_color": "#3a1a1a",
        "accent": "#9a5a5a",
        "atmosphere": "诡异的红色灯光，蜡烛开始忽明忽暗",
    },
    4: {
        "name": "L4 · 真容层",
        "background": "#2a2a2a",      # 接近黑白
        "text_color": "#cccccc",
        "accent": "#888888",
        "atmosphere": "色彩褪去，世界变成黑白照片",
    },
    5: {
        "name": "L5 · 真相层",
        "background": "#ffffff",      # 纯白
        "text_color": "#000000",
        "accent": "#000000",
        "atmosphere": "一切归于纯白——真相就是真相，没有任何修饰",
    },
}
