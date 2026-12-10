# _bird_playthrough_probe.rpy —— 鸦DLC 三批改动叠加·真机试玩链探针（2026-10-19 主人授权 B）
# 一次性件（`_` 前缀＝gitignore）。跑法：renpy.exe YYZA run --warp _bird_playthrough_probe.rpy:<行号>
#
# 模拟主人 ch08→ch15 试玩段的核心体验（机验＋目检双证据）：
#   ① ch08（下标7）：到池畔 n_body（N04 恰到达日）→ 勘验成功收线索（§五 门控「恰到达＝可发」）
#   ② ch08 鸦手账：A4（可见章 9）未到 ⇒ 卡列表不见 A4（§四 卡可见性）
#   ③ ch15（下标14）：A1 可见（章 14 到）＋反证 2 条渲染（§三 分级）＋无行号（清洗）
#   ④ ch15 提交 A1 一次：reveal=1/2 ⇒ 引导提示**在场**（B 批）；反证详情区 1 条
#   ⑤ 显尽后再看：引导提示**消失**（终局态不多嘴）
#   ⑥ ch08 提交 A4：卡可见但 A4 drive=N04 已收 ⇒ rejected 正常链
# 截图三张：8_ch08_pool（勘验后）／9_ch15_A1_first（首提后）／10_ch15_A1_done（显尽后）

init python:
    import os as _pt_os
    _pt_dir = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools"
    _pt_log = _pt_dir + r"\_bird_playthrough.log"
    _pt_fails = []

    def _pt_w(t):
        def _trim(_p, _cap=40000):
            try:
                if _pt_os.path.getsize(_p) > _cap:
                    _raw = open(_p, "rb").read()[-_cap // 2:]
                    open(_p, "wb").write(b"[truncated]\n" + _raw)
            except Exception:
                pass
        try:
            with open(_pt_log, "a", encoding="utf-8") as _f:
                _f.write(t + "\n")
            _trim(_pt_log)
        except Exception:
            pass

    def _pt_eq(tag, got, want):
        ok = (got == want)
        _pt_w("%s %s got=%r want=%r" % ("PASS" if ok else "FAIL", tag, got, want))
        if not ok:
            _pt_fails.append(tag)

    def _pt_shot(name):
        try:
            _p = _pt_dir + "\\_bird_pt_" + name + ".png"
            _pt_w("shot %s ok=%s" % (name, renpy.screenshot(_p)))
        except Exception as _e:
            _pt_w("shot %s FAILED %r" % (name, _e))
        return None


screen _pt_wrap(sid="", shotname=""):
    use nohu_bird_notebook_screen(initial_sel=sid)
    timer 1.2 action Function(_pt_shot, shotname)
    timer 1.7 action Return()


label _bird_playthrough_verify:
    python:
        with open(_pt_log, "w", encoding="utf-8") as _f:
            _f.write("=== ch08→ch15 试玩链探针 ===\n")
        # 干净态
        store.nohu_clues = []
        store.nohu_looked = []
        store.nohu_day = 8
        store.nohu_time = "早"
        store.nohu_cur_place = "heron_pond"
        for _s in ("C1-A1", "C1-A4"):
            hs_results.pop(_s, None); hs_reveal_count.pop(_s, None)

        # ── ① ch08 到达日：池畔勘验应成功 ──
        store.nohu_chapter = 7  # ch08
        _hs = nohu_find_hotspot("heron_pond", "n_body")
        _kind = nohu_look("heron_pond", _hs)
        _pt_eq("① ch08 勘验返回 clue", _kind, "clue")
        _pt_eq("① N04 入袋", nohu_has("N04"), True)

        # ── ② ch08 手账：A4（可见章 9）未到 ⇒ 不可见 ──
        _pt_eq("② ch08 A4 卡不可见", bird_card_revealed("C1-A4"), False)

        # ── ③ ch15：A1 可见＋反证 2 条 ──
        store.nohu_chapter = 14  # ch15
        store.nohu_clues = list(set(store.nohu_clues or []) | {"N10"})
        _pt_eq("③ ch15 A1 卡可见", bird_card_revealed("C1-A1"), True)
        _pt_eq("③ ch15 A1 可见反证 2 条", len(bird_rebuttals_visible("C1-A1")), 2)

        # ── ④ 首提 A1：reveal=1 ⇒ 引导在场 ──
        hs_submit_bird("C1-A1")
        _pt_eq("④ A1 state=rejected", (hs_results or {}).get("C1-A1"), "rejected")
        _pt_eq("④ reveal=1", int(hs_reveal_count.get("C1-A1", 0)), 1)
        _pt_eq("④ 引导在场", _bird_more_hint("C1-A1"), True)
        _lt = getattr(store, "hs_bird_last_text", "") or ""
        _pt_eq("④ 反馈无行号", ("L8866" in _lt or "L8874" in _lt), False)

        # ── ⑤ 显尽：引导消失 ──
        hs_submit_bird("C1-A1")
        _pt_eq("⑤ reveal=2", int(hs_reveal_count.get("C1-A1", 0)), 2)
        _pt_eq("⑤ 引导消失", _bird_more_hint("C1-A1"), False)

        # ── ⑥ ch08 A4：drive=N04 已收 ⇒ 首提 rejected ──
        store.nohu_chapter = 8  # ch09（A4 可见章 9 到）
        hs_submit_bird("C1-A4")
        _pt_eq("⑥ ch09 A4 rejected", (hs_results or {}).get("C1-A4"), "rejected")

    # ── 截图组（目检素材）──
    # 🔴 语法坑（35ma 同族·本轮首跑实锤）：`$ renpy.call_screen(...)` 与 `call screen`
    #    是**脚本层语句**，⛔ 塞进 python: 块（被 exec 吞 ⇒ 截图 0 张）。拉回 label 层。
    # ⚠️ 二坑：裸函数调用语句要 `$` 前缀（`store.x = …`／`_pt_w(...)` 均不例外）。
    $ store.nohu_chapter = 14
    $ _pt_rv1 = renpy.call_screen("_pt_wrap", sid="C1-A1", shotname="9_ch15_A1_first")
    python:
        hs_submit_bird("C1-A1")   # reveal=2 显尽
    call screen _pt_wrap(sid="C1-A1", shotname="10_ch15_A1_done")

    # 清理
    python:
        for _s in ("C1-A1", "C1-A4"):
            hs_results.pop(_s, None); hs_reveal_count.pop(_s, None)
    $ _pt_w("PLAYTHROUGH %s (fails=%d)" % ("PASS" if not _pt_fails else "FAIL", len(_pt_fails)))
    if _pt_fails:
        $ _pt_w("failed: " + ", ".join(_pt_fails))
    return
