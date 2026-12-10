# ============================================================================
# systems/cross_line_pollution.rpy —— 双身体共享因果（跨线污染）
# ⛔⛔ 已封版（2026-10-02）——Never7/Remember11 模板，generic 场景状态（花瓶碎了/管家喝醉/
#   窗户开着），且本作是单线六层演说、无 A/B 双线。工具箱入口已注释隐藏。勿接入口。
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
# 灵感：Never7 / Remember11
# 香月线的动作会污染麦卡托线的现场
# ============================================================================
init offset = -3

default scene_state = {
    "vase_broken": False,
    "drunk_butler": False,
    "window_open": False,
}

screen cross_line_pollution_screen():
    modal True
    zorder 100
    add Solid("#1a1a1a", xysize=(1280, 720))

    text "🌉 跨线污染 · 因果共享":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 300 ysize 1
    text "你在A线做的动作，会污染B线的现场——原来如此！":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 污染状态列表
    frame:
        xalign 0.5 yalign 0.2 xsize 800 ysize 650 background "#2a2520" padding (25, 25, 25, 25)
        has vbox
        text "🔍 当前跨线污染状态：":
            size 18 color "#cdbfa0" bold True
        null height 20
        vbox spacing 18:
            for state_name, state_value in scene_state.items():
                frame:
                    xfill True background "#3a3530" padding (15, 15, 15, 15)
                    hbox spacing 15:
                        if state_value:
                            text "✅" size 20
                        else:
                            text "⬜" size 20
                        vbox spacing 5:
                            text state_name:
                                size 16 color "#f3e2bc" bold True
                            if state_name == "vase_broken":
                                text "客厅的花瓶碎了——香月线打翻的，麦卡托线进来时看到碎花瓶" size 13 color "#888"
                            elif state_name == "drunk_butler":
                                text "管家喝醉了——香月线给了他一杯酒，麦卡托线他醉倒错过对话" size 13 color "#888"
                            else:
                                text "书房窗户开着——香月线打开的，麦卡托线进来时窗户是开的" size 13 color "#888"

    textbutton "关闭":
        action Return() xalign 0.5 yalign 0.94 text_color "#888" text_size 14
