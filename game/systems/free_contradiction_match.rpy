# ============================================================================
# systems/free_contradiction_match.rpy —— 自由配对证词找矛盾
# ⛔⛔ 已封版（2026-10-02）——Staffer Case 模板，generic 样例（管家厨房/女仆11点/船医死亡时间
#   10点半/门房登记簿/炉火记录）；工具箱入口已注释隐藏。本作"配对找矛盾"由双证矛盾指认屏承担。
# 灵感：Staffer Case
# 把两条证词配对，找逻辑矛盾
# ============================================================================
init offset = -3

default selected_left = None
default selected_right = None

# 证词列表
define LEFT_TESTIMONIES = [
    {"id": "L1", "text": "管家：我整晚都在厨房"},
    {"id": "L2", "text": "女仆：我11点看到香月在走廊"},
    {"id": "L3", "text": "船医：死亡时间是10点半"},
]

define RIGHT_TESTIMONIES = [
    {"id": "R1", "text": "门房登记簿：管家11点在大厅", "match": "L1"},
    {"id": "R2", "text": "香月：我整晚都在房间", "match": "L2"},
    {"id": "R3", "text": "炉火记录：11点厨房没人添煤", "match": "L1"},
]

init python:
    def select_left(id):
        global selected_left
        selected_left = id
        renpy.restart()

    def select_right(id):
        global selected_right, selected_left
        selected_right = id
        # 检查配对
        if selected_left:
            for r in RIGHT_TESTIMONIES:
                if r["id"] == id:
                    if r["match"] == selected_left:
                        renpy.notify("✅ 找到了矛盾！" + r["text"] + " 和 " + selected_left + " 说的对不上。")
                    else:
                        renpy.notify("❌ 不对——这两条证词不矛盾。")
            # 重置
            selected_left = None
            selected_right = None
            renpy.restart()


screen free_contradiction_screen():
    modal True
    zorder 100
    add Solid("#1a1a1a", xysize=(1280, 720))

    text "🔍 自由配对证词 · 找矛盾":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 350 ysize 1
    text "先点左边一条证词，再点右边一条——找逻辑矛盾":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 当前选择
    hbox:
        xalign 0.5 yalign 0.16 spacing 30
        text "已选左边：[selected_left if selected_left else '未选择']":
            size 14 color "#888"
        text "已选右边：[selected_right if selected_right else '未选择']":
            size 14 color "#888"

    # 左边证词
    frame:
        xalign 0.25 yalign 0.22 xsize 400 ysize 550 background "#2a2520" padding (20, 20, 20, 20)
        has vbox
        text "📜 证词A（左边）":
            size 18 color "#cdbfa0" bold True xalign 0.5
        null height 15
        vbox spacing 12:
            for t in LEFT_TESTIMONIES:
                button:
                    action Function(select_left, t["id"])
                    xfill True padding (12, 12, 12, 12)
                    background "#3a3530" hover_background "#cdbfa0"
                    if selected_left == t["id"]:
                        text "✅ " + t["text"]:
                            size 14 color "#f3e2bc" bold True
                    else:
                        text t["text"]:
                            size 14 color "#f3e2bc"

    # 右边证词
    frame:
        xalign 0.75 yalign 0.22 xsize 400 ysize 550 background "#2a2520" padding (20, 20, 20, 20)
        has vbox
        text "📜 证词B（右边）":
            size 18 color "#cdbfa0" bold True xalign 0.5
        null height 15
        vbox spacing 12:
            for t in RIGHT_TESTIMONIES:
                button:
                    action Function(select_right, t["id"])
                    xfill True padding (12, 12, 12, 12)
                    background "#3a3530" hover_background "#cdbfa0"
                    if selected_right == t["id"]:
                        text "✅ " + t["text"]:
                            size 14 color "#f3e2bc" bold True
                    else:
                        text t["text"]:
                            size 14 color "#f3e2bc"

    textbutton "关闭":
        action Return() xalign 0.5 yalign 0.94 text_color "#888" text_size 14
