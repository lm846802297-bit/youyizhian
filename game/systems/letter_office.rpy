# ============================================================================
# 侦探信箱：只读回看本档已读正文或已见信封；不发送书信、不授线索。
# ============================================================================
init offset = -3

define LETTER_OFFICE_ENTRIES = (
    ("H24", "白色的委托信", (
        "十二月二日上午十点来我住处，有事与你商议。",
        "署名：今镜伊都。",
    )),
    ("H25", "剪贴的恐吓信", (
        "苍鸦城中潜伏着死神。切勿靠近！",
        "文字剪自报纸，字的大小和字体各不相同。",
    )),
    ("H29", "未拆的信", (
        "信封上写着「河原町祗圆先生」。",
        "这封信没有拆开。",
    )),
)

init python:
    def letter_office_entries():
        return tuple(entry for entry in LETTER_OFFICE_ENTRIES if has(entry[0]))

screen letter_office_screen(story=False):
    modal True
    zorder 251
    $ _exit = Return() if story else Hide("letter_office_screen")
    $ _entries = letter_office_entries()
    key "game_menu" action _exit
    add Solid("#100e0bf7")

    frame:
        align (0.5, 0.5)
        xsize 760
        background "#211c16"
        padding (36, 28, 36, 28)

        vbox:
            spacing 16
            text "侦探信箱" size 30 color "#dfd0ae" bold True
            add Solid("#8b7355") xsize 688 ysize 1
            for _cid, _title, _paragraphs in _entries:
                textbutton _title:
                    id ('letter_entry_' + _cid)
                    action ShowTransient("letter_conversation_screen", cid=_cid, _zorder=252)
                    xfill True
                    padding (16, 12, 16, 12)
                    background "#332b21"
                    hover_background "#493b29"
                    text_color "#dfd0ae"
                    text_size 21
            if has("H24") and has("H25") and has("H26"):
                text "手帐记着：两封信几乎同时送到。" size 18 color "#b9a482" id "letter_coincidence"
            textbutton "收起信件":
                action _exit
                xalign 1.0
                text_color "#cdbfa0"
                text_size 19

screen letter_conversation_screen(cid):
    modal True
    zorder 252
    $ _entry = next((item for item in letter_office_entries() if item[0] == cid), None)
    key "game_menu" action Hide("letter_conversation_screen")
    add Solid("#100e0bf7")

    frame:
        align (0.5, 0.5)
        xsize 780
        background "#e8dcc4"
        padding (40, 32, 40, 32)

        vbox:
            spacing 18
            if _entry is not None:
                text _entry[1] size 28 color "#372a1b" bold True
                add Solid("#a48a60") xsize 700 ysize 1
                for _i, _paragraph in enumerate(_entry[2]):
                    text _paragraph size 23 color "#33291e" id ("letter_body_%d" % _i)
            textbutton "返回信箱列表":
                action Hide("letter_conversation_screen")
                xalign 1.0
                text_color "#59452b"
                text_hover_color "#8b542b"
                text_size 19
