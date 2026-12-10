# _l5_hardcore_probe.rpy —— 一周目硬核 L5 门控逻辑探针
# 仅 YYZA_L5_HARDCORE_PROBE=1 时由 start 跳入；自动恢复 store，不写 persistent。

init python:
    import os as _l5p_os

    _l5p_enabled = bool(_l5p_os.environ.get("YYZA_L5_HARDCORE_PROBE"))
    _l5p_result_path = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_l5_hardcore_probe_result.txt"

    def _l5p_write(text):
        try:
            with open(_l5p_result_path, "w", encoding="utf-8") as _f:
                _f.write(text)
        except Exception:
            pass

label _l5_hardcore_probe_entry:
    python:
        _l5p_backup = {
            "week_count": getattr(store, "week_count", 1),
            "collected": list(getattr(store, "collected", []) or []),
            "completed_reasoning_chains": set(getattr(store, "completed_reasoning_chains", set()) or set()),
            "reasoning_chain_attempts": dict(getattr(store, "reasoning_chain_attempts", {}) or {}),
            "investigation_exp": getattr(store, "investigation_exp", 0),
            "clue_order": list(getattr(store, "clue_order", []) or []),
            "clue_meta": dict(getattr(store, "clue_meta", {}) or {}),
            "_l5_accepted": getattr(store, "_l5_accepted", False),
            "hs_reflect_fired": dict(getattr(store, "hs_reflect_fired", {}) or {}),
            "hs_ai_reflect_fired": dict(getattr(store, "hs_ai_reflect_fired", {}) or {}),
            "hs_achievements": dict(getattr(store, "hs_achievements", {}) or {}),
            "hs_achievement_toast": getattr(store, "hs_achievement_toast", ""),
        }
        _l5p_persistent_backup = {
            "total_reasoning_chains_completed": getattr(persistent, "total_reasoning_chains_completed", 0),
            "ending_variant_seen": dict(getattr(persistent, "ending_variant_seen", {}) or {}),
            "achieved_endings": list(getattr(persistent, "achieved_endings", []) or []),
            "max_layer_ever": getattr(persistent, "max_layer_ever", 0),
        }
        _l5p_lines = []
        try:
            _l5p_assert = lambda cond, name: (_l5p_lines.append("PASS " + name) if cond else (_l5p_lines.append("FAIL " + name), (_ for _ in ()).throw(Exception(name))))
            def _l5p_complete(_cid, _clues, _reward, _exp):
                _result = rc_try_complete(_cid, _clues)
                _l5p_assert(_result.get("success") is True, _cid + "实际完成成功")
                _l5p_assert(_result.get("reward_clue") == _reward, _cid + "奖励线索正确")
                _l5p_assert(int(_result.get("reward_exp", 0)) == _exp, _cid + "奖励经验正确")
                _l5p_assert(_cid in store.completed_reasoning_chains, _cid + "写入完成状态")
                _l5p_assert(has(_reward), _cid + "奖励线索实际写入")
            store.week_count = 1
            store.collected = []
            store.completed_reasoning_chains = set()
            store.reasoning_chain_attempts = {}
            store.investigation_exp = 0
            store.clue_order = []
            store.clue_meta = {}
            _l5p_assert(not l5_hardcore_entry_ready(), "首周空状态拒绝入口")
            _l5p_required_r = ["R%02d" % _i for _i in range(1, 29) if "R%02d" % _i not in ("R11", "R12", "R13", "R18", "R23", "R24")]
            store.collected = list(_l5p_required_r)
            store.completed_reasoning_chains = set(_l5_hardcore_chain_ids())
            _l5p_assert(not l5_hardcore_pre_memory_ready(), "缺少U03时拒绝硬核入口")
            store.collected.append("U03")
            _l5p_assert(l5_hardcore_pre_memory_ready(), "回忆前置允许补开额外回忆")
            _l5p_assert(not l5_hardcore_entry_ready(), "缺少回忆产出的R18时不进入终局")
            store.collected.append("R18")
            _l5p_assert(l5_hardcore_entry_ready(), "额外回忆补齐R18后进入终局")
            _l5p_assert(not l5_hardcore_unlock(), "缺少终局三钥匙时不解锁剧场")
            store.collected.extend(["R11", "R12", "R13", "U03"])
            _l5p_assert(l5_hardcore_unlock(), "R11/R12/R13齐全后解锁剧场")
            _l5p_assert(theater_l5_gate_ok(), "剧场统一门控通过")
            _l5p_assert(not l5_hardcore_endings_ready(), "缺少L5三链时不开放专属结局")
            _l5p_complete("RC_L5_001", ["R06", "R07", "R25"], "C_真相核心", 100)
            _l5p_complete("RC_L5_002", ["R08", "R15", "U03"], "C_执笔者", 90)
            _l5p_complete("RC_L5_003", ["R11", "R12", "R16"], "C_真相全貌", 120)
            _l5p_assert(l5_hardcore_endings_ready(), "完成RC_L5_001-003后开放专属结局")
            store.week_count = 2
            store.collected = ["R11", "R12", "R13"]
            store.completed_reasoning_chains = set()
            _l5p_assert(theater_l5_gate_ok(), "二周目兼容原有剧场门控")
            # 组合策略探针：隔离 store 条件，验证设计规则而不播放演出。
            store.week_count = 2
            store.collected = ["R11", "R12", "R13", "R14", "R16", "H31", "R19"]
            store._l5_accepted = False
            _l5p_assert(l5_combo_policy("p1") == "separate", "P1无E7时保持独立")
            _l5p_assert(l5_combo_policy("p2") == "separate", "P2无E7时保持独立")
            store.collected.extend(["R18", "R20"])
            store._l5_accepted = True
            _l5p_assert(l5_combo_policy("p1") == "overlay", "P1与E7允许叠加")
            _l5p_assert(l5_combo_policy("p2") == "supersede", "P2与E7由E7覆盖")
            store.week_count = 2
            store.hs_reflect_fired = dict(("r%d" % _i, True) for _i in range(14))
            _l5p_assert(not l5_p17_ready(), "P17二周目不开放")
            persistent.ending_variant_seen = {5: {"l5_narrator": 2, "l5_kiyohara": 2, "l5_p1_twin": 2, "l5_p2_yugao": 2, "l5_p11_innocent": 2}, 7: {"e7_yugao_mastermind": 2}}
            store.week_count = 3
            _l5p_assert(l5_p17_ready(), "P17三周目收集齐全且反思达标后开放")
            store.hs_reflect_fired = {}
            persistent.ending_variant_seen = {5: {"l5_narrator": 2, "l5_kiyohara": 2, "l5_p1_twin": 2, "l5_p11_innocent": 2}, 7: {"e7_yugao_mastermind": 2}}
            _l5p_assert(not l5_variant_seen("l5_p2_yugao", 5), "P2覆盖前未伪记为已观看")
            record_l5_p2_superseded()
            _l5p_assert(l5_variant_seen("l5_p2_yugao_superseded", 5), "P2覆盖记录已持久化")
            persistent.ending_variant_seen = {5: {"l5_narrator": 2, "l5_kiyohara": 2, "l5_p1_twin": 2, "l5_p11_innocent": 2, "l5_p2_yugao_superseded": 2}, 7: {"e7_yugao_mastermind": 2}}
            _l5p_collection_rows = dict(l5_collection_index())
            _l5p_assert(_l5p_collection_rows.get("夕颜共谋·已由E7覆盖") is True, "P2覆盖回看显示正确")
            persistent.ending_variant_seen = {}
            store.week_count = 2
            store.hs_achievements = dict(("a%d" % _i, True) for _i in range(5))
            _l5p_stack7 = _stackable_variant_keys(7)
            _l5p_assert("p14" in _l5p_stack7 and not l5_variant_seen("l5_p14_deep_diver", 5), "P14跨层追记不伪记L5演出")
            # P15/P16 门控与成就 toast（矩阵 §51：仅 P17 有额外周目/收集门槛；门控只看反思计数）
            store.week_count = 1
            store.hs_reflect_fired = dict(("r%d" % _i, True) for _i in range(10))
            store.hs_ai_reflect_fired = dict(("a%d" % _i, True) for _i in range(6))
            store.hs_achievements = {}
            store.hs_achievement_toast = ""
            _l5p_s15 = _stackable_variant_keys(5)
            _l5p_assert("p15" in _l5p_s15, "P15硬核首周追记可达")
            _l5p_assert(store.hs_achievement_toast == "awakened_reader", "P15成就首次授予设置toast")
            store.hs_achievement_toast = ""
            _l5p_stack_again = _stackable_variant_keys(5)
            _l5p_assert(store.hs_achievement_toast == "", "P15成就重复判定不重发toast")
            _l5p_assert(p_award_achievement("awakened_reader") == "awakened_reader" and store.hs_achievement_toast == "", "演出授予不覆盖已消费toast")
            _l5p_assert(p_award_achievement("sacrificer") == "sacrificer" and store.hs_achievement_toast == "sacrificer", "演出首次授予成功设置toast")
            store.hs_reflect_fired = dict(("r%d" % _i, True) for _i in range(12))
            _l5p_s16 = _stackable_variant_keys(5)
            _l5p_assert("p16" in _l5p_s16, "P16硬核首周追记可达")
            store.hs_reflect_fired = {}
            store.hs_ai_reflect_fired = {}
            store.hs_achievement_toast = ""
            persistent.ending_variant_seen = {5: {"e7_yugao_mastermind": 2}}
            _l5p_legacy_rows = dict(l5_collection_index())
            _l5p_assert(_l5p_legacy_rows.get("E7·夕颜独谋") is True, "旧存档E7层级兼容")
            persistent.ending_variant_seen = {5: {"l5_narrator": 2, "l5_kiyohara": 2, "l5_p1_twin": 2, "l5_p11_innocent": 2}, 7: {"e7_yugao_mastermind": 2}}
            record_l5_p2_superseded()
            # 结局矩阵全量契约：入口标签齐全，记录键可持久化且幂等。
            _matrix_labels = (
                "n4_unresolved_outro", "n4_killed_outro", "e4_outro", "e1_outro", "e2_outro", "e3_outro", "e7_reveal",
                "d8_ex_alternative", "ch3_secret_manor", "l6_path_open_ending", "l6_path_meta_ending", "l6_ending_fadeout",
                "p1_anti_ending", "p2_anti_ending", "p5_anti_ending",
                "p7_anti_ending", "p8_anti_ending", "p9_anti_ending",
                "p11_anti_ending", "p13_reader_ending", "p13_mastermind_ending",
                "l5_kagetsu_kiyohara_ending", "l5_p14_ending",
                "p15_anti_ending", "p16_anti_ending", "p17_anti_ending",
                "e5_outro",
            )
            _namemap = getattr(getattr(renpy, "game", None), "script", None).namemap
            _l5p_assert(all(_label in _namemap for _label in _matrix_labels), "矩阵独立演出入口标签齐全")
            _matrix_keys = (
                "l5_narrator", "l5_kiyohara", "l5_p1_twin", "l5_p2_yugao",
                "l5_p5_writer", "l5_p7_unresolved", "l5_p8_body_swap",
                "l5_p9_unopened_letter", "l5_p11_innocent", "l5_p13", "l5_p14_deep_diver",
                "l5_p15_awakened", "l5_p16_sacrificer", "l6_p17_complicit",
                "e7_yugao_mastermind",
            )
            persistent.ending_variant_seen = {}
            for _key in _matrix_keys:
                _layer = 6 if _key == "l6_p17_complicit" else (7 if _key == "e7_yugao_mastermind" else 5)
                record_l5_variant(_key, _layer)
                record_l5_variant(_key, _layer)
            _matrix_seen = getattr(persistent, "ending_variant_seen", {}) or {}
            _l5p_assert(all(_key in (_matrix_seen.get(6 if _key == "l6_p17_complicit" else (7 if _key == "e7_yugao_mastermind" else 5), {}) or {}) for _key in _matrix_keys), "矩阵记录键全部可写入")
            _l5p_assert(all(len((_matrix_seen.get(_layer, {}) or {})) == len([_k for _k in _matrix_keys if (6 if _k == "l6_p17_complicit" else (7 if _k == "e7_yugao_mastermind" else 5)) == _layer]) for _layer in (5, 6, 7)), "矩阵记录键幂等")
            persistent.achieved_endings = []
            persistent.max_layer_ever = 0
            record_ending(1, 1)
            record_ending(1, 1)
            _l5p_assert(persistent.achieved_endings == [1], "E1主槽位记录幂等")
            record_ending(0, 1)
            _l5p_assert(0 in persistent.achieved_endings, "EX特殊层记录")
            record_ending(6, 3)
            _l5p_assert(6 in persistent.achieved_endings and persistent.max_layer_ever == 6, "E6主槽位记录")
            _l5p_write("L5_HARDCORE_PROBE PASS\n" + "\n".join(_l5p_lines) + "\n")
        except Exception as _e:
            _l5p_write("L5_HARDCORE_PROBE FAIL\n" + "\n".join(_l5p_lines) + "\nERROR " + repr(_e) + "\n")
            raise
        finally:
            store.week_count = _l5p_backup["week_count"]
            store.collected = _l5p_backup["collected"]
            store.completed_reasoning_chains = _l5p_backup["completed_reasoning_chains"]
            store.reasoning_chain_attempts = _l5p_backup["reasoning_chain_attempts"]
            store.investigation_exp = _l5p_backup["investigation_exp"]
            store.clue_order = _l5p_backup["clue_order"]
            store.clue_meta = _l5p_backup["clue_meta"]
            store._l5_accepted = _l5p_backup["_l5_accepted"]
            store.hs_reflect_fired = _l5p_backup["hs_reflect_fired"]
            store.hs_ai_reflect_fired = _l5p_backup["hs_ai_reflect_fired"]
            store.hs_achievements = _l5p_backup["hs_achievements"]
            store.hs_achievement_toast = _l5p_backup["hs_achievement_toast"]
            persistent.total_reasoning_chains_completed = _l5p_persistent_backup["total_reasoning_chains_completed"]
            persistent.ending_variant_seen = _l5p_persistent_backup["ending_variant_seen"]
            persistent.achieved_endings = _l5p_persistent_backup["achieved_endings"]
            persistent.max_layer_ever = _l5p_persistent_backup["max_layer_ever"]
        renpy.quit(status=0)
