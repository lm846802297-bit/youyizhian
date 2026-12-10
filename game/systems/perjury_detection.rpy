# ============================================================================
# systems/perjury_detection.rpy —— 伪证系统
# 灵感：逆转裁判
# 证人会故意做伪证——识别出来，拍桌！
# ============================================================================
init offset = -3

# 正确证据（对照圣经 R09：保险柜覆灰是伪证，灰是撒上去的 → 密室根本不存在）
define CORRECT_EVIDENCE = "R09 覆灰是撒上去的"

# 证据列表（本作真实钥匙；圣经 L594：R09 须与 R10 合用才锚定人，这里先戳穿伪证本身）
define EVIDENCE_LIST = [
    "H21 保险柜覆灰均匀",
    "R09 覆灰是撒上去的",
    "R03 委托信冒名伪造",
    "R10 额发后的脸",
    "H15 断头台上的雾绘",
    "R25 几十亿分之一",
]

init python:
    def evidence_label(ev):
        # 玩家面只显示名称，不带线索编号（四不：无开发者术语）
        # 数据保留 'ID 名称' 便于溯源；清洗只发生在渲染层（同 hs_player_text 思路）
        parts = ev.split(" ", 1)
        return parts[1] if len(parts) > 1 else ev

    function_detected = False

    def perjury_present_evidence(evidence, review=False):
        """拿出证据戳穿这句伪证；错了不惩罚，停在这一层（圣经 A.3）"""
        global function_detected
        if not has(evidence.split()[0]) or (review and not has(CORRECT_EVIDENCE.split()[0])):
            return None
        if evidence == CORRECT_EVIDENCE:
            renpy.notify("⚡ 就是这一条——灰是撒上去的。所谓密室，根本不存在。")
            # 解锁对应的手法三态图（diagram_system）：覆灰撒放 + 备用钥匙复原，
            # 玩家刚戳穿伪证，立刻在图解里看到"均匀→扰动→复原"，形成闭环。
            if review:
                renpy.hide_screen("perjury_detection_screen")
                return None
            try:
                unlock_diagram("b4_ash_restore")
                unlock_diagram("b2_spare_key")
            except Exception:
                pass
            function_detected = True
            return True
        else:
            renpy.notify("…还戳不破。这句'密室成立'的假，到底是哪一条掀的？再想想。")


screen perjury_detection_screen(review=False):
    modal True
    zorder 100
    $ _perjury_close = Hide("perjury_detection_screen") if review else Return()
    key "K_ESCAPE" action _perjury_close
    add Solid("#1a1a1a")

    text "⚡ 这句证词里有假":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 300 ysize 1
    text "走到这一步，要先把'密室成立'这句假话戳穿":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 伪证（低层陈词里"密室成立"的说法）
    frame:
        xalign 0.5 yalign 0.17 xsize 900 ysize 210 background "#2a2520" padding (25, 25, 25, 25)
        has vbox
        text "👤 上一层的陈词这么说：":
            size 18 color "#cdbfa0" bold True
        null height 15
        text "\"保险柜覆灰均匀，没人动过——这是一间完美密室，外人不可能进出。\"":
            size 18 color "#f3e2bc" xalign 0.5
        null height 15
        text "（覆灰真的是'没人动过'吗？哪一条能掀了这句假？）":
            size 14 color "#888" xalign 0.5

    # 证据列表
    frame:
        xalign 0.5 yalign 0.46 xsize 900 ysize 260 background "#2a2520" padding (25, 25, 25, 25)
        has vbox
        text "💼 你持有的证据：":
            size 18 color "#cdbfa0" bold True
        null height 15
        grid 2 3:
            allow_underfull True
            spacing 15
            for evidence in [e for e in EVIDENCE_LIST if has(e.split()[0])]:
                button:
                    id "perjury_evidence_" + evidence.split()[0]
                    action Function(perjury_present_evidence, evidence, review=review)
                    xsize 380 ysize 45 background "#3a3530" hover_background "#ff6b6b"
                    text evidence_label(evidence):
                        xalign 0.5 yalign 0.5 size 15 color "#f3e2bc"

    textbutton "关闭":
        action _perjury_close xalign 0.5 yalign 0.94 text_color "#888" text_size 14
