# ==========================================================================
# tests_yyza.rpy · 甲9：用引擎自带的 testcase DSL 做「真回归」
# 2026-10-25（RenPy 引擎逆向 甲档第 9 项）
#
# 为什么建这个文件：
#   项目原有 20+ 个手写探针（`_*probe*.rpy`），它们只会「记一行读数」，
#   失败靠人肉看日志，且没有退出码。引擎自带 test DSL 有：
#     · assert / until / repeat（真断言，不是记数）
#     · screenshot（**像素级**比对，带 max_pixel_difference 容差）——项目此前完全没有
#     · 退出码（CI 可直接判红绿）
#     · 汇总报告（--report-detailed）
#   ⇒ 新验证一律写 testcase；老探针不迁移（它们已验收通过，改造无收益）。
#
# ⚠️ 三条实测边界（别踩）：
#   1. 入口是 `renpy.exe <项目目录> test [case]`，⛔ **不是** `run --test`（全引擎零命中）。
#   2. 它**不是**真 headless——会开窗口（testexecution.py 的 uses_display=True）。
#   3. `_test.timeout` 默认 5 秒（renpy/test/testsettings.py:73）⇒ 本项目长转场/长演出
#      必须抬到 20 秒，否则报的是「假超时」而不是真失败。
#
# 安全运行（在项目根目录；自动复制工程并隔离全部存档）：
#   python tools/run_yyza_tests.py yyza_smoke
#   python tools/run_yyza_tests.py yyza_ending_records
#   首次建基线：追加 --overwrite_screenshots
#
# 🔴 像素基线（实测，2026-10-25）：
#   · 落盘位置是 **`<basedir>/tests/screenshots/`**（＝`YYZA/tests/screenshots/`，⛔ 不在 game/ 下）。
#   · 失败时会同目录留下 `<name>.new.png` / `<name>.diff.png` —— **属运行产物**，别入库、要定期清。
#   · 引擎本应在文件名拼 commit 短哈希（`renpy/test/testast.py:1528`），但本机实测**没拼**
#     （文件名就是 main_menu.png），所以基线是稳定的、可入库——但见下条。
#   · ⚠️ 含**逐帧变化**的画面（本项目标题画面有动效、胶片颗粒 shader 靠 u_time 逐帧抖）
#     ⇒ 像素差永远 > 0，必须给 `max_pixel_difference` 容差，或干脆不截图只做功能断言。
# ==========================================================================

init python:
    # 长转场别用默认 5 秒（那条报错会误导人以为是功能坏了）
    _test.timeout = 20.0
    _test.transition_timeout = 20.0

    def _test_snapshot_persistent_fields(names):
        """Keep persistent test fixtures from adding empty progress markers."""
        snapshot = {}
        for name in names:
            present = name in persistent.__dict__
            value = getattr(persistent, name, None)
            if isinstance(value, list):
                value = list(value)
            elif isinstance(value, dict):
                value = dict(value)
            elif isinstance(value, set):
                value = set(value)
            snapshot[name] = (present, value)
        return snapshot

    def _test_restore_persistent_fields(snapshot):
        for name, (present, value) in snapshot.items():
            if present:
                setattr(persistent, name, value)
            else:
                persistent.__dict__.pop(name, None)

    def _test_cleanup_ending_persistent():
        replay_snapshot = getattr(persistent, "_replay_test_saved_endings", None)
        if isinstance(replay_snapshot, dict):
            _test_restore_persistent_fields(replay_snapshot)
        persistent.__dict__.pop("_replay_test_saved_endings", None)
        persistent.__dict__.pop("_replay_test_screen_layer", None)

        bad_end_snapshot = getattr(store, "_persistent_snapshot", None)
        if isinstance(bad_end_snapshot, dict):
            _test_restore_persistent_fields(bad_end_snapshot)
        store.__dict__.pop("_persistent_snapshot", None)

        maid_route_snapshot = getattr(persistent, "_maid_watch_route_snapshot", None)
        if isinstance(maid_route_snapshot, dict):
            _test_restore_persistent_fields(maid_route_snapshot)
        persistent.__dict__.pop("_maid_watch_route_snapshot", None)

        week_progress_snapshot = getattr(persistent, "_week_progress_test_snapshot", None)
        if isinstance(week_progress_snapshot, dict):
            _test_restore_persistent_fields(week_progress_snapshot)
        persistent.__dict__.pop("_week_progress_test_snapshot", None)

        week_start_store_snapshot = getattr(store, "_week_start_test_store_snapshot", None)
        if isinstance(week_start_store_snapshot, dict):
            for name, (present, value) in week_start_store_snapshot.items():
                if present:
                    setattr(store, name, value)
                else:
                    store.__dict__.pop(name, None)
        store.__dict__.pop("_week_start_test_store_snapshot", None)


# These testcases deliberately overwrite persistent fields. Refuse to run tests
# from the source project: --savedir alone still leaves Ren'Py test persistence
# in the source tree. The isolated runner copies the project and changes
# config.save_directory before starting Ren'Py.
init 999 python:
    import os as _yyza_os

    _yyza_args = getattr(getattr(renpy, "game", None), "args", None)
    if (getattr(_yyza_args, "command", None) == "test"
            and getattr(config, "save_directory", None) == "WingedDarkness-1788970333"):
        _yyza_guard_message = (
            "YYZA tests aborted: run python tools/run_yyza_tests.py from the project root.\n"
        ).encode("utf-8")
        try:
            _yyza_os.write(2, _yyza_guard_message)
        except OSError:
            pass
        _yyza_os._exit(2)


testsuite yyza_smoke:

    testcase boot_menu:
        description "标题画面起·按钮在"
        pause 0.5
        assert screen "main_menu"
        assert "开始" timeout 5.0
        # ⛔ 这里**不截图**：标题画面自带动效（且每次运行相位不同），实测同一基线
        #    两次运行差 53,016 像素、抬到 8% 容差**仍红**——这种基线只会长期假红，
        #    把人训练成「看到红就忽略」，比没有更坏（判据：恒绿不可信 ⇄ 恒红也不可信）。
        #    像素回归交给下面的 pixel_regression_static（静态画面，容差 0）。

    # ⛔ 曾试图建一条「静态画面像素基线」（renpy.scene() + Solid 铺满 → screenshot 容差 0）。
    #    实测**不可用**：同一台机器、同一 commit、同一静态 Solid，两次运行截图仍有
    #    10,916/577,000 采样点不同（最大单通道差 227），全画面微差 + 局部大差。
    #    原因不在业务画面（Solid 无动画无随机）——量到的差异来自窗口合成/光标/缩放这类
    #    引擎外部因素，靠容差堵不住（容差抬到能过就等于什么都没测）。
    #    ⇒ **结论：本机不建像素门槛**。像素回归要做得可信，得先把「窗口尺寸固定 + 光标不渲染
    #      + 缩放 100%」这套环境钉死，属于另一件事，不在本轮范围。
    #    引擎的 screenshot 能力本身是好的（能落盘、能生成 .diff.png 定位），只是本机环境
    #    不稳定，留着这条记录比留一条恒红的假门禁有价值。

    testcase film_shader_renders:
        description "胶片颗粒 shader 出图"
        # frame_cg_* 是 declare_cg_frame() 在 init 期就构造好的 Composite，
        # 里面已经套了 film_grain() ⇒ 真渲染它 == 真编译 yyza.film。
        $ renpy.show("t_film_cg", what="frame_cg_makkato_lecture")
        pause 0.6
        assert eval renpy.get_renderer_info().get("renderer") == "gl2"
        # ⛔ 这条**不截图**：颗粒靠 u_time 逐帧抖动 ⇒ 任意两帧 100% 像素都不同
        #    （实测 977,604 px 全差）。它要证的是「GLSL 编得过且出图不抛异常」，
        #    assert 到这一行就已经证明了——截图像素基线在这里是纯噪声。
        #    若哪天要验「颗粒真的存在」，正确做法是隔两帧各截一张比**差值幅度**，
        #    而不是比固定基线。
        assert eval renpy.get_renderer_info().get("renderer") == "gl2"
        $ renpy.hide("t_film_cg")

    # ⛔ 曾有一条 start_button_works（click "开始" → assert screen "say"），实测**永远 PENDING**：
    #    summary 记 1 not run、既不算过也不算失败、rc 照旧 0。原因是「点开始」之后正篇开头
    #    有 splash/转场/演出链，test DSL 在这段里推进不到稳定交互态。
    #    ⇒ 一条既不过也不失败的用例比没有更坏（它会让人以为跑过了）。已删除。
    #    要做「进正篇」的自动化，得先在引擎侧解决启动链的等待语义，不在本轮范围。


testsuite yyza_evidence_present:
    testcase d7_kisarazu_after_investigation:
        run Start("ch2_makkato_dead")
        advance until screen "rewind_screen" timeout 18.0
        $ set_story_day(7)
        $ add_clue("R05", silent=True)
        assert eval has("H50") and not has("H13")
        click "离开"
        advance until screen "investigation" timeout 18.0
        assert eval has("H13") and has("H50")
        click "（离开）"
        advance until "（把物证给木更津看。）" timeout 10.0
        click "（把物证给木更津看。）"
        advance until screen "evidence_present_screen" timeout 10.0
        click "木更津悠也"
        click "请君入瓮"
        pause until eval evidence_reaction_pending timeout 10.0
        click "继续"
        assert eval ("person", "kisarazu", "R05") in evidence_present_used_log
        click "木更津悠也"
        click "麦卡托的大礼帽"
        pause until eval evidence_reaction_pending timeout 10.0
        click "继续"
        assert eval ("person", "kisarazu", "H13") in evidence_present_used_log
        click "木更津悠也"
        click "无尾晚礼服"
        pause until eval evidence_reaction_pending timeout 10.0
        click "继续"
        assert eval ("person", "kisarazu", "H50") in evidence_present_used_log
        assert eval not persons_with_evidence_to_offer("d7", ["kisarazu"])
        click "（收起来）"
        advance until "木更津沉静地答道。随后，他默默地迈开了步子。" timeout 10.0


label yyza_test_nohu_explore_after_ch02:
    $ nohu_enter()
    $ nohu_chapter_close("ch02")
    $ nohu_time = "昼"
    jump nohu_loop

label yyza_test_nohu_explore_ruin_morning:
    $ nohu_enter()
    $ nohu_chapter = len(NOHU_CHAPTERS)
    $ nohu_day = 14
    $ nohu_sync_act()
    $ nohu_cur_place = "ruin"
    jump nohu_loop

label yyza_test_nohu_explore_without_event:
    $ nohu_enter()
    $ nohu_chapter_close("ch03")
    jump nohu_loop

testsuite yyza_nohu_hotspot_timing:
    testcase hotspot_starts_ready_story_chapter:
        run Start("yyza_test_nohu_explore_after_ch02")
        pause until screen "nohu_map_screen" timeout 8.0
        click "（在这里看看。）"
        pause until screen "nohu_scene_screen" timeout 8.0
        click pos (653, 481)
        advance until "橘花像平常一样迎接早晨的到来。" timeout 6.0
        assert eval nohu_time == "黄昏" and nohu_pending_chapter is None and not _nohu_cam_pushed

    testcase closeup_finishes_then_dispatches_event:
        run Start("yyza_test_nohu_explore_ruin_morning")
        pause until screen "nohu_map_screen" timeout 8.0
        click "（在这里看看。）"
        pause until screen "nohu_scene_screen" timeout 8.0
        click pos (576, 369)
        pause until screen "nohu_closeup_overlay" timeout 8.0
        assert eval nohu_pending == "ruin_found" and nohu_time == "昼"
        click pos (960, 540)
        advance until "（沿着河走到头，有一间单独的屋子。）" timeout 6.0
        assert eval nohu_time == "昼" and "ruin_found" in nohu_seen_events and not _nohu_cam_pushed
        advance until screen "nohu_map_screen" timeout 8.0
        assert eval nohu_time == "昼"

    testcase stays_in_site_without_story_event:
        run Start("yyza_test_nohu_explore_without_event")
        pause until screen "nohu_map_screen" timeout 8.0
        click "（在这里看看。）"
        pause until screen "nohu_scene_screen" timeout 8.0
        click pos (653, 481)
        advance until "（稻草屋顶挨着稻草屋顶。田里的水亮得刺眼。）" timeout 6.0
        advance until screen "nohu_scene_screen" timeout 6.0
        assert eval nohu_time == "昼" and not nohu_pending and not nohu_pending_chapter and _nohu_cam_pushed

    testcase first_wait_starts_ready_story_chapter:
        run Start("yyza_test_nohu_explore_after_ch02")
        pause until screen "nohu_map_screen" timeout 8.0
        click "（在这里等一会儿。）"
        advance until "橘花像平常一样迎接早晨的到来。" timeout 6.0
        assert eval nohu_time == "黄昏" and nohu_pending_chapter is None


testsuite yyza_knowledge_context:
    testcase conspiracy_enumeration_stays_hidden_until_week_two:
        $ _old_week_ever = getattr(persistent, "week_ever_reached", 1)
        $ persistent.week_ever_reached = 1
        $ _first_week = combo_kg_context("共犯")
        $ _ai_first_week = ai_gate_inject("kisarazu", "几人")
        $ persistent.week_ever_reached = 2
        $ _second_week = combo_kg_context("共犯")
        $ _ai_second_week = ai_gate_inject("kisarazu", "几人")
        $ persistent.week_ever_reached = _old_week_ever
        assert eval _first_week == ""
        assert eval "共犯穷举·结构知识" not in _ai_first_week
        assert eval "二人组共 45 组" in _second_week
        assert eval "共犯穷举·结构知识" in _ai_second_week

    testcase conspiracy_counts_keep_total_and_full_coverage_order:
        $ _old_week_ever = getattr(persistent, "week_ever_reached", 1)
        $ persistent.week_ever_reached = 2
        $ _context = combo_kg_context("共犯")
        $ persistent.week_ever_reached = _old_week_ever
        assert eval _context == "【共犯穷举·结构知识】二人组共 45 组，其中满覆盖 12 组；三人组共 120 组，其中满覆盖 66 组（抗单点失效者仅 3 组）；四人组共 210 组，其中满覆盖 160 组"

    testcase coverage_context_respects_topic_and_truth_unlock:
        $ _old_max_layer = getattr(persistent, "max_layer_ever", 0) or 0
        $ persistent.max_layer_ever = 4
        $ _locked = coverage_kg_context("覆盖率", "L4")
        $ _ai_locked = ai_gate_inject("kisarazu", "覆盖率")
        $ persistent.max_layer_ever = 5
        $ _off_topic = coverage_kg_context("今天天气如何", "L5")
        $ _unlocked = coverage_kg_context("覆盖率", "L5")
        $ _ai_off_topic = ai_gate_inject("kisarazu", "今天天气如何")
        $ _ai_unlocked = ai_gate_inject("kisarazu", "覆盖率")
        $ persistent.max_layer_ever = _old_max_layer
        assert eval _locked == ""
        assert eval _off_topic == ""
        assert eval "L5+P4 可覆盖" in _unlocked
        assert eval "你当前层 L5" in _unlocked
        assert eval "覆盖率结构知识" not in _ai_locked
        assert eval "覆盖率结构知识" not in _ai_off_topic
        assert eval "覆盖率结构知识" in _ai_unlocked


testsuite yyza_ending_records:
    after testcase:
        $ _test_cleanup_ending_persistent()

    testcase maid_watch_gate_requires_repeated_isolated_attention:
        $ _old_attention = getattr(store, "maid_attention", 0)
        $ _old_walked = getattr(store, "walked_with_kisarazu", False)
        $ _old_greeted = getattr(store, "greeted_tsujimura", False)
        $ _old_waved = getattr(store, "waved_at_twins", False)
        $ _old_yugao = getattr(store, "talked_to_yugao", False)
        $ store.walked_with_kisarazu = False
        $ store.greeted_tsujimura = False
        $ store.waved_at_twins = False
        $ store.talked_to_yugao = False
        $ store.maid_attention = 2
        $ _under_threshold = maid_watched()
        $ store.maid_attention = 3
        $ _isolated = maid_watched()
        $ store.walked_with_kisarazu = True
        $ _one_other = maid_watched()
        $ store.waved_at_twins = True
        $ _two_others = maid_watched()
        $ store.maid_attention = _old_attention
        $ store.walked_with_kisarazu = _old_walked
        $ store.greeted_tsujimura = _old_greeted
        $ store.waved_at_twins = _old_waved
        $ store.talked_to_yugao = _old_yugao
        assert eval not _under_threshold
        assert eval _isolated
        assert eval _one_other
        assert eval not _two_others

    testcase maid_watch_failure_is_recorded_without_unlocking_layer_four:
        $ _persistent_snapshot = _test_snapshot_persistent_fields(("e_bad_ends", "l4_variants", "achieved_endings", "max_layer_ever", "maid_killed_before"))
        $ persistent.e_bad_ends = []
        $ persistent.l4_variants = []
        $ persistent.achieved_endings = []
        $ persistent.max_layer_ever = 0
        $ persistent.l4_variants = ["maid_watched"]
        $ persistent.maid_killed_before = True
        $ register_bad_end("maid_watched")
        $ _bad_ends_after = list(persistent.e_bad_ends or [])
        $ _l4_variants_after = list(persistent.l4_variants or [])
        $ _l4_marks_before_unlock = ending_branch_marks(4)
        $ _endings_after = list(persistent.achieved_endings or [])
        $ _max_layer_after = persistent.max_layer_ever
        $ _maid_mark = ending_branch_mark_name("maid_watched")
        $ persistent.achieved_endings = [4]
        $ _l4_marks_after_unlock = ending_branch_marks(4)
        $ _test_restore_persistent_fields(_persistent_snapshot)
        assert eval "maid_watched" in _bad_ends_after
        assert eval _l4_variants_after == ["maid_watched"]
        assert eval _l4_marks_before_unlock == []
        assert eval _maid_mark
        assert eval _l4_marks_after_unlock == [_maid_mark]
        assert eval _endings_after == []
        assert eval _max_layer_after == 0

    testcase legacy_ending_records_restore_week_progress:
        $ persistent._week_progress_test_snapshot = _test_snapshot_persistent_fields(("achieved_endings", "ending_weeks", "week_ever_reached", "max_layer_ever", "locked_features", "unlocked_achievements", "e_bad_ends", "l4_variants", "maid_killed_before"))
        $ persistent.achieved_endings = [1, 4]
        $ persistent.ending_weeks = {1: 1, 4: 1, 5: 1}
        $ persistent.week_ever_reached = 1
        $ persistent.max_layer_ever = 0
        $ persistent.locked_features = {"week_2_dual_memory": False, "week_3_true_ending": False}
        $ persistent.unlocked_achievements = []
        $ persistent.l4_variants = []
        $ persistent.maid_killed_before = False
        $ _ensure_week_persistent()
        assert eval persistent.achieved_endings == [1, 4]
        assert eval persistent.max_layer_ever == 5
        assert eval persistent.week_ever_reached == 3
        assert eval persistent.locked_features["week_2_dual_memory"] and persistent.locked_features["week_3_true_ending"]
        assert eval "first_week2" in persistent.unlocked_achievements and "first_week3" in persistent.unlocked_achievements

    testcase loading_legacy_save_restores_week_progress_before_story_gates:
        $ persistent._week_progress_test_snapshot = _test_snapshot_persistent_fields(("achieved_endings", "ending_weeks", "week_ever_reached", "max_layer_ever", "locked_features", "unlocked_achievements", "e_bad_ends", "l4_variants", "maid_killed_before"))
        $ persistent.achieved_endings = [2, 1, 4]
        $ persistent.ending_weeks = {5: 1, 2: 1, 1: 1, 4: 1}
        $ persistent.week_ever_reached = 1
        $ persistent.max_layer_ever = 0
        $ persistent.locked_features = {"week_2_dual_memory": False, "week_3_true_ending": False}
        $ persistent.unlocked_achievements = []
        $ persistent.e_bad_ends = []
        $ persistent.l4_variants = []
        $ persistent.maid_killed_before = False
        run Start("after_load")
        assert eval persistent.achieved_endings == [2, 1, 4]
        assert eval persistent.max_layer_ever == 5
        assert eval persistent.week_ever_reached == 3
        assert eval persistent.locked_features["week_2_dual_memory"] and persistent.locked_features["week_3_true_ending"]
        assert eval "first_week2" in persistent.unlocked_achievements and "first_week3" in persistent.unlocked_achievements

    testcase maid_failure_markers_do_not_restore_week_progress:
        $ persistent._week_progress_test_snapshot = _test_snapshot_persistent_fields(("achieved_endings", "ending_weeks", "ending_variant_seen", "week_ever_reached", "max_layer_ever", "locked_features", "unlocked_achievements", "e_bad_ends", "l4_variants", "maid_killed_before"))
        # 旧版灭口线曾把失败路线误记为 L4。既要过滤结局记录，也要修复已经
        # 写成 week=2 / max_layer=4 / first_week2 已解锁的旧档元数据。
        $ persistent.achieved_endings = [1, 2, 4]
        $ persistent.ending_weeks = {1: 1, 2: 1, 4: 1}
        $ persistent.ending_variant_seen = {4: {"maid_watched": 1}}
        $ persistent.week_ever_reached = 2
        $ persistent.max_layer_ever = 4
        $ persistent.locked_features = {"week_2_dual_memory": True, "week_3_true_ending": False}
        $ persistent.unlocked_achievements = ["first_week2"]
        $ persistent.e_bad_ends = ["maid_watched"]
        $ persistent.l4_variants = ["maid_watched"]
        $ persistent.maid_killed_before = True
        $ _ensure_week_persistent()
        assert eval persistent.achieved_endings == [1, 2]
        assert eval 4 not in persistent.ending_weeks and 4 not in persistent.ending_variant_seen
        assert eval persistent.week_ever_reached == 1 and persistent.max_layer_ever == 2
        assert eval not persistent.locked_features["week_2_dual_memory"] and not persistent.locked_features["week_3_true_ending"]
        assert eval "first_week2" not in persistent.unlocked_achievements

    testcase genuine_layer_four_survives_maid_failure_marker:
        $ persistent._week_progress_test_snapshot = _test_snapshot_persistent_fields(("achieved_endings", "ending_weeks", "week_ever_reached", "max_layer_ever", "locked_features", "unlocked_achievements", "e_bad_ends", "l4_variants", "maid_killed_before"))
        $ persistent.achieved_endings = [4]
        $ persistent.ending_weeks = {4: 1}
        $ persistent.week_ever_reached = 1
        $ persistent.max_layer_ever = 0
        $ persistent.locked_features = {"week_2_dual_memory": False, "week_3_true_ending": False}
        $ persistent.unlocked_achievements = []
        $ persistent.e_bad_ends = ["maid_watched"]
        $ persistent.l4_variants = ["maid_watched", "truth"]
        $ persistent.maid_killed_before = True
        $ _ensure_week_persistent()
        assert eval persistent.max_layer_ever == 4
        assert eval persistent.week_ever_reached == 2
        assert eval persistent.locked_features["week_2_dual_memory"]
        assert eval not persistent.locked_features["week_3_true_ending"]

    testcase genuine_layer_four_completion_flag_survives_missing_variant_tag:
        $ persistent._week_progress_test_snapshot = _test_snapshot_persistent_fields(("achieved_endings", "ending_weeks", "ending_variant_seen", "week_ever_reached", "max_layer_ever", "locked_features", "unlocked_achievements", "e_bad_ends", "l4_variants", "maid_killed_before", "first_week_l4_complete"))
        # 旧档完成正式 L4 时已有 first_week_l4_complete，但部分版本的分支标签缺失。
        # 该真实完成标记应阻止把同档早前 maid_kill 留下的 L4 误删。
        $ persistent.achieved_endings = [4]
        $ persistent.ending_weeks = {4: 2}
        $ persistent.ending_variant_seen = {}
        $ persistent.week_ever_reached = 2
        $ persistent.max_layer_ever = 4
        $ persistent.locked_features = {"week_2_dual_memory": True, "week_3_true_ending": False}
        $ persistent.unlocked_achievements = ["first_week2"]
        $ persistent.e_bad_ends = ["maid_watched"]
        $ persistent.l4_variants = ["maid_watched"]
        $ persistent.maid_killed_before = True
        $ persistent.first_week_l4_complete = True
        $ _ensure_week_persistent()
        assert eval persistent.achieved_endings == [4]
        assert eval persistent.ending_weeks == {4: 2}
        assert eval persistent.max_layer_ever == 4
        assert eval persistent.week_ever_reached == 2
        assert eval persistent.locked_features["week_2_dual_memory"]
        assert eval persistent.first_week_l4_complete is True

    testcase opening_entry_migrates_legacy_week_progress:
        $ store._week_start_test_store_snapshot = {name: (name in store.__dict__, getattr(store, name, None)) for name in ("week_count", "_is_w2_or_more", "_is_w3_or_more")}
        $ persistent._week_progress_test_snapshot = _test_snapshot_persistent_fields(("achieved_endings", "ending_weeks", "week_ever_reached", "max_layer_ever", "locked_features", "unlocked_achievements", "e_bad_ends", "l4_variants", "maid_killed_before"))
        $ persistent.achieved_endings = [1, 4]
        $ persistent.ending_weeks = {1: 1, 4: 1, 5: 1}
        $ persistent.week_ever_reached = 1
        $ persistent.max_layer_ever = 0
        $ persistent.locked_features = {"week_2_dual_memory": False, "week_3_true_ending": False}
        $ persistent.unlocked_achievements = []
        $ persistent.e_bad_ends = []
        $ persistent.l4_variants = []
        $ persistent.maid_killed_before = False
        run Start("ch1_arrive")
        advance until screen "chapter_title_display" timeout 10.0
        assert eval week_count == 3 and _is_w3_or_more
        assert eval persistent.max_layer_ever == 5 and persistent.week_ever_reached == 3
        assert eval persistent.locked_features["week_2_dual_memory"] and persistent.locked_features["week_3_true_ending"]
        assert eval "first_week2" in persistent.unlocked_achievements and "first_week3" in persistent.unlocked_achievements
        run MainMenu(confirm=False)
        pause until screen "main_menu" timeout 8.0

    testcase maid_watch_route_reaches_independent_failure_without_layer_four:
        $ persistent._maid_watch_route_snapshot = _test_snapshot_persistent_fields(("e_bad_ends", "l4_variants", "achieved_endings", "max_layer_ever", "week_ever_reached", "maid_killed_before"))
        $ store.maid_attention = 3
        $ store.walked_with_kisarazu = False
        $ store.greeted_tsujimura = False
        $ store.waved_at_twins = False
        $ store.talked_to_yugao = False
        $ persistent.e_bad_ends = []
        $ persistent.l4_variants = []
        $ persistent.achieved_endings = [2, 1]
        $ persistent.max_layer_ever = 2
        $ persistent.week_ever_reached = 2
        $ persistent.maid_killed_before = False
        run Start("d3_start")
        advance until screen "bad_end_screen" timeout 35.0
        assert "〔就这样结束〕" timeout 4.0
        assert eval persistent.e_bad_ends == ["maid_watched"]
        assert eval persistent.l4_variants == ["maid_watched"]
        assert eval persistent.maid_killed_before is True
        assert eval persistent.achieved_endings == [2, 1]
        assert eval persistent.max_layer_ever == 2
        assert eval persistent.week_ever_reached == 2
        click "〔就这样结束〕"
        pause until screen "main_menu" timeout 8.0

    testcase ending_replay_uses_the_ending_screen_layer:
        $ _latest_layer = replay_layer_from([1, 3])
        $ _selected_old_layer = replay_layer_from([1, 3], 1)
        $ _invalid_layer_fallback = replay_layer_from([1, 3], 0)
        $ _selected_annotation = replay_annotation("H05", _selected_old_layer)
        $ _latest_annotation = replay_annotation("H05", _latest_layer)
        assert eval _latest_layer == 3
        assert eval _selected_old_layer == 1
        assert eval _invalid_layer_fallback == 3
        assert eval _selected_annotation == ENDING_REPLAY_ANNOTATIONS[(1, "H05")]
        assert eval _selected_annotation != _latest_annotation
        run Start("yyza_test_ending_replay_from_layer_one")
        pause until screen "ending_screen" timeout 8.0
        click "〔证据回放〕"
        pause until screen "replay_screen" timeout 8.0
        assert eval renpy.get_screen_variable("_rl_layer", screen="replay_screen") == 1
        click "合上"
        pause until eval renpy.get_screen("replay_screen") is None timeout 5.0
        click "〔就这样结束〕"
        pause until eval renpy.get_screen("ending_screen") is None timeout 5.0

label yyza_test_ending_replay_from_layer_one:
    $ _ending_return = renpy.call_screen("ending_screen", layer=1)
    return

testsuite yyza_legacy_story_day:
    testcase epilogue_chapter_restores_seventh_day_for_old_save:
        $ _legacy_day_before_test = saved_story_day
        $ _legacy_chapter_before_test = current_chapter
        $ _legacy_ai_day_before_test = ai_config.get("current_day")
        $ saved_story_day = None
        $ current_chapter = "尾声"
        $ restore_story_day()
        assert eval saved_story_day == 7 and ai_config["current_day"] == 7
        $ saved_story_day = _legacy_day_before_test
        $ current_chapter = _legacy_chapter_before_test
        $ ai_config["current_day"] = _legacy_ai_day_before_test
        $ renpy.store.__dict__.pop("_legacy_day_before_test", None)
        $ renpy.store.__dict__.pop("_legacy_chapter_before_test", None)
        $ renpy.store.__dict__.pop("_legacy_ai_day_before_test", None)
