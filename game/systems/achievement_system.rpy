# ============================================================================
# systems/achievement_system.rpy —— 成就系统
# 收集R钥匙、解锁周目、完成谜题、走完结局都会解锁成就
# ----------------------------------------------------------------------------
# 2026-12-10 扩充（专业对标 · 成就扩充）：
#   ① 主成就 11 → 17：新增「落幕／走不回来的路／第一眼／翻开的手／另一座村庄／
#      自己拆自己」；每条都在真实路径上有触发点（flags／gallery／notebook_3d／
#      nohu_explore／player_behavior），⛔ 无空挂条目。
#   ② 成就屏改「只列已解锁」——宪法 C3 零分母：⛔ 不摆未解锁位、⛔ 不给 x/N、
#      ⛔ 不写「还剩」。玩家看到的就是自己留下的痕迹。
#   ③ 并入推理成就（systems/hypothesis_system.rpy 的 _ACHIEVEMENT_DEFS，本周目足迹），
#      与主成就（跨周目累计）分栏；⛔ 不复制其数据表，避免两处漂移。
# ============================================================================
init offset = -3

# 成就列表（顺序＝成就屏上屏顺序）
define ACHIEVEMENTS = [
    {"id": "first_clue", "name": "初来乍到", "desc": "收集第一条线索"},
    {"id": "first_speech", "name": "摆上桌", "desc": "第一次把自己的推理摆到台面上"},
    {"id": "five_rkeys", "name": "小有斩获", "desc": "收集5条R推理钥匙"},
    {"id": "ten_rkeys", "name": "推理专家", "desc": "收集10条R推理钥匙"},
    {"id": "first_week2", "name": "二周目玩家", "desc": "解锁二周目"},
    {"id": "first_week3", "name": "三周目玩家", "desc": "解锁三周目"},
    {"id": "finish_l1", "name": "第一层通关", "desc": "完成L1的所有谜题"},
    {"id": "finish_l3", "name": "第三层通关", "desc": "完成L3的所有谜题"},
    {"id": "triple_verify", "name": "三人成组", "desc": "完成第一次三人成组验证"},
    {"id": "bookmark_added", "name": "标记狂人", "desc": "添加第一个书签"},
    {"id": "graduated", "name": "毕业啦", "desc": "通过毕业考试"},
    {"id": "first_ending", "name": "落幕", "desc": "第一次迎来一个结局"},
    {"id": "first_bad_end", "name": "走不回来的路", "desc": "第一次走进走不回来的那一条"},
    {"id": "first_cg", "name": "第一眼", "desc": "第一次在档案里留下一幅画"},
    {"id": "journal_open", "name": "翻开的手", "desc": "第一次翻开手账"},
    {"id": "nohu_first", "name": "另一座村庄", "desc": "第一次在野户村走到一段路的尽头"},
    {"id": "self_overturn", "name": "自己拆自己", "desc": "第一次推翻自己先前的结论"},
]

# ⛔ 宪法 C1 不剧透：这三条推理成就的 desc 直指核心反转，
#   成就屏只显示名字、不显示描述（解锁 toast 仍走 hypothesis_system 原文）。
define HS_ACHV_DESC_MASK = ("awakened_reader", "sacrificer", "complicit_reader")

default persistent.unlocked_achievements = []

init python:
    def unlock_achievement(achievement_id):
        """解锁成就（幂等；persistent 跨周目/重开保留）。"""
        # 找到对应成就
        for ach in ACHIEVEMENTS:
            if ach["id"] == achievement_id:
                if achievement_id not in persistent.unlocked_achievements:
                    persistent.unlocked_achievements.append(achievement_id)
                    renpy.notify("🏆 成就解锁：" + ach["name"])
                return

    def achievement_view_main():
        """已解锁的主成就（⛔ 未解锁不入列——零分母 C3）。"""
        _un = getattr(persistent, "unlocked_achievements", None) or []
        return [a for a in ACHIEVEMENTS if a["id"] in _un]

    def achievement_view_hypothesis():
        """已解锁的推理成就 [(name, desc)]；数据表在 hypothesis_system，⛔ 不在此复制。"""
        _defs = getattr(store, "_ACHIEVEMENT_DEFS", None) or {}
        _un = getattr(store, "hs_achievements", None) or {}
        _out = []
        for _k in _defs:
            if _k in _un:
                _desc = "" if _k in HS_ACHV_DESC_MASK else _defs[_k].get("desc", "")
                _out.append((_defs[_k].get("name", _k), _desc))
        return _out


screen achievement_system_screen():

    modal True
    zorder 100

    key "K_ESCAPE" action Hide("achievement_system_screen")

    add Solid("#1a1a1a", xysize=(1280, 720))

    text "🏆 成就":
        xalign 0.5
        yalign 0.035
        size 26
        color "#cdbfa0"
        bold True

    add "#b8924a" xalign 0.5 yalign 0.072 xsize 200 ysize 1

    # 🔴 宪法 C3 零分母：⛔ 不显示已解锁数 / 总数 / 缺口。
    text "🏆 成就——你在这座宅子里留下的痕迹":
        xalign 0.5
        yalign 0.095
        size 14
        color "#888"

    frame:
        xalign 0.5
        yalign 0.13
        xsize 940
        ysize 660
        background "#2a2520"
        padding (24, 20, 24, 20)

        viewport:
            mousewheel True
            draggable True
            scrollbars "vertical"

            vbox:
                spacing 12
                xfill True

                $ _ach_main = achievement_view_main()
                $ _ach_hs = achievement_view_hypothesis()

                if not _ach_main and not _ach_hs:
                    text "还没有留下痕迹。":
                        size 16
                        color "#8a8071"
                        xalign 0.5

                if _ach_main:
                    text "宅邸 · 跨周目":
                        size 15
                        color "#b8924a"
                        bold True

                    for _a in _ach_main:
                        frame:
                            xfill True
                            background "#3a3530"
                            padding (12, 10, 12, 10)
                            hbox:
                                spacing 12
                                text "◆" size 16 color "#b8924a"
                                vbox:
                                    spacing 2
                                    text _(_a["name"]):
                                        size 16
                                        color "#f3e2bc"
                                        bold True
                                    text _(_a["desc"]):
                                        size 13
                                        color "#9a9284"

                if _ach_hs:
                    text "推理 · 本周目":
                        size 15
                        color "#b8924a"
                        bold True
                        yoffset 6

                    for _hn, _hd in _ach_hs:
                        frame:
                            xfill True
                            background "#3a3530"
                            padding (12, 10, 12, 10)
                            hbox:
                                spacing 12
                                text "◇" size 16 color "#8b7355"
                                vbox:
                                    spacing 2
                                    text _(_hn):
                                        size 16
                                        color "#f3e2bc"
                                        bold True
                                    text _(_hd):
                                        size 13
                                        color "#9a9284"

    textbutton "关闭":
        action Hide("achievement_system_screen")
        xalign 0.5
        yalign 0.95
        text_color "#888"
        text_size 14
