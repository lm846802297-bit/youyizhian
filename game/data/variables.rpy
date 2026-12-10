# ============================================================================
# data/variables.rpy —— 状态声明（单稿状态 vs 跨稿元状态）
# ----------------------------------------------------------------------------
# ★ 生成来源：脚本/分支图/翼的螺旋_分支图/winged_darkness_quest_graph.json
#   （正式生成器 tools/gen_variables.py 后置；本轮为手工对齐，改 JSON 后需重跑）
# ★ 单一事实源：canonical 线索 ID 的定义在 data/clues.rpy；本文件只声明容器与计数
# ============================================================================

init python:
    # 🔴 2026-09-24 禁用 hash_seen：防止 hash64 大整数作为 array 索引
    # （已在 config.py 设为 False，此处为双保险）
    # ⚠ 不需要 import renpy，它已经是全局可用的
    renpy.config.hash_seen = False


## ---- 单稿状态（run state）：随存档回退 ----
default collected = []          # 已持有的 canonical ID（H/R/U）
default clue_order = []         # 玩家获取顺序（决定手帐排列）
default clue_meta = {}          # cid -> { title, text, category }
default timeline_marks = {}     # 时间轴页数据（2026-09-15 G-02）：day -> { slot_idx: bool在场 }
                                #   只经 systems/notebook.rpy 的 add_timeline_mark() 写入（幂等）；
                                #   渲染走 timeline_row()，绝不直接读本变量于 screen。回档即回退（run state）。

## ---- 玩法增强 2026-09-16（崩坏系 Meta 化 · design/Meta化转译设计_崩坏系_20260916.md §5）----
##   手帐解构四模式的 run-state 容器（全部只动显示面，判定面 collected 保持不变）：
default attempt_log = []        # 「我的推理」：玩家组合尝试留痕（手帐草稿页；零计数、零判对错）
                                #   元素 {c1, c2}；成/败都留一次（无序对判重，见 attempt_keys）
default attempt_keys = set()    # 组合尝试判重（无序对；不参与任何判定）
default ink_opened = {}         # 墨痕已翻开：cid -> True（只记状态，零判定）
default runtime_annotations = {}  # M2 运行时追记表：cid -> [ (layer, line), ... ]
                                #   与 data/clues.rpy 的 CLUE_ANNOTATIONS（define）合并显现；
                                #   纪律 C.3b：只写追问，不写结论
default hidden_clue_ids = []     # M3 隐藏列表（保序；hide_clue 追加；notebook 左栏渲染占位行）
                                #   与 clue_order 正交：clue_order 移除的 cid 落到这里
                                #   渲染一行「（已抹）」——空缺本身即叙事（P4 挂点①，2026-09-16）
                                #   ⛔ 不参与任何判定：has(cid) 仍 True（collected 未动）
default hidden_clue_positions = {}  # M3 隐藏位置：cid -> 被 remove 前的原 index（2026-09-16 14:0x 修正）
                                #   修 UI 把占位行 append 到末尾的坑（真机 q1/q4 抓到）：
                                #   clue_rows_by_cat 按 (visible+hidden 合并、按原位置重排、再按 category 过滤)
                                #   渲染，占位行出现在原 cid 位置而非列表末
default layer = 0               # 当前抵达的解答层（0–6，对应 L0–L6 六层；⛔ 2026-09-13 更正：原注释"0–5"为五层旧口径）
default trust_kazuki = 70       # 对叙述者香月的信任度（0–100，不显示给玩家）
default evidence_score = 0      # 已确证线索数（0–40，只做进度反馈，不参与结局判定）

## ---- 场景内循环查看去重（ch01 局部 UI 状态）----
## 由 ch01 的 menu 循环读取：$ letter_seen.add("H24") / if "H24" not in hall_seen
## 这两项本属"单稿状态"，与 layer/collected 同层，故统一声明在此；
## ch01.rpy 里的同名 default 属脚手架，接线时须删除（否则 default 二次赋值报错）。
default hall_seen = set()       # 门厅循环查看已读项
default letter_seen = set()     # 两封信循环查看已读项

## ---- N1 描述框：输入匹配见 systems/describe_panel.rpy ----
default desc_fail_count = 0     # N1 描述失败计数

## ============================================================
## ch3_makkato_conclusion 段 A 发现式问答（Y3 落地 · 2026-10 B 类假交互修复）
##   原段 A 朗读化「（我自己把材料连起来）」→ 改为玩家用 describe_panel
##   描述推断「凶手为什么不拆信/不写清楚」→ 推断「不识日语 / 是外国人」。
##   匹配规则：描述含未被明确否定的 KEYWORDS_CONCLUSION 项 → 通过；否则静默失败弹回。
##   实现位置：d7_church.rpy ch3_conclusion_desc（Ren'Py script 模式约束：不用裸 for）
##   依据：重写草案 §示例 2 · 03 GDD §3.4 · H.3.4b 判据③「提出-坐实由玩家完成」
default conclusion_fail_count = 0     # ch3_makkato_conclusion 描述失败计数
define KEYWORDS_CONCLUSION = ["不识字", "不识日语", "不懂日语", "不会日语", "不识日文", "不懂日文", "不认识字", "不认字", "外国", "外国人", "外语", "不懂语言", "语言不通", "不是日本人"]

init python:
    import re as _ng_re
    import unicodedata as _ng_ud

    _ng_split = _ng_re.compile(r"[,。.!?;:、!\n]|而是|但是|不过")
    _ng_denial = _ng_re.compile(
        r"(?:不是(?:说|說)?|并非|並非|而非|不能(?:说|說|说明|說明|断定|斷定)|"
        r"不代表|不等于|不等於|不意味着|不意味著)"
        r"(?:因为|因為)?(?:凶手|她|他|对方|對方)?(?:真的|确实|確實)?[「『“\"']*$"
    )

    # 接受语义相同的口语和常见繁体，不要求玩家猜中关键词。
    _ng_reading_gap = _ng_re.compile(
        r"(?:[看读讀](?:不懂|不明白)|不(?:会|能)[看读讀])(?:这|這)?(?:日语|日文|日本语|假名|平假名)"
    )
    _ng_traditional = str.maketrans("識語國會認", "识语国会认")

    def n3_matches_language_gap(answer):
        """接受自然表述，但不会把明确否定的说法判为答案。"""
        clean = _ng_re.sub(r"[^\S\n]+", "", _ng_ud.normalize("NFKC", answer))
        clean = clean.translate(_ng_traditional)
        for clause in _ng_split.split(clean):
            phrases = list(_ng_reading_gap.finditer(clause))
            hits = [m.start() for m in phrases]
            for marker in KEYWORDS_CONCLUSION:
                hits.extend(m.start() for m in _ng_re.finditer(_ng_re.escape(marker), clause)
                            if not any(p.start() <= m.start() < p.end() for p in phrases))
            if any(not _ng_denial.search(clause[:start]) for start in hits):
                return True
        return False


## ---- counter 取值范围（供 bump() 夹取）----
define COUNTER_RANGE = {
    "trust_kazuki":   (0, 100),
    "evidence_score": (0, 40),
    "layer":          (0, 5),
}


## ---- 尾声双线回忆 · 周目 & F.7 计数（Round 3 · S3F）----
## 依据：design/gdd/07_尾声双线回忆系统.md §③ 与 design/script/重写草案/ch03_v2.1_尾声重构.md §④.3
## ★ week_count = 周目计数（1=一周目 / 2=二周目 / 3=三周目）
##   默认 1；进入周目时由 ch01 入口（script/d1_arrival.rpy:30
##   `week_count = min(persistent.week_ever_reached, 3)`）从持久层锁定。
##   ⚠️ 2026-11-07 订正：旧注释称"由持久层 week_count 覆盖"——该持久字段全库不存在
##   （持久层只有 week_ever_reached）；按真实入口改名，避免后续照注释接到空值。
##   ch3_dual_memory 只在 week_count == 2 触发；三周目直跳 final。
## ★ f7_marker_click_count = F.7 极轻记号累计点击次数（仅统计、不判定）
## ★ f7_marker_clicked = 本次触发暗线的布尔（f7_entry menu 内赋值）
## ★ 变量在 ch3_dual_memory_f7_entry menu 内读写；无裸 for 循环
default week_count              = 1       # 周目计数（1/2/3）
default current_chapter         = ""     # 当前章节名（章首记录，用于槽位 meta 显示）
default f7_marker_click_count   = 0       # F.7 累计点击次数
default f7_marker_clicked       = False   # F.7 本次是否被点击（bool）
# 推理展示默认档位（persistent，跨会话保留）：L1=结论 / L2=推导 / L3=证明
default persistent.reasoning_mode = "L1"


## ---- 跨稿元状态（meta state）：persistent，回档/读档不回退 ----
## 依据 ADR-004：这 3 项一旦退化为普通变量，追记 / 谱系图 / N6 触发将集体失效（且不报错）。
## 依据 ADR-007 §3.1（EP-03 S01）：追加周目层 persistent 键（week_ever_reached / locked_features）。
# 🔴 注意：此 init python 块必须在 gui.init() 之前执行（offset=-10 已在文件顶部声明）
init python:
    # 🔴 类型转换保护：必须在 gui.init() 之前执行，防止 _style_reset 访问 _seen_* 时崩溃
    # Ren'Py 的 RevertableSet/RevertableDict 在内部可能被转换为 numpy 数组导致 IndexError
    # 解决方案：强制使用普通 Python set/dict
    _ps = persistent
    
    # _seen_ever, _seen_images, _seen_audio: 使用普通 dict（与 Ren'Py 内部存储格式一致）
    for _key in ("_seen_ever", "_seen_images", "_seen_audio"):
        _old = getattr(_ps, _key, None)
        # 如果是 RevertableSet/RevertableDict，转换为普通 dict 保留数据
        if _old is None:
            setattr(_ps, _key, {})
        elif hasattr(_old, 'items'):
            # RevertableDict 或普通 dict
            setattr(_ps, _key, dict(_old))
        elif hasattr(_old, '__iter__') and not isinstance(_old, (str, bytes)):
            # RevertableSet 或普通 set，转为 dict（value=True）
            try:
                setattr(_ps, _key, {item: True for item in _old})
            except Exception:
                setattr(_ps, _key, {})
    
    # _seen_translates: 使用普通 set
    _old_translates = getattr(_ps, "_seen_translates", None)
    if _old_translates is None:
        setattr(_ps, "_seen_translates", set())
    elif hasattr(_old_translates, '__iter__') and not isinstance(_old_translates, (str, bytes)):
        try:
            setattr(_ps, "_seen_translates", set(_old_translates))
        except Exception:
            setattr(_ps, "_seen_translates", set())
    
    # 确保其他 persistent 键有默认值
    if persistent.max_layer_ever is None:        persistent.max_layer_ever = 0
    if persistent.achieved_endings is None:      persistent.achieved_endings = []
    # 🔴 2026-10-11 补（主人裁定 C1）：失败结局 / 回主线足迹**两个独立键**。
    #   ⭐ 来历：原只有 `e_bad_ends` 一个键，且**语义混用**（既装「被杀死/冻死/迷失/
    #      误判密室/中途离席」＝真失败，又装「找到他 / 走进空屋 / 独自去湖边」＝
    #      **回主线足迹**，见 d4_branch_snow.rpy:210/232/270 与 d5_branch_sunset.rpy:161）。
    #   且原写入统一用 `list(set(...))` ⇒ **时序丢失**（受 PYTHONHASHSEED 影响）。
    #   ⇒ 现拆两键 ＋ 统一走 `register_bad_end()` / `register_rejoin_trace()`
    #     （systems/flags.rpy）**有序 append**（幂等：同值只记首次）。
    #   ⛔ 两键均为**跨周目元状态**，⛔ 不参与层门 / 不参与 achieved_endings。
    if persistent.e_bad_ends is None:            persistent.e_bad_ends = []
    if persistent.e_rejoin_traces is None:       persistent.e_rejoin_traces = []
    if persistent.n6_seen is None:               persistent.n6_seen = False
    # 🔴 2026-10-13 补：《鸦》DLC（野户村篇）两个专属键。
    #   ⭐ 语义＝「走到那个独立内容的哪个收束」；⛔ 与层／周目／结局槽位**完全无关**
    #     （`persistent.achieved_endings` 只装苍鸦城的一至六层与 E7，
    #      DLC 结局进那里会让玩家面误报「〔E1〕演出说」，判据 35dw 同源）。
    #   ⇒ 写入点唯一：`systems/nohu_explore.rpy` 的 `nohu_record_ending()`。
    if persistent.nohu_ending is None:           persistent.nohu_ending = ""
    if persistent.nohu_seen is None:             persistent.nohu_seen = False
    # 🔴 2026-11-13 补：第三个专属键——「走过岔路」跨周目回顾（主人 opt=add_key_full）。
    #   ⭐ 语义＝「这个收束 ever 走到过」的集合（跨周目追加去重）；⛔ 与层／周目／结局槽位无关。
    #   🔴 零分母：未走过的岔路不进本集合 ⇒ 回顾屏只列已触达的，不显占位／不显总数。
    #   （`nohu_ending` 只记「最后一次」，`nohu_endings_seen` 记「都到过哪些」——两键分工不同。）
    if persistent.nohu_endings_seen is None:     persistent.nohu_endings_seen = []
    if persistent.week_ever_reached is None:     persistent.week_ever_reached = 1
    if persistent.locked_features is None:       persistent.locked_features = {"week_2_dual_memory": False, "week_3_true_ending": False}
    
    # 🔴 隐性矛盾系统 persistent 初始化（2026-09-24 补全）
    if not hasattr(persistent, 'hidden_contradictions_caught') or persistent.hidden_contradictions_caught is None:
        persistent.hidden_contradictions_caught = set()
    if not hasattr(persistent, 'journal_notes') or persistent.journal_notes is None:
        persistent.journal_notes = {}
    # 文件25：旧存档没有该键时建立空表，保持跨周目接口可用。
    if not hasattr(persistent, 'attribution_dlc_edges') or persistent.attribution_dlc_edges is None:
        persistent.attribution_dlc_edges = {}
    # ── register_persistent 并集合并（2026-11-14 主人批准）─────────────────
    # ⭐ 来历：Ren'Py 多来源合并（换机/云同步）默认「取更晚时间戳的整值」，
    #   对只增不减的集合字段意味着同步后一条记录会丢失。
    #   `renpy.register_persistent(field, func)` 让 func(new, old) 返回并集。
    # 取证：Ren'Py 官方文档 save_load_rollback#persistent / persistent API。
    # 覆盖 32 个字段，分四类：
    #   A1 列表并集（有序 append 去重，保留 new 顺序）
    #   A2 集合并集
    #   A3 嵌套 dict 深合并
    #   B  计数器取 max
    # ⛔ 注意：本块在 init python 内执行，须在 gui.init() 之前（本文件顶部 offset=-10 已保证）。

    def _merge_list_union(old, new, current):
        """列表并集：保留 new（较新）顺序，追加 old（较旧）中不在 new 的项（幂等）。
        ⛔ 签名必须三参 (old, new, current)——官方 merge() 按 _changed 时间戳排
        new/old 后以 merge_func(old, new, pval) 调用；写两参会 TypeError。
        ⛔ 不用 set() 去重——列表元素可能是 dict（bookmarks/closure_history 等
        复杂对象），set() 要求可哈希会崩。改用 `in` 线性查（Python 用 __eq__）。"""
        if not isinstance(new, list):
            new = list(new) if new else []
        if not isinstance(old, list):
            old = list(old) if old else []
        return new + [_x for _x in old if _x not in new]

    def _merge_set_union(old, new, current):
        """集合并集。"""
        if not isinstance(new, (set, frozenset)):
            new = set(new) if new else set()
        if not isinstance(old, (set, frozenset)):
            old = set(old) if old else set()
        return set(new) | set(old)

    def _merge_dict_top(old, new, current):
        """顶层 dict 深合并：同为 dict 时递归合并，list/set 时并集，否则取 new。"""
        if not isinstance(new, dict):
            new = {}
        if not isinstance(old, dict):
            old = {}
        _m = dict(old)
        for _k, _v in new.items():
            if _k not in _m:
                _m[_k] = _v
            elif isinstance(_m[_k], dict) and isinstance(_v, dict):
                _m[_k] = {**_m[_k], **_v}
            elif isinstance(_m[_k], (list, set)) and isinstance(_v, (list, set)):
                _m[_k] = _merge_list_union(_m[_k], _v, _m[_k])
            else:
                _m[_k] = _v
        return _m

    def _merge_counter_max(old, new, current):
        """计数器取 max：任一为 None 时按 0 处理。"""
        return max(new or 0, old or 0)

    # A1. 列表并集（18 个；含复杂对象列表，Python `in` 用 __eq__ 去重）
    for _fld in (
        "achieved_endings",          # 结局层号列表
        "bookmarks",                 # 书签（复杂对象列表）
        "closure_history",           # 结案文书（复杂对象列表）
        "e_bad_ends",                # 失败结局 id（有序）
        "e_rejoin_traces",           # 回主线足迹 id（有序）
        "eliminated_rooms",          # 排除法
        "eliminated_suspects",
        "eliminated_weapons",
        "falsified_flags",           # 证伪Flag
        "found_dual_differences",    # 双版本差异
        "l3_variants",               # L3 变体
        "l4_variants",               # L4 变体
        "loop_memories",             # 循环记忆（复杂对象列表）
        "nohu_endings_seen",         # DLC 走过岔路
        "pb_refusal_layers",         # 拒绝层列表
        "private_notes",             # 私人笔记（复杂对象列表）
        "retro_cleared",             # 证伪案
        "unlocked_achievements",     # 成就
    ):
        renpy.register_persistent(_fld, _merge_list_union)

    # A2. 集合并集（3 个）
    for _fld in (
        "checkpoint_unlocked",
        "hidden_contradictions_caught",
        "mm_unlocked",
        "r_key_ach_ids",  # distinct R keys obtained across runs
    ):
        renpy.register_persistent(_fld, _merge_set_union)

    # A3. 嵌套 dict 深合并（4 个）
    for _fld in (
        "ending_variant_seen",       # {层: {变体id: 周目}}
        "unlocked_music",            # {track_id: True}
        "unlocked_cg",               # {cg_id: True} CG 解锁画廊（gallery.rpy:546 累积；gallery.rpy:1913 读）
        "locked_features",           # {特性: True} 跨周目永久解锁（week.rpy:111/115 置位，不可回退）
    ):
        renpy.register_persistent(_fld, _merge_dict_top)

    # B. 计数器取 max（7 个）
    for _fld in (
        "max_layer_ever",
        "week_ever_reached",
        "pb_disagreements",
        "pb_player_led",
        "pb_self_overturns",
        "pb_total_revisions",
        "r_key_ach_count",       # 旧版计数，保留兼容；成就使用 r_key_ach_ids
    ):
        renpy.register_persistent(_fld, _merge_counter_max)
    # ── END register_persistent（30 个字段）────────────────────────────────


## ---- 可访问性档位（单一开关；改档只改这一处）----
## 依 design/系统UX规格 §8.1 与 art-bible §9.5：目标档 Standard（主人已确认推荐档）。
define ACCESSIBILITY_TIER = "Standard"   # Basic / Standard / Comprehensive

## ---- 字号缩放档位（EP-01 S08：五档接口；2026-09-15 三档扩五档）----
## 依据：ADR-005 §3.6 与 EP-01 Story 08；UI诊断报告_20260915 I-01
## 五档：0.75（小）/ 1.0（中，默认）/ 1.25（大）/ 1.5（特大）/ 1.75（最大）
## 0.5 档已废弃：名牌 36→18px 近不可读。
## ⚠ 2026-09-15 起正文（say/choice/history/nvl）随本值缩放（原仅名牌/追记/logo/色盲符号）。
## scale < 0.75 时，serif_font() 自动将 Light 字重降级为 Regular（小字号下过细）
default preferences.text_size_scale = 1.0
