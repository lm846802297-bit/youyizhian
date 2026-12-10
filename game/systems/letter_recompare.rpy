# 已读两封信时，可以在原进度中并排重读；不代替读信或提交反思。
init python:
    def can_recompare_read_letters():
        return (not getattr(store, "main_menu", False)
                and not getattr(store, "_in_replay", False)
                and (getattr(store, "saved_story_day", 0) or 0) >= 1
                and has("H24") and has("H25") and not has("H26"))

    def record_recompared_letters():
        if can_recompare_read_letters():
            # Keep confirmed notes if the parent interaction restarts on load.
            renpy.retain_after_load()
            add_clue("H26", title="同时寄到的两封信",
                     text="两封信几乎同时寄达。", category="H")

screen recompare_read_letters():
    modal True
    zorder 320
    key "K_ESCAPE" action Hide("recompare_read_letters")
    default compared = False
    add Solid("#090705cf")

    frame:
        align (0.5, 0.5)
        xsize 820
        padding (42, 34)
        background Solid("#19150f")

        vbox:
            spacing 20
            text "委托信与恐吓信" size 28 color "#f3e2bc"
            if compared:
                text "（两封信几乎同时送到。委托信和恐吓信的寄出时间，没差几个小时。）" size 24 color "#e8dcc8"
            else:
                text "（我把署名伊都的委托信和那封剪贴的恐吓信并排放好。）" size 24 color "#e8dcc8"
            hbox:
                spacing 20
                textbutton "先收起来":
                    action Hide("recompare_read_letters")
                if compared:
                    textbutton "把对照结果记进手帐":
                        action [Function(record_recompared_letters), Hide("recompare_read_letters")]
                else:
                    textbutton "对照寄出的时间":
                        action SetScreenVariable("compared", True)

