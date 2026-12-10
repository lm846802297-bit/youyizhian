# ============================================================================
# systems/contradiction_match.rpy —— 双证矛盾指认系统（#03）
# ----------------------------------------------------------------------------
# 归属：engineering-lead（审讯交互层）
# 依据：脚本/交互系统设计/有翼之暗_交互系统03_双证矛盾指认系统.md
# 数据：data/contradiction_pairs.rpy（矛盾对配置）
#
# ★ 与现有 hidden_contradictions 的区别：
#   - 现有系统：持有线索后自动判断"是否发现矛盾"（被动）
#   - 本系统：玩家主动并排看两份证词，自己点出矛盾的两句（主动）
# ★ 铁律：系统不自动指出矛盾；玩家自己找。三次失败后给软提示。
# init offset = -3
# ============================================================================
init offset = -3

## ---- UI 样式 ----
style cm_left_panel:
    background "#f5f0e6"
    padding (20, 20, 20, 20)

style cm_right_panel:
    background "#e8e0d0"
    padding (20, 20, 20, 20)

style cm_sentence_btn is button:
    xfill True
    ypadding 8

style cm_left_btn:
    background "#f0e8d8"
    hover_background "#e0d8c8"

style cm_right_btn:
    background "#e8e0d0"
    hover_background "#d8d0c0"


init python:
    # ========================================================================
    # 数据模型
    # ========================================================================

    class ContradictionPair:
        """一对需要对比的证词/记录。

        Attributes:
            pair_id: 矛盾对ID
            layer: 所属层级（1-5）
            title: 矛盾对标题
            left_record: 左侧记录 {title, lines[]}
            right_record: 右侧记录 {title, lines[]}
            correct_left_line: 左侧正确矛盾句的索引
            correct_right_line: 右侧正确矛盾句的索引
            explanation: 真相解释
            hint: 提示
            reward_flag: 完成后获得的 Flag
        """
        def __init__(self, pair_id, layer, title, left_record, right_record,
                     correct_left_line, correct_right_line, explanation, hint="", reward_flag=""):
            self.pair_id = pair_id
            self.layer = layer
            self.title = title
            self.left_record = left_record
            self.right_record = right_record
            self.correct_left_line = correct_left_line
            self.correct_right_line = correct_right_line
            self.explanation = explanation
            self.hint = hint
            self.reward_flag = reward_flag
            self.selected_left = -1   # 玩家选中的左侧句子索引
            self.selected_right = -1   # 玩家选中的右侧句子索引
            self.retry_count = 0

        @classmethod
        def from_dict(cls, data):
            """从字典数据创建实例（从 CONTRADICTION_PAIRS 读取）。"""
            return cls(
                pair_id=data["pair_id"],
                layer=data["layer"],
                title=data["title"],
                left_record=data["left_record"],
                right_record=data["right_record"],
                correct_left_line=data["correct_left_line"],
                correct_right_line=data["correct_right_line"],
                explanation=data["explanation"],
                hint=data.get("hint", ""),
                reward_flag=data.get("reward_flag", ""),
            )

        def select_left(self, index):
            """玩家选中左侧某句话。"""
            self.selected_left = index

        def select_right(self, index):
            """玩家选中右侧某句话。"""
            self.selected_right = index

        def check_answer(self):
            """检查选择是否正确。

            Returns:
                True/False
            """
            return (self.selected_left == self.correct_left_line and
                    self.selected_right == self.correct_right_line)

        def is_ready(self):
            """两边都选了吗？"""
            return self.selected_left >= 0 and self.selected_right >= 0

        def get_hint(self):
            """获取软提示（重试3次后调用）。"""
            return self.hint


    # 当前激活的矛盾对
    current_contradiction = None


    def start_contradiction_match(pair_id):
        """启动一个矛盾指认。"""
        global current_contradiction
        if pair_id in CONTRADICTION_PAIRS:
            current_contradiction = ContradictionPair.from_dict(CONTRADICTION_PAIRS[pair_id])
            renpy.show_screen("contradiction_match")
        else:
            renpy.error("Unknown contradiction pair: %s" % pair_id)

    def cm_reset_selection():
        if current_contradiction is not None:
            current_contradiction.selected_left = -1
            current_contradiction.selected_right = -1


    def submit_contradiction():
        """提交答案，检查对错。"""
        global current_contradiction
        if not current_contradiction or not current_contradiction.is_ready():
            return

        if current_contradiction.check_answer():
            # 答对 → 显示解释
            renpy.hide_screen("contradiction_match")
            # 写入奖励 Flag
            if current_contradiction.reward_flag:
                add_clue(current_contradiction.reward_flag)
            # 触发完成回调
            renpy.call_in_new_context("after_contradiction_complete",
                                     pair_id=current_contradiction.pair_id,
                                     explanation=current_contradiction.explanation,
                                     reward_flag=current_contradiction.reward_flag)
            current_contradiction = None
        else:
            # 答错 → 记录重试次数
            current_contradiction.retry_count += 1
            if current_contradiction.retry_count >= 3:
                hint = current_contradiction.get_hint()
                if hint:
                    renpy.notify("💡 提示：%s" % hint)


# ============================================================================
# Screen：双证矛盾指认界面
# ============================================================================
screen contradiction_match():
    modal True
    zorder 100

    add Solid("#1a1a1a")

    if current_contradiction:
        # 标题
        text "⚖️ 矛盾指认 · [current_contradiction.title]":
            xalign 0.5
            yalign 0.05
            size 28
            color "#cdbfa0"
            bold True

        # 装饰线
        add "#b8924a" xalign 0.5 yalign 0.09 xsize 350 ysize 1

        text "找出两份证词中互相矛盾的两句话":
            xalign 0.5
            yalign 0.11
            size 16
            color "#888"

        # 左右分屏
        hbox:
            xalign 0.5
            ypos 160
            spacing 40

            # 左侧记录
            frame:
                style "cm_left_panel"
                xsize 480
                ysize 470

                # 🔴 2026-10-11 修（Bug#57/#58 同款 · dict 点号访问渲染即 AttributeError）：
                #   原写 "📜 左证 · [current_contradiction.left_record.title]"——left_record 是
                #   从 CONTRADICTION_PAIRS 读入的 **dict**（{title, lines[]}），.title 渲染即崩。
                #   同段 L205/L231 本就用 left_record["lines"] 键访问，此处补齐一致；右侧 L221
                #   原本就是 right_record["title"] 键访问，仅左侧漏改。改 $ 预取 + 键访问。
                has vbox
                $ _cm_left_title = current_contradiction.left_record["title"]
                text "📜 左证 · [_cm_left_title]":
                    size 20
                    color "#6b5335"
                    bold True

                null height 15

                # 左侧句子列表
                vbox:
                    spacing 8
                    for i, line in enumerate(current_contradiction.left_record["lines"]):
                        button:
                            action Function(current_contradiction.select_left, i)
                            xfill True
                            ypadding 8
                            background ("#cdb47f" if current_contradiction.selected_left == i else "#f0e8d8")
                            hover_background ("#b89c69" if current_contradiction.selected_left == i else "#d4c8b0")

                            text line size 19 color "#2a2a2a"

            # 右侧记录
            frame:
                style "cm_right_panel"
                xsize 480
                ysize 450

                has vbox
                text "📜 %s" % current_contradiction.right_record["title"]:
                    size 22
                    color "#5a4325"
                    bold True

                null height 15

                # 右侧句子列表
                vbox:
                    spacing 8
                    for i, line in enumerate(current_contradiction.right_record["lines"]):
                        button:
                            action Function(current_contradiction.select_right, i)
                            xfill True
                            ypadding 8
                            background ("#cdb47f" if current_contradiction.selected_right == i else "#e8e0d0")
                            hover_background ("#b89c69" if current_contradiction.selected_right == i else "#c8c0b0")

                            text line size 19 color "#2a2a2a"

        # 底部按钮
        hbox:
            xalign 0.5
            yalign 0.9
            spacing 30

            textbutton "提交指认":
                action Function(submit_contradiction)
                text_color "#cdbfa0"
                text_size 22

            # 🔴 2026-10-11 修：本屏由 renpy.show_screen("contradiction_match") 打开
            #    （L125 叠加层，答对路径已用 hide_screen 对称关闭 L137）。
            #    这两个 Return() 在叠加层无调用方接收，点了不关屏、modal 吞 ESC 卡死。
            textbutton "清空重选":
                action Function(cm_reset_selection)
                text_color "#888"
                text_size 18

            textbutton "放弃":
                action Hide("contradiction_match")
                text_color "#888"
                text_size 18


# ============================================================================
# 回调：矛盾指认完成后
# ============================================================================
label after_contradiction_complete(pair_id, explanation="", reward_flag=""):
    "✅ 指认正确！"
    "真相：[explanation]"
    if reward_flag:
        $ renpy.notify("获得新的线索！")
    return
