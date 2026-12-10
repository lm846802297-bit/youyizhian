# ============================================================================
# systems/testimony_cross_check.rpy —— 证词交叉验证表
# ⛔⛔ 已封版（2026-10-02）——generic 样例（管家/女仆/船医/门房登记簿/炉火记录）
#   与苍鸦城本作无关，玩家点进去出戏；工具箱入口已灰化。
#   本作的证词矛盾由"双证矛盾指认"(contradiction_match) 承担，勿为本屏接真数据/勿恢复入口。
# 灵感：AKIBA LOST 秋叶原迷失
# A线证词 vs B线证据——标出哪些被证伪了
# ============================================================================
init offset = -3

define CROSS_CHECKS = [
    {"testimony": "管家：\"我整晚在厨房\"", "evidence": "门房登记簿：管家11点在大厅", "result": "❌ 被证伪"},
    {"testimony": "香月：\"我12点在房间\"", "evidence": "女仆：12点在走廊看到香月", "result": "❌ 被证伪"},
    {"testimony": "船医：\"死亡时间10点半\"", "evidence": "炉火记录：11点厨房还有人", "result": "⚠️ 存疑"},
    {"testimony": "伊都：\"我没出过房间\"", "evidence": "窗台上有他的脚印", "result": "❌ 被证伪"},
]

screen testimony_cross_check_screen():
    modal True
    zorder 100
    add Solid("#1a1a1a", xysize=(1280, 720))

    text "⚖️ 证词交叉验证表":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 300 ysize 1
    text "A线的证词，要到B线拿环境信息才能证伪":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 验证表
    frame:
        xalign 0.5 yalign 0.2 xsize 900 ysize 650 background "#2a2520" padding (25, 25, 25, 25)
        vbox spacing 15:
            for check in CROSS_CHECKS:
                frame:
                    xfill True background "#3a3530" padding (15, 15, 15, 15)
                    vbox spacing 8:
                        hbox spacing 10:
                            text "📜" size 18
                            text check["testimony"]:
                                size 15 color "#f3e2bc"
                        hbox spacing 10:
                            text "🔍" size 18
                            text check["evidence"]:
                                size 14 color "#888"
                        text check["result"]:
                            size 15 color "#ff6b6b" bold True

    textbutton "关闭":
        action Return() xalign 0.5 yalign 0.94 text_color "#888" text_size 14
