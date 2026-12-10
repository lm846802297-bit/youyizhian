# ============================================================================
# screens/notebook_place_view_e.rpy —— 手帐时间轴页 · 视图 E「地点索引」组件
#                                    （#5 两视图 · E-3 · 2026-11-03 A1+B1）
# ----------------------------------------------------------------------------
# ★ 规格（主人裁定 E-3）：**以英文 place 键为主键**。
#   · 主键＝地图或手帐专属地点的英文键（hall / ito_room / hellgate …），数据源＝
#     notebook_place_groups()（notebook.rpy，地图在前、手帐专属场景在后）。
#   · 屏上显示的是 place 的中文名（notebook_place_name(pid)），英文键只作
#     **内部主键与排序依据**，不把英文键字符串渲染给玩家（玩家面无开发者术语）。
#   · ⛔ 只画有已掌握线索的地点；某地点一条已掌握线索都没有 ⇒ 静默跳过，
#     不画空壳、不显示占位（零分母，不说出缺口）。
#   · ⛔ 不带任何计数（页头不写"共 N 地/共 M 条"）。
#   · ⛔ 现象层：线索只列 title（中性），不给归因、不给评价、不揭关联。
# ★ UI 惯例：同 notebook_evidence_view_d.rpy（纯展示、Solid、双层 frame、
#   padding 元组、不设 modal、不带滚动——滚动容器由调用方承载）。
# ★ 编码纪律：LF 无 BOM。
# ============================================================================

screen notebook_place_view_e():
    tag notebook_timeline_e

    # ── 取数（纯读取，⛔ 无 store 写入）──────────────────────────────
    default _groups = notebook_place_groups()

    vbox:
        spacing 8

        # ── 页头：只写视图名，⛔ 不带任何计数 ─────────────────────────
        hbox:
            spacing 10
            xalign 0.0
            text "·　按地点归拢" size 15 color "#8f7a55"

        null height 6

        # ── 地点分组（ESTATE_PLACES 英文键声明序；空组已静默跳过）──────
        if _groups:
            for _pid, _items in _groups:
                $ _pname = notebook_place_name(_pid)
                # 英文键只作主键/排序；屏上给玩家的是中文名。若 pid 无已登记名称（数据漂移），跳过不画，绝不显示英文键兜底。
                if not _pname:
                    continue
                frame:
                    padding (10, 8)
                    background Solid("#17120c")
                    vbox:
                        spacing 4
                        # 地点名（现象层中性；不写房间用途解释、不写"案发"）
                        text _pname size 16 color "#b8924a"
                        for _it in _items:
                            $ _t = _it.get("title", "")
                            if _t:
                                text "・%s" % _t size 15 color "#f3e7cf"
                null height 4
        else:
            # 空态：无可显示内容时不说话（零分母，不暗示还有未掌握地点）。
            frame:
                padding (10, 14)
                background Solid("#17120c")
                hbox:
                    xalign 0.5
                    yalign 0.5
                    text "　" size 14 color "#3a2f22"
