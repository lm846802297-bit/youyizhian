# ============================================================================
# screens/notebook_timeline_view_c.rpy —— 手帐时间轴页 · 视图 C「全案时序」
#                                        （Part D · 落地设计 v1.2 · 2026-10-09）
# ----------------------------------------------------------------------------
# ★ 定位：与视图 A（动线图）／视图 B（底表）并列的**第三种组织方式**——
#   按「比拟／凶手行动」重组**同一批 DAY_EVENTS 事件**（⛔ 不是第三份数据）。
# ★ 规格源：docs/02_系统设计/推理链逻辑化表达_落地设计_20261219.md
#   §D.2′（挂载 motif/actor）／§D.3（规则）／§D.4（实施要点）
# ★ 数据源：data/timeline_events.rpy 的 DAY_EVENTS（95 条 d1–d8，tl_day_events）
#           ＋ 命案锚点行上挂载的可选字段 motif / actor（2026-10-09 挂 10 处）
# ★ 公平性（沿用视图 B 纪律 · P0-2 §4.3）：
#     · 不主动提示、不主动高亮；页头只显示天号与视图名，**不带任何计数**
#     · 未解锁内容**完全不显示**（不是灰显）
# ★ 🔴 零剧透铁律（本组件最重要的一条）：
#     · `actor`（凶手行动）＝**真相层** —— ⛔ **一周目永不渲染**
#     · 仅当前存档为二周目或以上才亮起，历史最高周目不计。
#     · 一周目连"有这一列"都不暗示（actor 为 None 时整行不出现，也不留占位）
# ★ 编码纪律（沿用视图 B 踩坑防护，勿改回）：
#     · 所有 background 用 Solid(...)，⛔ 不用裸颜色字符串给 button/textbutton
#     · ⛔ padding 必须元组（单值 int 会在 layout.py:1357 渲染期崩）
#     · 朱红描边用**双层 frame 叠 1px**——⛔ frame 不支持 border/border_color
#     · ⛔ 不设 modal（被 `use` 调用；modal 只属最外层 screen）
#     · ⛔ 不自带滚动（纯内容流）——滚动容器由调用方（notebook.rpy）承载
#     · 不用 █/░（旧字体缺字形）
# ★ 参数：
#     · day（int，默认 1）：显示第几天；None → 全部天（全案时序默认跨日浏览）
#     · 过滤：only_motif（仅看有比拟的行）／ only_actor（仅看有凶手行动的行）
# ============================================================================


init python:
    def notebook_timeline_motif_visible():
        # R06 is granted after the story reveals the case-to-book mapping.
        return has("R06")

    def notebook_timeline_c_rows(day, only_motif, only_actor, show_motif, show_actor):
        """Keep the existing case anchors; filter on what this save can see."""
        rows = [ev for _, ev in notebook_timeline_revealed_rows(day)
                if ev.get("motif")]
        if only_motif and show_motif:
            rows = [ev for ev in rows if ev.get("motif")]
        if only_actor and show_actor:
            rows = [ev for ev in rows if ev.get("actor")]
        return rows


screen notebook_timeline_view_c(day=None, only_motif=False, only_actor=False, max_day=None):
    tag notebook_timeline_c

    # 单日/全日切换和读档均以当前存档为准。
    $ _limit = notebook_timeline_limit() if max_day is None else max_day
    $ _day = min(day, _limit) if day is not None else None
    $ _days = [_day] if _day is not None else range(DAY_RANGE[0], _limit + 1)
    $ _show_actor = notebook_timeline_actor_visible()
    $ _show_motif = notebook_timeline_motif_visible()
    $ _rows_by_day = [(d, notebook_timeline_c_rows(d, only_motif, only_actor, _show_motif, _show_actor)) for d in _days]

    vbox:
        spacing 8

        # ── 页头：只显示视图名／天号（不带计数，见文件头纪律）──────────
        hbox:
            spacing 10
            xalign 0.0
            if _day is not None:
                text cb_label("neutral", "第 %d 天" % _day) size 24 color "#f3e7cf"
            else:
                text cb_label("neutral", "全案时序") size 24 color "#f3e7cf"
            null width 8
            text "·　比拟与行动" size 15 color "#8f7a55"

        null height 6

        # ── 逐日渲染 ────────────────────────────────────────────────
        for _d, _anchors in _rows_by_day:
            if _anchors:
                # 天分隔头（多天模式才显示；单天模式已有页头）
                if _day is None:
                    text "── 第 %d 天 ──" % _d size 17 color "#a5865e"
                    null height 4

                for _ev in _anchors:
                    $ _t = _ev.get("time", "")
                    $ _txt = _ev.get("text", "")
                    $ _loc = _ev.get("location", "")
                    $ _motif = (_ev.get("motif") or "") if _show_motif else ""
                    $ _actor = _ev.get("actor")

                    frame:
                        padding (1, 1)
                        background Solid("#1c1410")
                        frame:
                            padding (10, 6)
                            background Solid("#1c1410")
                            vbox:
                                spacing 6
                                hbox:
                                    spacing 14
                                    xalign 0.0
                                    # 时刻列
                                    text _t size 17 color "#a5865e"
                                    # 内容列
                                    vbox:
                                        spacing 2
                                        text _txt size 18 color "#f3e7cf"
                                        hbox:
                                            spacing 14
                                            if _loc:
                                                text _loc size 13 color "#8f7a55"
                                            # 比拟列只在本存档已揭示系统对应后显示。
                                            if _motif:
                                                text "比拟 · %s" % _motif size 13 color "#b8924a"
                                # 凶手行动列（🔴 真相层：仅二周目起渲染）
                                if _show_actor and _actor:
                                    text "凶手 · %s" % _actor size 13 color "#8B2635"
                null height 3

        # 空态：不向玩家说出「这里本该有东西」
        if not any(rows for _, rows in _rows_by_day):
            frame:
                padding (10, 14)
                background Solid("#17120c")
                hbox:
                    xalign 0.5
                    yalign 0.5
                    text "　" size 14 color "#3a2f22"
