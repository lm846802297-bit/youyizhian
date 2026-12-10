# _solution_gallery_shot.rpy —— 档案「解答」页真机截图探针（2026-10-09）
# 仅 YYZA_SG_SHOT=1 时由 start 跳入。
#
# 为什么需要它：`renpy lint` **不渲染 screen**——screen 语法错误、运行时 NameError、
#   布局崩溃（如 padding 单值 int）lint 全都抓不到。本探针**真的把屏渲染出来并截图**。
#
# 🔴 踩坑（第一版挂死，勿改回）：被截图的屏是 `modal True`，**modal 会拦截交互**——
#   若在 label 里 `show screen` 后 `pause`，pause 的交互永远等不到输入 → 进程挂死
#   （且 lint 无任何报错）。正确做法＝`replay.rpy:515` 的 **timer 自截图**模式：
#   用**包装屏** `use` 真实屏 ＋ `timer N action [Function(renpy.screenshot, ...), Return()]`，
#   再 `call screen` 包装屏（call screen 本身是交互，timer 能正常触发）。
#   ⛔ 生产屏一行不改。
#
# 输出：tools/_sg_shot_*.png ＋ tools/_sg_shot.log

init python:
    import os as _sgs_os

    _sgs_enabled = bool(_sgs_os.environ.get("YYZA_SG_SHOT"))
    _sgs_dir = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools"
    _sgs_log = _sgs_dir + r"\_sg_shot.log"

    def _sgs_write(text):
        try:
            import time as _t
            with open(_sgs_log, "a", encoding="utf-8") as _f:
                _f.write("{} {}\n".format(_t.strftime("%H:%M:%S"), text))
        except Exception:
            pass

    def _sgs_shot(name):
        """截图并记录；返回 True（供 timer 链继续）。"""
        try:
            _p = _sgs_dir + "\\_sg_shot_" + name + ".png"
            _ok = renpy.screenshot(_p)
            _sgs_write("shot {} ok={}".format(name, _ok))
            return bool(_ok)
        except Exception as _e:
            _sgs_write("shot {} FAILED {!r}".format(name, _e))
            return False


## ---- 包装屏（⛔ 只在本探针内，生产路径不引用）----
screen _sgs_wrap_gallery():
    use solution_gallery
    timer 1.4 action [Function(_sgs_shot, "1_gate_closed"), Return()]


screen _sgs_wrap_sections():
    use solution_gallery
    timer 1.4 action [Function(_sgs_shot, "2_sections"), Return()]


screen _sgs_wrap_proof(sid="", shotname=""):
    use solution_proof_view(sid=sid)
    timer 1.4 action [Function(_sgs_shot, shotname), Return()]


## ---- 诊断屏：分辨「数据/循环变量/高度」三种假设（⛔ 仅探针用）----
screen _sgs_diag():
    add Solid("#101010")
    vbox:
        xpos 40
        ypos 20
        spacing 6

        $ _dp = solution_proof("L1")
        text "A. keys = %s" % sorted(_dp.keys()):
            size 18
            color "#ffdd88"
        text "B. deriv type=%s len=%s" % (type(_dp.get("derivation")).__name__,
                                          len(_dp.get("derivation") or [])):
            size 18
            color "#ffdd88"

        ## 假设一：数据本身有问题 → 这段会空
        text "C. 直接展开（用 d 作循环变量）:":
            size 18
            color "#88ff88"
        for d in _dp.get("derivation", []):
            text "   C| %s" % d:
                size 16
                color "#e8e0d0"

        ## 假设二：`_d` 变量名冲突 → C 有、D 无
        text "D. 用 _d 作循环变量:":
            size 18
            color "#88ff88"
        for _d in _dp.get("derivation", []):
            text "   D| %s" % _d:
                size 16
                color "#e8e0d0"

        text "E. conclusion = %s" % _dp.get("conclusion", "NONE"):
            size 18
            color "#ffdd88"

    timer 1.6 action [Function(_sgs_shot, "3b_diag"), Return()]


label _solution_gallery_shot_entry:
    python:
        try:
            with open(_sgs_log, "w", encoding="utf-8") as _f:
                _f.write("=== solution_gallery 真机截图探针（timer 模式）===\n")
        except Exception:
            pass
        _sgs_wk_backup = getattr(persistent, "logic_graduation_viewed", False)

    # ── ① 门槛未达：指路文案 ──
    $ persistent.logic_graduation_viewed = False
    $ _sgs_write("--- ① 门槛未达 ---")
    call screen _sgs_wrap_gallery

    # ── ② 门槛已达：三态分区列表 ──
    $ persistent.logic_graduation_viewed = True
    $ _sgs_write("--- ② 三态分区列表 ---")
    call screen _sgs_wrap_sections

    # ── ③ 单条证明展开（L 系：正文四层解答）──
    $ _sgs_write("--- ③ L 系证明 L1 ---")
    call screen _sgs_wrap_proof(sid="L1", shotname="3_proof_L1")

    # ── ③b 定向诊断：分辨「数据／循环变量／高度」三种假设 ──
    $ _sgs_write("--- ③b 诊断 ---")
    call screen _sgs_diag

    # ── ④ 单条证明展开（H 系：外部假说）──
    $ _sgs_write("--- ④ H 系证明 H20 ---")
    call screen _sgs_wrap_proof(sid="H20", shotname="4_proof_H20")

    # ── ⑤ 真值表分支 ──
    python:
        _sgs_tt = None
        for _sid in solution_proofs_without_card():
            _pf = solution_proof(_sid)
            if _pf.get("truth_table") and _pf.get("truth_rows"):
                _sgs_tt = _sid
                break
        _sgs_write("--- ⑤ 真值表条目 sid={} ---".format(_sgs_tt))
    if _sgs_tt:
        call screen _sgs_wrap_proof(sid=_sgs_tt, shotname="5_proof_truthtable")

    # ── ⑥ 命名空间桥回归（AP 卡能否取到 proof）──
    python:
        _sgs_ap = solution_proof("AP-A1")
        _sgs_write("AP-A1 经桥取 proof: title={!r} 有derivation={}".format(
            _sgs_ap.get("title"), bool(_sgs_ap.get("derivation"))))
        persistent.logic_graduation_viewed = _sgs_wk_backup
        _sgs_write("=== 探针结束 ===")
    $ quit(0)
