# ============================================================================
# systems/clue_combination.rpy —— 线索组合台
# ----------------------------------------------------------------------------
# 灵感：福尔摩斯罪与罚 / Gorogoa
# 玩家把两个线索拖到一起，组合出新的推理结论
# ============================================================================
init offset = -3


# ============================================================================
# 数据：线索组合配方
# ============================================================================
# CLUE_COMBINATIONS is shared with the notebook. The toolbox lists owned clues only.
# ============================================================================


# ============================================================================
# 状态：组合台界面
# ============================================================================
default combo_selected_a = None
default combo_selected_b = None


# ============================================================================
# Screen：线索组合台
# ============================================================================
screen clue_combination_screen():
    modal True
    zorder 100

    key "K_ESCAPE" action [Function(clear_combo_selection), Hide("clue_combination_screen")]
    add Solid("#1a1a1a")

    # 标题
    text "🧪 线索组合台":
        xalign 0.5
        yalign 0.05
        size 28
        color "#cdbfa0"
        bold True

    # 装饰线
    add "#b8924a" xalign 0.5 yalign 0.09 xsize 300 ysize 1

    # 说明
    text "选择两个线索，看看它们能组合出什么":
        xalign 0.5
        yalign 0.12
        size 16
        color "#888"

    # 已选线索区
    hbox:
        xalign 0.5
        yalign 0.18
        spacing 60

        # 线索A
        frame:
            xsize 200
            ysize 80
            background "#2a2520"

            if combo_selected_a:
                text combo_clue_title(combo_selected_a):
                    xalign 0.5
                    yalign 0.5
                    size 18
                    color "#f3e2bc"
            else:
                text "线索 A":
                    xalign 0.5
                    yalign 0.5
                    size 16
                    color "#666"

        text "+" size 32 color "#8b7355"

        # 线索B
        frame:
            xsize 200
            ysize 80
            background "#2a2520"

            if combo_selected_b:
                text combo_clue_title(combo_selected_b):
                    xalign 0.5
                    yalign 0.5
                    size 18
                    color "#f3e2bc"
            else:
                text "线索 B":
                    xalign 0.5
                    yalign 0.5
                    size 16
                    color "#666"

        text "=" size 32 color "#8b7355"

        # 结果区
        frame:
            xsize 200
            ysize 80
            background "#3a3530"

            text "？？？":
                xalign 0.5
                yalign 0.5
                size 16
                color "#888"

    # 线索列表（玩家已收集的）
    frame:
        xalign 0.5
        yalign 0.50
        xsize 800
        ysize 420
        background "#2a2520"
        padding (20, 20, 20, 20)

        has vbox
        text "📚 已收集的线索（点击选择）":
            xalign 0.5
            size 18
            color "#8b7355"
            bold True

        null height 15

        $ _owned_h = [c for c in clues_by_cat("H") if has(c)]
        if not _owned_h:
            text "（暂无可用于组合的线索）" size 16 color "#aaa" id "combo_empty"
        else:
            viewport:
                xsize 740
                ysize 315
                mousewheel True
                draggable True
                scrollbars "vertical"
                vbox:
                    spacing 4
                    for _cid index _cid in _owned_h:
                        $ _picked = _cid in (combo_selected_a, combo_selected_b)
                        textbutton combo_clue_title(_cid):
                            xfill True
                            text_size 16
                            text_color "#f3e2bc"
                            background Solid("#655136" if _picked else "#3a3530")
                            hover_background Solid("#786347")
                            action Function(select_clue_for_combo, _cid)

    # 底部按钮
    hbox:
        xalign 0.5
        yalign 0.92
        spacing 40

        textbutton "组合":
            action Function(try_combine_clues)
            text_color "#cdbfa0"
            text_size 18

        textbutton "清空":
            action Function(clear_combo_selection)
            text_color "#888"
            text_size 16

        textbutton "离开":
            action [Function(clear_combo_selection), Hide("clue_combination_screen")]
            text_color "#888"
            text_size 16


# ============================================================================
# 函数：选择线索
# ============================================================================
init python:
    def combo_clue_title(cid):
        info = CLUES.get(cid, CLUES_H_NEW.get(cid, {}))
        return store.clue_meta.get(cid, {}).get("title", info.get("title", cid))

    def select_clue_for_combo(clue_id):
        global combo_selected_a, combo_selected_b

        if clue_id not in clues_by_cat("H") or not has(clue_id):
            return
        if combo_selected_a == clue_id:
            combo_selected_a, combo_selected_b = combo_selected_b, None
        elif combo_selected_b == clue_id:
            combo_selected_b = None
        elif combo_selected_a is None:
            combo_selected_a = clue_id
        elif combo_selected_b is None:
            combo_selected_b = clue_id
        else:
            combo_selected_a, combo_selected_b = combo_selected_b, clue_id

    def clear_combo_selection():
        global combo_selected_a, combo_selected_b
        combo_selected_a = None
        combo_selected_b = None

    def try_combine_clues():
        a, b = combo_selected_a, combo_selected_b
        if not a or not b or a == b or not has(a) or not has(b):
            renpy.notify("请先选择两条不同的已收集线索")
            return
        for result, combo in CLUE_COMBINATIONS.items():
            required = combo.get("required", ())
            if len(required) != 2 or {a, b} != set(required):
                continue
            if has(result) or result in getattr(store, "pending_r_keys", ()):
                clear_combo_selection()
                return
            if not can_obtain_r_key(result):
                return
            success, _, _, _ = attempt_combination(a, b)
            if success:
                clear_combo_selection()
                if has(result):
                    renpy.notify(combo["title"])
            return
        renpy.notify("这两条线索似乎没有直接关联。")
