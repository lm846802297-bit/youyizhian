# ============================================================================
# systems/testimony_reliability.rpy —— 诚实≠可信（玷污状态标签）
# 灵感：侦探杀 + 异病侦探
# 证词可信度四档：诚实可信/诚实但存疑/主动撒谎/包庇隐瞒
# ============================================================================
init offset = -3

# 回看只陈列当前存档已经读到的记录，不给证人贴结论。
define TESTIMONY_REVIEW = (
    ("H21", "保险柜的灰"),
    ("H24", "委托信"),
    ("H26", "两封信"),
)

init python:
    def testimony_review_entries():
        rows = []
        hidden = set(getattr(store, "hidden_clue_positions", None) or {})
        hidden.update(getattr(store, "hidden_clue_ids", ()) or ())
        hidden.difference_update(getattr(store, "clue_order", ()) or ())
        for key, name in TESTIMONY_REVIEW:
            if has(key) and key not in hidden:
                item = store.clue_meta.get(key, {})
                detail = item.get("text")
                if detail:
                    rows.append((item.get("title") or name, detail))
        return rows


screen testimony_reliability_screen():
    modal True
    zorder 250
    key "game_menu" action Hide("testimony_reliability_screen")
    add Solid("#1a1a1a", xysize=(config.screen_width, config.screen_height))

    text "证词回看":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 300 ysize 1
    text "把说法和手里的记录放在一起，可信不可信，由你判断。":
        xalign 0.5 yalign 0.115 size 14 color "#888"
    frame:
        xalign 0.5 yalign 0.40 xsize 800 ysize 360 background "#2a2520" padding (20, 20, 20, 20)
        viewport:
            mousewheel True
            draggable True
            scrollbars "vertical"
            vbox:
                spacing 16
                for name, detail in testimony_review_entries():
                    text name:
                        size 20 color "#cdbfa0"
                    text detail:
                        substitute False
                        size 17 color "#f3e2bc"

    textbutton "关闭":
        action Hide("testimony_reliability_screen") xalign 0.5 yalign 0.94 text_color "#888" text_size 14
