# -*- coding: utf-8 -*-
# ============================================================================
# _si_probe.rpy —— 通道 G「解答问询三层应答」验收探针
# ----------------------------------------------------------------------------
# 门控：$env:YYZA_SI_PROBE='1'
# 输出：tools/_si_probe_result.txt
#
# 验证项：
#   1. 三层分类正确（Hard／Soft／Speculation）
#   2. ⛔ 三禁优先（L5 动机／L4 物理洞／L6 第七层）——必须盖过普通应答
#   3. ⛔ L6 禁「沉默」：应答**不得**含「没有第七层」
#   4. ⛔ L5 禁：应答须引向「谁安排的」（2026-10-26 修：原写「谁写的」，
#      那是 2026-10-10 00:20 本探针写就时的旧口径；同日 17:11 提交 1f9af528
#      「执笔者→叙述者」批把措辞统一改为「谁安排的」，探针未同步 ⇒ 假红）
#   5. ⛔ 无开发者术语、无分母
#   6. ⛔ 纯只读（调用前后 store 状态不变）
# ============================================================================

init python:
    def _si_probe_run():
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

        _lines.append("=== 通道 G 三层应答探针 ===")

        # ---- 1. 三层分类 ----
        _cases = [
            ("最早发现钥匙的人是谁", "hard"),
            ("香月的身世有什么暗示", "soft"),
            ("香月是不是主谋", "spec"),
        ]
        for _txt, _want in _cases:
            _got = si_classify(_txt)
            _chk(_got == _want, "分类「%s」→ %s（期望 %s）" % (_txt, _got, _want))

        # ---- 2. 三禁优先 ----
        _bans = [
            ("香月为什么要杀人", "ban_l5_motive"),
            ("她怎么把尸体挂上三米十字架", "ban_l4_hole"),
            ("是不是没有第七层", "ban_l6"),
            ("第七层到底是什么", "ban_l6"),
        ]
        for _txt, _want in _bans:
            _got = si_classify(_txt)
            _chk(_got == _want, "三禁「%s」→ %s（期望 %s）" % (_txt[:16], _got, _want))

        # ---- 3. ⛔ L6 不得说「没有第七层」----
        _a6 = si_answer("是不是没有第七层")
        _chk("没有第七层" not in _a6, "L6 应答不含「没有第七层」（实测=%r）" % _a6)
        _chk(_a6.strip() in ("……", "...", ""), "L6 应答为沉默（实测=%r）" % _a6)

        # ---- 4. ⛔ L5 须引向「谁安排的」（⛔ 不是「谁写的」——见文件头 4 的说明）----
        _a5 = si_answer("香月为什么要杀人")
        _chk("谁安排的" in _a5, "L5 应答引向「谁安排的」（实测=%r）" % _a5[:30])
        _chk("谁写的" not in _a5, "L5 应答⛔ 不复用已废弃的「谁写的」（词根统一后应为「谁安排的」；实测=%r）" % _a5[:30])

        # ---- 5. ⛔ L4 不补答 ----
        _a4 = si_answer("她怎么把尸体挂上三米十字架")
        _chk("答不上来" in _a4 or "断了" in _a4,
             "L4 应答明说答不上来（实测=%r）" % _a4[:30])

        # ---- 6. ⛔ 无开发者术语 / 无分母 ----
        import re as _re3
        _bad = []
        _all = [si_answer(t) for t, _ in _cases + _bans]
        for _a in _all:
            if not _a:
                continue
            if _re3.search(r"\d+\s*/\s*\d+", _a):
                _bad.append(("分母", _a[:20]))
            for _term in ("§", "A-", "classified", "is_step", "layer", "flag", "Hard", "Soft", "Speculation"):
                if _term in _a:
                    _bad.append((_term, _a[:20]))
        _chk(not _bad, "无开发者术语/分母（命中 %r）" % (_bad[:3],))

        # ---- 7. ⛔ 纯只读 ----
        _b1 = (dict(getattr(store, "hs_results", {}) or {}),
               dict(getattr(store, "hs_excluded", {}) or {}),
               int(getattr(store, "week_count", 1) or 1))
        for _t, _ in _cases + _bans:
            si_answer(_t)
        _b2 = (dict(getattr(store, "hs_results", {}) or {}),
               dict(getattr(store, "hs_excluded", {}) or {}),
               int(getattr(store, "week_count", 1) or 1))
        _chk(_b1 == _b2, "纯只读（调用前后 store 状态一致）")

        # ---- 8. 不中意图时返回空 ----
        _chk(si_answer("今天天气不错") == "", "不中意图 → 返回空（不干扰既有逻辑）")

        _lines.append("")
        _lines.append("SI_PROBE %s（PASS=%d FAIL=%d）"
                      % ("PASS" if _fail[0] == 0 else "FAIL", _ok[0], _fail[0]))
        try:
            with open("tools/_si_probe_result.txt", "w", encoding="utf-8") as _f:
                _f.write("\n".join(_lines) + "\n")
        except Exception as _e:
            _lines.append("（写文件失败：%s）" % _e)
        return _fail[0]


label _si_probe_entry:
    python:
        _si_probe_run()
    $ quit(0)
