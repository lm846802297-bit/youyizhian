# ============================================================================
# screens/notebook_timeline_view_b.rpy —— 手帐时间轴页 · 视图 B「底表」组件
#                                                    （P0-2 · 6.0-pre D2/D3）
# ----------------------------------------------------------------------------
# ★ 定位：P0-2 §4.1「时间轴页 · 视图 B 布局」的**纯展示组件**。
#   与视图 A（notebook.rpy 的 notebook_timeline，动线图）并存；A/B 切换的
#   接线排 D4（A3），本文件**不修改 notebook.rpy**。
# ★ 规格源：docs/02_系统设计/P0-2_时间表底表与叠加注记_设计规格_20260929.md
#   §4.1（布局）／§4.2（交互流程）／§4.3（公平性纪律）
# ★ 数据源：data/timeline_events.rpy（`tl_day_events`）
#           data/timeline_annotations.rpy（`tl_revealed_notes`，揭示纪律）
# ★ UI 组件：screens/overlay_annotation_note.rpy（P0-3 §5.1 共用注记框，D3 B2）
# ★ 公平性（P0-2 §4.3 · UX §3.6 零吸引）：
#     · 不主动提示「去看看底表」；不主动高亮任何事件
#     · 页头只显示天号与视图名，**不带任何计数**——避免玩家「数事件」
#       反推 6:6:0（`tl_day_stats` 供内部与调试，不上屏）
#     · 唯一允许的高亮＝已解锁注记（朱红细描边），走揭示纪律
#     · 未解锁注记完全不显示（不是灰显），与 P0-3 §5.2 一致
# ★ 交互（D3 · A2 下半，P0-2 §4.2）：
#     · 已解锁注记的事件行**尾部 ␟ 标记**改为 textbutton
#     · 点击 ␟ → 该行下方展开该条时间锚+文本匹配的所有注记（overlay 组件渲染）
#     · 点击同一 ␟ 再次 → 折叠（`SetScreenVariable` 切换）
#     · 点击其他 ␟ → 切换到那行的注记（不叠加）
#     · 注记**不主动弹出**——只有玩家主动点击 ␟ 才展开（P0-2 §5.4）
# ★ 编码纪律：本文件 LF 无 BOM（与 data/*.rpy 家规一致）。
# ★ 踩坑防护（勿改回）：
#     · 不用 █/░（U+2588/U+2591）——2026-09-15 字形轮实测旧字体缺 ─ 字形
#     · 所有 `background` 用 `Solid(...)`，⛔ 不用裸颜色字符串给 button/textbutton
#     · 朱红细描边用**双层 frame 叠 1px**——⛔ 不用 frame 的 border /
#       border_color：Ren'Py 8.5.3 的 frame 不支持这两个参数（lint 报
#       "'border' is not a keyword argument or valid child of the frame
#       statement"）
#     · ⛔ padding 必须元组（单值 int 在 layout.py:1357 崩，lint 查不出）
#     · 本组件**不设 modal**（被 `use` 调用，modal 只属最外层 screen）
# ★ 消费方（未来）：D4 由 notebook.rpy 时间轴页内部 A/B 切换按钮 `use` 本组件
# ★ 参数：
#     · day（int，默认 1）：显示第几天
#     · initial_expansion（int|None，默认 None）：初始展开的行索引（D3 探针用；
#       6.0 主阶段生产路径不传，走默认 None＝全部折叠，符合 §4.3 公平性）
#
# ⚠️ 滚动容器契约（真机探针实测暴露，2026-09-29 D2/D3）：
#    事件条数多时内容会**超出 host 可视区**（3 条就已被挤出 host frame）——
#    本组件是纯内容流，**不自带滚动**。D4 接 notebook.rpy 时必须由调用方
#    包 `viewport` + `scrollbars "vertical"`（或改 hand-notebook 的既有
#    滚动容器承载），⛔ 不要在本组件内部套滚动（否则 viewport 无法正确
#    测量内容高度）。
# ============================================================================


screen notebook_timeline_view_b(day=None, initial_expansion=None, max_day=None):
    tag notebook_timeline_b

    # ── 取数（纯读取，⛔ 无 store 写入）──────────────────────────────
    # 日期随按键变化，事件与注记必须一起重算。
    $ _limit = notebook_timeline_limit() if max_day is None else max_day
    $ _day = min(_limit, day if day is not None else 1)
    $ _rows = notebook_timeline_revealed_rows(_day)
    $ _notes = tl_revealed_notes("day%d_timeline" % _day, getattr(store, "collected", ()) or ())
    # Match the day-local clock anchor; note text is the extra evidence, not the row title.
    $ _anchor_counts = {t: sum(ev.get("time") == t for ev in tl_day_events(_day)) for t in {n.get("time_anchor") for n in _notes}}
    # 展开状态：None＝全部折叠；int＝展开该行索引。
    # ⛔ 不引用 store（SetScreenVariable 只在本 screen 作用域生效，零污染）。
    default _expansion = (_day, initial_expansion)


    vbox:
        spacing 8

        # ── 页头：只显示天号与视图名（不带计数，见文件头纪律）──────────
        hbox:
            spacing 10
            xalign 0.0
            text cb_label("neutral", "第 %d 天" % _day) size 24 color "#f3e7cf"
            null width 8
            text "·　当日行动参照" size 15 color "#8f7a55"

        null height 6

        # ── 事件列表 ─────────────────────────────────────────────────
        if _rows:
            for _i, _ev in _rows:
                $ _t = _ev.get("time", "")
                $ _txt = _ev.get("text", "")
                $ _loc = _ev.get("location", "")
                $ _tag = _ev.get("layer_tag", "")
                $ _cr = _ev.get("clue_ref")
                $ _chs = "、".join(c for c in (_ev.get("characters") or [])
                                   if isinstance(c, str))
                # 该时刻是否有**已亮起**的注记。⛔ 不灰显、不预留位置——
                # tl_revealed_notes 只返回已亮起的，未亮起的连判断都不做。
                # A duplicate clock anchor is ambiguous; never attach it to both rows.
                $ _row_notes = [n for n in _notes if n.get("time_anchor") == _t and _anchor_counts.get(_t) == 1]
                $ _hit = bool(_row_notes)
                # 双层 frame 叠 1px 描边：外层填充＝描边色 / 行底色，
                # 内层填充＝行底色（亮起时暗红，正常时无描边感）。
                frame:
                    # ⛔ padding 必须是元组——写单值 `padding 1` 会让 Ren'Py
                    #    在 layout.py:1357 的 `self.style._visit_window(...)` 里
                    #    把这个 int 当成 style 对象访问，渲染期崩
                    #    （TypeError: 'int' object is not subscriptable）。
                    padding (1, 1)
                    background (Solid("#8B2635") if _hit else Solid("#1c1410"))
                    frame:
                        padding (10, 6)
                        background (Solid("#2a1518") if _hit else Solid("#1c1410"))
                        vbox:
                            spacing 6
                            hbox:
                                spacing 14
                                xalign 0.0
                                # 时刻列
                                text _t size 17 color ("#e8a3ac" if _hit else "#a5865e")
                                # 内容列
                                vbox:
                                    spacing 2
                                    text _txt size 18 color ("#fff2f4" if _hit else "#f3e7cf")
                                    hbox:
                                        spacing 14
                                        if _loc:
                                            text _loc size 13 color "#8f7a55"
                                        if _tag == "U":
                                            # 现象层可观察的「未解」标记
                                            text "未解" size 13 color "#8f7a55"
                                        if _cr:
                                            text _cr size 12 color "#6b5f4e"
                                # ␟ 标记（P0-2 §4.1 尾部）——D3 改为 textbutton：
                                # 点击切换展开/折叠。SetScreenVariable 的 value 表达
                                # 式在**渲染期**求值，因此切换逻辑靠「每次重绘重建 action」
                                # 实现：当前行已展开 → action 设 None（折叠）；否则设 _i。
                                if _hit:
                                    textbutton "␟" action SetScreenVariable(
                                        "_expansion",
                                        None if _expansion == (_day, _i) else (_day, _i)
                                    ):
                                        text_size 18
                                        text_color "#8B2635"
                                        xalign 1.0
                            # 展开区：仅当该行被选中展开时渲染其所有匹配注记
                            if _hit and _expansion == (_day, _i):
                                null height 4
                                for _n in _row_notes:
                                    use overlay_annotation_note(_n)
                                    null height 4
                null height 3
        else:
            # 空态（6.0-pre 空表骨架期；6.0 主阶段填充后不会出现）。
            # 只画一条中性分隔，不向玩家说出「这里本该有东西」。
            frame:
                padding (10, 14)
                background Solid("#17120c")
                hbox:
                    xalign 0.5
                    yalign 0.5
                    text "　" size 14 color "#3a2f22"
