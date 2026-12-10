# ============================================================================
# screens/solution_gallery.rpy —— 档案第 5 页签「解答」
#                              （通道 F · 解答证明内联区 · 2026-10-09）
# ----------------------------------------------------------------------------
# ★ 定位：**主菜单「档案」第 5 页签**，与 CG 鉴赏／音乐鉴赏／成就／结局并列。
#   ⛔ 不是 archive_library（那是浅色主题的搜索式线索库，主题/交互/检索域三处冲突）。
# ★ 为什么在这里（挂点决策 · 2026-10-09 主人拍板）：
#     · 主题一致：本套四屏统一 `add Solid("#0a0806")` 深色底，与证明渲染器零冲突
#     · 符合权威：总方案 §4.6.2 明写「复用 ending_gallery 三铁律与既有 hs 面板」
#     · 语义最准：它叫「有翼之暗 · 档案」，且已是回看中心
#     · 零分母同源：该套已有「未达成不出现」纪律（E7 未达成前不列出）
# ★ 数据源：data/solution_proofs.rpy
#     · `solution_proofs_without_card()` → **24 条无卡条目**（L 系 4 ＋ H 系 20）
#       ——这 24 条没有假设卡位，卡面「证」视图够不着，只能在这里看
#     · `solution_proofs_by_kind(kind)` → 三态分区（直接读 kind，与规范 §3.5 同源）
# ★ 门槛（复用，不另设）：`logic_graduation_viewed()`（看过《逻辑学讲义》末页
#   「木更津的挑战」）——与推理链 L2/L3 视图、卡面「证」视图**完全同规**。
# ★ 🔴 零分母铁律：⛔ 不出现「24/67」「已完成 N 条」任何计数比；未达门槛不占位。
# ★ 玩家面纪律 R1：⛔ 不把 L1／H3 等编号露给玩家——展示用 proof 的 `title`。
# ★ 渲染：复用卡面「证」视图的同一套规格（symbols→axioms→derivation→∴conclusion）。
#   ⛔ 不新造第三套渲染。
# ★ 编码纪律：背景一律 Solid(...)；padding 必须元组；⛔ 不自带滚动（外层 viewport）。
# ============================================================================


## ---- 三态分区的展示口径（kind → 玩家面措辞；⛔ 不含编号）----
init python:
    def sg_sections():
        """返回 [(区名, 副题, [proof条目...])]，只含有内容的区（零分母：空区不占位）。

        三态分区直接读 kind（规范 §3.5 的消费侧投影）：
          甲型·已被否证 ← refuted
          乙型·开放未决 ← open ＋ pending
          丙型·不可证伪 ← unfalsifiable ＋ trap ＋ fact ＋ boundary

        🔴 2026-10-09 新增**逐条解锁门槛**（主人裁定「要游戏里玩家得出这个推理才能解锁」）：
          每条 proof 须过 `sg_unlocked(sid)` 才可见（判据见 data/solution_unlock.rpy）。
          ⛔ 未解锁**不占位**（与零分母同规）——所以过滤发生在**收集阶段**，
             而不是渲染阶段；某区若因此空了，整区不出现。
        """
        _no_card = set(solution_proofs_without_card())
        _secs = [
            ("甲型 · 已被否证", "这些读法，已经被文本否掉了。",
             ["refuted"]),
            ("乙型 · 开放未决", "这些读法，文本还没有裁决。",
             ["open", "pending"]),
            ("丙型 · 不可证伪", "这些读法，本就无从检验。",
             ["unfalsifiable", "trap", "fact", "boundary"]),
        ]
        _out = []
        for _name, _sub, _kinds in _secs:
            _items = []
            for _k in _kinds:
                for _sid, _pf in solution_proofs_by_kind(_k):
                    if _sid not in _no_card:
                        continue
                    # 🔴 逐条解锁门槛（⛔ 未解锁不占位）
                    if not sg_unlocked(_sid):
                        continue
                    _items.append((_sid, _pf))
            if _items:
                _out.append((_name, _sub, _items))
        return _out

    def sg_unlocked_count():
        """已解锁条数——⚠️ **仅供探针断言用**，⛔ 绝不上屏（零分母铁律）。"""
        _n = 0
        for _sid in SOLUTION_PROOFS:
            if sg_unlocked(_sid):
                _n += 1
        return _n

    # ========================================================================
    # 🆕 2026-10-09 · 第四区「痕迹」（通道 F 五区的最后一块）
    # ------------------------------------------------------------------------
    # 规格来源：`解答全量引入_总体设计方案_20261009.md` §4.6.2 第五行——
    #   「排除痕迹 | excluded（亲手驳回）／revisited（L4 后翻转）／verified |
    #     hs_results ＋ 伪解答库三态口径 | **只统计已提交**」
    #
    # ⭐ 与「读法」区的区别（两区互补，⛔ 不重复）：
    #   · 读法区＝**解答本身**（67 条 proof，按 status 三态分区）
    #   · 痕迹区＝**玩家自己做过什么**（提交/驳回/翻转的记录）
    #
    # 🔴 宪法边界（设计文档 §四）：
    #   · 零分母——⛔ 不出现「已排除 N 条」「N/M」任何计数比
    #   · 未提交不占位——⛔ 没提交过的卡**不出现在本区**
    #   · ⛔ 不剧透——只显示**卡标题**（玩家已见过的），⛔ 不显示 proof 内容
    #   · ⛔ 无开发者术语（overlay/flag/excluded 等一律转玩家话）
    # ========================================================================
    def sg_trace_groups():
        """返回 [(区名, 副题, [(sid, 卡标题, 追记), ...])]，只含有内容的区。

        三态口径（`systems/hypothesis_system.rpy` 的 `hs_exclusion_state`）：
          · excluded  —— 玩家亲手提交、被现象层驳回
          · revisited —— 更高周目/达层后翻转（L4 之后"回头一看"）
          · verified  —— 提交且被验证（`hs_results == "verified"`）
        ⛔ 「alive」（未提交）**不进本区**（未体验不占位）。
        ⛔ 返回的条目**不含任何计数**——区名与副题里也没有数字。
        """
        _cards = globals().get("SOLUTION_CARDS", {}) or {}
        _res = getattr(store, "hs_results", None) or {}
        _ex = getattr(store, "hs_excluded", None) or {}

        _buckets = {"excluded": [], "revisited": [], "verified": []}
        for _sid in sorted(_cards):
            _st = str(_ex.get(_sid, "alive"))
            _r = str(_res.get(_sid, ""))
            _title = str(_cards[_sid].get("title", ""))
            if _st == "revisited":
                # 追记（若有）——⛔ 只写追问，不写结论
                _note = ""
                try:
                    _note = str(hs_revisited_note(_sid) or "")
                except Exception:
                    _note = ""
                _buckets["revisited"].append((_sid, _title, _note))
            elif _st == "excluded":
                _buckets["excluded"].append((_sid, _title, ""))
            elif _r == "verified":
                _buckets["verified"].append((_sid, _title, ""))

        _secs = [
            ("被你亲手驳倒的", "这些念头，你交出去过，又被证据挡了回来。",
             _buckets["excluded"]),
            ("回头一看不一样的", "走到这里再看，当初那些想法，位置变了。",
             _buckets["revisited"]),
            ("站住了的", "这些，你交出去的时候，它们没有倒。",
             _buckets["verified"]),
        ]
        return [(_n, _s, _it) for _n, _s, _it in _secs if _it]

    def sg_trace_total():
        """痕迹区总条数——⚠️ **仅供探针断言用**，⛔ 绝不上屏（零分母）。"""
        return sum(len(_it) for _n, _s, _it in sg_trace_groups())


## ---- 搜索框样式（🆕 2026-10-09 · P3④ 定案）----
##   ⚠️ `caret_color` ⛔ 不是 input 的合法参数（lint 报错）
##      ⇒ 用 style（与 archive_search_box 同规，但主题为深色）
style sg_search_box is input:
    xsize 520
    ysize 40
    padding (12, 8, 12, 8)
    color "#e8e0d0"
    size 20


## ---- 档案第 5 页签：解答（只读；未达门槛不占位）----
##   ⚠️ 三个**可选**参数（2026-10-09 加，供真机截图探针用）：
##      · initial_mode  初始模式（"readings"／"families"／"search"／"trace"）
##      · initial_fam   初始下钻的族 key（None＝族列表）
##      · initial_query 初始搜索词
##      ⛔ 生产路径不传 ⇒ 行为与加参数前**完全一致**（向后兼容）。
screen solution_gallery(initial_mode="readings", initial_fam=None, initial_query=""):
    tag menu
    modal True

    ## 🆕 2026-10-09（P3④ 定案 · 丰富度优先）：模式切换
    ##   "readings"  = 读法（原有：24 条无卡证明三态分区）
    ##   "families"  = B 系 41 族（族级区）
    ##   "search"    = B 系 428 条搜索
    default _sg_mode = initial_mode
    default _sg_fam = initial_fam    # 当前下钻的族 key
    default _sg_query = initial_query  # 搜索词

    add Solid("#0a0806")

    ## 顶部栏（与 cg_gallery / music_gallery / achievement_gallery / ending_gallery 一致）
    hbox:
        xpos 100
        ypos 20
        xsize 1780
        spacing 12

        textbutton "CG 鉴赏":
            style "gallery_tab"
            selected False
            action ShowMenu("cg_gallery")

        textbutton "音乐鉴赏":
            style "gallery_tab"
            selected False
            action ShowMenu("music_gallery")

        textbutton "成就":
            style "gallery_tab"
            selected False
            action ShowMenu("achievement_gallery")

        textbutton "结局":
            style "gallery_tab"
            selected False
            action ShowMenu("ending_gallery")

        textbutton "解答":
            style "gallery_tab"
            selected True
            action ShowMenu("solution_gallery")

        null xfill True

        text "有翼之暗 · 档案":
            size 18
            color "#8a8075"

        textbutton "× 关闭":
            style "gallery_close"
            action Function(music_back_to_menu)

    ## Esc 返回主菜单（与其余四页签同口径；恢复 bgm_op）
    add renpy.Keymap(K_ESCAPE=Function(music_back_to_menu))

    ## ---- 门槛：未看过「木更津的挑战」→ 只留一句指路（零占位、零分母）----
    if not logic_graduation_viewed():
        text "——":
            size 30
            color "#4a4239"
            xalign 0.5
            ypos 220
        text "（有些读法，翻过《逻辑学讲义》末页才看得见。）":
            size 20
            color "#6a6258"
            xalign 0.5
            ypos 280
    else:
        ## ---- 模式切换栏（读法 / 族级 / 搜索）----
        hbox:
            xpos 100
            ypos 76
            spacing 14

            textbutton "读法":
                text_size 18
                text_color ("#b8924a" if _sg_mode == "readings" else "#6a6258")
                text_hover_color "#f3e2bc"
                action [SetScreenVariable("_sg_mode", "readings"),
                        SetScreenVariable("_sg_fam", None)]

            textbutton "族级":
                text_size 18
                text_color ("#b8924a" if _sg_mode == "families" else "#6a6258")
                text_hover_color "#f3e2bc"
                action [SetScreenVariable("_sg_mode", "families"),
                        SetScreenVariable("_sg_fam", None)]

            textbutton "搜索":
                text_size 18
                text_color ("#b8924a" if _sg_mode == "search" else "#6a6258")
                text_hover_color "#f3e2bc"
                action SetScreenVariable("_sg_mode", "search")

            ## 🆕 2026-10-09 · 第四区「痕迹」（通道 F 五区的最后一块）
            ##   规格＝总方案 §4.6.2 第五行；⛔ 零分母、⛔ 未提交不占位
            textbutton "痕迹":
                text_size 18
                text_color ("#b8924a" if _sg_mode == "trace" else "#6a6258")
                text_hover_color "#f3e2bc"
                action SetScreenVariable("_sg_mode", "trace")

        ## ============================================================
        ## 模式 A：读法（原有——24 条无卡证明，三态分区）
        ## ============================================================
        if _sg_mode == "readings":
            $ _sg_secs = sg_sections()
            if not _sg_secs:
                ## 无可展示（理论上不会发生：24 条无卡条目恒在）
                text "——":
                    size 30
                    color "#4a4239"
                    xalign 0.5
                    ypos 220
            else:
                viewport:
                    xpos 100
                    ypos 116
                    xsize 1720
                    ysize 774
                    scrollbars "vertical"
                    mousewheel True

                    vbox:
                        spacing 22

                        text "被写下的读法":
                            size 22
                            color "#b8924a"

                        for _sname, _ssub, _sitems in _sg_secs:
                            vbox:
                                spacing 10

                                text _sname:
                                    size 20
                                    color "#b8924a"
                                text _ssub:
                                    size 15
                                    color "#6a6258"

                                ## 该区条目：一行一条，点开看证明
                                for _sid, _pf in _sitems:
                                    $ _stitle = _pf.get("title", _sid)
                                    textbutton "·　{}".format(_stitle):
                                        text_size 22
                                        text_color "#d8cbb8"
                                        text_hover_color "#f3e2bc"
                                        xalign 0.0
                                        action ShowMenu("solution_proof_view", sid=_sid)

        ## ============================================================
        ## 模式 D：痕迹（🆕 2026-10-09 · 通道 F 五区的最后一块）
        ##   规格＝总方案 §4.6.2 第五行「排除痕迹区」
        ##   数据＝hs_results ＋ hs_excluded（三态口径）
        ##   ⛔ 零分母（区名/副题/条目均无计数）
        ##   ⛔ 未提交不占位（没提交过的卡不出现）
        ##   ⛔ 只显示卡标题（玩家已见过），⛔ 不显示 proof 内容
        ## ============================================================
        elif _sg_mode == "trace":
            $ _sg_traces = sg_trace_groups()
            viewport:
                xpos 100
                ypos 116
                xsize 1720
                ysize 774
                scrollbars "vertical"
                mousewheel True

                vbox:
                    spacing 22

                    text "你在这里留下的痕迹":
                        size 22
                        color "#b8924a"
                    text "（这些不是答案——是你交出去、又自己收回去的。）":
                        size 15
                        color "#6a6258"

                    if not _sg_traces:
                        ## ⛔ 零分母：未提交时**不占位**，只留一句指路
                        text "（还没有。等你把某个念头交出去，它就会出现在这里。）":
                            size 16
                            color "#8a8075"
                    else:
                        for _tname, _tsub, _titems in _sg_traces:
                            vbox:
                                spacing 10

                                text _tname:
                                    size 20
                                    color "#b8924a"
                                text _tsub:
                                    size 15
                                    color "#6a6258"

                                for _tsid, _ttitle, _tnote in _titems:
                                    vbox:
                                        spacing 2
                                        text "·　{}".format(_ttitle):
                                            size 22
                                            color "#d8cbb8"
                                        if _tnote:
                                            ## ⛔ 追记只写追问、不写结论（C.3b）
                                            text "　　{}".format(_tnote):
                                                size 15
                                                color "#8a8075"

        ## ============================================================
        ## 模式 B：族级（B 系 41 族 · 可下钻）
        ##   🆕 2026-10-09（P3④ 定案）：红线 #8 的三条理由全针对「A 文档」，
        ##      ⛔ 不约束游戏 ⇒ 逐条做（428 条）。
        ##   ⛔ 零分母：⛔ 不显示「428 条中的 N 条」「已触达 X/Y」
        ## ============================================================
        elif _sg_mode == "families":
            if _sg_fam is None:
                ## ---- 族列表 ----
                viewport:
                    xpos 100
                    ypos 116
                    xsize 1720
                    ysize 774
                    scrollbars "vertical"
                    mousewheel True

                    vbox:
                        spacing 14

                        text "这本书里，还被人想过这些":
                            size 22
                            color "#b8924a"
                        text "（外部推演留下的说法——它们不是这座宅子的答案。）":
                            size 15
                            color "#6a6258"

                        for _fk, _unit, _code, _fname, _fcnt in b_family_list():
                            textbutton "·　{}　{}".format(_unit, _fname):
                                text_size 22
                                text_color "#d8cbb8"
                                text_hover_color "#f3e2bc"
                                xalign 0.0
                                action SetScreenVariable("_sg_fam", _fk)
            else:
                ## ---- 族下钻：该族全部条目 ----
                $ _fam_items = b_items_of_family(_sg_fam)
                viewport:
                    xpos 100
                    ypos 116
                    xsize 1720
                    ysize 774
                    scrollbars "vertical"
                    mousewheel True

                    vbox:
                        spacing 12

                        textbutton "← 回到族列表":
                            text_size 18
                            text_color "#8a8075"
                            text_hover_color "#b8924a"
                            action SetScreenVariable("_sg_fam", None)

                        for _it in _fam_items:
                            vbox:
                                spacing 2
                                text "·　{}".format(_it["name"]):
                                    size 20
                                    color "#d8cbb8"
                                text "　　{}".format(_it["id"]):
                                    size 13
                                    color "#5a5048"

        ## ============================================================
        ## 模式 C：搜索（B 系 428 条）
        ##   🆕 2026-10-09（P3④ 定案）：428 条远超一屏，搜索是**必要配套**。
        ##   ⛔ 不挂 archive_library（主题/交互/检索域三冲突，已裁定）
        ##      ⇒ 在 solution_gallery 内自建搜索（深色主题一致）。
        ##   ⛔ 零分母：⛔ 不显示「命中 N 条」
        ## ============================================================
        else:
            $ _sg_hits = b_search_items(_sg_query)
            vbox:
                xpos 100
                ypos 116
                xsize 1720
                spacing 14

                text "查一查，有没有人这样想过":
                    size 22
                    color "#b8924a"

                hbox:
                    spacing 12
                    ## ⚠ 2026-10-09：`caret_color` ⛔ 不是 input 的合法参数（lint 报错）
                    ##   ⇒ 改用 style（与 archive_search_box 同规）
                    input:
                        value ScreenVariableInputValue("_sg_query")
                        length 24
                        style "sg_search_box"
                    textbutton "清空":
                        text_size 16
                        text_color "#8a8075"
                        action SetScreenVariable("_sg_query", "")

                if not _sg_query.strip():
                    text "（写点什么——一个人的名字，或者一件事。）":
                        size 18
                        color "#5a5048"
                elif not _sg_hits:
                    text "（没有人这样想过。）":
                        size 18
                        color "#5a5048"
                else:
                    viewport:
                        xsize 1720
                        ysize 600
                        scrollbars "vertical"
                        mousewheel True

                        vbox:
                            spacing 12
                            for _it in _sg_hits:
                                vbox:
                                    spacing 2
                                    text "·　{}".format(_it["name"]):
                                        size 20
                                        color "#d8cbb8"
                                    text "　　{}　{}".format(_it["fam_label"], _it["id"]):
                                        size 13
                                        color "#5a5048"


## ---- 单条证明的展开视图（只读；复用卡面「证」的渲染规格）----
screen solution_proof_view(sid=""):
    tag menu
    modal True
    zorder 50

    $ _pf = solution_proof(sid)
    $ _ptitle = _pf.get("title", sid)

    add Solid("#050403")

    ## 🔴 布局纪律（2026-10-09 真机截图实测后定稿，勿改回）：
    ##   初版把 viewport 放进「xpos/ypos 定位的 vbox」里 → **viewport 被压缩**，
    ##   推导/结论渲染不出来（lint 无报错，只有真机截图能发现）。
    ##   改为**绝对定位**：标题 text 与 viewport 各自独立定位，不互相挤压。
    text _ptitle:
        xpos 140
        ypos 40
        size 28
        color "#b8924a"

    if not _pf:
        text "（这一条没有留下证明。）":
            xpos 140
            ypos 110
            size 20
            color "#6a6258"
    else:
        ## 🔴 viewport 高度 860：实测（真机截图）需容纳「符号＋公理＋推导＋∴结论」——
        ##   700 时 L1 的结论行刚好被压到滚动区下方（内容仍在，但需手动滚动）。
        ##   860 可让常见证明（≤12 行）一屏见底；更长的证明仍可滚动。
        viewport:
            xpos 140
            ypos 95
            xsize 1620
            ysize 860
            scrollbars "vertical"
            mousewheel True

            vbox:
                spacing 6

                ## 🆕 2026-10-09（主人要求）：**先自然语言、后逻辑符号**——
                ##   「这个证明过程不要只有逻辑学的证明，自然语言的推理过程也要有，
                ##     不然玩家看不懂」。
                ##   数据源＝proof 的 `steps` 字段（来自总集 §17）。
                ##   ⛔ 无 steps 的条目不显示该段（零占位）。
                if _pf.get("steps"):
                    text "【推理过程】":
                        size 18
                        color "#b8924a"
                    for _s in _pf.get("steps", []):
                        text solution_proof_player_step(_s):
                            size 16
                            color "#d8cbb8"
                            line_leading 26
                    null height 10
                    text "—— 以下是同一推理的形式化表达 ——":
                        size 14
                        color "#6a6258"
                    null height 10

                text "【命题符号】":
                    size 18
                    color "#b8924a"
                for _k, _v in _pf.get("symbols", {}).items():
                    text "{} = {}".format(_k, solution_proof_player_text(_v)):
                        size 16
                        color "#c8c0b0"
                        line_leading 24

                text "【公理】":
                    size 18
                    color "#b8924a"
                for _a in _pf.get("axioms", []):
                    text solution_proof_player_text(_a):
                        size 16
                        color "#c8c0b0"
                        line_leading 24

                text "【推导】":
                    size 18
                    color "#b8924a"
                for _d in _pf.get("derivation", []):
                    text solution_proof_player_text(_d):
                        size 16
                        color "#e8e0d0"
                        line_leading 24

                ## 真值表（有则渲染，与推理链 L3 同规格）
                if _pf.get("truth_table"):
                    text "【真值表】":
                        size 18
                        color "#b8924a"
                    for _r in _pf.get("truth_rows", []):
                        hbox:
                            spacing 10
                            for _cell in _r.get("cells", []):
                                text str(_cell):
                                    size 15
                                    color "#c8c0b0"
                            $ _mk = _r.get("mark", "")
                            text _mk:
                                size 15
                                color ("#00ff00" if _mk.startswith("✅") else "#ff5555")

                null height 6
                ## ⚠ 结论行过**玩家面术语清洗**（2026-10-09 真机截图发现 23 条含
                ##   §3.5.4／is_step／classified(...) 等开发者术语 → 违反四不红线）。
                ##   数据不改（保留规范锚点），只在渲染层清洗。
                text "∴ {}".format(solution_proof_player_conclusion(_pf)):
                    size 18
                    color "#ffd700"
                    line_leading 26

    textbutton "（合上档案）":
        xpos 140
        ypos 975
        text_size 20
        text_color "#8a8075"
        action ShowMenu("solution_gallery")

    add renpy.Keymap(K_ESCAPE=ShowMenu("solution_gallery"))
