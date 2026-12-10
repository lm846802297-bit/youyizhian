# ============================================================================
# _j11_walk.rpy —— J-11 二周目走查（未全清离开是否静默不抬层）2026-10-25
# ----------------------------------------------------------------------------
# 目的：把上一轮"未验"补掉 —— 实际模拟"二周目、只推翻一部分就离开"，看
#       truth_layer 是否停在原值（而非被 reach(2.0) 抬上去）。
#
# 方法：不能真跑 10 小时二周目，故用**真实函数链**复刻该状态：
#   ① 造二周目状态（week_ever_reached=2、truth_layer 复位）
#   ② 只把 RF1 记入 retro_cleared（模拟"只推翻一条"）
#   ③ 直接调用 cutscene 里那段真实逻辑（all_retro_cleared + reach_truth_layer）
#   ④ 断言 truth_layer 未被抬到 2.0
#
# env: YYZA_J11_WALK=1
# ⚠️ 未设 env ⇒ 零副作用。运行后会**复原** persistent 与 truth_layer。
# ============================================================================
init python:
    import os as _jw_os

    _j11_walk_armed = bool(_jw_os.environ.get("YYZA_J11_WALK"))
    _JW_LOG = _jw_os.path.join(config.basedir, "_j11_walk_result.txt")

    # judged 35lm：探针/日志必须自带体量截断（OC-2 预算治理）。
    _JW_LOG_CAP = 40000

    def _jw_log_trim(keep=25000):
        try:
            with open(_JW_LOG, "r", encoding="utf-8", errors="replace") as f:
                _t = f.read()
            with open(_JW_LOG, "w", encoding="utf-8") as f:
                f.write(_t[-keep:])
        except Exception:
            pass

    def _jw_log(msg):
        try:
            try:
                if _jw_os.path.getsize(_JW_LOG) > _JW_LOG_CAP:
                    _jw_log_trim()
            except OSError:
                pass
            with open(_JW_LOG, "a", encoding="utf-8") as f:
                f.write(str(msg) + "\n")
        except Exception:
            pass


screen _jw_result_screen():
    modal True
    add Solid("#101010", xysize=(config.screen_width, config.screen_height))
    vbox:
        xalign 0.5
        yalign 0.5
        spacing 8
        text "J-11 二周目走查（详见 _j11_walk_result.txt）":
            size 20 color "#cdbfa0" xalign 0.5
        text "[_jw_summary]":
            size 15 color "#8b7355" xalign 0.5


label _j11_walk_label:
    python:
        try:
            open(_JW_LOG, "w", encoding="utf-8").close()
        except Exception:
            pass
        _jw_log("=== J-11 WALK START ===")
        _p = 0
        _f = 0

        def _T(tag, cond, detail=""):
            global _p, _f
            if bool(cond):
                _p += 1
                _jw_log("[PASS] {} {}".format(tag, detail))
            else:
                _f += 1
                _jw_log("[FAIL] {} {}".format(tag, detail))

        # ---------- 备份 ----------
        _sv_week = getattr(persistent, "week_ever_reached", 1)
        _sv_cleared = list(persistent.retro_cleared or [])
        _sv_layer = getattr(store, "truth_layer", 1.0)

        # 2026-11-07：状态改写与断言全部包进 try，复原挪进 finally——
        #   原实现中途中抛异常会跳过复原，把 persistent.week_ever_reached 永久留在 2
        #   （若原值 3 则等于降级，`>=3` 的周目门控全灭）。
        try:
            # ---------- 造二周目 ----------
            persistent.week_ever_reached = 2
            store.truth_layer = 1.0
            persistent.retro_cleared = ["RF1"]         # 只推翻一条

            _jw_log("SETUP week=2, truth_layer=%.2f, cleared=%r" % (truth_layer, persistent.retro_cleared))

            # ---------- 断言 A：未全清 ----------
            _T("A 未全清 ⇒ all_retro_cleared False", all_retro_cleared() is False, "")

            # ---------- 复刻 cutscene 的真实逻辑（照抄 :694-699）----------
            _before = float(truth_layer)
            # 照抄 cutscene 现状逻辑（J-11 补修后：reach 在 if 内）
            if all_retro_cleared():
                _jw_log("  (收束段会播 —— 本用例不该走到)")
                reach_truth_layer(2.0)
            _after = float(truth_layer)

            _jw_log("  reach(2.0) 调用后 truth_layer = %.2f（调用前 %.2f）" % (_after, _before))

            # ---------- 断言 B：是否被抬层 ----------
            # 期望（若符合"未全清⇒静默不抬层"的裁定）应当是 _after == 1.0
            _lifted = (_after >= 1.99)
            _T("B 未全清时**不应**被抬到 2.0", (not _lifted),
               "| before=%.2f after=%.2f lifted=%s" % (_before, _after, _lifted))

            # ---------- 断言 C：全清时应抬层（对照，防"改死"）----------
            persistent.retro_cleared = [c["id"] for c in RETRO_FALSIFICATIONS]
            store.truth_layer = 1.0
            _ok_all = all_retro_cleared()
            reach_truth_layer(2.0)
            _T("C 全清时**应**抬到 2.0（对照）", (_ok_all and float(truth_layer) >= 1.99),
               "| all=%s layer=%.2f" % (_ok_all, truth_layer))
        finally:
            # ---------- 复原（断言块抛异常也必须执行）----------
            persistent.week_ever_reached = _sv_week
            persistent.retro_cleared = _sv_cleared
            store.truth_layer = _sv_layer
            _jw_log("RESTORED week=%r layer=%.2f" % (_sv_week, _sv_layer))

        _jw_summary = "PASS %d / FAIL %d" % (_p, _f)
        _jw_log("=== J-11 WALK END：%s ===" % _jw_summary)

    show screen _jw_result_screen
    pause 1.0
    $ renpy.quit()
    return
