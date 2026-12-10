# 旧档兼容：在现有进度内补读第三日问讯，不跳回主线，也不改终局门槛。
init python:
    def d3_questionnaire_review_pending():
        return (not getattr(store, "main_menu", False)
                and not getattr(store, "_in_replay", False)
                and (getattr(store, "saved_story_day", 0) or 0) >= 4
                and (not has("U15") or not has("H39")))

    def d3_questionnaire_review_finish():
        if not d3_questionnaire_review_pending():
            return
        # Keep confirmed notes if the parent interaction restarts on load.
        renpy.retain_after_load()
        for cid in ("U15", "H39"):
            if not has(cid):
                info = CLUES[cid]
                add_clue(cid, title=info["title"], text=info["text"],
                         category=cid[0], silent=(cid == "U15"))

screen d3_questionnaire_review():
    modal True
    zorder 320
    key "K_ESCAPE" action Hide("d3_questionnaire_review")
    default page = 0

    add Solid("#090705cf")
    frame:
        align (0.5, 0.5)
        xsize 820
        padding (42, 34)
        background Solid("#19150f")

        vbox:
            spacing 20

            text "第三日 · 问讯摘录":
                size 28
                color "#f3e2bc"

            if page == 0:
                text "木更津：还有一点。另有一个山部可能会看漏的人。" size 24 color "#e8dcc8"
                text "「另有一个？其他还有谁……你是说大厨吗？」" size 24 color "#e8dcc8"
            elif page == 1:
                text "木更津：非也。" size 24 color "#e8dcc8"
                text "我也思考了一下，但是想不出来。今镜家的人也好，用人也好，甚至连查案方的人应该都被包含在文氏图里了。" size 24 color "#e8dcc8"
                text "「那你说是谁？」" size 24 color "#e8dcc8"
            else:
                text "木更津：就是畝傍自己啊。" size 24 color "#e8dcc8"

            hbox:
                spacing 20
                textbutton "先不看":
                    action Hide("d3_questionnaire_review")
                if page < 2:
                    textbutton "继续读":
                        action SetScreenVariable("page", page + 1)
                else:
                    textbutton "把笔录收进手帐":
                        action [Function(d3_questionnaire_review_finish), Hide("d3_questionnaire_review")]

