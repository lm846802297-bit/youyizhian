# _bird_probe_shot.rpy —— 鸦DLC 独立手账「提交」真机截图探针（2026-10-18 P4 玩家面接线）
# 仅 YYZA_BIRD_SHOT=1 时由 start 跳入。
#
# 为什么单独看：鸦手账屏是不共享主线手账的**独立屏**（modal overlay），
#   现在新增了「提交这个判断」按钮（走鸦侧专属 hs_submit_bird）。
#   lint 不渲染 screen ⇒ 必须真机截图，确认：按钮出现／空间不挤压／
#   反馈 text 正常显示／悬置卡（drive=[]）走 thought 分支。
#
# 🔴 复用 §四十一 的坑经验：
#   · 被截图的屏是 modal ⇒ ⛔ 不能 show + pause（会挂死）；用**包装屏 + timer 自截图**
#   · lint 不渲染 screen ⇒ 必须真机截图
#   · screen default 变量不在 store 上 ⇒ 鸦手账屏加了可选参数 initial_sel
#     供探针直达选中态（生产路径不传 ⇒ 行为不变）。
#
# 覆盖四画面：
#   ① 未选卡初始视图（卡列表 8 张，零分母）
#   ② 选中 C1-A1（有 drive）提交前 —— 按钮出现
#   ③ 提交 C1-A1 一次 —— 驳回演出 + 反馈 text
#   ④ 选中 C1-A6（悬置卡 drive=[]）提交 —— thought 分支（「记了下来」）
#
# 输出：tools/_bird_shot_*.png ＋ tools/_bird_shot.log

init python:
    import os as _hbs_os

    _hbs_enabled = bool(_hbs_os.environ.get("YYZA_BIRD_SHOT"))
    _hbs_dir = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools"
    _hbs_log = _hbs_dir + r"\_bird_shot.log"

    def _hbs_write(text):
        try:
            import time as _t
            with open(_hbs_log, "a", encoding="utf-8") as _f:
                _f.write("{} {}\n".format(_t.strftime("%H:%M:%S"), text))
        except Exception:
            pass

    def _hbs_shot(name):
        try:
            _p = _hbs_dir + "\\_bird_shot_" + name + ".png"
            _ok = renpy.screenshot(_p)
            _hbs_write("shot {} ok={}".format(name, _ok))
            return None  # ⛔ 必须返回 None，否则 Function action 触发 restart_interaction 重置 timer 链
        except Exception as _e:
            _hbs_write("shot {} FAILED {!r}".format(name, _e))
            return None

    def _hbs_submit_then_set(sid):
        """探针专用：提交但不截图（留给下一个 timer 在新 frame 截）。

        ⛔ 不调 hs_submit_bird（其内部 restart_interaction 会打断后续 timer 链），
           直接调 hs_submit + hs_timeline_add，与 hs_submit_bird 等价。
        """
        _hbs_write(">>> submit_then_set enter sid={}".format(sid))
        try:
            _r = hs_submit(sid)
        except Exception as _e:
            _hbs_write(">>> hs_submit FAILED {!r}".format(_e))
            return None
        store.hs_bird_last_sid = sid
        store.hs_bird_last_text = str((_r or {}).get("text", ""))
        store.hs_bird_last_result = (_r or {}).get("result", "")
        try:
            hs_timeline_add(sid)
        except Exception as _e:
            _hbs_write(">>> timeline FAILED {!r}".format(_e))
        _hbs_write(">>> submit {} result={!r}".format(sid, (_r or {}).get("result")))
        return None


## ---- 包装屏 A：只看不提交（initial_sel 直达选中态）----
screen _hbs_wrap_view(sid="", shotname=""):
    use nohu_bird_notebook_screen(initial_sel=sid)
    timer 1.2 action Function(_hbs_shot, shotname)
    timer 1.6 action Return()


## ---- 包装屏 B：提交一次（提交前截图 → 提交 → 下一 frame 提交后截图）----
screen _hbs_wrap_submit(sid="", shotname_pre="", shotname_post=""):
    use nohu_bird_notebook_screen(initial_sel=sid)
    timer 1.2 action Function(_hbs_shot, shotname_pre)
    timer 1.8 action Function(_hbs_submit_then_set, sid)
    timer 2.6 action [Function(_hbs_shot, shotname_post), Return()]


label _bird_probe_shot_entry:
    python:
        try:
            with open(_hbs_log, "w", encoding="utf-8") as _f:
                _f.write("=== 鸦手账屏提交真机截图探针（timer 模式）===\n")
        except Exception:
            pass

    # ── 诊断：确认鸦卡与 drive 的可达性 ──
    python:
        _hbs_bird = [s for s in SOLUTION_CARDS if SOLUTION_CARDS[s].get("case") == "C1"]
        _hbs_write("鸦卡数 = {}".format(len(_hbs_bird)))
        for _s in ("C1-A1", "C1-A6"):
            _c = SOLUTION_CARDS.get(_s, {})
            _hbs_write("  {} title={!r} drive={} visible={}".format(
                _s, (_c.get("title", "") or "")[:20], _c.get("drive"), hs_visible(_s)))
        _hbs_write("函数可调用性: submit_then_set={!r}".format(
            "yes" if "_hbs_submit_then_set" in dir(store) else "NO"))

    # ── ① 未选卡初始视图 ──
    $ _hbs_write("--- ① 未选卡初始视图 ---")
    call screen _hbs_wrap_view(sid=None, shotname="1_empty")

    # ── ② 选中 C1-A1 提交前（按钮应出现）──
    $ _hbs_write("--- ② 选中 C1-A1 提交前 ---")
    call screen _hbs_wrap_view(sid="C1-A1", shotname="2_sel_A1_before")

    # ── ③ 提交 C1-A1 一次（驳回演出 + 反馈）──
    $ _hbs_write("--- ③ 提交 C1-A1 ---")
    $ hs_results.pop("C1-A1", None)
    $ hs_reveal_count.pop("C1-A1", None)
    call screen _hbs_wrap_submit(sid="C1-A1",
                                  shotname_pre="3_A1_before",
                                  shotname_post="3_A1_after")

    # ── ④ 选中 C1-A6（悬置卡）提交 → thought 分支 ──
    $ _hbs_write("--- ④ 提交 C1-A6（悬置卡）---")
    $ hs_results.pop("C1-A6", None)
    $ hs_reveal_count.pop("C1-A6", None)
    call screen _hbs_wrap_submit(sid="C1-A6",
                                  shotname_pre="4_A6_before",
                                  shotname_post="4_A6_after")

    # ── ⑤ 补 N10 线索后提交 C1-A1 → rejected 分支（驳回演出）──
    # 🔴 2026-10-18 §五 门控批：袋直写（探针要的是「袋里有 N10」这个前提，
    #    ⛔ 不走 nohu_gain——nohu_gain 有章门控会拦；探针设过 ch14/ch26 章态，
    #    但 ⑤ 跑在最前、章态不保证，故用直写把门控面与本画面解耦）。
    $ _hbs_write("--- ⑤ 加 N10 线索后提交 C1-A1（期待 rejected）---")
    $ _nohu_clues_orig = list(getattr(store, "nohu_clues", None) or [])
    python:
        store.nohu_clues = list(set(store.nohu_clues or []) | {"N10"})
        _hbs_write("bag-write N10, nohu_has N10 -> {}".format(nohu_has("N10")))
        _hbs_write("drive_state C1-A1 -> {}".format(hs_drive_state("C1-A1")))
    $ hs_results.pop("C1-A1", None)
    $ hs_reveal_count.pop("C1-A1", None)
    call screen _hbs_wrap_submit(sid="C1-A1",
                                  shotname_pre="5_A1_rej_before",
                                  shotname_post="5_A1_rej_after")

    # ── 清理探针残留 ──
    $ hs_results.pop("C1-A1", None)
    $ hs_reveal_count.pop("C1-A1", None)
    $ hs_results.pop("C1-A6", None)
    $ hs_reveal_count.pop("C1-A6", None)
    $ store.nohu_clues = _nohu_clues_orig

    # ── ⑥/⑦ 信息投放表 §八 两态对比：ch01 vs ch26 提交 C1-A5 ──
    #   C1-A5 drive=N08；加 N08 后 drive_state=full。
    #   🔴 必须走 hs_submit_bird（真机 UI 的「提交这个判断」按钮走它）才能验证分级门控；
    #   _hbs_submit_then_set 是裸 hs_submit，会绕过门控（故 ⑤ 的 rejected 是"裸对照"，不代表 UI）。
    python:
        _hbs_write("--- ⑥ 分级门控 ch01 提交 C1-A5（有 N08，期待被拦 → thought）---")
        _hbs_chapter_orig = getattr(store, "nohu_chapter", None)
        store.nohu_chapter = 0  # 🔴 ch00-01 真实下标（⛔ 非 1；2026-10-18 订正门控锚）
        _hbs_write("ch01: bird_card_revealed(C1-A5)={} bird_rebuttals_visible(C1-A5)={} 条".format(
            bird_card_revealed("C1-A5"), len(bird_rebuttals_visible("C1-A5"))))
        # 🔴 §五 门控批：同 ⑤，袋直写（ch00-01 时 nohu_gain("N08") 会被章门控拒发）
        store.nohu_clues = list(set(store.nohu_clues or []) | {"N08"})
        _hbs_write("bag-write N08 -> {}".format(nohu_has("N08")))
        _hbs_write("  drive_state C1-A5 -> {}".format(hs_drive_state("C1-A5")))
    $ hs_results.pop("C1-A5", None)
    $ hs_reveal_count.pop("C1-A5", None)
    # 先截详情区（反证数应少）——用 view（不提交），验证反证分级渲染
    call screen _hbs_wrap_view(sid="C1-A5", shotname="6_ch01_A5_view")
    python:
        # 再走 hs_submit_bird 验证提交门控（真实 UI 路径）
        hs_submit_bird("C1-A5")
        _hbs_write(">>> hs_submit_bird(C1-A5) ch01 -> result={!r} text={!r}".format(
            getattr(store, "hs_bird_last_result", ""),
            (getattr(store, "hs_bird_last_text", "") or "")[:40]))
    call screen _hbs_wrap_view(sid="C1-A5", shotname="6_ch01_A5_after")

    python:
        _hbs_write("--- ⑦ 分级门控 ch26 提交 C1-A5（期待 rejected + L3 解封）---")
        store.nohu_chapter = 25  # 🔴 ch26 真实下标（⛔ 非 26——26 超界；2026-10-18 订正）
        _hbs_write("ch26: bird_rebuttals_visible(C1-A5)={} 条".format(len(bird_rebuttals_visible("C1-A5"))))
        _hbs_write("  drive_state C1-A5 -> {}".format(hs_drive_state("C1-A5")))
    $ hs_results.pop("C1-A5", None)
    $ hs_reveal_count.pop("C1-A5", None)
    call screen _hbs_wrap_view(sid="C1-A5", shotname="7_ch26_A5_view")
    python:
        hs_submit_bird("C1-A5")
        _hbs_write(">>> hs_submit_bird(C1-A5) ch26 -> result={!r} text={!r}".format(
            getattr(store, "hs_bird_last_result", ""),
            (getattr(store, "hs_bird_last_text", "") or "")[:40]))
    call screen _hbs_wrap_view(sid="C1-A5", shotname="7_ch26_A5_after")

    # ── ⑧ 错位修复验证：ch14（真实下标 13）时 C1-A1 应可见、反证应 0 条（L8866/L8874
    #     揭示章 ch15、L8862 揭示章 ch26 都未到）→ 提交应 thought ⛔ 无 L3 ──
    #     🔴 旧实现把下标当章号：下标 13 与 A1 阈值 14 比较 → 13>=14=False → A1 不可见（错位）。
    #     订正后 _bird_chapter()=14 → A1 可见。
    python:
        _hbs_write("--- ⑧ 错位修复验证：ch14(下标13) view C1-A1 ---")
        store.nohu_chapter = 13
        _hbs_write("ch14: _bird_chapter 应=14，bird_card_revealed(C1-A1)={} bird_rebuttals_visible(C1-A1)={} 条".format(
            bird_card_revealed("C1-A1"), len(bird_rebuttals_visible("C1-A1"))))
    $ hs_results.pop("C1-A1", None)
    $ hs_reveal_count.pop("C1-A1", None)
    call screen _hbs_wrap_view(sid="C1-A1", shotname="8_ch14_A1_view")
    python:
        nohu_gain("N10")
        hs_submit_bird("C1-A1")
        _hbs_write(">>> hs_submit_bird(C1-A1) ch14 -> result={!r} text={!r}".format(
            getattr(store, "hs_bird_last_result", ""),
            (getattr(store, "hs_bird_last_text", "") or "")[:60]))
    call screen _hbs_wrap_view(sid="C1-A1", shotname="8_ch14_A1_after")

    # ── 清理分级门控残留 ──
    $ hs_results.pop("C1-A5", None)
    $ hs_reveal_count.pop("C1-A5", None)
    python:
        if _hbs_chapter_orig is None:
            del store.nohu_chapter
        else:
            store.nohu_chapter = _hbs_chapter_orig
        store.nohu_clues = _nohu_clues_orig
    $ _hbs_write("=== 探针结束 ===")
    $ quit(0)