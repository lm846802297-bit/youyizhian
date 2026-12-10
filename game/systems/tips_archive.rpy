# ============================================================================
# systems/tips_archive.rpy —— 推理手记动态填充
# ----------------------------------------------------------------------------
# 随着游戏推进，自动补充推理小知识。
#
# 🔴 2026-10-30 修三个问题（判据 35zx 的筛查器首跑抓到）：
#   ① **tip2/tip3/tip4 永不显示**：`unlocked_tips` 原为硬编码 6 条、
#      **全库零写入** ⇒ 这三条（不在场证明／死亡时间／证词不可靠）
#      玩家永远看不到。但该屏已挂在 toolbox（玩家可达）⇒ 真死内容。
#      ⇒ 改为**按已得线索/已达层**自动解锁（见 TIP_UNLOCK）。
#   ② **变相暴露缺口（C3）**：原 `else` 分支对每条未解锁词条各渲染一个
#      「？？？（继续走下去，会多几条）」⇒ 玩家数占位就知道还差几条。
#      ⇒ 改为**未解锁就不占位**（列表只按已解锁过滤，与 `notebook.rpy`
#      的「收集即披露」同款纪律：不写"暂无"、不写"未解锁"、不留锁定态）。
#      该问题 `check_zero_denominator.py` 抓不到——它只抽
#      text/notify/textbutton/centered 的字面形态，`else` 块里的占位
#      不在抽取面内（器自述「0 处 ≠ 玩家面全部干净」）。
#   ③ 「？？？」本身是**系统腔提示**（铁律 B 禁「未解锁／进度不足」）。
#
# ⛔ 文案纪律：tips 文本只讲**通用推理常识**，⛔ 不解释本作任何案件的
#    成立与否（否则等于替玩家破案，违「系统不得代劳推理」）。
# ============================================================================
init offset = -3

# TIPS列表（按解锁顺序）
define TIPS_LIST = [
    {"id": "tip1", "title": "密室的定义", "text": "密室不是'房间里没人'，而是'门窗从内部反锁，凶手无法从外面进入'。"},
    {"id": "tip2", "title": "不在场证明", "text": "不在场证明不是'我没去'，而是'我在另一个地方，有证据证明'。"},
    {"id": "tip3", "title": "死亡时间", "text": "死亡时间是法医根据尸体现象推断的，不是精确到分钟的。"},
    {"id": "tip4", "title": "证词不可靠", "text": "人会记错、会撒谎、会被误导——证词只能作为线索，不能作为证据。"},
    {"id": "tip5", "title": "国名系列", "text": "埃勒里·奎因写过一串侦探小说，书名都按着「国名＋一个物件」排——《荷兰鞋之谜》《中国橘子之谜》这一类。"},
    {"id": "tip6", "title": "比拟杀人", "text": "照着一本书、一幅画、一出戏的样子布置现场。死法不是随便挑的，是抄来的。"},
    {"id": "tip7", "title": "地狱之门", "text": "这座宅子礼拜堂里那扇旧铁门，今镜家的人管它叫地狱之门。"},
    {"id": "tip8", "title": "断头台", "text": "法国大革命时候用的旧刑具——这宅子里居然也搬进来一架，说是某位先人的遗好。"},
    {"id": "tip9", "title": "材料的脾气", "text": "同是写下的东西，分量不一样：信可以找人代笔、仿签；唱片不会说谎，可它哪一面朝上是被人摆过的；日记只对写它的那个人诚实。读到一句，先问问它是从哪种纸上、谁的手里到你眼前的。"},
]

# ── 解锁条件（按「玩家已经看到什么」决定，⛔ 不按章节号硬塞）──────────────
#   tip1/tip5–tip9：开场就在（通用常识与本作常识，见下 note）
#   tip2 不在场证明 ← 听到第一次「不在场证明」（d1 畝傍/辻村段）
#   tip3 死亡时间   ← 拿到 H06「死亡推定时间」
#   tip4 证词不可靠 ← 拿到 H30「额发与身手」（玩家第一次意识到"她说的话"有诈）
#
# ⚠️ 为什么用「已得线索/已看过的说法」而不是「当前天数」：
#   天数只能保证早到，不能保证玩家真的注意到了那件事；
#   线索持有才是「他确实见过这个」的结实证据。
define TIP_UNLOCK = {
    "tip2": ("seen", "alibi"),     # 剧本在首次成段讨论"不在场证明"处 tip_mark_seen("alibi")
    "tip3": ("clue", "H06"),
    "tip4": ("clue", "H30"),
}

default unlocked_tips = ["tip1", "tip5", "tip6", "tip7", "tip8", "tip9"]  # 开场就在的那批
default tip_seen = []   # 剧本书里「玩家看到过哪些概念」的痕迹（⛔ 不是线索、不上玩家面）

# ⛔ 说明：开场即给的 6 条不是"漏写解锁"，是设计——它们要么是本作已摆在
#   玩家眼前的东西（地狱之门／断头台的名字，tip7/tip8），要么是阅读这类
#   小说的常识（国名系列／比拟杀人，tip5/tip6）。剩下 3 条要玩家自己走到
#   那一步才补（判据 35zx：凡「固定初值」必有增补路径，否则就是死内容）。

init python:
    def tip_mark_seen(tag):
        """记下「玩家确实看到过这个概念」。⛔ 不弹提示、✗ 不进手帐、⛔ 不算线索。

        ⚠️ 为什么不复用 `add_flag`／clue id：`check_rpy` 的 [C-06] 会判
        `has()` 引用未注册 flag——灌一个自造的 `U_TIP_*` 进 clue 体系既过不了门禁，
        也会污染线索计数口径。这里用一个**本系统自己的小集合**，边界干净。
        """
        if tag not in store.tip_seen:
            store.tip_seen.append(tag)

    def refresh_tips():
        """按当前已知信息补齐 unlocked_tips（幂等）。⛔ 不打任何提示。

        调用点：`tips_archive_screen` 打开时（见屏内 `on "show"`），
        这样玩家不必"先做某事再打开"才知道有新词条——打开就有。
        """
        for tid, (kind, key) in TIP_UNLOCK.items():
            if tid in store.unlocked_tips:
                continue
            ok = False
            if kind == "clue":
                ok = key in store.collected
            elif kind == "seen":
                ok = key in store.tip_seen
            if ok:
                store.unlocked_tips.append(tid)


screen tips_archive_screen():
    modal True
    zorder 100
    key "K_ESCAPE" action Hide("tips_archive_screen")
    add Solid("#1a1a1a", xysize=(1280, 720))
    # 每次打开都按最新进度补齐（幂等；⛔ 不弹"解锁新词条"提示）
    on "show" action Function(refresh_tips)

    text "推理手记":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 200 ysize 1
    # 🔴 2026-10-10 修（宪法 C3）：原写「已读到 [len]/[len(TIPS_LIST)] 则」＝x/N
    # 🔴 2026-10-30 再修：未解锁项**不占位**（原 else 分支每条渲染一个"？？？"，
    #   等于把缺口画给玩家数）。现在列表只出现已解锁的那几条。
    text "一路走来的推理手记":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # TIPS列表 —— ⛔ 只渲染已解锁项，未解锁不占位、不留锁定态
    viewport:
        xalign 0.5 yalign 0.2 xsize 900 ysize 650
        scrollbars "vertical"
        mousewheel True
        frame:
            xfill True
            background "#2a2520"
            padding (25, 25, 25, 25)
            vbox spacing 15:
                for tip in TIPS_LIST:
                    if tip["id"] in unlocked_tips:
                        frame:
                            xfill True background "#3a3530" padding (15, 15, 15, 15)
                            vbox spacing 8:
                                text tip["title"]:
                                    size 18 color "#cdbfa0" bold True
                                text tip["text"]:
                                    size 14 color "#f3e2bc"

    textbutton "关闭":
        action Hide("tips_archive_screen") xalign 0.5 yalign 0.94 text_color "#888" text_size 14
