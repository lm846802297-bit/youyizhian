# ============================================================================
# systems/chessboard_reasoning.rpy —— 棋盘推理系统（海猫鸣泣之时风格）
# ----------------------------------------------------------------------------
# 把螺旋六层的每一层做成一个"推理棋盘"
# 玩家从线索卡堆里选卡片，摆到棋盘的空位上
# 摆对了就解锁该层的真相
# ============================================================================
init offset = -3


# ============================================================================
# 数据：各层棋盘配置
# ============================================================================
define CHESSBOARD_LEVELS = {
    "L1": {
        "title": "现场复盘",
        "description": "把刚才确认的事实与推论摆在一起。",
        "slots": [
            {"id": "concealment", "question": "第三颗头藏在：", "answer": "尸体之内"},
            {"id": "beheading", "question": "尸检所见：", "answer": "活体斩首"},
            {"id": "identity", "question": "斩首使什么成为可能：", "answer": "身份替换"},
        ],
        "clue_pool": ["尸体之内", "衣帽架", "活体斩首", "死后斩首",
                      "身份替换", "遮掩死因", "谎报时间", "备用钥匙"],
        "reward_flag": None,  # R01/R02 在进入复盘前已经发放。
    },
    "L2": {
        "title": "第二层 · 绞刑塔的伏笔",
        "description": "绞刑塔上吊着的是谁？为什么？",
        "slots": [
            {"id": "hanged", "question": "被吊的人是：", "answer": "管家"},
            {"id": "time", "question": "死亡时间：", "answer": "凌晨三点"},
            {"id": "motive", "question": "动机是：", "answer": "知道了太多秘密"},
        ],
        "clue_pool": ["管家", "女仆", "侦探", "凌晨三点", "正午", "午夜十二点", "知道了太多秘密", "被人复仇"],
        "reward_flag": "R03",
    },
    "L3": {
        "title": "第三层 · 证词的矛盾",
        "description": "三个人的证词里，哪里有矛盾？",
        "slots": [
            {"id": "liar", "question": "说谎的人是：", "answer": "山部"},
            {"id": "contradiction", "question": "矛盾点在：", "answer": "时间不对"},
        ],
        "clue_pool": ["山部", "八千代", "我", "时间不对", "地点不对", "人物不对"],
        "reward_flag": "R08",
    },
}


# ============================================================================
# 状态：当前棋盘
# ============================================================================
default current_board_level = None
default current_board_slots = []
default current_board_selections = {}


# ============================================================================
# 函数：启动棋盘推理
# ============================================================================
label start_chessboard(level_id):
    $ current_board_level = level_id
    $ current_board_selections = {}
    $ level_data = CHESSBOARD_LEVELS[level_id]
    $ current_board_slots = level_data["slots"]

    call screen chessboard_screen()
    if _return == "solved":
        $ _board_reward = CHESSBOARD_LEVELS[level_id]["reward_flag"]
        if _board_reward and not has(_board_reward):
            $ add_clue(_board_reward)
        $ renpy.notify("（这些线索，摆得通。）")
    return


# ============================================================================
# Screen：棋盘推理界面
# ============================================================================
screen chessboard_screen():
    modal True
    zorder 100
    default board_target = None

    add Solid("#1a1a1a")

    if current_board_level and current_board_level in CHESSBOARD_LEVELS:
        $ level_data = CHESSBOARD_LEVELS[current_board_level]
        # 🔴 dict 点访问修复（B1 同源·第 6 处）：level_data 是 dict，点访问全崩
        $ _cb_title = level_data["title"]
        $ _cb_desc = level_data.get("description", "")

        # 标题
        text "♟️ 棋盘推理 · [_cb_title]":
            xalign 0.5
            yalign 0.05
            size 28
            color "#cdbfa0"
            bold True

        # 装饰线
        add "#b8924a" xalign 0.5 yalign 0.09 xsize 450 ysize 1

        # 说明
        text "[_cb_desc]":
            xalign 0.5
            yalign 0.12
            size 16
            color "#888"

        # 左侧：棋盘（空位）
        frame:
            xalign 0.25
            yalign 0.2
            xsize 450
            ysize 400
            background "#2a2520"
            padding (25, 25, 25, 25)

            has vbox
            text "🎯 棋盘 · 摆放答案":
                xalign 0.5
                size 20
                color "#8b7355"
                bold True

            null height 20

            # 空位列表
            vbox:
                spacing 18
                xalign 0.5

                for slot in current_board_slots:
                    $ slot_id = slot["id"]
                    $ selected = current_board_selections.get(slot_id, "")

                    button:
                        action SetScreenVariable("board_target", slot_id)
                        selected (board_target == slot_id)
                        xfill True
                        padding (10, 7)
                        background ("#544838" if board_target == slot_id else "#3a3530")
                        hover_background "#544838"
                        hbox:
                            spacing 8
                            text slot["question"] size 17 color "#cdbfa0"
                            text (selected or "……") size 17 color "#f3e2bc"

        # 右侧：线索卡堆
        frame:
            xalign 0.75
            yalign 0.2
            xsize 450
            ysize 400
            background "#2a2520"
            padding (25, 25, 25, 25)

            has vbox
            text "先选左边一格，再放入线索":
                xalign 0.5
                size 20
                color "#8b7355"
                bold True

            null height 20

            # 线索卡网格
            grid 2 4:
                spacing 15
                xalign 0.5

                for clue in level_data["clue_pool"]:
                    button:
                        action (SetDict(current_board_selections, board_target, clue)
                                if board_target is not None else None)
                        xsize 180
                        ysize 50
                        background "#3a3530"
                        hover_background "#cdbfa0"

                        text clue:
                            xalign 0.5
                            yalign 0.5
                            size 16
                            color "#f3e2bc"

        # 底部按钮
        hbox:
            xalign 0.5
            yalign 0.92
            spacing 40

            textbutton "提交答案":
                action If(chessboard_answer_correct(), Return("solved"),
                          Function(renpy.notify, "（这些线索，还没对上。）"))
                text_color "#cdbfa0"
                text_size 18

            textbutton "清空重填":
                action [SetVariable("current_board_selections", {}), SetScreenVariable("board_target", None)]
                text_color "#888"
                text_size 16

            textbutton "离开":
                action Return()
                text_color "#888"
                text_size 16


# ============================================================================
# 函数：检查答案
# ============================================================================
init python:
    def chessboard_answer_correct():
        config_row = CHESSBOARD_LEVELS.get(current_board_level)
        return bool(config_row and all(
            current_board_selections.get(slot["id"]) == slot["answer"]
            for slot in config_row["slots"]
        ))
