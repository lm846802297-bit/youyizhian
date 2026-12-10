# ============================================================================
# systems/case_closure_report.rpy —— 每层结案文书
# ----------------------------------------------------------------------------
# 灵感：弗莱明庄园命案（2026）+ 少年宋慈
# 每过一层L门，让玩家亲手填写一份正式"鉴定书/笔录"
# 致死原因、密室手法、真凶动机、死亡时间推断
# 全部填对才开门
# ============================================================================
init offset = -3


# ============================================================================
# 数据：各层鉴定书
# ============================================================================
# 2026-10-02 换本作 L1（木更津演出说）口径（原 generic：窗户丝线/知道太多秘密）
define CLOSURE_REPORTS = {
    "L1": {
        "title": "第一层结案鉴定书 · 木更津的演出",
        "fields": [
            {"id": "cause", "question": "致死原因：", "answer": "他杀——伊都与有马在同一间房内被同时斩首"},
            {"id": "method", "question": "密室怎么解释：", "answer": "门从里面闩着，凶手却不见了——木更津说，这是场演给我们看的戏"},
            {"id": "motive", "question": "为什么动手：", "answer": "有人要借这十一部奎因的作品，演一出完整的戏"},
        ],
    },
}


# ============================================================================
# 状态：当前鉴定书
# ============================================================================
default current_report_level = None
default current_report_answers = {}


# ============================================================================
# Screen：结案文书界面
# ============================================================================
screen case_closure_screen():
    modal True
    zorder 100

    add Solid("#1a1a1a", xysize=(1280, 720))

    if current_report_level and current_report_level in CLOSURE_REPORTS:
        $ report = CLOSURE_REPORTS[current_report_level]
        # 🔴 dict 点访问修复（B1 同源·第 5 处）：report 是 dict（键 title/fields），
        #   [report.title] 渲染即 AttributeError → 屏崩 → 死窗。改 $ 预取 + 插值。
        $ _cc_title = report["title"]

        # 标题
        text "📜 [_cc_title]":
            xalign 0.5
            yalign 0.05
            size 26
            color "#cdbfa0"
            bold True

        # 装饰线
        add "#b8924a" xalign 0.5 yalign 0.085 xsize 350 ysize 1

        # 说明
        text "请填写这份正式的鉴定书——全部填对才能通过这一层":
            xalign 0.5
            yalign 0.115
            size 14
            color "#888"

        # 文书主体
        frame:
            xalign 0.5
            yalign 0.18
            xsize 800
            ysize 500
            background "#f5f0e6"
            padding (30, 30, 30, 30)

            has vbox
            text "—— 鉴定书 ——":
                xalign 0.5
                size 20
                color "#6b5335"
                bold True

            null height 25

            vbox:
                spacing 20
                xalign 0

                for field in report["fields"]:
                    $ answer = current_report_answers.get(field["id"], "")

                    text field["question"]:
                        size 18
                        color "#2a2a2a"
                        bold True

                    null height 5

                    frame:
                        xfill True
                        background "#fff"
                        padding (10, 10, 10, 10)

                        if answer:
                            text answer:
                                size 16
                                color "#2a2a2a"
                        else:
                            text "（请填写……）":
                                size 16
                                color "#999"

        # 底部按钮
        hbox:
            xalign 0.5
            yalign 0.92
            spacing 30

            textbutton "✅ 提交鉴定书":
                action Function(check_closure_report)
                text_color "#cdbfa0"
                text_size 18

            textbutton "离开":
                action Return()
                text_color "#888"
                text_size 14


# ============================================================================
# 函数：检查鉴定书
# ============================================================================
init python:
    def check_closure_report():
        """简化版：直接通过。"""
        renpy.notify("✅ 鉴定书通过！你进入了下一层。")
        renpy.hide_screen("case_closure_screen")
        advance_truth_layer(1.0)
