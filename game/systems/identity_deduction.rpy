# ============================================================================
# systems/identity_deduction.rpy —— 身份交叉推断面板（#08）
# ----------------------------------------------------------------------------
# 归属：engineering-lead（推理交互层 · L4/L5 核心反转）
# 依据：脚本/交互系统设计/有翼之暗_交互系统08_身份交叉推断面板.md
#
# ★ 核心思路：身份不是被告知的，是玩家自己拼出来的。
#   玩家收集人物特征 → 交叉线索 → 推断真实身份
# ★ 面板结构：左栏人物特征 / 中栏线索交叉 / 右栏真实身份
# ★ 服务于：U-5 双胞胎 / U-6 日纱=椎月 / L5 香月真实身份
# init offset = -10
# ============================================================================
init offset = -10


init python:
    # ========================================================================
    # 数据模型
    # ========================================================================

    class IdentityProfile:
        """一个人物的身份档案。

        Attributes:
            person_id: 人物ID
            display_name: 表面名字
            collected_traits: 已收集的特征列表
            correct_identity: 真实身份
            candidate_identities: 候选身份列表
            selected_traits: 玩家选中用于交叉的特征
            selected_identity: 玩家推断的真实身份
            reward_flag: 推断正确时写入 `store.collected` 的**非线索 flag** id
        """
        def __init__(self, person_id, display_name, collected_traits,
                     correct_identity, candidate_identities, reward_flag=None):
            self.person_id = person_id
            self.display_name = display_name
            self.collected_traits = collected_traits  # ["左撇子", "右肩有痣", ...]
            self.correct_identity = correct_identity  # "椎月"
            self.candidate_identities = candidate_identities  # ["日纱", "椎月", "绢代"]
            self.reward_flag = reward_flag  # "id_suigetsu"（设计文档指定）
            self.selected_traits = []  # 玩家选中的特征
            self.selected_identity = None  # 玩家选的身份
            self.solved = False

        def add_trait(self, trait):
            """收集到新特征。"""
            if trait not in self.collected_traits:
                self.collected_traits.append(trait)

        def select_trait(self, trait):
            """选中一个特征用于交叉。"""
            if trait in self.selected_traits:
                self.selected_traits.remove(trait)
            else:
                if len(self.selected_traits) < 2:  # 最多选2个交叉
                    self.selected_traits.append(trait)

        def can_submit(self):
            return (self.selected_identity in self.candidate_identities
                    and len(set(self.selected_traits)) == 2
                    and all(trait in self.collected_traits for trait in self.selected_traits))

        def check_identity(self):
            """检查玩家推断是否正确。"""
            if self.can_submit() and self.selected_identity == self.correct_identity:
                self.solved = True
                # 🔴 2026-10-12 修（主人裁定 · 方案A）：原写 `add_clue("R" + self.person_id)`
                #   ⇒ `add_clue("Rhiyosa")` —— 一个**未注册的线索 id**：
                #     ① `CLUES`/`CLUES_R` 里都没有它 ⇒ `add_clue` 的 `info = CLUES.get(cid, ...)`
                #        拿不到元数据，`category` 回退成 `cid[:1]`＝"R"，`title` 回退成原始 id
                #        字符串 ⇒ 玩家面出现一张标题为「Rhiyosa」的幻影卡；
                #     ② 还会经 `persistent.r_key_ach_count += 1` 污染 R 钥匙计数
                #        （≥5/≥10 会误发 five_rkeys／ten_rkeys 成就）。
                #   ⇒ 设计文档《…交互系统08_身份交叉推断面板.md》§3.2 规定的是
                #     「写入新 Flag（如 id_suigetsu = True）」—— 非线索 flag 的正规通道
                #     是 `flags.rpy:44 add_flag()`（幂等、append 进 store.collected、
                #     不生成手帐条目：手帐只遍历 clue_order，见 notebook_3d.rpy:494）。
                #   ⚠️ 副作用已对账：全库 collected 消费者中只有
                #     `systems/internal_monologue.rpy:39 collected = len(store.collected)`
                #     （<5／<15 粗桶）会因 +1 提前一档；其余均按前缀或精确名过滤。
                add_flag(self.reward_flag or ("id_" + self.person_id))
                return True
            return False

        def get_hint(self):
            """获取提示。"""
            if len(self.selected_traits) == 2:
                return "这两个特征……好像指向同一个人？"
            return "先选两个特征试试交叉？"


    # 当前激活的身份推断档案
    current_identity = None


    def start_identity_deduction(person_id):
        """启动身份推断。"""
        global current_identity
        if person_id in IDENTITY_PROFILES:
            data = IDENTITY_PROFILES[person_id]
            current_identity = IdentityProfile(**data)
            renpy.show_screen("identity_deduction_screen")
        else:
            renpy.error("Unknown person: %s" % person_id)

    def id_pick_identity(identity):
        """选中一个候选身份——**写回模型**，⛔ 不只是屏幕变量。

        🔴 2026-10-11 修（判定恒 False 的根因）：原屏内写的是
        `SetScreenVariable("selected_identity", identity)`，那写的是**屏幕作用域
        变量**；而判定 `IdentityProfile.check_identity` 读的是
        `self.selected_identity`（`__init__` 置 None，此后全库无人写回）⇒
        恒为 None ⇒ `None == correct_identity` 恒 False ⇒
        `add_clue("R" + self.person_id)` 永不发放、`self.solved` 永不置位
        ⇒ **身份交叉推断这条玩法自初始提交起完全不可用**。

        现改为显式写回 current_identity.selected_identity，再 restart_interaction
        触发重渲染（与 SetScreenVariable 等效的刷新语义）。
        """
        if current_identity is not None:
            current_identity.selected_identity = identity
        renpy.restart_interaction()

    def id_reset_selection():
        if current_identity is not None:
            current_identity.selected_traits.clear()
            current_identity.selected_identity = None


    def id_submit_ui():
        """按钮封装：⛔ 吞掉 check_identity 的布尔返回值。

        🔴 2026-10-11 修（35eb 族）：`Function(current_identity.check_identity)`
        返回 True/False ⇒ `behavior.run()` 返回非 None ⇒ `Button.event` 返回非
        None ⇒ Ren'Py 结束当前交互（core.py:2776 `while rv is None:`）。本屏由
        `renpy.show_screen("identity_deduction_screen")` 打开（见屏内注释
        「本屏由 renpy.show_screen 打开（叠加层）」），属 Show 语境 ⇒ 点「提交推断」
        即关屏。返回值保留在 check_identity 本体，按钮走本封装。

        🔴 2026-10-12 修（主人裁定 · 方案A）：原实现把返回值也整个吞掉 ⇒ **答对与答错
        在玩家面毫无差别**（按下「提交推断」后屏上什么都不变）＝ 按钮看起来是坏的。
        现补两条轻提示：答对 →「对上了。」；答错 →「好像不对，再想想？」。
        ⛔ 不写"未解锁／进度／还差几个"（宪法 C3 零分母）；⛔ 不剧透真实身份。
        """
        if current_identity is None:
            return
        if current_identity.solved:
            return  # 已解开：重复提交不再提示（幂等，避免刷屏）
        if current_identity.check_identity():
            renpy.notify("对上了。")
        else:
            renpy.notify("好像不对，再想想？")


# ============================================================================
# Screen：身份推断面板
# ============================================================================
screen identity_deduction_screen():
    modal True
    zorder 100
    key "game_menu" action Hide("identity_deduction_screen")

    add Solid("#1a1a1a")

    if current_identity:
        # 标题
        text "身份推断 · [current_identity.display_name]":
            xalign 0.5
            yalign 0.05
            size 28
            color "#cdbfa0"
            bold True

        # 装饰线
        add "#b8924a" xalign 0.5 yalign 0.09 xsize 350 ysize 1

        # 三栏布局
        hbox:
            xalign 0.5
            ypos 160
            spacing 30

            # 左栏：人物特征
            frame:
                xsize 280
                ysize 520
                background "#2a2520"
                padding (15, 15, 15, 15)

                has vbox
                text "人物特征" size 18 color "#8b7355" bold True:
                    xalign 0.5

                null height 15

                # 特征列表
                vbox:
                    spacing 8
                    for trait in current_identity.collected_traits:
                        # 🔴 2026-10-12 修（主人裁定 · 可读性）：原写法为 `button:` 内嵌
                        #   `text … color "#2a2a2a"` 压在底色 "#3a3530" 上 ⇒ 对比度 ≈1.2:1，
                        #   悬停底色换成 "#cdbfa0" 时更看不见 ⇒ 玩家实际**读不到特征文字**。
                        #   改走本项目主流写法 `textbutton` ＋ text_color / text_hover_color
                        #   （同 systems/notebook.rpy:352 页签）：默认 #cdbfa0 对 #3a3530
                        #   ≈6.7:1，悬停 #2a2520 对 #cdbfa0 ≈8.4:1。
                        textbutton trait:
                            action Function(current_identity.select_trait, trait)
                            xfill True
                            ypadding 6
                            text_size 16
                            text_xalign 0.5
                            text_color ("#2a2520" if trait in current_identity.selected_traits else "#cdbfa0")
                            text_hover_color "#2a2520"
                            background ("#cdbfa0" if trait in current_identity.selected_traits else "#3a3530")
                            hover_background "#cdbfa0"

            # 中栏：线索交叉
            frame:
                xsize 280
                ysize 500
                background "#2a2520"
                padding (15, 15, 15, 15)

                has vbox
                text "线索交叉" size 20 color "#8b7355":
                    xalign 0.5

                null height 20

                # 当前选中的特征
                # 🔴 2026-10-10 修（宪法 C3 零分母）：原写
                #   `"已选：[len(current_identity.selected_traits)] / 2"`
                #   —— x/N 计数（还差几个才能提交＝暴露缺口）。
                #   ⛔ 但"还差几个"是本屏的**操作必需信息**（要选够才能提交），
                #   不能简单删掉。⇒ 改为**不计数的状态提示**：够/不够各一句。
                if len(current_identity.selected_traits) >= 2:
                    text "特征齐了——可以按下了。":
                        size 16
                        color "#cdbfa0"
                        xalign 0.5
                else:
                    text "再挑一个特征。":
                        size 16
                        color "#cdbfa0"
                        xalign 0.5

                null height 15

                for trait in current_identity.selected_traits:
                    # 🔴 2026-10-12 修（同上）：原 color "#2a2a2a" 与中栏底色 "#2a2520"
                    #   几乎同色（≈1.0:1）⇒ 已选特征在玩家面等于空白行。
                    text "· [trait]" size 16 color "#cdbfa0":
                        xalign 0.5

                null height 20

                # 提示
                if len(current_identity.selected_traits) == 2:
                    text "这两个特征指向谁？" size 14 color "#888":
                        xalign 0.5

            # 右栏：真实身份
            frame:
                xsize 280
                ysize 500
                background "#2a2520"
                padding (15, 15, 15, 15)

                has vbox
                text "真实身份" size 20 color "#8b7355":
                    xalign 0.5

                null height 15

                # 候选身份列表
                vbox:
                    spacing 8
                    for identity in current_identity.candidate_identities:
                        # 🔴 2026-10-12 修（同上，本屏最严重处）：原按钮**没有任何 hover 样式**、
                        #   文字 "#2a2a2a" 压在 "#3a3530" 上 ⇒ **任何状态下都读不出候选身份**。
                        textbutton identity:
                            action Function(id_pick_identity, identity)
                            xfill True
                            ypadding 6
                            text_size 18
                            text_xalign 0.5
                            text_color ("#2a2520" if identity == current_identity.selected_identity else "#cdbfa0")
                            text_hover_color "#2a2520"
                            background ("#cdbfa0" if identity == current_identity.selected_identity else "#3a3530")
                            hover_background "#cdbfa0"

        # 底部按钮
        hbox:
            xalign 0.5
            yalign 0.92
            spacing 30

            textbutton "提交推断":
                action Function(id_submit_ui)
                sensitive (current_identity.can_submit() and not current_identity.solved)
                text_color "#cdbfa0"
                text_size 18

            # 🔴 2026-10-11 修：本屏由 renpy.show_screen("identity_deduction_screen") 打开
            #    （叠加层）——Return() 不关屏，modal True 吞 ESC 卡死。正解＝Hide()。
            textbutton "清空重选":
                action Function(id_reset_selection)
                text_color "#888"
                text_size 16

            textbutton "关闭":
                action Hide("identity_deduction_screen")
                text_color "#888"
                text_size 16
    else:
        textbutton "关闭":
            action Hide("identity_deduction_screen")
            xalign 0.5 yalign 0.92 text_color "#888" text_size 16


# ============================================================================
# 示例数据
# ============================================================================
init python:
    IDENTITY_PROFILES = {
        "hiyosa": {
            "person_id": "hiyosa",
            "display_name": "日纱",
            "collected_traits": [
                "总用额发遮着半张脸",
                "动作利落，不像干粗活多年的家政妇",
                "被问起过去就闭口不答",
                "对今镜家旧事知道得太多",
            ],
            "correct_identity": "椎月",
            "candidate_identities": [
                "日纱",
                "椎月",
                "绢代",
            ],
            # 🔴 2026-10-12 加（主人裁定 · 方案A）：推断正确时写入的**非线索 flag**。
            #   命名依设计文档《…交互系统08…》§3.2「写入新 Flag（如 id_suigetsu = True）」
            #   —— `id_` ＋**真实身份**（椎月＝suigetsu），⛔ 不是 person_id（hiyosa）。
            "reward_flag": "id_suigetsu",
        },
    }
