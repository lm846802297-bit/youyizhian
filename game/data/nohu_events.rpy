# ============================================================================
# data/nohu_events.rpy —— 《鸦》DLC（野户村）· 事件表
# ----------------------------------------------------------------------------
# 出处：docs/02_系统设计/鸦DLC_野户村篇_探索玩法设计方案_20261012.md §五·5.4
#       docs/02_系统设计/鸦DLC_全篇施工图_排期表_20261014.md §二／§四／§五
#
# 🔴 2026-10-14 重排（主人 m00281 点名 ① / 照准 m41308 ＋ m41352）：
#    本表由「旧 5 日 4 幕」改为**4 幕 × 约 22 日**，并实装「日到」语义。
#    · 天数锚点回原作正文核过（排期表 §二）：
#      第1日抵达 ／ 第5日薪能祭典 ／ 第6日远臣命案 ／ 第13日乙骨命案
#      ／ 第19日阿啄命案 ／ 第20日被围夜逃 ／ 第22日终局。
#    · `day` ＝ **日到**（第 N 日**及以后**都算命中）；只此一天的节拍写
#      `"day_exact": True`。⇒ 玩家把日子耗在哪里都不影响命案按期发生。
#    · **骨架事件**（祭典／三桩命案／被围）一律 `place` 留空 ⇒ 那天一到就播，
#      ⛔ 不因玩家耗时推迟（三约束之二）。地点类细节拍才写 `place`。
#    · 幕由 `nohu_day` 推导（`NOHU_ACT_DAYS`，见本文件末）——
#      ⇒ 幕推进**不再靠收束事件手动 +1**（旧 `nohu_act_up()` 已降级为同步器）。
#
# 触发条件＝ act ≥ ＋ day（日到）＋ time ＋ place ＋ flag（空即「任意」）；满足且未播过
#   ⇒ `nohu_take_event()` 返回该 id ⇒ 主循环 call `nohu_ev_<id>` 播演出。
#
# ⛔ 事件只推**剧情骨架**（幕的推进、村民遭遇、关键发现）；
#    可收集的现象一律走 `NOHU_SITES` 热点（玩家主动点才拿到）。
# ⛔ 照原作揭示顺序：该幕不点破的东西，事件里也不许点破。
# ⛔ 玩家面避 MODERN 词（结局／路线／选项／机制）——判据 check_my_text_style.py。
# ============================================================================
init offset = -1


init python:
    # id     → 对应 label `nohu_ev_<id>`
    # act    → 从第几幕起可能触发（1–4）
    # day    → **日到**：第 N 日及以后命中（None＝任意）
    # day_exact → True＝只在该日命中（日到例外的少数节拍，如抵达当天的走访）
    # time   → "早"/"昼"/"黄昏"/"夜"（None＝任意）
    # place  → 地点 id（None＝任意）
    # flag   → 需要 store.nohu_flags 里为真的键（None＝无）
    # parent → 幕收束事件标记（幕现在由天数推导；此字段仅供人读与旧器校对）
    # once   → True＝只播一次（默认 True）
    NOHU_EVENTS = [
        # ---------------- 第一幕 · 抵达与滞留（第 1–5 日）----------------
        {"id": "wake",        "act": 1, "day": 1, "day_exact": True, "time": "早", "place": "village_in"},
        {"id": "no_way_out",  "act": 1, "day": 9, "time": "黄昏", "place": "road_end"},
        {"id": "kagura",      "act": 1, "day": 5, "time": "黄昏", "place": None},
        {"id": "act1_close",  "act": 1, "day": 5, "time": "夜", "place": None,
         "parent": "act1"},

        # ---------------- 第二幕 · 远臣命案（第 6–13 日）----------------
        {"id": "endo_death",  "act": 2, "day": 6, "time": "早", "place": None},
        {"id": "first_body",  "act": 2, "day": 6, "time": None, "place": "heron_pond"},
        {"id": "cry_night",   "act": 2, "day": 8, "time": "夜", "place": "senbon"},
        {"id": "attic_day",   "act": 2, "day": 9, "time": "昼", "place": "attic"},
        {"id": "ebisu_death", "act": 2, "day": 13, "time": "早", "place": None},
        {"id": "act2_close",  "act": 2, "day": 13, "time": "夜", "place": None,
         "parent": "act2"},

        # ---------------- 第三幕 · 人偶与仓库（第 14–19 日）----------------
        {"id": "ruin_found",  "act": 3, "day": 14, "time": "昼", "place": "ruin"},
        {"id": "kuzuya_death","act": 3, "day": 19, "time": "早", "place": None},
        {"id": "act3_close",  "act": 3, "day": 19, "time": "夜", "place": None,
         "parent": "act3"},

        # ---------------- 第四幕 · 终局（第 20–22 日）----------------
        {"id": "cornered",    "act": 4, "day": 20, "time": "昼", "place": None},
        {"id": "palace_open", "act": 4, "day": 20, "time": None, "place": "palace",
         "parent": "act4"},
    ]

    # 🔴 幕的起日（唯一事实源＝玩家走过的日子）——`nohu_sync_act()` 读它对齐 `nohu_act`。
    #    ⚠️ 与 `NOHU_EVENTS` 里各骨架事件的 `day` 必须一致（改一处必改另一处）。
    NOHU_ACT_DAYS = [
        (1, 1),    # 第一幕 · 抵达与滞留
        (2, 6),    # 第二幕 · 远臣命案
        (3, 14),   # 第三幕 · 人偶与仓库
        (4, 20),   # 第四幕 · 终局
    ]

    # 一幕的「收束事件」（parent 指向它）：⚠️ 幕推进现在由天数推导，
    #   本函数只用于文档校对／旧存档核对，⛔ 不在主循环里驱动幕。
    def nohu_act_closer(act):
        for _e in NOHU_EVENTS:
            if _e.get("parent") == "act%d" % int(act):
                return _e["id"]
        return None
