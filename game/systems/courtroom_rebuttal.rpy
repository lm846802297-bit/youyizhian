# ============================================================================
# systems/courtroom_rebuttal.rpy —— 法庭对质审判系统
# ----------------------------------------------------------------------------
# 灵感：逆转裁判
# 最后真相揭晓前的高潮：嫌疑人作证，玩家拍桌指出矛盾举证反驳
# ============================================================================
# ⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔
# ⛔ 封版裁定 · 2026-09-18：本作不做法庭对质。文件归档保留，勿接线、勿恢复入口。 ⛔
# ⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔⛔
#
# 裁定理由（四条，均有据）：
#  ① 【形态冲突】本作真相揭示是"侦探演说"（木更津/麦卡托站着做陈词），
#     不是法庭作证，木更津不是出庭证人。手册 §4.8.6 曾自记：
#     "先误挂在法庭对质——被纠正：不能拿逆转裁判的法庭壳硬套本作形态"。
#  ② 【已误挂两次】2026-10-03 在 d8_l4_reveal.rpy:799 挂上又撤（同一次会话内两次误挂），
#     说明这不是"数据没配好"，是形态与本作不合。
#  ③ 【唯一挂点被否】本系统唯一自然的落点是 d7_church 礼拜堂当面对质，
#     而 §7.2 已裁定"不做当场拍桌驳倒"——原作该段是麦卡托自以为赢、
#     木更津根本不接招，冷处理散会；硬塞拍桌＝篡改麻耶笔法。
#  ④ 【功能已被更优系统覆盖】玩家"选证据反驳"的诉求已由
#     systems/reasoning/dual_opposition_engine.rpy + screens/dual_opposition_ui.rpy
#     承载，且那套是本作真实数据、已接两个活点（d1b_ch3:693 L1 地狱之门 /
#     n3_vote:48 L3 毒杯），并具备本作要求的两项能力：
#       · do_rebuttal_candidates() 按 store.collected 过滤——「没拿到就不能拿来反驳」
#       · 方案C「无足够证据」选项——证据不足时静默让路，不判错不卡死
#     本系统的功能与之重叠，且是逆转裁判壳（数据含本作不存在的"山部刑警"）。
#
# ⛔ 连带口径（重要）：本轨道不做 ⇒ systems/player_behavior.rpy 的 pb_record_relay
#   永不触发、relay_log 恒空 ⇒ screens/e6_receipt.rpy 的「递证明细」一段永远不出现。
#   这是**零分母规则的正常静默**，不是 bug，验收时不要按"缺功能"报。
#   手册 §0.0「⛔ 玩家当前不可达」与 §6.6 已同步此口径。
# ============================================================================
init offset = -3


# ============================================================================
# 数据：对质场景
# ============================================================================
define COURTROOM_SCENES = {
    "final_confrontation": {
        "title": "最终对质 · 真凶暴露",
        "suspect": "木更津悠也",
        "testimonies": [
            {"text": "我案发时一直在书房，没有离开过。", "contradiction": "H15", "evidence": "窗户上的脚印"},
            {"text": "山部刑警是自杀的。", "contradiction": "R01", "evidence": "密室推理结论"},
            {"text": "我从来没见过那个银质烛台。", "contradiction": "H07", "evidence": "烛台上的指纹"},
        ],
        "max_lives": 3,
    },
}


# ============================================================================
# 状态：当前对质
# ============================================================================
default current_courtroom = None
default current_testimony_idx = 0
default current_lives = 3


# ============================================================================
# 函数：启动对质
# ============================================================================
label start_courtroom(scene_id):
    $ current_courtroom = scene_id
    $ current_testimony_idx = 0
    $ current_lives = COURTROOM_SCENES[scene_id]["max_lives"]

    call screen courtroom_screen()
    return


# ============================================================================
# Screen：法庭对质界面
# ============================================================================
screen courtroom_screen():
    modal True
    zorder 100

    add Solid("#1a1a1a", xysize=(1280, 720))

    if current_courtroom and current_courtroom in COURTROOM_SCENES:
        $ scene_data = COURTROOM_SCENES[current_courtroom]
        # 🔴 dict 点访问修复（B1 同源·第 7 处）：scene_data 是 dict（键
        #   title/suspect/testimonies），点访问渲染即 AttributeError。
        $ _cr_title = scene_data["title"]
        $ _cr_suspect = scene_data["suspect"]
        $ testimony = scene_data["testimonies"][current_testimony_idx]

        # 标题（去"法庭"壳：本作是逐层陈词，玩家当面指证，不是法庭审判）
        text "🗣️ 当面指证 · [_cr_title]":
            xalign 0.5
            yalign 0.05
            size 28
            color "#cdbfa0"
            bold True

        # 装饰线
        add "#b8924a" xalign 0.5 yalign 0.09 xsize 400 ysize 1

        # 层门状态（对照圣经 A.3：不扣命、没有失败结局；没找对就停在这一层）
        text "这一层还没立住——别急着往前走，找对了才走得下去。":
            xalign 0.5
            yalign 0.13
            size 14
            color "#8b7355"
            italic True

        # 嫌疑人证词
        frame:
            xalign 0.5
            yalign 0.2
            xsize 800
            ysize 180
            background "#2a2520"
            padding (25, 25, 25, 25)

            has vbox
            text "👤 [_cr_suspect] 作证：":
                size 16
                color "#8b7355"
                bold True

            null height 10

            text "「[testimony['text']]」":
                size 22
                color "#f3e2bc"
                line_leading 1.6

        # 操作提示
        text "这句话里藏着破绽——挑一张证，当面指出来。":
            xalign 0.5
            yalign 0.48
            size 16
            color "#cdbfa0"

        # 证据列表
        frame:
            xalign 0.5
            yalign 0.55
            xsize 800
            ysize 250
            background "#f5f0e6"
            padding (20, 20, 20, 20)

            has vbox
            text "📎 选择证据举证：":
                size 16
                color "#6b5335"
                bold True

            null height 10

            # 证据网格（示例）
            grid 3 3:
                spacing 10
                xalign 0.5

                for evidence_id in ["H07", "H15", "R01", "H01", "H02", "H03", "H05", "R03", "R08"]:
                    button:
                        action Function(present_evidence, evidence_id)
                        xsize 230
                        ysize 45
                        background "#e8e0d0"
                        hover_background "#cdbfa0"

                        text evidence_id:
                            xalign 0.5
                            yalign 0.5
                            size 16
                            color "#2a2a2a"

        # 底部按钮
        hbox:
            xalign 0.5
            yalign 0.93
            spacing 30

            textbutton "🙋 就用这张":
                action Return()
                text_color "#cdbfa0"
                text_size 18

            textbutton "先放着，再听一句":
                action Function(next_testimony)
                text_color "#888"
                text_size 14


# ============================================================================
# 函数：举证
# ============================================================================
init python:
    def present_evidence(evidence_id):
        global current_courtroom, current_testimony_idx, current_lives

        if not current_courtroom or current_courtroom not in COURTROOM_SCENES:
            return

        scene_data = COURTROOM_SCENES[current_courtroom]
        testimony = scene_data["testimonies"][current_testimony_idx]

        # 递证日志（systems/player_behavior.rpy）：玩家拍桌递了哪张证、
        # 是否由玩家举证推进了对质；只留痕，不判对错，进 E6 收据。
        try:
            pb_record_relay(current_courtroom,
                            relayed=[evidence_id],
                            withheld=[],
                            player_led=(evidence_id == testimony["contradiction"]))
        except Exception:
            pass

        if evidence_id == testimony["contradiction"]:
            # 正确！这一层立住了
            renpy.notify("✅ 对——这句证词有矛盾！")
            renpy.notify("💡 证据：%s" % testimony["evidence"])

            # 嘴上/内心双轨样板：拍桌后香月当着木更津怎么表态——嘴上说什么由玩家选，
            # 与内心立场分轨记录（said_aloud 进 stance_records，不影响判定/lives）。
            try:
                renpy.call("courtroom_say_stance")
            except Exception:
                pass

            # 下一条证词
            if current_testimony_idx < len(scene_data["testimonies"]) - 1:
                current_testimony_idx += 1
            else:
                # 全部对质完成
                renpy.notify("🎉 对质成功！真凶暴露了！")
                renpy.hide_screen("courtroom_screen")
                renpy.call_in_new_context("after_courtroom_complete")
        else:
            # 递错：不扣命、不会输——对照圣经"不存在提交失败，只存在停在这一层"。
            # 这一句还没对上，玩家就停在这一层，可以换一张证、接着想。
            renpy.notify("…这句还没对上。这一层你还提交不了——停在这里，再想想哪张证才对。")

            # 嘴上/内心双轨：当众递错了证——香月嘴上怎么圆场（纯留痕，不影响能否过关）。
            try:
                renpy.call("courtroom_say_wrong")
            except Exception:
                pass

    def next_testimony():
        global current_testimony_idx, current_courtroom

        if not current_courtroom or current_courtroom not in COURTROOM_SCENES:
            return

        scene_data = COURTROOM_SCENES[current_courtroom]
        if current_testimony_idx < len(scene_data["testimonies"]) - 1:
            current_testimony_idx += 1


# ============================================================================
# 嘴上/内心双轨样板：拍桌命中后，香月当着木更津嘴上怎么表态
# （嘴上说什么由玩家选 → 记 said_aloud；内心立场这里固定 oppose，因为敢拍桌就是反对）
# ============================================================================
label courtroom_say_stance():
    menu:
        "这时候，香月嘴上怎么对木更津说？"
        "冷冷补一句，不给他留台阶":
            $ _said = "object"
            "「……看来，有人记错了自己脚印的位置。」"
        "盯着他，把话直接挑明":
            $ _said = "object"
            "「窗户上的脚印——不是你的，还能是谁的？」"
        "话到嘴边又咽下，先留半步":
            $ _said = "silence"
            "（香月把后半句咽了回去。——也许，现在还不是全部说破的时候。）"
    pause 1.5
    # 嘴上说的记成 said_aloud；内心立场固定 oppose（拍桌本身就是反对）。
    # 这是全工程第一处 said_aloud 不再恒 silence 的地方，验证两轨可行。
    $ pb_record_stance("courtroom", "kisarazu", 5, _said, "oppose")
    return


label courtroom_say_wrong():
    menu:
        "当众递错了证——香月嘴上怎么圆？"
        "嘴硬撑着，先不示弱":
            $ _said = "object"
            "「……我只是先试试你这句的成色。接着说。」"
        "自嘲一句，把岔子带过去":
            $ _said = "doubt"
            "「咳，手滑了。——你刚才那句，再说一遍？」"
        "把证据默默收回去，不接话":
            $ _said = "silence"
            "（香月没作声，默默把那张证据收了回去。）"
    pause 1.5
    # 嘴上圆场记 said_aloud；内心这里是 doubt（递错了，自己也没底）。
    $ pb_record_stance("courtroom", "kisarazu", 5, _said, "doubt")
    return


# ============================================================================
# 回调：对质完成
# ============================================================================
label after_courtroom_complete():
    $ renpy.notify("获得最终真相！")
    return
