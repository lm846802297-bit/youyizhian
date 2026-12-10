# ============================================================================
# script/layer_visual_trans.rpy
# 尾声 · 逐层回望（2026-10-07 四不准则改版：⛔ 无纯色背景/无术语/不剧透/不出戏）
# 原版用 screen layer_color_bg 五层纯色各 ~20s（整屏占色 100s，出戏）；现改为
# 黑场 + 文字（台词一字未改），把「分层」留给真相揭示时刻。
# ============================================================================

label layer_visual_trans:
    scene black with dissolve
    pause 1.5

    # 第一层：暖黄色
    centered "—— 暖黄色的灯光 ——"
    pause 2
    centered "看起来一切都很正常。"
    pause 2
    centered "你以为这只是一座普通的旧洋馆。"
    pause 2.5

    "这是你第一次看到的世界。"
    pause 1.5
    "温暖的、安全的、不需要深究的世界。"
    pause 2.5

    scene black with dissolve
    pause 2

    # 第二层：冷蓝色
    centered "—— 灯光变冷了 ——"
    pause 2
    centered "阴影爬到墙的一半，走廊那头已经看不见了。"
    pause 2.5

    "你开始觉得不对劲。"
    pause 1.5
    "蜡烛的光不再温暖，而是变成了冷蓝色。"
    pause 1.5
    "你开始注意到那些角落里的阴影。"
    pause 2.5

    scene black with dissolve
    pause 2

    # 第三层：红绿对比
    centered "—— 蜡烛开始忽明忽暗 ——"
    pause 2
    centered "火光和阴影交织在一起——你开始分不清哪里是真的。"
    pause 2.5

    "你站在一些东西面前。"
    pause 1.5
    "一半是红色的——血、死亡、愤怒。"
    pause 1.5
    "一半是绿色的——毒药、谎言、秘密。"
    pause 2.5

    scene black with dissolve
    pause 2

    # 第四层：黑白
    centered "—— 色彩褪去了 ——"
    pause 2
    centered "整个世界变成了一张黑白照片。"
    pause 2.5

    "照片里，血和灰是同一个颜色。"
    pause 1.5
    "没有颜色，没有情绪，没有修饰。"
    pause 1.5
    "只有赤裸裸的事实。"
    pause 2.5

    scene black with dissolve
    pause 2

    # 第五层：纯白
    centered "—— 一切归于纯白 ——"
    pause 2
    centered "没有阴影，没有色彩，没有修饰。"
    pause 2.5

    "你站在一个白色的空间里。"
    pause 1.5
    "没有墙，没有地板，没有天花板。"
    pause 1.5
    "只有你。"
    pause 3

    scene black with dissolve

    return
