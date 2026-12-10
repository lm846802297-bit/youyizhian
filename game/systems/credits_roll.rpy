# ============================================================================
# systems/credits_roll.rpy —— 片尾制作人员（分页式 · 可跳过）
# ----------------------------------------------------------------------------
# 为什么分页而不做滚动跑马灯：
#   · 本作有 5 档字号缩放（EP-01 S08），滚动字幕在最大档会溢出、行高不可控；
#   · 分页每页字数固定，任何字号下都能完整读完，且可点击/定时推进。
# 入口：
#   · 标题画面「◆ 制作人员」→ show_screen("credits_roll", _tag="credits_ovl")
#   · 终章 ED 之后 → epilogue.rpy show_ending_after_epilogue 内 call screen credits_roll(story=True)
# 纪律：
#   · ⛔ 不写任何计数／进度（宪法 C3 零分母）；
#   · 只列可核实来源（原作／译本／引擎／字体／致谢），⛔ 不臆造第三方署名。
#   ⭐ 署名已定：企划・改编・剧本 与 程序・美术・音频 均为「法眼青山」（全表生效）；如须分职务具名，
#      在 CREDITS_PAGES 里把 ("role", ...) 与 ("name", CREDITS_STAFF_NAME) 拆开即可。
# ============================================================================

define CREDITS_STAFF_NAME = "法眼青山"

define CREDITS_PAGES = [
    [
        ("title", "《有翼之暗》"),
        ("role", "原　作"),
        ("name", "麻耶雄嵩《有翼之暗》"),
    ],
    [
        ("role", "企划・改编・剧本"),
        ("name", CREDITS_STAFF_NAME),
        ("role", "程序・美术・音频"),
        ("name", CREDITS_STAFF_NAME),
        ("role", "引擎"),
        ("name", "Ren'Py"),
    ],
    [
        ("role", "字体"),
        ("name", "Source Han Serif（SIL Open Font License 1.1）"),
        ("role", "致谢"),
        ("name", "读到这里的每一位读者"),
        ("name", "以及所有让这座宅邸成形的人"),
    ],
    [
        ("title", "——闭幕。"),
        ("name", "本作为非商业同人作品"),
    ],
]


screen credits_roll(story=False):

    modal True
    zorder 350

    default page = 0

    add Solid("#000000")

    ## 整屏点击推进；末页再点一次 → 剧情内 Return／标题界面 Hide
    button:
        xfill True
        yfill True
        background None
        action If(
            page + 1 < len(CREDITS_PAGES),
            SetScreenVariable("page", page + 1),
            If(story, Return(), Hide("credits_roll")),
        )

    $ _cr_page = CREDITS_PAGES[page]

    vbox:
        xalign 0.5
        yalign 0.44
        spacing 14

        for _cr_kind, _cr_line in _cr_page:
            if _cr_kind == "title":
                text _(_cr_line):
                    xalign 0.5
                    size 40
                    color "#e8dcc4"
            elif _cr_kind == "role":
                text _(_cr_line):
                    xalign 0.5
                    size 16
                    color "#8a8071"
            else:
                text _(_cr_line):
                    xalign 0.5
                    size 22
                    color "#ded3bf"

    ## 页脚提示（非按钮文字，避免遮挡点击热区）
    text _("点击继续　·　ESC 跳过"):
        xalign 0.5
        yalign 0.93
        size 13
        color "#5f5a52"

    key "K_ESCAPE" action If(story, Return(), Hide("credits_roll"))

    ## 自动推进：每页 9 秒
    timer 9.0:
        repeat True
        action If(
            page + 1 < len(CREDITS_PAGES),
            SetScreenVariable("page", page + 1),
            If(story, Return(), Hide("credits_roll")),
        )
