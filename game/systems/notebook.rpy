# ============================================================================
# systems/notebook.rpy —— 手帐（H / R / U / 时间轴）＋ 谱系图 ＋ 终局画面
# ----------------------------------------------------------------------------
# 归属：engineering-lead（UI 逻辑层）；视觉资产由 art-director 后补（本轮 Placeholder）。
# 依据：design/系统UX规格_手帐_倒带_空白时间.md（§1 手帐 / §3 时间轴页 / §4 谱系图 / §5 终局）
#
# ★ 铁律 A：不出现任何**数字分母**（共 N 层 / 结局 x/y / 还有 N 个 / 未解 x/y）。
# ★ 铁律 B：不出现**系统腔提示**（"未解锁" / "进度不足" / "你似乎还有什么没调查"）。
# ★ U 栏：**不显示总数、条数、计数、红点、角标、音效**（第六层共犯感的守点）。
# ★ 追记：只写"追问"、只增不减，按 persistent.max_layer_ever 显现（真相圣经 C.3b）。
# ★ 时间轴页：常驻（4 个页签之一）但**零吸引**——不提示、不高亮、不自动展开（UX §3.6）。
# ★ 本轮为"最小可读视图"：只保证"文本 + 交互逻辑"跑通，视觉留待美术。
# init offset = -1
# ============================================================================
init offset = -1

## ---- 章名（暗章用；只列已解锁章名，空位留白）----
define LAYER_NAMES = {
    1: "被演出的现场",
    2: "状况构筑",
    3: "比拟杀人",
    4: "安娜斯塔西亚",
    5: "主谋",
}

## ---- 线索页签图标（G7 · 2026-09-18 接入）----
## v4.3 定稿：AI 厚涂重绘管线（锚点=程序化 v3 稿），48px 源落 icon_clue_{h,r,u}.png，
## 20px 显示版由页签 button+hbox 直引路径 add（⛔ 不走 {image}——基线飘起＋折行已实测
## 弃用，勿改回；2026-10-21 清理同批弃用的 _16 死声明与孤儿文件，归档 assets_archive）。
## 14px 版供新手账书签（声明在 notebook_3d.rpy），24px 为登记在案的备用件。

## 页签按钮样式（G7 接线：button+hbox 图文混排）——hover 前缀机制依赖此命名：
## button hover 时，样式名以按钮样式为前缀的 child 自动切 hover_ 变体。
style nb_tab_btn is button:
    xpadding 0
    ypadding 0
style nb_tab_btn_text is text:
    color "#cdbfa0"
    size 22
style hover_nb_tab_btn_text is nb_tab_btn_text:
    color "#f3e2bc"



## DAY_EVENTS 的中文 location → ESTATE_PLACES 英文键。
##   走廊(1F)/(2F) 同属 corridor；会客室/楼梯平台不在 ESTATE_PLACES ⇒ 归入 corridor（主馆动线）。
##   ⚠️ 键＝DAY_EVENTS 实际取值（已 grep 全域）；漏映射的 location 不进视图②，不猜测。
define NOTEBOOK_LOC2PLACE = {
    "门厅": "hall",
    "走廊(1F)": "corridor_1f",
    "走廊(2F)": "corridor",
    "会客室": "reception_room",
    "楼梯平台": "stair_landing",
    "伊都房间": "ito_room",
    "有马房间": "arima_room",
    "日纱房": "hisae_room",
    "夕颜房间": "yugao_room",
    "畝傍房间": "unebi_room",
    "静马房间": "shizuma_room",
    "香月房间": "kozuki_room",
    "麦卡托房间": "makkato_room",
    "储藏室": "storage_room",
    "入殓所": "ossuary",
    "地狱之门": "hellgate",
    "礼拜堂": "chapel",
    "湖": "lakeboat",
}

## 地点索引可引用地图外的真实场景，独立键只服务手帐，不开放地图节点。
define NOTEBOOK_INDEX_EXTRA_NAMES = {
    "corridor_1f": "走廊(1F)",
    "reception_room": "会客室",
    "stair_landing": "楼梯平台",
    "yugao_room": "夕颜房间",
    "unebi_room": "畝傍房间",
    "shizuma_room": "静马房间",
    "kozuki_room": "香月房间",
    "makkato_room": "麦卡托房间",
}

## INVESTIGATION_SITES 英文 site 键 → ESTATE_PLACES 英文键（两表同名者恒等，异名者显式映射）。
define NOTEBOOK_SITE2PLACE = {
    "hellgate": "hellgate",
    "ito_room": "ito_room",
    "hisae_room": "hisae_room",
    "arima_room": "arima_room",
    "ossuary": "ossuary",
    "raven_tower": "raven_tower",
    "greenhouse": "greenhouse",
    "rose_pergola": "rose_pergola",
    "storage": "storage_room",
    "lake_boat": "lakeboat",
    "makkato_room": "makkato_room",
    "estate_hall": "hall",
    "estate_corridor": "corridor",
    "estate_chapel": "chapel",
}

init python:

    def reached_layer():
        """已达章 = 单稿 layer 与 跨稿 max_layer_ever 的较大者（暗章判定用）。"""
        return max(current_layer(), getattr(persistent, "max_layer_ever", 0))

    def clues_by_cat(cat):
        """按类别取线索（保持获取顺序）。供 UI 渲染；不向 UI 暴露计数。"""
        return [c for c in store.clue_order
                if store.clue_meta.get(c, {}).get("category") == cat]

    def clue_rows_by_cat(cat):
        """按类别取条目行（含可见+隐藏占位）。供手帐左栏渲染（P4 挂点①·空缺标记）。

        返回：[{cid, hidden, title}]
        · 隐藏占位**插在原 cid 位置**（不 append 到末尾）——空缺本身即叙事
        · 铁律（M3 空缺视觉）：不写 cid、不写原标题、不解释"被抹"；
          只给一行占位「（已抹）」——把「空缺」本身交给玩家读。
        · 与 clues_by_cat 的差别仅在 hidden 占位；调用方可继续用 clues_by_cat
          做纯可见列表（如谱系图/N4 关系分析等不需看到空缺的逻辑）。

        删除位置是相对于当时尚未隐藏的列表记录的。逆序补回带位置的
        条目，避免连续删除相邻线索时同一索引覆盖前一个占位。
        旧档缺失或越界的位置在末尾显示，不改变现有条目的顺序。
        """
        visible_ids = list(store.clue_order)
        visible_set = set(visible_ids)
        positions = getattr(store, "hidden_clue_positions", {}) or {}
        hidden_ids = getattr(store, "hidden_clue_ids", ()) or ()
        # hidden_clue_ids retains removal order; positions-only old saves use
        # the insertion order of that mapping. A currently visible item wins.
        hidden_order = [
            cid for cid in dict.fromkeys(list(hidden_ids) + list(positions))
            if cid not in visible_set
        ]
        entries = [(cid, False) for cid in visible_ids]
        fallback = set()
        for cid in reversed(hidden_order):
            pos = positions.get(cid)
            if type(pos) is int and 0 <= pos <= len(entries):
                entries.insert(pos, (cid, True))
            else:
                fallback.add(cid)
        entries.extend((cid, True) for cid in hidden_order if cid in fallback)
        rows = []
        for cid, hidden in entries:
            meta = store.clue_meta.get(cid, {})
            if meta.get("category") == cat:
                rows.append({"cid": cid, "hidden": hidden,
                             "title": "" if hidden else meta.get("title", cid)})
        return rows

    # ------------------------------------------------------------------
    # 时间轴页数据模型（2026-09-15 G-02：写死占位 → 数据驱动）
    # ------------------------------------------------------------------
    # 依据：design/系统UX规格_手帐_倒带_空白时间.md §3.5 / §3.6
    #   · 时间轴页 = 各日动线；在场画实线，空白画空带（区分靠纹理/线型，不靠颜色）
    #   · 零吸引：不提示、不高亮、不标"?"/"未知"、无计数、绝不自动展开
    #   · 页脚「第二位见证者：—」固定，不随进度变化
    # 铁律：本页任何数字（含"第 N 天"的天数）都不参与推理——天数只是日期标签，
    #   真正被玩家"数"出来的是 6:6:0（6 案 / 6 空白 / 0 第二证人），系统绝不替他说出。
    # 埋点契约：剧本在每起命案的关键时刻调用 add_timeline_mark(day, slot, present)
    #   （幂等；day=1-7，slot=0 昼 / 1 夜，present=我在场）。未埋点 = 空带视图，
    #   正是规格允许的初始态（"空白处只画空带"），不撒谎、不诱导。
    TIMELINE_DAYS = [1, 3, 4, 5, 6, 7]      # 六案日（占位同款；与圣经 F.5 六案对照，埋点时核对）
    TIMELINE_SLOTS = 2                       # 每日常规两时段：0=昼 / 1=夜
    # ⛔ 2026-09-15 修正：原用 █/░（U+2588/U+2591），fontTools 实测
    #   2026-09-15 字形轮：旧精简版缺 ─ 字形（渲染为空白，真机从未显示过实线）；换官方全量 CN Regular 后 ─ 恢复显示（手帐分隔线首次可见，视觉变化点）。
    #   改用 ■（U+25A0 实心方块，在场实线感）与 ・（U+30FB 中点，网点空带）。
    TIMELINE_PRESENT = "■■■■■■"              # 在场：连续实块（实线）
    TIMELINE_ABSENT = "・・・・・・"            # 缺席/空白：网点空带（纹理区分）

    def add_timeline_mark(day, slot, present):
        """记录一天某一时段的在场状态（时间轴页数据；幂等）。

        参数：day 1-7；slot 0=昼/1=夜；present True=我在场 / False=缺席。
        ⛔ 只记录不判定、不做任何提示（零吸引铁律）；U11「时间轴上的空白」
        的解锁与判定走既有线索链路，本函数不碰。
        """
        marks = getattr(store, "timeline_marks", None)
        if marks is None:
            store.timeline_marks = {}
            marks = store.timeline_marks
        d = marks.setdefault(day, {})
        d[slot] = bool(present)

    def notebook_timeline_limit():
        """Latest safe day in this save, not in the profile's play history."""
        day = getattr(store, "saved_story_day", None)
        if day is None:
            titles = ("第一日", "第二日", "第三日", "第四日", "第五日", "第六日", "第七日")
            title = getattr(store, "current_chapter", None)
            day = titles.index(title) + 1 if title in titles else 1
        day = min(7, max(1, int(day or 1)))
        # This clue is awarded after the last reveal recorded in Day 8.
        # It also unlocks the recap for existing saves without migration.
        if day == 7 and has("H_奎因签名权"):
            return 8
        return day

    # These specific rows describe case facts only after the scene reveals
    # them. The clock values are stable DAY_EVENTS keys, not the story clock.
    # A row's own clue_ref is its authoritative reveal gate; this table adds
    # gates for scene beats that have no dedicated clue_ref.
    NOTEBOOK_TIMELINE_REVEALS = {
        1: {"11:20": "H01", "14:20": "H20"},
        3: {"11:00": "H08", "12:20": "H08", "12:30": "H08"},
        4: {"07:10": "H09", "07:30": "H09", "08:00": "H09",
            "14:00": "H10"},
        # The event table dates the lecture to Day 5; the story awards R05
        # later. Never reveal these rows on a branch that skipped that scene.
        5: {"09:30": "H10", "14:00": "R05", "18:30": "H11"},
        6: {"07:00": "H60", "07:40": "H12", "08:00": "H60",
            "08:30": "H60", "09:30": "H60"},
        7: {"08:30": "H13", "08:40": "H13", "09:00": "H13",
            "09:30": "H14", "10:00": "H15"},
    }

    def notebook_timeline_revealed_rows(day):
        """Return visible timeline rows with stable original indices."""
        gates = NOTEBOOK_TIMELINE_REVEALS.get(day, {})
        visible = []
        for i, row in enumerate(tl_day_events(day)):
            if not isinstance(row, dict):
                continue
            # Clue-linked facts must follow their own clue. The table above is
            # only a fallback for scene rows without a dedicated clue_ref.
            gate = row.get("clue_ref") or gates.get(row.get("time"))
            if not gate or has(gate):
                visible.append((i, row))
        return visible

    def notebook_timeline_actor_visible():
        """A previous ending must not turn an older first-run save into NG+."""
        return (getattr(store, "week_count", 1) or 1) >= 2

    def timeline_row(day):
        """渲染一天的行文本：'第 N 天　[时段带]　[时段带]'。
        在场=实线带，无记录或缺席=空带。不写"?"、不标"未知"、无计数。"""
        marks = getattr(store, "timeline_marks", None) or {}
        d = marks.get(day, {}) or {}
        segs = []
        for s in range(TIMELINE_SLOTS):
            segs.append(TIMELINE_PRESENT if d.get(s) else TIMELINE_ABSENT)
        return "第 %d 天　%s" % (day, "　".join(segs))

    def visible_annotations(cid):
        """追记：只增不减，按 max_layer_ever 显现（真相圣经 C.3b / UX §1.3）。

        2026-09-16（P0-B）：合并两个来源显现——
          · CLUE_ANNOTATIONS（data/clues.rpy define 基线，编译期定稿）
          · runtime_annotations（store 运行时表，append_annotation() 写入；M2 落地）
        两者都按 layer 阈值过滤，合并后按层序排；纪律 C.3b：只写追问。

        P9（2026-10-04）：支持三元组 (layer, text, unlock_meta)：
          · unlock_meta=None/空 → 无解锁条件（与旧二元组等价）
          · unlock_meta="Hxx" → 需 has("Hxx") 才显示
          · unlock_meta=["Hxx","Hyy"] → 全部满足才显示
          · 未满足时静默跳过（不提示、不计数）

        🔴 2026-10-10：手帐"H 条目重访追记"已移除（B-1b 拍板砍系统报账腔：
           "你已在此地查过"＝系统对玩家说话，铁律 3 违规；B-1b 现象重读改走
           勘验屏重读旁白 §2.6，不落手帐）。本函数只保留 CLUE_ANNOTATIONS
           （编译期定稿）＋ runtime_annotations（M2）双来源。
        """
        lv = getattr(persistent, "max_layer_ever", 0)
        merged = list(CLUE_ANNOTATIONS.get(cid, []))
        merged += list(getattr(store, "runtime_annotations", {}).get(cid, []) or [])

        _result = []
        for _entry in sorted(merged, key=lambda x: x[0]):
            _thr = _entry[0]
            if _thr > lv:
                continue
            # P9：三元组 (thr, text, unlock_meta) 或二元组 (thr, text)
            _text = _entry[1]
            _unlock = _entry[2] if len(_entry) > 2 else None
            if _unlock:
                # 支持字符串或列表
                _req = _unlock if isinstance(_unlock, (list, tuple)) else [_unlock]
                if not all(has(_h) for _h in _req):
                    continue  # 条件未满足，静默跳过
            _result.append(_text)

        return _result

    def source_trust_mark(cid):
        """source_trust 角标（Portopia 借鉴 §2.1 · 2026-10-10 P2）。

        返回角标字符串（""＝无角标）：
          suspect      → "◌"（来源存疑：卡片左下角淡色扣）
          compromised  → "◉"（来源已被玩家读过 P-P5/P5-b 解卡：角标加深一档）
          verified/缺省 → ""（无角标）

        ⛔ 纪律（约束 #9 · A.5）：角标不可点击；不显示"可信 N 条/存疑 M 条"；
           静默呈现，不弹提示。只读判定，不写任何状态。
        """
        _st = (store.clue_meta.get(cid, {}) or {}).get("source_trust", "verified")
        if _st == "compromised":
            return "◉"
        if _st == "suspect":
            return "◌"
        return ""

    def get_visible_relations():
        """关系类线索（N4 身份组装输入；UX 规格 S10 · R3 悬置项，2026-09-15 补齐）。

        输入：手帐已收集的 H 类（人物 / 关系）线索。
        返回：[{ cid, title, text, relations }]；relations 为关联目标 cid 列表（可空）。
        铁律：不暴露计数 / 数字分母；无数据留白返回空列表（调用方留白处理）。
        ⛔ 只读，不写任何状态；N4 判定仍走 sm_route("N4_ACCUSE")，本 helper 仅供 UI 取数。

        🔴 2026-09-18 裁定（主人拍板）：**层闸门（layer > max_layer_ever 过滤）已删除**。
        原因：① `layer` 字段全库无任何写入方（add_clue 只落 title/text/category/silent，
        CLUES 亦无此字段）→ 闸门恒 `thr=0 ≤ lv` 全部放行，是**空转死代码**；
        ② 设计上「**收集即披露**」——clue_order 的写入时序就是披露时序，再按推理层
        隐藏**已收集**的线索只会造成「捡到又消失」的困惑；
        ③ 需要「先藏后显」的场景已有正路：`add_ink`（墨痕，ink_layer 门控）／
        `hide_clue`（「（已抹）」占位）／`visible_annotations`（追记按层显现）。
        若将来确实要按层过滤，请先在 CLUES 补权威 layer 字段并让 add_clue 落库，再恢复闸门。
        """
        out = []
        for cid in store.clue_order:
            m = store.clue_meta.get(cid, {})
            if m.get("category") != "H":
                continue
            out.append({
                "cid": cid,
                "title": m.get("title", cid),
                "text": m.get("text", ""),
                # 2026-09-17 线索图 v1：relations 合并 CLUE_RELATIONS 边表（H↔H 无向，
                #   双向去重；CLUES 条目内自带 relations 字段则并集）
                "relations": sorted(set(list(m.get("relations", []) or []) + list(CLUE_RELATIONS.get(cid, [])))),
            })
        return out

    # ------------------------------------------------------------------
    # #5 两视图（E-3/E-4 · 2026-11-03 主人「按你建议做」=A1+B1）
    #   视图①「线索清单」＝只排已掌握、彻底无序号（E-4）
    #   视图②「地点索引」＝以英文 place 键为主键（E-3，主键=ESTATE_PLACES）
    # 数据面（只读，⛔ 不写 collected / clue_order / timeline_marks）：
    #   · INVESTIGATION_SITES（data/investigation_sites.rpy）：英文 site 键 → 热点投放线索
    #   · DAY_EVENTS（data/timeline_events.rpy）：中文 location + clue_ref
    #   两源并集归到地图或手帐专属地点键；未覆盖地点静默跳过。
    # ------------------------------------------------------------------


    def notebook_mastered_clues():
        """已掌握线索列表（视图①数据源）。按 clue_order 披露序返回，彻底无序号。
        只读；返回 [{cid,title,text,cat}]。⛔ 不暴露计数（零分母），页头也不带数字。"""
        out = []
        for cid in store.clue_order:
            m = store.clue_meta.get(cid, {})
            out.append({
                "cid": cid,
                "title": m.get("title", cid),
                "text": m.get("text", ""),
                "cat": m.get("category", ""),
            })
        return out

    def notebook_place_name(pid):
        """地图已有地点沿用正式名称，其余地点使用手帐专属名称。"""
        return (ESTATE_PLACES.get(pid) or {}).get("name") or NOTEBOOK_INDEX_EXTRA_NAMES.get(pid, "")

    def notebook_place_groups():
        """已掌握线索按 ESTATE_PLACES 英文键归组（视图②数据源）。
        返回 [(place_id, [已掌握 clue 条目…])]，地图地点在前，随后列手帐专属场景；空组静默跳过。
        只读；只列 clue_order 内已掌握者；未覆盖地点的线索不进任何组（零分母，不说出缺口）。"""
        mastered = set(store.clue_order)
        bucket = {}
        # 来源一：INVESTIGATION_SITES 热点投放线索
        for _sid, _site in INVESTIGATION_SITES.items():
            _pid = NOTEBOOK_SITE2PLACE.get(_sid)
            if not _pid:
                continue
            for _hs in (_site.get("hotspots") or []):
                for _key in ("clue_id", "result_clue"):
                    _cid = _hs.get(_key)
                    if isinstance(_cid, str) and _cid in mastered:
                        if (_sid, _cid) == ("makkato_room", "R08"):
                            # The story can award this same ID elsewhere. It is
                            # room evidence only if the journal has that source.
                            _room_clues = (getattr(store, "investigation_collected", {}) or {}).get(_sid) or ()
                            _room_seen = getattr(store, "notebook_r08_room_seen", False) or _cid in _room_clues
                            if not _room_seen and store.clue_meta.get(_cid, {}).get("title") != _hs.get("title"):
                                continue
                        bucket.setdefault(_pid, set()).add(_cid)
        # 时间轴来源复用底表的日期和场景揭示限制，不为未来事件提前标注地点。
        for _d in range(1, notebook_timeline_limit() + 1):
            for _, _ev in notebook_timeline_revealed_rows(_d):
                _pid = NOTEBOOK_LOC2PLACE.get(_ev.get("location", ""))
                _cid = _ev.get("clue_ref")
                if _pid and isinstance(_cid, str) and _cid in mastered:
                    bucket.setdefault(_pid, set()).add(_cid)
        # 地图地点保持原顺序，随后列只在手帐索引登记的真实地点。
        out = []
        for _pid in list(ESTATE_PLACES) + list(NOTEBOOK_INDEX_EXTRA_NAMES):
            _ids = bucket.get(_pid)
            if not _ids:
                continue
            _items = []
            for _cid in _ids:
                _m = store.clue_meta.get(_cid, {})
                _items.append({
                    "cid": _cid,
                    "title": _m.get("title", _cid),
                    "cat": _m.get("category", ""),
                })
            _items.sort(key=lambda x: store.clue_order.index(x["cid"]))
            out.append((_pid, _items))
        return out


## ===========================================================================
## 手帐主界面（4 页签：案件线索 / 推理钥匙 / 未解之物 / 时间轴）
## ===========================================================================
screen notebook_screen(initial_tab="H", initial_sel=None):

    tag menu
    # 2026-09-18 修复（主人报障「点一下就进游戏」）：modal False → True。
    #   原 overlay 语义下点击手帐空白会穿透到 say → 对话被误推进；
    #   modal True 后手帐期间点击全部被拦截，关闭只走 ESC / 合上按钮。
    modal True

    default tab = initial_tab   # H / R / U / timeline（2026-09-15：加参，剧本可直达指定页；默认 H 向后兼容）
    default sel = initial_sel   # 2026-09-16：加参供截图探针直达详情（生产不传＝None，行为不变）

    ## 2026-09-17：ESC 键关闭手帐（非阻塞叠加时 Return() 无效，改用 Hide／renpy.hide_screen）
    ## 🔴 2026-10-03：原注释写 `HideScreen`——**Ren'Py 无此名**（只有 class Hide）。
    ##   该错误名曾在 screens.rpy quick_menu 引发 NameError 崩溃，故注释一并更正。
    key "K_ESCAPE" action Function(renpy.hide_screen, "notebook_screen")

    add Solid("#060504cc")
    frame:
        xalign 0.5
        yalign 0.5
        xsize 1180
        ysize 720
        background "images/ui/ui_notebook_panel.png"   # UI切图

        # 🔴 2026-09-20 内缘双金线框（对齐 HTML inset:20px：外粗金线+内细金线）
        #   画在 vbox 之前（底层），内容在上、金线框在纸面边缘
        add Solid("#b8924a"):
            xpos 20
            ypos 20
            xsize 1140
            ysize 680
            alpha 0.38
        add Solid("#000000"):
            xpos 28
            ypos 28
            xsize 1124
            ysize 664
            alpha 0.40
        add Solid("#b8924a"):
            xpos 36
            ypos 36
            xsize 1108
            ysize 648
            alpha 0.16

        vbox:
            spacing 12
            xoffset 68
            yoffset 68
            xsize 1044
            ysize 584

            # ── 页签：三主栏 + 时间轴（第 4 页常驻）──
            # EP-02 · S04：色盲模式开启时，页签文字前叠加符号
            #   案件线索=●(primary) 推理钥匙=◆(secondary) 未解之物=▲(tertiary) 时间轴=○(neutral)
            #   关闭时 cb_label 原样返回，页签与默认零差异。
            # 2026-09-18 G7 线索图标接入（主人拍板 v4.3）：H/R/U 三页签文字前嵌 20px
            #   图标（{image} 行内渲染）。图标本身即形状通道（🔍/🔑/?），这三处
            #   ADR-006 色盲符号（●◆▲）不再由 cb_label 叠加——形状信息只增不减，
            #   且避免 118px 页签内「符号+图标+文字」溢出；时间轴/人物页签仍走 cb_label。
            # ⛔ 2026-09-17「页签方框重叠」根因（读 Ren'Py 8.5.3 源码确认）：
            #   renpy/display/im.py ImageBase.render(w,h,st,at) 直接返回缓存的自然尺寸
            #   render、完全忽略 w/h —— 裸字符串 background 恒按切图自然尺寸 240×56 出图，
            #   页签框向右溢出 122px 压住相邻页签（框宽 240 > 节距 130）。
            #   renpy/display/layout.py Window.render 注释原文：
            #     "The background should render at exactly the requested size.
            #      (That is, be a Frame or a Solid)."
            #   → 必须包 Frame() 才会拉伸到按钮框。borders 10 = 切图双框线所在带
            #     (竖线 x=2/7 与 x=232/237、横线 y=2/8 与 y=47/53)，保 1px 线宽与斜角，
            #     只压中间纯色填充。ysize 56 = 切图设计高度，纵向零失真。
            hbox:
                spacing 12
                button:
                    style "nb_tab_btn"
                    action SetScreenVariable("tab", "H")
                    xsize 118
                    ysize 56
                    background Frame("images/ui/ui_notebook_tab_idle.png", 10, 10, 10, 10)
                    hover_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)
                    selected_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)   # UI切图
                    hbox:
                        spacing 4
                        xalign 0.5
                        yalign 0.5
                        add "images/ui/icons/icon_clue_h_20.png" yalign 0.5
                        text "案件线索" style "nb_tab_btn_text"
                button:
                    style "nb_tab_btn"
                    action SetScreenVariable("tab", "R")
                    xsize 118
                    ysize 56
                    background Frame("images/ui/ui_notebook_tab_idle.png", 10, 10, 10, 10)
                    hover_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)
                    selected_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)   # UI切图
                    hbox:
                        spacing 4
                        xalign 0.5
                        yalign 0.5
                        add "images/ui/icons/icon_clue_r_20.png" yalign 0.5
                        text "推理钥匙" style "nb_tab_btn_text"
                button:
                    style "nb_tab_btn"
                    action SetScreenVariable("tab", "U")
                    xsize 118
                    ysize 56
                    background Frame("images/ui/ui_notebook_tab_idle.png", 10, 10, 10, 10)
                    hover_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)
                    selected_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)   # UI切图
                    hbox:
                        spacing 4
                        xalign 0.5
                        yalign 0.5
                        add "images/ui/icons/icon_clue_u_20.png" yalign 0.5
                        text "未解之物" style "nb_tab_btn_text"
                textbutton cb_label("neutral", "时间轴")   action SetScreenVariable("tab", "timeline"):
                    xsize 118
                    ysize 56
                    text_size 22
                    text_xalign 0.5
                    text_color "#cdbfa0"
                    background Frame("images/ui/ui_notebook_tab_idle.png", 10, 10, 10, 10)
                    hover_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)
                    selected_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)   # UI切图
                    text_hover_color "#f3e2bc"
                # 第 5 页签：人物（人物图鉴；依 design/系统UX规格_人物图鉴_20260915.md v1.1）
                #   色盲模式下 cb_label 用 □ 前缀（结构容器标记）；未出现角色完全不出现在页签内容里
                textbutton cb_label("square", "人物")   action SetScreenVariable("tab", "chars"):
                    xsize 118
                    ysize 56
                    text_size 22
                    text_xalign 0.5
                    text_color "#cdbfa0"
                    background Frame("images/ui/ui_notebook_tab_idle.png", 10, 10, 10, 10)
                    hover_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)
                    selected_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)   # UI切图
                    text_hover_color "#f3e2bc"
                # 第 6 按钮：分析线索（碎片组合系统；依 design/线索推理系统_设计方案_20260915.md）
                # 第 6 页签：玩家档案（C-4 · P1）
                #   色盲模式用 △ warning 符号（审判/警示标记）
                textbutton cb_label("warning", "档案") action SetScreenVariable("tab", "profile"):
                    xsize 118
                    ysize 56
                    text_size 22
                    text_xalign 0.5
                    text_color "#cdbfa0"
                    background Frame("images/ui/ui_notebook_tab_idle.png", 10, 10, 10, 10)
                    hover_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)
                    selected_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)
                    text_hover_color "#f3e2bc"
                # 第 7 页签：推理链（DLC 功能，2026-09-21）
                #   色盲模式用 □ square 符号（结构容器标记；cb_label 无 diamond 键）
                #   仅当存在可推理或已完成的推理链时出现（零吸引）
                if rc_has_any():
                    textbutton cb_label("square", "推理链") action SetScreenVariable("tab", "reasoning"):
                        xsize 118
                        ysize 56
                        text_size 22
                        text_xalign 0.5
                        text_color "#cdbfa0"
                        background Frame("images/ui/ui_notebook_tab_idle.png", 10, 10, 10, 10)
                        hover_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)
                        selected_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)
                        text_hover_color "#f3e2bc"
                # 第 7.5 页签：线索关联（P5 功能，2026-10-04）
                #   玩家自由建立线索之间的关联；persistent 跨存档保留
                #   始终可见（零分母：不依赖任何前置条件）
                null width 8
                textbutton cb_label("square", "关联") action Show("notebook_link_editor"):
                    xsize 80
                    ysize 56
                    text_size 22
                    text_xalign 0.5
                    text_color "#cdbfa0"
                    background Frame("images/ui/ui_notebook_tab_idle.png", 10, 10, 10, 10)
                    hover_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)
                    selected_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)
                    text_hover_color "#f3e2bc"
                # 第 8 页签：逻辑课堂（DLC 功能，2026-12-19）
                #   解锁过第0课才出现（零吸引）；讲义无角色，随时可查
                if persistent.logic_lesson_unlocked > 0:
                    null width 8
                    textbutton cb_label("square", "逻辑课堂") action SetScreenVariable("tab", "logic"):
                        xsize 118
                        ysize 56
                        text_size 22
                        text_xalign 0.5
                        text_color "#cdbfa0"
                        background Frame("images/ui/ui_notebook_tab_idle.png", 10, 10, 10, 10)
                        hover_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)
                        selected_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)
                        text_hover_color "#f3e2bc"
                #   仅在至少有一条 H 类线索时显示
                #   ⛔ 2026-09-17：去掉 🔍 emoji（字形缺口渲染空白框，页签栏曾出现
                #     不明暗色空框）——纯文字「分析线索」
                if can_analyze():
                    null width 8
                    textbutton "分析线索":
                        # ⛔ 2026-09-15 修复说明：call_screen 会开启新交互 → 在 say
                        #    进行中抛「Cannot start an interaction...」。
                        # ⛔ 2026-09-18 再修复：原「先 hide notebook 再 call_screen」
                        #    combo 在 say 交互内仍会抛 mid-interaction——call 不可用。
                        #    改纯 overlay（hide + show 均非阻塞，不中断宿主交互）。
                        action [Function(renpy.hide_screen, "notebook_screen"),
                                Function(renpy.show_screen, "analysis_screen")]
                        xsize 118
                        ysize 56
                        text_size 22
                        text_xalign 0.5
                        text_color "#f3e2bc"
                        background Frame("images/ui/ui_notebook_tab_idle.png", 10, 10, 10, 10)
                        hover_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)
                        text_hover_color "#ffffff"
                # 「我的推理」草稿页（P0-A 推理痕迹；有组合尝试留痕才出现——零吸引）
                if hasattr(store, "attempt_log") and store.attempt_log:
                    null width 8
                    textbutton "我的推理":
                        # ✅ 同上：hide + show 双非阻塞 overlay（2026-09-18 由
                        #    hide + call_screen 改为本式，防 mid-interaction 异常）
                        action [Function(renpy.hide_screen, "notebook_screen"),
                                Function(renpy.show_screen, "thought_log_screen")]
                        xsize 118
                        ysize 56
                        text_size 22
                        text_xalign 0.5
                        text_color "#f3e2bc"
                        background Frame("images/ui/ui_notebook_tab_idle.png", 10, 10, 10, 10)
                        hover_background Frame("images/ui/ui_notebook_tab_sel.png", 10, 10, 10, 10)
                        text_hover_color "#ffffff"

            null height 6

            if tab == "timeline":
                # ── D4 · A3 视图 A/B 切换（P0-2 §4.1）──
                # 视图 A＝动线图（F.6② 原样保留）；视图 B＝当日行动参照底表
                # ⛔ 公平性（§4.3）：默认视图 A，⛔ 系统不主动提示切到底表
                # ⛔ 不重排页签（09-17 页签方框重叠根因）；切换按钮在内容区内
                default _tl_view = "A"    # A=动线图, B=底表, C=全案时序
                default _tl_day = 1
                # Derive from the live screen selection so navigation and rollback agree.
                $ _tl_limit = notebook_timeline_limit()
                $ _tl_visible_day = min(_tl_day, _tl_limit)
                # 🆕 视图 C 专用（2026-10-09 Part D）：
                #   · _tl_c_allday 默认 True＝全日浏览（全案时序本就跨日）
                #   · 两个过滤开关＝布尔切换，⛔ 不显示任何数量分母（零分母铁律）
                #   · _tl_c_actor 仅二周目起有意义（一周目 view_c 内部拦截）
                default _tl_c_allday = True
                default _tl_c_motif = False
                default _tl_c_actor = False

                vbox:
                    spacing 6

                    # 工具栏：视图切换 + 日期导航
                    hbox:
                        spacing 8
                        xalign 0.0

                        # 视图切换（文字标签，无 emoji）
                        textbutton "动线图" action SetScreenVariable("_tl_view", "A"):
                            text_size 18
                            text_color ("#f3e7cf" if _tl_view == "A" else "#8f7a55")
                            text_hover_color "#f3e7cf"
                            text_selected_color "#f3e7cf"
                            background Solid("#1c1410")
                            hover_background Solid("#2a1518")
                            selected_background Solid("#2a1518")
                        textbutton "底表" action SetScreenVariable("_tl_view", "B"):
                            text_size 18
                            text_color ("#f3e7cf" if _tl_view == "B" else "#8f7a55")
                            text_hover_color "#f3e7cf"
                            text_selected_color "#f3e7cf"
                            background Solid("#1c1410")
                            hover_background Solid("#2a1518")
                            selected_background Solid("#2a1518")
                        # 🆕 2026-10-09 Part D：视图 C「全案时序」——按比拟／凶手行动
                        #    重组**同一批** DAY_EVENTS（⛔ 不是第三份数据）。
                        #    🔴 凶手列属真相层，一周目永不渲染（见 view_c 文件头）。
                        textbutton "全案时序" action SetScreenVariable("_tl_view", "C"):
                            text_size 18
                            text_color ("#f3e7cf" if _tl_view == "C" else "#8f7a55")
                            text_hover_color "#f3e7cf"
                            text_selected_color "#f3e7cf"
                            background Solid("#1c1410")
                            hover_background Solid("#2a1518")
                            selected_background Solid("#2a1518")
                        # 🆕 #5 两视图（E-4/E-3 · 2026-11-03 A1+B1）：视图 D「线索清单」
                        #    ＋视图 E「地点索引」。同走零分母/零吸引纪律，不主动提示切换。
                        textbutton "线索清单" action SetScreenVariable("_tl_view", "D"):
                            text_size 18
                            text_color ("#f3e7cf" if _tl_view == "D" else "#8f7a55")
                            text_hover_color "#f3e7cf"
                            text_selected_color "#f3e7cf"
                            background Solid("#1c1410")
                            hover_background Solid("#2a1518")
                            selected_background Solid("#2a1518")
                        textbutton "地点索引" action SetScreenVariable("_tl_view", "E"):
                            text_size 18
                            text_color ("#f3e7cf" if _tl_view == "E" else "#8f7a55")
                            text_hover_color "#f3e7cf"
                            text_selected_color "#f3e7cf"
                            background Solid("#1c1410")
                            hover_background Solid("#2a1518")
                            selected_background Solid("#2a1518")

                        null width 16

                        # 日期导航（视图 B／C 显示；视图 A 全日展示无需导航）
                        if _tl_view == "B":
                            textbutton "前日" action SetScreenVariable(
                                "_tl_day", _tl_visible_day - 1 if _tl_visible_day > 1 else 1
                            ):
                                text_size 16
                                text_color ("#f3e7cf" if _tl_visible_day > 1 else "#4a3f2e")
                                text_hover_color "#f3e7cf"
                                background Solid("#1c1410")
                                hover_background Solid("#2a1518")
                            text "第 %d 天" % _tl_visible_day size 18 color "#f3e7cf"
                            textbutton "次日" action SetScreenVariable(
                                "_tl_day", min(_tl_visible_day + 1, _tl_limit)
                            ):
                                text_size 16
                                text_color ("#f3e7cf" if _tl_visible_day < _tl_limit else "#4a3f2e")
                                text_hover_color "#f3e7cf"
                                background Solid("#1c1410")
                                hover_background Solid("#2a1518")
                        elif _tl_view == "C":
                            # 🆕 视图 C 工具栏：全日/单日 ＋ 两个过滤开关
                            #    ⛔ 零分母：开关只切换布尔，不显示任何计数
                            textbutton ("全日" if _tl_c_allday else "单日") action SetScreenVariable(
                                "_tl_c_allday", not _tl_c_allday):
                                text_size 16
                                text_color "#f3e7cf"
                                text_hover_color "#ffffff"
                                background Solid("#1c1410")
                                hover_background Solid("#2a1518")
                            if notebook_timeline_motif_visible():
                                textbutton "仅看比拟" action SetScreenVariable(
                                    "_tl_c_motif", not _tl_c_motif):
                                    text_size 16
                                    text_color ("#b8924a" if _tl_c_motif else "#8f7a55")
                                    text_hover_color "#f3e7cf"
                                    background Solid("#1c1410")
                                    hover_background Solid("#2a1518")
                            # 🔴 「仅看凶手行动」＝真相层过滤——⛔ 一周目不显示该开关
                            #    （连"有这一列"都不暗示；二周目起才出现）
                            if notebook_timeline_actor_visible():
                                textbutton "仅看凶手行动" action SetScreenVariable(
                                    "_tl_c_actor", not _tl_c_actor):
                                    text_size 16
                                    text_color ("#b8924a" if _tl_c_actor else "#8f7a55")
                                    text_hover_color "#f3e7cf"
                                    background Solid("#1c1410")
                                    hover_background Solid("#2a1518")
                            if not _tl_c_allday:
                                null width 8
                                textbutton "前日" action SetScreenVariable(
                                    "_tl_day", _tl_visible_day - 1 if _tl_visible_day > 1 else 1):
                                    text_size 16
                                    text_color ("#f3e7cf" if _tl_visible_day > 1 else "#4a3f2e")
                                    text_hover_color "#f3e7cf"
                                    background Solid("#1c1410")
                                    hover_background Solid("#2a1518")
                                text "第 %d 天" % _tl_visible_day size 18 color "#f3e7cf"
                                textbutton "次日" action SetScreenVariable(
                                    "_tl_day", min(_tl_visible_day + 1, _tl_limit)):
                                    text_size 16
                                    text_color ("#f3e7cf" if _tl_visible_day < _tl_limit else "#4a3f2e")
                                    text_hover_color "#f3e7cf"
                                    background Solid("#1c1410")
                                    hover_background Solid("#2a1518")

                    null height 4

                    # 内容区
                    if _tl_view == "A":
                        viewport:
                            xfill True
                            yfill True
                            scrollbars "vertical"
                            mousewheel True
                            draggable True
                            use notebook_timeline(_tl_limit)
                    elif _tl_view == "B":
                        # ⛔ 滚动容器由调用方（本处）承载——view_b 组件是纯内容流
                        viewport:
                            xfill True
                            yfill True
                            scrollbars "vertical"
                            mousewheel True
                            use notebook_timeline_view_b(_tl_visible_day, max_day=_tl_limit)
                    elif _tl_view == "C":
                        # 🆕 2026-10-09 Part D · 视图 C「全案时序」：
                        #   按「比拟／凶手行动」重组**同一批** DAY_EVENTS。
                        #   🔴 凶手列＝真相层，一周目由 view_c 内部拦截（不渲染）。
                        #   ⛔ 滚动容器同样由本处承载（view_c 是纯内容流）。
                        viewport:
                            xfill True
                            yfill True
                            scrollbars "vertical"
                            mousewheel True
                            use notebook_timeline_view_c(
                                (None if _tl_c_allday else _tl_visible_day),
                                _tl_c_motif, _tl_c_actor, _tl_limit)
                    elif _tl_view == "D":
                        # 🆕 #5 视图 D「线索清单」：只排已掌握、彻底无序号（E-4）。
                        #   ⛔ 滚动容器由本处承载（组件纯内容流）；零分母，页头无计数。
                        viewport:
                            xfill True
                            yfill True
                            scrollbars "vertical"
                            mousewheel True
                            use notebook_evidence_view_d()
                    elif _tl_view == "E":
                        # 🆕 #5 视图 E「地点索引」：以英文 place 键为主键（E-3）。
                        #   只画有已掌握线索的地点，空缺静默跳过；滚动容器由本处承载。
                        viewport:
                            xfill True
                            yfill True
                            scrollbars "vertical"
                            mousewheel True
                            use notebook_place_view_e()


            elif tab == "chars":
                use characters_screen()

            elif tab == "profile":
                ## 玩家档案（C-4 · P1）
                python:
                    _ptier, _ptier_name, _pnotes, _pml, _pw, _pe = get_player_profile()

                vbox:
                    spacing 16

                    # 心理倾向
                    frame:
                        padding (20, 16)
                        background Solid("#1a140c")
                        has vbox
                        spacing 8

                        text "心理倾向":
                            size 16
                            color "#8a8075"

                        hbox:
                            spacing 12
                            text cb_sym(_ptier):
                                size 28
                                color "#b8924a"
                            text _ptier_name:
                                size 24
                                color "#e8e0d0"

                        text "你翻遍了{}个地方".format(_pml):
                            size 14
                            color "#6a6258"

                    # 页边批注
                    frame:
                        padding (20, 16)
                        background Solid("#141008")
                        has vbox
                        spacing 12

                        text "页边批注":
                            size 16
                            color "#8a8075"

                    if _pnotes:
                        for _nid, _ntext in _pnotes:
                            text _ntext:
                                size 15
                                color "#b8a888"
                                line_leading 22
                    else:
                        text "——（通关后，这里会留下什么。）":
                            size 15
                            color "#4a4438"

            elif tab == "reasoning":
                ## 推理链页签（DLC 功能，2026-09-21 · Playtest 修复版）
                ## ⛔ 不显示未满足条件的链（零分母）；只列可推理 / 已完成
                vbox:
                    spacing 10
                    
                    # 标题
                    text "推理链" size 24 color "#e8e0d0"
                    
                    # 推理链列表
                    viewport:
                        xsize 1000
                        ysize 460
                        scrollbars "vertical"
                        mousewheel True
                        
                        vbox:
                            spacing 12
                            
                            python:
                                rc_avail = rc_available_ids()
                                rc_done = sorted(c for c in completed_reasoning_chains
                                                 if c in REASONING_CHAINS)
                                rc_show = rc_avail + [c for c in rc_done if c not in rc_avail]
                            
                            for chain_id in rc_show:
                                $ chain_data = REASONING_CHAINS.get(chain_id, {})
                                $ is_complete = (chain_id in completed_reasoning_chains)
                                $ _rc_icon = "✓" if is_complete else "○"
                                $ _rc_icon_col = "#6a8542" if is_complete else "#6a6258"
                                $ _rc_bg = Solid("#1a140c" if not is_complete else "#1a1c14", alpha=0.9)
                                $ _rc_hbg = Solid("#2a241c" if not is_complete else "#2a2c24", alpha=0.95)
                                
                                button:
                                    xsize 980
                                    ysize 92
                                    background _rc_bg
                                    hover_background _rc_hbg
                                    action [Function(rc_open, chain_id),
                                            Show("reasoning_chain_panel")]
                                    padding (20, 12)
                                    
                                    hbox:
                                        spacing 15
                                        
                                        # 完成状态图标（无数字分母）
                                        text _rc_icon size 32 color _rc_icon_col
                                        
                                        vbox:
                                            spacing 6
                                            yalign 0.5
                                            
                                            # 标题
                                            text chain_data.get("name", "???") size 22 color "#e8e0d0"
                                            
                                            # 描述（hint，不剧透结论）
                                            text chain_data.get("hint", "") size 15 color "#a09588"
                                            
                                            if is_complete:
                                                text "已收纳于推理链" size 14 color "#6a8542"
                                            else:
                                                text "可推理" size 14 color "#8a8075"
                            
                            if not rc_show:
                                # 无推理链时的提示（零系统腔）
                                frame:
                                    xalign 0.5
                                    yalign 0.5
                                    background None
                                    
                                    text "——（此处留白，等线索连成一线。）" size 18 color "#4a4438" xalign 0.5

            elif tab == "logic":
                ## 逻辑课堂页签（DLC 功能，2026-12-19）
                ## 讲义无角色；点课打开 logic_lesson_panel；末页有「木更津的挑战」。
                vbox:
                    spacing 10

                    text "逻辑课堂" size 24 color "#e8e0d0"

                    viewport:
                        xsize 1000
                        ysize 460
                        scrollbars "vertical"
                        mousewheel True

                        vbox:
                            spacing 12

                            python:
                                ll_keys = list(LOGIC_LESSONS.keys())
                                ll_unlocked_n = persistent.logic_lesson_unlocked

                            for _li, _lid in enumerate(ll_keys):
                                $ _lc = LOGIC_LESSONS.get(_lid, {})
                                $ _l_open = (_li < ll_unlocked_n) or (_lid == "LG_00")
                                $ _l_bg = Solid("#1a140c" if _l_open else "#14100c")
                                $ _l_hbg = Solid("#2a241c" if _l_open else "#1a140c")
                                $ _l_act = ([Function(ll_open, _lid), Show("logic_lesson_panel")] if _l_open else None)
                                $ _l_icon = "✓" if _l_open else "○"
                                $ _l_icon_col = "#6a8542" if _l_open else "#6a6258"

                                button:
                                    xsize 980
                                    ysize 82
                                    background _l_bg
                                    hover_background _l_hbg
                                    action _l_act
                                    padding (20, 12)

                                    hbox:
                                        spacing 15
                                        text _l_icon size 30 color _l_icon_col
                                        vbox:
                                            spacing 4
                                            yalign 0.5
                                            text _lc.get("title", "???") size 20 color "#e8e0d0"
                                            text _lc.get("concept", "") size 14 color "#a09588"

            else:
                hbox:
                    spacing 12

                    # 左：条目列表
                    viewport:
                        xsize 476
                        ysize 420
                        scrollbars "vertical"
                        mousewheel True
                        vbox:
                            spacing 6
                            for _row in clue_rows_by_cat(tab):
                                if _row["hidden"]:
                                    # [P4 挂点① · M3 空缺标记 · 2026-09-16]
                                    # 被 hide_clue 抹掉的条目以占位行显示：
                                    #   · 零文案泄露——不写 cid / 不写原标题 / 不写"已抹除"字样
                                    #   · 现象层措辞「（已抹）」——像手帐里被人用墨划掉、留一行空白
                                    #   · 非 textbutton（不可点）——隐藏即藏，点开也看不到（collected 仍在，但玩家无从触达）
                                    text "　（已抹）" size 22:
                                        color "#5f564a"
                                        xfill True
                                else:
                                    $ cid = _row["cid"]
                                    $ _t = _row["title"]
                                    $ _m = "  {color=#8a7a5a}◆{/color}" if checker_mark(cid) else ""
                                    textbutton "[_t][_m]":
                                        action SetScreenVariable("sel", cid)
                                        xfill True
                            # 空位留白：不写"暂无"/"未解锁"（零吸引：不出锁定态/红点/角标）
                            # 2026-09-17 主人拍板：H 页签空态加一行极轻指引——
                            #   序章信件菜单可跳过后兜底指路（配合 d0_detective 出口门槛）
                            if tab == "H" and not clue_rows_by_cat("H"):
                                text "（桌上还摊着两封信，去看看。）" size 22:
                                    color "#6b6152"
                            null height 4

                    # 右：详情 + 追记（ysize 480→420 适配 vbox 584；xsize 584→556 适配左栏 476＋spacing 12）
                    frame:
                        xsize 556
                        ysize 420
                        padding (18, 14)
                        background "images/ui/ui_notebook_detail.png"   # UI切图
                        if sel is None:
                            text "（选一条，看它写了什么。）"
                        else:
                            $ _d = store.clue_meta.get(sel, {})
                            $ _dt = _d.get("title", sel)
                            $ _dm = "  {color=#8a7a5a}◆{/color}" if checker_mark(sel) else ""
                            $ _dx = _d.get("text", "")
                            vbox:
                                spacing 14
                                text "[_dt][_dm]" size 30
                                null height 6
                                text "[_dx]" size 26
                                null height 10
                                # ── 墨痕（P0-B 矛盾捕捉：被涂去的旧文本层）──
                                # 现象层措辞；零判对错（翻开＝玩家自己翻到，不奖励不惩罚）
                                # 现身闸门：reached_layer() >= ink_layer 才浮现（add_ink 默认 L4）
                                $ _under = _d.get("under")
                                if _under and reached_layer() >= _d.get("ink_layer", 4):
                                    if not ink_uncovered(sel):
                                        textbutton "（此处有一道被涂去的墨痕）" action Function(open_ink, sel):
                                            xsize 500
                                            text_size 20
                                            text_color "#5f564a"
                                            text_hover_color "#b8924a"
                                    else:
                                        # 翻开后：被压住的那层字（暗色，与正文区分）
                                        text "[_under]" size 24 color "#6f6455"
                                        null height 6
                                null height 10
                                $ _ann = visible_annotations(sel)
                                if _ann:
                                    # 追记：像"作者后来补的一行小字"（半透明纸条/更小字号）
                                    # 2026-09-14 改善5：入场动画（淡入+从下方升起，约1秒）
                                    frame:
                                        at transform:
                                            alpha 0.0
                                            yoffset 8
                                            easein 0.4 alpha 1.0
                                            easeout 0.6 yoffset 0
                                        background "#00000044"
                                        padding (12, 8)
                                        xsize 500
                                        vbox:
                                            spacing 6
                                            text "▪ 追记" size int(22 * preferences.text_size_scale) font serif_font("tracing", preferences.text_size_scale)   # EP01-S08补: 追记标题随字号缩放
                                            for line in _ann:
                                                text "[line]" size int(22 * preferences.text_size_scale) font serif_font("tracing", preferences.text_size_scale)   # EP01-S08补: 追记正文随字号缩放
                                null height 10
                                # ── P4: 多模态线索 — visual_ref CG 缩略图（仅 R 页签，有 visual_ref 时显示）──
                                $ _vr = _d.get("visual_ref")
                                if _vr and tab == "R":
                                    null height 4
                                    text "图片来源:" size 16 color "#6f6455"
                                    null height 4
                                    add _vr size (200, 130) xalign 0.5
                                    null height 10
                                null height 10
                                # ── P6: 词库式线索索引 — 提取关键词（仅 H 页签，有关键词时显示）──
                                $ _kws = _d.get("keywords", [])
                                $ _kw_text = ", ".join(_kws) if _kws and tab == "H" else ""
                                if _kws and tab == "H":
                                    null height 4
                                    text "{color=#8a7a5a}关键词:{/color} [_kw_text]" size 16
                                    null height 4
                                    # 🔴 2026-10-11 修：原直调 extract_keywords ⇒ 首次提取返回非空
                                    #   list，Ren'Py 约定 action 返回非 None 即结束当前交互 ⇒ 按一下即关屏。
                                    #   改走吞返回值的 UI 包装（同 notebook_3d.rpy 生产账）。
                                    textbutton "提取关键词" action Function(extract_keywords_ui, sel):
                                        text_size 18
                                        text_color "#8b7355"
                                        text_hover_color "#b8924a"
                                    null height 6
                                # ── source_trust 角标（Portopia 借鉴 §2.1 · 2026-10-10 P2）──
                                # ⛔ 不可点击；静默呈现；无计数（A.5）；仅 H 页签
                                $ _st_mark = source_trust_mark(sel)
                                if _st_mark and tab == "H":
                                    null height 4
                                    text "{color=#6a6258}[_st_mark] 来源存疑{/color}" size 16
                                null height 10
                                textbutton "合上" action SetScreenVariable("sel", None)

            null height 6
            hbox:
                spacing 15
                xalign 0.5
                textbutton "档案库" action ShowTransient("archive_library"):
                    text_color "#8b7355"
                    text_hover_color "#b8924a"
                    text_size 18
                # 🔴 2026-10-11 方案B（工具箱转常驻）：ShowTransient → Show。
                #   详因见 toolbox_menu.rpy 关闭按钮注（常驻后子屏关闭只清子屏、抽屉保留）。
                textbutton "抽屉" action Show("toolbox_menu"):
                    text_color "#8b7355"
                    text_hover_color "#b8924a"
                    text_size 18
                textbutton "合上手帐" action Function(renpy.hide_screen, "notebook_screen")

        # 四角哥特角花（公共领域纹样，染金 #b8924a，2026-09-13；声明在 vbox 之后，绘制最上层）
        # 2026-09-17：缩至 60×60 并上移/左移，避免压住页签按钮与"合上手帐"按钮
        add "images/ui/ui_orn_corner_ul.png" xpos 4 ypos 4 size (60, 60)
        add "images/ui/ui_orn_corner_ur.png" xpos 1176 ypos 4 xanchor 1.0 size (60, 60)
        add "images/ui/ui_orn_corner_dl.png" xpos 4 ypos 716 yanchor 1.0 size (60, 60)
        add "images/ui/ui_orn_corner_dr.png" xpos 1176 ypos 716 xanchor 1.0 yanchor 1.0 size (60, 60)

        # 底部叶纹边框装饰线（居中，避开角花）
        add "images/ui/ui_orn_border_line.png" xalign 0.5 ypos 716 yanchor 1.0 size (760, 45)


## ===========================================================================
## 时间轴页（公平性核心；不提示、不高亮、不写"？"/"未知"）
##   · 空白处只画"空带"（网点），在场画实线——区分靠纹理/线型，不靠颜色
##   · 页脚固定一行「第二位见证者：—」（不随进度变化）
##   · 2026-09-15 G-02：数据驱动（timeline_row / add_timeline_mark），不再写死占位
## ===========================================================================
screen notebook_timeline(max_day=None):
    # Keep the original movement view, but do not expose later case dates from
    # a first-day save. Standalone callers use the same save-local limit.
    $ _timeline_limit = notebook_timeline_limit() if max_day is None else max_day
    vbox:
        spacing 10
        text "各日动线" size 28
        null height 4
        for _day in TIMELINE_DAYS:
            if _day <= _timeline_limit:
                text timeline_row(_day) size 24
        null height 4
        # ── 22.2 在场者总表（§6.9.2.2）：逐日"可动手/不在场"底表 ──────
        # 公平性纪律（P0-2 §4.3）：本段只是底表数据，不主动高亮、不计数、
        # 不说出"这是排除法"。揭示节奏对齐 add_timeline_mark——只渲染
        # store.timeline_marks 已埋点的日（未推进的日不显示在场情况）。
        $ _shown_days = [d for d in sorted((getattr(store, "timeline_marks", {}) or {}).keys())
                         if isinstance(d, int) and d <= _timeline_limit]
        if _shown_days:
            text "当日行动参照（在场者总表）" size 20 color "#8f7a55"
            for _day in _shown_days:
                $ _act = presence_actionable(_day, "ok_warn")
                $ _abs = presence_absent(_day)
                $ _act_txt = "、".join(PRESENCE_NAMES.get(p, str(p)) for p in _act) if _act else "—"
                $ _abs_txt = "、".join(PRESENCE_NAMES.get(p, str(p)) for p in _abs) if _abs else "—"
                hbox:
                    spacing 10
                    xalign 0.0
                    text "第 %d 天" % _day size 18 color "#a5865e"
                    text "可动手　%s" % _act_txt size 16 color "#d8c9a3"
                    text "不在场　%s" % _abs_txt size 16 color "#6b5f4e"
        null height 10
        # 页脚：始终可见、不随进度变化。绝不替玩家说出"6:6:0"。
        text "第二位见证者：—" size 22


## ---- 兼容名：ch01 直接 `call screen timeline_screen`（沿用脚手架时代的调用名）----
screen timeline_screen():
    modal True
    add Solid("#060504cc")
    frame:
        xalign 0.5
        yalign 0.5
        xsize 900
        background "#121009e8"
        vbox:
            spacing 14
            xoffset 30
            yoffset 26
            xsize 840
            text "手帐 · 时间轴" size 28
            viewport:
                xfill True
                ysize 600
                scrollbars "vertical"
                mousewheel True
                draggable True
                use notebook_timeline()  # 真正的时间轴实现（原写 timeline_screen 会自引用 → 无限递归）
            null height 10
            textbutton "合上手帐" action Return()

        # 四角哥特角花（公共领域纹样，染金 #b8924a，2026-09-13；声明在 vbox 后绘制最上层）
        add "images/ui/ui_orn_corner_ul.png" xalign 0.0 yalign 0.0 size (70, 70)
        add "images/ui/ui_orn_corner_ur.png" xalign 1.0 yalign 0.0 size (70, 70)
        add "images/ui/ui_orn_corner_dl.png" xalign 0.0 yalign 1.0 size (70, 70)
        add "images/ui/ui_orn_corner_dr.png" xalign 1.0 yalign 1.0 size (70, 70)


## ===========================================================================
## 暗章（只列已解锁章名；空位留白；绝不出现数字分母）
## ===========================================================================
screen genealogy_screen():

    modal True

    add Solid("#060504cc")
    frame:
        xalign 0.5
        yalign 0.5
        xsize 760
        ysize 720
        background "#121009e8"
        vbox:
            spacing 18
            xoffset 30
            yoffset 26
            xsize 700
            text "暗章" size 30
            null height 6
            $ _rl = reached_layer()
            for i in (1, 2, 3, 4, 5):
                if _rl >= i:
                    $ _li = LAYER_NAMES[i]
                    # EP-02 · S05：色盲模式开启时层名前叠加 □(square, 结构容器标记)
                    text cb_label("square", _li) size 26
            if _rl >= 6:
                # 第 6 格：N6 达成时出现"数字本身"，不是层名（真相圣经 D.2 / 1.6.7）
                text cb_label("square", "────────") size 26
            # 未解锁位置留白：不写"未解锁"、不写编号、不写总数
            # 🔴 2026-09-15 修复：返回按钮改用 Return()——genealogy_screen 是 modal 独立屏，
            #    从剧情 call screen 调用；hide_screen("notebook_screen") 对其无效会导致无法退出。
            textbutton "返回" action Return()

        # 四角哥特角花（公共领域纹样，染金 #b8924a，2026-09-13；声明在 vbox 后绘制最上层）
        add "images/ui/ui_orn_corner_ul.png" xalign 0.0 yalign 0.0 size (70, 70)
        add "images/ui/ui_orn_corner_ur.png" xalign 1.0 yalign 0.0 size (70, 70)
        add "images/ui/ui_orn_corner_dl.png" xalign 0.0 yalign 1.0 size (70, 70)
        add "images/ui/ui_orn_corner_dr.png" xalign 1.0 yalign 1.0 size (70, 70)


## ===========================================================================
## 终局画面（黑屏 2 秒 → 一句话 → 两个按钮；〔就这样结束〕必须有）
##   2026-09-15 G-05：统一入口——各章（n2/n3/n4）内联终局画面全部收敛到本 screen；
##   两个按钮＝香月"改稿 / 收笔"，Return("retry")/Return("accept") 供调用方路由。
##   ★ 2026-09-17 show_truth 参数（E1 独立结局线专用）：
##     默认 True＝终局画面内渲染 A.5 必须句（历史行为，n3/n4/d7 等线不变）；
##     E1 线传 False＝画面只留结局文案＋按钮，A.5 句挪到选「就这样结束」之后
##     由调用方单独黑场字幕复现（主人 2026-09-17 要求：真相之问在收笔后才响起）。
## ===========================================================================
screen ending_screen(layer=0, show_truth=True, allow_retry=True, retry_label="〔返回选择点〕"):

    modal True

    add Solid("#000000")

    vbox:
        xalign 0.5
        yalign 0.5
        spacing 40
        # EP-02 · S05：色盲模式开启时，结局行前叠加 △(warning, 结局标记)
        #   关闭时 cb_label 原样返回终局文案，与默认零差异。
        text cb_label("warning", ENDING_LINE.get(layer, ENDING_LINE[0])):
            xalign 0.5
            size 34
            color "#e8d9b0"
        # [A.5] 必须句统一渲染（2026-09-15 G-05 落实 endings.rpy 审计待办：
        #   "各章内联终局画面补统一渲染此句"——原各章 say 版收敛到此）
        # ⛔ 2026-09-17：E1 独立结局线传 show_truth=False（按下「就这样结束」后
        #   另起黑场字幕复现；见 d4_sizuma.rpy n1_accept 注释）。
        if show_truth:
            text ENDING_TRUTH_QUESTION:
                xalign 0.5
                size 22
                color "#8a8075"
        null height 20
        hbox:
            xalign 0.5
            spacing 60
            if allow_retry:
                textbutton retry_label action Return("retry")
            textbutton "〔就这样结束〕" action Return("accept")
            # 单独打开回放，关闭后继续使用原结局屏。
            # 当前结局本身已满足回放资格；坏结局屏仍按历史达成记录门控。
            if replay_available(layer):
                textbutton "〔证据回放〕":
                    action Function(open_ending_evidence_replay, layer)
                    text_color "#d4b86a"
                    text_hover_color "#f3e2bc"


## ===========================================================================
## 🔴 失败结局收尾屏（2026-10-11 主人裁定 B · 判据 35ea）
## ----------------------------------------------------------------------------
## ⭐ 来历（取证）：5 处坏结局（d1_gate_wrong / d4_snow_killed / _lost /
##   _death / d7_cost_skip）原先只 `call show_ending(layer=N)`——那是
##   stage.rpy:816 的**纯记账** label（头注释「本函数只做『记录』，不渲染画面」）
##   ⇒ 玩家**一次也没看到过终局文案与按钮**，只看到「（……到这里，就断了。）」
##     就黑屏回标题。
## 与 ending_screen 的三点差别（⛔ 不是复制粘贴的重复实现，语义不同）：
##   ① 文案取自 `ENDING_BAD_LINE[bad_id]`（script/endings.rpy）——**按 id 取，
##      ⛔ 不按层号**（失败结局没有层号：它不是一个「解答」）
##   ② ⛔ 不渲染 A.5 真相之问——那是「结案」的必须句；此处是「你走岔了」的收束
##   ③ 两个按钮＝〔返回选择点〕回那个岔口重选／〔就这样结束〕回标题
## 🔴 本屏**只渲染**：⛔ 不写 persistent、⛔ 不改层、⛔ 不登记（登记在调用方，
##    见 `register_bad_end()` / `register_rejoin_trace()`，systems/flags.rpy）
## ===========================================================================
screen bad_end_screen(bad_id=None, allow_retry=True):

    modal True

    add Solid("#000000")

    vbox:
        xalign 0.5
        yalign 0.5
        spacing 40
        # 色盲模式下叠加 △(warning) 标记——与 ending_screen 同源（零差异保证）
        text cb_label("warning", bad_end_line(bad_id)):
            xalign 0.5
            size 34
            color "#e8d9b0"
        null height 20
        hbox:
            xalign 0.5
            spacing 60
            if allow_retry:
                textbutton "〔返回选择点〕" action Return("retry")
            textbutton "〔就这样结束〕" action Return("accept")
            # P2 真相回放：与 ending_screen 同款门控（replay_available()）
            if replay_available():
                textbutton "〔证据回放〕":
                    action Function(open_ending_evidence_replay)
                    text_color "#d4b86a"
                    text_hover_color "#f3e2bc"


# 失败结局收尾屏调用入口（与 show_ending_screen 同形：只渲染、透传 Return）
# 用法：call show_bad_end("d4_snow_killed")  ⇒ _return ∈ {"retry", "accept"}
label show_bad_end(bad_id=None, allow_retry=True):
    $ _bad_end_ret = renpy.call_screen("bad_end_screen", bad_id=bad_id, allow_retry=allow_retry)
    return _bad_end_ret


label open_notebook:
    show screen notebook_screen
    return

## ⛔ 2026-09-15 删除：open_genealogy label（仅主菜单按钮调用，入口已移除）。
##    剧情内两处直接 call screen genealogy_screen，不经此 label。

# 终局界面调用函数（2026-09-15 G-05：统一入口，返回 "retry"/"accept"）
# ★ 改名 show_ending_screen：stage.rpy 已定义 label show_ending(layer=0)（记录用），
#   本 label 只负责"渲染"（并透传 Return 值），两者不可同名。
# 用法：
#   $ _ending_ret = renpy.call_screen("ending_screen", layer=N)   # 或 call show_ending_screen(N)
#   if _ending_ret == "retry": jump ...  else: call ...after_curtain; jump ...
label show_ending_screen(layer=0):
    $ _ending_ret = renpy.call_screen("ending_screen", layer=layer)
    return _ending_ret


#=============================================================================
# [SCREEN] analysis_screen —— 线索分析界面（碎片组合系统）
#   用途：玩家选择两条 H 类线索进行推理，成功则揭示 R 类线索
#   依据：design/线索推理系统_设计方案_20260915.md §三
# ============================================================================

## ---- 交互逻辑函数（供 analysis_screen 调用）----
init python:

    def _analysis_can_select(cid):
        return (isinstance(cid, str) and cid in store.clue_order
                and cid in store.collected
                and store.clue_meta.get(cid, {}).get("category") == "H")

    def analysis_visible_selection():
        # Old saves can retain selected IDs after clue migration.
        selected = []
        for cid in getattr(store, "analysis_selected", ()) or ():
            if _analysis_can_select(cid) and cid not in selected:
                selected.append(cid)
                if len(selected) == 2:
                    break
        return selected

    def analysis_visible_result():
        # Old saves may retain an ID that a later build removed or hid.
        result = getattr(store, "analysis_result", None)
        if not isinstance(result, (list, tuple)) or not result:
            return None
        if result[0]:
            cid = result[1] if len(result) > 1 else None
            if not isinstance(cid, str):
                return None
            combo = CLUE_COMBINATIONS.get(cid)
            if combo is None or "title" not in combo or "text" not in combo:
                return None
            if cid in (getattr(store, "hidden_clue_ids", ()) or ()):
                return None
            if (cid not in (getattr(store, "collected", ()) or ())
                    and cid not in (getattr(store, "pending_r_keys", ()) or ())):
                return None
        return result

    def analysis_toggle_selection(cid):
        """切换线索选择状态。"""
        selected = analysis_visible_selection()
        if cid in selected:
            selected.remove(cid)
        elif len(selected) < 2 and _analysis_can_select(cid):
            selected.append(cid)
        store.analysis_selected = selected

        # 强制刷新屏幕（让选择状态更新）
        # ⛔ 2026-09-18 真机探针修复：原 renpy.redraw(1) 签名错误——
        #    redraw(d, always) 需两参，单参调用必抛 TypeError（旧账
        #    analysis_screen 点选线索即崩，从未在真机走通过）。改
        #    restart_interaction 重启交互刷新 screen（新账书页内嵌
        #    分析页同款 action，见 notebook_3d.rpy analysis 分支）。
        renpy.restart_interaction()

    def analysis_confirm_combination():
        """确认推理组合。"""
        selected = analysis_visible_selection()
        store.analysis_selected = selected
        if len(selected) != 2:
            renpy.restart_interaction()
            return
        # P7: 解包四元组 (success, r_cid, error_count, feedback)
        _r = attempt_combination(selected[0], selected[1])
        store.analysis_result = _r
        if _r[0]:  # success
            store.analysis_selected = []  # 清空选择
        # ⛔ 2026-09-18 同上：renpy.redraw(1) → restart_interaction
        renpy.restart_interaction()


screen analysis_screen():
    tag menu
    modal True

    # 使用 store 变量（跨调用持久化）
    if not hasattr(store, "analysis_selected"):
        $ store.analysis_selected = []
    if not hasattr(store, "analysis_result"):
        $ store.analysis_result = None

    $ selected = analysis_visible_selection()
    $ result = analysis_visible_result()

    add Solid("#060504cc")
    frame:
        xalign 0.5
        yalign 0.5
        xsize 1000
        ysize 700
        background "images/ui/ui_notebook_panel.png"

        vbox:
            spacing 16
            xoffset 30
            yoffset 25
            xsize 940
            ysize 650

            # 标题
            text "线索分析" size 32:
                color "#f3e2bc"

            # 可组合提示（如果有）
            $ hints = get_combination_hints()
            if hints:
                hbox:
                    spacing 8
                    for hint in hints:
                        text "[hint['hint']]" size 18:
                            color "#b8924a"

            null height 8

            # 选择线索区域
            text "选择两条相关线索进行推理：" size 22

            viewport:
                xsize 940
                ysize 300
                scrollbars "vertical"

                vbox:
                    spacing 10
                    for cid in clues_by_cat("H"):
                        $ meta = store.clue_meta.get(cid, {})
                        $ _t = meta.get("title", cid)
                        $ _txt = meta.get("text", "")
                        # ✎ 2026-09-16：原 checkbutton 为 8.5.3 不支持的语句（SDK sldisplayables 无此定义，
                        #   lint 硬错误）；改 textbutton 实现复选（■=已选/・=未选，
                        #   字形与时间轴同源已验证；selected 样式走 cb_label 色盲体系）
                        hbox:
                            spacing 8
                            $ _chk = "■ " if cid in selected else "・ "
                            textbutton ("[_chk][_t]") action Function(analysis_toggle_selection, cid):
                                text_color "#f3e2bc"
                                text_hover_color "#b8924a"
                            vbox:
                                spacing 2
                                text _txt size 16:
                                    color "#a89878"

            # 已选择显示
            if selected:
                text "已选择：" size 18
                hbox:
                    spacing 8
                    for cid in selected:
                        $ _t = store.clue_meta.get(cid, {}).get("title", cid)
                        text _t size 18:
                            color "#b8924a"

            # 确认按钮
            if len(selected) == 2:
                textbutton "确认推理":
                    action Function(analysis_confirm_combination)
                    text_color "#f3e2bc"
                    background "images/ui/ui_notebook_tab_sel.png"

            # 返回按钮（2026-09-18：hide 自身 + 重新 show 手帐——本屏由
            # notebook_screen「分析线索」经 hide+show overlay 进入）
            textbutton "返回手帐" action [Function(renpy.hide_screen, "analysis_screen"), Function(renpy.show_screen, "notebook_screen")]:
                text_color "#a89878"

            # 结果区域
            if result:
                $ _success = result[0]
                $ _r_cid = result[1] if len(result) > 1 else None
                $ _error_count = result[2] if len(result) > 2 else None
                $ _feedback = result[3] if len(result) > 3 else None
                if _success:  # 成功
                    text "对上了。" size 24:
                        color "#7fb87f"
                    text "[CLUE_COMBINATIONS[_r_cid]['title']]" size 22:
                        color "#f3e2bc"
                    text "「[CLUE_COMBINATIONS[_r_cid]['text']]」" size 18:
                        color "#a89878"
                elif _feedback:  # P7: 部分正确，显示模糊反馈
                    text "[_feedback]" size 22:
                        color "#d4a84b"
                    text "（再想想……）" size 16:
                        color "#8a7a5a"
                else:  # 失败
                    text "拼不出东西。" size 24:
                        color "#b87f7f"
                    text "这两条，还拼不出什么。" size 20:
                        color "#a89878"


## ===========================================================================
## [SCREEN] thought_log_screen —— 「我的推理」草稿页（P0-A 推理痕迹）
##   内容：玩家的组合尝试留痕（store.attempt_log，attempt_combination 写入）
##   铁律：零计数、零判对错、零引导文案——不写「共 N 次 / 成功 x 次 / 留作存档」，
##         玩家一开始不知道这笔迹的用途，终局翻回才意识到自己押错了什么
##         （=「主动推理后被背叛」的物证页；design/Meta化转译设计_崩坏系_20260916.md）
##   入口：手帐按钮行，仅 attempt_log 非空时出现（零吸引）。
## ===========================================================================
screen thought_log_screen():
    tag menu
    modal True

    add Solid("#060504cc")
    frame:
        xalign 0.5
        yalign 0.5
        xsize 1000
        ysize 700
        background "images/ui/ui_notebook_panel.png"

        vbox:
            spacing 12
            xoffset 30
            yoffset 25
            xsize 940
            ysize 650

            text "我的推理" size 32:
                color "#f3e2bc"

            null height 8

            viewport:
                xsize 940
                ysize 520
                scrollbars "vertical"
                mousewheel True
                vbox:
                    spacing 8
                    for rec in store.attempt_log:
                        $ _t1 = store.clue_meta.get(rec["c1"], {}).get("title", rec["c1"])
                        $ _t2 = store.clue_meta.get(rec["c2"], {}).get("title", rec["c2"])
                        text "　[_t1] ＋ [_t2]" size 22:
                            color "#f3e2bc"

            null height 10
            # 2026-09-18：hide 自身 + 重新 show 手帐（由 notebook_screen「我的推理」
            # 经 hide+show overlay 进入；原 hide notebook 会直接关掉手帐本体）
            textbutton "合上" action [Function(renpy.hide_screen, "thought_log_screen"), Function(renpy.show_screen, "notebook_screen")]:
                text_color "#a89878"


## ===========================================================================
## 甲3 · 手帐「合上」退场动画
## ---------------------------------------------------------------------------
## 目标：关闭手帐时给 0.20s「合页」收势（向书脊收拢 + 渐隐 + 微转角 + 加速曲线），
##       动画走完再真正摘屏；⛔ 不新增全屏独立图层，只在手帐自身内容上做 transform。
##
## 为什么关闭入口不写在本文件里（读码取证）：
##   · 手帐本体 screen 在 systems/notebook_3d.rpy:952（`notebook_3d_screen`）。
##   · 关闭函数 systems/notebook_3d.rpy:797 `_journal_force_close()` 内部
##     `hide_screen(tag, immediately=True)` ⇒ 瞬间消失、没有过渡。
##   · 调用点两处：同文件「合上手帐」按钮（standalone 分支）与 ESC 键。
##     两处都经 `_journal_force_close` ⇒ **单点接线**（由主控代接 1 行）：
##         把该函数体改为 `return nb_journal_close()`
##     即可让按钮与 ESC 同时获得退场动画；call 模式（Return()）语义原样不动。
##
## 实现形态（为何用「退场副本屏」而不给原屏加 transform）：
##   原屏 modal True + 顶层 timer，真机探针实测：平滑移除会被下一帧重建覆盖，
##   表现为「点了没反应」。故改为：
##     ① 先 show 一帧**退场副本**（同一内容 + `at nb_shut_fold`），
##     ② 再 `hide_screen(tag, immediately=True)` **立即**摘掉真屏（探针唯一可靠路径），
##     ③ 副本屏自带 timer 在动画走完后自摘。
##   ⇒ 交互从不被动画劫持：即使副本或计时器出岔子，手帐本体也已隐藏，玩家不会卡在屏里。
##
## 时长 0.20s 的理由：低于 0.18s 看不清收势；高于 0.25s 玩家每回关闭都要等，显拖沓。
## ===========================================================================

## 合页：向书脊收拢 + 渐隐 + 微转角（dir 决定倒向，默认向右合）
transform nb_shut_fold(secs=0.20, dir=1):
    xanchor 0.5
    yanchor 0.5
    xzoom 1.0
    alpha 1.0
    rotate 0.0
    parallel:
        easein secs xzoom 0.02
    parallel:
        easein secs alpha 0.0
    parallel:
        easein secs rotate (1.8 if dir >= 0 else -1.8)
    parallel:
        easein (secs * 0.7) xoffset (36 if dir >= 0 else -36)

init -2 python:

    ## 合页时长（秒）；与 transform 默认值一致
    NB_FOLD_SECONDS = 0.20

    ## 总闸：False ⇒ 关闭手帐完全等价旧行为（立即消失）。真机若异常，翻这里即可回退。
    NB_FOLD_ENABLED = True

    def nb_shut_fold_end():
        """摘掉退场副本（计时器与兜底共用）。可重复调用；⛔ 不触碰翻页状态。"""
        try:
            renpy.hide_screen("journal_fold", immediately=True)
        except Exception:
            pass
        ## 🔴 双保险：这 0.20s 内若有人连点副本封面把真手帐又叫了回来，
        ##    收尾时一并摘掉 ⇒「动画结束一定 Hide」，不停在半开半合。
        for _t in ("journal_ovl", "notebook_3d_screen"):
            try:
                renpy.hide_screen(_t, immediately=True)
            except Exception:
                pass
        return None

    def nb_journal_close(fold=None):
        """手帐关闭入口：先叠一帧退场副本，再立即摘真屏。

        fold=False 或总闸关闭 ⇒ 直接摘屏（旧行为）。
        ⛔ 必须返回 None：Function 动作返回非 None 会被当成「结束当前交互」。
        """
        _fold = NB_FOLD_ENABLED if fold is None else bool(fold)
        _ghost = False
        try:
            if _fold and renpy.get_screen("journal_fold") is None:
                _live = ((renpy.get_screen("journal_ovl") is not None) or
                         (renpy.get_screen("notebook_3d_screen") is not None))
                if _live:
                    try:
                        renpy.show_screen(
                            "nb_shut_fold_out",
                            _tag="journal_fold",
                            _transient=True,
                            secs=NB_FOLD_SECONDS,
                        )
                        _ghost = True
                    except Exception:
                        _ghost = False
        finally:
            ## 没有副本兜底时，先清掉可能残留的旧副本，避免两层手帐叠着
            if not _ghost:
                nb_shut_fold_end()
            for _t in ("journal_ovl", "notebook_3d_screen"):
                try:
                    renpy.hide_screen(_t, immediately=True)
                except Exception:
                    pass
            try:
                store.journal_flipping = False
                store.journal_dir = 1
            except Exception:
                pass
        return None


## 退场副本：正在合上的手帐。只存在 0.20s，随后自摘。
## modal True 挡住这 0.20s 内的误触；zorder 压在手帐原 zorder 200 之上。
screen nb_shut_fold_out(secs=0.20):
    modal True
    zorder 205

    fixed:
        at nb_shut_fold(secs)

        ## 复用真手帐整屏内容 ⇒ 第一帧与真屏逐像素一致，无跳变。
        ## 传 _standalone=True：副本内 ESC / 合上键走 hide 语义、绝不 Return，
        ## ⛔ 防止关手帐后的余兴点击被当成「结束当前对话」。
        use notebook_3d_screen(_standalone=True)

    timer secs action [Function(nb_shut_fold_end)]
