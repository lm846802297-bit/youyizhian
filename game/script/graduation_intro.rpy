# ============================================================================
# script/graduation_intro.rpy
# 最终推理 —— 改成不剧透的版本
# ============================================================================

label graduation_intro:
    centered "—— 该把看过的那些，再想一遍了 ——"
    pause 2

    "你看过的、听见的，都在你手里了。"
    pause 1.5
    "现在，是时候想想了。"
    pause 2

    "这座洋馆里发生的一切，背后都有规则。"
    pause 1.5
    "密室为什么是密室？"
    pause 1.5
    "证词为什么对不上？"
    pause 2

    "把所有碎片拼起来吧。"
    pause 2.5

    # ★ 真弹毕业考试屏（原 label 播完台词就 return，屏根本没接）。
    # 判定用集合匹配：三槽集齐即毕业；不通过也能看完结局（静默失败，不唯一堵死）。
    # 每次进终局先清空槽——否则上次拼的碎片残留，二周目进来屏是脏的。
    $ grad_slots = [[], [], []]
    $ grad_cursor = 0
    call screen rules_graduation_screen()
    $ grad_review_available = True

    if _return == "submit":
        if grad_all_ok():
            $ unlock_achievement("graduated")
            centered "—— 你看穿了这座馆的三条规则 ——"
            pause 2
            "（原来如此……从不改变的是现象，被借走的是眼睛，而写答案的人，一路推到了你。）"
            pause 2.5
        else:
            centered "—— 你拼出了一个版本 ——"
            pause 2
            "（也许还不全。但没关系——这座馆从来不给唯一答案，你有你的归纳。）"
            pause 2.5

    return
