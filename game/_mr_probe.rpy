# -*- coding: utf-8 -*-
# _mr_probe.rpy —— 记忆重构系统真机探针（回归自测，flag 门控）
# ⛔ 常规启动零副作用：仅当 tools/_mr_probe.flag 存在或环境变量
#    YYZA_MR_PROBE=1 时才启用（照抄 _rc_probe / _end_probe 的双通道门控惯例）。
#
# 用法：
#   touch tools/_mr_probe.flag
#   "C:\Renpy\renpy-8.5.3-sdk\renpy.exe" "C:\Users\84680\Desktop\有翼之暗开发项目（副本）\YYZA"
#   成功 → renpy.quit(status=0)（tools/_mr_probe.log 记 PROBE ALL PASS）
#   失败 → 异常捕获写日志 + renpy.quit(status=1)（不弹窗挂起）
#   ⛔ 退出 API 两个坑（2026-09-21 实测，探针曾因此每次跑完都崩而不退出）：
#      · 8.5.3 已删除 renpy.exit() → AttributeError: module 'renpy.exports' has no
#        attribute 'exit'。必须用 renpy.quit(...)。
#      · renpy.quit 签名是 (relaunch=False, status=0)——位置参数 renpy.quit(1) 会把
#        1 绑到 relaunch，退出前再开一个自己（进程反复重启）。必须写 status=1。
#      · renpy.quit 靠抛 QuitException 表达退出（QuitException 是 Exception 子类），
#        故本文件所有 renpy.quit 都放在 try 块之外，否则会被自己的 except 吞掉。
#
# 验证范围（DLC 第三功能 M1–M3）：
#   M1 data/memory_scenarios.rpy：5 场景结构完整性、canonical_orders 是 fragments
#      的置换、前置线索全是真实 canonical ID、奖励线索已注册、
#      **归因动词零出现**（line/derivation/hint/奖励线索文本）、
#      UI 安全视图不泄漏 anchor/src
#   M2 systems/memory_reconstruction.rpy：保序对度量、多级判定、
#      三重门控（层/周目/前置线索）、幂等发奖、追问阈值、触发器
#   红线：公平性区（collected 判定面 / clue_order / timeline_marks）只读不写
#
# ★ 隔离纪律（探针必须在主人真实存档上安全可反复执行）——全部沿用 _end_probe 教训：
#   · store 八项 + persistent 一键 备份到 store._mrp_* （跨 python 块共享）
#   · 落盘字节备份防硬崩溃（引擎对 persistent 每次赋值立即自动落盘，内存备份救不了）
#   · 还原逻辑抽成 _mr_restore_env()，**每个 except 都调**
#     （_end_probe 首轮跑挂在中间块 → 还原段从未执行 → 污染真实落盘）
#   · 还原后必做读回核对（成功路径与失败路径都验）
#
# ★ 不做 UI 验证（设计文档 §八）：引擎是纯 Python，只吃列表、返回 dict，
#   因此完全避开 _end_probe 踩过的三次坑——
#     · renpy.screenshot 只拿纯黑帧（splashscreen 同步流里画面从未合成）
#     · renpy.render → interface is None → AttributeError
#     · renpy.get_screen 恒 None（只返回正在显示的屏）
#   UI（手帐「重构」页签）属 M4，须交互会话验证，本探针不覆盖。
# ============================================================================

init python:
    import os
    import time
    import traceback

    _MR_PROBE_ROOT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）"
    _MR_PROBE_TOOLS = os.path.join(_MR_PROBE_ROOT, "tools")
    _MR_PROBE_FLAG = os.path.join(_MR_PROBE_TOOLS, "_mr_probe.flag")
    _MR_PROBE_LOG = os.path.join(_MR_PROBE_TOOLS, "_mr_probe.log")

    def _mr_probe_trim_log(path, keep=25000):
        """字节级裁尾：只留最后 keep 字节（并丢掉前半行）。失败静默。"""
        try:
            with open(path, "rb") as f:
                f.seek(-keep, 2)
                tail = f.read()
            i = tail.find(b"\n")
            with open(path, "wb") as f:
                f.write(tail[i + 1:] if i >= 0 else tail)
        except Exception:
            pass

    _MR_PROBE_LOG_CAP = 40000  # 字节；OC-2 预算 50,000 B，留 10K 余量

    def _mr_probe_log(msg):
        try:
            try:
                if os.path.getsize(_MR_PROBE_LOG) > _MR_PROBE_LOG_CAP:
                    _mr_probe_trim_log(_MR_PROBE_LOG)
            except OSError:
                pass
            with open(_MR_PROBE_LOG, "a", encoding="utf-8") as f:
                f.write("{} {}\n".format(time.strftime("%H:%M:%S"), msg))
        except Exception:
            pass

    _mr_probe_armed = os.path.exists(_MR_PROBE_FLAG) or bool(os.environ.get("YYZA_MR_PROBE"))
    # ⚠️ renpy.exe 的 launcher 进程**会消费掉 flag 文件再派生 worker**——worker 拿不到 flag。
    #    所以门控必须走环境变量通道（会继承进 worker）：YYZA_MR_PROBE=1
    if _mr_probe_armed:
        try:
            os.remove(_MR_PROBE_FLAG)
        except Exception:
            pass
        _mr_probe_log("====== MR_PROBE 启用 ======")
    else:
        _mr_probe_log("MR_PROBE 未启用 → 跳过（0 副作用）")

    # 归因动词黑名单（T-Table §纪律「全表禁止归因动词」→ 本项目现象层红线）
    _MR_ATTRIB_BAN = [
        "凶手", "杀人", "杀了", "谋杀", "谋害", "动机", "蓄意", "预谋",
        "行凶", "作案", "加害", "害死", "毒死", "弑", "被害者为什么",
    ]

    # 场景必备键（缺任一即视为数据残缺）
    _MR_SCENARIO_KEYS = [
        "id", "name", "layer", "week_lock", "difficulty", "day_label",
        "requires_clues", "fragments", "canonical_orders", "concordance_hint",
        "derivation", "hint", "reward_clue", "reward_exp",
    ]
    _MR_FRAG_KEYS = ["id", "line", "anchor", "src"]

    def _mr_scan_attrib(text, where):
        """返回命中的归因词列表（空＝干净）。"""
        hits = []
        for w in _MR_ATTRIB_BAN:
            if w in text:
                hits.append("{}含「{}」".format(where, w))
        return hits

    # ==========================================================================
    # 还原逻辑（每个失败分支都调；幂等）
    # ==========================================================================
    def _mr_restore_env():
        if not hasattr(store, "_mrp_bak_p"):
            _mr_probe_log("RESTORE 跳过：无备份（块 1 未完成）")
            return False
        import copy

        # 先拍下期望值，再改（改完 store 备份就被清了，来不及对照）
        _bak_snapshot = {}
        for _k in store._mrp_pkeys:
            _bak_snapshot[_k] = (None if store._mrp_bak_p.get(_k) is None
                                 else copy.deepcopy(store._mrp_bak_p[_k]))

        for _k in store._mrp_pkeys:
            if store._mrp_bak_p.get(_k) is None:
                try:
                    del persistent.__dict__[_k]
                except Exception:
                    pass
            else:
                setattr(persistent, _k, copy.deepcopy(store._mrp_bak_p[_k]))

        _bs = store._mrp_bak_s
        store.collected = copy.deepcopy(_bs["collected"])
        store.clue_order = copy.deepcopy(_bs["clue_order"])
        store.clue_meta = copy.deepcopy(_bs["clue_meta"])
        store.layer = _bs["layer"]
        store.week_count = _bs["week"]
        store.completed_memory_scenarios = copy.deepcopy(_bs["mr_done"])
        store.mr_attempts = copy.deepcopy(_bs["mr_att"])
        store.mr_pending_notify = _bs["mr_notify"]
        store._mr_prev_available = copy.deepcopy(_bs["mr_prev"])
        # investigation_exp 是懒创建：原本没有就删除，不能留下探针造的 0
        if getattr(store, "_mrp_had_exp", False):
            store.investigation_exp = _bs["exp"]
        else:
            try:
                del store.__dict__["investigation_exp"]
            except Exception:
                pass

        _nkeys = len(store._mrp_pkeys)
        for _k in ("_mrp_pkeys", "_mrp_bak_p", "_mrp_bak_s",
                   "_mrp_pfile", "_mrp_stamp", "_mrp_had_exp"):
            try:
                del store.__dict__[_k]
            except Exception:
                pass

        # ⚠️ save() 是 renpy.persistent 的**模块级函数**，不是实例方法
        try:
            renpy.persistent.save()
        except Exception:
            pass

        # ---- 读回核对（成功路径与失败路径都必验）----
        _bad = []
        for _k, _v in _bak_snapshot.items():
            _got = getattr(persistent, _k, None)
            if _v is None and _got is None:
                continue
            if _v != _got:
                _bad.append("{}: 期望 {!r} 实得 {!r}".format(_k, _v, _got))
        if _bad:
            _mr_probe_log("RESTORE 读回不一致 -> " + "; ".join(_bad))
            return False

        _mr_probe_log("环境已还原（persistent {} 键 + store 10 项，读回核对通过）"
                      .format(_nkeys))
        return True


label _mr_probe_label:

    $ _mr_probe_log("[标记] 标签被命中（renpy.store._mr_probe_armed={}）"
                     .format(getattr(renpy.store, "_mr_probe_armed", None)))

    # =========================================================================
    # 块 1：隔离准备 ＋ M1 数据完整性
    # =========================================================================
    python:
        try:
            import copy

            def _chk(cond, msg):
                if not cond:
                    _mr_probe_log("FAIL: " + msg)
                    raise Exception("PROBE FAIL: " + msg)
                _mr_probe_log("OK: " + msg)

            # ---- 落盘字节备份（硬崩溃兜底）----
            _pfile = os.path.join(_MR_PROBE_ROOT, "YYZA", "game", "saves", "persistent")
            _stamp = time.strftime("%Y%m%d_%H%M%S")
            try:
                with open(_pfile, "rb") as _f:
                    _raw = _f.read()
                with open(os.path.join(_MR_PROBE_TOOLS,
                           "persistent_before_mrprobe_{}.bin".format(_stamp)), "wb") as _f:
                    _f.write(_raw)
                _mr_probe_log("落盘字节备份完成（{} 字节）".format(len(_raw)))
            except Exception as _e:
                _mr_probe_log("字节备份失败（非致命）: {!r}".format(_e))

            # ---- store / persistent 备份 ----
            store._mrp_pkeys = ["total_memory_scenarios_completed"]
            store._mrp_bak_p = {}
            for _k in store._mrp_pkeys:
                _v = getattr(persistent, _k, None)
                store._mrp_bak_p[_k] = None if _v is None else copy.deepcopy(_v)
            store._mrp_bak_s = {
                "collected": copy.deepcopy(store.collected),
                "clue_order": copy.deepcopy(store.clue_order),
                "clue_meta": copy.deepcopy(store.clue_meta),
                "layer": store.layer,
                "week": store.week_count,
                "mr_done": copy.deepcopy(set(store.completed_memory_scenarios)),
                "mr_att": copy.deepcopy(dict(store.mr_attempts)),
                "mr_notify": store.mr_pending_notify,
                "mr_prev": copy.deepcopy(set(store._mr_prev_available)),
                "exp": getattr(store, "investigation_exp", 0),
            }
            # ⚠️ investigation_exp 是懒创建（reasoning_system.rpy:36 才赋值，无 default）
            #    没玩过推理链就根本不存在 → 直接读会 AttributeError。记下有没有过，还原时对称处理
            store._mrp_had_exp = hasattr(store, "investigation_exp")
            # 探针自己的断言要读这个值，先把它扶正（还原时按 _mrp_had_exp 对称收回）
            if not hasattr(store, "investigation_exp"):
                store.investigation_exp = 0
            store._mrp_pfile = _pfile
            store._mrp_stamp = _stamp

            # ---- 探针工作基线：清零重构相关状态 ----
            store.completed_memory_scenarios = set()
            store.mr_attempts = {}
            store.mr_pending_notify = False
            store._mr_prev_available = set()

            _chk(True, "块 1 隔离准备完成（persistent {} 键 + store 10 项 + 字节备份）"
                       .format(len(store._mrp_pkeys)))

            # ===== M1 数据完整性 =====
            _ids = ["MR_L1_001", "MR_L3_001", "MR_L4_001", "MR_L4_002", "MR_L5_001", "MR_W2_001"]
            _retrial_ids = ["MR_d1_retrial", "MR_d3_retrial", "MR_d5_retrial", "MR_d6_retrial", "MR_L3_retrial", "MR_U2_retrial", "MR_U4_retrial"]
            _chk(sorted(MEMORY_SCENARIOS.keys()) == sorted(_ids + _retrial_ids),
                 "M1 场景集 = 6 MR 场景 + 7 重审证据场景（共 13）（{}）".format(sorted(MEMORY_SCENARIOS.keys())))
            _chk(get_total_memory_scenarios() == 13, "统计接口 get_total_memory_scenarios=13")
            _chk(get_completed_memory_scenarios_count() == 0, "完成计数初始为 0")

            # 结构键齐全
            for _sid in _ids:
                _cfg = MEMORY_SCENARIOS.get(_sid)
                _chk(_cfg is not None, "{} 存在".format(_sid))
                _miss = [k for k in _MR_SCENARIO_KEYS if k not in _cfg]
                _chk(not _miss, "{} 必备键齐全（缺：{}）".format(_sid, _miss or "无"))
                for _f in _cfg["fragments"]:
                    _fmiss = [k for k in _MR_FRAG_KEYS if k not in _f]
                    _chk(not _fmiss, "{} / {} 碎片键齐全（缺：{}）".format(
                        _sid, _f.get("id"), _fmiss or "无"))
                    _chk(bool(_f.get("src")), "{} / {} src 非空（审计溯源）".format(
                        _sid, _f.get("id")))
                    _chk(bool(_f.get("anchor")), "{} / {} anchor 非空".format(
                        _sid, _f.get("id")))

            # canonical_orders 必须是 fragments 的置换
            for _sid in _ids:
                _cfg = MEMORY_SCENARIOS[_sid]
                _fids = sorted(f["id"] for f in _cfg["fragments"])
                _chk(len(set(f["id"] for f in _cfg["fragments"])) == len(_fids),
                     "{} 碎片 ID 唯一".format(_sid))
                for _ci, _co in enumerate(_cfg["canonical_orders"]):
                    _chk(sorted(_co) == _fids,
                         "{} canonical[{}] 是 fragments 的置换".format(_sid, _ci))

            # 前置线索必须是真实 canonical ID（防 DLC1 的虚构中文名返工）
            for _sid in _ids:
                for _c in MEMORY_SCENARIOS[_sid]["requires_clues"]:
                    _info = CLUES.get(_c, CLUES_H_NEW.get(_c, {}))
                    _chk(bool(_info), "{} 前置线索 {} 是真实 canonical ID".format(_sid, _c))

            # 奖励线索必须已注册（否则 add_clue 会写进空元数据）
            for _sid in _ids:
                _rc = MEMORY_SCENARIOS[_sid]["reward_clue"]
                _chk(bool(CLUES_H_NEW.get(_rc)),
                     "{} 奖励线索 {} 已在 CLUES_H_NEW 注册".format(_sid, _rc))

            # 归因动词零出现（line / derivation / hint + 奖励线索文本）
            _hits = []
            for _sid in _ids:
                _cfg = MEMORY_SCENARIOS[_sid]
                for _f in _cfg["fragments"]:
                    _hits += [u for u in _mr_scan_attrib(_f["line"], "{} L:{}".format(_sid, _f["id"]))]
                _hits += _mr_scan_attrib(_cfg["derivation"], "{} 推导".format(_sid))
                _hits += _mr_scan_attrib(_cfg["hint"], "{} 追问".format(_sid))
                _rc = CLUES_H_NEW.get(_cfg["reward_clue"], {})
                _hits += _mr_scan_attrib(_rc.get("text", ""), "{} 奖励「{}」".format(_sid, _cfg["reward_clue"]))
                _hits += _mr_scan_attrib(_rc.get("title", ""), "{} 奖励标题".format(_sid))
            _chk(not _hits, "归因动词零出现（{}）".format(_hits or "全清"))

            # UI 安全视图不泄漏真值（09-22 收紧：返回值改为 list[str]，
            # 连 id 也不给——id 是「字母+连续数字」，字母序升序 ≈ 真值序）
            _view = mr_fragment_lines("MR_L3_001")
            _cfg1 = MEMORY_SCENARIOS["MR_L3_001"]
            _chk(isinstance(_view, list) and len(_view) == 5,
                 "UI 安全视图返回 5 片（实得 {}）".format(len(_view)))
            _chk(all(isinstance(_x, str) and _x for _x in _view),
                 "UI 安全视图每项都是非空字符串（不给 dict、不给 id）")
            _ids1 = set([f["id"] for f in _cfg1["fragments"]])
            _chk(not (set(_view) & _ids1),
                 "UI 安全视图不含任何碎片 ID（{}）".format(_ids1))
            _forbid = set()
            for _f in _cfg1["fragments"]:
                _forbid.add(_f["anchor"])
                _forbid.add(_f["src"])
            _blob = "\n".join(_view)
            _leak1 = [u for u in _forbid if u and u in _blob]
            _chk(not _leak1, "UI 安全视图不含 anchor/src（{}）".format(_leak1 or "全清"))

            _mr_probe_log("---- 块 1 完成（隔离 + M1 数据完整性）----")
        except Exception as _e:
            _mr_probe_log("EXCEPTION: {!r}".format(_e))
            _mr_probe_log(traceback.format_exc())
            try:
                _mr_restore_env()
            except Exception:
                pass
            renpy.quit(status=1)

    # =========================================================================
    # 块 2：三重门控
    # =========================================================================
    python:
        try:
            def _chk(cond, msg):
                if not cond:
                    _mr_probe_log("FAIL: " + msg)
                    raise Exception("PROBE FAIL: " + msg)
                _mr_probe_log("OK: " + msg)

            # 清空全部前置线索，从最严格状态开始
            _saved = list(store.collected)
            store.collected = []

            # ① 层门：layer 不足时 L3/L4/L5 全不可用
            store.layer = 1
            store.week_count = 1
            _chk(not mr_requirements_met("MR_L3_001"), "层门：layer=1 时 L3 场景不可用")
            _chk(not mr_requirements_met("MR_L5_001"), "层门：layer=1 时 L5 场景不可用")
            _chk(mr_pending_count() == 0, "层门：layer=1 时可重构数为 0")
            _chk(not mr_has_any(), "层门：无可重构且未完成 → 页签不出现")

            # ② 补齐前置线索后仍被层门挡住
            for _sid in ["MR_L3_001", "MR_L4_001", "MR_L4_002", "MR_L5_001"]:
                for _c in MEMORY_SCENARIOS[_sid]["requires_clues"]:
                    if _c not in store.collected:
                        store.collected.append(_c)
            _chk(mr_requirements_met("MR_L3_001") is False,
                 "层门优先：线索齐但 layer=1 仍不可用")

            # ③ 层门放开 → 层内场景可用
            store.layer = 5
            _chk(mr_requirements_met("MR_L3_001"), "层门放开：layer=5 时 L3 可用")
            _chk(mr_requirements_met("MR_L5_001"), "层门放开：layer=5 时 L5 可用")
            _chk(mr_is_available("MR_L3_001"), "mr_is_available 在层门放开后可用")
            _chk(len(mr_available_ids()) >= 4,
                 "week1 下至少 4 个场景可重构（实得 {}）".format(len(mr_available_ids())))

            # ④ 周目门：MR_W2_001 在一周目被挡
            for _c in MEMORY_SCENARIOS["MR_W2_001"]["requires_clues"]:
                if _c not in store.collected:
                    store.collected.append(_c)
            _chk(not mr_requirements_met("MR_W2_001"), "周目门：week_count=1 时 W2 场景不可用")
            _chk("MR_W2_001" not in mr_available_ids(), "W2 场景未进入可用列表")

            # ⑤ 周目门放开
            store.week_count = 2
            store.layer = 6  # 最高层（覆盖 MR_d6_retrial layer=6）
            _chk(mr_requirements_met("MR_W2_001"), "周目门放开：week_count=2 时 W2 可用")
            # MR_L1_001 的 H01/H03 补齐 → 真正「全门放开」；二周目重审证据场景
            # （MR_d3/d1/d5/d6_retrial + MR_L3_retrial，week_lock=2，前置随各 RT 单元）亦同时
            # 解锁，故可重构数 = len(MEMORY_SCENARIOS)（5 原始 + L1 + 5 重审证据）。
            for _c in MEMORY_SCENARIOS["MR_L1_001"]["requires_clues"]:
                if _c not in store.collected:
                    store.collected.append(_c)
            # 补齐全部 6 原始场景的前置线索（H36/H38/H39, H06/H43, H25/H26, R09）
            for _c in ["H36", "H38", "H39", "H06", "H43", "H25", "H26", "R09"]:
                if _c not in store.collected:
                    store.collected.append(_c)
            # 补齐二周目重审场景的前置线索（MR_d5/d6/L3/U2/U4_retrial 的 requires_clues）
            for _c in ["C_重审时序", "C_重审_d5", "C_重审_d6", "C_重审_L3", "C_重审_U2"]:
                if _c not in store.collected:
                    store.collected.append(_c)
            _chk(len(mr_available_ids()) == len(MEMORY_SCENARIOS),
                 "全门放开后全部场景可重构（{} 个，实得 {}）".format(
                     len(MEMORY_SCENARIOS), len(mr_available_ids())))

            # ⑥ 前置线索缺一即不可用
            _all = list(store.collected)
            store.collected = [c for c in _all if c != "R11"]
            _chk(not mr_requirements_met("MR_W2_001"), "前置门：缺 R11 时 W2 不可用")
            store.collected.append("R11")
            _chk(mr_requirements_met("MR_W2_001"), "前置门：R11 补回后可用")

            # ⑦ 完成后仍「已完成」→ 不再算可重构，但页签仍在
            store.collected = _all
            completed_memory_scenarios.add("MR_L3_001")
            _chk(not mr_is_available("MR_L3_001"), "已完成的场景不再进入可重构列表")
            _chk(mr_has_any(), "有已完成场景 → 页签仍出现")
            completed_memory_scenarios.discard("MR_L3_001")

            store.collected = _saved
            _mr_probe_log("---- 块 2 完成（三重门控）----")
        except Exception as _e:
            _mr_probe_log("EXCEPTION: {!r}".format(_e))
            _mr_probe_log(traceback.format_exc())
            try:
                _mr_restore_env()
            except Exception:
                pass
            renpy.quit(status=1)

    # =========================================================================
    # 块 3：保序对度量
    # =========================================================================
    python:
        try:
            def _chk(cond, msg):
                if not cond:
                    _mr_probe_log("FAIL: " + msg)
                    raise Exception("PROBE FAIL: " + msg)
                _mr_probe_log("OK: " + msg)

            def _r(x):
                return round(float(x), 4)

            # 3 片基准：CAB
            _canon = ["C", "A", "B"]
            _chk(mr_concordance(["C", "A", "B"], _canon) == (1.0, True),
                 "保序：完全一致 → (1.0, True)")
            # 全反序 BCA → B 在 C 后、A 在 C 后、A 在 B 后 → 保序对数 = 1
            _f, _e = mr_concordance(["B", "C", "A"], _canon)
            # ⚠️ 零分母红线：check_rpy C-05 用正则「\d+/\d+」扫全库，
            #    写 1.0/3.0 会被误判成 UI 分母 → 这里用字面小数常量
            _third = 0.3333      # 3 对中保序 1 对
            _chk(_e is False and _r(_f) == _third,
                 "保序：B/C/A 相对 C/A/B → {:.4f}（3 对中保序 1 对）".format(_f))
            # 相邻交换 CAB → ACB：C/A 保序、C/B 保序、A/B 保序 → 1.0
            _f2, _e2 = mr_concordance(["A", "C", "B"], _canon)
            _two_thirds = 0.6667  # 3 对中保序 2 对
            _chk(_r(_f2) == _two_thirds and _e2 is False,
                 "保序：A/C/B 相对 C/A/B → {:.4f}（交换 C 与 A）".format(_f2))
            # 彻底打乱：B 与 C 换位且 A 归位 → ACB 已测；测 B 首位
            _f3, _e3 = mr_concordance(["B", "A", "C"], _canon)
            _chk(_e3 is False, "保序：B/A/C 不成立 exact")
            _chk(_f3 < 1.0, "保序：B/A/C 比例 < 1（{:.4f}）".format(_f3))

            # 4 片全反序：DCBA 相对 ABCD → 保序对 0
            _chk(mr_concordance(["D", "C", "B", "A"], ["A", "B", "C", "D"]) == (0.0, False),
                 "保序：4 片全反序 → (0.0, False)")

            # 退化：单片 / 空
            _chk(mr_concordance(["A"], ["A"]) == (1.0, True), "保序：单片自洽 → (1.0, True)")
            _chk(mr_concordance([], []) == (0.0, False), "保序：空序列 → (0.0, False)")

            # 未知 ID 应被跳过而非崩溃
            _f4, _e4 = mr_concordance(["A", "X", "B", "C"], ["A", "B", "C"])
            _chk(_r(_f4) == 1.0 and _e4 is True,
                 "保序：未知 ID 被跳过 → {:.4f}（exact）".format(_f4))

            # 多解：任一解完全命中 → exact
            _best = mr_concordance_best(["B", "A", "C"], [["A", "B", "C"], ["B", "A", "C"]])
            _chk(_best == (1.0, True), "多解：命中第 2 种 canonical → (1.0, True)")
            # 多解：对第 1 种是 0.6667、对第 2 种是 exact → 必须取最优过关
            _best2 = mr_concordance_best(["A", "C", "B"], [["A", "B", "C"], ["A", "C", "B"]])
            _chk(_best2[1] is True and _r(_best2[0]) == 1.0,
                 "多解：第 2 种解取最优 → {:.4f}".format(_best2[0]))
            # 多解：所有解都不命中 → 取最高的那个比例，且 exact=False
            _best3 = mr_concordance_best(["C", "A", "B"], [["A", "B", "C"], ["A", "C", "B"]])
            _chk(_best3[1] is False and _r(_best3[0]) == _two_thirds,
                 "多解：全不命中 → 取最高比例 {:.4f} 且非 exact".format(_best3[0]))

            # 真实数据自洽：每个场景的 canonical[0] 自测应 exact
            for _sid, _cfg in MEMORY_SCENARIOS.items():
                _co = _cfg["canonical_orders"][0]
                _fr, _ex = mr_concordance(_co, _co)
                _chk(_ex is True and _fr == 1.0, "{} 自身 canonical 自测 exact".format(_sid))

            _mr_probe_log("---- 块 3 完成（保序对度量）----")
        except Exception as _e:
            _mr_probe_log("EXCEPTION: {!r}".format(_e))
            _mr_probe_log(traceback.format_exc())
            try:
                _mr_restore_env()
            except Exception:
                pass
            renpy.quit(status=1)

    # =========================================================================
    # 块 4：判定流 + 幂等发奖 + 追问阈值
    # =========================================================================
    python:
        try:
            def _chk(cond, msg):
                if not cond:
                    _mr_probe_log("FAIL: " + msg)
                    raise Exception("PROBE FAIL: " + msg)
                _mr_probe_log("OK: " + msg)

            # 前置：全门放开
            _saved_col = list(store.collected)
            _saved_layer = store.layer
            _saved_week = store.week_count
            for _sid in MEMORY_SCENARIOS:
                for _c in MEMORY_SCENARIOS[_sid]["requires_clues"]:
                    if _c not in store.collected:
                        store.collected.append(_c)
            store.layer = 5
            store.week_count = 2
            completed_memory_scenarios = set()
            mr_attempts = {}

            _sid = "MR_L5_001"
            _cfg = MEMORY_SCENARIOS[_sid]
            _co = _cfg["canonical_orders"][0]          # ["K1","K2","K3"]
            _wrong_count = _co[:2]                     # 只交 2 片
            _reversed = list(reversed(_co))

            # ① 数量不符 → invalid
            _r1 = mr_try_arrange(_sid, _wrong_count)
            _chk(_r1["verdict"] == "invalid" and not _r1["success"], "数量不符 → invalid")
            _chk("凑不成" in _r1["message"], "数量不符的文案是定性提示（{}）".format(_r1["message"]))
            _chk(_r1.get("concordance") is None, "invalid 不返回 concordance（零分母）")

            # ② 场景不存在 → invalid
            _r2 = mr_try_arrange("MR_NOT_EXIST", _co)
            _chk(_r2["verdict"] == "invalid" and "不在手帐里" in _r2["message"],
                 "场景不存在 → invalid（{}）".format(_r2["message"]))

            # ③ 彻底反序 → failed（比例低于阈值，且不计入追问资格）
            _exp_before = store.investigation_exp
            mr_attempts.clear()          # 每个子测试独立起点
            _r3 = mr_try_arrange(_sid, _reversed)
            _chk(_r3["verdict"] == "failed" and not _r3["success"], "彻底反序 → failed")
            _chk(_r3["concordance"] < _cfg["concordance_hint"],
                 "反序比例低于追问阈值（{:.4f} < {}）".format(
                     _r3["concordance"], _cfg["concordance_hint"]))
            _chk(mr_attempts[_sid] == 1, "失败计数 +1")

            # ④ 近序（单对交换）作为**第 1 次**失败 → 比例达标也不给追问
            #    （追问必须等第 2 次，避免一错就提示）
            _near = list(_co)
            _near[0], _near[1] = _near[1], _near[0]
            mr_attempts.clear()
            _r4 = mr_try_arrange(_sid, _near)
            _chk(_r4["verdict"] == "failed" and not _r4["success"],
                 "近序但仅第 1 次失败 → 仍 failed（避免一错就提示）")
            _chk(_r4["concordance"] >= _cfg["concordance_hint"],
                 "近序比例确实达标（{:.4f} >= {}），失败只因次数不够".format(
                     _r4["concordance"], _cfg["concordance_hint"]))
            _chk(mr_attempts[_sid] == 1, "失败计数 = 1")

            # ⑤ 同序再交一次 → 达到追问门槛 → partial
            _r5 = mr_try_arrange(_sid, _near)
            _chk(_r5["verdict"] == "partial" and not _r5["success"], "第 2 次失败 → partial")
            _chk(_r5["message"] == mr_hint(_sid), "追问文案与配置一致")
            _chk(_exp_before == store.investigation_exp,
                 "失败/追问路径绝不发奖（exp 未变）")

            # ⑤b 比例不达标 → 无论失败多少次都**永远**给不了追问
            mr_attempts[_sid] = 99
            _r5b = mr_try_arrange(_sid, _reversed)
            _chk(_r5b["verdict"] == "failed",
                 "比例不达标：失败 99 次仍 failed（追问门槛双条件缺一不可）")
            _chk(_r5b["message"] != mr_hint(_sid), "不达标时绝不投放追问文案")
            mr_attempts.clear()

            # ⑥ 正确提交 → exact + 发奖
            _r6 = mr_try_arrange(_sid, _co)
            _chk(_r6["verdict"] == "exact" and _r6["success"], "正确排列 → exact")
            _chk(_r6["first_time"] is True, "首次完成")
            _chk(_r6["reward_exp"] == _cfg["reward_exp"],
                 "奖励经验 = 配置值（{}）".format(_r6["reward_exp"]))
            _chk(store.investigation_exp == _exp_before + _cfg["reward_exp"],
                 "经验实际入账（{} → {}）".format(_exp_before, store.investigation_exp))
            _chk(_cfg["reward_clue"] in store.collected,
                 "奖励线索已入 collected（{}）".format(_cfg["reward_clue"]))
            _chk(mr_is_completed(_sid), "完成后 mr_is_completed=True")
            _chk(not mr_is_available(_sid), "完成后不再可重构")
            _chk(_r6["derivation"] == _cfg["derivation"], "载荷带回推论文本")

            # ⑦ 幂等：已完成场景重交 → invalid（不重复发奖）
            _exp_after = store.investigation_exp
            _r7 = mr_try_arrange(_sid, _co)
            _chk(_r7["verdict"] == "invalid" and "排过了" in _r7["message"],
                 "已完成重交 → invalid（{}）".format(_r7["message"]))
            _chk(store.investigation_exp == _exp_after, "重交不重复发经验")
            _chk(get_completed_memory_scenarios_count() == 1, "完成计数 = 1（幂等）")

            # ⑧ mr_record 直接调用的幂等（绕过 try_arrange）
            _r8 = mr_record("MR_L4_001")
            _chk(_r8["verdict"] == "exact" and _r8["first_time"] is True, "mr_record 首次=True")
            _exp_mid = store.investigation_exp
            _r9 = mr_record("MR_L4_001")
            _chk(_r9["first_time"] is False, "mr_record 第二次=False")
            _chk(_r9["reward_exp"] == 0, "第二次不再计经验")
            _chk(store.investigation_exp == _exp_mid, "第二次不重复入账")
            _chk(get_completed_memory_scenarios_count() == 2, "完成计数 = 2")

            # ⑨ 持久化计数已落盘
            _chk(int(getattr(persistent, "total_memory_scenarios_completed", 0) or 0) == 2,
                 "persistent.total_memory_scenarios_completed = 2（{}）".format(
                     getattr(persistent, "total_memory_scenarios_completed", None)))

            # ⑩ 配置读取接口
            _chk(mr_scenario_meta(_sid)["id"] == _sid, "mr_scenario_meta 正确")
            _chk(mr_scenario_meta("NOPE") is None, "mr_scenario_meta 缺场景返回 None")
            _chk(mr_display_name(_sid) == _cfg["name"], "mr_display_name 正确")
            _chk(len(mr_fragment_ids(_sid)) == 3, "mr_fragment_ids 长度正确")
            _chk(mr_fragment_ids("NOPE") == [], "mr_fragment_ids 缺场景返回空")
            _chk(mr_fragment_lines("NOPE") == [], "mr_fragment_lines 缺场景返回空")
            _chk(mr_derivation(_sid) == _cfg["derivation"], "mr_derivation 正确")
            _chk(mr_derivation("NOPE") == "", "mr_derivation 缺场景返回空串")
            _chk(mr_hint(_sid) == _cfg["hint"], "mr_hint 正确")

            # 还原现场（块 5 会重新清零）
            store.collected = _saved_col
            store.layer = _saved_layer
            store.week_count = _saved_week

            _mr_probe_log("---- 块 4 完成（判定流 + 幂等）----")
        except Exception as _e:
            _mr_probe_log("EXCEPTION: {!r}".format(_e))
            _mr_probe_log(traceback.format_exc())
            try:
                _mr_restore_env()
            except Exception:
                pass
            renpy.quit(status=1)

    # =========================================================================
    # 块 5：触发器（剧本侧新满足通知）
    # =========================================================================
    python:
        try:
            def _chk(cond, msg):
                if not cond:
                    _mr_probe_log("FAIL: " + msg)
                    raise Exception("PROBE FAIL: " + msg)
                _mr_probe_log("OK: " + msg)

            _saved_col = list(store.collected)
            _saved_layer = store.layer
            _saved_week = store.week_count

            # 基线：什么都没有 → 首次巡检应报告「新增 0」以外的现状
            completed_memory_scenarios = set()
            mr_attempts = {}
            store._mr_prev_available = set()
            store.mr_pending_notify = False
            store.collected = []
            store.layer = 1
            store.week_count = 1

            _n1 = mr_check_all_newly_available()
            _chk(_n1 == 0, "空状态首次巡检 → 新增 0（实得 {}）".format(_n1))
            _chk(store.mr_pending_notify is False, "无新增 → 通知位不置")

            # 放开门 → 第二次巡检应报告新增数
            for _sid in MEMORY_SCENARIOS:
                for _c in MEMORY_SCENARIOS[_sid]["requires_clues"]:
                    store.collected.append(_c)
            store.layer = 6  # 最高层（覆盖 MR_d6_retrial layer=6）
            store.week_count = 2
            # 补齐二周目重审场景的前置线索（MR_d5/d6/L3/U2/U4_retrial 的 requires_clues）
            for _c in ["C_重审时序", "C_重审_d5", "C_重审_d6", "C_重审_L3", "C_重审_U2"]:
                if _c not in store.collected:
                    store.collected.append(_c)
            _n2 = mr_check_all_newly_available()
            _chk(_n2 == len(MEMORY_SCENARIOS),
                 "全门放开后巡检 → 全场景新增（{} 个，实得 {}）".format(
                     len(MEMORY_SCENARIOS), _n2))
            _chk(store.mr_pending_notify is True, "有新增 → 通知位置位")

            # 幂等：无变化时不再报新增
            _n3 = mr_check_all_newly_available()
            _chk(_n3 == 0, "无变化再巡检 → 新增 0（实得 {}）".format(_n3))

            # 完成一个 → 可用数减少，通知位保持
            completed_memory_scenarios.add("MR_L3_001")
            _n4 = mr_check_all_newly_available()
            _chk(_n4 == 0, "仅完成无新增 → 新增 0（实得 {}）".format(_n4))

            # 剧本清位
            store.mr_pending_notify = False
            _chk(store.mr_pending_notify is False, "剧本可清除通知位")

            store.collected = _saved_col
            store.layer = _saved_layer
            store.week_count = _saved_week

            _mr_probe_log("---- 块 5 完成（触发器）----")
        except Exception as _e:
            _mr_probe_log("EXCEPTION: {!r}".format(_e))
            _mr_probe_log(traceback.format_exc())
            try:
                _mr_restore_env()
            except Exception:
                pass
            renpy.quit(status=1)

    # =========================================================================
    # 块 7：M5 剧本触发点接线自检（结构层）
    # =========================================================================
    #   ① 触发标签定义     ② 标签体是纯透传   ③ 四个调用点接线
    #   ④ W2 关键顺序      ⑤ mr_toast 与 rc_toast 位置错开
    #   ⚠️ 能跑到本块 ＝ 全项目（含 memory_triggers.rpy 与
    #      memory_reconstruction_ui.rpy）编译通过——Ren'Py 任一 .rpy 编译失败
    #      即中止启动，探针根本不会执行到这里。
    # =========================================================================
    python:
        try:
            import re

            def _chk(cond, msg):
                if not cond:
                    _mr_probe_log("FAIL: " + msg)
                    raise Exception("PROBE FAIL: " + msg)
                _mr_probe_log("OK: " + msg)

            _game_dir = os.path.join(_MR_PROBE_ROOT, "YYZA", "game")

            def _rd(rel):
                with open(os.path.join(_game_dir, rel), encoding="utf-8") as _f:
                    return _f.read()

            _trig_src = _rd(os.path.join("script", "memory_triggers.rpy"))

            # ---- ① 触发标签定义（拼错名／文件未被收录 → 这里必现）----
            _blocks = {}
            for _part in re.split(r"(?m)^(?=\s*label\s+)", _trig_src):
                _mh = re.match(r"\s*label\s+(\w+)\s*:", _part)
                if _mh:
                    _blocks[_mh.group(1)] = _part

            for _lab in ("mr_trigger_L1", "mr_trigger_L3", "mr_trigger_L4", "mr_trigger_L5",
                         "mr_trigger_W2", "check_all_memory_scenarios"):
                _chk(_lab in _blocks, "触发标签已定义：{}".format(_lab))

            # ---- ② 标签体是纯透传（判定点／发奖点全归引擎，分工不越界）----
            _JUDGE = ("mr_try_arrange(", "mr_record(", "mr_concordance(",
                      "mr_is_available(", "mr_has_any(", "mr_pending_count(",
                      "add_investigation_exp(")
            for _lab in ("mr_trigger_L1", "mr_trigger_L3", "mr_trigger_L4", "mr_trigger_L5",
                         "mr_trigger_W2"):
                _body = _blocks.get(_lab, "")
                _chk("mr_check_all_newly_available()" in _body,
                     "{} 体调 mr_check_all_newly_available()".format(_lab))
                _chk(_body.count("show screen mr_toast") == 1,
                     "{} 体恰好挂一次 mr_toast".format(_lab))
                _chk("if _n > 0:" in _body,
                     "{} 只在有新增时才挂提示（不刷存在感）".format(_lab))
                _chk(not any(_j in _body for _j in _JUDGE),
                     "{} 体不含判定点／发奖点".format(_lab))
                _chk("return" in _body,
                     "{} 体有显式 return（不落到下一个 label）".format(_lab))

            # 批量巡检标签必须串起全部四个触发点
            _batch = _blocks.get("check_all_memory_scenarios", "")
            for _lab in ("mr_trigger_L1", "mr_trigger_L3", "mr_trigger_L4", "mr_trigger_L5",
                         "mr_trigger_W2"):
                _chk(("call " + _lab) in _batch, "批量巡检串了 {}".format(_lab))

            # H27 红线：本文件不得出现剧本台词（追记属元层提示，与 rc_toast 同性质）
            _chk(not re.search(r"(?m)^\s*say\s+", _trig_src),
                 "触发文件无剧本台词（H27：不替原作补下文）")

            # ---- ③ 四个调用点接线（各恰一处，不多挂不漏挂）----
            _WIRED = [("script", "d1_arrival.rpy", "call mr_trigger_L1"),
                      ("script", "d3_amine.rpy", "call mr_trigger_L3"),
                      ("script", "d4_sizuma.rpy", "call mr_trigger_L4"),
                      ("script", "n3_vote.rpy", "call mr_trigger_L5"),
                      ("script", "epilogue.rpy", "call mr_trigger_W2")]
            for _sub, _fn, _call in _WIRED:
                _src = _rd(os.path.join(_sub, _fn))
                _cnt = len(re.findall(re.escape(_call) + r"\s*$", _src, re.M))
                _chk(_cnt == 1, "{} 调用点恰一处：{}（实得 {}）"
                     .format(_fn, _call, _cnt))

            # ---- ④ 关键顺序：W2 必须挂在 R13 单点挂载与 set_layer(5) 之后 ----
            #   R11/R12/R13 全库只在 epilogue 单点挂载；挂在前面则三钥匙不齐、
            #   巡检恒返 0，二周目场景永远冒不出来。
            _epi = _rd(os.path.join("script", "epilogue.rpy"))
            # ⚠️ 锚点用「# [R13]」注释标记，不写 add_clue("R13" 字面量——check_rpy 的
            #    C-02 按 add_clue("ID" 正则扫全库，会把探针文本里的字面量当成 clue 写入，
            #    误报「R13 在 _mr_probe_label 与 ch3_final_scene 双写」FATAL（2026-09-21 实测）。
            _i13 = _epi.find("# [R13]")
            _iset = _epi.find("set_layer(5)")
            _iw2 = _epi.find("call mr_trigger_W2")
            _chk(0 <= _i13 < _iset < _iw2,
                 "epilogue 顺序：R13 挂载 < set_layer(5) < mr_trigger_W2"
                 "（{} < {} < {}）".format(_i13, _iset, _iw2))

            # ---- ⑤ mr_toast 屏存在，且与 rc_toast 位置错开（两者 zorder 同为 300）----
            _toast_src = _rd(os.path.join("screens", "memory_reconstruction_ui.rpy"))
            _chk("screen mr_toast():" in _toast_src, "screen mr_toast 已定义")
            _chk("tag mr_toast" in _toast_src, "mr_toast 带 tag")
            _chk("mr_pending_notify" in _toast_src, "mr_toast 绑 mr_pending_notify")
            _chk("timer" in _toast_src, "mr_toast 有自消计时器")
            _mt = re.search(r"ypos\s+(\d+)", _toast_src)
            _chk(_mt is not None, "mr_toast 声明 ypos")
            _rc_src = _rd(os.path.join("screens", "reasoning_chain_ui.rpy"))
            _irc = _rc_src.find("screen rc_toast():")
            _rc_seg = _rc_src[_irc:_irc + 1500] if _irc >= 0 else ""
            _mrc = re.search(r"ypos\s+(\d+)", _rc_seg)
            _chk(_irc >= 0 and _mrc is not None, "定位 rc_toast 的 ypos")
            _chk(int(_mt.group(1)) != int(_mrc.group(1)),
                 "mr_toast ypos {} 与 rc_toast ypos {} 错开（同 zorder 同位会互盖）"
                 .format(_mt.group(1), _mrc.group(1)))

            # 零分母 + 现象层：提示文案不得含数字
            _mtext = re.search(r'text\s+"[^"]*"', _toast_src)
            _chk(_mtext is not None, "mr_toast 有提示文案")
            _chk(not re.search(r"\d", _mtext.group(0)),
                 "mr_toast 文案零分母（不含数字）")

            _mr_probe_log("---- 块 7 完成（M5 结构接线）----")
        except Exception as _e:
            _mr_probe_log("EXCEPTION: {!r}".format(_e))
            _mr_probe_log(traceback.format_exc())
            try:
                _mr_restore_env()
            except Exception:
                pass
            renpy.quit(status=1)

    # =========================================================================
    # 块 7b：M5 阶段门控自检（引擎层）
    # =========================================================================
    #   触发标签是纯透传，行为全由 mr_check_all_newly_available() 决定，
    #   因此这里直接验证「在哪个阶段巡检会冒出哪些场景」——即触发点挂位
    #   的语义正确性（而不是脚本执行，探针期无交互事件循环，跑标签不稳）。
    # =========================================================================
    python:
        try:
            def _chk(cond, msg):
                if not cond:
                    _mr_probe_log("FAIL: " + msg)
                    raise Exception("PROBE FAIL: " + msg)
                _mr_probe_log("OK: " + msg)

            _saved_col = list(store.collected)
            _saved_layer = store.layer
            _saved_week = store.week_count
            _saved_done = set(completed_memory_scenarios)

            def _arm(prev, clues, layer, week):
                """清基线后摆到指定阶段，返回本次巡检新发现的场景 ID 集合。"""
                for _s in MEMORY_SCENARIOS:
                    completed_memory_scenarios.discard(_s)
                mr_attempts.clear()
                store.collected = list(clues)
                store.layer = layer
                store.week_count = week
                store._mr_prev_available = set(prev)
                store.mr_pending_notify = False
                mr_check_all_newly_available()
                return set(mr_available_ids()) - set(prev)

            # ---- A L3 阶段（问讯段毕）：只该冒出 MR_L3_001，层门挡住 L4/L5/W2 ----
            _newA = _arm(set(), ["H36", "H38", "H39"], 3, 1)
            _chk(_newA == set(["MR_L3_001"]),
                 "A L3 阶段巡检 → 仅 MR_L3_001（层门挡住其余四场景，实得 {}）"
                 .format(sorted(_newA)))
            _chk(store.mr_pending_notify is True, "A 有新增 → 通知位置位（toast 会挂）")

            # ---- B L5 阶段一周目：L5 场景冒出，W2 必须被周目门挡住 ----
            _ALL = ["H01", "H03", "H06", "H25", "H26", "H36", "H38", "H39",
                    "H43", "R09", "R11", "R12", "R13",
                    "C_重审时序", "C_重审_d5", "C_重审_d6", "C_重审_L3", "C_重审_U2", "C_重审_U4"]
            _newB = _arm(set(), _ALL, 5, 1)
            _chk("MR_L5_001" in _newB, "B L5 一周目 → MR_L5_001 冒出")
            _chk("MR_W2_001" not in _newB,
                 "B L5 一周目 → MR_W2_001 被周目门挡住（week_lock 未达，不误报）")

            # ---- C L6 阶段二周目（最高层 R13 挂毕）：全场景全冒（13 场景） ----
            _newC = _arm(set(), _ALL, 6, 2)
            _chk(_newC == set(MEMORY_SCENARIOS),
                 "C L6 二周目 → 全场景全冒（13 场景，实得 {}）".format(sorted(_newC)))

            # ---- D 幂等：同状态复巡不再通知 ----
            _chk(mr_check_all_newly_available() == 0, "D 同状态复巡 → 新增 0")

            # ---- E 完成一个 → available 集合随即减少 ----
            completed_memory_scenarios.add("MR_W2_001")
            _chk(not mr_is_available("MR_W2_001"), "E 已完成的场景不再是 available")
            _chk(set(mr_available_ids()) == _newC - set(["MR_W2_001"]),
                 "E available 集合随之减少")

            # ---- F 公平性禁区在本块零接触 ----
            _chk(not hasattr(persistent, "clue_order") or persistent.clue_order is None,
                 "F persistent 无 clue_order")
            _chk(not hasattr(persistent, "timeline_marks") or persistent.timeline_marks is None,
                 "F persistent 无 timeline_marks")

            store.collected = _saved_col
            store.layer = _saved_layer
            store.week_count = _saved_week
            completed_memory_scenarios = set(_saved_done)

            _mr_probe_log("---- 块 7b 完成（M5 阶段门控）----")
        except Exception as _e:
            _mr_probe_log("EXCEPTION: {!r}".format(_e))
            _mr_probe_log(traceback.format_exc())
            try:
                _mr_restore_env()
            except Exception:
                pass
            renpy.quit(status=1)

    # =========================================================================
    # 块 8：M6 静态可解性验证（5 场景全量枚举；不碰 UI）
    # =========================================================================
    #   M4 的排序 UI 与 M6 的交互 playtest 都还没做，但「5 个场景是否真能被解出
    #   来」可以在引擎层先兜死——这是 M6 可解性验证的一半，且不依赖交互事件循环。
    #   顺带把 5 个场景的全排列枚举出来（6+24+24+120+5040＝5214 种），产出难度
    #   分布表，供 M6 交互轮次判断 concordance_hint=0.5 偏高还是偏低。
    #   与已有块的分工：块 1 查数据键 / 块 3 只验 concordance 数学且只自测自身
    #   canonical / 块 4 只走 MR_L5_001 一个场景的完整流。本块补齐「全部 5 个
    #   场景、真实提交路径、组合空间分布」三件事。
    #   ⛔ 本块只做静态判定，不验证拖拽手感（M4）。归因黑名单由块 1 覆盖配置文案，
    #      本块 8d 只补引擎自产的 message 文案（配置里没有、玩家仍能看到的那几条）。
    # =========================================================================
    python:
        try:
            import itertools
            import re as _re

            def _chk(cond, msg):
                if not cond:
                    _mr_probe_log("FAIL: " + msg)
                    raise Exception("PROBE FAIL: " + msg)
                _mr_probe_log("OK: " + msg)

            # ---- 备份现场（块 6 另有全量还原；这里保证块间干净）----
            _saved_col = list(store.collected)
            _saved_layer = store.layer
            _saved_week = store.week_count
            _saved_done = set(completed_memory_scenarios)
            _saved_att = dict(mr_attempts)
            _saved_exp = store.investigation_exp

            _ids = ["MR_L1_001", "MR_L3_001", "MR_L4_001", "MR_L4_002", "MR_L5_001",
                    "MR_W2_001"]

            # ============ 8a 数据对账 ============
            _tot_frag = sum(len(MEMORY_SCENARIOS[s]["fragments"]) for s in _ids)
            _tot_exp = sum(int(MEMORY_SCENARIOS[s]["reward_exp"]) for s in _ids)
            _chk(_tot_frag == 27, "8a 碎片总数 = 27（实得 {}）".format(_tot_frag))
            _chk(_tot_exp == 315, "8a 奖励经验合计 = 315（实得 {}）".format(_tot_exp))
            _rewards = [MEMORY_SCENARIOS[s]["reward_clue"] for s in _ids]
            _chk(len(set(_rewards)) == 6,
                 "8a 六条奖励线索互不重复（{}）".format(_rewards))
            _prereqs = set()
            for _s in _ids:
                _prereqs |= set(MEMORY_SCENARIOS[_s]["requires_clues"])
            _chk(not (set(_rewards) & _prereqs),
                 "8a 奖励线索与前置线索无交集（否则 add_clue 会撞写判定面）")
            for _s in _ids:
                _cfg = MEMORY_SCENARIOS[_s]
                _chk(int(_cfg["reward_exp"]) > 0,
                     "8a {} 奖励经验为正（{}）".format(_s, _cfg["reward_exp"]))
                _chk(len(_cfg["canonical_orders"]) >= 1,
                     "8a {} 至少一条 canonical".format(_s))
                _chk(0.0 < float(_cfg["concordance_hint"]) < 1.0,
                     "8a {} concordance_hint 在开区间内（{}）".format(
                         _s, _cfg["concordance_hint"]))

            # ============ 8b 全排列枚举：可解性 + 追问带 + 难度分布 ============
            #   三种排列必须都非空：精确解（可解性的本体）、追问带（hint 文案
            #   有处可投，否则追记是死内容）、失败区（否定反馈还在）。
            #   ⚠️ 日志里的占比/区间是给 M6 看的调参参考，不是判定阈值。
            _tot_perm = 0
            for _s in _ids:
                _cfg = MEMORY_SCENARIOS[_s]
                _canon = [list(c) for c in _cfg["canonical_orders"]]
                _frags = [f["id"] for f in _cfg["fragments"]]
                _n = len(_frags)
                _th = float(_cfg["concordance_hint"])
                _ex = 0
                _pa = 0
                _fa = 0
                _hi = 0.0
                _lo = 1.0
                for _p in itertools.permutations(_frags):
                    _fr, _ec = mr_concordance_best(_p, _canon)
                    if _ec:
                        _ex += 1
                    else:
                        if _fr >= _th:
                            _pa += 1
                        else:
                            _fa += 1
                        if _fr > _hi:
                            _hi = _fr
                        if _fr < _lo:
                            _lo = _fr
                _tp = _ex + _pa + _fa
                _tot_perm += _tp
                _chk(_ex == len(_canon),
                     "8b {} 精确解恰好 {} 种（实得 {}／共枚举 {} 种排列）".format(
                         _s, len(_canon), _ex, _tp))
                _chk(_pa > 0,
                     "8b {} 追问带非空（{} 种排列可达阈值，hint 有处可投）".format(
                         _s, _pa))
                _chk(_fa > 0,
                     "8b {} 失败区非空（{} 种排列低于阈值）".format(_s, _fa))
                _chk(_hi < 1.0,
                     "8b {} 非精确解最高分 {:.4f} 严格小于 1（差一点不算对）".format(
                         _s, _hi))
                _mr_probe_log("     {} n={} 精确 {}／追问 {}／失败 {}；追问带占比 "
                              "{:.1%}；非精确区间 [{:.4f}, {:.4f}]".format(
                                  _s, _n, _ex, _pa, _fa,
                                  float(_pa) / float(_tp), _lo, _hi))
            _chk(_tot_perm == 5238,
                 "8b 枚举总量 = 5238（实得 {}，防漏枚举）".format(_tot_perm))
            _mr_probe_log("---- 8a/8b 完成（数据对账 + 全排列枚举）----")

            # ============ 8c 数据层锁：书写序不可直接过关 ============
            #   09-22 收紧：原来是「记录事实不 FAIL」，现在**断言死**。
            #   fragments 在数据文件里的书写序必须不是真值序，且 concordance
            #   必须严格低于 concordance_hint（否则「按数据序直读」会掉进追记
            #   追问带，玩家拿到提示就顺藤摸到答案）。三道锁：
            #     ① 书写序 != 任一 canonical（防按数据序渲染即通关）
            #     ② 书写序 concordance < hint（连追记带都进不去）
            #     ③ 书写序的反序 != 任一 canonical（防「倒着渲染」拿答案）
            #   改序必须走 tools/_shuffle_mr_fragments.py 重算，保证落在失败区。
            for _s in _ids:
                _cfg = MEMORY_SCENARIOS[_s]
                _frags = [f["id"] for f in _cfg["fragments"]]
                _canon = [list(c) for c in _cfg["canonical_orders"]]
                _th = float(_cfg["concordance_hint"])
                _fc, _ec = mr_concordance_best(_frags, _canon)
                _chk(_ec is not True,
                     "8c {} 书写序不可直接过关（实得 {:.4f}）".format(_s, _fc))
                _chk(_fc < _th,
                     "8c {} 书写序 concordance {:.4f} < hint {:.4f}（连追记带都进不去）".format(
                         _s, _fc, _th))
                _rv = list(reversed(_frags))
                _frv, _er = mr_concordance_best(_rv, _canon)
                _chk(_er is not True,
                     "8c {} 反序不 exact（{:.4f}，防「倒着排就赢」）".format(_s, _frv))
                _mr_probe_log("     {} 书写序 {:.4f}（失败区）／反序 {:.4f}".format(
                    _s, _fc, _frv))

            # ============ 8c2 残留泄漏面清点 + line 版提交入口 ============
            #   还有两件事要查清楚：
            #   ① 碎片 ID 本身带顺序语义（F1<F2<F3 ≈ 真值序）——**不改**，改 ID
            #      会连带探针与全部文档；改靠「id 绝不上屏」这条锁住（见块 1 与
            #      mr_fragment_lines 的新签名）。这里只记录事实，不 FAIL。
            #   ② M4 的 UI 只能摸 line，所以必须有一条 line→判定的通路可用，
            #      且 line 必须互不重复（否则 line→id 反查会歧义）。
            _id_leaky = []
            for _s in _ids:
                _cfg = MEMORY_SCENARIOS[_s]
                _by_id = sorted([f["id"] for f in _cfg["fragments"]])
                _canon0 = list(_cfg["canonical_orders"][0])
                _fi, _ei = mr_concordance_best(_by_id, [c for c in _cfg["canonical_orders"]])
                if _ei:
                    _id_leaky.append(_s)
                _lines = [f["line"] for f in _cfg["fragments"]]
                _chk(len(set(_lines)) == len(_lines),
                     "8c2 {} line 互不重复（{} 片，否则 line→id 反查歧义）".format(
                         _s, len(_lines)))
            _mr_probe_log("     ID 字母序升序即答案的场景（靠「id 不上屏」锁住）：{}".format(
                _id_leaky or "无"))
            _chk(True,
                 "8c2 已记录 ID 语义泄漏面 {}／{}（已知接受风险）".format(
                     len(_id_leaky), len(_ids)))

            # line 版入口：M4 的 UI 只看得见 line，提交也必须是 line。
            #   走一遍「正确解的 line 序列」，必须与 id 版判定同结论。
            for _i, _s in enumerate(_ids):
                _cfg = MEMORY_SCENARIOS[_s]
                _canon0 = list(_cfg["canonical_orders"][0])
                _id2line = dict((f["id"], f["line"]) for f in _cfg["fragments"])
                _right_lines = [_id2line[_fid] for _fid in _canon0]
                _bad_lines = list(reversed(_right_lines))
                for _ss in MEMORY_SCENARIOS:
                    completed_memory_scenarios.discard(_ss)
                mr_attempts.clear()
                store.layer = 99
                store.week_count = 9
                store.collected = list(_prereqs)
                store.investigation_exp = 0
                _rl = mr_try_arrange_lines(_s, _bad_lines)
                _chk(_rl["verdict"] == "failed",
                     "8c2-{:d} {} line 版反序 → failed（实得 {}）".format(
                         _i + 1, _s, _rl["verdict"]))
                _rln = mr_try_arrange_lines(_s, _right_lines)
                _chk(_rln["verdict"] == "exact" and _rln["success"],
                     "8c2-{:d} {} line 版正确解 → exact（实得 {}）".format(
                         _i + 1, _s, _rln["verdict"]))
                _chk(_rln["reward_exp"] == int(_cfg["reward_exp"]),
                     "8c2-{:d} {} line 版发奖与 id 版一致".format(
                         _i + 1, _s))
                # 注入脏数据：混入别的场景的 line / 重复 line，都必须被安全丢弃
                _other = mr_fragment_lines("MR_L5_001")
                _rl2 = mr_try_arrange_lines(_s, _right_lines + [
                    _other[0], _right_lines[0], "不存在的一句"])
                _chk(_rl2["verdict"] == "invalid",
                     "8c2-{:d} {} 重交（幂等）→ invalid".format(_i + 1, _s))
                # 越权 line：用**别的场景**的碎片来凑，必须被判 invalid
                # （不能拿隔壁场景的记忆拼成自己的时序）
                _other_sid = "MR_L3_001" if _s != "MR_L3_001" else "MR_L5_001"
                _other = mr_fragment_lines(_other_sid)
                for _ss in MEMORY_SCENARIOS:
                    completed_memory_scenarios.discard(_ss)
                _rl3 = mr_try_arrange_lines(_s, _other)
                _chk(_rl3["verdict"] == "invalid",
                     "8c2-{:d} {} 用别的场景（{}）的碎片 → invalid（不能跨场景凑数）".format(
                         _i + 1, _s, _other_sid))
                store.collected = list(_prereqs)
                store.investigation_exp = 0

            # ============ 8d 引擎自产文案：零分母 + 现象层 ============
            #   从引擎源码抽 message 文案（比硬编码抗漂移）。这几条是配置里没有、
            #   但玩家一定会看到的唯一引擎级文本出口。
            _game_dir = os.path.join(_MR_PROBE_ROOT, "YYZA", "game")
            with open(os.path.join(_game_dir, "systems",
                       "memory_reconstruction.rpy"), encoding="utf-8") as _f:
                _eng_src = _f.read()
            _msgs = _re.findall(r'"message"\s*:\s*"([^"]+)"', _eng_src)
            _chk(len(_msgs) >= 5,
                 "8d 引擎源码抽到 {} 条以上 message 文案（实得 {}）".format(
                     5, len(_msgs)))
            for _m in _msgs:
                _chk(not _re.search(r"\d", _m),
                     "8d 引擎文案零分母（不含 ASCII 数字）：{}".format(_m))
                _chk(not _mr_scan_attrib(_m, "引擎文案"),
                     "8d 引擎文案无归因动词：{}".format(_m))

            # ============ 8e 端到端可解性：5 场景全走真实提交路径 ============
            #   「可解」的最终判据不是 concordance 数学，而是 mr_try_arrange 真的
            #   返回 exact 并正常发奖。逐个场景走一遍，含幂等与失败不发奖。
            _done_list = []
            for _i, _s in enumerate(_ids):
                _cfg = MEMORY_SCENARIOS[_s]
                _co = list(_cfg["canonical_orders"][0])
                # 摆门：层/周目/线索全开，状态清零
                for _ss in MEMORY_SCENARIOS:
                    completed_memory_scenarios.discard(_ss)
                mr_attempts.clear()
                store.layer = 99
                store.week_count = 9
                store.collected = list(_prereqs)
                store.investigation_exp = 0
                _chk(mr_is_available(_s),
                     "8e-{:d} {} 门全开时可重构".format(_i + 1, _s))
                # 先交反序：必须失败且不发奖
                _r0 = mr_try_arrange(_s, list(reversed(_co)))
                _chk(_r0["verdict"] == "failed",
                     "8e-{:d} {} 反序 → failed（实得 {}）".format(
                         _i + 1, _s, _r0["verdict"]))
                _chk(store.investigation_exp == 0,
                     "8e-{:d} {} 失败路径不发奖".format(_i + 1, _s))
                # 再交正确解
                _r = mr_try_arrange(_s, _co)
                _chk(_r["verdict"] == "exact" and _r["success"],
                     "8e-{:d} {} 正确解 → exact（实得 {}）".format(
                         _i + 1, _s, _r["verdict"]))
                _chk(_r["first_time"] is True,
                     "8e-{:d} {} 首次完成".format(_i + 1, _s))
                _chk(_r["reward_exp"] == int(_cfg["reward_exp"]),
                     "8e-{:d} {} 奖励经验 = 配置（{}）".format(
                         _i + 1, _s, _r["reward_exp"]))
                _chk(store.investigation_exp == int(_cfg["reward_exp"]),
                     "8e-{:d} {} 经验实际入账".format(_i + 1, _s))
                _chk(_cfg["reward_clue"] in store.collected,
                     "8e-{:d} {} 奖励线索「{}」已入 collected".format(
                         _i + 1, _s, _cfg["reward_clue"]))
                _chk(mr_is_completed(_s) and not mr_is_available(_s),
                     "8e-{:d} {} 完成后不再可重构".format(_i + 1, _s))
                _chk(_r["derivation"] == _cfg["derivation"],
                     "8e-{:d} {} 载荷带回推论文本".format(_i + 1, _s))
                # 幂等：重交不重复发奖、不重复写判定面
                _r2 = mr_try_arrange(_s, _co)
                _chk(_r2["verdict"] == "invalid",
                     "8e-{:d} {} 重交 → invalid（幂等）".format(_i + 1, _s))
                _chk(store.investigation_exp == int(_cfg["reward_exp"]),
                     "8e-{:d} {} 重交不重复发奖".format(_i + 1, _s))
                _chk(store.collected.count(_cfg["reward_clue"]) == 1,
                     "8e-{:d} {} 奖励线索只有一条（重交不重复 add_clue）".format(
                         _i + 1, _s))
                _done_list.append(_s)
                # 清掉本场景奖励再进下一个（奖励线索可能干扰后续门控）
                store.collected = list(_prereqs)
                store.investigation_exp = 0
            _chk(sorted(_done_list) == sorted(_ids),
                 "8e 五场景全部端到端解出（{}）".format(sorted(_done_list)))

            # ---- 还原本块现场 ----
            store.collected = _saved_col
            store.layer = _saved_layer
            store.week_count = _saved_week
            completed_memory_scenarios = set(_saved_done)
            mr_attempts = _saved_att
            store.investigation_exp = _saved_exp

            _mr_probe_log("---- 块 8 完成（M6 静态可解性）----")
        except Exception as _e:
            _mr_probe_log("EXCEPTION: {!r}".format(_e))
            _mr_probe_log(traceback.format_exc())
            try:
                _mr_restore_env()
            except Exception:
                pass
            renpy.quit(status=1)

    # =========================================================================
    # 块 9：M4 排序 UI 状态层自检（store 级函数；不碰屏）
    #   屏的像素布局属交互会话（M6b），本块只验存储语义与越权静默：
    #   · mr_open_panel / mr_reset_seq 的状态清空
    #   · mr_take_line 的追加 + 重复静默 + 池外静默
    #   · mr_drop_line 的退回 + 归池
    #   · mr_move_line 的相邻交换 + 越界静默
    #   · mr_pool_lines / mr_seq_full / mr_panel_done 的布尔口径
    #   · mr_submit_seq 走 mr_try_arrange_lines 端到端（错序→failed、
    #     正序→exact+发奖、已完成重交→invalid）
    #   · mr_list_ids 的「可重构在前、已完成在后」排序契约
    # =========================================================================
    python:
        try:
            def _chk(cond, msg):
                if not cond:
                    _mr_probe_log("FAIL: " + msg)
                    raise Exception("PROBE FAIL: " + msg)
                _mr_probe_log("OK: " + msg)

            # ---- 隔离：清 store 与 completed 集（块 6 另有全量还原）----
            # ⚠ MR_L3_001 的 requires_clues=[H36,H38,H39] 且 layer=3，
            #   必须把这三条线索注入 collected 并把 layer 提到 3，
            #   否则 mr_requirements_met 直接返回 False → mr_try_arrange 判 invalid。
            completed_memory_scenarios = set()
            mr_attempts = {}
            store.collected = ["H36", "H38", "H39"]
            store.layer = 3
            store.week_count = 1
            store.mr_viewing = None
            store.mr_seq = []
            store.mr_result = None

            _sid = "MR_L3_001"
            _cfg = MEMORY_SCENARIOS[_sid]
            _lines = list(mr_fragment_lines(_sid))
            _chk(len(_lines) == 5,
                 "9a 数据读取：场景碎片数 = 5（实得 {}）".format(len(_lines)))
            _chk(_cfg["reward_exp"] == 45,
                 "9a 奖励经验 = 45（实得 {}）".format(_cfg["reward_exp"]))

            # canonical id 序 → 反查 line（引擎真值，仅探针可用）
            _canon_ids = _cfg["canonical_orders"][0]
            _chk(len(_canon_ids) == 5, "9a canonical id 数 = 5")
            _id2li = {}
            for _f in _cfg["fragments"]:
                _id2li[_f["id"]] = _f["line"]
            _canon_lines = [_id2li[_ci] for _ci in _canon_ids]
            _chk(len(_canon_lines) == 5, "9a line 反查后 canonical 长度 = 5")
            _chk(_canon_lines != _lines, "9a 数据书写序 != canonical 序")

            # ---- 9b 打开面板 ----
            mr_open_panel(_sid)
            _chk(store.mr_viewing == _sid, "9b mr_open_panel 记 viewing")
            _chk(store.mr_seq == [], "9b mr_open_panel 清 seq")
            _chk(store.mr_result is None, "9b mr_open_panel 清 result")
            _chk(mr_panel_done() is False, "9b 初始 mr_panel_done=False")

            # ---- 9c 取数接口 ----
            _chk(mr_all_lines() == _lines, "9c mr_all_lines == mr_fragment_lines")
            _chk(mr_pool_lines() == _lines, "9c 初始 mr_pool_lines 全量")
            _chk(mr_seq_full() is False, "9c 初始 mr_seq_full=False")

            # ---- 9d take_line ----
            mr_take_line(_lines[0])
            _chk(store.mr_seq == [_lines[0]], "9d take_line 追加一片")
            _chk(len(mr_pool_lines()) == 4, "9d 取后 pool 少一片")
            _chk(store.mr_result is None, "9d 取后 result 保持 None")

            # 重复 → 静默忽略
            mr_take_line(_lines[0])
            _chk(len(store.mr_seq) == 1, "9d take_line 重复静默")

            # 池外 → 静默忽略
            mr_take_line("________PROBE_FAKE_LINE________")
            _chk(len(store.mr_seq) == 1, "9d take_line 池外静默")

            # 取齐 5 片
            for _li in _lines[1:]:
                mr_take_line(_li)
            _chk(len(store.mr_seq) == 5, "9d 取齐 5 片")
            _chk(mr_seq_full() is True, "9d 取齐后 mr_seq_full=True")
            _chk(mr_pool_lines() == [], "9d 取齐后 pool 空")

            # ---- 9e move_line ----
            _before = list(store.mr_seq)
            mr_move_line(0, +1)
            _chk(store.mr_seq[0] == _before[1], "9e move_line 0→+1 交换前两项")
            _chk(store.mr_seq[1] == _before[0], "9e move_line 0→+1 交换后一项")
            _chk(len(store.mr_seq) == 5, "9e move_line 不增不减")

            # 越界 → 静默不动
            _snap = list(store.mr_seq)
            mr_move_line(5, +1)
            _chk(store.mr_seq == _snap, "9e move_line idx 越界静默")
            mr_move_line(0, -1)
            _chk(store.mr_seq == _snap, "9e move_line target 越界静默")
            mr_move_line(-1, 0)
            _chk(store.mr_seq == _snap, "9e move_line 负 idx 静默")

            # ---- 9f drop_line ----
            _dropped = store.mr_seq[0]
            mr_drop_line(_dropped)
            _chk(_dropped not in store.mr_seq, "9f drop_line 移除正确项")
            _chk(len(store.mr_seq) == 4, "9f drop_line 后长度 = 4")
            _chk(_dropped in mr_pool_lines(), "9f drop 后回 pool")
            _chk(mr_seq_full() is False, "9f drop 后 seq 不满")

            # 补回
            _missing = [ln for ln in _lines if ln not in store.mr_seq]
            for _mi in _missing:
                mr_take_line(_mi)
            _chk(mr_seq_full() is True, "9f 补回后 seq 又满")

            # ---- 9g reset_seq ----
            mr_reset_seq()
            _chk(store.mr_seq == [], "9g reset_seq 清 seq")
            _chk(store.mr_result is None, "9g reset_seq 清 result")
            _chk(mr_pool_lines() == _lines, "9g reset 后 pool 全量")
            _chk(mr_seq_full() is False, "9g reset 后 seq_full=False")

            # ---- 9h submit 错序 → failed ----
            mr_open_panel(_sid)
            # 乱序 [1,0,2,3,4]（数据序是 [F2,F5,F4,F3,F1]，本序 [F5,F2,F4,F3,F1]）
            # 与 canonical [F1,F2,F3,F4,F5] 的保序对仅 2/10=0.20，远低于 hint 0.5
            mr_take_line(_lines[1])
            mr_take_line(_lines[0])
            mr_take_line(_lines[2])
            mr_take_line(_lines[3])
            mr_take_line(_lines[4])
            _chk(store.mr_result is None, "9h 提交前 result=None")
            _r = mr_submit_seq()
            _chk(_r is not None and isinstance(_r, dict), "9h mr_submit_seq 返回 dict")
            _chk(store.mr_result == _r, "9h result 写入 store.mr_result")
            _chk(_r["verdict"] == "failed",
                 "9h 错序 verdict=failed（实得 {}）".format(_r["verdict"]))
            _chk(not mr_is_completed(_sid), "9h 错序后未完成")
            _chk(store.mr_seq, "9h 错序后 seq 保留（未清空）")

            # ---- 9i submit 正序 → exact + 完成 ----
            mr_reset_seq()
            for _cl in _canon_lines:
                mr_take_line(_cl)
            _r2 = mr_submit_seq()
            _chk(_r2["verdict"] == "exact", "9i 正序 verdict=exact")
            _chk(_r2["first_time"] is True, "9i 首次 exact → first_time=True")
            _chk(_r2["reward_exp"] == 45, "9i 首次发经验 = 45（{}）".format(_r2["reward_exp"]))
            _chk(_r2["derivation"] == _cfg["derivation"], "9i 载荷带回推论文本")
            _chk(mr_is_completed(_sid), "9i 正序后完成记录")
            _chk(mr_panel_done() is True, "9i 正序后 mr_panel_done=True")
            _chk(_cfg["reward_clue"] in store.collected, "9i 奖励线索已入 collected")

            # ---- 9j 幂等：正序后再提交同序 → invalid ----
            mr_reset_seq()
            for _cl in _canon_lines:
                mr_take_line(_cl)
            _r3 = mr_submit_seq()
            _chk(_r3["verdict"] == "invalid", "9j 已完成再提交 → invalid")
            _chk("排过了" in _r3["message"],
                 "9j invalid 消息带幂等语义（{}）".format(_r3["message"]))

            # ---- 9k mr_list_ids 排序：已完成项排在所有可重构项之后 ----
            mr_open_panel(_sid)
            _lst = mr_list_ids()
            _chk(isinstance(_lst, list), "9k mr_list_ids 返回 list")
            if _sid in _lst:
                _avail_idx = [i for i, x in enumerate(_lst) if x in mr_available_ids()]
                if _avail_idx:
                    _chk(_lst.index(_sid) > max(_avail_idx),
                         "9k 已完成项排在所有可重构项之后")
                else:
                    _chk(_lst[-1] == _sid, "9k 无其他可重构时末项=已完成项")

            # ---- 清理 ----
            mr_reset_seq()
            store.mr_viewing = None
            store.mr_result = None
            completed_memory_scenarios.clear()
            mr_attempts.clear()

            _mr_probe_log("---- 块 9 完成（M4 状态层自检）----")
        except Exception as _e:
            _mr_probe_log("EXCEPTION: {!r}".format(_e))
            _mr_probe_log(traceback.format_exc())
            try:
                _mr_restore_env()
            except Exception:
                pass
            renpy.quit(status=1)

    # =========================================================================
    # 块 6：公平性禁区零接触 + 还原 + 退出
    # =========================================================================
    python:
        try:
            def _chk(cond, msg):
                if not cond:
                    _mr_probe_log("FAIL: " + msg)
                    raise Exception("PROBE FAIL: " + msg)
                _mr_probe_log("OK: " + msg)

            _chk(not hasattr(persistent, "clue_order") or persistent.clue_order is None,
                 "公平性禁区：persistent 无 clue_order 写入")
            _chk(not hasattr(persistent, "timeline_marks") or persistent.timeline_marks is None,
                 "公平性禁区：persistent 无 timeline_marks 写入")
            _chk(not hasattr(persistent, "collected") or persistent.collected is None,
                 "公平性禁区：persistent 无 collected 写入（判定面只在 store）")

            _chk(_mr_restore_env(), "环境还原成功（读回核对通过）")
            _chk(mr_is_completed("MR_L5_001") is False, "还原后完成集已清空")
            _chk(mr_attempts == {}, "还原后失败计数已清空")
            _chk(get_completed_memory_scenarios_count() == 0, "还原后完成计数 = 0")
            _chk(not mr_has_any(), "还原后页签判断回到基线")

            _mr_probe_log("====== PROBE ALL PASS ======")
        except Exception as _e:
            _mr_probe_log("EXCEPTION: {!r}".format(_e))
            _mr_probe_log(traceback.format_exc())
            try:
                _mr_restore_env()
            except Exception:
                pass
            renpy.quit(status=1)

        renpy.quit(status=0)
