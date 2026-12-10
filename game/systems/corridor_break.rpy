# -*- coding: utf-8 -*-
# ============================================================================
# systems/corridor_break.rpy —— 崩坏空间（借鉴机制总报告 §7.9 · L6 专用）
# ----------------------------------------------------------------------------
# 位置：三周目「不接受」→ 世界崩坏（ch3_world_break）之后、E6 收据之前。
# 玩法：一次性超现实演出——走廊首尾相接、门牌变成奎因书名、手帐页面空白。
#       表达「归因全部失效」。⛔ 不做成关卡——无谜题／无锁／无门禁（密室庄 §6.7 才允许规则放飞）。
#
# 🔴 三条纪律（写死，改之前先看）：
#   1. ~~零交互~~ 已于 2026-10-09 经主人拍板解除：现有 3 个观察型选项（推门／凑近看门牌／不碰），仍⛔ 无谜题／无锁／无门禁／无超时，仍可随时跳过（规格见设计文档 §九·3）。
#   2. 一次性——只走三周目不接受路径（label 在 script/manor.rpy），其余周目永不加载。
#   3. ⛔ 不碰 hidden_clue_ids——手帐空白是「这一次的表情」，不是惩罚，
#      更不会让玩家以为线索/存档丢了。纯展示态，改变量 `_bk_blank` 即可。
#
# 🚧 2026-10-03 P2-5 实装：门牌数据／乱序表／坐标／渲染屏。
#    对照 docs/02_系统设计/P2-5_崩坏空间_设计规格_20261003.md（10-16 已同步至 10-15 代码态，见该文档 §九）。
# ============================================================================

# 手帐「空白页」临时展示态。默认 False。
#   True 期间 notebook_3d 的列表页只留格线与一行说明，不列任何条目。
#   ⛔ 只影响渲染，绝不写 hidden_clue_ids。
default _bk_blank = False

# 门牌乱序表：十部奎因作品的 id 按**打乱的顺序**铺在走廊两侧。
#   🔴 乱序＝空间失序的一部分。⛔ 不得加序号（「第一本／第三本」之类一律禁写），
#      否则暗示顺序，等于把十部比拟关系排成台阶——那不是崩坏，那是目录。
define CORRIDOR_PLATE_ORDER = [
    "roman",
    "chinese",
    "japanese",
    "netherlands",
    "american",
    "french",
    "greek",
    "spanish",
    "egyptian",
    "siamese",
]

# 门牌坐标表：沿走廊纵深由近及远（size 递减＝透视），左右交替。
#   ⛔ 不做移动操控，坐标即固定位置；「走不到头」靠三段走廊视频（movie/manor_corridor_1~3.webm，各 18s＝54s）连续播放营造（2026-10-07 起，原 ATL 往返已撤）。
define CORRIDOR_PLATE_POS = [
    (230, 470, 30),    # 最左近
    (1050, 470, 30),   # 最右近
    (300, 400, 26),
    (985, 405, 26),
    (390, 355, 22),
    (900, 360, 22),
    (470, 325, 18),
    (820, 330, 18),
    (560, 312, 15),    # 近尽头，左
    (720, 314, 15),    # 近尽头，右
]

# 组装后的门牌规格（只读，供 screen 消费）。
#   ⚠ 顶层推导式在 Ren'Py 里作用域不稳，走 init python 显式构建。
#   🔴 ⛔ 不许配 `default CORRIDOR_PLATE_SPECS = []`：defaults 阶段在 init python **之后**
#      执行（实测：init 里塞进 store 的值被 default 覆盖回 []，探针 count=0 事故），
#      所以这里只有 init python 一条写入路径，且必须带 store. 前缀。
init python:
    # 🔴 init python 块内**裸名赋值不落 store**（只活到这一轮 init）→
    #   探针实测 CORRIDOR_PLATE_SPECS 恒为 default 的 []（count=0 事故）。必写 store. 前缀。
    _q_by_id = {w["id"]: w for w in QUINN_WORKS}
    _order = CORRIDOR_PLATE_ORDER
    _pos = CORRIDOR_PLATE_POS
    store.CORRIDOR_PLATE_SPECS = [
        dict(
            id=_pid,
            x=_pos[i][0],
            y=_pos[i][1],
            size=_pos[i][2],
            # 🔴 门控口径与 screens/quinn_works.rpy 完全一致（persistent.max_layer_ever >= reveal_layer）：
            #   没翻开的卡一律显示墨点「？？？」，⛔ 不提前剧透。
            text=_q_by_id[_pid]["title"],
            layer=_q_by_id[_pid]["reveal_layer"],
        )
        for i, _pid in enumerate(_order)
    ]

# 门牌文字层。modal False —— ⛔ 不能 modal，否则 pause 期间会把玩家卡死。
# 敞在 bg 之上、say 之下（zorder 5），玩家点过去也只是「跳过」，不会产生任何分支。
# 🔴 2026-10-29：加 omit 参数（P.T. 微差三巡用）。
#   omit = 要**隐去**的门牌 id 序列（None ＝ 全部显示，即基线）。
#   ⛔ 只做"少一块"，⛔ 不加任何序号/计数文字到屏上（判据：不得暗示顺序）。
#   ⛔ 不碰坐标/字号/颜色——omit 只跳过渲染，其余原样。
# 🔴 2026-11-02：加 replace 参数（逆向实装 #2 找不同·门牌文字变化用）。
#   replace = {plate_id: new_text}，把已解锁门牌的标题文字**换成** new_text。
#   ⛔ 只做"换词"，⛔ 不加任何序号/计数文字到屏上（C3 零分母）。
#   ⛔ 只作用于已解锁门牌——未解锁仍显示「？？？」，⛔ 不提前剧透。
#   ⛔ 不碰坐标/字号/颜色——replace 只改文字，其余原样。
#   ⛔ 替换文字必须是**现象层**（另一部真实书名），⛔ 不揭示因果/推理/归因（C7/C17）。
screen break_corridor_plates(omit=None, replace=None):
    zorder 5

    for _spec in CORRIDOR_PLATE_SPECS:
        if omit and _spec["id"] in omit:
            pass
        else:
            $ _unlocked = persistent.max_layer_ever >= _spec["layer"]
            # replace 优先：仅当已解锁且该块在 replace 表里，才用替换文字。
            #   ⛔ 未解锁（"？？？"）时⛔ 不替换——否则会把"这块本无书"暴露出来（C1）。
            $ _plate_label = _spec["text"] if _unlocked else "？？？"
            if _unlocked and replace and _spec["id"] in replace:
                $ _plate_label = replace[_spec["id"]]
            # 🔴 Bug#59 修正：原 `at (_spec["x"], _spec["y"])` —— Ren'Py 属性值里的
            #   方括号字符串会被当"属性名"再求值：`x`/`y` 被解析为对（整数）的属性访问
            #   → TypeError: 'int' object is not callable → manor.rpy:148
            #   `show screen break_corridor_plates`（大宅走廊演出）一显示就崩。
            #   修：$ 预取为普通局部名（不带方括号），属性值直接引用。
            $ _plate_x = _spec["x"]
            $ _plate_y = _spec["y"]
            $ _plate_size = _spec["size"]
            # Bug#59 终修（2026-10-07）：此前"修复"仍写 at (_plate_x, _plate_y)——
            #   at 要 transform，传 (int,int) 照样 int() not callable。坐标必须用 pos。
            text _plate_label:
                pos (_plate_x, _plate_y)
                size _plate_size
                color "#c8b898"
                bold True
                text_align 0.0
