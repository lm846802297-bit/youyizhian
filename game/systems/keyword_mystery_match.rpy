# ============================================================================
# systems/keyword_mystery_match.rpy —— 关键词×谜配对
# ⛔⛔ 已封版（2026-10-02）——generic 样例（丝线锁门/冰锥凶器/管家手表慢20分），
#   与苍鸦城本作无关（本作密室根本不存在、凶器是断头）；全工程无引用无入口，玩家从未见过。
#   "R×U 生成假说"本作已由 clue_combinations（线索合成台）+ hypothesis_system（假设四态）承担。
#   勿接入口/勿改真数据。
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
# 灵感：诡计×逻辑 1-2
# R钥匙 × U谜团配对，生成新假说
# ============================================================================
init offset = -3

default selected_rkey = None
default selected_umyst = None

# 正确配对表
define CORRECT_MATCHES = {
    "R01": {"u": "U01", "hypothesis": "密室是用丝线从外面锁门的——凶手根本没进房间"},
    "R02": {"u": "U02", "hypothesis": "死亡时间晚10点半——那时候谁有不在场证明？"},
    "R03": {"u": "U03", "hypothesis": "凶器是冰锥——融化后就消失了，所以找不到凶器"},
    "R08": {"u": "U04", "hypothesis": "管家手表慢了20分钟——他在隐瞒什么？"},
}

# R钥匙列表
define R_KEYS = [
    {"id": "R01", "name": "丝线锁门"},
    {"id": "R02", "name": "死亡时间"},
    {"id": "R03", "name": "冰锥凶器"},
    {"id": "R08", "name": "手表慢20分钟"},
]

# U谜团列表
define U_MYSTERIES = [
    {"id": "U01", "name": "密室怎么形成的？"},
    {"id": "U02", "name": "真凶是谁？"},
    {"id": "U03", "name": "动机是什么？"},
    {"id": "U04", "name": "管家在隐瞒什么？"},
]

init python:
    def select_rkey(key_id):
        global selected_rkey
        selected_rkey = key_id
        renpy.restart()

    def select_umyst(u_id):
        global selected_umyst
        selected_umyst = u_id
        # 检查配对
        if selected_rkey and selected_umyst:
            check_match()

    def check_match():
        global selected_rkey, selected_umyst
        if selected_rkey in CORRECT_MATCHES:
            correct_u = CORRECT_MATCHES[selected_rkey]["u"]
            if selected_umyst == correct_u:
                hypothesis = CORRECT_MATCHES[selected_rkey]["hypothesis"]
                renpy.notify("✅ 配对成功！生成新假说：" + hypothesis)
            else:
                renpy.notify("❌ 不对，这个R钥匙和这个谜团不搭。")
        else:
            renpy.notify("❌ 不对。")
        # 重置选择
        selected_rkey = None
        selected_umyst = None
        renpy.restart()


screen keyword_mystery_screen():
    modal True
    zorder 100
    add Solid("#1a1a1a", xysize=(1280, 720))

    text "🔗 关键词×谜配对":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 300 ysize 1
    text "先点一个R钥匙，再点一个U谜团——配对成功生成新假说":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 当前选择
    hbox:
        xalign 0.5 yalign 0.16 spacing 30
        text "已选R钥匙：[selected_rkey if selected_rkey else '未选择']":
            size 14 color "#888"
        text "已选U谜团：[selected_umyst if selected_umyst else '未选择']":
            size 14 color "#888"

    # 左边：R钥匙
    frame:
        xalign 0.25 yalign 0.22 xsize 400 ysize 550 background "#2a2520" padding (20, 20, 20, 20)
        has vbox
        text "🔑 R钥匙（关键词）":
            size 18 color "#cdbfa0" bold True xalign 0.5
        null height 15

        vbox spacing 12:
            for key in R_KEYS:
                button:
                    action Function(select_rkey, key["id"])
                    xfill True padding (10, 10, 10, 10)
                    background "#3a3530" hover_background "#cdbfa0"
                    if selected_rkey == key["id"]:
                        text "✅ " + key["id"] + " · " + key["name"]:
                            size 15 color "#f3e2bc" bold True
                    else:
                        text key["id"] + " · " + key["name"]:
                            size 15 color "#f3e2bc"

    # 右边：U谜团
    frame:
        xalign 0.75 yalign 0.22 xsize 400 ysize 550 background "#2a2520" padding (20, 20, 20, 20)
        has vbox
        text "❓ U谜团（待解决）":
            size 18 color "#cdbfa0" bold True xalign 0.5
        null height 15

        vbox spacing 12:
            for mystery in U_MYSTERIES:
                button:
                    action Function(select_umyst, mystery["id"])
                    xfill True padding (10, 10, 10, 10)
                    background "#3a3530" hover_background "#cdbfa0"
                    if selected_umyst == mystery["id"]:
                        text "✅ " + mystery["id"] + " · " + mystery["name"]:
                            size 15 color "#f3e2bc" bold True
                    else:
                        text mystery["id"] + " · " + mystery["name"]:
                            size 15 color "#f3e2bc"

    textbutton "关闭":
        action Return() xalign 0.5 yalign 0.94 text_color "#888" text_size 14
