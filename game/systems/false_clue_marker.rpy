# ============================================================================
# systems/false_clue_marker.rpy —— 错误前提污染推理（假线索标记）
# 灵感：The Roottrees are Dead
# 过早把两人连错，后续会冒出一条"看起来合理但其实是被误导"的假证据
# ============================================================================
init offset = -3

# 2026-10-02 换本作真实"被错误前提导出的假结论"
define FALSE_CLUES = [
    {"id": "fake1", "text": "日纱就是这家里的管家（假）", "reason": "垂着额发、没人真看清过脸的那个「日纱」，早就不在了。你把一个死人当成了活着的人。"},
    {"id": "fake2", "text": "密室是用机械手法从外面锁上的（假）", "reason": "你盯着门上的孔想机关。可孔细得穿不过承重的线——那扇门，压根就没锁过。"},
    {"id": "fake3", "text": "凶手藏在这家人或仆人里（假）", "reason": "你顺着木更津的指认找凶手。可覆灰是事后撒的，备用钥匙本在她手里——答案从一开始就不在那间密室里。"},
]

init python:
    def false_clue_review_ready():
        return getattr(store, "layer", 0) >= 6

screen false_clue_marker_screen():
    modal True
    zorder 100
    key "game_menu" action Hide("false_clue_marker_screen")
    add Solid("#1a1a1a")

    text "—— 被推翻的说法 ——":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 350 ysize 1
    text "有些「真相」，是从一个错的前提推出来的。记下来，别再回头信它。":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 假线索列表
    frame:
        xalign 0.5 yalign 0.2 xsize 850 ysize 650 background "#2a2520" padding (25, 25, 25, 25)
        has vbox
        text "被推翻的说法：":
            size 18 color "#cdbfa0" bold True
        null height 20
        vbox spacing 15:
            for clue in (FALSE_CLUES if false_clue_review_ready() else []):
                frame:
                    xfill True background "#3a3530" padding (15, 15, 15, 15)
                    vbox spacing 5:
                        text clue["text"]:
                            size 16 color "#ff8a8a" bold True
                        text clue["reason"]:
                            size 13 color "#aaa"

        null height 20
        text "推理得越漂亮，前提要是错了，就错得越离谱。":
            size 14 color "#b8924a" xalign 0.5

    textbutton "关闭":
        action Hide("false_clue_marker_screen") xalign 0.5 yalign 0.94 text_color "#888" text_size 14
