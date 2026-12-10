# ============================================================================
# systems/internal_monologue.rpy —— 内心独白倾向系统（#05）
# ----------------------------------------------------------------------------
# 归属：engineering-lead（叙事交互层）
# 依据：脚本/交互系统设计/有翼之暗_交互系统05_内心独白倾向系统.md
#
# ★ 核心思路：根据玩家收集的线索，香月的内心OS会有不同倾向，
#   作为软提示给方向感，同时塑造人物（不是全知侦探，也在被证据牵着走）。
# ★ 铁律：只给方向，不给答案（遵守代劳纪律 H.3.4）
# ★ 三种倾向：指向X / 怀疑X / 迷茫
# init offset = -7
# ============================================================================
init offset = -7


init python:
    # ========================================================================
    # 数据模型
    # ========================================================================

    class MonologueSystem:
        """内心独白系统。

        根据当前收集的线索，判断倾向并生成对应的内心OS。
        """
        def __init__(self):
            self.hint_timer = 0  # 卡关计时（秒）
            self.last_clue_count = 0  # 上次检查时的线索数

        def check_tendency(self):
            """判断当前的推理倾向。

            Returns:
                (tendency_type, description)
                tendency_type: "pointing" / "doubting" / "lost"
            """
            # 这里简化处理：根据当前层数和线索数判断
            # 实际项目中可以根据具体线索标签分类统计
            collected = len(store.collected)

            if collected < 5:
                return ("lost", "现在手里的线索太碎了……得再找找，把它们串起来。")
            elif collected < 15:
                return ("pointing", "所有线索好像都指向同一个方向……但总觉得哪里不对。")
            else:
                return ("doubting", "等等，这个方向好像有问题……有没有反证来着？")

        def on_new_clue(self, cid):
            """获得新线索时触发。"""
            tendency, desc = self.check_tendency()
            return desc

        def on_stuck(self, seconds=300):
            """卡关超过设定时间时触发（软提示）。"""
            tendency, desc = self.check_tendency()
            # 根据倾向生成不同的提示
            if tendency == "lost":
                return "我是不是漏了什么细节？……那天晚上好像还有人看到了什么。"
            elif tendency == "pointing":
                return "所有线索都指向他……但总觉得太顺利了，是不是哪里错了？"
            else:
                return "等等，这个推理有漏洞吧？……再想想，反证是什么来着？"

        def before_choice(self, choice_context=""):
            """选择点前的内心独白。"""
            tendency, desc = self.check_tendency()
            return "选哪个好呢……总觉得[choice_context]会有问题，但又说不上来为什么。"


    # 全局独白系统实例
    monologue = MonologueSystem()


    def get_monologue_hint(event="new_clue", context=""):
        """获取一段内心独白。

        Args:
            event: 触发事件（new_clue / stuck / before_choice）
            context: 上下文（如选择点描述）
        """
        if event == "new_clue":
            return monologue.on_new_clue(context)
        elif event == "stuck":
            return monologue.on_stuck()
        elif event == "before_choice":
            return monologue.before_choice(context)
        else:
            return "……"


# ============================================================================
# Screen：内心独白弹窗（轻量提示）
# ============================================================================
screen monologue_overlay():
    """内心独白的轻量浮层（在屏幕底部显示）。"""
    # 这个 screen 是 transient 的，需要时手动 show
    # 示例：renpy.show_screen("monologue_overlay", text="……")
    pass


# ============================================================================
# 便捷调用函数
# ============================================================================
init python:
    def say_monologue(event="new_clue", context=""):
        """显示一段内心独白（作为对话文本显示）。"""
        text = get_monologue_hint(event, context)
        # 用方括号表示内心OS
        renpy.say(None, "（%s）" % text)

    def trigger_stuck_hint():
        """卡关触发软提示（5分钟无操作后调用）。"""
        say_monologue("stuck")
