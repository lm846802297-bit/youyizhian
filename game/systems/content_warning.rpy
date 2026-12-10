# ============================================================================
# systems/content_warning.rpy —— 内容警示（首发一次 ＋ 关于页可重看）
# ----------------------------------------------------------------------------
# 口径：
#   · 首次进入标题画面弹一次；确认后写 persistent.content_warning_ack（一次即止）。
#   · 只写**内容类别**（谋杀／尸体／暴力／心理压迫／噪点抖动），
#     ⛔ 不点角色、手法、结局、层数（宪法 C1 不剧透）。
#   · 关于页留「内容警示」入口，随时可重看。
#   · ⛔ 不写任何计数／进度／缺口（宪法 C3 零分母）。
# 接入：
#   · 标题画面 on "show" → If(未确认, show_screen(...), NullAction())
#   · 关于页按钮 → show_screen(...)
# ============================================================================

default persistent.content_warning_ack = False

define CONTENT_WARNING_LINES = [
    "本作是一部以封闭宅邸为舞台的推理作品。",
    "故事中包含谋杀、尸体、暴力行为与心理压迫的描写。",
    "部分演出使用画面噪点与镜头抖动。",
    "本作中的人物、地点与事件均为虚构。",
    "建议十六岁以上玩家游玩。",
]


init python:

    def _cw_ack():
        """记下「已读」；幂等。"""
        persistent.content_warning_ack = True


screen content_warning_notice():

    modal True
    zorder 400

    add Solid("#0b0a09ee")

    key "K_ESCAPE" action [Function(_cw_ack), Hide("content_warning_notice")]

    frame:
        xalign 0.5
        yalign 0.5
        xsize 820
        background "#1c1916f2"
        padding (48, 40, 48, 36)

        vbox:
            spacing 16
            xfill True

            text _("阅读前须知"):
                xalign 0.5
                size 30
                color "#cdbfa0"
                bold True

            add "#b8924a" xalign 0.5 xsize 180 ysize 1

            for _cw_ln in CONTENT_WARNING_LINES:
                text _(_cw_ln):
                    size 19
                    color "#ded3bf"
                    line_spacing 8

            null height 8

            textbutton _("我已了解"):
                action [Function(_cw_ack), Hide("content_warning_notice")]
                xalign 0.5
                text_size 20
                text_color "#f3e2bc"
                text_hover_color "#ffffff"
