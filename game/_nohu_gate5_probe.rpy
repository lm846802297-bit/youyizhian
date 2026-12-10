# _nohu_gate5_probe.rpy —— 鸦DLC §五 线索发放时点门控·真机断言探针（2026-10-18）
# 一次性验证件（`_` 前缀＝.gitignore 忽略；⛔ 不入库、跑完可删）。
#
# 验证目标（投放表 §五 + 本轮 nohu_clues.rpy / nohu_explore.rpy 改动）：
#   ① nohu_clue_available：未到最小章 ⇒ False；到章 ⇒ True（含中间章锚，判据 35em）
#   ② nohu_gain：被门控拦住时返 False 且 ⛔ 不写袋（防御纵深）
#   ③ nohu_look（N 类热点）：未到章 ⇒ 返回 "ambient"、⛔ 不 mark_looked、⛔ 不发线索、
#      ⛔ 不推进时段 ⇒ 热点**保持可点**（章到了还能拿，⛔ 不成 35kz「空袋子」）
#   ④ 到章后 nohu_look ⇒ 正常收线索（mark＋gain＋时段＋1）
#
# 跑法：renpy.exe YYZA run --warp _nohu_gate5_probe.rpy:<label行号>（⛔ 只认行号，判据 9）
# 产物：tools/_gate5_probe.log（末行 GATE5 PASS / GATE5 FAIL n）

init python:
    import os as _g5_os
    _g5_dir = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools"
    _g5_log = _g5_dir + r"\_gate5_probe.log"
    _g5_fails = []

    def _g5_w(text):
        # 35lm：append 类日志必须自带体量截断（OC-2 预算 50000 B）
        def _trim_log(_p, _cap=40000):
            try:
                if _g5_os.path.getsize(_p) > _cap:
                    _raw = open(_p, "rb").read()[-_cap // 2:]
                    open(_p, "wb").write(b"[truncated]\n" + _raw)
            except Exception:
                pass
        try:
            with open(_g5_log, "a", encoding="utf-8") as _f:
                _f.write(text + "\n")
            _trim_log(_g5_log)
        except Exception:
            pass

    def _g5_eq(tag, got, want):
        ok = (got == want)
        _g5_w("%s %s got=%r want=%r" % ("PASS" if ok else "FAIL", tag, got, want))
        if not ok:
            _g5_fails.append(tag)


label _nohu_gate5_verify:
    python:
        try:
            with open(_g5_log, "w", encoding="utf-8") as _f:
                _f.write("=== §五 线索时点门控断言探针 ===\n")
        except Exception:
            pass

    # 干净袋 + 干净 looked（⛔ 不依赖进场状态）
    $ store.nohu_clues = []
    $ store.nohu_looked = []
    $ store.nohu_visited = ["village_in"]
    $ store.nohu_day = 1
    $ store.nohu_time = "早"
    $ store.nohu_cur_place = "village_in"

    python:
        # ── ① nohu_clue_available 逐锚（🔴 中间章锚＝35em：下标↔章号映射须解析对）──
        # 下标 7 = NOHU_CHAPTERS[7].key == "ch08" → 章号 8
        _g5_cases = [
            # (下标, 期望章号, N04(8), N08(14), N10(9))
            (0,  0, False, False, False),   # ch00-01：三者都未到
            (7,  8, True,  False, False),   # ch08：N04 恰到达（含边界 ≥）
            (8,  9, True,  False, True),    # ch09：N10 恰到达
            (13, 14, True, True,  True),    # ch14：N08 恰到达（全部到齐）
            (25, 26, True, True,  True),    # ch26：终局仍全 True
        ]
        for _idx, _want_ch, _a4, _a8, _a10 in _g5_cases:
            store.nohu_chapter = _idx
            _g5_eq("ch%d._nohu_clue_chapter" % _want_ch, _nohu_clue_chapter(), _want_ch)
            _g5_eq("ch%d.available N04" % _want_ch, nohu_clue_available("N04"), _a4)
            _g5_eq("ch%d.available N08" % _want_ch, nohu_clue_available("N08"), _a8)
            _g5_eq("ch%d.available N10" % _want_ch, nohu_clue_available("N10"), _a10)
        # 未列入表的 N 恒 True（⛔ 门控只管三只 drive 线索）
        store.nohu_chapter = 0
        _g5_eq("ch0.available N01(未列=恒可)", nohu_clue_available("N01"), True)

        # ── ② nohu_gain 防御纵深：ch01 拿 N04 → False 且不进袋 ──
        store.nohu_chapter = 0
        _g5_eq("ch0.gain N04 拒发", nohu_gain("N04"), False)
        _g5_eq("ch0.has N04 仍无", nohu_has("N04"), False)
        _g5_eq("ch0.gain N01 未列可发", nohu_gain("N01"), True)

        # ── ③ nohu_look 门控路径：鹭之池 n_body（N04）在 ch01 ──
        store.nohu_chapter = 0
        store.nohu_cur_place = "heron_pond"
        _time_before = int(store.nohu_day) * 10 + ["早", "昼", "黄昏", "夜"].index(store.nohu_time)
        _hs_n04 = nohu_find_hotspot("heron_pond", "n_body")
        _kind = nohu_look("heron_pond", _hs_n04)
        _g5_eq("ch0.look n_body 返回 ambient", _kind, "ambient")
        _g5_eq("ch0.look 后 N04 未入袋", nohu_has("N04"), False)
        _g5_eq("ch0.look 后热点未标记(可再点)", nohu_looked_at("heron_pond", "n_body"), False)
        _time_after = int(store.nohu_day) * 10 + ["早", "昼", "黄昏", "夜"].index(store.nohu_time)
        _g5_eq("ch0.look 后时段未推进", _time_after, _time_before)

        # ── ④ 到章后同热点正常收 ──
        store.nohu_chapter = 7  # ch08 ⇒ N04 到点
        _kind2 = nohu_look("heron_pond", _hs_n04)
        _g5_eq("ch8.look n_body 返回 clue", _kind2, "clue")
        _g5_eq("ch8.look 后 N04 入袋", nohu_has("N04"), True)
        _g5_eq("ch8.look 后已标记", nohu_looked_at("heron_pond", "n_body"), True)

        _g5_w("GATE5 %s (fails=%d)" % ("PASS" if not _g5_fails else "FAIL", len(_g5_fails)))
        if _g5_fails:
            _g5_w("failed items: " + ", ".join(_g5_fails))
        renpy.quit()
