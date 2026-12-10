# -*- coding: utf-8 -*-
# 物证前后对照：只读抽屉子屏。

init python:
    renpy.music.register_channel("evidence_preview", mixer="music", loop=True)
    _evidence_preview_music_pause = None

    def evidence_chain_entries():
        return [entry for entry in EVIDENCE_CHAINS if all(has(cid) for cid in entry["requires"])]

    def evidence_chain_states(entry):
        return [state for state in entry["states"]
                if layer >= state.get("unlock_layer", 0)
                and all(has(cid) for cid in state.get("requires", ()))]

    def evidence_chain_stop():
        global _evidence_preview_music_pause
        renpy.music.stop(channel="evidence_preview", fadeout=0)
        if _evidence_preview_music_pause is not None:
            renpy.music.set_pause(_evidence_preview_music_pause, channel="music")
            _evidence_preview_music_pause = None

    def evidence_chain_play(path):
        global _evidence_preview_music_pause
        if not renpy.loadable(path):
            return
        if _evidence_preview_music_pause is None:
            _evidence_preview_music_pause = renpy.music.get_pause(channel="music")
        renpy.music.set_pause(True, channel="music")
        renpy.music.play(path, channel="evidence_preview", loop=True, fadeout=0)

screen evidence_chain_screen():
    modal True
    zorder 251
    default selected_id = None
    $ entries = evidence_chain_entries()
    $ entry = next((item for item in entries if item["id"] == selected_id), entries[0] if entries else None)

    key "game_menu" action [Function(evidence_chain_stop), Hide("evidence_chain_screen")]
    on "hide" action Function(evidence_chain_stop, _update_screens=False)
    on "replaced" action Function(evidence_chain_stop, _update_screens=False)
    add Solid("#0e0c08f2")

    frame:
        align (0.5, 0.5)
        xsize 940
        background "#1a1712"
        padding (26, 20, 26, 20)

        vbox:
            spacing 14
            xalign 0.5
            text "物证 · 它们后来怎么样了":
                size 24 color "#cdbfa0" bold True xalign 0.5
            add "#8b7355" xalign 0.5 xsize 280 ysize 1

            if entry:
                hbox:
                    spacing 18

                    frame:
                        xsize 240
                        ysize 420
                        background "#241f18"
                        padding (12, 12, 12, 12)
                        viewport:
                            mousewheel True
                            draggable True
                            scrollbars "vertical"
                            vbox:
                                spacing 8
                                for item in entries:
                                    textbutton item["name"]:
                                        action [Function(evidence_chain_stop), SetScreenVariable("selected_id", item["id"])]
                                        selected item["id"] == entry["id"]
                                        xfill True
                                        padding (10, 8, 10, 8)
                                        background "#332d24"
                                        hover_background "#4a3f2c"
                                        selected_background "#4a3f2c"
                                        text_size 16 text_color "#cdbfa0"

                    frame:
                        xsize 600
                        ysize 420
                        background "#241f18"
                        padding (16, 14, 16, 14)

                        vbox:
                            spacing 12
                            viewport:
                                ysize 330
                                mousewheel True
                                draggable True
                                scrollbars "vertical"
                                vbox:
                                    spacing 12
                                    for state in evidence_chain_states(entry):
                                        text ("· " + state["text"]) size 17 color "#c9bfa8"

                            if entry["id"] == "lp_record":
                                hbox:
                                    spacing 16
                                    xalign 0.5
                                    if renpy.loadable("audio/bgm/bgm_schubert_tod.ogg"):
                                        textbutton "放 A 面 · 死神与少女":
                                            action Function(evidence_chain_play, "audio/bgm/bgm_schubert_tod.ogg")
                                            text_color "#b8924a" text_size 14
                                    if renpy.loadable("audio/bgm/bgm_dvorak_american.flac"):
                                        textbutton "放 B 面 · 美国":
                                            action Function(evidence_chain_play, "audio/bgm/bgm_dvorak_american.flac")
                                            text_color "#b8924a" text_size 14
                                    textbutton "停下":
                                        action Function(evidence_chain_stop)
                                        text_color "#888" text_size 14

            textbutton "合上":
                action [Function(evidence_chain_stop), Hide("evidence_chain_screen")]
                text_color "#8b7355" text_size 14 xalign 0.5
