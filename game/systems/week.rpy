# ============================================================================
# systems/week.rpy —— 周目系统（混合持久化）
# ----------------------------------------------------------------------------
# ★ 依据 ADR-007 §3.2（EP-03 S02）：周目层接口，落在 persistent 子结构上。
# ★ 状态二分铁律（ADR-004）沿用：
#     · run state（随存档回退）：week_count（当前周目，本次运行）
#     · persistent（跨存档、不可回退）：week_ever_reached / locked_features
# ★ 触发判据 = persistent.week_ever_reached >= N（历史解锁，跨存档）。
#   week_count 仅作 run state 标记当前周目，不参与解锁判定。
#   ⚠️ 2026-11-07 实测订正：业务代码仍有 20+ 处门控直接读 store.week_count
#     （epilogue.rpy:93/251/255/544/1311、theater.rpy:881、retrial.rpy:85 等）。
#     行为正确——因 ch01 入口 script/d1_arrival.rpy:30 每次进场从 week_ever_reached 锁定；
#     ⛔ 但新增门控请走 check_weekN_unlocked() 或 persistent.week_ever_reached，
#     ⛔ 别再扩 store.week_count 口径（两种口径并存＝易漂移）。
# ★ init offset = -1：在 data/ 之后、玩法层之前（与 systems/flags.rpy 同层）。
# ============================================================================
init offset = -1

init python:

    def _ensure_week_persistent():
        """防御性兜底：确保周目层 persistent 键已初始化（幂等）。

        正常路径由 data/variables.rpy 的 init python 块初始化；
        此处兜底以应对「旧 persistent 载入 / 键被外部清空」的边界，
        避免 check_* / record_* 读取 None 抛异常。

        旧存档修复：若正式结局记录仍在，但周目/最高层元数据被重置，
        从 achieved_endings 与 ending_weeks 恢复解锁值。失败标记不授予层级；
        旧版 maid_kill 若是唯一 L4 证据，则清理它写入的假结局和假解锁，
        除非存档还证明玩家完成过正式 L4 或更高层结局。
        """
        try:
            _week = int(getattr(persistent, "week_ever_reached", 1) or 1)
        except (TypeError, ValueError):
            _week = 1
        persistent.week_ever_reached = max(1, _week)

        try:
            _max_layer = int(getattr(persistent, "max_layer_ever", 0) or 0)
        except (TypeError, ValueError):
            _max_layer = 0
        persistent.max_layer_ever = max(0, _max_layer)

        _features = getattr(persistent, "locked_features", None)
        try:
            _features.setdefault("week_2_dual_memory", False)
            _features.setdefault("week_3_true_ending", False)
        except (AttributeError, TypeError):
            _features = {
                "week_2_dual_memory": False,
                "week_3_true_ending": False,
            }
        persistent.locked_features = _features

        if getattr(persistent, "achieved_endings", None) is None:
            persistent.achieved_endings = []

        _recorded_layers = set()
        _ending_sources = [getattr(persistent, "achieved_endings", None)]
        _ending_weeks = getattr(persistent, "ending_weeks", None)
        try:
            _ending_sources.append(_ending_weeks.keys())
        except (AttributeError, TypeError):
            pass
        for _source in _ending_sources:
            if _source is None:
                continue
            for _raw_layer in _source:
                if isinstance(_raw_layer, bool):
                    continue
                try:
                    _layer = int(_raw_layer)
                except (TypeError, ValueError):
                    continue
                if 1 <= _layer <= 7:
                    _recorded_layers.add(_layer)

        # 旧版 maid_kill 曾错误调用 record_ending(4)，同时留下
        # maid_killed_before / l4_variants["maid_watched"]。之前只在元数据已重置时
        # 过滤这个 L4；旧档若已存 week=2 / max_layer=4 / 解锁标志，错误进度仍会生效。
        _l4_variants = getattr(persistent, "l4_variants", None) or ()
        _has_maid_kill_marker = (
            bool(getattr(persistent, "maid_killed_before", False))
            or "maid_watched" in _l4_variants
        )
        # `first_week_l4_complete` predates the variant-tag consumer and is set
        # only after the formal L4 epilogue. Keep it as independent proof for
        # legacy saves whose `l4_variants` list is absent or incomplete.
        _has_completed_l4_variant = (
            bool(getattr(persistent, "first_week_l4_complete", False))
            or any(
                _variant in _l4_variants
                for _variant in ("truth", "unresolved", "killed")
            )
        )
        _has_higher_ending = any(_layer > 4 for _layer in _recorded_layers)
        _has_legacy_maid_l4 = (
            _has_maid_kill_marker
            and not _has_completed_l4_variant
            and not _has_higher_ending
            and 4 in _recorded_layers
            and persistent.week_ever_reached <= 2
            and persistent.max_layer_ever <= 4
        )
        if _has_legacy_maid_l4:
            _recorded_layers.discard(4)

        if _has_legacy_maid_l4:
            # Repair the already-contaminated legacy profile, not only the recovery
            # case where week/max metadata happened to be reset. A completed L4/L5+
            # marker above prevents this branch, preserving real progress.
            def _is_layer_four_record(_value):
                if isinstance(_value, bool):
                    return False
                try:
                    return int(_value) == 4
                except (TypeError, ValueError):
                    return False

            persistent.achieved_endings = [
                _value for _value in (persistent.achieved_endings or [])
                if not _is_layer_four_record(_value)
            ]
            for _field in ("ending_weeks", "ending_variant_seen"):
                _records = getattr(persistent, _field, None)
                try:
                    for _key in list(_records.keys()):
                        if _is_layer_four_record(_key):
                            del _records[_key]
                except (AttributeError, TypeError):
                    pass

            # These counters were raised by record_ending(4). Rebuild them from
            # the remaining formal endings so their max-merge registration cannot
            # keep granting the false L4 on later loads.
            _valid_recorded_max = max(_recorded_layers) if _recorded_layers else 0
            if persistent.max_layer_ever >= 4:
                persistent.max_layer_ever = _valid_recorded_max
            else:
                persistent.max_layer_ever = max(
                    persistent.max_layer_ever,
                    _valid_recorded_max,
                )
            _valid_recorded_week = max(
                (week_for_layer(_layer) for _layer in _recorded_layers),
                default=1,
            )
            persistent.week_ever_reached = _valid_recorded_week
            if persistent.week_ever_reached < 2:
                persistent.locked_features["week_2_dual_memory"] = False
                persistent.locked_features["week_3_true_ending"] = False
                _achievements = getattr(persistent, "unlocked_achievements", None) or ()
                try:
                    persistent.unlocked_achievements = [
                        _achievement for _achievement in _achievements
                        if _achievement != "first_week2"
                    ]
                except TypeError:
                    pass

        if _recorded_layers:
            _recorded_max_layer = max(_recorded_layers)
            if _recorded_max_layer > persistent.max_layer_ever:
                persistent.max_layer_ever = _recorded_max_layer

            _recorded_week = max(week_for_layer(_layer) for _layer in _recorded_layers)
            if _recorded_week > persistent.week_ever_reached:
                persistent.week_ever_reached = _recorded_week

        if persistent.week_ever_reached >= 2:
            persistent.locked_features["week_2_dual_memory"] = True
            try: unlock_achievement("first_week2")
            except Exception: pass
        if persistent.week_ever_reached >= 3:
            persistent.locked_features["week_3_true_ending"] = True
            try: unlock_achievement("first_week3")
            except Exception: pass

    def check_week2_unlocked():
        """二周目是否解锁（历史达 >= 2）。对应 GDD-07 尾声双线 dual_memory。"""
        _ensure_week_persistent()
        return persistent.week_ever_reached >= 2

    def check_week3_unlocked():
        """三周目是否解锁（历史达 >= 3）。对应真相结局 E6 / N6' 路径。

        ⚠️ 2026-10-30 全库扫（判据 35zm）：本函数**目前零外部调用**——
        三周目门控在业务代码里是 3 处**内联** `persistent.week_ever_reached >= 3`
        （`epilogue.rpy:49`／`sci_occult_dual_epilogue.rpy:10`／`sci_occult_dual.rpy:94`）。
        对比 `check_week2_unlocked` 有 32 处调用、另有 12 处内联 ⇒ 两周目的口径不一致。
        ⛔ **现阶段故意不统一**：那 3 处行为正确，改成调用会让已跑通路径重新暴露风险。
        真要做统一，须单独一轮、逐处改并逐处真机验（⛔ 不要顺手改）。
        """
        _ensure_week_persistent()
        return persistent.week_ever_reached >= 3

    def week_for_layer(layer):
        """⭐ C 方案（2026-10-10 主人裁定）：**周目 = 认知深度（已达最高层）**。

        语义（新）：
          · 一周目 = 玩家**尚未抵达 L4**（哪怕重开很多次、达成过 E1/E2/E3）
          · 二周目 = 已达 **L4**（E4/E5 起）——「拆穿你信过的东西」需要先信过
          · 三周目 = 已达 **L5 及以上**（E5/L5 达成 → E6／N6′ 门槛）

        ⚠️ 为什么改（2026-10-10 主人指出语义错位）：
          原实现是**计数语义**（通关第 N 次 ⇒ 解锁第 N+1 周），
          而游戏内容（二周目异变 BG／dual_memory／三周目 E6）是**认知语义**。
          ⇒ 玩家在 D4 选「我相信木更津」（E1，只到 L1）也会被推进到二周目，
            与「周目＝知道得多深」的叙事完全不符。

        ⭐ 判据出处：真相圣经 A.5／H.5（周目×层×结局总表）＋
           §1.6.4「一周目＝写出一稿，二周目＝重读这一稿」——
           重读的前提是**读完了**（L4 是「拆穿你信过的东西」的分水岭）。
        """
        try:
            _l = int(layer)
        except Exception:
            return 1
        if _l >= 5:
            return 3          # L5 及以上（E5/E6/E7）⇒ 三周目
        if _l >= 4:
            return 2          # L4（E4/E5）⇒ 二周目
        return 1              # L1–L3（E1/E2/E3）⇒ 仍是一周目

    def record_ending_reached(ending_id, week):
        """记录一次「达成结局」，并推进周目层历史（ADR-007 §3.2）。

        参数：
          ending_id —— 结局标识（str/int，进 persistent.achieved_endings，判重）
          week      —— 达成时所处周目（run state week_count）

        🔴 2026-10-10 主人裁定 C：周目推进改为**按认知深度**（见 week_for_layer）。
           · 旧行为：通关第 N 周 ⇒ 解锁第 N+1 周（计数语义）
           · 新行为：已达 L4 ⇒ 二周目；已达 L5+ ⇒ 三周目（认知语义）
           · ⛔ 兼容纪律：**只升不降**——旧存档已推进过的周目不回退，
             避免老玩家已有内容（二周目异变/dual_memory）突然消失。

        行为（均幂等）：
          1. persistent.week_ever_reached 按 week_for_layer(ending_id) 推进（只升不降）
          2. persistent.achieved_endings 追加 ending_id（已存在则不重复）
          3. persistent.locked_features 按已解锁的下周目置位
        """
        _ensure_week_persistent()
        if ending_id not in persistent.achieved_endings:
            persistent.achieved_endings.append(ending_id)
        advance_week_for_layer(ending_id)

    def advance_week_for_layer(layer):
        """按已达认知层解锁周目，不登记正式结局。"""
        _ensure_week_persistent()
        _next = week_for_layer(layer)
        if _next > persistent.week_ever_reached:
            persistent.week_ever_reached = _next
        # ⭐ locked_features 按**实际已达**读（不用 _next，避免「只升不降」时漏置位）
        if persistent.week_ever_reached >= 2:
            persistent.locked_features["week_2_dual_memory"] = True
            try: unlock_achievement("first_week2")
            except Exception: pass
        if persistent.week_ever_reached >= 3:
            persistent.locked_features["week_3_true_ending"] = True
            try: unlock_achievement("first_week3")
            except Exception: pass


# ------------------------------------------------------------------
# P2-2 二周目场景 BG 异变（2026-09-20）
#   二周目重访指定场景时换衰败/异变变体，不加解释文本，让玩家自己发现。
#   红线：异变 BG 不含任何判定信息；一周目绝不出现。
#   关联：docs/02_系统设计/三类AVG玩法借鉴与落地清单_20260918.md §五-③
# ------------------------------------------------------------------

# BG 异变映射表：常态 BG -> 二周目异变 BG（仅列已有衰败变体的场景）
define BG_WEEK2_VARIANTS = {
    # 鸦舍鸟笼塔：常态 -> 63c 空笼荒废（笼门脱落、只剩羽毛与骨骼、无鸟）
    "bg_raven_tower": "bg_raven_tower_63c",
    # 温室：常态 -> 废墟（玻璃碎裂、植物枯死、铁架锈蚀）
    "bg_greenhouse": "bg_greenhouse_ruins",
    # 蔷薇园藤架：常态 -> 干涸枯败（蔷薇全枯死、喷泉干涸、天光惨白）
    "bg_rose_pergola": "bg_rose_pergola_drought",
}

init python:
    def get_week2_bg(bg_name):
        """获取二周目异变 BG。
        二周目已解锁且 bg_name 在映射表中时返回异变 BG，否则返回原 BG。
        用法：scene expression get_week2_bg("bg_raven_tower") with dissolve
        """
        if check_week2_unlocked() and bg_name in BG_WEEK2_VARIANTS:
            return BG_WEEK2_VARIANTS[bg_name]
        return bg_name


# ------------------------------------------------------------------
# P1-A 二周目BG渐进式异化（2026-09-20 · 代码框架，美术待补）
#   现有 get_week2_bg() 是一次性替换（二周目一进入就换衰败变体）。
#   渐进式：按重访次数分层——第1次多一处不对劲，第2次再多一处，第3次全面衰败。
#   关联：design/纸嫁衣设计融合_挂点方案_20260920.md §3.10
#   美术状态：中间变体BG（v1/v2）待外发，当前用现有全面变体兜底（效果降级为一次性替换）
# ------------------------------------------------------------------

# BG渐进式异化映射表：常态 BG -> [第1次重访变体, 第2次重访变体, 第3次重访变体(全面衰败)]
define BG_WEEK2_PROGRESSIVE = {
    # 鸦舍鸟笼塔：v1=鸟少了一只 / v2=笼门脱落 / v3=全面荒废
    "bg_raven_tower": [
        "bg_raven_tower_63b",   # v1 中间状态（日光洒入、笼门大开，mean=92.7）
        "bg_raven_tower_63b",   # v2 暂用同v1（等美术补笼门脱落版）
        "bg_raven_tower_63c",   # v3 全面荒废
    ],
    # 温室：v1=一片叶子黄了 / v2=玻璃裂了一道缝 / v3=全面废墟
    "bg_greenhouse": [
        "bg_greenhouse_81b",    # v1 中间状态（枝叶枯黄、藤蔓断裂，mean=67.7）
        "bg_greenhouse_81b",    # v2 暂用同v1（等美术补玻璃裂缝版）
        "bg_greenhouse_ruins",  # v3 全面废墟
    ],
    # 蔷薇园藤架：v1=一朵蔷薇枯了 / v2=喷泉水位降了 / v3=全面干涸
    "bg_rose_pergola": [
        "bg_rose_pergola_withered_v1",  # v1 半枯（mean≈63）
        "bg_rose_pergola_withered_v2",  # v2 枯败（mean≈58）
        "bg_rose_pergola_drought",      # v3 全面干涸
    ],
}

init python:
    # 重访次数记录（run state，随存档回退；不是persistent——读旧档回到对应次数）
    if not hasattr(store, "bg_visit_count"):
        store.bg_visit_count = {}  # bg_name -> int

    def get_week2_bg_progressive(bg_name):
        """渐进式二周目BG异变：按重访次数返回对应层级的变体。
        二周目未开启 → 返回原BG。
        不在渐进表中的 → 回退到现有一次性替换逻辑 get_week2_bg()。
        用法：scene expression get_week2_bg_progressive("bg_raven_tower") with dissolve
        """
        if not check_week2_unlocked():
            return bg_name
        if bg_name not in BG_WEEK2_PROGRESSIVE:
            # 不在渐进表中的，回退到现有一次性替换
            return get_week2_bg(bg_name)
        # 记录重访次数（每次调用+1）
        count = store.bg_visit_count.get(bg_name, 0) + 1
        store.bg_visit_count[bg_name] = count
        # 取对应层级（第1次重访=index 0，超过列表长度用最后一项兜底）
        variants = BG_WEEK2_PROGRESSIVE[bg_name]
        idx = min(count - 1, len(variants) - 1)
        return variants[idx]
