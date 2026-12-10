# ============================================================================
# systems/elimination_matrix.rpy —— 三要素排除矩阵
# ----------------------------------------------------------------------------
# 灵感：Clue / Cluedo（妙探寻凶）
# 嫌疑人 × 凶器 × 房间 的布尔排除表
# 每拿到一条R钥匙，就可以划掉一个选项
# 剩下的唯一交叉格就是答案
# ============================================================================
# ⛔⛔⛔ 已封版（2026-10-02）——本作不采用此系统，勿接入口、勿特化、勿恢复 ⛔⛔⛔
# 理由：
#   ① 本文件是 generic Cluedo 样例（嫌疑人"管家/女仆/八千代"、凶器"烛台/手枪"、
#      房间"厨房/绞刑塔"），与苍鸦城人物/物证/房间无一对应；
#   ② "划叉划到唯一交叉格＝破案"的 Cluedo 逻辑与本作核心直接冲突——本作无全能解
#      （覆盖率最高单一解仅 64%），矩阵填到唯一格等于杀死 L6（手册 §2.3 自己的 T-Table
#      警告）。本作的"排除"由三处正确系统承担：screens/locked_room_tree.rpy
#      （密室七层逐层排除）、screens/unit_2d_matrices_player.rpy（双人共犯可行性）、
#      systems/layer_closure_report.rpy（结案文书只判自洽不划唯一凶手）。
#   ③ 本 screen 自创建以来全工程无任何 show_screen/工具箱入口，玩家从未见过。
# 处理：保留文件仅作历史参考，顶部已有封版说明；任何人勿为它加入口。
# ----------------------------------------------------------------------------
# 🔧 **主题换皮候选**（2026-10-10 复核追加 · 处置升级）
#   上面「已封版」的结论**依然成立**——玩家零可达已复核证实
#   （本 screen 全工程无 show_screen/工具箱入口；toolbox_menu 相关行已注释）。
#   ⛔ 但⛔ 不要把它当「垃圾」：本文件是**机制完整可跑的通用壳**（screen＋函数齐备），
#      被封的只是**里面填的 generic 占位内容**（与本作人物/物证无一对应）。
#   ⭐ 故改标为「**换皮候选**」：将来扩玩法时，**保留机制外壳、把内容换成本作真实内容**
#      即可复活——这比从零重写的成本低得多。
#   📋 复活前置条件（缺一不可）：
#      ① 把占位名称全量换成苍鸦城真实人物/物证/房间（须回注册表 `data/clues.rpy` 核对）；
#      ② 复核 Constitutional 合规：⛔ 尤其零分母（玩家面⛔ 禁 x/N、「共 N 项」等计数表达）
#         与四不·无开发者术语（屏上⛔ 禁 H##/R## 编号，须走渲染层剥离，参照
#         `perjury_detection.rpy` 的 `evidence_label()` 写法）；
#      ③ 接入口前先跑 `tools/check_clue_semantics.py` 确认不再报真漂移。
#   🔴 现行状态：**未启用、无入口**——未换皮前⛔ 严禁接入口。
# ----------------------------------------------------------------------------
# ============================================================================
init offset = -3


# ============================================================================
# 数据：嫌疑人、凶器、房间列表
# ============================================================================
define ELIMINATION_SUSPECTS = ["管家", "女仆", "木更津", "香月", "山部刑警", "八千代", "雾绘", "夕颜"]
define ELIMINATION_WEAPONS = ["银质烛台", "青铜花瓶", "绳索", "匕首", "手枪", "毒药"]
define ELIMINATION_ROOMS = ["书房", "卧室", "厨房", "大厅", "教堂", "绞刑塔", "地狱之门"]


# ============================================================================
# 数据：R钥匙对应的排除规则
# ============================================================================
define ELIMINATION_RULES = {
    "R01": {"type": "room", "target": "书房", "reason": "书房是密室，外人不可能进出"},
    "R03": {"type": "suspect", "target": "山部刑警", "reason": "山部是死者，不可能是凶手"},
    "R08": {"type": "weapon", "target": "手枪", "reason": "现场没有枪声，排除枪械"},
}


# ============================================================================
# 状态：排除矩阵
# ============================================================================
default persistent.eliminated_suspects = []
default persistent.eliminated_weapons = []
default persistent.eliminated_rooms = []


# ============================================================================
# 函数：排除某个选项
# ============================================================================
init python:
    def eliminate_suspect(name):
        if name not in persistent.eliminated_suspects:
            persistent.eliminated_suspects.append(name)
            return True
        return False

    def eliminate_weapon(name):
        if name not in persistent.eliminated_weapons:
            persistent.eliminated_weapons.append(name)
            return True
        return False

    def eliminate_room(name):
        if name not in persistent.eliminated_rooms:
            persistent.eliminated_rooms.append(name)
            return True
        return False

    def get_remaining_suspects():
        return [s for s in ELIMINATION_SUSPECTS if s not in persistent.eliminated_suspects]

    def get_remaining_weapons():
        return [w for w in ELIMINATION_WEAPONS if w not in persistent.eliminated_weapons]

    def get_remaining_rooms():
        return [r for r in ELIMINATION_ROOMS if r not in persistent.eliminated_rooms]

    def reset_elimination_matrix():
        persistent.eliminated_suspects = []
        persistent.eliminated_weapons = []
        persistent.eliminated_rooms = []


# ============================================================================
# Screen：排除矩阵主界面
# ============================================================================
screen elimination_matrix_screen():
    modal True
    zorder 100

    add Solid("#1a1a1a", xysize=(1280, 720))

    # 标题
    text "🎯 三要素排除矩阵":
        xalign 0.5
        yalign 0.04
        size 26
        color "#cdbfa0"
        bold True

    # 装饰线
    add "#b8924a" xalign 0.5 yalign 0.075 xsize 350 ysize 1

    # 说明
    text "用R钥匙划掉不可能的选项，剩下的唯一交叉格就是真相":
        xalign 0.5
        yalign 0.1
        size 14
        color "#888"

    # 嫌疑人列表
    frame:
        xalign 0.5
        yalign 0.15
        xsize 900
        ysize 180
        background "#2a2520"
        padding (15, 15, 15, 15)

        has vbox
        text "👥 嫌疑人：":
            size 16
            color "#8b7355"
            bold True

        null height 10

        hbox:
            spacing 10
            xalign 0

            for s in ELIMINATION_SUSPECTS:
                $ eliminated = s in persistent.eliminated_suspects

                button:
                    action Function(eliminate_suspect, s)
                    xsize 100
                    ysize 40
                    background "#3a3530"
                    hover_background "#cdbfa0"

                    if eliminated:
                        text "❌ " + s:
                            xalign 0.5
                            yalign 0.5
                            size 13
                            color "#666"
                            strikethrough True
                    else:
                        text s:
                            xalign 0.5
                            yalign 0.5
                            size 14
                            color "#f3e2bc"

    # 凶器列表
    frame:
        xalign 0.5
        yalign 0.38
        xsize 900
        ysize 150
        background "#2a2520"
        padding (15, 15, 15, 15)

        has vbox
        text "🔪 凶器：":
            size 16
            color "#8b7355"
            bold True

        null height 10

        hbox:
            spacing 10
            xalign 0

            for w in ELIMINATION_WEAPONS:
                $ eliminated = w in persistent.eliminated_weapons

                button:
                    action Function(eliminate_weapon, w)
                    xsize 130
                    ysize 40
                    background "#3a3530"
                    hover_background "#cdbfa0"

                    if eliminated:
                        text "❌ " + w:
                            xalign 0.5
                            yalign 0.5
                            size 13
                            color "#666"
                            strikethrough True
                    else:
                        text w:
                            xalign 0.5
                            yalign 0.5
                            size 14
                            color "#f3e2bc"

    # 房间列表
    frame:
        xalign 0.5
        yalign 0.57
        xsize 900
        ysize 150
        background "#2a2520"
        padding (15, 15, 15, 15)

        has vbox
        text "🏠 现场：":
            size 16
            color "#8b7355"
            bold True

        null height 10

        hbox:
            spacing 10
            xalign 0

            for r in ELIMINATION_ROOMS:
                $ eliminated = r in persistent.eliminated_rooms

                button:
                    action Function(eliminate_room, r)
                    xsize 110
                    ysize 40
                    background "#3a3530"
                    hover_background "#cdbfa0"

                    if eliminated:
                        text "❌ " + r:
                            xalign 0.5
                            yalign 0.5
                            size 13
                            color "#666"
                            strikethrough True
                    else:
                        text r:
                            xalign 0.5
                            yalign 0.5
                            size 14
                            color "#f3e2bc"

    # 当前剩余
    frame:
        xalign 0.5
        yalign 0.76
        xsize 900
        ysize 80
        background "#3a3530"
        padding (15, 15, 15, 15)

        text "📊 剩余嫌疑人：[len(get_remaining_suspects())] 个 · 剩余凶器：[len(get_remaining_weapons())] 件 · 剩余现场：[len(get_remaining_rooms())] 处":
            xalign 0.5
            yalign 0.5
            size 16
            color "#cdbfa0"

    # 底部按钮
    hbox:
        xalign 0.5
        yalign 0.92
        spacing 30

        textbutton "🔄 重置矩阵":
            action Function(reset_elimination_matrix)
            text_color "#888"
            text_size 14

        textbutton "关闭":
            action Return()
            text_color "#888"
            text_size 14
