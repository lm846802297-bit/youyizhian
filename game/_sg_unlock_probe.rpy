# -*- coding: utf-8 -*-
# ============================================================================
# _sg_unlock_probe.rpy —— 档案「解答」逐条解锁门槛 · 验收探针
# ----------------------------------------------------------------------------
# 门控：$env:YYZA_SG_UNLOCK='1'
# 输出：tools/_sg_unlock_probe_result.txt
#
# 验证项（逐条对**游戏自身函数**取证，⛔ 不用 Python 模拟）：
#   1. 三类分流完整性——67 条每条都能归入一类（无漏网）
#   2. 初始态（无任何进度）：只 ALWAYS 清单可见
#   3. 提交一张卡 → 该条解锁（A 类）
#   4. 结案写 L1 主张 → L1 解锁（B 类）
#   5. 结案写 L3 主张 → 对应 H 条解锁（C 类）
#   6. 完成 RC_L3_* 链 → L3 解锁（B 类）
#   7. 零分母：sg_sections() 不返回任何计数文本
#   8. 未解锁不占位：空区不出现
# ============================================================================

init python:
    def _sgu_probe_run():
        _lines = []
        _ok = [0]
        _fail = [0]

        def _chk(cond, msg):
            if cond:
                _ok[0] += 1
                _lines.append("PASS " + msg)
            else:
                _fail[0] += 1
                _lines.append("FAIL " + msg)

        _all = sorted(SOLUTION_PROOFS.keys())
        _lines.append("=== 解答逐条解锁探针（%d 条）===" % len(_all))

        # ---- 1. 三类分流完整性 ----
        _uncat = []
        for _s in _all:
            if _s in SOLUTION_UNLOCK_ALWAYS:
                continue
            if _s in SOLUTION_UNLOCK_LAYERS:
                continue
            if _s in SOLUTION_UNLOCK_CLAIMS:
                continue
            # 其余应为 A 类（有卡）
            _c = SOLUTION_CARDS.get(("AP-" + _s[4:]) if _s.startswith("A-P-")
                                    else ("AP-" + _s[2:] if _s.startswith("A-X") else ""))
            if not _c:
                _uncat.append(_s)
        _chk(not _uncat, "三类分流完整（未归类 = %s）" % (_uncat or "无"))

        # ---- 2. 初始态 ----
        _bak_res = dict(getattr(store, "hs_results", {}) or {})
        _bak_hist = list(getattr(persistent, "closure_history", []) or [])
        _bak_rc = set(getattr(store, "completed_reasoning_chains", set()) or set())
        store.hs_results = {}
        persistent.closure_history = []
        store.completed_reasoning_chains = set()

        _init = [s for s in _all if sg_unlocked(s)]
        _chk(sorted(_init) == sorted(SOLUTION_UNLOCK_ALWAYS),
             "初始态只 ALWAYS 可见（%d 条：%s）" % (len(_init), ",".join(sorted(_init))))

        # ---- 3. A 类：提交一张卡 ----
        _ap = [s for s in _all if s.startswith("A-P-")][0]
        _cid = "AP-" + _ap[4:]
        store.hs_results = {_cid: "rejected"}
        _chk(sg_unlocked(_ap), "A 类：提交卡 %s（rejected）→ %s 解锁" % (_cid, _ap))
        store.hs_results = {_cid: "thought"}
        _chk(sg_unlocked(_ap), "A 类：thought 也算提出过 → 解锁")
        store.hs_results = {}
        _chk(not sg_unlocked(_ap), "A 类：无记录 → 不解锁")

        # ---- 4. B 类：L1 结案 ----
        persistent.closure_history = [{"layer": "L1", "answers": {}}]
        _chk(sg_unlocked("L1"), "B 类：有 L1 结案记录 → L1 解锁")
        persistent.closure_history = []

        # ---- 5. C 类：L3 结案主张 ----
        persistent.closure_history = [{"layer": "L3", "answers": {"true_culprit": "雾绘"}}]
        _chk(sg_unlocked("H3"), "C 类：L3 写「真凶＝雾绘」→ H3 解锁")
        _chk(not sg_unlocked("H1"), "C 类：未写的 H1 仍锁")
        persistent.closure_history = [{"layer": "L5", "answers": {"narrator_truth": "香月就是凶手"}}]
        _chk(sg_unlocked("H1"), "C 类：L5 写「香月就是凶手」→ H1 解锁")
        persistent.closure_history = []

        # ---- 6. B 类：RC 链 ----
        store.completed_reasoning_chains = set(["RC_L3_001"])
        _chk(sg_unlocked("L3"), "B 类：完成 RC_L3_001 → L3 解锁")
        _chk(not sg_unlocked("L4"), "B 类：未完成 L4 链 → L4 仍锁")
        store.completed_reasoning_chains = set()

        # ---- 7. 零分母 ----
        _secs = sg_sections()
        _bad = []
        for _n, _sub, _items in _secs:
            _txt = _n + _sub
            import re as _re
            if _re.search(r"\d+\s*/\s*\d+", _txt) or "已解锁" in _txt:
                _bad.append(_n)
        _chk(not _bad, "零分母：分区文本无计数比（%s）" % (_bad or "无"))

        # ---- 8. 未解锁不占位 ----
        # ⚠️ 修正：初始态 ALWAYS 的 6 条**本就可见** ⇒ 三区非空是**正确**的。
        #   正确断言＝「三区里的条目数总和 == ALWAYS 条数」（即：除 ALWAYS 外无一条漏进来）
        _n_items = sum(len(_it) for _n, _s, _it in _secs)
        _chk(_n_items == len(SOLUTION_UNLOCK_ALWAYS),
             "未解锁不占位：初始态可见条数(%d) == ALWAYS 条数(%d)"
             % (_n_items, len(SOLUTION_UNLOCK_ALWAYS)))
        _chk(all(_sid in SOLUTION_UNLOCK_ALWAYS
                 for _n, _s, _it in _secs for _sid, _pf in _it),
             "未解锁不占位：可见条目全部属于 ALWAYS 清单")

        # ---- 9. ALWAYS 清单里的条目确实可达 ----
        for _s in SOLUTION_UNLOCK_ALWAYS:
            _chk(sg_unlocked(_s), "ALWAYS：%s 无条件可见（不可达项不锁死）" % _s)

        # ---- 10. C 类映射表的答案必须真实存在于结案选项 ----
        _opts = {}
        for _lk, _d in CLOSURE_REPORT_DATA.items():
            for _f in _d.get("fields", []):
                _opts[(_lk, _f.get("key"))] = set(_f.get("options", []))
        _bad2 = []
        for _pid, _rules in SOLUTION_UNLOCK_CLAIMS.items():
            for _lk, _fk, _anss in _rules:
                _real = _opts.get((_lk, _fk))
                if _real is None:
                    _bad2.append("%s→%s.%s 层/字段不存在" % (_pid, _lk, _fk))
                    continue
                for _a in _anss:
                    if _a not in _real:
                        _bad2.append("%s→%s.%s 答案「%s」不在选项内" % (_pid, _lk, _fk, _a))
        _chk(not _bad2, "C 类映射表答案全部真实存在（%s）" % (_bad2[:3] or "无"))

        # ---- 还原 ----
        store.hs_results = _bak_res
        persistent.closure_history = _bak_hist
        store.completed_reasoning_chains = _bak_rc

        _lines.append("")
        _lines.append("SG_UNLOCK_PROBE %s（PASS=%d FAIL=%d）"
                      % ("PASS" if _fail[0] == 0 else "FAIL", _ok[0], _fail[0]))
        try:
            with open("tools/_sg_unlock_probe_result.txt", "w", encoding="utf-8") as _f:
                _f.write("\n".join(_lines) + "\n")
        except Exception as _e:
            _lines.append("（写文件失败：%s）" % _e)
        return _fail[0]


label _sgu_probe_entry:
    python:
        _sgu_probe_run()
    $ quit(0)
