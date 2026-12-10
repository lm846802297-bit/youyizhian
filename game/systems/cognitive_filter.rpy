# 认知滤镜：只重看当前存档实际取得的现场记录，不把周目当作线索。
init offset = -3

define SCENE_HOTSPOTS = {
    "hell_gate": {
        "name": "地狱之门现场",
        "hotspots": (
            {"id": "door", "name": "那扇门", "clue": "H18", "observation": "门扉上部有赤豆大的贯穿小孔。"},
            {"id": "safe", "name": "保险柜", "clue": "H21", "observation": "备用钥匙存放在保险柜里，柜面覆着一层均匀的薄灰。",
             "recheck": "R09", "reflection": "再回头看，那层灰覆得太匀了。"},
            {"id": "head", "name": "伊都的头", "clue": "H02", "observation": "伊都的头在「地狱之门」内。"},
        ),
    },
}

default current_filter_scene = "hell_gate"

init python:
    def cognitive_filter_hotspots(scene_id):
        scene = SCENE_HOTSPOTS.get(scene_id, {})
        return tuple(h for h in scene.get("hotspots", ()) if has(h["clue"]))

    def get_hotspot_description(scene_id, hotspot_id):
        for h in cognitive_filter_hotspots(scene_id):
            if h["id"] == hotspot_id:
                if h.get("recheck") and has(h["recheck"]):
                    return h["observation"] + "\n\n" + h["reflection"]
                return h["observation"]
        return ""


screen cognitive_filter_screen():
    modal True
    zorder 260
    key "game_menu" action Hide("cognitive_filter_screen")
    add Solid("#1a1a1a", xysize=(config.screen_width, config.screen_height))

    $ scene_id = current_filter_scene
    $ scene = SCENE_HOTSPOTS.get(scene_id, {})
    $ scene_name = scene.get("name", "现场回看")
    $ hotspots = cognitive_filter_hotspots(scene_id)
    text "[scene_name]":
        xalign 0.5 yalign 0.08 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.13 xsize 350 ysize 1
    vbox:
        xalign 0.5 yalign 0.42 spacing 16
        for hs in hotspots:
            textbutton hs["name"]:
                action Show("hotspot_detail", scene_id=scene_id, hs_id=hs["id"])
                xsize 500
                padding (16, 10, 16, 10)
                background "#3a3530"
                hover_background "#594e40"
                text_color "#f3e2bc"

    textbutton "离开":
        action Hide("cognitive_filter_screen")
        xalign 0.5 yalign 0.94 text_color "#888" text_size 14


screen hotspot_detail(scene_id, hs_id):
    modal True
    zorder 270
    key "game_menu" action Hide("hotspot_detail")
    add Solid("#000000dd", xysize=(config.screen_width, config.screen_height))
    $ detail = get_hotspot_description(scene_id, hs_id)
    frame:
        xalign 0.5 yalign 0.5
        xsize 700
        background "#1a1a1a"
        padding (30, 30, 30, 30)
        vbox:
            xfill True spacing 28
            if detail:
                text detail:
                    size 18 color "#f3e2bc" line_spacing 4
            textbutton "关闭":
                action Hide("hotspot_detail")
                xalign 0.5 text_color "#888" text_size 14
