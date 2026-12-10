# ============================================================================
# systems/personality_interrogation.rpy —— 对话式问询（2026-10-30 重写）
# ----------------------------------------------------------------------------
# 原名「人格特质导向审讯」：三档人格属性 vs 门槛判定，`renpy.notify` 直接播报
# 「他承认他确实撒谎了／他全招了」＝替玩家下结论，违宪法「系统不得代劳推理」。
#
# ★ 本作改名「问询」：被问的是**日纱**（用人／保姆，H30「垂着额发的用人」、
#   H21「覆灰的保险柜」、H60「日纱的年纪」三处线索都指向她），⛔ 不是管家
#   ——原作里没有「管家」这个角色，那是通用占位。
#
# 🔴 三条设计纪律（本文件所有文案都受其约束）：
#   C1 不剧透：日纱的真身（椎月／替身）是全作核心机密，问她身份一律回避，
#      ⛔ 任何一档都不许把 H30「身手与年龄不相称」往上说成「她不是日纱」。
#   C3 不暴露计数与缺口：⛔ 不显示 x/5 分数、⛔ 不显示「已问到 N 句」、
#      ⛔ 不提示「还差几个」；挑不出话说明不对时**静默**，只让台词本身不对味。
#   系统不代劳推理：只说「她没有接这句」，⛔ 不写「你问倒了／你成功了／她撒谎了」。
#
# ★ 玩法：三档话术不是「属性够就通关」，而是**换一个角度重问同一件事**。
#   同一档反复用同一句，她只会把同样的话再说一遍（往复三次后就不再应答）。
#   不同的切入点能撬开不同的碎片（各档只开一条记录，⛔ 不设「集齐」提示）。
# ============================================================================
init offset = -3

# ── 三档话术（玩家可反复点，每档对应一条记录）──────────────────────────────
# key 只作内部标识，⛔ 不上玩家面（C4 编号不上玩家面）。
define PI_STYLES = [
    dict(key="detail",  label="问细节",   hint="把话往回拽，让她再说一遍那天早上的事。"),
    dict(key="manner",  label="问旁人",   hint="不提她，问别人眼里她是什么样。"),
    dict(key="still",   label="不说话",   hint="不问，只是看着她。"),
]

# ── 三档各自的「记录」：只写现象，⛔ 不含归因 ─────────────────────────────
# opener  = 玩家开口的那一句（旁白/主角台词，非系统播报）
# reply   = 日纱的反应（features 句，只说动作与神态）
# record  = 写进手帐的那一条（现象层，⛔ 不含「所以她是…」）
# silent  = 同一档重复问时的反应（递进冷淡，第三次起走 PI_EXHAUSTED）
define PI_BRANCHES = {
    "detail": dict(
        opener="「那天早上，你在门厅点灯之前，走过哪里？」",
        reply=[
            "（她把额前的头发往下按了按。）",
            "「……走廊。窗帘没拢好。」",
            "（她说完，就把手收进围裙里。）",
        ],
        record=dict(
            title="日纱的说辞",
            text="日纱说那天早上走的是走廊，理由是窗帘没拢好。问她走过哪里之前，她先按了一下额发。",
        ),
        silent=[
            "（她重复了一遍同样的话，一字不差。）",
            "（这一遍，她连手都没抬。）",
        ],
    ),
    "manner": dict(
        opener="「别人说起你的时候，都说你手脚利落。」",
        reply=[
            "（她没有立刻接话。）",
            "「……做得久了。」",
            "（她低下头，围裙的带子在指间绕了一下。）",
        ],
        record=dict(
            title="旁人对日纱的说法",
            text="问起旁人怎么看她，日纱只说「做得久了」。她的手脚不像做了几十年杂务的人那样迟缓。",
        ),
        silent=[
            "（「做得久了。」她又说了一遍。）",
            "（她不再解释。）",
        ],
    ),
    "still": dict(
        opener="（你不说话，只是看着她。）",
        reply=[
            "（她也看着你。额发下面的那部分，看不清。）",
            "（过了很久，她把手里的东西换到另一只手上。）",
            "「……还有事吗。」",
        ],
        record=dict(
            title="被看着的日纱",
            text="不问她的时候，她可以一直不说话。被看久了，她把手里的东西换到另一只手上。",
        ),
        silent=[
            "（她等着你开口。）",
            "（她把手里的东西又换了回去。）",
        ],
    ),
}

# 同一档第三次起：她不再应答（⛔ 不提示「问完了」，只是不再给新东西）
define PI_EXHAUSTED = [
    "（她摇了摇头。）",
    "「……我该去做事了。」",
]

# ── 运行时状态 ─────────────────────────────────────────────────────────────
# asked  : {style_key: 次数}，只用于「同一档重复」的文案递进，⛔ 不上玩家面
# opened : 已写进手帐的 style_key 集合（幂等，⛔ 不显示集齐与否）
default pi_asked = {}
default pi_opened = []

init python:
    def pi_open_record(style_key):
        """把该档的「记录」写进手帐（幂等）。⛔ 不给「获得」提示，避免暗示有用。"""
        if style_key in store.pi_opened:
            return
        br = PI_BRANCHES.get(style_key)
        if not br:
            return
        store.pi_opened.append(style_key)
        rec = br["record"]
        add_clue("PI_" + style_key, title=rec["title"], text=rec["text"], category="U",
                 silent=True)

    def pi_ask(style_key):
        """点一次某档话术。返回该播的台词列表（由宿主 label 逐句 renpy.say）。

        ⛔ 本函数不判对错——只回答「这一档这一次能撬开什么」。
        """
        br = PI_BRANCHES.get(style_key)
        if not br:
            return []
        n = store.pi_asked.get(style_key, 0)
        store.pi_asked[style_key] = n + 1

        if n == 0:
            # 第一次：说开场、她答、落一条记录
            pi_open_record(style_key)
            return [br["opener"]] + list(br["reply"])
        if n < len(br["silent"]) + 1:
            # 第二、三次：同一档重复 ⇒ 递进冷淡
            return [br["silent"][n - 1]]
        # 第四次起：不再应答
        return list(PI_EXHAUSTED)

    def pi_has_any_opened():
        """是否至少撬开过一条（⛔ 只用于收尾的一句旁白，不显示数量）。"""
        return bool(store.pi_opened)

    def pi_take_lines(style_key):
        """宿主 label 用：取出这次该播的台词（同时推进计数、落记录）。"""
        return list(pi_ask(style_key))


screen personality_interrogation_screen():
    modal True
    zorder 100
    add Solid("#1a1a1a", xysize=(1280, 720))

    text "🔎 问询 · 日纱":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 300 ysize 1
    text "她站在那里，等你开口。":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 话术选项（⛔ 不显示任何数值/分数/进度）
    frame:
        xalign 0.5 yalign 0.2 xsize 820 ysize 500 background "#2a2520" padding (30, 30, 30, 30)
        has vbox spacing 22

        for st in PI_STYLES:
            button:
                xfill True
                background "#3a3530" hover_background "#4a443c"
                padding (20, 16)
                action Return(st["key"])
                vbox spacing 6:
                    text st["label"] size 18 color "#f3e2bc" bold True
                    text st["hint"] size 13 color "#8b8073"

    textbutton "不问了":
        action Return(None)
        xalign 0.5 yalign 0.9 text_color "#888" text_size 15


# ── 宿主 label：玩家真正进入问询的入口 ────────────────────────────────────
# 用法（剧本内）：call interrogate_hisae
# ⚠️ 必须是 label 而不是只给 screen：屏幕要点多次、每次都要播台词，
#    只有 label 循环才能让 `call screen` 的返回值驱动多轮对话。
label interrogate_hisae:
    $ _pi_cont = True
    while _pi_cont:
        call screen personality_interrogation_screen()
        $ _pi_key = _return
        if _pi_key is None:
            $ _pi_cont = False
        else:
            $ _pi_lines = pi_take_lines(_pi_key)
            while _pi_lines:
                # ⚠️ Ren'Py 不允许「变量单行」当 say 语句，必须走 renpy.say(None, ...)
                $ renpy.say(None, _pi_lines.pop(0))
    # 收尾：按「有没有撬开过」给一句不同的旁白，⛔ 不报数量、不给结论
    if pi_has_any_opened():
        "（她把手在围裙上按了一下，像是要把刚才的话抹平。）"
    else:
        "（她一直等到你让开。）"
    return
