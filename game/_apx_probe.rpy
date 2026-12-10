# ============================================================================
# _apx_probe.rpy —— AP-X 并列视图真机探针（2026-10-25）
# ----------------------------------------------------------------------------
# 断言：
#   A1 未持任何 X 卡 drive 线索时，apx_cards() 为空（剧透门槛生效）
#   A2 持有某条 drive 后，对应卡出现、其余不出现
#   A3 屏源码**不含**开发术语（"创作性解答/不可证伪/范式"）——C4 四不
#   A4 屏源码**不含**数量显示（"共 N/已读/还差"）——C3 零分母
#   A5 屏能真机渲染（show + 截图不抛异常，且截图非全黑）
#
# env: YYZA_APX_PROBE=1
# ============================================================================
init python:
    import os as _ap_os

    _apx_probe_armed = bool(_ap_os.environ.get("YYZA_APX_PROBE"))
    _AP_LOG = _ap_os.path.join(config.basedir, "_apx_probe_result.txt")
    _AP_PNG = _ap_os.path.join(config.basedir, "_apx_probe.png")
    _AP_CAP = 40000

    def _ap_trim(keep=25000):
        try:
            with open(_AP_LOG, "r", encoding="utf-8", errors="replace") as f:
                _t = f.read()
            with open(_AP_LOG, "w", encoding="utf-8") as f:
                f.write(_t[-keep:])
        except Exception:
            pass

    def _ap_log(msg):
        try:
            try:
                if _ap_os.path.getsize(_AP_LOG) > _AP_CAP:
                    _ap_trim()
            except OSError:
                pass
            with open(_AP_LOG, "a", encoding="utf-8") as f:
                f.write(str(msg) + "\n")
        except Exception:
            pass


    def _apx_shot():
        """timer 回调：在**新的 frame** 里截图（此时屏已合成）。"""
        try:
            _ok = renpy.screenshot(_AP_PNG)
            import os as _o
            _sz = _o.path.getsize(_AP_PNG) if _o.path.exists(_AP_PNG) else 0
            _good = bool(_ok and _sz > 10000)
            store._apx_shot_ok = _good
            _ap_log("[%s] A5 并列视图真机渲染并截图 ok=%s bytes=%d" % (
                "PASS" if _good else "FAIL", _ok, _sz))
            return None
        except Exception as _e:
            _ap_log("[FAIL] A5 截图异常 %r" % (_e,))
            return False


screen _apx_wrap_shot():
    use apx_parallel_screen
    timer 1.2 action Function(_apx_shot)
    timer 1.8 action Return()


screen _apx_result_screen():
    modal True
    add Solid("#101010", xysize=(config.screen_width, config.screen_height))
    vbox:
        xalign 0.5
        yalign 0.5
        spacing 8
        text "AP-X 并列视图探针（详见 _apx_probe_result.txt）":
            size 20 color "#cdbfa0" xalign 0.5
        text "[_apx_summary]":
            size 15 color "#8b7355" xalign 0.5


label _apx_probe_label:
    python:
        import io as _ap_io
        try:
            open(_AP_LOG, "w", encoding="utf-8").close()
        except Exception:
            pass
        _ap_log("=== APX PROBE START ===")
        _p = 0
        _f = 0

        def _T(tag, cond, detail=""):
            global _p, _f
            if bool(cond):
                _p += 1
                _ap_log("[PASS] {} {}".format(tag, detail))
            else:
                _f += 1
                _ap_log("[FAIL] {} {}".format(tag, detail))

        _sv_collected = list(getattr(store, "collected", []) or [])

        # ---------- A1 无 drive 线索 → 空 ----------
        store.collected = []
        _c0 = apx_cards()
        _ids0 = [sid for sid, _ in _c0]
        # 2026-10-25 主人裁定 B：X6 单独特设门槛（drive=R16），其余 5 张仍无门槛。
        #   ⇒ 无线索时应恰为 5 张，且**不含 AP-X6**。
        _T("A1 无 R16 时 X6 不出现、其余 5 张在",
           (len(_c0) == 5 and "AP-X6" not in _ids0), "| got=%r" % (_ids0,))

        # ---------- A2 持有一条 drive → 只出现对应卡 ----------
        store.collected = ["U53"]
        try:
            store.clue_meta.setdefault("U53", {"title": "棺", "text": "棺", "category": "U"})
        except Exception:
            pass
        _c1 = [sid for sid, _ in apx_cards()]
        _T("A2 持无关线索(U53) X6 仍不出现",
           ("AP-X6" not in _c1 and len(_c1) == 5), "| got=%r" % (_c1,))

        # ---------- A3 无开发术语 ----------
        try:
            _src = _ap_io.open(_ap_os.path.join(config.basedir, "game", "systems", "apx_parallel.rpy"),
                               encoding="utf-8").read()
        except Exception:
            _src = ""
        _bad_terms = []
        for _line in _src.split("\n"):
            _ls = _line.strip()
            if _ls.startswith("#"):
                continue          # 注释不算
            for _t in ("创作性解答", "不可证伪", "范式"):
                if _t in _line and 'text "' in _line:
                    _bad_terms.append(_t)
        _T("A3 玩家面无开发术语", len(_bad_terms) == 0, "| left=%r" % (_bad_terms,))

        # ---------- A4 无数量显示 ----------
        _bad_cnt = []
        for _line in _src.split("\n"):
            _ls = _line.strip()
            if _ls.startswith("#"):
                continue
            if 'text "' not in _line:
                continue
            for _t in ("共 ", "已读", "还差", "N 条", "种说法（"):
                if _t in _line:
                    _bad_cnt.append(_t)
        _T("A4 无数量/进度显示", len(_bad_cnt) == 0, "| left=%r" % (_bad_cnt,))

        # ---------- A6 持有 R16 → X6 出现 ----------
        store.collected = ["R16"]
        try:
            store.clue_meta.setdefault("R16", {"title": "最大受益者", "text": "x", "category": "R"})
        except Exception:
            pass
        _c6 = [sid for sid, _ in apx_cards()]
        _T("A6 持有 R16 → X6 出现（6 张）",
           ("AP-X6" in _c6 and len(_c6) == 6), "| got=%r" % (_c6,))

        # ---------- A8 玩家面术语闸门（⛔ 标题里不得有开发术语） ----------
        # 只查 X 族（本屏会显示的卡）；本作设定内词（元层/支点）不在禁列。
        _DEV = ("创作性解答", "不可证伪", "确定解", "开放解", "伪解答",
                "叠加解", "卡池", "元层", "范式", "待裁定", "孤儿", "最弱")
        _badt = []
        for _sid, _cd in apx_cards():
            _tt = str(_cd.get("title", ""))
            for _k in _DEV:
                if _k in _tt:
                    _badt.append((_sid, _k, _tt[:40]))
        _T("A8 X 族标题无开发术语", len(_badt) == 0, "| hit=%r" % (_badt,))

        # ---------- A7 分档：两组齐全且不重叠 ----------
        store.collected = ["U53", "U79", "H26", "H32", "U14", "R16"]
        _gf, _gp = apx_cards_grouped()
        _fid = [x[0] for x in _gf]
        _pid = [x[0] for x in _gp]
        _T("A7a 完整读法＝X1/X4/X6",
           (_fid == ["AP-X1", "AP-X4", "AP-X6"]), "| got=%r" % (_fid,))
        _T("A7b 局部补丁＝X2/X3/X5",
           (_pid == ["AP-X2", "AP-X3", "AP-X5"]), "| got=%r" % (_pid,))
        _T("A7c 两组不重叠且合起来是全部 6 张",
           (len(set(_fid) & set(_pid)) == 0 and len(_fid) + len(_pid) == 6), "")

        # ---------- 复原 ----------
        store.collected = _sv_collected

    # ---------- A5 真机渲染 + 截图（timer 模式）----------
    # 🔴 项目既有范式（_bird_probe_shot.rpy:10 原话）：
    #    「被截图的屏是 modal ⇒ ⛔ 不能 show + pause（会挂死）；用**包装屏 + timer 自截图**」
    #    我先前两次全黑/挂死都踩在这上面。
    $ store.collected = ["U53", "U79", "H26", "H32", "U14", "R16"]
    $ store._apx_shot_ok = False
    call screen _apx_wrap_shot

    python:
        if getattr(store, "_apx_shot_ok", False):
            _p += 1
        else:
            _f += 1
        _apx_summary = "PASS %d / FAIL %d" % (_p, _f)
        _ap_log("=== APX PROBE END：%s ===" % _apx_summary)

    # ⚠️ 不 show 结果屏 + 不 pause（无人值守下 pause 不推进，会让探针挂死 124）
    $ renpy.quit()
    return
