# _hypothesis_proof_shot.rpy —— 卡面「证」视图真机截图探针（2026-10-09）
# 仅 YYZA_HS_SHOT=1 时由 start 跳入。
#
# 为什么单独看：卡面「证」视图与档案「解答」页**共用清洗函数**（solution_proof_player_*），
#   但 **UI 结构完全不同**——它在假设卡面板（hypothesis_panel，modal 1160x700）的
#   卡详情区内，是**嵌套在既有面板里的一小块**，不是独立全屏。
#   ⇒ 必须单独目检：空间挤压、滚动、字号、清洗是否生效。
#
# 🔴 复用 §四十一 的坑经验：
#   · 被截图的屏是 modal ⇒ ⛔ 不能 show + pause（会挂死）；用**包装屏 + timer 自截图**
#   · lint 不渲染 screen ⇒ 必须真机截图
#
# 覆盖四画面：
#   ① 卡详情（AP 卡，证明**未展开**）——确认「看它的逻辑证明 →」按钮**确实出现**
#   ② 门槛未达 + 展开 —— 指路文案
#   ③ 门槛已达 + 展开（AP 卡，如 AP-A1）—— 证明正文（验证清洗）
#   ④ 门槛已达 + 展开（含开发者术语最重的卡，如 AP-A10 边界条款）
#
# 输出：tools/_hs_shot_*.png ＋ tools/_hs_shot.log

init python:
    import os as _hss_os

    _hss_enabled = bool(_hss_os.environ.get("YYZA_HS_SHOT"))
    _hss_dir = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools"
    _hss_log = _hss_dir + r"\_hs_shot.log"

    def _hss_write(text):
        try:
            import time as _t
            with open(_hss_log, "a", encoding="utf-8") as _f:
                _f.write("{} {}\n".format(_t.strftime("%H:%M:%S"), text))
        except Exception:
            pass

    def _hss_shot(name):
        try:
            _p = _hss_dir + "\\_hs_shot_" + name + ".png"
            _ok = renpy.screenshot(_p)
            _hss_write("shot {} ok={}".format(name, _ok))
            return bool(_ok)
        except Exception as _e:
            _hss_write("shot {} FAILED {!r}".format(name, _e))
            return False


## ---- 包装屏：给生产屏传**可选参数**预设卡与展开态，再 timer 自截图 ----
##   ⭐ hypothesis_panel 已加两个可选参数（initial_sel / initial_proof，默认 None/False），
##   生产路径不传 ⇒ 行为不变。探针借此直达目标状态，⛔ 不复制生产代码（避免漂移）。
screen _hss_wrap(sid="", show_proof=False, shotname=""):
    use hypothesis_panel(initial_sel=sid, initial_proof=show_proof)
    timer 1.6 action [Function(_hss_shot, shotname), Return()]


label _hypothesis_proof_shot_entry:
    python:
        try:
            with open(_hss_log, "w", encoding="utf-8") as _f:
                _f.write("=== 卡面「证」视图真机截图探针（timer 模式）===\n")
        except Exception:
            pass
        _hss_wk_backup = getattr(persistent, "logic_graduation_viewed", False)

    # ── 诊断：确认卡库与 proof 的可达性 ──
    python:
        _hss_ap = [s for s in SOLUTION_CARDS if s.startswith("AP-")]
        _hss_write("AP 卡数 = {}".format(len(_hss_ap)))
        for _s in ("AP-A1", "AP-A10", "AP-F1"):
            _p = solution_proof(_s)
            _hss_write("  {} 可见={} proof={} title={!r}".format(
                _s, hs_visible(_s), bool(_p), (_p or {}).get("title", "")[:30]))

    # ── ⓪ 决定性测试：证明截图**第一个**执行 ──
    #   目的＝分辨「截图③内容从中段开始」是 ① 探针假象（同 tag 屏幕状态复用）
    #   还是 ② 真实滚动偏移 bug。若本张标题回到顶部 ⇒ 假象；否则 ⇒ 真 bug。
    $ persistent.logic_graduation_viewed = True
    $ _hss_write("--- ⓪ 先跑证明（决定性测试）---")
    call screen _hss_wrap(sid="AP-A1", show_proof=True, shotname="0_proof_first")

    # ── ① 卡详情（AP-A1，证明未展开）→ 确认按钮出现 ──
    $ persistent.logic_graduation_viewed = True
    $ _hss_write("--- ① 卡详情未展开（按钮应出现）---")
    call screen _hss_wrap(sid="AP-A1", show_proof=False, shotname="1_card_button")

    # ── ② 门槛未达 + 展开 → 指路文案 ──
    $ persistent.logic_graduation_viewed = False
    $ _hss_write("--- ② 门槛未达 + 展开 ---")
    call screen _hss_wrap(sid="AP-A1", show_proof=True, shotname="2_gate_closed")

    # ── ③ 门槛已达 + 展开（AP-A1 双胞胎）→ 证明正文 ──
    $ persistent.logic_graduation_viewed = True
    $ _hss_write("--- ③ 展开 AP-A1（清洗验证）---")
    call screen _hss_wrap(sid="AP-A1", show_proof=True, shotname="3_proof_open")

    # ── ④ 展开 AP-A10（边界条款，原始含 classified(boundary)）──
    $ _hss_write("--- ④ 展开 AP-A10（术语最重）---")
    call screen _hss_wrap(sid="AP-A10", show_proof=True, shotname="4_proof_A10")

    $ persistent.logic_graduation_viewed = _hss_wk_backup
    $ _hss_write("=== 探针结束 ===")
    $ quit(0)
