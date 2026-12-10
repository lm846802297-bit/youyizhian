# ============================================================================
# systems/partner_reasoning_check.rpy —— 搭档推理纠错
# 主角推理错了，搭档会提醒你哪里不对
# ============================================================================
init offset = -3

# 搭档推理纠错（2026-10-02 换本作真实题；原为 generic 壳"丝线锁门/手表慢20分钟"）
define REASONING_QUESTIONS = [
    {
        "id": "q1",
        "requires": ("H21",),
        "question": "保险柜上覆着一层均匀的薄灰——是不是说明，根本没人动过它？",
        "choices": ["能，灰均匀就表示没人碰过", "仅凭覆灰还不能下结论", "能，灰一定是自己落上去的", "能，灰面能告诉我们是谁开过柜门"],
        "correct": "仅凭覆灰还不能下结论",
        "partner_hint": "先区分你看到的，和你从中推出来的。",
    },
    {
        "id": "q2",
        "requires": ("H08",),
        "question": "畝傍遗体被发现的地点，能不能单独证明他就是在那里遇害的？",
        "choices": ["能，发现地点就是遇害地点", "能，只要遗体在室内就可以", "不能，还要核对其他现场证据", "能，只要没人亲眼看到遗体被搬动"],
        "correct": "不能，还要核对其他现场证据",
        "partner_hint": "把发现遗体的地点和案发地点分开想。",
    },
]

init python:
    def partner_review_questions():
        return tuple(q for q in REASONING_QUESTIONS if all(has(key) for key in q["requires"]))

    def partner_review_choice(questions, index, choice):
        if choice != questions[index]["correct"]:
            return Notify(questions[index]["partner_hint"])
        if index + 1 >= len(questions):
            return [Notify("问到这，搭档没再拦你。"), Hide("partner_reasoning_check_screen")]
        return [Notify("对上了。"), SetScreenVariable("partner_step", index + 1)]


screen partner_reasoning_check_screen():
    modal True
    zorder 100
    default partner_step = 0
    key "game_menu" action Hide("partner_reasoning_check_screen")
    add Solid("#1a1a1a", xysize=(config.screen_width, config.screen_height))

    text "搭档提醒":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 350 ysize 1
    text "推理错了，搭档会拦你一把——只拦和现场对不上的地方":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    $ questions = partner_review_questions()
    if 0 <= partner_step < len(questions):
        $ q = questions[partner_step]

        # 问题
        frame:
            xalign 0.5 yalign 0.2 xsize 800 ysize 150 background "#2a2520" padding (25, 25, 25, 25)
            text q["question"]:
                size 20 color "#f3e2bc" bold True xalign 0.5 yalign 0.5

        # 选项
        vbox:
            xalign 0.5 yalign 0.45 spacing 15
            for opt in q["choices"]:
                button:
                    action partner_review_choice(questions, partner_step, opt)
                    xsize 500 ysize 50 background "#3a3530" hover_background "#cdbfa0"
                    text opt:
                        xalign 0.5 yalign 0.5 size 16 color "#f3e2bc"

    textbutton "关闭":
        action Hide("partner_reasoning_check_screen") xalign 0.5 yalign 0.94 text_color "#888" text_size 14
