# ============================================================================
# systems/stepwise_quiz.rpy —— 阶梯式强制推理提问
# 灵感：奥术律师 Tyrion Cuthbert
# 调查到关键节点时，游戏停下来问你具体问题——答对才继续
# ============================================================================
init offset = -3

# 只回看已取得的现场证据，不替玩家裁定密室成因。
define L1_QUIZ = [
    {"clue": "H18", "question": "地狱之门的门扉上部，有什么痕迹？", "answer": "有赤豆大小的贯穿小孔", "options": ["有赤豆大小的贯穿小孔", "有一道长裂缝", "嵌着一块玻璃", "有一排铁钉"]},
    {"clue": "H21", "question": "保险柜表面的灰，是什么样的？", "answer": "薄薄一层，覆得很匀", "options": ["厚厚一层，堆在一角", "薄薄一层，覆得很匀", "只积在把手上", "表面没有灰"]},
    {"clue": "H02", "question": "伊都的头颅是在哪里发现的？", "answer": "地狱之门内", "options": ["保险柜里", "唱片旁", "地狱之门内", "门厅的衣帽架上"]},
]

init python:
    def stepwise_quiz_ready():
        return all(has(question["clue"]) for question in L1_QUIZ)

    def stepwise_quiz_choice(step, choice):
        if choice != L1_QUIZ[step]["answer"]:
            return Notify("（这条和现场对不上，换一个试试。）")
        if step + 1 == len(L1_QUIZ):
            return [Notify("（现场的记录重新对上了。）"), Hide("stepwise_quiz_screen")]
        return [Notify("（嗯，和现场对得上。）"), SetScreenVariable("quiz_step", step + 1)]


screen stepwise_quiz_screen():
    modal True
    zorder 100
    default quiz_step = 0
    key "game_menu" action Hide("stepwise_quiz_screen")
    add Solid("#1a1a1a", xysize=(config.screen_width, config.screen_height))

    # 🔴 2026-10-10 修（宪法 C3 零分母）：原写
    #   「—— 现场的三个问题 · 第 [current_quiz_step+1] / [len(L1_QUIZ)] 题 ——」
    #   —— 「第 x / y 题」命中 §一·补2 b3.3 第①类（x/N）＋ 第③类（序数）。
    #   ⇒ 去分母与序数；「三个问题」是**题干自带的叙事信息**（下一行文案就是
    #      「试着用你手里的现象，回答这三问。」）⇒ ⛔ 不因去计数而丢失。
    text "—— 现场的三个问题 ——":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 350 ysize 1
    text "试着用你手里的现象，回答这三问。":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 问题
    if stepwise_quiz_ready() and 0 <= quiz_step < len(L1_QUIZ):
        $ q = L1_QUIZ[quiz_step]
        frame:
            xalign 0.5 yalign 0.2 xsize 800 ysize 150 background "#2a2520" padding (25, 25, 25, 25)
            text q["question"]:
                size 22 color "#f3e2bc" bold True xalign 0.5 yalign 0.5

        # 选项
        vbox:
            xalign 0.5 yalign 0.45 spacing 15
            for opt in q["options"]:
                button:
                    action stepwise_quiz_choice(quiz_step, opt)
                    xsize 500 ysize 50 background "#3a3530" hover_background "#cdbfa0"
                    text opt:
                        xalign 0.5 yalign 0.5 size 16 color "#f3e2bc"

    textbutton "关闭":
        action Hide("stepwise_quiz_screen") xalign 0.5 yalign 0.94 text_color "#888" text_size 14
