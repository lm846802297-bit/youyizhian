# ============================================================================
# systems/witness_abilities.rpy —— 证人技能当工具用
# ⛔⛔ 已封版（2026-10-02）——generic 样例（老管家/船医/女仆/门房登记/死亡时间10点半），
#   与苍鸦城本作无关；全工程无工具箱入口，玩家从未见过。
#   本作"让人看尸体/证尸"由剧情验尸演出 + 搭档纠错（§4.7）承担，不做技能栏。
#   勿接入口/勿改真数据。
# 灵感：侦探杀：罪恶之城（2026）
# 每个证人有专属能力，调用不同人验证不同事
# ============================================================================
init offset = -3

# 证人列表
define WITNESSES = [
    {"id": "butler", "name": "老管家", "ability": "确认某人是否真的去了某地", "unlocked": True, "result": "调用成功！你获得了「门房出入登记」线索。"},
    {"id": "doctor", "name": "船医", "ability": "确认死亡时间和致死原因", "unlocked": True, "result": "调用成功！你确认了死亡时间是晚10点半。"},
    {"id": "maid", "name": "女仆", "ability": "听到走廊的脚步声和对话", "unlocked": True, "result": "调用成功！你听到管家11点在打电话。"},
    {"id": "ito", "name": "伊都", "ability": "家族内部的秘密和规矩", "unlocked": False, "result": "需要先和伊都建立信任才能调用。"},
    {"id": "katsuragi", "name": "木更津", "ability": "超自然现象的解释", "unlocked": False, "result": "三周目才能解锁这个能力。"},
]

init python:
    def call_witness(witness_id):
        """调用证人能力"""
        for witness in WITNESSES:
            if witness["id"] == witness_id:
                if witness["unlocked"]:
                    renpy.notify(witness["result"])
                else:
                    renpy.notify("🔒 " + witness["result"])
                return


screen witness_abilities_screen():
    modal True
    zorder 100
    add Solid("#1a1a1a", xysize=(1280, 720))

    text "👥 证人技能 · 可调用专长":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 350 ysize 1
    text "点击证人调用他的专长——香月/麦卡托不是全能的":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 证人列表
    frame:
        xalign 0.5 yalign 0.2 xsize 900 ysize 650 background "#2a2520" padding (25, 25, 25, 25)
        vbox spacing 18:
            for witness in WITNESSES:
                button:
                    action Function(call_witness, witness["id"])
                    xfill True padding (15, 15, 15, 15)
                    background "#3a3530" hover_background "#cdbfa0"
                    hbox spacing 20:
                        if witness["unlocked"]:
                            text "✅" size 22
                        else:
                            text "🔒" size 22
                        vbox spacing 5:
                            text witness["name"]:
                                size 18 color "#f3e2bc" bold True
                            text "专长：" + witness["ability"]:
                                size 14 color "#888"

    textbutton "关闭":
        action Return() xalign 0.5 yalign 0.94 text_color "#888" text_size 14
