# ============================================================================
# systems/notebook_3d.rpy —— 3D 翻页手账（第五人格书籍风格）
# ----------------------------------------------------------------------------
# 2026-09-18 创建：基于 outputs/journal/index.html 原型实装 Ren'Py ATL 3D 翻页。
# 数据源：复用 notebook.rpy 的 clue_order / clue_meta / LAYER_NAMES 等数据池。
# 视觉：第五人格书籍质感（暗调、厚重、哥特、真实翻页动效）。
# 交互：线性翻页书（左右翻页按钮），不采用页签结构。
# 音效：sfx_book_flip.ogg（翻页音效）。
# 2026-09-18 视觉强化（Week 1 Day 1-2）：配色提亮、纸纹叠加、金属扣件、丝带书签、仿古页码。
# 2026-09-18 旧账内容搬迁（主人拍板「旧手账所有内容搬入新账」）：
#   · 新增书页：线索分析（书页内嵌·条件页）/ 我的推理（条件页）/ 追记（数据源修复·条件页）/
#     人物图鉴相册（每人一页·条件页）/ 档案（常驻）——全部插在第 8 页之后，0-8 页序不变
#   · 线索三页增强：改传 cat 渲染层走 clue_rows_by_cat（「已抹」占位）＋页内详情视图
#     （墨痕/追记/◆核实标/H 空态指引）；详情交互函数复用 notebook.rpy 共享库
#   · 书签页码动态解析 _journal_bookmarks()（修复「人物」「关联」两处固定索引错位 bug；
#     条件页缺席时书签自动隐藏）
#   · 修复追记页死数据源（store.追记条目 全库无写入方 → visible_annotations 聚合）
# ============================================================================

## ===========================================================================
## 配色常量（对齐 手账系统改进方案_20260918.md §4.1.1）
## ===========================================================================
define jbg_color = "#0d0a08"      # 背景（近黑，暖底——对齐 HTML 原型封面）
define jframe_color = "#7a6330"   # 书脊/金属描边金（压暗一阶，更内敛）
define jpage_l = "#2c2619"        # 左页底板（羊皮纸暗底，提亮一阶——纸面与背景拉开）
define jpage_r = "#292317"        # 右页底板（略深，模拟光影差）
define jtext_main = "#d4c5a9"     # 正文（羊皮纸米白）
define jtext_sub = "#9d8b6f"      # 次要/注释
define jtext_hi = "#f3e2bc"       # 高亮/标题
define jtext_dim = "#5f564a"      # 隐藏线索「（已抹）」
define jgold = "#b8924a"          # 金色点缀

## ===========================================================================
## 追记页「非线索条目」注册表（2026-10-11 新增 · 修 bug② · 静默失效）
## ---------------------------------------------------------------------------
## 追记页的默认数据源是「逐条线索聚合 visible_annotations」，即 runtime_annotations
## 的键一律被当作线索 cid。但终局写入的「我的走法」（key = "style_profile"）属于
## **玩家自身**而非某条线索 ⇒ 原实现根本收不到它（写了也读不到）。
## 本表登记「内部 id → 玩家可见标题」；⛔ 内部 id（开发者词）绝不上屏；
## ⛔ 未登记的非线索键静默忽略（零吸引：玩家不知道它存在）。
## ⛔ 这些条目没有对应线索详情页 ⇒ 追记页只读、不跳转（点了会是死交互）。
## ===========================================================================
define JOURNAL_NOTE_TITLES = {
    "style_profile": "我的走法",
}

## ===========================================================================
## 入口 label
## ===========================================================================
label open_journal_3d:
    # 打开 3D 翻页手账（自由模式，玩家随意翻看）
    #
    # ⛔ 2026-09-18 修复：不再作为主菜单按钮的 action 目标（原 Jump 会中断
    #   主菜单交互上下文 → 手帐关闭后直落 start）。主菜单走 show_screen(
    #   _standalone=True) overlay。本 label 保留供剧情 call 使用。
    # ⛔ 2026-09-18 探针加固：原 docstring（三引号字符串）在 label 顶部是
    #   say 语句——Ren'Py 无 label docstring 语法，实机确认会以旁白念出
    #   开发注释并拦住流程（真机截图取证）。全部改 # 注释。
    # 🔴 2026-09-20 对齐 HTML 原型：自由模式打开 → 封面闭合态（点击翻开）
    $ store.journal_closed = True
    call screen notebook_3d_screen
    return


label journal_forced(page=0, hint="", page_title=None):
    # 剧情强制开手账（Week 3 主线联动）：定位到指定页并停留，ESC 关闭返回。
    #
    # 参数：
    #   page  目标页码（⛔ 2026-09-18 旧账搬迁后契约：0-8 固定——0 封面 / 2 概要 /
    #         3 人物 / 5 动线 / 7 线索 / 8 推理；第 8 页之后因条件页（线索分析/
    #         我的推理/追记/图鉴相册）会随进度漂移，剧本直达请只用 0-8；
    #         新账书签走 title 动态解析不受漂移影响）
    #   hint  剧情提示语（如「他翻开手账，重新检视白天的证言。」）；空串不显示。
    #         ⛔ 只写剧情层引导，不写系统腔/计数/进度。
    # 用法：call journal_forced(7, "「……让我再看看，白天我记下了什么。」")
    #
    # 🎬 2026-09-18 翻页动作演出：翻开音效 → 呼吸停顿 → 打开手账；关闭时合上音效。
    # ⛔ 同上：原 docstring 会以 say 念出（真机取证），改 # 注释。
    # 翻开动作：书页翻动声起 → 短暂停顿（让音效先落地）→ 手账登场
    play sound "audio/sfx/sfx_book_flip.ogg"
    pause 0.35
    $ store.journal_current = _journal_page_index(page_title, page)
    $ store.journal_forced_hint = hint
    # 🔴 2026-09-20 剧情直达跳过封面闭合态（推理节奏不打断，直接展开到指定页）
    $ store.journal_closed = False
    call screen notebook_3d_screen
    # 合上动作：关闭手账时书页再响一声（翻页仪式收束）
    play sound "audio/sfx/sfx_book_flip.ogg"
    $ store.journal_forced_hint = ""
    return


# 🔴 2026-10-02：剧情强制开手账，并精确定位/高亮到某条具体线索
#   与 journal_forced 的区别：后者只能翻到第几大类页（0-8），
#   本函数直接定位到 R/H/U 某一张卡（cid 如 "R08"）——
#   ① 翻到对应页（R 系列固定第 8 页）
#   ② 自动选中该条（journal_sel_clue = cid），手账打开即显示详情视图，
#      玩家不用在列表里自己翻找。
#
# 参数：
#   cid   线索 ID（如 "R08"）
#   hint  剧情提示语；空串不显示。
#
# 用法：call journal_forced_clue("R08", "")
label journal_forced_clue(cid, hint=""):
    play sound "audio/sfx/sfx_book_flip.ogg"
    pause 0.35
    $ store.journal_current = 8                # R 系列固定在第 8 页（推理钥匙）
    $ store.journal_forced_hint = hint
    $ store.journal_sel_clue = cid             # 直接选中该条 → 打开即显示详情视图
    $ store.journal_closed = False
    call screen notebook_3d_screen
    play sound "audio/sfx/sfx_book_flip.ogg"
    $ store.journal_forced_hint = ""
    $ store.journal_sel_clue = None            # 合上手账时清掉选中状态，下次打开不残留
    return

init python:
    def _journal_graph_data():
        """手账线索关联页数据：H 类可见线索体育场跑道排布 + 关系连线（防重叠版）。

        复用 get_visible_relations 取数（含 CLUE_RELATIONS 边表）。
        ⛔ 2026-09-19 防重叠改造 v2（主人拍板「做」；压测实锤）：14 卡单画布
          物理放不下无重叠环形（卡总面积超画布 41%，端帽半圆吃横 Space、中心
          区不可用，n9 实测卡被推出画布）——改「≤8 卡体育场跑道（含端帽扣减
          修正）／≥9 卡 4 列网格」混合排布＋动态缩放（n≤6 原大／7–8×0.88／
          9+×0.75），任意节点数卡不交叠不出画布；画布 480×240→480×300。
        返回 {"nodes": [{cid,title,text,day,x,y}], "edges": [...], "scale": s}
        ⛔ 坐标一律 int（浮点位置＝比例，飞出画布不报错，MEMORY §三17）。零写入。
        """
        # Key by the exact visible rows, not by page or selection. This also
        # invalidates after rollback, hiding clues or editing an existing clue.
        rows = tuple((r["cid"], r["title"], r["text"], tuple(r.get("relations", []) or []),
                      CLUE_DAYS.get(r["cid"], -1)) for r in get_visible_relations())
        return _journal_graph_layout(rows)

    from functools import lru_cache as _journal_lru_cache

    @_journal_lru_cache(maxsize=1)
    def _journal_graph_layout(rows):
        """Lay out a visible, immutable snapshot. Screen consumers only read the result."""
        import math
        rels = [{"cid": cid, "title": title, "text": text, "relations": relations, "day": day}
                for cid, title, text, relations, day in rows]
        # 只保留有关系边的节点（无连线的孤立线索不上图，可读性优先）；
        # 上限 14 个（页面空间），多取时以有关系边者优先。
        with_edges = [r for r in rels if r.get("relations")]
        without_edges = [r for r in rels if not r.get("relations")]
        rels = (with_edges + without_edges)[:14]
        n = len(rels)
        if n == 0:
            return {"nodes": [], "edges": [], "scale": 1.0}
        # 动态缩放（v2 修正：14 卡在 480×300 画布上跑道周长物理不足——
        #   端帽半圆吃掉横 Space、中心区环形用不上，压测 n9 实测卡被推出
        #   画布；改「≤8 跑道／≥9 网格」混合排布）
        CW, CH = 480, 300                       # 画布（240→300）
        nodes = []
        if n <= 8:
            # ——体育场跑道（圆角矩形中心线，两端半圆）——
            # Seven cards meet on the lower curves; use a slightly smaller scale there.
            _sc = 1.0 if n <= 6 else (0.80 if n == 7 else 0.88)
            cw, ch = 132 * _sc, 88 * _sc        # 卡片尺寸（节点位＝卡中心）
            R = (CH - ch) / 2.0 - 2.0           # 端帽半径
            # ⛔ v1 bug 修正：中心线横界必须再减 R（端帽最外点＝x1+R，
            #   原式未扣致左右弧卡出画布）
            x0 = cw / 2.0 + 2.0 + R
            x1 = CW - cw / 2.0 - 2.0 - R
            y0, y1 = ch / 2.0 + 2.0, CH - ch / 2.0 - 2.0
            S = x1 - x0                         # 直线段长（上下各一）
            L = 2.0 * S + 2.0 * math.pi * R     # 跑道周长
            for i, r in enumerate(rels):
                _t = (S / 2.0 + L * i / float(n)) % L
                if _t < S:                       # 顶直线：左→右
                    _x, _y = x0 + _t, y0
                elif _t < S + math.pi * R:       # 右半圆弧：上→下
                    _phi = (_t - S) / R
                    _x, _y = x1 + R * math.sin(_phi), y0 + R - R * math.cos(_phi)
                elif _t < 2 * S + math.pi * R:   # 底直线：右→左
                    _x, _y = x1 - (_t - S - math.pi * R), y1
                else:                            # 左半圆弧：下→上
                    _phi = (_t - 2 * S - math.pi * R) / R
                    _x, _y = x0 - R * math.sin(_phi), y0 + R + R * math.cos(_phi)
                nodes.append({
                    "cid": r["cid"], "title": r["title"], "text": r["text"],
                    "relations": list(r.get("relations", []) or []),
                    "day": r["day"],
                    "x": int(round(_x)), "y": int(round(_y)),
                })
        else:
            # ——网格（9–14 卡）：4 列 × ≤4 行（n=9 走 3×3），格心落位——
            import math as _m
            _sc = 0.75
            _cols = 3 if n <= 9 else 4
            _rows = (n + _cols - 1) // _cols
            for i, r in enumerate(rels):
                _ci, _ri = i % _cols, i // _cols
                _x = (_ci + 0.5) * CW / float(_cols)
                _y = (_ri + 0.5) * CH / float(_rows)
                nodes.append({
                    "cid": r["cid"], "title": r["title"], "text": r["text"],
                    "relations": list(r.get("relations", []) or []),
                    "day": r["day"],
                    "x": int(round(_x)), "y": int(round(_y)),
                })
        pos = {nd["cid"]: (nd["x"], nd["y"]) for nd in nodes}
        edges = []
        seen = set()
        for nd in nodes:
            for b in nd.get("relations", []) or []:
                if b not in pos:
                    continue
                key = (nd["cid"], b) if nd["cid"] <= b else (b, nd["cid"])
                if key in seen:
                    continue
                seen.add(key)
                pa, pb = pos[nd["cid"]], pos[b]
                edges.append((
                    nd["cid"], b,
                    (pa[0] + pb[0]) // 2, (pa[1] + pb[1]) // 2,
                    int(round(math.hypot(pb[0] - pa[0], pb[1] - pa[1]))),
                    math.degrees(math.atan2(pb[1] - pa[1], pb[0] - pa[0])),
                ))
        return {"nodes": nodes, "edges": edges, "scale": _sc}

    def get_journal_pages():
        """
        构造翻页书数据（对应 HTML 原型的 FACES 数组）。

        返回：[{
            "side": "back" | "front",
            "type": "cover" | "content" | "endpaper",
            "title": "...",
            "content": [...],  # 渲染用数据，格式取决于 type
        }]

        ── 2026-09-18 旧账内容搬迁（主人拍板「旧手账所有内容搬入新账」）──
        新增书页（插在第 8 页「推理钥匙」之后，0-8 页序不变 →
        剧本 5 处 call journal_forced(7·8) 零改动）：
          · 线索分析（条件页：can_analyze()）——碎片组合系统书页内嵌；
            交互函数 analysis_toggle_selection / analysis_confirm_combination
            仍留在 notebook.rpy（共享库，旧账回退不受影响）
          · 我的推理（条件页：attempt_log 非空）——推理痕迹页；
            零吸引纪律：无痕迹时整页不存在（书签同步隐藏）
          · 追记（条件页：任一线索有追记）——⚠ 数据源修复：原读
            store.追记条目 全库无写入方（死数据源恒空），改按已收集线索
            聚合 visible_annotations（CLUE_ANNOTATIONS + runtime_annotations，
            按 max_layer_ever 过滤，真相圣经 C.3b）
          · 人物图鉴相册（条件页：已登场角色非空）——相册式每人一页
            （主人 2026-09-18 拍板）；未登场角色不出现（零吸引不变）
          · 档案（常驻）——心理倾向 + 作者笔记（旧账 profile 页签搬迁）
        线索三页（案件线索/推理钥匙/未解之物）content 改传 cat 字段，
        渲染层走 clue_rows_by_cat（含「（已抹）」占位）＋页内详情视图
        （墨痕/追记/◆核实标）。
        ⛔ 条件页会使第 8 页之后的页码漂移——journal_forced 剧本直达只用 0-8；
        书签页码由 _journal_bookmarks() 按 title 动态解析，不受漂移影响。
        """
        pages = []
        
        # 🔴 2026-10-03 优化：页面缓存机制
        # 缓存键依赖：线索顺序、收集状态、层级、尝试记录、已解锁图解、最大层级等
        _met_chars = tuple(sorted_met_chars())
        # Snapshot gates and mutable clue metadata separately from navigation.
        _has_attribution = bool(attribution_dlc_visible_edges()) if "attribution_dlc_visible_edges" in globals() else False
        _has_hypotheses = bool(hs_has_any())
        _clue_meta = getattr(store, "clue_meta", {}) or {}
        _cache_key = (
            _met_chars,
            # DLC pages depend on playthrough and completions even without a new clue.
            int(getattr(store, "week_count", 1)),
            bool(getattr(store, "completed_memory_scenarios", None)),
            bool(getattr(store, "completed_retrials", None)),
            bool(getattr(store, "completed_reasoning_chains", None)),
            getattr(persistent, "week_ever_reached", 1),
            tuple((cid, _clue_meta.get(cid, {}).get("category"), _clue_meta.get(cid, {}).get("title"))
                  for cid in (getattr(store, "clue_order", []) or [])),
            _has_attribution,
            tuple(getattr(store, "collected", []) or []),
            current_layer(),
            _has_hypotheses,
            int(reached_layer() if callable(getattr(store, "reached_layer", None)) else getattr(store, "reached_layer", 0)),
            tuple(getattr(store, "attempt_log", []) or []),
            tuple(sorted(getattr(store, "diagram_unlocked", []) or [])),
            getattr(persistent, "max_layer_ever", 0),
            # List filters are applied at render time; they cannot change the catalogue.
            # 🔴 2026-10-11 修 bug②：追记页聚合 runtime_annotations（含非线索条目），
            #   而原缓存键不含它 ⇒ 追记写入后若页面缓存已建，新条目不会显形。
            # Snapshot note contents as well as counts (same-size replacements can differ).
            tuple(sorted((_k, tuple(tuple(tuple(_part) if isinstance(_part, list) else _part
                                          for _part in _entry) for _entry in (_v or [])))
                         for _k, _v in (getattr(store, "runtime_annotations", {}) or {}).items())),
            # 🔴 2026-10-11 P6 接通：词条页数据源（store.keyword_bank）。
            #   不并入则「提取关键词」写入后旧缓存不刷新 ⇒ 词条页不显形。
            tuple(getattr(store, "keyword_bank", []) or []),
            # These per-save inputs can change without a new clue or layer.
            tuple(bool(((getattr(store, "timeline_marks", None) or {}).get(day) or {}).get(slot))
                  for day in range(1, 8) for slot in (0, 1)),
            tuple(sorted(getattr(store, "hidden_contradictions_caught", None) or [])),
        )
        if store._journal_pages_cache is not None and store._journal_pages_cache_key == _cache_key:
            return store._journal_pages_cache
        
        pages = []
        
        # 封面（back，纯视觉）
        pages.append({
            "side": "back",
            "type": "cover",
            "title": "有翼之暗",
            "subtitle": "调查手账",
        })
        
        # 题记（front）
        pages.append({
            "side": "front",
            "type": "content",
            "title": "题记",
            "kicker": "",
            "content": [
                {"type": "quote", "text": "每个人心中都有一座墓碑，\n刻着所爱之人的名字。"},
            ],
        })
        
        # 案件概要（back）
        pages.append({
            "side": "back",
            "type": "content",
            "title": "案件概要",
            "kicker": "卷一 · 卷宗",
            "content": (
                [{"type": "lead", "text": "苍鸦城的调查记录。"}]
                + ([{"type": "para", "text": "伊都的无头尸体在她的房间被发现。"}] if has("H01") else [])
                + ([{"type": "para", "text": "有马的头挂在门厅衣帽架上，躯体在地狱之门内。"}] if has("H03") else [])
                + ([{"type": "para", "text": "有马的左手攥着钥匙。"}] if has("H20") else [])
            ),
        })
        
        # 侦探与警方（front）
        # ⛔ 2026-09-19 体检修复 A5（复验轮新发现）：原硬编码「木更津慎一」与
        #   角色名唯一事实源 characters.rpy「木更津悠也」冲突（慎一系建账残留，
        #   全库仅此一例）——两人均改走 char_full_name() 同源取数。
        inv_data = [
            {"name": char_full_name("kozuki"), "role": "推理小说家", "note": "随行"},
            {"name": char_full_name("kisarazu"), "role": "侦探", "note": "受委托调查"},
        ]
        pages.append({
            "side": "front",
            "type": "content",
            "title": "侦探与警方",
            "kicker": "卷一 · 名录",
            "content": [{"type": "roster", "items": inv_data}],
        })
        
        # 今镜家（back）
        # 从 CHARACTER_FULLNAMES 取真实角色全名（char_full_name 防御回退同款）
        # ⛔ 2026-09-19 体检修复 A2：原 char_ids=["arima","itsuki","kaoruko",
        #   "twins","servant"] 为建账时占位假名，除 arima 外全查无此人（真机截图
        #   实证 4/5 显示英文代号）。换为 catalog 真实 code：
        #   arima 今镜有马（当主·死者）/ unebi 今镜畝傍（现任会长）/
        #   shiizuki 今镜椎月（今镜家子）/ kanae_marie 双胞胎复合卡 /
        #   hiasa 久保日纱（家佣，对应原 "servant" 语义位）。
        #   ⚠ 阵容映射含叙事判断（itsuki/kaoruko 无对应角色，取今镜家核心成员
        #   顶上），主人不认可即回退 bak_20260919_journalaudit。
        char_ids = ["arima", "unebi", "shiizuki", "kanae_marie", "hiasa"]
        fam_data = []
        for cid in char_ids:
            if cid in _met_chars:
                fullname = char_full_name(cid)
                fam_data.append({"name": fullname, "id": cid})
        pages.append({
            "side": "back",
            "type": "content",
            "title": "今镜家",
            "kicker": "卷一 · 名录",
            "content": [{"type": "roster", "items": fam_data}],
        })
        
        # 各日动线（front · Week 2 可视化时间轴）
        page_days = []
        for day in range(1, 8):
            marks = getattr(store, "timeline_marks", None) or {}
            d = marks.get(day, {}) or {}
            page_days.append({
                "day": day,
                "label": "第 %d 天" % day,
                "slots": [bool(d.get(0)), bool(d.get(1))],  # [昼, 夜] 在场
            })
        pages.append({
            "side": "front",
            "type": "content",
            "title": "各日动线",
            "kicker": "卷二 · 时序",
            "content": [
                {"type": "timeline", "days": page_days},
                # 2026-09-18 补搬：页脚「第二位见证者：—」（旧账 notebook_timeline
                #   同款，UX §3.6 公平性核心——始终可见、不随进度变化，
                #   绝不替玩家说出 6:6:0）
                {"type": "para", "text": "第二位见证者：—"},
            ],
        })
        
        # 死亡推定窗口（back）
        pages.append({
            "side": "back",
            "type": "content",
            "title": "死亡推定窗口",
            "kicker": "卷二 · 时序",
            "content": ([{"type": "para", "text": "鉴识报告：伊都与有马的死亡推定时间均为深夜三点至三点三十分。"}]
                        if has("H06") else [{"type": "para", "text": "尚未记录死亡推定时间。"}]),
        })
        
        # 案件线索（front · 2026-09-18 搬迁增强：content 改传 cat，
        #   渲染层走 clue_rows_by_cat——含「（已抹）」占位＋页内详情视图）
        pages.append({
            "side": "front",
            "type": "content",
            "title": "案件线索",
            "kicker": "卷三 · 线索",
            "icon": "images/ui/icons/icon_clue_h.png",  # G7（2026-09-18）
            "filter_days": True,  # 线索页带按日筛选条（Week 2）
            "filter_status": True,  # 线索页带状态筛选条（已解/未解）
            "content": [{"type": "clues", "cat": "H"}],
        })
        
        # 推理钥匙（back · 2026-09-18 搬迁增强：同线索页改 cat 传参）
        pages.append({
            "side": "back",
            "type": "content",
            "title": "推理钥匙",
            "kicker": "卷三 · 线索",
            "icon": "images/ui/icons/icon_clue_r.png",  # G7（2026-09-18）
            "filter_status": True,  # 线索页带状态筛选条（已解/未解）
            "content": [{"type": "clues", "cat": "R"}],
        })

        # 平面图解（front · P0-3 图解作为推理道具 · 2026-10-01）
        # 类型 A：空间关系图（大宅平面图、坐席图）
        # 条件页：至少有一张图解可见时出现
        _available_diagrams = diagram_ids_for_journal() if "diagram_ids_for_journal" in globals() else []
        
        if _available_diagrams:
            pages.append({
                "side": "front",
                "type": "content",
                "title": "平面图解",
                "kicker": "卷三 · 图解",
                "content": [{"type": "diagrams", "diagram_ids": _available_diagrams}],
            })

        # 线索分析（front · 旧账 analysis_screen 搬迁 · 书页内嵌，主人拍板）
        # 条件页：can_analyze()（flags.rpy = 手上至少 1 条 H 类线索）——
        # 零吸引：条件不满足时本页不存在（书签同步隐藏，不出空壳）。
        if can_analyze():
            pages.append({
                "side": "front",
                "type": "content",
                "title": "线索分析",
                "kicker": "卷三 · 推理",
                "content": [{"type": "analysis"}],
            })
        
        # 线索关联（front · Week 2 可视化：H 类节点圆环 + 关系连线 + 点击详情）
        pages.append({
            "side": "front",
            "type": "content",
            "title": "线索关联",
            "kicker": "卷四 · 关联",
            "content": [{"type": "graph"}],
        })
        
        # 未解之物（front · 2026-09-18 搬迁增强：同线索页改 cat 传参）
        pages.append({
            "side": "front",
            "type": "content",
            "title": "未解之物",
            "kicker": "卷四 · 追记",
            "icon": "images/ui/icons/icon_clue_u.png",  # G7（2026-09-18）
            "content": [{"type": "clues", "cat": "U"}],
        })

        # ⭐ 自证（front · 2026-09-18 新增 · A 系列成就型 Flag）
        # 条件页（零吸引铁律）：**玩家没有 A 类条目时本页不存在**，书签同步不显示，
        # 不出空壳、不写"未解锁"、无红点角标。
        # 语义：A = 玩家自己算出来的认知回执（不是读法钥匙、不是现象、不是未解之谜）——
        # 与 H/R/U 三色并列的第四类，色系见 systems/clue_colors.rpy。
        # ⛔ 无 icon 资产：复用线索页默认样式，不新增美术切图。
        if clues_by_cat("A"):
            pages.append({
                "side": "front",
                "type": "content",
                "title": "自证",
                "kicker": "卷四 · 追记",
                "content": [{"type": "clues", "cat": "A"}],
            })
        
        # 暗章（back）
        layer = store.reached_layer()
        chapter_items = []
        for i in range(1, 6):
            if i <= layer:
                chapter_items.append({"name": store.LAYER_NAMES.get(i, f"第 {i} 章")})
            else:
                chapter_items.append({"name": "───"})
        pages.append({
            "side": "back",
            "type": "content",
            "title": "暗章",
            "kicker": "卷五 · 暗章",
            "content": [{"type": "chapters", "items": chapter_items}],
        })

        # 我的推理（back · 旧账 thought_log_screen 搬迁 · P0-A 推理痕迹）
        # 条件页：attempt_log 非空（有组合尝试留痕才出现——零吸引：
        # 无痕迹时整页不存在，书签同步隐藏，玩家不知道这页的存在）。
        if hasattr(store, "attempt_log") and store.attempt_log:
            pages.append({
                "side": "back",
                "type": "content",
                "title": "我的推理",
                "kicker": "DRAFTS",
                "content": [{"type": "thought_log"}],
            })
        
        # 追记（front · 2026-09-18 搬迁修复：原读 store.追记条目 全库无写入方，
        #   死数据源恒空「尚无追记」——改按已收集线索聚合 visible_annotations，
        #   双来源（CLUE_ANNOTATIONS 基线 + runtime_annotations 运行时），
        #   按 max_layer_ever 过滤（真相圣经 C.3b：只写追问、只增不减）。
        #   零吸引：无任何追记时本页不出现，书签同步隐藏。）
        _notes = []
        for _cid in store.clue_order:
            _anns = visible_annotations(_cid)
            if _anns:
                _notes.append({
                    "cid": _cid,
                    "title": store.clue_meta.get(_cid, {}).get("title", _cid),
                    "lines": _anns,
                })
        # 🔴 2026-10-11 修 bug②：非线索追记（玩家自身条目，如终局「我的走法」）。
        #   上面一圈只遍历 store.clue_order ⇒ runtime_annotations 里以非线索 id
        #   为键的条目（全库唯一的消费者视角）永远收不到。此处按注册表收：
        #   · 只收 JOURNAL_NOTE_TITLES 登记过、且不是已收集线索的键
        #   · 标题走注册表映射（⛔ 内部 id 不上屏）；plain=True ⇒ 渲染为只读文本
        #   · 未登记的键静默忽略（零吸引，⛔ 不提示、不计数）
        for _ncid in sorted(getattr(store, "runtime_annotations", {}) or {}):
            if _ncid in (getattr(store, "clue_order", []) or []):
                continue
            if _ncid not in JOURNAL_NOTE_TITLES:
                continue
            _nanns = visible_annotations(_ncid)
            if _nanns:
                _notes.append({
                    "cid": _ncid,
                    "title": JOURNAL_NOTE_TITLES[_ncid],
                    "lines": _nanns,
                    "plain": True,
                })
        if _notes:
            pages.append({
                "side": "front",
                "type": "content",
                "title": "追记",
                "kicker": "NOTES",
                "content": [{"type": "note_entry", "items": _notes}],
            })

        # 人物图鉴相册（front · 旧账 characters_screen 搬迁 · 相册式每人一页，
        #   主人 2026-09-18 拍板；helper 全部复用 characters.rpy。
        #   未登场角色不出现（零吸引不变）；无已登场角色时整组不出现。
        #   页 title＝全名 → 底部页名栏与书签解析天然适配。）
        for _c in _met_chars:
            _pfull = char_full_name(_c)
            pages.append({
                "side": "front",
                "type": "content",
                "title": _pfull,
                "kicker": char_meta(_c)[1],   # 定位语作 kicker
                "content": [{"type": "profile_card", "cid": _c}],
            })

        # 记忆重构（front · DLC 3 · M4 · 条件页：mr_has_any()）——
        # 排序列表页；点条目弹 memory_recon_panel（modal，独立于书页布局）。
        # 零吸引：无可重构且无已完成时整页不存在。
        # ⛔ 2026-09-22 主人裁定：此页必须落在**新账 notebook_3d**（现役生产手帐，
        #   screens.rpy:174/705/1016 三入口均指向 notebook_3d_screen）。
        #   设计文档 §手帐页签 原写 systems/notebook.rpy:317（沿用 DLC1 挂法），
        #   但该挂法未跟上 09-19「旧账全量迁入 notebook_3d」迁移（看板 09-19 收官），
        #   旧账已降为「手账（旧版·对比）」入口、打包前整体移除。
        if mr_has_any():
            pages.append({
                "side": "front",
                "type": "content",
                "title": "记忆重构",
                "kicker": "RECONSTRUCT",
                "content": [{"type": "mr_recon_list"}],
            })

        # 重审（front · DLC · 条件页：rt_has_any()）——
        # 与「记忆重构」同构的条件页签：重审列表页，点条目弹 retrial_panel。
        # 零吸引：无可重审且无已完成时整页不存在。
        # 二周目隐式门控：rt_has_any() 仅当 week_lock≥2 + 前置齐时返回 True。
        if rt_has_any():
            pages.append({
                "side": "front",
                "type": "content",
                "title": "重审",
                "kicker": "RETRIAL",
                "content": [{"type": "rt_retrial_list"}],
            })

        # 矛盾捕捉（front · P3-3 · 条件页 · 2026-10 E 轮补「晒出已发生」）——
        #   零吸引：一个都没捕捉到时整页不存在（隐式）。
        #   零分母：只列**已捕捉**（不显 N/7、不显等级统计）；纯读列表——
        #   捕捉动作仍在各案的矛盾检测点（d3/d4 的 l*_contradiction_* call），
        #   本页只把「已发生的深度推理」晒出来（对应二周目可见性调研缺口）。
        _hc_ids = sorted(getattr(store, "hidden_contradictions_caught", None) or [])
        if _hc_ids:
            pages.append({
                "side": "front",
                "type": "content",
                "title": "矛盾",
                "kicker": "CONTRADICTION",
                "content": [{"type": "hc_caught_list", "ids": _hc_ids}],
            })

        # 推理链（front · DLC 1 · 条件页：rc_has_any()）——
        # 与「记忆重构」同构的条件页签：排序/推理列表页，点条目弹
        # reasoning_chain_panel（modal，独立于书页布局）。
        # 零吸引：无可推理且无已完成时整页不存在。
        #
        # ⛔ 2026-09-22 迁挂：本页原只在**旧账** systems/notebook.rpy 的
        #   tab=="reasoning"（:428-499）呈现，旧账已降为「手账（旧版·对比）」
        #   且打包前整体移除（看板 09-19 收官）——不迁挂则 DLC 1 推理链成死路。
        #   列表逻辑逐行照搬旧账（rc_available_ids + completed_reasoning_chains），
        #   只把 Show("...") 换成 Function(renpy.show_screen, "...") 以对齐新账
        #   的 mr_recon_list 挂法；呈现层颜色改走新账 j* 变量。
        if rc_has_any():
            pages.append({
                "side": "front",
                "type": "content",
                "title": "推理链",
                "kicker": "CHAINS",
                "content": [{"type": "rc_chain_list"}],
            })

        # 假设（front · 手帐新玩法 · 条件页：hs_has_any()）——
        # 2026-09-29 接入（HSYS-01）：与「推理链」同构的条件页——页内只放入口卡，
        # 点按弹 hypothesis_panel（modal 覆盖层，zorder 250；案别筛选/卡列表/
        # 详情/提交全在面板内，见 screens/hypothesis_ui.rpy）。
        # 零吸引：无可见卡且无提交记录时整页不存在（hs_has_any 见
        # systems/hypothesis_system.rpy）。
        if _has_hypotheses:
            pages.append({
                "side": "front",
                "type": "content",
                "title": "假设",
                "kicker": "HYPOTHESES",
                "content": [{"type": "hs_entry"}],
            })

        # 嫁祸关系图（front · 文件25；仅在已有跨周目记录时出现，避免无解锁时泄露）
        if _has_attribution:
            pages.append({
                "side": "front",
                "type": "content",
                "title": "嫁祸关系",
                "kicker": "ATTRIBUTION",
                "content": [{"type": "attribution_graph_entry"}],
            })

        # 元层提示「这一环，嫌疑落在谁身」（front · 文件26 W1 方向格投影）
        # ⚠️ 附在「嫁祸关系」页内（规格 §7.2「改 1 处 · 追加块，不新增页、不动既有页结构」）
        # ⛔ 整块仅在显示门通过时可见（mh_block_visible）——未达条件则页内无此块。
        if "W1_DIRECTION_CELLS" in globals() and W1_DIRECTION_CELLS:
            for _pg in pages:
                if _pg.get("title") == "嫁祸关系":
                    _pg["content"].append({"type": "meta_hint_block"})
                    break

        # 共犯潜力（front · 文件11.3 §6.9.2.1；有已揭示格时出现）
        if "COCONSPIRACY_EDGES" in globals() and COCONSPIRACY_EDGES:
            pages.append({
                "side": "front",
                "type": "content",
                "title": "共犯潜力",
                "kicker": "COCONSPIRACY",
                "content": [{"type": "co_conspiracy_entry"}],
            })

        # 共犯可行性（front · 文件22.3 §6.9.2.2；有已揭示单元时出现）
        if "UNIT2D_CELLS" in globals() and UNIT2D_CELLS:
            pages.append({
                "side": "front",
                "type": "content",
                "title": "共犯可行性",
                "kicker": "UNIT2D",
                "content": [{"type": "unit2d_entry"}],
            })

        # 共犯穷举（front · 文件22.8/22.9；结构知识）
        # 2026-10-07 门控：整页列出「能解释全部七案」的真组合＋日纱诡计提示，
        # 一周目开局即看＝泄底。按真相圣经「六层全通关才解锁完整谱系」，
        # 二周目复盘（check_week2_unlocked）才出现；文件保留不删。
        if "COMBO_PAIRS_7" in globals() and COMBO_PAIRS_7 and check_week2_unlocked():
            pages.append({
                "side": "front",
                "type": "content",
                "title": "共犯穷举",
                "kicker": "COMBINATIONS",
                "content": [{"type": "unit_combo_entry"}],
            })

        # 你的归因（front · 2026-10-07）
        #   对齐设计文档《推理游戏借鉴机制总报告》§3.1：**「结局覆盖率」**面板——
        #   ⛔ 结构性可见（"几处/覆盖"框架暗示"没有单一解、需拼合"）→ **只在真相揭示后**
        #   （max_layer_ever ≥ 5）才出现；⛔ 只给玩家侧数据，不含真解 / 层号 / 分母。
        if getattr(persistent, "max_layer_ever", 0) >= 5:
            pages.append({
                "side": "front",
                "type": "content",
                "title": "你的归因",
                "kicker": "回看",
                "content": [{"type": "coverage_entry"}],
            })

        # 词条（front · P6 词库式线索索引 · 2026-10-11 补生产落点）
        #   设计文档《黄金偶像案借鉴实现文档_20261004.md》§5.1 只定义了「怎么写进去」
        #   （数据源 clue_meta[keywords] → store.keyword_bank → H 页签详情底部按钮），
        #   ⛔ 从未定义「谁来读、读了显示在哪」⇒ `get_keyword_bank()` 自建库起零消费者，
        #   玩家提取后无任何可见结果（半截功能）。本页即补上消费端。
        #   零吸引铁律：词库为空时**整页不存在**（书签同步隐藏，不出空壳、⛔ 不写
        #   「还没有…」之类缺口表达——C3 不暴露计数与缺口）。
        #   ⛔ title「词条」不入 JOURNAL_BOOKMARK_BASE ⇒ 天然不出书签。
        _kbank = get_keyword_bank() if "get_keyword_bank" in globals() else []
        if _kbank:
            pages.append({
                "side": "front",
                "type": "content",
                "title": "词条",
                "kicker": "INDEX",
                "content": [{"type": "keyword_entry", "words": _kbank}],
            })

        # 档案（back · 旧账 profile 页签搬迁 · C-4 · P1，常驻页）
        pages.append({
            "side": "back",
            "type": "content",
            "title": "档案",
            "kicker": "PROFILE",
            "content": [{"type": "profile_page"}],
        })

        # 封底（back · 2026-09-20 对齐 HTML 原型 .back-mark）
        #   HTML 封底：Logo 262px + 「调查手账」文字 + 暗金底色
        #   ⛔ 不给 title——封底是纯视觉收尾页：
        #     · 不占 _cp_title 页脚命名槽位（.get("title","") 返回空串＝页脚空白）
        #     · 不进 _journal_bookmarks 的 title 索引（不被书签系统扫到）
        #     · 不被 _journal_jump_to_title("封底") 误抢（防未来剧本/UI 抢注命中）
        pages.append({
            "side": "back",
            "type": "endpaper",
        })

        # 🔴 2026-10-03 优化：存入缓存
        store._journal_pages_cache = pages
        store._journal_pages_cache_key = _cache_key
        return pages


## ===========================================================================
## 翻页状态（store 全局，供 Function/ATL 回调跨作用域读写）
## ===========================================================================
default journal_current = 0       # 当前页（0=封面）
default journal_flipping = False  # 翻页动画中（防连点）
default journal_flip_deadline = 0.0  # 翻页动画墙钟截止（epoch 秒）；0=无进行中翻页
default journal_dir = 1           # 1=下一页 -1=上一页
default journal_target = 0        # 动画中才更新的目标页
default journal_day_filter = -1   # 线索按日筛选（-1=全部；0-9=按案件日）
default journal_status_filter = -1 # 线索按收集状态筛选（-1=全部；0=未收集；1=已收集）
default journal_sel_node = None   # 关联图当前选中节点 cid（None=未选）
default journal_forced_hint = ""  # 剧情强制开手账时的提示语（journal_forced label 用）
default journal_sel_clue = None   # 线索详情视图当前选中 cid（None=列表视图；2026-09-18 旧账搬迁）
default journal_closed = True     # 封面闭合态（2026-09-20 对齐 HTML 原型：打开先见封面，点击翻开）
default _journal_pages_cache = None    # 页面数据缓存
default _journal_pages_cache_key = 0   # 缓存键（状态哈希）


init python:
    import time as _journal_time

    def _journal_flip_timer_callback():
        """Refresh only when a page-turn animation actually expires."""
        if _journal_flip_selfheal():
            renpy.restart_interaction()

    def _journal_flip_expired():
        """墙钟兜底判定：翻页动画是否已过截止（0.45s）。

        ⛔ 不用「屏幕重建次数」判定——repro2 实测：带 repeat 的 timer 在
           每 0.45s 精确触发一次（0.456 / 0.906 / 1.356…），说明
           screen 重建并不会推迟 repeat timer（repeat 分支会按
           `state.next_event + delay` 递推，而不是重新计时）。
           ⇒ **repeat True 是足够的**；墙钟兜底只是防「timer 被
           弹窗/转场吞掉」的极端情况，不是主路径。
        """
        # A flip lasts 0.45 s. A missing, invalid, or implausibly far future
        # deadline cannot belong to an active animation (old state / clock reset).
        try:
            dl = getattr(store, "journal_flip_deadline", 0.0)
            remaining = dl - _journal_time.time()
            return not (dl > 0.0 and 0.0 < remaining <= 1.0)
        except (TypeError, ValueError, OverflowError):
            return True

    def _journal_flip_selfheal():
        """惰性自愈：若翻页动画已过墙钟截止，立即复位（幂等）。

        调用点：`_journal_start_flip` / `_journal_jump_to` 入口
        （玩家再次交互时）。⇒ 即便 screen timer 完全不触发，
        玩家第二次点击时也会先把卡住的 journal_flipping 解开，
        绝不会出现「翻第一页后再也翻不动」。
        """
        if not getattr(store, "journal_flipping", False):
            return False
        if not _journal_flip_expired():
            return False
        store.journal_flipping = False
        store.journal_target = 0
        try:
            store.journal_flip_deadline = 0.0
        except Exception:
            pass
        return True

    def _journal_open():
        """封面翻开（2026-09-20 对齐 HTML 原型「点击打开」）：合上态 → 翻开浏览态。
        ⛔ 2026-09-20 修复：不再设置 journal_flipping=True——封面翻开不需要叶片动画，
        且 timer 可能在 screen 刷新时被取消导致 journal_flipping 卡死，翻页热区永远不可点击。
        🔴 2026-11-03 订正：当时归因写的是「timer 被取消」——真因是**无 repeat 的
        timer 只触发一次**（见 _journal_flip_timer_callback docstring 的控制实验取证）。
        结论不变（不在此处置 journal_flipping=True），但理由要准。
        音效复用翻页音。
        """
        if store.journal_closed:
            renpy.play("audio/sfx/sfx_book_flip.ogg")
            store.journal_closed = False
            store.journal_dir = 1
            # 2026-12-10：成就——第一次翻开手账
            try:
                unlock_achievement("journal_open")
            except Exception:
                pass
            # 🔴 2026-10-03 优化：翻开时清理页面缓存，避免封面态缓存残留
            store._journal_pages_cache = None
            store._journal_pages_cache_key = 0
            # 不设 journal_flipping——让翻页热区立即可点击
        return

    def _journal_scroll_key(page):
        """Keep the scroll while reading, but not when the visible contents change."""
        meta = getattr(store, "clue_meta", {}) or {}
        selected = store.journal_sel_clue
        category = meta.get(selected, {}).get("category") if selected else None
        detail = selected if category and any(
            item.get("type") == "clues" and item.get("cat") == category
            for item in page.get("content", ())
        ) else None
        return (
            page.get("type"), page.get("title"), page.get("kicker"), detail,
            store.journal_day_filter if page.get("filter_days") and detail is None else None,
            store.journal_status_filter if page.get("filter_status") and detail is None else None,
        )

    def _journal_force_close():
        """standalone 模式的「立即合上手帐」（2026-09-18 新增）。

        🔴 为什么不用 Hide("journal_ovl")：
           真机探针 _dark_chapter_probe 实测（tools/_dark_chapter.log）——
             Hide 前: journal_ovl=True / notebook_3d_screen=True
             Hide 后: journal_ovl=True / notebook_3d_screen=True   ← 纹丝不动
             hide_screen(..., immediately=True) 后: 两者皆 False   ← 立刻生效
           本屏 modal True + 顶层 timer（:898）每帧重新求值 screen，
           Ren'Py 的**平滑移除**走不完就被重建覆盖 ⇒ 表现为"按钮点了没反应、
           ESC 也退不出"（主人 2026-09-18 实机报障）。

        ✅ 做法：hide_screen(immediately=True) 立即摘除，
           并把可能残留的每个 tag 都清一遍，最后复位翻页状态。
        ⛔ 返回 None —— Function action 一旦返回非 None 会被 Ren'Py
           解释为「结束当前交互」，这里必须什么都不返回。

        🆕 甲3（2026-10-25）：先交给 notebook.rpy 的合页退场 `nb_journal_close()`
           （叠一帧退场副本 0.20s + **立即**摘真屏）。它内部已保证「无论如何都 Hide」，
           万一它自己抛异常，就落回下面这段原逻辑——⛔ 绝不因为动画把玩家卡在手帐里。
           总闸：`systems/notebook.rpy` 的 `NB_FOLD_ENABLED = False` ⇒ 完全等价旧行为。
        """
        try:
            return nb_journal_close()
        except Exception:
            pass
        for _t in ("journal_ovl", "notebook_3d_screen"):
            try:
                renpy.hide_screen(_t, immediately=True)
            except Exception:
                pass
        try:
            store.journal_flipping = False
            # 🔴 2026-11-03：同步清墙钟截止（防残留截止让下次翻页立刻过期）
            store.journal_flip_deadline = 0.0
            # ⛔ 2026-10-21 修 Bug #7：同步归零 journal_dir（默认右翻方向），
            #   避免强制关闭时 journal_dir 残留、下一次翻叶首帧方向闪一下
            store.journal_dir = 1
        except Exception:
            pass
        return None

    def _journal_safe_page(page, page_count):
        """Keep an old page index within the current set of pages."""
        if not isinstance(page, int) or isinstance(page, bool) or page_count <= 0:
            return 0
        return min(max(page, 0), page_count - 1)

    def _journal_start_flip(dir):
        """翻页入口：边界检查 + 预切换页面 + 播放音效 + 触发叶片动画。
        架构：页面在点击瞬间已切换，叶片从书脊翻过**盖住**切换跳变——
        无需延迟切页（不依赖 timer 时序，真机/探针均可靠）。
        timer 仅用于动画结束后复位 journal_flipping（防连点）。

        ⛔ 2026-09-18 真机探针修复（v12）：原 return True/False 会被
        Function action 放大为「结束当前交互」（Ren'Py 约定：action 返回
        非 None 值即 end_interaction）——剧情 call journal_forced 场景按
        K_RIGHT/点热区翻页 = 手账翻一页即被关闭；S 键 overlay 场景翻页
        = 推进宿主对话。改为一律 return None（防连点由 flipping 状态承担）。
        🔴 2026-10-03 曾计划改用 renpy.invoke_in_timer 复位 journal_flipping，
        但 SDK 8.5.3 实测**不存在该 API**；最终走顶层 screen timer
        （本文件 screen notebook_3d_screen 顶部 `timer 0.45 repeat True
        action [Function(_journal_flip_timer_callback)]`，全屏唯一）。
        🔴 2026-11-03 收敛：删除 threading.Timer 辅助函数与重复 timer，
        复位路径只剩「顶层 screen timer → _journal_flip_timer_callback」一条。
        🔴 2026-11-03 真因订正（控制实验取证，见 tests/_timer_repro{1,2,3}）：
        旧写法是 `timer 0.45 action [...]`（**无 repeat**）⇒ Ren'Py 8.5.3
        的 Timer 无 repeat 时**只触发一次**（SDK behavior.py:2776 触发后
        `state.next_event = None`），且 screen 每次重建都产生全新 Timer、
        状态不传递 ⇒ 该 timer 在此屏上**永远不会有第二次**。
        首次触发时玩家尚未翻页（journal_flipping=False）⇒ 空转一次即失效
        ⇒ journal_flipping 永不复位 ⇒ 翻页热区永久不可点
        （归档探针 tools/_archive_products_20261013/_nb_flip_probe.log
        41/41 全「2s 未复位，强制复位」＝**真玩家面 bug：翻第一页后再也翻不动**）。
        ⛔ 更正前一版注释里的假因果（「2026-11-03 曾三处并存争抢
        journal_flipping 造成翻页卡死」）——git 取证证明 HEAD 版本就只有
        一个真实 timer、_journal_schedule_flip_timer 从诞生起就是空操作、
        全仓无 _flip_timer_debug 调试写文件 ⇒ **从来没有三处并存**。
        ✅ 现修法：① 顶层 timer 改 `repeat True`（周期触发）；
           ② 入口先跑 `_journal_flip_selfheal()`（墙钟惰性自愈），
           再置 `journal_flip_deadline = now + 0.45`——双保险，
           不依赖 timer 生命周期。
        """
        if getattr(store, "journal_closed", False):
            return
        _journal_flip_selfheal()
        if store.journal_flipping:
            return
        pages = get_journal_pages()
        target = _journal_safe_page(store.journal_current, len(pages)) + dir
        if target < 0 or target >= len(pages):
            return
        renpy.play("audio/sfx/sfx_book_flip.ogg")
        store.journal_current = target   # 预切换（被叶片遮挡）
        store.journal_dir = dir
        store.journal_flipping = True
        store.journal_flip_deadline = _journal_time.time() + 0.45
        # Navigation changes the selected page, not the catalogue inputs.
        return

    def _journal_jump_to(page):
        """书签直达：跳到指定页（带叶片动画 + 音效 + 防连点）。

        ⛔ 2026-09-18 真机探针修复：return True/False 会被 Function action
        放大为「结束当前交互」（Ren'Py 约定：action 返回非 None 值即
        end_interaction）——剧情 call journal_forced 场景按 K_RIGHT/点热区
        翻页 = 手账翻一页即被关闭；S 键 overlay 场景翻页推进宿主对话。
        一律 return None（防连点由 flipping 状态承担）。
        🔴 2026-11-03：同 _journal_start_flip，入口先跑惰性自愈，
        翻页时记墙钟截止（双保险，不依赖 screen timer 生命周期）。
        """
        if getattr(store, "journal_closed", False):
            return
        _journal_flip_selfheal()
        if store.journal_flipping:
            return
        pages = get_journal_pages()
        # K_END passes -1; resolve it against the current, possibly conditional, pages.
        if page == -1:
            page = len(pages) - 1
        if page < 0 or page >= len(pages) or page == store.journal_current:
            return
        _dir = 1 if page > _journal_safe_page(store.journal_current, len(pages)) else -1
        renpy.play("audio/sfx/sfx_book_flip.ogg")
        store.journal_current = page     # 预切换（被叶片遮挡）
        store.journal_dir = _dir
        store.journal_flipping = True
        store.journal_flip_deadline = _journal_time.time() + 0.45
        # Navigation changes the selected page, not the catalogue inputs.
        return

    def _journal_page_index(title, fallback=None):
        """Resolve a conditional page without starting a page-turn animation."""
        if title is None:
            return fallback
        return next((i for i, p in enumerate(get_journal_pages()) if p.get("title") == title), fallback)

    def _journal_jump_to_note_clue(title, cid):
        """Select the note's clue only when its page navigation succeeds."""
        if getattr(store, "journal_closed", False):
            return
        _journal_flip_selfheal()
        if store.journal_flipping:
            return
        pages = get_journal_pages()
        index = next((i for i, page in enumerate(pages) if page.get("title") == title), None)
        if index is None:
            return
        if store.journal_current != index:
            _journal_jump_to(index)
        if store.journal_current == index:
            store.journal_sel_clue = cid

    def _journal_jump_to_title(title):
        """按页 title 跳转（2026-09-19 追记页跨页联动新增）。

        ⛔ content 子 screen（use 进来的 journal_page_content）作用域隔离，
        不能引用父 screen 的 pages——页码解析必须走全局函数在函数体内
        重算 get_journal_pages()。目标页不存在时静默不动（零吸引）。
        """
        if getattr(store, "journal_closed", False):
            return
        index = _journal_page_index(title)
        if index is not None:
            _journal_jump_to(index)
        # 目标页不存在 → 静默不动（零吸引）。
        # ⛔ 2026-09-19 体检修复（A3）：此处原有 9 行复制残留段，引用未定义
        #   的 page 变量——title 未命中即 NameError（此前被「书签动态过滤＋
        #   _cat_pages 兜底」遮蔽未触发，属潜伏地雷），整段删除。


# 书签直达页（封面/概要/人物/动线/线索/推理/分析/关联/我的推理/追记/重构/推理链——
# 2026-09-19 体检修复 B4：注释与实际 JOURNAL_BOOKMARK_BASE 对齐，原缺「分析/我的推理」；
# 2026-09-22：补齐「重构」（M4）＋「推理链」（DLC 1 迁挂）＝十二枚）
image icon_clue_h_14 = "images/ui/icons/icon_clue_h_14.png"
image icon_clue_r_14 = "images/ui/icons/icon_clue_r_14.png"
image icon_clue_u_14 = "images/ui/icons/icon_clue_u_14.png"
init python:
    # G7 线索图标接入（2026-09-18）：线索/推理书签带 14px 行内图标——
    # 三元组第三位为图标 image 名（None=无图标，循环层兼容）；{image} 在
    # 自适应宽度书签内无折行风险，text_ 样式机制零改动。未解之物页无独立
    # 书签，其图标由页面标题承载（page_data icon 字段）。
    #
    # 2026-09-18 旧账搬迁重构：书签由「固定页码索引」改为「页 title 动态解析」
    #   （_journal_bookmarks）。原因：① 旧固定索引存在两处错位 bug——「人物」
    #   指向 3（实为侦探与警方，今镜家是 4）、「关联」指向 10（实为未解之物，
    #   关联是 9）；② 条件页（线索分析/我的推理）使后续页码随进度漂移，
    #   固定索引不可持续。按 title 定位天然免疫漂移；
    #   页不存在（条件未满足）时该书签自动隐藏——零吸引：不出空壳书签。
    #
    # 2026-09-18 呈现补全：三元组 → 四元组，第四位为色盲符号 kind
    #   （cb_label，ADR-006 · EP-02·S04 体系；None=纯文字）——补齐书签栏
    #   形状通道覆盖。分配对齐旧账页签语义：动线=○ neutral、人物=□ square
    #   （均为旧账同款）；概要=● primary、关联=◆ secondary、追记=▲ tertiary；
    #   封面=○；分析/我的推理保持纯文字（旧账两条件页签即为纯文字同款哲学）。
    JOURNAL_BOOKMARK_BASE = [
        ("封面", "有翼之暗", None, "neutral"),
        ("概要", "案件概要", None, "primary"),
        ("人物", "今镜家", None, "square"),
        ("动线", "各日动线", None, "neutral"),
        ("线索", "案件线索", "icon_clue_h_14", None),
        ("推理", "推理钥匙", "icon_clue_r_14", None),
        ("图解", "平面图解", None, None),    # 2026-10-01 P0-3 图解系统（条件页）
        ("分析", "线索分析", None, None),
        ("关联", "线索关联", None, "secondary"),
        ("我的推理", "我的推理", None, None),
        ("追记", "追记", None, "tertiary"),
        ("重构", "记忆重构", None, None),
        ("推理链", "推理链", None, None),   # 2026-09-22 迁挂（条件页，同构「重构」）
        ("假设", "假设", None, None),       # 2026-09-29 接入（条件页，同构「推理链」）
        ("重审", "重审", None, None),       # DLC 重审（条件页，同构「假设」）
        ("矛盾", "矛盾", None, None),       # 矛盾捕捉（条件页 · 2026-10 E 轮 · 同构「重审」）
    ]

    def _journal_filter_clue_rows(rows, page_data, day_filter, status_filter):
        """Use one filter for the clue list and its previous/next sequence."""
        filter_day = page_data.get("filter_days") and day_filter >= 0
        filter_status = page_data.get("filter_status") and status_filter >= 0
        return [
            row for row in rows
            if row["hidden"] or (
                (not filter_day or store.CLUE_DAYS.get(row["cid"], -1) == day_filter)
                and (not filter_status or (status_filter == 1) == bool(has(row["cid"])))
            )
        ]

    def _journal_bookmarks(pages):
        """按页 title 解析书签页码；页不存在则书签隐藏。

        返回 [(显示名, 页码, 图标名, 色盲符号 kind)]。每次交互由 screen
        重算（pages 每次交互重建，条件页增减实时反映）。
        """
        t2i = {}
        for i, p in enumerate(pages):
            t2i.setdefault(p.get("title"), i)
        return [(n, t2i[t], ic, ck) for (n, t, ic, ck) in JOURNAL_BOOKMARK_BASE if t in t2i]


## ===========================================================================
## 3D 翻页手账 screen
## ---------------------------------------------------------------------------
## 2026-09-18 修复（主人报障「点一下就进游戏了 / 根本不能翻页」）：
##   · 入口语义分两种，用 `_standalone` 区分，防止关闭动作打断宿主交互：
##     - standalone=True  ：show 打开的 overlay（主菜单按钮 / 对话中 S 键 /
##                           快捷栏按钮）→ ESC 与「合上手帐」走 Hide／hide_screen，
##                           绝不 Return()（Return 会结束宿主交互 → 主菜单
##                           直落 start / say 推进对话 =“点一下就进游戏”）。
##     - standalone=False ：剧情 `call journal_forced` 打开 → ESC 走
##                           Return() 结束 call screen，回到剧本流。
##   · modal True + zorder 200 高于 quick_menu(100)，点透全部拦截。
## ===========================================================================
screen notebook_3d_screen(_standalone=False, _open_on_clue=False):

    # ⛔ 不使用 tag menu —— 避免与主菜单 tag 冲突
    # 通过 _tag="journal_ovl" 参数指定独立 tag，确保 overlay 模式正常工作
    modal True
    zorder 200  # ⛔ 须高于 quick_menu(100)——否则快捷栏按钮从右下透出（08:00 调色实测）
    
    # 🔴 2026-09-20 对齐 HTML 原型「封面合上→点击翻开」：standalone（自由浏览）
    #   打开时强制闭合封面态；剧情 call（journal_forced）已在 label 侧置 False。
    #   ⛔ v3 修复（03:0x 真机实测）：on "show" 事件处理器**只吃 action 列表**——
    #     `if _standalone: action ...` 包裹写法整个事件静默失效（show 后被翻回 False）
    #     → 改用纯 action + 参数表达式（_standalone 作为参值传入，天然区分两模式）。
    #   ⛔ 2026-10-01 修复标题界面进入手账无法翻页：on "show" 必须同时重置
    #     journal_flipping——上一次翻页动画中关闭手账（ESC/关闭按钮）会让
    #     journal_flipping 卡死在 True，翻页热区 sensitive 永远 False。
    #     🔴 2026-11-03 订正：当时归因写「timer 被取消」——真因是**无 repeat 的
    #     timer 只触发一次**（见 _journal_flip_timer_callback docstring）。
    on "show":
        action [
            SetVariable("journal_closed", _standalone and not _open_on_clue),
            SetVariable("journal_flipping", False),
            # 🔴 2026-11-03：同步清墙钟截止（否则旧截止会让下次翻页立刻被判过期）
            SetVariable("journal_flip_deadline", 0.0),
            # ⛔ 2026-10-21 修 Bug #9：剧本 call 路径（journal_forced）也补归零
            #   journal_dir——standalone 路径已在主菜单入口 L1194 归零，但剧本
            #   call 不经过主菜单 action，若上一次翻页残留 journal_dir=-1 + 本页
            #   翻开后 journal_flipping 恰好被 timer 复位前残留，叶片首帧会向左闪。
            #   与 L803 _journal_force_close 同款"翻开归默认右翻"语义，覆盖全部
            #   打开路径（主菜单 overlay / 剧本 call / S 键快捷栏），彻底消除残留。
            SetVariable("journal_dir", 1),
        ]
    
    # ESC 关闭：standalone（show overlay）→ Hide／hide_screen；call 场景 → Return()
    # 🔴 2026-10-03：原写 `HideScreen`——Ren'Py 无此名（只有 class Hide／renpy.hide_screen）。
    # ⛔ standalone 由入口以 _tag="journal_ovl" 显示（避免与主菜单 tag=menu 互斥
    #    顶掉宿主屏），故 Hide 也必须按该 tag。
    if _standalone:
        # 🔴 2026-09-18：同「合上手帐」按钮——Hide 在本屏无效，改用
        #   hide_screen(immediately=True)（详见 _journal_force_close 注释）。
        key "K_ESCAPE" action Function(_journal_force_close)
    else:
        key "K_ESCAPE" action Return()
    key "K_LEFT" action Function(_journal_start_flip, -1)
    key "K_RIGHT" action Function(_journal_start_flip, 1)
    # 🔴 2026-10-03 优化：键盘导航快捷键（提升无障碍与操作效率）
    key "K_UP" action Function(_journal_start_flip, -1)
    key "K_DOWN" action Function(_journal_start_flip, 1)
    key "K_HOME" action Function(_journal_jump_to, 0)      # 首页（封面）
    key "K_END" action Function(_journal_jump_to, -1)     # 末页（封底）
    key "K_PAGEDOWN" action Function(_journal_start_flip, 1)  # 向后翻页
    key "K_PAGEUP" action Function(_journal_start_flip, -1)   # 向前翻页
    key "K_c" action Function(_journal_jump_to_title, "案件线索")    # 快捷键：C=线索
    key "K_r" action Function(_journal_jump_to_title, "推理钥匙")    # 快捷键：R=钥匙
    key "K_u" action Function(_journal_jump_to_title, "未解之物")    # 快捷键：U=未解
    key "K_d" action Function(_journal_jump_to_title, "档案")        # 快捷键：D=档案
    key "K_h" action Function(_journal_jump_to_title, "假设")        # 快捷键：H=假设
    key "K_t" action Function(_journal_jump_to_title, "推理链")      # 快捷键：T=推理链
    key "K_m" action Function(_journal_jump_to_title, "记忆重构")    # 快捷键：M=记忆重构
    key "K_g" action Function(_journal_jump_to_title, "线索关联")    # 快捷键：G=关联图
    key "K_i" action Function(_journal_jump_to_title, "平面图解")    # 快捷键：I=图解
    key "K_n" action Function(_journal_jump_to_title, "追记")        # 快捷键：N=追记
    
    # 翻页时序控制：全屏**唯一**的顶层 timer。
    # 🔴 2026-11-03 真因订正（控制实验取证，见 tests/_timer_repro{1,2,3}）：
    #   旧写法 `timer 0.45 action [...]`（**无 repeat**）在 Ren'Py 8.5.3 里
    #   **只触发一次**——Timer.event() 触发后置 `state.next_event = None`
    #   （SDK renpy/display/behavior.py:2776），而 screen 每次重建
    #   （per_interact 每轮 interact 都重建）都产生**全新 Timer**、旧状态不传递
    #   ⇒ 该 timer 在此屏上永远不会有第二次。
    #   首次触发发生在玩家尚未翻页时（journal_flipping=False）⇒ 空转即失效
    #   ⇒ journal_flipping 永不复位 ⇒ 翻页热区永久不可点。
    #   实证：repro1 里 A(无 repeat 无 id)/B(无 repeat 带 id) 各只触发 1 次；
    #   C(repeat)/D(嵌套 repeat) 每 0.3s 稳定触发；repro2 里 repeat timer
    #   在 0.456/0.906/1.356… 精确周期触发（screen 重建不推迟 repeat timer）。
    # ⛔ 必须 repeat True——勿改回无 repeat（那等于一次性，第二次起全废）。
    # ⛔ 勿嵌 fixed 内（8.5.3 嵌套 timer 不触发，v6 探针实测）；勿加第二个 timer。
    # ⛔ 勿写 threading.Timer（曾误以为存在多路复位竞争——git 取证证明从来
    #   没有；且 threading.Timer 不能安全操作 Ren'Py store）。
    # ⛔ 勿再加 repeat False（screen 重建会重新注册 timer）。
    # ✅ 兜底：即使本 timer 因故不触发，翻页入口 _journal_flip_selfheal()
    #   也会按墙钟截止惰性复位（见 _journal_start_flip docstring）。
    # Keep the proven repeating timer, but do not rebuild the screen on idle ticks.
    timer 0.10 repeat True action Function(_journal_flip_timer_callback, _update_screens=False)
    
    # 背景暗调（渐变效果，深紫褐有温度）
    add Solid(jbg_color)
    # 🔴 2026-09-20 闭合封面 v3：竖版「合上的书·只剩封面一页」
    #   主人参照图（651×735 竖版）：四角花纹 + 中央书名，高>宽，无书脊/无厚度——
    #   「合上=只有一页封面，打开=两页书」。横版+书脊条正是「打开感」来源，弃用。
    if journal_closed:
        # 全屏背景（盖住浏览态残留）
        add Solid(jbg_color)
        # 竖版封面书体（900×1005 居中；一页封面的视觉）
        fixed:
            xalign 0.5
            yalign 0.5
            xsize 900
            ysize 1005
            
            # ---- 封面底（纯色底；径向渐变+书脊阴影待 SVG displayable 实现后补）----
            # 色卡：中心 #4a3520（暖棕）→ 40% #2a1f14 → 75% #1a120c → 边缘 #0a0806
            add Solid("#1a120c")
            # 双金线框（外粗金 + 内细金，inset 30px）
            add Solid(jgold):
                xpos 30
                ypos 30
                xsize 840
                ysize 945
                alpha 0.38
            add Solid("#000000"):
                xpos 42
                ypos 42
                xsize 816
                ysize 921
                alpha 0.5
            add Solid(jgold):
                xpos 54
                ypos 54
                xsize 792
                ysize 897
                alpha 0.18
            
            # ---- 暗红书签丝带（左侧悬挂，对齐 HTML 原型）----
            add Solid("#5c1a1a"):
                xpos 52
                ypos 0
                xsize 16
                ysize 140
                alpha 0.88
            add Solid("#6b1f1f"):
                xpos 56
                ypos 0
                xsize 8
                ysize 130
                alpha 0.35

            # ---- 四角花纹（页内四角，对称）----
            add "images/ui/ui_orn_corner_ul.png":
                xpos 20
                ypos 20
                size (72, 72)
                alpha 0.75
            add "images/ui/ui_orn_corner_ur.png":
                xpos 880
                xanchor 1.0
                ypos 20
                size (72, 72)
                alpha 0.75
            add "images/ui/ui_orn_corner_dl.png":
                xpos 20
                ypos 985
                yanchor 1.0
                size (72, 72)
                alpha 0.75
            add "images/ui/ui_orn_corner_dr.png":
                xpos 880
                xanchor 1.0
                ypos 985
                yanchor 1.0
                size (72, 72)
                alpha 0.75
            
            # ---- 书名大字（有翼之暗 logo）----
            add "images/ui/ui_title_logo_gothic.png":
                xalign 0.5
                ypos 220
                xsize 640
                ysize 305
            
            # ---- 副标题（金色，对齐 HTML 原型）----
            text "调 查 手 账":
                xalign 0.5
                ypos 555
                size 26
                color "#a88840"
                font "fonts/SourceHanSerifSC-Regular.otf"
                kerning 14
            
            # ---- 分隔金线（渐隐 + 中央菱形点，金色对齐 HTML 原型）----
            add Solid("#9a7e45"):
                xalign 0.5
                ypos 610
                xsize 240
                ysize 1
                alpha 0.6
            add Solid("#b8924a"):
                xalign 0.5
                ypos 607
                xsize 7
                ysize 7
                alpha 0.75
                xoffset -3
            
            # ---- 引言 + 署名（金色系，对齐 HTML 原型）----
            text "「谜团多一点好。矛盾点越多，抵达真相的路也就越多。」":
                xalign 0.5
                ypos 645
                size 15
                color "#c9a84c"
                font "fonts/SourceHanSerifSC-Regular.otf"
                kerning 1
            text "木更津悠也":
                xalign 0.5
                ypos 678
                size 12
                color "#8a7040"
                font "fonts/SourceHanSerifSC-Regular.otf"
                kerning 6
            
            # ---- 页脚（暗金）----
            text "苍 鸦 城 · 十 二 月":
                xalign 0.5
                ypos 950
                size 12
                color "#7a6530"
                font "fonts/SourceHanSerifSC-Regular.otf"
                kerning 8
            
            # ---- 点击翻开（整页封面热区）----
            button:
                xsize 900
                ysize 1005
                background Solid("#00000000")
                hover_background Solid("#00000000")
                focus_mask None
                action _journal_open
    else:
        # 🔴 2026-09-20 浏览态（打开的书：左右两页）——else 分支必须与 if journal_closed 平级

        # 书签快速导航（顶部 · 点击直达）——⛔ 必须写在背景 add 之后（后绘者盖先绘者）
        # 2026-09-18 搬迁重构：页码按 title 动态解析，条件页缺席时书签自动隐藏
        # 2026-09-18 呈现补全：四元组第四位＝色盲符号 kind（cb_label 开启时
        #   「符号＋空格＋文字」、关闭时原样返回零差异）——图标优先，无图标
        #   书签走符号，两者都无（分析/我的推理条件书签）保持纯文字
        # 数据：12 面页
        $ pages = get_journal_pages()
        $ _page_idx = _journal_safe_page(journal_current, len(pages))
        # ⛔ 2026-09-19 体检修复 B2：封面页底部页名原显示书名「有翼之暗」（title
        #   直取），与书签「封面」语义混淆——cover 页页名改显「封面」。
        # ⛔ 2026-10-21 修 Bug #5：加下界防护——journal_current 若残留为负数，
        #   Python pages[-1] 语义会静默取末项（封底），页脚显示「封底」但画面
        #   实际渲染 pages[0]（封面），页脚与画面内容对不上。双边防护。
        $ _cp_type = (pages[_page_idx].get("type", "")
                      if 0 <= _page_idx < len(pages) else "")
        # ⛔ 2026-10-21 修 Bug #4：endpaper 页（无 title）也需显式给出页脚命名，
        #   否则走到封底页时 _cp_title 空串，页脚出现空 slot；与 cover 分支同款做法
        #   （cover 显式给「封面」、endpaper 显式给「封底」），语义完整不占 title 索引。
        $ _cp_title = ("封面" if _cp_type == "cover"
                       else "封底" if _cp_type == "endpaper"
                       else (pages[_page_idx].get("title", "")
                             if 0 <= _page_idx < len(pages) else ""))

        $ _bms = _journal_bookmarks(pages)
        hbox:
            xalign 0.5
            ypos 38
            spacing 10

            for _bm_name, _bm_page, _bm_icon, _bm_ck in _bms:
                # ⛔ 复杂表达式（嵌套三元＋函数调用）必须先入 $ 变量——screen lexer
                #   对 textbutton <expr>: 的简单表达式解析在嵌套结构上截断
                #   （v16 实测「textbutton expects a non-empty block」）
                $ _bm_text = (("{image=%s} " % _bm_icon) if _bm_icon else "") + (cb_label(_bm_ck, _bm_name) if _bm_ck else _bm_name)
                textbutton _bm_text:
                    padding (16, 6)
                    text_size 15
                    text_font "fonts/SourceHanSerifSC-Regular.otf"
                    text_color (jtext_hi if _page_idx == _bm_page else jtext_sub)
                    background (Solid(jgold) if _page_idx == _bm_page else Solid("#241d15"))
                    hover_background Solid("#3d3220")
                    hover_foreground jtext_hi
                    action Function(_journal_jump_to, _bm_page)
                    sensitive (not journal_flipping) and _page_idx != _bm_page

        # 书本容器（居中，金色边框——对齐 HTML 原型暗金调）
        frame:
            xalign 0.5
            yalign 0.5
            xsize 1260
            ysize 860
            background "#4a3818"  # 暗金框（压暗一阶，更内敛）
            padding (14, 14)

            # 书本主体
            fixed:
                xsize 1230
                ysize 830

                # 左页底板（羊皮纸暗底 + 纸纹）
                add Solid(jpage_l):
                    xpos 0
                    ypos 0
                    xsize 610
                    ysize 830
                add "images/ui/journal_paper_l.png":
                    xpos 0
                    ypos 0
                    alpha 0.22
                # 🔴 2026-09-20 纸纹叠加增强（对齐 HTML .paper-tex 多层径向渐变）
                #   用多个半透明 Solid 模拟 radial-gradient 效果
                #   左上椭圆光斑（12% 8%, alpha 0.08）
                add Solid("#8f6d32"):
                    xpos 0
                    ypos 0
                    xsize 230
                    ysize 165
                    alpha 0.08
                # 右下椭圆光斑（88% 92%, alpha 0.06）
                add Solid("#8f6d32"):
                    xpos 370
                    ypos 580
                    xsize 230
                    ysize 165
                    alpha 0.06
                # 右上小圆斑（78% 22%, alpha 0.07）
                add Solid("#5f4623"):
                    xpos 410
                    ypos 165
                    xsize 50
                    ysize 50
                    alpha 0.07
                # 左下小圆斑（18% 76%, alpha 0.06）
                add Solid("#5f4623"):
                    xpos 80
                    ypos 580
                    xsize 40
                    ysize 40
                    alpha 0.06
                # 右侧小圆斑（92% 58%, alpha 0.045）
                add Solid("#5f4623"):
                    xpos 520
                    ypos 380
                    xsize 36
                    ysize 36
                    alpha 0.045
                # 左侧小圆斑（8% 34%, alpha 0.04）
                add Solid("#5f4623"):
                    xpos 40
                    ypos 220
                    xsize 30
                    ysize 30
                    alpha 0.04
                # 边缘暗角（50% 50% 透明→黑色 0.58）
                add Solid("#000000"):
                    xpos 50
                    ypos 50
                    xsize 510
                    ysize 730
                    alpha 0.15

                # 右页底板（略深 + 纸纹镜像）
                add Solid(jpage_r):
                    xpos 615
                    ypos 0
                    xsize 615
                    ysize 830
                add "images/ui/journal_paper_r.png":
                    xpos 615
                    ypos 0
                    alpha 0.22
                # 🔴 2026-09-20 纸纹叠加增强（右页镜像）
                # 右上椭圆光斑（12% 8%, alpha 0.08）
                add Solid("#8f6d32"):
                    xpos 615
                    ypos 0
                    xsize 230
                    ysize 165
                    alpha 0.08
                # 右下椭圆光斑（88% 92%, alpha 0.06）
                add Solid("#8f6d32"):
                    xpos 985
                    ypos 580
                    xsize 230
                    ysize 165
                    alpha 0.06
                # 左上小圆斑（78% 22%, alpha 0.07）
                add Solid("#5f4623"):
                    xpos 865
                    ypos 165
                    xsize 50
                    ysize 50
                    alpha 0.07
                # 左下小圆斑（18% 76%, alpha 0.06）
                add Solid("#5f4623"):
                    xpos 695
                    ypos 580
                    xsize 40
                    ysize 40
                    alpha 0.06
                # 右侧小圆斑（92% 58%, alpha 0.045）
                add Solid("#5f4623"):
                    xpos 1080
                    ypos 380
                    xsize 36
                    ysize 36
                    alpha 0.045
                # 左侧小圆斑（8% 34%, alpha 0.04）
                add Solid("#5f4623"):
                    xpos 675
                    ypos 220
                    xsize 30
                    ysize 30
                    alpha 0.04
                # 边缘暗角（50% 50% 透明→黑色 0.58）
                add Solid("#000000"):
                    xpos 665
                    ypos 50
                    xsize 515
                    ysize 730
                    alpha 0.15

                # 装订线阴影（对齐 HTML 120px 渐变暗带：从书脊向两侧渐隐）
                # 用多条 Solid 叠加模拟渐变（Ren'Py 无 CSS linear-gradient）
                # 左侧暗带（从书脊向左渐隐）
                add Solid("#000000"):
                    xpos 598
                    ypos 0
                    xsize 20
                    ysize 830
                    alpha 0.55
                add Solid("#000000"):
                    xpos 588
                    ypos 0
                    xsize 20
                    ysize 830
                    alpha 0.35
                add Solid("#000000"):
                    xpos 578
                    ypos 0
                    xsize 20
                    ysize 830
                    alpha 0.20
                add Solid("#000000"):
                    xpos 568
                    ypos 0
                    xsize 20
                    ysize 830
                    alpha 0.10
                # 右侧暗带（从书脊向右渐隐）
                add Solid("#000000"):
                    xpos 625
                    ypos 0
                    xsize 20
                    ysize 830
                    alpha 0.45
                add Solid("#000000"):
                    xpos 645
                    ypos 0
                    xsize 20
                    ysize 830
                    alpha 0.25
                add Solid("#000000"):
                    xpos 655
                    ypos 0
                    xsize 20
                    ysize 830
                    alpha 0.12
                add Solid("#000000"):
                    xpos 665
                    ypos 0
                    xsize 20
                    ysize 830
                    alpha 0.05

                # 书脊金属条（正中）——⛔ 必须在纸面/阴影之后渲染（后绘者盖先绘者），
                #   否则被纸面盖住只剩 5px 露头（2026-09-18 调色实测发现）
                add Solid(jgold):
                    xpos 606
                    ypos -4
                    xsize 18
                    ysize 838
                    alpha 0.75

                # 金属扣件（左上 + 右下角，5 人格金属护角）
                add "images/ui/journal_clasp_tl.png":
                    xpos 12
                    ypos 12
                add "images/ui/journal_clasp_br.png":
                    xpos 1180
                    ypos 778

                # ⛔ 2026-09-19 主人「四角的花纹也搬过来」：旧账主屏装饰体系迁移——
                #   四角金蔓藤角花落金框四角（旧账 notebook.rpy L512–515 原位同款，
                #   尺寸 60→64 适配更大画框），底部卷草纹边线居中压框底（旧账 L518 同款）。
                #   角花在框角、金属扣在页角，语义分层互不打架。素材系搬迁轮备案
                #   闲置件 ui_orn_corner_*/border_line 再服役。
                #   ⛔ border_top/flourish 旧账主屏从未引用（flourish 系被否决大色块，
                #   replay.rpy 注释在案），不搬。
                add "images/ui/ui_orn_corner_ul.png":
                    xpos -12
                    ypos -12
                    size (64, 64)
                add "images/ui/ui_orn_corner_ur.png":
                    xpos 1242
                    xanchor 1.0
                    ypos -12
                    size (64, 64)
                add "images/ui/ui_orn_corner_dl.png":
                    xpos -12
                    ypos 842
                    yanchor 1.0
                    size (64, 64)
                add "images/ui/ui_orn_corner_dr.png":
                    xpos 1242
                    xanchor 1.0
                    ypos 842
                    yanchor 1.0
                    size (64, 64)
                add "images/ui/ui_orn_border_line.png":
                    xalign 0.5
                    ypos 842
                    yanchor 1.0
                    size (760, 45)

                # 丝带书签（顶部垂下，随页码变化长度）
                add "images/ui/journal_ribbon.png":
                    xpos 1152
                    ypos -8
                    yanchor 0.0
                    yoffset (_page_idx * 24) % 120

                # ---- 翻页热区（点书页翻页，2026-09-18 主人裁定：去掉底部 ◀ ▶ 按钮）----
                # 🔴 2026-09-22 层级重排修复（真机点击归属实测 + 引擎源码定位）：
                #   热区必须画在**内容之前**（先绘者在下层），点击左侧=上一页、右侧=下一页。
                #   09-20 曾改为「热区画在最顶层（所有内容＋叶片之后）」，后果是整页透明
                #   button 覆盖全部页内交互元素——它们**全部点不动**。引擎机制（8.5.3 源码）：
                #     · behavior.py Button.render：只要 self.clicked 非空（＝sensitive 且有
                #       action），就按**全矩形** add_focus(fx,fy,fw,fh)；focus_mask None →
                #       mask=None → 不做 alpha 遮罩。故背景透明度与可点击性**无关**，
                #       Solid("#00000000") 的 button 仍是整块可点的。
                #     · layout.py MultiBox.event：children 逆序遍历（后加者先判），
                #       先返回非 None 者即获胜。热区后绘 → 恒夺点击，下层按钮永不聚焦。
                #     · behavior.py Button.event：未聚焦即 return None（is_focused 门槛），
                #       故被上层夺焦的按钮连 handler 都进不去。
                #   实测影响范围（本次修好）：页内 12 个交互元素——线索卡 / 关联图节点 /
                #   前·后翻页 / 涂墨痕追问 / 追记页 tab 与条目 / 我的推理「确认推理」与
                #   线索勾选 / 角色名 hover / 记忆重构卡（DLC 3）/ 推理链卡（DLC 1）。
                #   修法＝恢复 §八十三 原始设计「内容在热区之上」，且**不缩热区**：
                #   内容层的 frame / vbox / viewport 全非 interactive——
                #     · Window.event → Container.event 逆序遍历子项，全非交互返回 None
                #     · check_modal(False) 直接 return False，不抛 IgnoreLayers（不拦事件）
                #     · Viewport.event 只拦滚轮与方向键，普通点击 return None
                #   于是「点空白纸张」穿透到下层热区照常翻页，「点真按钮」由按钮夺焦点击。
                #   ⛔ 勿再「为了翻页可靠」把热区挪到最顶：那会把上面 12 个元素全部废掉。
                button:
                    xpos 0
                    ypos 0
                    xsize 610
                    ysize 830
                    background Solid("#00000000")
                    hover_background Solid("#00000000")
                    focus_mask None
                    action Function(_journal_start_flip, -1)
                    sensitive (not journal_flipping) and _page_idx > 0
                button:
                    xpos 615
                    ypos 0
                    xsize 615
                    ysize 830
                    background Solid("#00000000")
                    hover_background Solid("#00000000")
                    focus_mask None
                    action Function(_journal_start_flip, 1)
                    sensitive (not journal_flipping) and _page_idx < len(pages) - 1

                # ---- 左页内容（⛔ 必须在热区之后绘制＝位于热区之上）----
                #   只有如此，页内按钮才能赢过下层热区抢到点击（见上方层级说明）。
                if 0 < _page_idx < len(pages):
                    fixed:
                        xsize 610
                        ysize 800
                        for _left_scroll_key index _left_scroll_key in (_journal_scroll_key(pages[_page_idx - 1]),):
                            use journal_page_content(pages[_page_idx - 1], "left")

                # ---- 右页内容（同上）----
                if _page_idx < len(pages):
                    fixed:
                        xsize 600
                        ysize 800
                        for _right_scroll_key index _right_scroll_key in (_journal_scroll_key(pages[_page_idx]),):
                            use journal_page_content(pages[_page_idx], "right")

                # ---- 翻页叶片层（真实扫描纸页，xzoom 卷曲翻过）----
                # ⛔ 2026-09-22：叶片移到**最顶层**（内容之上）——它必须盖住切页跳变
                #   （journal_current 在 _journal_start_flip 里预切换，叶片只做视觉遮挡）。
                #   纯 add 非 interactive（Displayable.event 基类 return None），
                #   不抢点击；且翻页期间热区 sensitive 已关，三层互不冲突。
                #   09-18 旧注释「叶片必须在热区之下」已随热区下移作废。
                # 🔴 2026-10-03 优化：使用预创建的 transform 实例，避免每次翻页重建
                if journal_flipping:
                    # 🔧 2026-09-18 lint 修（附录 D.3 第 4 条）：属性值里的行内三元
                    #   表达式必须加括号，否则 if 被 screen 解析器当成子语句，
                    #   报 "The if statement is not a valid child of the add statement"。
                    add "images/ui/journal_flip_leaf.png" at (flip_leaf_right if journal_dir == 1 else flip_leaf_left)

        # 底部信息栏（页名 + 剧情提示；⛔ 页码已去，2026-09-18 主人裁定「不美观」；翻页走书页热区）
        # ⛔ 2026-09-19 体检修复 B1：原 yalign 0.94（yanchor 随 yalign）使页名文字
        #   顶边压在书框底边上约 10–20px（真机截图逐页实证）——改顶对齐（顶 = 0.908×1080 ≈ 980）
        #   （顶 = 980 > 框底 970，间隙 10px；含剧情提示行时底边仍留 ~20px 屏内余量）。
        # ⛔ 2026-09-19 16:0x 修：此处**不可**写 yalign —— Ren'Py 语义里 yalign 会一并设定
        #   yanchor，与显式 yanchor 0.0 并存即「keyword argument 'yalign' is incompatible with
        #   'yanchor'」硬报错，整局无法启动（lint 与 check_rpy 都拦不住，只有真机启动暴露）。
        #   要「顶边对齐」必须拆成 ypos + yanchor。
        vbox:
            xalign 0.5
            yanchor 0.0
            ypos 0.908
            spacing 6

            # 页名（中式居中）
            text "[_cp_title]":
                size 15
                color jtext_sub
                xalign 0.5
                font "fonts/SourceHanSerifSC-Regular.otf"

            # 剧情强制提示语（journal_forced 调用时显示；空串不占位）
            if journal_forced_hint:
                text "[journal_forced_hint]":
                    size 14
                    color jtext_hi
                    xalign 0.5
                    font "fonts/SourceHanSerifSC-Regular.otf"
                    line_spacing 4

        # 操作按钮独立于页名和剧情提示；长提示也不会把关闭按钮挤出画面。
        hbox:
            xalign 0.81
            yalign 0.952
            spacing 12

            # 2026-09-18 修复：standalone（show overlay）模式必须有可见关闭按钮——
            #   只靠 ESC 玩家无从知晓如何合上；Hide 不打断宿主交互（按 journal_ovl tag）。
            # 2026-09-18 补搬：call 模式（journal_forced 剧情路径）同样显示——
            #   旧账任何模式都有「合上手帐」，call 模式 Return() 结束 call screen
            #   回剧本流；此前剧情模式下玩家只能盲按 ESC（漏搬项）。
            # 🔴 2026-09-18 修（主人实机报障「点合上手帐没反应、ESC 也退不出」）：
            #   真机探针 _dark_chapter_probe 实测（tools/_dark_chapter.log）：
            #       Hide 前: journal_ovl=True / notebook_3d_screen=True
            #       Hide 后: journal_ovl=True / notebook_3d_screen=True   ← 纹丝不动
            #       hide_screen(..., immediately=True) 后: 两者皆 False   ← 立刻生效
            #   根因：本屏是 **modal True + 顶层 timer**（screen 顶部 `timer 0.45
            #   repeat True action [Function(_journal_flip_timer_callback)]`）。
            #   timer 每个周期重新求值 screen，导致 Ren'Py 的**平滑移除**路径走不完，
            #   Hide 的 action 被下一帧的重建覆盖回去 —— 表现为"按钮点了没反应、
            #   modal 屏永远留在最上层，ESC/点击全被它吃掉"。
            #   ✅ 修法：standalone 分支改用 hide_screen(..., immediately=True)
            #   （立即从 screen_map 摘除，不走平滑移除），并把三个 tag 都清一遍，
            #   杜绝任何路径下的残留实例。
            #   ⛔ call 模式（_standalone=False）保持 Return()——那是剧本语义，
            #      必须正常返回 call screen，不能改成 hide。
            # 🔴 2026-10-12 加（主人裁定 方案A「接入新账」＋ 同日追加裁定「关掉抽屉要回到手帐」）：
            #   ⛔ 工具箱不是没有入口，是**入口只挂在旧账**
            #     （systems/notebook.rpy:920 `Show("toolbox_menu")`），而旧账在
            #     剧情推进中零可达 ⇒ 33 个子屏在正常游玩里整体够不着。本条把入口挂到
            #     **新账**（玩家实际用的这本）。
            #   🔴 曾遇 zorder 冲突：本屏 `zorder 200`（:949，为压过 quick_menu(100)
            #     而设），而工具箱原为 `zorder 100` ⇒ 同屏叠加时工具箱会被本屏
            #     （modal True ＋ 不透明）整个盖住＝入口是死的。
            #     v1 因此用「模式切换」（先摘手帐再开抽屉），
            #     ⚠️ 代价＝**关掉抽屉后回到剧情，而非回到手帐**（本次裁定要改掉的就是这点）。
            #   ✅ 现修法＝叠加（不做模式切换）：工具箱屏声明抬到 `zorder 250`
            #     （`systems/toolbox_menu.rpy`，检索 `zorder 250`），其 33 个子屏也一律
            #     `ShowTransient(..., _zorder=250)` ⇒ **手帐保持打开**、抽屉叠在其上，
            #     关抽屉（`Hide("toolbox_menu")`）即**原样回到手帐**（读到哪一页都不变）。
            #     SDK 实证：`renpy/display/screen.py:1373-1374`
            #       `if _zorder is None: _zorder = d.zorder`（显式 `_zorder` 覆盖屏体声明）；
            #     `renpy/common/00action_control.rpy:113-115`（Show 文档收 `_zorder`）／
            #     `:184-199`（ShowTransient → Show(..., _transient=True, **kwargs)）⇒ 两者皆支持。
            #   ⛔ 故本按钮两模式**同一个 action**（不再 `_journal_force_close()`、
            #     不再 `Return()`）：call 模式下 `call screen` 的交互不被中断，
            #     关掉抽屉后仍在手帐上。
            if d3_questionnaire_review_pending():
                textbutton "补看第三日问讯":
                    text_size 16
                    action Show("d3_questionnaire_review")

            if can_recompare_read_letters():
                textbutton "重读两封信":
                    text_size 16
                    action Show("recompare_read_letters")

            textbutton "抽屉":
                xalign 0.5
                padding (18, 6)
                text_size 16
                text_font _yyza_font("fonts/SourceHanSerifSC-Regular.otf")  # ⛔ 勿写裸字面量：会撞 check_my_text_style 的 NPC_RE 误报
                text_color jtext_sub
                text_hover_color jtext_hi
                background None
                hover_background Solid("#3a3530")
                action Function(renpy.show_screen, "toolbox_menu")

            textbutton "合上手帐":
                id "journal_close_button"
                xalign 0.5
                padding (22, 8)
                text_size 16
                text_font "fonts/SourceHanSerifSC-Regular.otf"
                text_color jtext_hi
                text_hover_color "#ffffff"
                background Solid(jgold)
                hover_background Solid("#d4b86a")
                action (Function(_journal_force_close) if _standalone else Return())

        # 🔴 2026-09-20 封面闭合态（对齐 HTML 原型「封面合上→点击翻开」）：
        #   整本书呈合上状态——封面朝上、四角花纹、书名大字、引言、署名、
        #   丝带垂下、书脊阴影；点击封面 → _journal_open() 翻开进入浏览态。
        #   ⛔ 必须画在 screen 末尾（后绘者盖先绘者）——闭合态时封面盖住浏览态，
        #     且封面按钮拦截全部点击（点任何位置=翻开）。


## ===========================================================================
## 页面内容渲染（复用组件）
## ===========================================================================
screen journal_page_content(page_data, side):
    # side: "left" | "right"
    
    
    # ⛔ 2026-09-22 对称修复：原左页 xpos 8 / 右页 xpos 615（＝背景起点，零偏移），
    #   导致左右页内容左边距差 8px（58 vs 50）、右边距差 3px（62 vs 65），
    #   视觉上右页内容被往书脊方向拉——主人报「错位」。
    #   修法：两页 frame 统一在各自页背景内居中——
    #     左页背景 610 → frame 590 → 偏移 (610-590)/2 = 10
    #     右页背景 615 → frame 590 → 偏移 (615-590)/2 = 12.5 → 取 13 → xpos 628
    #   结果：左页内容边距 60/60、右页 63/62（差 1px，背景宽差 5px 所致，不可消除）。
    $ xpos_val = 10 if side == "left" else 628
    $ xsize_val = 590
    $ ysize_val = 800
    $ pad_extra = 0

    frame:
        xpos xpos_val
        ypos 15
        xsize xsize_val
        ysize ysize_val
        background Solid("#00000000")
        # 🔴 2026-10-03 修复（主人再报「错位，不重合」· 截图像素级定位）：
        #   原写 padding (50, 60, 50, 60)——**Ren'Py frame padding 平移全部子元素**，
        #   而本框装饰层（内缘双金线 inset 14/22/30、四内角角花 inset 36）是按「贴
        #   frame 外缘」设计的（对齐 HTML inset:24px ＝ frame 偏移 10 + 线 inset 14），
        #   被 padding 一起推走 (50,60)：实测金线上缘距纸面顶 89px（应 29）、底金线
        #   **溢出纸面 15px**（60−45，画到书框底边上）、角花离页角 93px——即主人
        #   看到的「不重合」。装饰错位而内容（vbox 恰需该 padding 呼吸）看着正常，
        #   故潜伏至今。
        #   修法：frame padding 归零（装饰回到设计位），呼吸空间改由 vbox 显式
        #   ypos 60 承担——vbox xalign 0.5 在 590 宽 child area 内仍得 x=55，
        #   内容位置与修前逐像素一致（截图复核：卡片/标题零位移）。
        padding (0, 0)

        # 🔴 2026-09-20 每页内缘双金线框（对齐 HTML inset:24px：外粗金线+内细金线）
        #   ⛔ 必须画在 vbox 之前（底层）——内容在上、金线框在纸面边缘
        add Solid(jgold):
            xpos 14
            ypos 14
            xsize (xsize_val - 28)
            ysize (ysize_val - 28)
            alpha 0.30
        add Solid("#000000"):
            xpos 22
            ypos 22
            xsize (xsize_val - 44)
            ysize (ysize_val - 44)
            alpha 0.35
        add Solid(jgold):
            xpos 30
            ypos 30
            xsize (xsize_val - 60)
            ysize (ysize_val - 60)
            alpha 0.14

        # 🔴 2026-09-20 每页四内角角花（对齐 HTML .corner-orn 62×62 opacity .72）
        #   落在金线框内缘四角，半透明金色，与纸面融为一体
        if page_data.get("type") != "cover":
            # 🔴 2026-10-03 修复（第二层错位）：ur/dl/dr 原写 xpos (xsize_val-92) 配
            #   xanchor 1.0——「-92」是左边距 36＋角花宽 56 的**左锚公式**，再设右/下锚
            #   等于双重计算：右边距变 92、下边距变 92，而左/上是 36 ⇒ 三角与左上角
            #   不对称 56px。去掉三个 anchor（-92 公式自含宽度），四角统一 36px 边距，
            #   落在最内金线框（inset 30）内缘 6px 处——即设计注「落在金线框内缘四角」。
            add "images/ui/ui_orn_corner_ul.png":
                xpos 36
                ypos 36
                size (56, 56)
                alpha 0.72
            add "images/ui/ui_orn_corner_ur.png":
                xpos (xsize_val - 92)
                ypos 36
                size (56, 56)
                alpha 0.72
            add "images/ui/ui_orn_corner_dl.png":
                xpos 36
                ypos (ysize_val - 92)
                size (56, 56)
                alpha 0.72
            add "images/ui/ui_orn_corner_dr.png":
                xpos (xsize_val - 92)
                ypos (ysize_val - 92)
                size (56, 56)
                alpha 0.72

        vbox:
            spacing 16
            xsize 480
            ysize 640
            xalign 0.5   # ⛔ 2026-09-22：居中于内容区（原缺省 0.0＝左对齐，右侧留 10-15px 空洞）
            ypos 60      # 🔴 2026-10-03：frame padding 归零后，原 padding-top 60 的呼吸
                         #   空间由此显式承担——内容垂直位置与修前逐像素一致
            
            # 标题
            if page_data.get("type") == "cover":
                # 封面特殊布局
                null height 200
                text page_data.get("title", ""):
                    size 48
                    color jgold
                    xalign 0.5
                    text_align 0.5
                    font "fonts/SourceHanSerifSC-Regular.otf"
                    kerning 6
                    outlines [(3, "#3a2c14", 0, 0), (1, "#000000", 0, 0)]  # 提对比：双层描边
                null height 20
                text page_data.get("subtitle", ""):
                    size 20
                    color jtext_main
                    xalign 0.5
                    text_align 0.5
                    font "fonts/SourceHanSerifSC-Regular.otf"
                    outlines [(2, "#1a1418", 0, 0)]

            elif page_data.get("type") == "endpaper":
                # 封底（2026-09-20 对齐 HTML 原型 .back-mark）
                #   ⛔ 2026-10-15 修 Bug：原写在 vbox 里的 add/ypos 是死代码——vbox
                #     纵向布局会**忽略子节点 ypos**，位置由 null 撑高决定（与 cover
                #     分支同款姿势）；且 add logo 同时给 xsize+ysize 会**强制非等比
                #     拉伸**（原图约 520×248），只留 xsize 让引擎自然等比缩放。
                null height 180
                # Logo（水平居中靠 xalign 0.5；只给 xsize 保持等比）
                add "images/ui/ui_title_logo_gothic.png":
                    xalign 0.5
                    xsize 360
                    alpha 0.85
                null height 40
                # 「调查手账」文字（对齐 HTML letter-spacing .46em）
                text "调 查 手 账":
                    xalign 0.5
                    text_align 0.5
                    size 18
                    color "#8f6d32"
                    font "fonts/SourceHanSerifSC-Regular.otf"
                    kerning 8
            
            elif page_data.get("type") == "content":
                # 内容页布局
                if page_data.get("kicker"):
                    text page_data["kicker"]:
                        size 12
                        color jtext_sub
                        kerning 2
                        # 🔴 对齐 HTML kicker：letter-spacing .42em，用 kerning 模拟

                # 标题（G7 · 2026-09-18：icon 字段存在时标题左侧嵌 22px 图标）
                # 🔴 对齐 HTML 标题：26px font-weight 400 letter-spacing .14em
                hbox:
                    spacing 8
                    if page_data.get("icon"):
                        add Transform(page_data["icon"], xysize=(22, 22)) yalign 0.5
                    text page_data.get("title", ""):
                        size 26
                        color jtext_hi
                        font "fonts/SourceHanSerifSC-Regular.otf"
                        kerning 3
                        outlines [(2, "#1a1418", 0, 0)]  # 深色描边：标题在纸面上更清晰
                
                # 🔴 2026-09-20 标题下渐变金线（对齐 HTML .ch-title::after）
                #   用多条 Solid 叠加模拟 CSS linear-gradient：从左到右 alpha 0.5→0
                #   总宽 480px，分 12 段每段 40px，alpha 从 0.5 递减到 0.04
                null height 8
                hbox:
                    xalign 0.5
                    spacing 0
                    for _i in range(12):
                        $ _ga = max(0.04, 0.5 - _i * 0.04)
                        add Solid(jgold):
                            xsize 40
                            ysize 1
                            alpha _ga

                null height 4
                
                # 按日筛选条（仅线索页启用；⛔ 汉字序数标签不碰计数铁律）
                if page_data.get("filter_days"):
                    hbox:
                        spacing 5
                        textbutton "全部":
                            padding (7, 3)
                            text_size 13
                            text_font "fonts/SourceHanSerifSC-Regular.otf"
                            text_color (jtext_hi if journal_day_filter == -1 else jtext_sub)
                            background (Solid(jgold) if journal_day_filter == -1 else Solid("#241d15"))
                            hover_background Solid("#3d3220")
                            action SetVariable("journal_day_filter", -1)
                        for _d in range(0, 10):
                            textbutton CLUE_DAY_LABEL[_d]:
                                padding (7, 3)
                                text_size 13
                                text_font "fonts/SourceHanSerifSC-Regular.otf"
                                text_color (jtext_hi if journal_day_filter == _d else jtext_sub)
                                background (Solid(jgold) if journal_day_filter == _d else Solid("#241d15"))
                                hover_background Solid("#3d3220")
                                action SetVariable("journal_day_filter", _d)
                    null height 10
                
                # 按状态筛选条（仅线索页启用）
                if page_data.get("filter_status"):
                    hbox:
                        spacing 5
                        textbutton "全部":
                            padding (7, 3)
                            text_size 13
                            text_font "fonts/SourceHanSerifSC-Regular.otf"
                            text_color (jtext_hi if journal_status_filter == -1 else jtext_sub)
                            background (Solid(jgold) if journal_status_filter == -1 else Solid("#241d15"))
                            hover_background Solid("#3d3220")
                            action SetVariable("journal_status_filter", -1)
                        textbutton "未收集":
                            padding (7, 3)
                            text_size 13
                            text_font "fonts/SourceHanSerifSC-Regular.otf"
                            text_color (jtext_hi if journal_status_filter == 0 else jtext_sub)
                            background (Solid(jgold) if journal_status_filter == 0 else Solid("#241d15"))
                            hover_background Solid("#3d3220")
                            action SetVariable("journal_status_filter", 0)
                        textbutton "已收集":
                            padding (7, 3)
                            text_size 13
                            text_font "fonts/SourceHanSerifSC-Regular.otf"
                            text_color (jtext_hi if journal_status_filter == 1 else jtext_sub)
                            background (Solid(jgold) if journal_status_filter == 1 else Solid("#241d15"))
                            hover_background Solid("#3d3220")
                            action SetVariable("journal_status_filter", 1)
                    null height 10
                
                # 内容区（滚动）
                viewport:
                    xsize 480
                    ysize 400
                    mousewheel True
                    # ⛔ 滚动条已去（2026-09-18 主人裁定「不美观」）——像真书一样，内容超出用滚轮
                    draggable False  # ⛔ 2026-09-18：关闭拖拽，点击穿透到翻页热区（滚轮滚动不受影响）
                    
                    vbox:
                        spacing 12
                        for item in page_data.get("content", []):
                                if item["type"] == "para":
                                    text item["text"]:
                                        size 14
                                        color jtext_main
                                        line_spacing 8
                                        
                                elif item["type"] == "lead":
                                    text item["text"]:
                                        size 15
                                        color jtext_hi
                                        line_spacing 8
                                
                                elif item["type"] == "quote":
                                    text item["text"]:
                                        size 16
                                        color jtext_main
                                        italic True
                                        xalign 0.5
                                        text_align 0.5
                                
                                elif item["type"] == "roster":
                                    for person in item.get("items", []):
                                        hbox:
                                            spacing 8
                                            text "◆":
                                                size 14
                                                color jgold
                                            text person.get("name", ""):
                                                size 16
                                                color jtext_main
                                
                                elif item["type"] == "timeline":
                                    # 可视化时间轴：案件日节点 + 竖线 + 昼夜在场槽
                                    $ _t_idx = 0
                                    for _td in item.get("days", []):
                                        hbox:
                                            spacing 8
                                            # 节点 + 竖向连接线（fixed 叠放；真实 PNG 缩放正常）
                                            # ⛔ 竖线 xpos 36 在节点右侧（xpos 6-34 会被节点盖住，08:00 实测只露 14px）
                                            fixed:
                                                xsize 44
                                                ysize 40
                                                if _t_idx > 0:
                                                    add "images/ui/journal_timeline_line.png":
                                                        xsize 4
                                                        ysize 40
                                                        xpos 36
                                                add "images/ui/journal_node_day{}.png".format(_td["day"]):
                                                    xpos 6
                                                    ypos 6
                                            text _td["label"]:
                                                size 14
                                                color jtext_main
                                                yalign 0.5
                                            # 昼夜槽（在场=实线，缺/空=网点带）
                                            for _s, _present in enumerate(_td["slots"]):
                                                text ("昼" if _s == 0 else "夜"):
                                                    size 12
                                                    color jtext_sub
                                                    yalign 0.5
                                                if _present:
                                                    add "images/ui/journal_ts_day.png":
                                                        yalign 0.5
                                                else:
                                                    add "images/ui/journal_ts_empty.png":
                                                        yalign 0.5
                                        $ _t_idx += 1
                                
                                elif item["type"] == "graph":
                                    # Compute current graph only when this page is rendered.
                                    $ _g = _journal_graph_data()
                                    $ _gnodes = _g.get("nodes", [])
                                    $ _gedges = _g.get("edges", [])
                                    # ⛔ 2026-09-19 防重叠排布：缩放由布局函数按节点数算好
                                    $ _gsc = _g.get("scale", 1.0)
                                    if _gnodes:
                                        # 画布：边线 + 节点（固定定位；⛔ 坐标已 int）
                                        fixed:
                                            xsize 480
                                            ysize 300
                                            # 边（真实 PNG + Transform 缩放/旋转正常）
                                            for _e in _gedges:
                                                $ _e_a, _e_b, _e_mx, _e_my, _e_ln, _e_ang = _e
                                                add "images/ui/ui_graph_edge.png" at Transform(
                                                    anchor=(0.5, 0.5),
                                                    pos=(int(round(_e_mx)), int(round(_e_my))),
                                                    size=(int(round(_e_ln)), 8),
                                                    rotate=_e_ang,
                                                    alpha=0.55)
                                            # 节点（案件日配色资产；点击选中看详情）
                                            for _nd in _gnodes:
                                                $ _dl = _nd["day"] if _nd["day"] in range(0, 10) else 0
                                                $ _nx = int(round(_nd["x"]))
                                                $ _ny = int(round(_nd["y"]))
                                                imagebutton:
                                                    idle "images/ui/ui_graph_node_d{}_idle.png".format(_dl)
                                                    hover "images/ui/ui_graph_node_d{}_rel.png".format(_dl)
                                                    selected_idle "images/ui/ui_graph_node_d{}_sel.png".format(_dl)
                                                    selected_hover "images/ui/ui_graph_node_d{}_sel.png".format(_dl)
                                                    selected (journal_sel_node == _nd["cid"])
                                                    action SetVariable("journal_sel_node", _nd["cid"])
                                                    # ⛔ 2026-09-19 防重叠排布：卡 132×88（AI 羊皮纸
                                                    #   标签卡）经 Transform 按 _gsc 缩放、anchor 居中
                                                    #   落跑道位（旧手工 -66/-44 偏移随缩放失效，弃用）
                                                    at Transform(zoom=_gsc, anchor=(0.5, 0.5), pos=(_nx, _ny))
                                                    # hover 浮层（8.5.3 官方 Tooltip：悬停即显标题）
                                                    tooltip ("yyza_journal_graph", side, _nd["cid"])
                                                # ⛔ 2026-09-19 B3-lite（卡内叠印标题）：text 非交互、
                                                #   点击穿透到底下 imagebutton（后绘者盖先绘者）。
                                                #   ⛔ 复杂表达式先入 $ 变量（screen lexer 截断教训）。
                                                #   字号/截断长随缩放（14 卡 0.78 → 9 号字、8 字截断）。
                                                $ _gnmax = max(6, int(10 * _gsc))
                                                $ _gnt = _nd.get("title") or _nd["cid"]
                                                $ _gnt = _gnt if len(_gnt) <= _gnmax else _gnt[:_gnmax - 1] + "…"
                                                text _gnt:
                                                    pos (_nx, _ny)
                                                    xanchor 0.5
                                                    yanchor 0.5
                                                    size int(12 * _gsc)
                                                    color jtext_hi
                                                    font "fonts/SourceHanSerifSC-Regular.otf"
                                        # hover 浮层（tooltip 值非空即显示，优先级高于选中详情）
                                        $ _focus = GetTooltip()
                                        $ _hover_title = next((n.get("title") or n["cid"] for n in _gnodes if _focus == ("yyza_journal_graph", side, n["cid"])), None)
                                        if _hover_title:
                                            null height 6
                                            frame:
                                                background Solid("#2a2a20")
                                                padding (10, 6)
                                                xsize 460
                                                # ⛔ 2026-09-19 体检修复 A4：原带「〔hover〕」
                                                #   调试前缀，玩家可见；浮层只在悬停时出现，
                                                #   语境自明，前缀删除。
                                                text _hover_title:
                                                    size 13
                                                    color jtext_hi
                                                    font "fonts/SourceHanSerifSC-Regular.otf"
                                        # 选中节点详情（标题 + 文本；未选留白）
                                        $ _sel = None
                                        for _nd in _gnodes:
                                            if _nd["cid"] == journal_sel_node:
                                                $ _sel = _nd
                                        if _sel is not None:
                                            null height 8
                                            text _sel.get("title", ""):
                                                size 14
                                                color jtext_hi
                                                bold True
                                            text _sel.get("text", ""):
                                                size 12
                                                color jtext_sub
                                                line_spacing 4
                                        elif not _hover_title:
                                            text "点击节点查看关联线索详情":
                                                size 12
                                                color jtext_dim
                                
                                elif item["type"] == "diagrams":
                                    # 2026-10-01 P0-3 图解系统：图解列表 + 点击全屏查看
                                    $ _diagram_ids = item.get("diagram_ids", [])
                                    vbox:
                                        spacing 12
                                        for _did in _diagram_ids:
                                            $ _ddata = get_diagram_data(_did)
                                            $ _dtitle = _ddata.get("title", _did)
                                            $ _dthumb = _ddata.get("thumbnail", "")
                                            
                                            hbox:
                                                spacing 10
                                                
                                                # 缩略图
                                                if _dthumb:
                                                    button:
                                                        xysize (120, 90)
                                                        background Frame("#1a1612", 4, 4)
                                                        action Function(open_diagram_from_ui, _did)
                                                        add _dthumb:
                                                            fit "contain"
                                                            xalign 0.5
                                                            yalign 0.5
                                                
                                                # 标题和说明
                                                vbox:
                                                    spacing 4
                                                    textbutton "[_dtitle]":
                                                        text_size 18
                                                        text_color jtext_hi
                                                        text_hover_color jgold
                                                        action Function(open_diagram_from_ui, _did)
                                                    
                                                    text _ddata.get("description", ""):
                                                        size 13
                                                        color jtext_sub
                                                        xmaximum 320
                                
                                elif item["type"] == "clues":
                                    # 2026-09-18 旧账搬迁重构：渲染层改走 clue_rows_by_cat——
                                    #   · 含「（已抹）」占位行（M3 空缺标记：不可点、零文案泄露）
                                    #   · 点击条目 → journal_sel_clue 页内详情视图（标题◆ +
                                    #     正文 + 墨痕 + 追记）；未选时不出详情壳（零吸引）
                                    #   · 详情只在该条目所属页渲染（翻页离开自然收起，无需清理）
                                    $ _cat = item.get("cat", "")
                                    $ _rows = clue_rows_by_cat(_cat) if _cat else []
                                    $ _filtered_rows = _journal_filter_clue_rows(_rows, page_data, journal_day_filter, journal_status_filter)
                                    $ _page_cids = set(r["cid"] for r in _rows if not r["hidden"])
                                    if journal_sel_clue in _page_cids:
                                        ## ---- 详情视图（页内切换；旧账详情栏搬迁）----
                                        ## 2026-09-18 呈现补全：①包 ui_notebook_detail
                                        ##   羊皮底图（旧账详情栏同款 Frame 拉伸）；②正文
                                        ##   提到 15/24 号；③阅读文本接入
                                        ##   preferences.text_size_scale 字号缩放；④追记
                                        ##   接 serif_font("tracing") 手写衬线（旧账 EP01-S08 同款）。
                                        $ _s = preferences.text_size_scale
                                        $ _d = store.clue_meta.get(journal_sel_clue, {})
                                        $ _dt = _d.get("title", journal_sel_clue)
                                        $ _de = " 〔彩蛋〕" if _d.get("easter_egg", False) else ""
                                        $ _dm = "  {color=#8a7a5a}◆{/color}" if checker_mark(journal_sel_clue) else ""
                                        $ _dx = _d.get("text", "")
                                        # P6 关键词：数据源＝clue_meta（2026-10-11 起 add_clue 已拷贝）。
                                        #   顿号分隔，⛔ 不显示词数。
                                        $ _kws = _d.get("keywords", []) or []
                                        $ _kw_text = "、".join(_kws)
                                        frame:
                                            background Frame("images/ui/ui_notebook_detail.png", 12, 12, 12, 12)
                                            padding (14, 12)
                                            xfill True
                                            vbox:
                                                spacing 6
                                                # 2026-09-19 优化：条目快捷导航——恢复旧账双栏
                                                #   同屏的核心优势（不返回列表即可前后切换）。
                                                #   序列跟随按日筛选；sel 被筛选遮挡时防御归 0。
                                                #   ⛔ 箭头用中文「前/后」单字——几何符号（◂▶）
                                                #   有字形缺口风险（emoji 翻车前科），不冒险。
                                                $ _vis = [r["cid"] for r in _filtered_rows if not r["hidden"]]
                                                $ _n = len(_vis)
                                                $ _idx = _vis.index(journal_sel_clue) if journal_sel_clue in _vis else 0
                                                $ _prev_cid = _vis[(_idx - 1) % _n] if _n else journal_sel_clue
                                                $ _next_cid = _vis[(_idx + 1) % _n] if _n else journal_sel_clue
                                                # 2026-09-19 优化①：单条目页（_n<=1）隐藏导航——
                                                #   循环到自己是冗余装饰，零噪声
                                                if _n > 1 and journal_sel_clue in _vis:
                                                    hbox:
                                                        xalign 0.5
                                                        spacing 14
                                                        textbutton "前":
                                                            text_size 13
                                                            text_color jtext_sub
                                                            text_hover_color jgold
                                                            action SetVariable("journal_sel_clue", _prev_cid)
                                                        text " [_idx + 1] / [_n] ":
                                                            size 12
                                                            color jtext_dim
                                                        textbutton "后":
                                                            text_size 13
                                                            text_color jtext_sub
                                                            text_hover_color jgold
                                                            action SetVariable("journal_sel_clue", _next_cid)
                                                text "[_dt][_de][_dm]":
                                                    size int(24 * _s)
                                                    color jtext_hi
                                                    bold True
                                                text "[_dx]":
                                                    size int(15 * _s)
                                                    color jtext_main
                                                    line_spacing 6
                                                # ── 关键词（P6 词库式线索索引 · 2026-10-11 接通生产账）──
                                                #   旧账 `systems/notebook.rpy:886-897` 的渲染面搬来：
                                                #   该功能此前**只存在于调试旧账**（主菜单「◇ 手账（旧版·对比）」，
                                                #   注释载「打包前可整体移除」），生产玩家零感知；且底层
                                                #   `add_clue` 从不拷 keywords ⇒ 连旧账也恒空（双死）。
                                                #   2026-10-11 修：`flags.rpy:88-106` 补拷 keywords（数据通）
                                                #   ＋ 此处补生产渲染面（可达通）。
                                                #   ⛔ 零分母（C3）：只列词，⛔ 不出「已提取 N/M 个」。
                                                #   ⛔ 无词时不渲染整块（零吸引，不出空壳）。
                                                $ _kws = _d.get("keywords", []) or []
                                                if _kws:
                                                    null height 4
                                                    text "关键词：[_kw_text]":
                                                        size int(13 * _s)
                                                        color jtext_sub
                                                    # 提取反馈（同屏可见，⛔ 不弹提示、不计数）：
                                                    #   全部词已在词库中 → 只读「已记下」，⛔ 不重复追加。
                                                    $ _kw_done = all(kw in (getattr(store, "keyword_bank", []) or []) for kw in _kws)
                                                    if _kw_done:
                                                        text "（已记下）":
                                                            size int(12 * _s)
                                                            color jtext_dim
                                                    else:
                                                        textbutton "提取关键词":
                                                            text_size int(13 * _s)
                                                            text_color jgold
                                                            text_hover_color jtext_hi
                                                            # 🔴 2026-10-11 修：⛔ 不可直接 Function(extract_keywords, …)
                                                            #   —— 它首次提取返回非空 list，Ren'Py 约定 action 返回
                                                            #   非 None 即「结束当前交互」⇒ 手帐一按即关（四入口）
                                                            #   ／推进宿主对话（S 键 overlay）。改走吞返回值的 UI 包装。
                                                            action Function(extract_keywords_ui, journal_sel_clue)
                                                # ── source_trust 角标（Portopia 借鉴 §2.1 · 2026-10-10 P2）──
                                                #   2026-10-11：同款移植——原渲染面只在调试旧账
                                                #   （`systems/notebook.rpy:898-903`），生产账 0 命中；
                                                #   文档却记「✅ 已落 + 探针 T15 PASS」（探针测的是旧账）。
                                                #   ⛔ 纪律（约束 #9 · A.5）：不可点击、静默呈现、
                                                #   ⛔ 不显示「可信 N 条/存疑 M 条」；只读判定不写状态。
                                                $ _stm = source_trust_mark(journal_sel_clue)
                                                if _stm:
                                                    null height 4
                                                    text "[_stm] 来源存疑":
                                                        size int(13 * _s)
                                                        color jtext_dim
                                                # ── 墨痕（P0-B 矛盾捕捉：reached_layer 闸门；翻开前可点）──
                                                $ _under = _d.get("under")
                                                if _under and reached_layer() >= _d.get("ink_layer", 4):
                                                    if not ink_uncovered(journal_sel_clue):
                                                        textbutton "（此处有一道被涂去的墨痕）":
                                                            text_size int(14 * _s)
                                                            text_color jtext_dim
                                                            text_hover_color jgold
                                                            action Function(open_ink, journal_sel_clue)
                                                    else:
                                                        # 翻开后：被压住的那层字（暗色，与正文区分）
                                                        text "[_under]":
                                                            size int(15 * _s)
                                                            color "#6f6455"
                                                            line_spacing 4
                                                # ── 追记（C.3b：只写追问，按 max_layer_ever 显现）──
                                                $ _ann = visible_annotations(journal_sel_clue)
                                                if _ann:
                                                    null height 4
                                                    frame:
                                                        # 2026-09-18 补搬：入场动画（旧账详情栏同款
                                                        #   淡入＋升起，约 1 秒——「作者后来补的一行小字」）
                                                        at transform:
                                                            alpha 0.0
                                                            yoffset 8
                                                            easein 0.4 alpha 1.0
                                                            easeout 0.6 yoffset 0
                                                        background "#00000044"
                                                        padding (10, 6)
                                                        xfill True
                                                        vbox:
                                                            spacing 4
                                                            text "▪ 批注":
                                                                size int(12 * _s)
                                                                color jgold
                                                                font serif_font("tracing", _s)
                                                            for line in _ann:
                                                                text "[line]":
                                                                    size int(12 * _s)
                                                                    color jtext_main
                                                                    line_spacing 4
                                                                    font serif_font("tracing", _s)
                                                null height 4
                                                # ── 2026-10-03：对 U 谜团提问（海龟汤入口②）──
                                                # 仅 U 类线索详情显示：玩家对这条未解之物发问，
                                                # 系统只答 是/否/无关/无法回答（"无法回答"传达理性边界）。
                                                # category 由 add_clue fallback（cid[:1]）得 "U"。
                                                if _d.get("category") == "U" and journal_sel_clue in TURTLE_SOUPS:
                                                    textbutton "向它追问":
                                                        text_size int(12 * _s)
                                                        text_color jgold
                                                        text_hover_color jtext_hi
                                                        action Function(open_turtle_soup, journal_sel_clue)
                                                    null height 2
                                                textbutton "合上":
                                                    text_size 13
                                                    text_color jtext_sub
                                                    text_hover_color jtext_hi
                                                    action SetVariable("journal_sel_clue", None)
                                    else:
                                        ## ---- 列表视图 ----
                                        vbox:
                                            spacing 8
                                            $ _bk_rows = [] if _bk_blank else _filtered_rows
                                            for _row in _bk_rows:
                                                if _row["hidden"]:
                                                    # [M3 空缺标记] 占位行：不可点、不解释（空缺本身即叙事）
                                                    text "　（已抹）":
                                                        size 15
                                                        color jtext_dim
                                                else:
                                                    $ _rt = _row["title"]
                                                    $ _rmeta = store.clue_meta.get(_row["cid"], {})
                                                    $ _ree = " 〔彩蛋〕" if _rmeta.get("easter_egg", False) else ""
                                                    $ _rm = "  {color=#8a7a5a}◆{/color}" if checker_mark(_row["cid"]) else ""
                                                    # 🔴 2026-09-20 菱形◆子弹（对齐 HTML .dlist li::before）
                                                    #   HTML 用 6px 金色边框方块 rotate(45deg)；Ren'Py 用 ◆ 字符
                                                    # 🔴 2026-09-18：子弹颜色改按**线索类别**取（systems/clue_colors.rpy
                                                    #   唯一源）。此前四类一律 jgold，四色体系在正文里看不到；
                                                    #   现 H 红 / R 金 / U 绿 / A 靛蓝，与分色图例屏一致。
                                                    #   符号在色盲模式下取类别专属形（●◆▲◇），色相解耦。
                                                    hbox:
                                                        spacing 6
                                                        text (cb_sym(clue_cat_cbkey(_cat)) or "◆"):
                                                            size 10
                                                            color clue_cat_color(_cat)
                                                        textbutton "[_rt][_ree][_rm]":
                                                            text_size 15
                                                            text_color jtext_hi
                                                            text_hover_color jgold
                                                            action SetVariable("journal_sel_clue", _row["cid"])
                                            # 空位留白：不写"暂无"/"未解锁"（零吸引）
                                            # H 页签空态加一行极轻指引（旧账 2026-09-17 主人拍板同款）
                                            if _cat == "H" and not [r for r in _rows if not r["hidden"]]:
                                                text "（桌上还摊着两封信，去看看。）":
                                                    size 14
                                                    color jtext_sub
                                
                                if _bk_blank:
                                    # [P2-5 崩坏空间] 崩坏段的一次性展示态：这一页是空的
                                    #   ⛔ 纯渲染、零数据副作用；⛔ 不碰 hidden_clue_ids
                                    #   ⛔ 不与真机制「（已抹）」（R18／R13）混用语义
                                    for _i in (0, 1, 2):
                                        add Solid("#3a352c", xsize=420, ysize=1):
                                            xalign 0.5
                                    text "（这一页是空的。）":
                                        size 14
                                        color jtext_sub
                                        xalign 0.5
    
                                elif item["type"] == "chapters":
                                    # 2026-09-18 补搬：色盲 □ 标记（旧账 genealogy_screen
                                    #   同款 cb_label("square")——EP-02 · S05 结构容器标记；
                                    #   关闭时原样返回，与默认零差异）
                                    for ch in item.get("items", []):
                                        text cb_label("square", ch.get("name", "")):
                                            size 24
                                            color jtext_hi
                                            xalign 0.5
                                            text_align 0.5
    
                                elif item["type"] == "analysis":
                                    # ── 线索分析（旧账 analysis_screen 搬迁 · 书页内嵌）──
                                    # 碎片组合系统：选 2 条 H 类线索推理，成功揭示 R 类线索。
                                    # 交互函数 analysis_toggle_selection / analysis_confirm_combination
                                    # 留在 notebook.rpy（共享库不搬，旧账回退不受影响）；
                                    # store.analysis_selected / analysis_result 跨页持久（旧账同款）。
                                    # ⛔ 不带旧账 emoji（💡✅❌ 有字形缺口翻车前科，改纯文字）。
                                    if not hasattr(store, "analysis_selected"):
                                        $ store.analysis_selected = []
                                    if not hasattr(store, "analysis_result"):
                                        $ store.analysis_result = None
                                    $ _analysis_selection = analysis_visible_selection()
                                    $ _hints = get_combination_hints()
                                    if _hints:
                                        for _h in _hints:
                                            text _h.get("hint", ""):
                                                size 12
                                                color jgold
                                        null height 4
                                    text "选择两条相关线索进行推理：":
                                        size 14
                                        color jtext_main
                                    # ── 结果区（页首常驻，确认后立即入眼——2026-09-20 巡检修复）──
                                    # P7: 解包四元组 (success, r_cid, error_count, feedback)
                                    $ _res = analysis_visible_result()
                                    if _res:
                                        null height 4
                                        if _res[0]:  # 成功
                                            # 成功：显示揭示的 R 类线索（标题+原文）
                                            text "推理成功。":
                                                size 14
                                                color "#7fb87f"
                                            $ _rc = _res[1]
                                            text "[CLUE_COMBINATIONS[_rc]['title']]":
                                                size 16
                                                color jtext_hi
                                                bold True
                                            text "[CLUE_COMBINATIONS[_rc]['text']]":
                                                size 13
                                                color jtext_sub
                                                line_spacing 4
                                            null height 6
                                        elif len(_res) > 3 and _res[3]:  # P7: 部分正确，显示模糊反馈
                                            text "[_res[3]]":
                                                size 14
                                                color "#d4a84b"
                                            text "（再想想……）":
                                                size 12
                                                color "#8a7a5a"
                                            null height 6
                                        else:  # 失败
                                            text "推理失败——这两条线索似乎没有直接关联。":
                                                size 13
                                                color "#b87f7f"
                                            null height 6
                                    # ── 已选择行＋确认钮（与结果区同置顶——2026-09-20 巡检
                                    #   修复二：同根问题，列表一长按完两条勾就找不到确认按钮；
                                    #   旧账确认钮常驻视口外屏底，置顶对齐其语义）──
                                    if _analysis_selection:
                                        $ _sel_names = [store.clue_meta.get(c, {}).get("title", c) for c in _analysis_selection]
                                        $ _sel_titles = " ＋ ".join(_sel_names)
                                        text "已选择：[_sel_titles]":
                                            size 12
                                            color jgold
                                    if len(_analysis_selection) == 2:
                                        null height 2
                                        textbutton "确认推理":
                                            text_size 14
                                            text_color jtext_hi
                                            background Solid(jgold)
                                            action Function(analysis_confirm_combination)
                                    null height 8
                                    vbox:
                                        spacing 6
                                        for cid in clues_by_cat("H"):
                                            $ _meta = store.clue_meta.get(cid, {})
                                            $ _at = _meta.get("title", cid)
                                            $ _achk = "■ " if cid in _analysis_selection else "・ "
                                            textbutton "[_achk][_at]":
                                                text_size 13
                                                text_color jtext_hi
                                                text_hover_color jgold
                                                # 2026-09-18 真机探针修复后：函数内已
                                                # restart_interaction，action 无需再挂
                                                action Function(analysis_toggle_selection, cid)
                                            # 2026-09-18 补搬：线索正文小字（旧账
                                            #   analysis_screen 同款灰色正文——组合推理
                                            #   需要看内容，只给标题无法判断关联）
                                            if _meta.get("text"):
                                                text "[_meta['text']]":
                                                    size 12
                                                    color jtext_sub
                                                    line_spacing 3
                                    # （已选择行＋确认钮已置顶，见列表前——2026-09-20 巡检修复二）
    
                                elif item["type"] == "thought_log":
                                    # ── 我的推理（旧账 thought_log_screen 搬迁 · P0-A 推理痕迹）──
                                    # 铁律：零计数、零判对错、零引导文案——不写「共 N 次/成功 x 次」，
                                    # 玩家一开始不知道这笔迹的用途，终局翻回才意识到自己押错了什么。
                                    for rec in store.attempt_log:
                                        $ _t1 = store.clue_meta.get(rec["c1"], {}).get("title", rec["c1"])
                                        $ _t2 = store.clue_meta.get(rec["c2"], {}).get("title", rec["c2"])
                                        text "　[_t1] ＋ [_t2]":
                                            size 15
                                            color jtext_main
                                            line_spacing 6
    
                                elif item["type"] == "note_entry":
                                    # ── 追记（搬迁修复：visible_annotations 聚合）──
                                    # C.3b：只写追问、只增不减，按 max_layer_ever 显现。
                                    # 2026-09-18 呈现补全：字号缩放＋tracing 手写衬线
                                    #   （旧账 EP01-S08 同款）。
                                    # 2026-09-19 优化②：条目标题可点击——跳转对应线索详情
                                    #   （跨页联动：追记页读到追问 → 直达原线索上下文；
                                    #   目标页按 cid 前缀映射三主栏，_journal_jump_to 带翻页动画）
                                    # 🔴 2026-09-20 手记块样式（对齐 HTML .note）：
                                    #   左侧 2px 金色竖线 + 半透明金色渐变背景
                                    $ _s = preferences.text_size_scale
                                    $ _cat_pages = {"H": "案件线索", "R": "推理钥匙", "U": "未解之物"}
                                    for _ne in item.get("items", []):
                                        $ _tgt_title = _cat_pages.get(_ne["cid"][0], "案件线索")
                                        # 2026-10-15 自查修复（Bug#C）：原「2px 金竖线 frame」把
                                        #   内容 vbox 夹进 2px 宽容器（文字 wrap 到不可见），且
                                        #   frame 收双子节点（vbox＋null）触发 Fixed 不堆叠——
                                        #   真机截图实证追记条目全部消失只剩竖线。改 hbox 结构：
                                        #   竖线降为独立装饰元素（add Solid）＋内容列并排（间距 8），
                                        #   渐变条 8×56=448px 适配书页视口（原 72 会溢出 480 宽）。
                                        hbox:
                                            spacing 8
                                            add Solid(jgold):
                                                xsize 2
                                                ysize 60
                                            vbox:
                                                spacing 3
                                                xfill True
                                                # 渐变背景：8 条 Solid 从 alpha 0.08 递减到 0
                                                hbox:
                                                    spacing 0
                                                    xalign 0.0
                                                    for _gi in range(8):
                                                        $ _galpha = max(0.01, 0.08 - _gi * 0.01)
                                                        add Solid(jgold):
                                                            xsize 56
                                                            ysize 1
                                                            alpha _galpha
                                                if _ne.get("plain"):
                                                    # 🔴 2026-10-11（bug②）非线索条目（如「我的走法」）
                                                    #   没有对应线索详情页 ⇒ 只读标题、⛔ 不做跳转
                                                    #   （否则点下去是「点了没反应」的死交互）。
                                                    text _ne["title"]:
                                                        size int(14 * _s)
                                                        color jtext_hi
                                                else:
                                                    textbutton _ne["title"]:
                                                        text_size int(14 * _s)
                                                        text_color jtext_hi
                                                        text_hover_color jgold
                                                        # ⛔ 页码解析走 _journal_jump_to_title 全局函数
                                                        #   （子 screen 作用域无 pages，v23 NameError 实证）
                                                        action Function(_journal_jump_to_note_clue, _tgt_title, _ne["cid"])
                                                for _line in _ne["lines"]:
                                                    text "[_line]":
                                                        size int(13 * _s)
                                                        color jtext_main
                                                        line_spacing 4
                                                        font serif_font("tracing", _s)
                                        null height 6
    
                                elif item["type"] == "keyword_entry":
                                    # ── 词条（P6 词库式线索索引 · 2026-10-11 补生产消费端）──
                                    #   玩家从线索详情「提取关键词」累积的词（store.keyword_bank）。
                                    #   ⛔ 零分母（C3）：只列词，⛔ 不出「共 N 个」「已提取 N 条」。
                                    #   ⛔ 不标每个词的来源线索——词已脱离原语境，标注来源
                                    #      ＝替玩家把线索串起来（系统不得代劳推理 · 宪法）。
                                    #   ⛔ 空词库时整页不存在（页构造侧已拦，此处仅防御）。
                                    $ _kw_words = item.get("words", []) or []
                                    if _kw_words:
                                        text "从线索里摘出的词":
                                            size 12
                                            color jtext_sub
                                        null height 6
                                        # 行式排布（每行 3 词）：⛔ 不用 grid——本项目已有
                                        #   「grid 4×2 与词项数不匹配 ⇒ 显示即崩」前科
                                        #   （systems/fill_blank_puzzle.rpy:313 注释）。
                                        for _r in range(0, len(_kw_words), 3):
                                            hbox:
                                                spacing 8
                                                for _w in _kw_words[_r:_r + 3]:
                                                    frame:
                                                        background "#00000033"
                                                        padding (8, 4)
                                                        text "[_w]":
                                                            size 14
                                                            color jtext_main
                                        null height 8

                                elif item["type"] == "profile_card":
                                    # ── 人物图鉴相册页（旧账 characters_screen 搬迁 · 相册式）──
                                    # helper 全部复用 characters.rpy（sorted_met_chars 家族）；
                                    # 立绘态/剪影态与旧账一致（hover 提亮不搬——书页静态，无动画铁律）。
                                    $ _pc = item.get("cid")
                                    $ _prev = char_is_revelled(_pc)
                                    $ _ppid = char_portrait_id(_pc)
                                    $ _pop = char_outline_path(_pc)
                                    $ _pblurb = char_blurb(_pc)
                                    $ _pfull = char_full_name(_pc)
                                    $ _prole = char_meta(_pc)[1]
                                    hbox:
                                        spacing 16
                                        # 左：立绘／剪影框（等比适配，防拉伸变形）
                                        frame:
                                            xsize 168
                                            ysize 168
                                            background "#0a0908"
                                            xalign 0.5
                                            yalign 0.5
                                            if _prev:
                                                add char_fit_portrait(_ppid, 150):
                                                    xalign 0.5
                                                    yalign 0.5
                                            else:
                                                add char_fit_silhouette(_ppid, _pop, 150):
                                                    xalign 0.5
                                                    yalign 0.5
                                        # 右：全名 + 定位语 + 简介（字号分级对齐旧账图鉴；
                                        #   2026-09-18 呈现补全：全名接 serif_font("normal")
                                        #   ＋字号缩放——旧账 characters_screen 345 行同款）
                                        $ _ps = preferences.text_size_scale
                                        vbox:
                                            spacing 6
                                            yalign 0.5
                                            text "[_pfull]":
                                                size int(20 * _ps)
                                                color jtext_hi
                                                bold True
                                                font serif_font("normal", _ps)
                                            text "[_prole]":
                                                size 13
                                                color jgold
                                            text "[_pblurb]":
                                                size 13
                                                color jtext_main
                                                line_spacing 5
    
                                elif item["type"] == "profile_page":
                                    # ── 档案（旧账 profile 页签搬迁 · C-4 · P1）──
                                    # 心理倾向 + 追记深度行 + 作者笔记（get_player_profile 在 gallery.rpy）
                                    $ _pt, _ptn, _pnotes, _pml, _pw, _pe = get_player_profile()
                                    text "心理倾向":
                                        size 12
                                        color jtext_sub
                                    hbox:
                                        spacing 8
                                        text cb_sym(_pt):
                                            size 22
                                            color jgold
                                        text "[_ptn]":
                                            size 18
                                            color jtext_hi
                                    text "你已经在 [_pml] 个地方留下脚印":
                                        size 11
                                        color jtext_sub
                                    null height 10
                                    text "留在边页的字":
                                        size 12
                                        color jtext_sub
                                    if _pnotes:
                                        for _nid, _ntext in _pnotes:
                                            text "[_ntext]":
                                                size 13
                                                color jtext_main
                                                line_spacing 5
                                    else:
                                        text "——（通关后，这里会留下什么。）":
                                            size 13
                                            color jtext_dim

                                    # ── 场景重看（推理逆向 #1 · 三重编码索引 · P1）──
                                    #   入口：手帐档案页签 → 场景重看屏（三旋钮）。
                                    #   ⛔ 三条硬纪律（§1.5）：不显示「还剩 N 段未解锁」、
                                    #      组合失败静默、剪影→认人本轮不做。
                                    #   入口按钮只显示「重看」，⛔ 不给计数/分母（C3）。
                                    null height 12
                                    text "重看旧景":
                                        size 12
                                        color jtext_sub
                                    textbutton "指定组合，重看那时的光景":
                                        text_color jgold
                                        text_size 14
                                        action Function(renpy.show_screen, "scene_replay_screen")

                                elif item["type"] == "mr_recon_list":
                                    # ── 记忆重构（DLC 3 · M4 · 排序列表，书页内嵌）──
                                    # 与「线索分析」同模式：交互函数留在
                                    # screens/memory_reconstruction_ui.rpy（共享库不搬），
                                    # 页内只负责列表呈现。点条目 → mr_open_panel 置
                                    # store.mr_viewing，再 Show memory_recon_panel
                                    # （modal 全屏覆盖，不依赖书页布局）。
                                    #
                                    # ⛔ M4 四条契约（本页是渲染面，逐条自检）：
                                    #   ① 内容只走 mr_fragment_lines（返回值连 id 都不给）
                                    #   ② 提交只走 mr_try_arrange_lines（判定逻辑一处不改）
                                    #   ③ ⛔ 禁渲染 id / anchor / src / difficulty 数值
                                    #      （含 ◆ 符号替身——09-22 已修）/ concordance
                                    #   ④ 展示序用 mr_list_ids（数据序，数据层已打乱），
                                    #      不得按 ID 字母序排序（F1<F2<F3 即真值序）
                                    #
                                    # 零分母：不显「可重构 N 段」「已排 x/y 片」；
                                    # 未完成项只给 hint（C.3b 只问不答），
                                    # 已完成项给 derivation（现象层并置事实）。
                                    $ _s = preferences.text_size_scale
                                    for _sid in mr_list_ids():
                                        $ _cfg = MEMORY_SCENARIOS.get(_sid, {})
                                        $ _is_done = _sid in completed_memory_scenarios
                                        $ _icon = "✓" if _is_done else "○"
                                        $ _icon_col = "#7fb87f" if _is_done else jtext_sub
                                        $ _bg = "#1c1610" if not _is_done else "#1a1c14"
                                        $ _hbg = "#2b2318" if not _is_done else "#2a2c24"
                                        button:
                                            xfill True
                                            background Solid(_bg)
                                            hover_background Solid(_hbg)
                                            action [Function(mr_open_panel, _sid),
                                                    Function(renpy.show_screen, "memory_recon_panel")]
                                            padding (16, 10)
                                            vbox:
                                                spacing 4
                                                hbox:
                                                    spacing 10
                                                    text _icon:
                                                        size int(20 * _s)
                                                        color _icon_col
                                                    text _cfg.get("name", "???"):
                                                        size int(18 * _s)
                                                        color jtext_hi
                                                        bold True
                                                        font serif_font("normal", _s)
                                                text (mr_derivation(_sid) if _is_done else mr_hint(_sid)):
                                                    size int(12 * _s)
                                                    color jtext_sub
                                                    line_spacing 4
                                                text ("次序已归位" if _is_done else "可重构"):
                                                    size 11
                                                    color (jgold if _is_done else jtext_dim)
                                        null height 8
    
                                elif item["type"] == "rt_retrial_list":
                                    # ── 重审（DLC · 重审列表，书页内嵌）──
                                    # 与「记忆重构」同模式：交互函数留在
                                    # screens/retrial_consume.rpy（共享库不搬），
                                    # 页内只负责列表呈现。点条目 → rt_open_panel 置
                                    # store.rt_viewing，再 Show retrial_panel
                                    # （modal 全屏覆盖，不依赖书页布局）。
                                    #
                                    # 二周目隐式门控：rt_available_ids() 仅返回
                                    # week_lock≥2 + 前置齐的单元（一周目为空）。
                                    #
                                    # 零分母：不显「可重审 N 段」；
                                    # 未完成项只给 targets_text（现象层），
                                    # 已完成项只标「已重审」。
                                    $ _s = preferences.text_size_scale
                                    for _uid in (rt_available_ids() or []):
                                        $ _done = rt_is_completed(_uid)
                                        $ _name = rt_display_name(_uid)
                                        $ _targets = rt_targets_text(_uid) or []
                                        $ _icon = "✓" if _done else "○"
                                        $ _icon_col = "#7fb87f" if _done else jtext_sub
                                        $ _bg = "#1c1610" if not _done else "#1a1c14"
                                        $ _hbg = "#2b2318" if not _done else "#2a2c24"
                                        button:
                                            xfill True
                                            background Solid(_bg)
                                            hover_background Solid(_hbg)
                                            action ([Function(rt_open_panel, _uid),
                                                    Function(renpy.show_screen, "retrial_panel")]
                                                    if not _done else NullAction())
                                            padding (16, 10)
                                            vbox:
                                                spacing 4
                                                hbox:
                                                    spacing 10
                                                    text _icon:
                                                        size int(20 * _s)
                                                        color _icon_col
                                                    text _name:
                                                        size int(18 * _s)
                                                        color jtext_hi
                                                        bold True
                                                        font serif_font("normal", _s)
                                                if not _done and _targets:
                                                    text _targets[0]:
                                                        size int(12 * _s)
                                                        color jtext_sub
                                                        line_spacing 4
                                                text ("已重审" if _done else "可重审"):
                                                    size 11
                                                    color (jgold if _done else jtext_dim)
                                        null height 8
    
                                elif item["type"] == "hc_caught_list":
                                    # ── 矛盾捕捉（P3-3 · 已捕捉列表，书页内嵌 · 2026-10 E 轮）──
                                    # 零分母：只列已捕捉（不显 N/7、不显等级统计）；
                                    # 纯读（NullAction）——捕捉动作在各案矛盾检测点。
                                    # 形状通道：图标「◆」与 ✓/○ 形状可区分（不靠色）。
                                    $ _s = preferences.text_size_scale
                                    for _hid in item.get("ids", []):
                                        $ _hc = HIDDEN_CONTRADICTIONS.get(_hid, {})
                                        button:
                                            xfill True
                                            background Solid("#1c1610")
                                            hover_background Solid("#2b2318")
                                            action NullAction()
                                            padding (16, 10)
                                            vbox:
                                                spacing 4
                                                hbox:
                                                    spacing 10
                                                    text "◆":
                                                        size int(20 * _s)
                                                        color jtext_sub
                                                    text _hc.get("title", "???"):
                                                        size int(18 * _s)
                                                        color jtext_hi
                                                        bold True
                                                        font serif_font("normal", _s)
                                                text _hc.get("description", ""):
                                                    size int(12 * _s)
                                                    color jtext_sub
                                                    line_spacing 4
                                                text "已捕捉":
                                                    size 11
                                                    color jgold
                                        null height 8
    
                                elif item["type"] == "rc_chain_list":
                                    # ── 推理链（DLC 1 · 排序列表，书页内嵌 · 2026-09-22 迁挂）──
                                    # 与「记忆重构」同模式：交互函数留在
                                    # screens/reasoning_chain_ui.rpy（共享库不搬），
                                    # 页内只负责列表呈现。点条目 → rc_open 置
                                    # store.rc_viewing，再 Show reasoning_chain_panel
                                    # （modal 全屏覆盖，不依赖书页布局）。
                                    #
                                    # 列表逻辑逐行照搬旧账 notebook.rpy:428-499：
                                    #   可推理在前（rc_available_ids），已完成在后
                                    #   （completed_reasoning_chains ∩ REASONING_CHAINS，
                                    #   过滤已下架链 ID）。⛔ 空态兜底不可省——
                                    #   rc_has_any() 只判集合非空，不保证 rc_show 非空
                                    #   （completed 里全是下架 ID 时会判 True 而列表为空）。
                                    #
                                    # 零分母（沿用旧账同款红线）：不显「可推理 N 条」；
                                    # 未完成项只给 hint（C.3b 只问不答），
                                    # 已完成项只标「已收纳于推理链」——结论在面板内
                                    # 按 done 态才揭示，列表页不剧透。
                                    $ _s = preferences.text_size_scale
                                    python:
                                        _rc_avail = rc_available_ids()
                                        _rc_done = sorted(c for c in completed_reasoning_chains
                                                          if c in REASONING_CHAINS)
                                        _rc_show = _rc_avail + [c for c in _rc_done
                                                                 if c not in _rc_avail]
                                    for chain_id in _rc_show:
                                        $ _cd = REASONING_CHAINS.get(chain_id, {})
                                        $ _rc_is_done = (chain_id in completed_reasoning_chains)
                                        $ _rc_icon = "✓" if _rc_is_done else "○"
                                        $ _rc_icon_col = "#7fb87f" if _rc_is_done else jtext_sub
                                        $ _rc_bg = "#1c1610" if not _rc_is_done else "#1a1c14"
                                        $ _rc_hbg = "#2b2318" if not _rc_is_done else "#2a2c24"
                                        button:
                                            xfill True
                                            background Solid(_rc_bg)
                                            hover_background Solid(_rc_hbg)
                                            action [Function(rc_open, chain_id),
                                                    Function(renpy.show_screen, "reasoning_chain_panel")]
                                            padding (16, 10)
                                            vbox:
                                                spacing 4
                                                hbox:
                                                    spacing 10
                                                    text _rc_icon:
                                                        size int(20 * _s)
                                                        color _rc_icon_col
                                                    text _cd.get("name", "???"):
                                                        size int(18 * _s)
                                                        color jtext_hi
                                                        bold True
                                                        font serif_font("normal", _s)
                                                text _cd.get("hint", ""):
                                                    size int(12 * _s)
                                                    color jtext_sub
                                                    line_spacing 4
                                                text ("已收纳于推理链" if _rc_is_done else "可推理"):
                                                    size 11
                                                    color (jgold if _rc_is_done else jtext_dim)
                                        null height 8
                                    if not _rc_show:
                                        text "——（此处留白，等线索连成一线。）":
                                            size 13
                                            color jtext_dim
    
                                elif item["type"] == "attribution_graph_entry":
                                    # 文件25玩家关系图：完整矩阵由独立 modal screen 呈现。
                                    $ _s = preferences.text_size_scale
                                    button:
                                        xfill True
                                        background Solid("#1c1610")
                                        hover_background Solid("#2b2318")
                                        padding (16, 12)
                                        action Function(renpy.show_screen, "attribution_matrix_player", _as_overlay=True)
                                        vbox:
                                            spacing 4
                                            text "嫁祸关系图":
                                                size int(18 * _s)
                                                color jtext_hi
                                                bold True
                                            text "查看已发现的方向关系与历史记录。":
                                                size int(12 * _s)
                                                color jtext_sub
                                            text "打开":
                                                size 11
                                                color jgold
    
                                elif item["type"] == "meta_hint_block":
                                    # 元层提示「这一环，嫌疑落在谁身」（W1 方向格投影 · 文件26）
                                    # ⚠️ 零剧透：⛔ 不显示嫁祸主体；⛔ 不用 ? 占位；
                                    #    ⛔ 反误读脚注强制常驻且用降调色。
                                    # ⛔ 显示门未过时整块不出现（不是空块）——见 systems/meta_hint.rpy
                                    $ _s = preferences.text_size_scale
                                    if mh_block_visible():
                                        vbox:
                                            xfill True
                                            spacing 6
                                            null height 4
                                            for _mhrow in mh_rows_for_render():
                                                if _mhrow["kind"] == "title":
                                                    text _mhrow["text"]:
                                                        size int(18 * _s)
                                                        color jtext_hi
                                                        bold True
                                                elif _mhrow["kind"] == "level":
                                                    text _mhrow["text"]:
                                                        size int(12 * _s)
                                                        color jtext_sub
                                                elif _mhrow["kind"] == "cell":
                                                    text _mhrow["text"]:
                                                        size int(15 * _s)
                                                        color _mhrow["color"]
                                                        bold _mhrow["strong"]
                                                elif _mhrow["kind"] == "notice":
                                                    # ⛔ 禁止性信息，⛔ 不得用亮色（规格 §6.5）
                                                    text _mhrow["text"]:
                                                        size int(11 * _s)
                                                        color _mhrow["color"]
                                            null height 4
    
                                elif item["type"] == "co_conspiracy_entry":
                                    # 文件11.3共犯潜力（§6.9.2.1）：对称上三角矩阵。
                                    $ _s = preferences.text_size_scale
                                    button:
                                        xfill True
                                        background Solid("#1c1610")
                                        hover_background Solid("#2b2318")
                                        padding (16, 12)
                                        action Function(renpy.show_screen, "co_conspiracy_player", _as_overlay=True)
                                        vbox:
                                            spacing 4
                                            text "共犯潜力矩阵":
                                                size int(18 * _s)
                                                color jtext_hi
                                                bold True
                                            text "查看谁能和谁搭伙做凶手（对称·上三角）。":
                                                size int(12 * _s)
                                                color jtext_sub
                                            text "打开":
                                                size 11
                                                color jgold
    
                                elif item["type"] == "unit2d_entry":
                                    # 文件22.3逐单元二维矩阵（§6.9.2.2）：7张矩阵。
                                    $ _s = preferences.text_size_scale
                                    button:
                                        xfill True
                                        background Solid("#1c1610")
                                        hover_background Solid("#2b2318")
                                        padding (16, 12)
                                        action Function(renpy.show_screen, "unit_2d_matrices_player", _as_overlay=True)
                                        vbox:
                                            spacing 4
                                            text "共犯可行性矩阵":
                                                size int(18 * _s)
                                                color jtext_hi
                                                bold True
                                            text "按单元查看双人共犯可行性（7张·对角线+上三角）。":
                                                size int(12 * _s)
                                                color jtext_sub
                                            text "打开":
                                                size 11
                                                color jgold
    
                                elif item["type"] == "unit_combo_entry":
                                    # 文件22.8/22.9共犯穷举组合：二人/三人/四人组。
                                    $ _s = preferences.text_size_scale
                                    button:
                                        xfill True
                                        background Solid("#1c1610")
                                        hover_background Solid("#2b2318")
                                        padding (16, 12)
                                        action Function(renpy.show_screen, "unit_combinations_player", _as_overlay=True)
                                        vbox:
                                            spacing 4
                                            text "共犯穷举组合":
                                                size int(18 * _s)
                                                color jtext_hi
                                                bold True
                                            text "穷举所有共犯组合（二人12组·三人3组·四人12组）。":
                                                size int(12 * _s)
                                                color jtext_sub
                                            text "打开":
                                                size 11
                                                color jgold
    
                                elif item["type"] == "coverage_entry":
                                    # 你的归因（玩家侧覆盖率 · 2026-10-07 重做）
                                    #   ⛔ 只给玩家侧数据；不显示真解 / 层号 / 分母。
                                    $ _s = preferences.text_size_scale
                                    button:
                                        xfill True
                                        background Solid("#1c1610")
                                        hover_background Solid("#2b2318")
                                        padding (16, 12)
                                        action Function(renpy.show_screen, "coverage_matrix_player", _as_overlay=True)
                                        vbox:
                                            spacing 4
                                            text "你的归因":
                                                size int(18 * _s)
                                                color jtext_hi
                                                bold True
                                            text "你一路读下来，说通了七个单元里的几个。":
                                                size int(12 * _s)
                                                color jtext_sub
                                            text "打开":
                                                size 11
                                                color jgold
    
                                elif item["type"] == "hs_entry":
                                    # ── 解答假设（手帐新玩法 · 2026-09-29 接入）──
                                    # 与「推理链」同模式：交互函数留在
                                    # systems/hypothesis_system.rpy ＋
                                    # screens/hypothesis_ui.rpy（共享库不搬），
                                    # 页内只放入口卡。点按 → Show hypothesis_panel
                                    # （modal 覆盖层，zorder 250，不依赖书页布局）。
                                    # 零分母：页内不显卡数（列表在面板内）。
                                    $ _s = preferences.text_size_scale
                                    button:
                                        xfill True
                                        background Solid("#1c1610")
                                        hover_background Solid("#2b2318")
                                        action Function(renpy.show_screen, "hypothesis_panel")
                                        padding (16, 10)
                                        vbox:
                                            spacing 4
                                            text "解答假设":
                                                size int(18 * _s)
                                                color jtext_hi
                                                bold True
                                                font serif_font("normal", _s)
                                            text "（把想过的解答写下来，再用证据去撞它。）":
                                                size int(12 * _s)
                                                color jtext_sub
                                                line_spacing 4
                                            text "翻开":
                                                size 11
                                                color jgold


## ===========================================================================
## ATL 翻页动画（2D 拟3D · 纸页叶片 xzoom 卷曲翻过）
## ---------------------------------------------------------------------------
## 机制：翻页时显示一张真实扫描纸页 PNG，从书脊处 xzoom 展开 → 盖满页面
##       → ATL function 回调切页（视觉无跳变）→ 继续向另一侧卷曲淡出。
##       journal_dir 决定方向：1=下一页（向右翻） -1=上一页（向左翻）。
##       零轮询零回调（function 语句是 ATL 内嵌一次调用），规避坑⑧。
## 🔴 2026-10-03 优化：复用单一 transform 实例，减少 ATL 解析开销
##       移除 on show 重建，改用参数化 transform 直接复用。
## ===========================================================================
# 叶片动画基础 transform（复用单一实例）
transform flip_leaf_base(dir):
    # ⛔ Ren'Py 8.5.3 ATL 块内 if 分支解析不稳定——用表达式，勿改回块分支
    # ⛔ 切页在 _journal_start_flip 里预完成，叶片只承担视觉遮挡；复位由 timer 管
    #     on show 每次 journal_flipping=True 时 add 重建触发动画
    on show:
        xanchor (1.0 if dir == -1 else 0.0)
        xpos 615
        yanchor 0.0
        ypos 0
        xzoom 0.0
        alpha 0.0
        linear 0.22 xzoom 1.0 alpha 0.95
        linear 0.22:
            xzoom 0.0
            xoffset (300 if dir == 1 else -300)
            alpha 0.0

# 预创建两个方向的 transform 实例（避免每次翻页重建）
transform flip_leaf_right():
    flip_leaf_base(1)

transform flip_leaf_left():
    flip_leaf_base(-1)
