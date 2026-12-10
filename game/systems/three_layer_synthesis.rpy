# ============================================================================
# systems/three_layer_synthesis.rpy —— 三层线索合成体系
# ----------------------------------------------------------------------------
# ⛔⛔ 2026-10-07 标记：**已废弃 · 玩家不可达**（四不准则 + 圣经 C.3 判死）。
#    · 该屏显示 H01/H02/R/U 等开发者线索编号，玩家看不懂（术语违规）；
#    · 圣经 C.3 明言双重读法"不作代码实现依据、正确实现是 C.3b 手帐批注系统（已实装）"；
#    · 2026-10-03 已从工具箱撤出（toolbox_menu.rpy:369-372 注释），全库无任何调用。
#    · 处置：与棋盘推理同例，文件保留备查，⛔ 不得重新挂载/调用。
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
# 历史说明（仅存档）：
# 灵感：孙美琪疑案系列
# 直接映射Flag体系：
#   H系列（现象层52条）= 基础线索
#   R系列（推理钥匙28条）= 中级推论（需要2-3条H关联生成）
#   U系列（未解之物48条）= 高层真相（需要多条R关联生成）
# ============================================================================
init offset = -3


# ============================================================================
# 数据：合成配方
# ============================================================================
define H_TO_R_RECIPES = {
    # (H1, H2) → R推论
    ("H01", "H02"): {"result": "R01", "text": "密室+死亡时间 = 他杀不是自杀"},
    ("H03", "H05"): {"result": "R03", "text": "脚印+窗锁 = 凶手从窗户进出"},
    ("H10", "H12"): {"result": "R08", "text": "证词矛盾+时间差 = 有人说谎"},
}

define R_TO_U_RECIPES = {
    # (R1, R2, R3) → U真相
    ("R01", "R03", "R08"): {"result": "U13", "text": "三条推论合起来 = 这不是密室杀人，是人为伪装的"},
}


# ============================================================================
# 状态：三层推理板
# ============================================================================
default synthesis_selected_h = []
default synthesis_selected_r = []


# ============================================================================
# 函数：合成
# ============================================================================
init python:
    def try_h_to_r_synthesis():
        """尝试用两条H合成R。"""
        global synthesis_selected_h

        if len(synthesis_selected_h) != 2:
            renpy.notify("请选择2条H现象线索")
            return

        h1, h2 = synthesis_selected_h

        # 检查配方（顺序无关）
        key1 = (h1, h2)
        key2 = (h2, h1)

        if key1 in H_TO_R_RECIPES:
            result = H_TO_R_RECIPES[key1]
        elif key2 in H_TO_R_RECIPES:
            result = H_TO_R_RECIPES[key2]
        else:
            renpy.notify("❌ 这两条H线索好像拼不出什么推论……")
            return

        # 成功
        renpy.notify("✅ 合成成功！%s" % result["text"])
        add_clue(result["result"])

        # 清空选择
        synthesis_selected_h = []

    def try_r_to_u_synthesis():
        """尝试用多条R合成U真相。"""
        global synthesis_selected_r

        if len(synthesis_selected_r) < 2:
            renpy.notify("请选择至少2条R推论")
            return

        # 检查所有配方
        for recipe_key, result in R_TO_U_RECIPES.items():
            if all(r in synthesis_selected_r for r in recipe_key):
                renpy.notify("✅ 真相合成成功！%s" % result["text"])
                add_clue(result["result"])
                synthesis_selected_r = []
                return

        renpy.notify("❌ 这些R推论还拼不出完整的真相……")


# ============================================================================
# Screen：三层推理板
# ============================================================================
screen three_layer_synthesis_screen():
    modal True
    zorder 100

    add Solid("#1a1a1a", xysize=(1280, 720))

    # 标题
    text "🧪 三层线索合成":
        xalign 0.5
        yalign 0.04
        size 26
        color "#cdbfa0"
        bold True

    # 装饰线
    add "#b8924a" xalign 0.5 yalign 0.075 xsize 300 ysize 1

    # 说明
    text "H现象 + H现象 → R推论 → R推论 + R推论 → U真相":
        xalign 0.5
        yalign 0.1
        size 14
        color "#888"

    # 第一层：H现象
    frame:
        xalign 0.5
        yalign 0.15
        xsize 1000
        ysize 200
        background "#2a2520"
        padding (15, 15, 15, 15)

        has vbox
        text "📍 第一层 · H现象（基础线索）":
            size 16
            color "#8b7355"
            bold True

        null height 10

        hbox:
            spacing 10
            xalign 0

            for h_id in ["H01", "H02", "H03", "H05", "H10", "H12"]:
                $ selected = h_id in synthesis_selected_h

                button:
                    action Function(toggle_h_selection, h_id)
                    xsize 120
                    ysize 40
                    background "#3a3530"
                    hover_background "#cdbfa0"

                    if selected:
                        text "✅ " + h_id:
                            xalign 0.5
                            yalign 0.5
                            size 14
                            color "#2a2a2a"
                    else:
                        text h_id:
                            xalign 0.5
                            yalign 0.5
                            size 14
                            color "#f3e2bc"

        null height 10

        textbutton "🔗 H+H → R推论":
            action Function(try_h_to_r_synthesis)
            xalign 0.5
            text_color "#cdbfa0"
            text_size 16

    # 第二层：R推论
    frame:
        xalign 0.5
        yalign 0.4
        xsize 1000
        ysize 200
        background "#2a2520"
        padding (15, 15, 15, 15)

        has vbox
        text "🧩 第二层 · R推论（推理钥匙）":
            size 16
            color "#8b7355"
            bold True

        null height 10

        hbox:
            spacing 10
            xalign 0

            for r_id in ["R01", "R03", "R08"]:
                $ selected = r_id in synthesis_selected_r

                button:
                    action Function(toggle_r_selection, r_id)
                    xsize 120
                    ysize 40
                    background "#3a3530"
                    hover_background "#cdbfa0"

                    if selected:
                        text "✅ " + r_id:
                            xalign 0.5
                            yalign 0.5
                            size 14
                            color "#2a2a2a"
                    else:
                        text r_id:
                            xalign 0.5
                            yalign 0.5
                            size 14
                            color "#f3e2bc"

        null height 10

        textbutton "💎 R+R+R → U真相":
            action Function(try_r_to_u_synthesis)
            xalign 0.5
            text_color "#cdbfa0"
            text_size 16

    # 关闭按钮
    textbutton "关闭":
        action Return()
        xalign 0.5
        yalign 0.93
        text_color "#888"
        text_size 14


# ============================================================================
# 函数：选择/取消选择
# ============================================================================
init python:
    def toggle_h_selection(h_id):
        global synthesis_selected_h
        if h_id in synthesis_selected_h:
            synthesis_selected_h.remove(h_id)
        else:
            if len(synthesis_selected_h) < 3:
                synthesis_selected_h.append(h_id)

    def toggle_r_selection(r_id):
        global synthesis_selected_r
        if r_id in synthesis_selected_r:
            synthesis_selected_r.remove(r_id)
        else:
            if len(synthesis_selected_r) < 4:
                synthesis_selected_r.append(r_id)
