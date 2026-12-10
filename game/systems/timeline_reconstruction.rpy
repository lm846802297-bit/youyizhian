# ============================================================================
# systems/timeline_reconstruction.rpy —— 时间线排序与事件重建
# ----------------------------------------------------------------------------
# 灵感：ABC谋杀案 + Ethan Carter
# 把事件卡片排到时间轴上，排出来就发现矛盾
# 本格感最强的硬核推理
# ----------------------------------------------------------------------------
# 🔴 2026-10-10 重做（原为占位 stub，两处硬缺陷）：
#
#   ① ⛔ 原 `TIMELINE_EVENTS` 是**虚构模板**——「山部走进书房」「警察破门而入」等
#      在本作中**并无此情节**（全库 0 命中），会给玩家假信息，违反总方针⑤保真度优先。
#      ✅ 现改为**本作第 3 天（畝傍案）真实事件**，每条带 `src` 出处可回代码核对。
#
#   ② ⛔ 原 `verify_timeline()` **无条件 `add_clue("R08")`**——点一下即给，无需真正排序。
#      后果：R08 丧失「可错过性」（圣经 D.2 L2842：错过 R08 的玩家看不到「反对」选项），
#      且 R08 四条路径里的「小游戏」路径形同虚设。
#      ✅ 现改为**排对才给**；排错时静默提示，不给线索、不计数。
#
#   ③ ⛔ 第 3 天红线（见 `d3_amine.rpy:630/1585`）：⛔ 不得提比拟系统／国名系列／雾绘
#      （那些属第九章 L3）。⇒ 本屏事件文案严格限定**现象层**（谁在何时做了什么）。
#
# ⛔ 零分母／四不纪律：失败提示只说「顺序不对」，
#    ⛔ 不写「还差 N 个」「第 3 个错了」，⛔ 不出现 x/N 计数。
# ============================================================================
init offset = -3


# ============================================================================
# 数据：事件卡片（本作第 3 天 · 畝傍案真实时序）
# ----------------------------------------------------------------------------
# `order` 字段＝正确顺序（1 起）。`store.timeline_order` 存**当前**排列的 id 列表，
# 初值＝打乱后的错误顺序。⛔ 不用随机——固定初值才可复现，也让"重来"是同一道题。
# ⭐ 为什么是这五条：它们构成第 3 天**唯一被文本锁定的时序链**
#    （生前最后目击 → 走廊目击 → 10:40 发现首级 → 12:10 发现躯体 → 宫古午餐撞见）。
# ============================================================================
define TIMELINE_EVENTS = [
    {
        "id": "e1",
        "order": 1,
        "text": "畝傍还活着，独自在二楼自己的房间里",
        "src": "第三日·生前最后目击（d3_amine.rpy 案② 现象层：事发在畝傍自室）",
    },
    {
        "id": "e2",
        "order": 2,
        "text": "有人在二楼走廊看见「畝傍」走过",
        "src": "第三日·走廊目击（d3_amine.rpy:1026-1028 木更津「就是畝傍自己啊」+ H39「看漏的人」）",
    },
    {
        "id": "e3",
        "order": 3,
        "text": "日纱的尖叫从二楼传来——发现畝傍的首级（十点四十分左右）",
        "src": "第三日（d3_amine.rpy:500「我们听到日纱的尖叫、发现畝傍的首级是在十点四十分左右」）",
    },
    {
        "id": "e4",
        "order": 4,
        "text": "十二点十分，在储藏室找到畝傍的躯体",
        "src": "第三日（d3_amine.rpy:501「现在，十二点十分，找到了畝傍的身体」）",
    },
    {
        "id": "e5",
        "order": 5,
        "text": "宫古为准备午饭去储藏室取食物，撞见现场",
        "src": "第三日（d3_amine.rpy:512-513「发现身体的是一个名叫宫古的伙房女佣」「为了准备午饭」）",
    },
]

# 打乱后的初始顺序（玩家要把它排回 1→5）
define TIMELINE_INITIAL_ORDER = ["e3", "e1", "e4", "e2", "e5"]


# ============================================================================
# 状态：当前排列
# ============================================================================
default timeline_order = []


# ============================================================================
# 排序辅助（纯 Python；屏内通过 Function(...) 调用）
# ============================================================================
init python:
    def tr_expected_order():
        return [e["id"] for e in sorted(TIMELINE_EVENTS, key=lambda e: e["order"])]

    def tr_get_order():
        """只接纳完整排列；旧档异常状态显示打乱初值，不在绘制时写存档变量。"""
        cur = getattr(store, "timeline_order", None)
        expected = tr_expected_order()
        if isinstance(cur, (list, tuple)) and len(cur) == len(expected):
            if all(cur.count(eid) == 1 for eid in expected):
                return list(cur)
        return list(TIMELINE_INITIAL_ORDER)

    def tr_is_solved():
        """只认每张卡恰好出现一次，且顺序正确的完整排列。"""
        return tr_get_order() == tr_expected_order()

    def tr_text_of(eid):
        for e in TIMELINE_EVENTS:
            if e["id"] == eid:
                return e["text"]
        return ""

    def tr_move_up(eid):
        """上移一位（已首位则不动）。"""
        cur = tr_get_order()
        i = cur.index(eid) if eid in cur else -1
        if i > 0:
            cur[i - 1], cur[i] = cur[i], cur[i - 1]
            store.timeline_order = cur
        renpy.restart_interaction()

    def tr_move_down(eid):
        """下移一位（已末位则不动）。"""
        cur = tr_get_order()
        i = cur.index(eid) if eid in cur else -1
        if 0 <= i < len(cur) - 1:
            cur[i + 1], cur[i] = cur[i], cur[i + 1]
            store.timeline_order = cur
        renpy.restart_interaction()

    def tr_reset():
        store.timeline_order = list(TIMELINE_INITIAL_ORDER)
        renpy.restart_interaction()

    # 兼容旧调用点（toolbox_menu 等可能仍引 move_event_up）
    def move_event_up(event_id):
        tr_move_up(event_id)

    def tr_available():
        # 第九章先给出不识日语的事实，玩家才能从时间线取得读法。
        return has_clue("H53")

    def verify_timeline():
        """排序正确且已经取得剧情材料时才发放 R08。"""
        if not tr_available():
            return False
        if tr_is_solved():
            renpy.notify("✅ 时间线排好了！——「她看不懂日语。」一个读不懂日文的人，不可能把《日本樫鸟之谜》编进那堵墙。")
            if not has_clue("R08"):
                add_clue("R08")
            return True
        # ⛔ 零分母：只说"顺序不对"，不写第几个错、还差几个
        renpy.notify("顺序还不对——再看看这些事的先后。")
        return False

    def verify_timeline_ui():
        """按钮封装：⛔ 吞掉 verify_timeline 的布尔返回值。

        🔴 2026-10-11 修（35eb 族）：`Function(verify_timeline)` 恒返回
        True/False ⇒ `behavior.run()` 返回非 None ⇒ `Button.event` 返回非 None
        ⇒ Ren'Py 结束当前交互（core.py:2776 `while rv is None:`）。宿主
        screen timeline_reconstruction_screen 由 systems/toolbox_menu.rpy:437
        `ShowTransient("timeline_reconstruction_screen")` 打开，属 Show 语境
        ⇒ 点「提交顺序」即关屏，本函数里那句 renpy.notify 的判定反馈看不到。

        返回语义保留在 verify_timeline 本体，按钮走本封装。
        """
        verify_timeline()


# ============================================================================
# Screen：时间线重建界面
# ============================================================================
screen timeline_reconstruction_screen():
    modal True
    zorder 100
    key "K_ESCAPE" action Hide("timeline_reconstruction_screen")
    $ _tr_available = tr_available()

    add Solid("#1a1a1a", xysize=(1280, 720))

    text "⏳ 时间线重建 · 事件排序":
        xalign 0.5
        yalign 0.04
        size 26
        color "#cdbfa0"
        bold True

    add "#b8924a" xalign 0.5 yalign 0.075 xsize 350 ysize 1

    text "把事件按正确的时间顺序排好——排完就会发现矛盾":
        xalign 0.5
        yalign 0.1
        size 14
        color "#888"

    frame:
        xalign 0.5
        yalign 0.3
        xsize 1040
        ysize 440
        background "#2a2520"
        padding (20, 20, 20, 20)

        has vbox
        text "📇 事件卡片（▲▼ 调整顺序）：":
            size 16
            color "#8b7355"
            bold True

        null height 12

        vbox:
            spacing 8
            xalign 0

            $ _tr_cur = tr_get_order() if _tr_available else []
            for _tr_i, _tr_eid in enumerate(_tr_cur):
                hbox:
                    spacing 12
                    xalign 0

                    text str(_tr_i + 1) + ".":
                        size 16
                        color "#8b7355"
                        yalign 0.5
                        xsize 30

                    textbutton "▲":
                        action Function(tr_move_up, _tr_eid)
                        xsize 38
                        ysize 38
                        text_size 15

                    textbutton "▼":
                        action Function(tr_move_down, _tr_eid)
                        xsize 38
                        ysize 38
                        text_size 15

                    text tr_text_of(_tr_eid):
                        size 15
                        color "#f3e2bc"
                        yalign 0.5

    hbox:
        xalign 0.5
        yalign 0.9
        spacing 30

        textbutton "✅ 验证排序":
            sensitive _tr_available
            action Function(verify_timeline_ui)
            text_color "#cdbfa0"
            text_size 16

        textbutton "🔄 重置":
            sensitive _tr_available
            action Function(tr_reset)
            text_color "#888"
            text_size 14

        textbutton "关闭":
            action Hide("timeline_reconstruction_screen")
            text_color "#888"
            text_size 14

