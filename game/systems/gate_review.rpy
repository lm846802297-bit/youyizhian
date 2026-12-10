# 终局回看只重现原现场的基础物证，不重跑搜查标签或物证组合。
init python:
    def gate_review_available():
        return (not getattr(store, "main_menu", False)
                and not getattr(store, "_in_replay", False)
                and (getattr(store, "saved_story_day", 0) or 0) >= 7
                and renpy.get_screen("vote_choice") is not None)

    def gate_review_hotspots():
        site = INVESTIGATION_SITES["hellgate"]
        return tuple(hs for hs in site["hotspots"]
                     if hs.get("type") == "H" and hs["clue_id"] in site["required"])

    def gate_review_record(hotspot_id):
        if not gate_review_available():
            return
        for hs in gate_review_hotspots():
            if hs["id"] == hotspot_id and not has(hs["clue_id"]):
                # Retain confirmed notes when Ren'Py restarts the vote interaction on load.
                renpy.retain_after_load()
                add_clue(hs["clue_id"], title=hs["title"], text=hs["text"], category="H")
                return

screen gate_review():
    modal True
    zorder 320
    default inspected = None
    key "K_ESCAPE" action If(inspected is None, Hide("gate_review"), SetScreenVariable("inspected", None))

    add INVESTIGATION_SITES["hellgate"]["cg"]

    if inspected is None:
        for hs index hs["id"] in gate_review_hotspots():
            button:
                pos hotspot_pos(hs)
                xysize (120, 120)
                background None
                mouse "button"
                alt hs["title"]
                hover_background Transform("inv_hotspot_glow", alpha=0.45, xysize=(200, 200))
                action SetScreenVariable("inspected", hs)

        textbutton "回到表决":
            align (1.0, 0.0)
            offset (-22, 18)
            background Solid("#17140fec")
            text_color "#ece7dd"
            text_hover_color "#e8cf9a"
            action Hide("gate_review")
    else:
        add Solid("#090705cf")
        frame:
            align (0.5, 0.5)
            xsize 820
            padding (42, 34)
            background Solid("#19150f")
            vbox:
                spacing 20
                text inspected["title"] size 28 color "#f3e2bc"
                text inspected["text"] size 24 color "#e8dcc8"
                hbox:
                    spacing 20
                    textbutton "再看看现场":
                        action SetScreenVariable("inspected", None)
                    if not has(inspected["clue_id"]):
                        textbutton "记进手帐":
                            action [Function(gate_review_record, inspected["id"]), SetScreenVariable("inspected", None)]
