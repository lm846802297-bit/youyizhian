# ============================================================================
# systems/multi_perspective.rpy —— 多视点交叉叙事系统（#07）
# ----------------------------------------------------------------------------
# 归属：engineering-lead（叙事结构层）
# 依据：脚本/交互系统设计/有翼之暗_交互系统07_多视点交叉叙事系统.md
#
# ★ 核心思路：不同周目解锁不同角色视点，同一事件从不同角度看，
#   信息差拼出完整真相。不是"升层"，是"换个位置重新看"。
# ★ 视点分配：一周目香月 / 二周目麦卡托 / 三周目全景
# ★ 铁律：现象层硬事实不变（谁死了、什么时候、尸体在哪），
#         变的是"谁看到了什么、谁做了什么、谁隐瞒了什么"
# init offset = -9
# ============================================================================
init offset = -9


init python:
    # ========================================================================
    # 数据模型
    # ========================================================================

    class PerspectivePoint:
        """一个视点节点（某个时间段，从某个角色视角看到的内容）。

        Attributes:
            point_id: 节点ID
            time_label: 时间标签（如"第1天 22:00"）
            character: 视角角色（"kisarazu" / "makbata" / "omniscient"）
            visible_facts: 这个视角能看到的事实列表
            hidden_facts: 这个视角看不到的事实（其他视角能看到）
            reward_flag: 解锁该视角后获得的 Flag
        """
        def __init__(self, point_id, time_label, character, visible_facts, hidden_facts, reward_flag=""):
            self.point_id = point_id
            self.time_label = time_label
            self.character = character
            self.visible_facts = visible_facts
            self.hidden_facts = hidden_facts
            self.reward_flag = reward_flag
            self.unlocked = False

        def unlock(self):
            """解锁这个视点。"""
            self.unlocked = True
            if self.reward_flag:
                add_clue(self.reward_flag)

        def get_character_name(self):
            """获取角色中文名。"""
            names = {
                "kisarazu": "香月",
                "makbata": "麦卡托",
                "omniscient": "全景视角",
            }
            return names.get(self.character, self.character)


    class MultiPerspectiveSystem:
        """多视点叙事系统。"""
        def __init__(self):
            self.points = []  # 所有视点节点
            self.current_character = "kisarazu"  # 当前视角

        def add_point(self, point):
            self.points.append(point)

        def get_points_by_character(self, character):
            """获取某角色的所有视点节点。"""
            return [p for p in self.points if p.character == character and p.unlocked]

        def get_points_by_time(self, time_label):
            """获取某个时间点的所有视角（已解锁的）。"""
            return [p for p in self.points if p.time_label == time_label and p.unlocked]

        def switch_character(self, character):
            """切换视角角色。"""
            self.current_character = character

        def unlock_next_week_perspective(self):
            """周目通关后，解锁下一周目的视角。"""
            week = getattr(store, "current_week", 1)
            if week == 1:
                # 一周目通关 → 解锁麦卡托视角
                for p in self.points:
                    if p.character == "makbata":
                        p.unlock()
            elif week == 2:
                # 二周目通关 → 解锁全景视角
                for p in self.points:
                    if p.character == "omniscient":
                        p.unlock()


    # 全局多视点系统实例
    multi_perspective = MultiPerspectiveSystem()


    def init_sample_perspectives():
        """初始化示例视点节点。"""
        # 第1天 22:00 的三个视角
        multi_perspective.add_point(PerspectivePoint(
            point_id="d1_2200_kisarazu",
            time_label="第1天 22:00",
            character="kisarazu",
            visible_facts=[
                "书房门被推开了一条缝",
                "里面没有灯光",
                "我听到了轻微的脚步声",
            ],
            hidden_facts=[
                "麦卡托其实是从侧门进来的",
                "麦卡托和伊都在书房里密谈",
            ],
            reward_flag="H20",
        ))

        multi_perspective.add_point(PerspectivePoint(
            point_id="d1_2200_makbata",
            time_label="第1天 22:00",
            character="makbata",
            visible_facts=[
                "我从侧门溜进了洋馆",
                "伊都在书房里等我",
                "我们谈了关于「那个东西」的事",
            ],
            hidden_facts=[
                "香月在走廊里看到了门缝",
                "香月听到了脚步声",
            ],
            reward_flag="R20",
        ))

        multi_perspective.add_point(PerspectivePoint(
            point_id="d1_2200_omniscient",
            time_label="第1天 22:00",
            character="omniscient",
            visible_facts=[
                "香月在走廊尽头，看到书房门开了条缝",
                "麦卡托从侧门进入，和伊都在书房密谈",
                "木更津在大厅假装看书，其实在偷听",
            ],
            hidden_facts=[],
            reward_flag="R25",
        ))


# ============================================================================
# Screen：多视点切换界面
# ============================================================================
screen perspective_switcher():
    """视点切换面板（在剧情中弹出）。"""
    modal True
    zorder 100

    add Solid("#1a1a1a", xysize=(1280, 720))

    # 标题
    text "🔀 视角切换":
        xalign 0.5
        yalign 0.05
        size 28
        color "#cdbfa0"
        bold True

    # 时间点选择
    text "选择时间点：" size 20 color "#8b7355":
        xalign 0.3
        yalign 0.15

    # 可切换的视角列表
    frame:
        xalign 0.5
        yalign 0.25
        xsize 800
        ysize 400
        background "#2a2520"
        padding (20, 20, 20, 20)

        has vbox
        text "当前视角：[multi_perspective.points[0].get_character_name()]":
            size 22
            color "#cdbfa0"
            bold True

        null height 20

        text "这个时间点，你能看到：" size 18 color "#8b7355"

        null height 10

        # 显示当前视角能看到的事实
        if multi_perspective.points:
            for fact in multi_perspective.points[0].visible_facts:
                text "· [fact]" size 18 color "#2a2a2a":
                    xalign 0
                    yoffset 0

    # 底部按钮
    hbox:
        xalign 0.5
        yalign 0.9
        spacing 30

        textbutton "切换视角":
            action Return()
            text_color "#cdbfa0"
            text_size 18

        textbutton "关闭":
            action Return()
            text_color "#888"
            text_size 16


# 初始化示例数据
init python:
    init_sample_perspectives()
