# ============================================================================
# systems/objective_logs.rpy —— 客观日志/能耗记录
# 灵感：Among Us
# 门房出入登记、炉火记录、电话总机时间——用被动日志戳穿证词
# ============================================================================
# ⛔⛔ 已封版（2026-10-30）—— generic 样例（门房登记簿/炉火记录/电话总机），与本作无关
# ----------------------------------------------------------------------------
# 本屏**从未接入游戏**（看板 §三百零七「未接入原型屏」23 项之一），且判定**不采纳**：
#   ① 载体虚构：`门房登记簿`／`锅炉房`／`电话总机`／`炉火记录` 在
#      `脚本/原作/有翼之暗.md` **全部 0 次命中** —— 本作没有门房、没有锅炉房台账、
#      也没有电话总机记录。这是别的推理游戏模板（同 perjury_demo.rpy:6 自述的
#      「管家/厨房/门房登记簿——本作无此角色物证」）。
#   ② 功能重复：`evidence_chain`（物证状态链，toolbox_menu.rpy:358）＋
#      `timeline_reconstruction`（时间线重建，toolbox_menu.rpy:620）已在线覆盖同一用途。
#   ③ 数据是硬编时间线（22:15 管家出现在大厅 / 23:40 伊都从二楼下来 / 00:20 香月去书房），
#      与玩家实际获得的线索无关 —— 一旦上屏，玩家会把这些当**事实**。
#   ⇒ 结论：**不接**。若要重做「客观记录」玩法，⛔ 不要改本文件，应
#      用 `evidence_chain` 的数据结构，且载体只许用 `CLUES_H` 里**原作确有的物证**
#      （信封/信笺/家纹/唱片/断头台/铁靴/橘核/箭眼/甲胄…）。
# ⛔ 保留不删：删掉会让后来者失去「模板残留长什么样」的反例（同
#    `data/cross_line_contradictions.rpy` 的处置口径）。
# ============================================================================
init offset = -3

screen objective_logs_screen():
    modal True
    zorder 100
    add Solid("#1a1a1a", xysize=(1280, 720))

    text "📋 客观日志 · 被动证据":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 300 ysize 1
    text "洋馆里的硬件记录不会撒谎——用它去戳穿证人的证词":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 日志分类
    frame:
        xalign 0.5 yalign 0.2 xsize 850 ysize 650 background "#2a2520" padding (25, 25, 25, 25)
        vbox spacing 20:
            text "🚪 门房出入登记簿":
                size 18 color "#cdbfa0" bold True
            vbox spacing 8:
                text "· 22:15 管家出现在大厅" size 14 color "#f3e2bc"
                text "· 23:40 伊都从二楼下来" size 14 color "#f3e2bc"
                text "· 00:20 香月去了一楼书房" size 14 color "#f3e2bc"

            null height 10
            text "🔥 锅炉房炉火记录":
                size 18 color "#cdbfa0" bold True
            vbox spacing 8:
                text "· 22:00-23:00 炉火正常燃烧" size 14 color "#f3e2bc"
                text "· 23:00-23:30 炉火熄灭了！（没人添煤？）" size 14 color "#ff6b6b"
                text "· 23:30 炉火重新点燃" size 14 color "#f3e2bc"

            null height 10
            text "📞 电话总机接通记录":
                size 18 color "#cdbfa0" bold True
            vbox spacing 8:
                text "· 22:30 管家偷偷打了一通外线（1分23秒）" size 14 color "#b8924a"
                text "· 00:15 船医打了一通电话给警察" size 14 color "#f3e2bc"

    textbutton "关闭":
        action Return() xalign 0.5 yalign 0.94 text_color "#888" text_size 14
