# ============================================================================
# systems/fill_blank_puzzle.rpy —— 词语填空式推理拼图系统（#02）
# ----------------------------------------------------------------------------
# 归属：engineering-lead（推理交互层）
# 依据：脚本/交互系统设计/有翼之暗_交互系统02_词语填空式推理拼图.md
# 数据：data/fill_blank_puzzles.rpy（谜题配置）
#
# ★ 与现有推理系统的关系：现有组合式拼图=选A+B→结论；
#   本系统=用线索词库填空还原案件叙述。两种形态并存，分配给不同层。
# ★ 铁律：系统不自动填、不代劳；重试3次后给软提示（遵守代劳纪律 H.3.4）
# init offset = -4
# ============================================================================
init offset = -4

## ---- UI 样式 ----
style fb_narrative_text is text:
    color "#2a2a2a"
    size 22
    line_leading 2.0
    font "fonts/SourceHanSansCN-Regular.otf"

style fb_blank_slot is button:
    xsize 120
    ysize 36
    background "#e8e0d0"
    hover_background "#d4c8b0"

style fb_blank_text is text:
    color "#6b5335"
    size 20
    bold True

style fb_word_bank_item is button:
    xpadding 12
    ypadding 6
    background "#f5f0e6"
    hover_background "#e0d8c8"

style fb_word_text is text:
    color "#333"
    size 18


init python:
    # ========================================================================
    # 数据模型
    # ========================================================================

    class FillBlankPuzzle:
        """填空式推理谜题。

        Attributes:
            puzzle_id: 谜题ID（如 "L1_main"）
            layer: 所属层级（1-5）
            narrative_template: 叙述模板，空格用 {blank_1}, {blank_2}... 标记
            blanks: 空格定义列表 [{id, hint, correct_answer}]
            word_bank: 词库列表（玩家可选用的词）
            description: 谜题说明
            reward_flag: 完成后获得的 Flag
        """
        def __init__(self, puzzle_id, layer, narrative_template, blanks, word_bank, description="", reward_flag=""):
            self.puzzle_id = puzzle_id
            self.layer = layer
            self.narrative_template = narrative_template
            self.blanks = blanks
            self.word_bank = word_bank
            self.description = description
            self.reward_flag = reward_flag
            self.user_answers = {}  # {blank_id: 玩家填入的词}
            self.retry_count = 0
            self.selected_blank = None  # 当前选中的空格（UI 点选；⛔ 仅交互态，不判分）

        @classmethod
        def from_dict(cls, data):
            """从字典数据创建实例（从 FILL_BLANK_PUZZLES 读取）。"""
            return cls(
                puzzle_id=data["puzzle_id"],
                layer=data["layer"],
                narrative_template=data["narrative_template"],
                blanks=data["blanks"],
                word_bank=data["word_bank"],
                description=data.get("description", ""),
                reward_flag=data.get("reward_flag", ""),
            )

        def get_narrative_display(self):
            """生成带空格占位的叙述文本（渲染用）。"""
            result = self.narrative_template
            for blank in self.blanks:
                bid = blank["id"]
                if bid in self.user_answers:
                    result = result.replace("{%s}" % bid, "【%s】" % self.user_answers[bid])
                else:
                    result = result.replace("{%s}" % bid, "＿＿＿＿")
            return result

        def fill_blank(self, blank_id, word):
            """玩家选择一个词填入空格。"""
            self.user_answers[blank_id] = word

        def select_blank(self, blank_id):
            """点选当前要填的空格（UI 空格栏）。

            🔴 2026-10-03 接线：原词库按钮 NullAction、交互从未接通。
            返回实际选中的 bid（无效则 None）。
            """
            _ids = [b["id"] for b in self.blanks]
            self.selected_blank = blank_id if blank_id in _ids else None
            return self.selected_blank

        def select_blank_ui(self, blank_id):
            """按钮封装：⛔ 吞掉 select_blank 的返回值。

            🔴 2026-10-11 修（35eb 族）：`Function(current_puzzle.select_blank, _bid)`
            返回实际选中的 bid（非 None 字符串）⇒ `behavior.run()` 返回非 None ⇒
            `Button.event` 返回非 None ⇒ Ren'Py 结束当前交互（core.py:2776
            `while rv is None:`）。宿主屏由 systems/toolbox_menu.rpy:81
            `ShowTransient("fill_blank_puzzle")` 打开，属 Show 语境；而本玩法是
            **两步交互**（屏内 `text "✍ 空位（点一个，再选词）"`）⇒ 点空位即关屏，
            「再选词」这一步永远走不到，整个填词玩法不可用。

            返回语义保留在 select_blank 本体（它本来就是设计成回传 bid 的），按钮走本封装。
            """
            self.select_blank(blank_id)

        def fill_selected(self, word):
            """把词库词填入当前选中的空格。

            Returns:
                True 已填入；False 未选空格（UI 据此提示，⛔ 不判分）。
            """
            if not self.selected_blank:
                return False
            self.fill_blank(self.selected_blank, word)
            return True

        def clear_blank(self, blank_id):
            """清空某个空格。"""
            if blank_id in self.user_answers:
                del self.user_answers[blank_id]

        def _fb_accepts(self, blank, user_val):
            """答案判定：correct 精确匹配，或 accept 列表中的任一值（数值/别名等价）。

            🔴 2026-10-03 扩展：支持 `accept` 等价答案（如死亡推定既认
            "凌晨3:00-3:30" 也认换算结果 "180-210"）。⛔ 只用于录入层判定，
            不给提示、不泄露其他别名（与量钥匙同纪律）。
            """
            if user_val == blank.get("correct", ""):
                return True
            _acc = blank.get("accept", None)
            if isinstance(_acc, (list, tuple)) and user_val in _acc:
                return True
            return False

        def check_answers(self):
            """检查答案是否全部正确。

            Returns:
                (all_correct, correct_count, wrong_ids)
            """
            correct_count = 0
            wrong_ids = []
            for blank in self.blanks:
                bid = blank["id"]
                user_val = self.user_answers.get(bid, "")
                if self._fb_accepts(blank, user_val):
                    correct_count += 1
                else:
                    wrong_ids.append(bid)

            all_correct = (correct_count == len(self.blanks))
            return all_correct, correct_count, wrong_ids

        def get_hint(self):
            """获取软提示（重试3次后调用）。返回第一个错误空格的提示。"""
            _, _, wrong_ids = self.check_answers()
            if wrong_ids:
                first_wrong = wrong_ids[0]
                for blank in self.blanks:
                    if blank["id"] == first_wrong:
                        return blank.get("hint", "再想想……")
            return ""

        def fb_fuzzy_tier(self):
            """模糊反馈档位（黄金偶像案借鉴 · 2026-10-29）。

            设计要点（为什么不是"答对 2/4 个"）：
              一报精确数字，玩家几轮对半改就能二分逼出答案 ⇒ 系统在替玩家推理
              （撞 C17）＋把"自己想"降级成"试"。故只给三档**定性**措辞。

            Returns:
                None        —— 未填满（不评价，避免半成品被"反馈"）
                "near"      —— 只差一两处
                "half"      —— 对了一半上下
                "far"       —— 差得多
            返回档位时**不带任何数字**，调用方⛔ 不得把 correct_count 写进文案。
            """
            if not self.is_complete():
                return None
            all_correct, correct_count, _wrong = self.check_answers()
            if all_correct:
                return "exact"
            total = len(self.blanks) or 1
            ratio = float(correct_count) / total
            if ratio >= 2.0 / 3.0:
                return "near"
            if ratio >= 1.0 / 3.0:
                return "half"
            return "far"

        def is_complete(self):
            """所有空格都填了吗？"""
            return len(self.user_answers) == len(self.blanks)


    # 当前激活的谜题
    current_puzzle = None


    def fb_available_quant_window():
        """第七日可在表决前打开；只要求该题的证据，不套用手帐层级。"""
        cid = "RC_QUANT_WINDOW"
        cfg = REASONING_CHAINS.get(cid) or {}
        puzzle_id = cfg.get("puzzle_id")
        required = cfg.get("required_clues")
        reward = cfg.get("reward_clue")
        if not puzzle_id or puzzle_id not in FILL_BLANK_PUZZLES or not required:
            return None
        if cid in completed_reasoning_chains or cid in completed_quant_puzzles or (reward and has(reward)):
            return None
        return puzzle_id if all(has(c) for c in required) else None

    def start_fill_blank_puzzle(puzzle_id):
        """启动一个填空谜题。"""
        global current_puzzle
        if puzzle_id == "FILL_QUANT_WINDOW" and fb_available_quant_window() != puzzle_id:
            return
        if puzzle_id in FILL_BLANK_PUZZLES:
            current_puzzle = FillBlankPuzzle.from_dict(FILL_BLANK_PUZZLES[puzzle_id])
            renpy.show_screen("fill_blank_puzzle")
        else:
            renpy.error("Unknown puzzle: %s" % puzzle_id)

    def submit_puzzle():
        """提交答案，检查对错。"""
        global current_puzzle
        if not current_puzzle:
            return
        if not current_puzzle.is_complete():
            renpy.notify("还有空位没填——先补完再说。")
            return

        all_correct, correct_count, wrong_ids = current_puzzle.check_answers()

        if all_correct:
            if current_puzzle.puzzle_id == "FILL_QUANT_WINDOW":
                # 旧档或已打开的屏幕不能绕过前置，也不能重复结算。
                if fb_available_quant_window() != current_puzzle.puzzle_id:
                    renpy.hide_screen("fill_blank_puzzle")
                    current_puzzle = None
                    return
                completed_quant_puzzles.add("RC_QUANT_WINDOW")
            # 全对 → 谜题完成
            renpy.hide_screen("fill_blank_puzzle")
            # 写入奖励 Flag
            if current_puzzle.reward_flag:
                add_clue(current_puzzle.reward_flag)
            # 触发完成回调
            renpy.call_in_new_context("after_puzzle_complete",
                                     puzzle_id=current_puzzle.puzzle_id,
                                     reward_flag=current_puzzle.reward_flag)
            current_puzzle = None
        else:
            # 有错误 → 记录重试次数
            current_puzzle.retry_count += 1
            # 🔴 2026-10-29 改：先给**档位**，再（3 次后）给具体提示。
            #   档位措辞全部定性、⛔ 不含数字（见 fb_fuzzy_tier docstring）。
            #   ⛔ 不得改成"答对 N 个"——那会让玩家二分试出答案（C17 系统代劳）。
            _tier = current_puzzle.fb_fuzzy_tier()
            _tier_line = {
                "near": "（差不多了。就差一两处。）",
                "half": "（对了一半上下。再想想。）",
                "far":  "（差得还远。往后翻翻。）",
            }.get(_tier)
            if _tier_line:
                renpy.notify(_tier_line)
            if current_puzzle.retry_count >= 3:
                # 给软提示
                hint = current_puzzle.get_hint()
                renpy.notify("💡 提示：%s" % hint)


    def fb_close_puzzle():
        """Close the overlay and discard the transient draft only."""
        global current_puzzle
        renpy.hide_screen("fill_blank_puzzle")
        current_puzzle = None


    def fb_reset_answers():
        if current_puzzle:
            current_puzzle.user_answers.clear()
            current_puzzle.selected_blank = None


    def fb_pick_word(word):
        """词库点击：填入当前选中空格；未选则提示（⛔ 不判分）。"""
        global current_puzzle
        if not current_puzzle:
            return
        if not current_puzzle.fill_selected(word):
            renpy.notify("先点一个空位，再选词。")


# ============================================================================
# Screen：填空式推理拼图界面
# ============================================================================
screen fill_blank_puzzle():
    modal True
    zorder 100
    key "game_menu" action Function(fb_close_puzzle)

    add Solid("#1a1a1a")

    if current_puzzle:
        # 标题
        text "🧩 推理拼图 · 第%d层" % current_puzzle.layer:
            xalign 0.5
            yalign 0.05
            size 28
            color "#cdbfa0"
            bold True

        # 装饰线
        add "#b8924a" xalign 0.5 yalign 0.09 xsize 300 ysize 1

        # 谜题说明
        text current_puzzle.description:
            xalign 0.5
            yalign 0.11
            size 16
            color "#888"

        # 叙述区域（带空格）
        frame:
            xalign 0.5
            ypos 160
            xsize 800
            ysize 250
            background "#f5f0e6"
            padding (30, 30)

            text current_puzzle.get_narrative_display():
                size 22
                color "#2a2a2a"
                line_leading 2.0

        # 空格栏：点选要填的空（🔴 2026-10-03 接线：原词库按钮 NullAction、交互从未接通）
        frame:
            xalign 0.5
            yalign 0.52
            xsize 800
            ysize 76
            background "#efe6d8"
            padding (12, 12)
            vbox:
                text "✍ 空位（点一个，再选词）":
                    size 15
                    color "#6b5335"
                null height 6
                hbox:
                    spacing 8
                    for _blk in current_puzzle.blanks:
                        $ _bid = _blk["id"]
                        $ _filled = current_puzzle.user_answers.get(_bid, "")
                        $ _is_sel = (current_puzzle.selected_blank == _bid)
                        button:
                            background Solid("#d4c8b0" if _is_sel else "#f5f0e6")
                            hover_background Solid("#d4c8b0")
                            padding (8, 4)
                            action Function(current_puzzle.select_blank_ui, _bid)
                            text "{}: {}".format(_bid.replace("blank_", "空"), _filled if _filled else "＿＿"):
                                size 15
                                color "#6b5335"

        # 词库区域
        frame:
            xalign 0.5
            ypos 630
            xsize 800
            ysize 210
            background "#e8e0d0"
            padding (15, 15)
            vbox:
                text "📚 线索词库（点词填入选中空位）":
                    xalign 0.5
                    size 18
                    color "#6b5335"
                    bold True
                null height 8
                # 行式词库（⛔ 原 grid 4×2 与 15+ 词项数不匹配，显示即崩——改手动分行走）
                for _r in range(0, len(current_puzzle.word_bank), 4):
                    hbox:
                        xalign 0.5
                        spacing 10
                        for _w in current_puzzle.word_bank[_r:_r + 4]:
                            button:
                                background Solid("#f5f0e6")
                                hover_background Solid("#e0d8c8")
                                padding (10, 5)
                                action Function(fb_pick_word, _w)
                                text _w:
                                    size 17
                                    color "#333"

        # 底部按钮
        hbox:
            xalign 0.5
            yalign 0.9
            spacing 30

            textbutton "提交答案":
                action Function(submit_puzzle)
                text_color "#cdbfa0"
                text_size 22

            # 🔴 2026-10-11 修：本屏由 renpy.show_screen("fill_blank_puzzle") 打开
            #    （L184 叠加层，提交成功路径已用 hide_screen 对称关闭）。
            #    这两个 Return() 在叠加层无调用方接收，点了不关屏、modal 吞 ESC 卡死。
            textbutton "清空重填":
                action Function(fb_reset_answers)
                text_color "#888"
                text_size 18

            textbutton "放弃":
                action Function(fb_close_puzzle)
                text_color "#888"
                text_size 18

    else:
        textbutton "返回":
            xalign 0.5
            yalign 0.9
            action Function(fb_close_puzzle)
            text_color "#cdbfa0"
            text_size 22


# ============================================================================
# 回调：谜题完成后
# ============================================================================
label after_puzzle_complete(puzzle_id, reward_flag=""):
    if reward_flag:
        $ renpy.notify("✅ 推理完成！获得新的线索。")
    return
