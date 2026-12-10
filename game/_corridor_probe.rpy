# -*- coding: utf-8 -*-
# ============================================================================
# _corridor_probe.rpy —— 崩坏空间（P2-5 · 借鉴机制总报告 §7.9 · L6）回归探针
# ----------------------------------------------------------------------------
# 2026-10-16 重建（原探针在 10-07~10-15 间佚失，无删除记录）。
#   原五块断言 ＋ 按 10-15 代码态新增四块（视频资产／vfx 函数／menu 三项／menu 零副作用）。
#   规格见 docs/02_系统设计/P2-5_崩坏空间_设计规格_20261003.md §九。
#
# 🔴 三条铁律（写探针前必读，都是实测踩过的）：
#   1. init python 块内**裸名赋值不落 store**（探针读到 default/空值）→ 一律写 store.X = ...
#   2. 屏不是 store 属性，hasattr(store, "X") 恒 False → 注册表＝renpy.display.screen.screens.keys()
#   3. 8.5.3 已删 renpy.exit()；退出用 renpy.quit(status=0/1)（⛔ 不是 quit(1)，1 绑 relaunch）
#   4. ⛔ 不许给 CORRIDOR_PLATE_SPECS 配同名 default：defaults 跑在 init python 之后会覆盖回 []
# ============================================================================

init python:
    import io as _cbk_io
    import os as _cbk_os

    store._CBK_LOG = "C:/Users/84680/Desktop/有翼之暗开发项目（副本）/tools/_corridor_probe.log"

    def _cbk_trim_log(path, keep=25000):
        """字节级裁尾，失败静默（OC-2 预算治理 · 判据 35lm）。"""
        try:
            if _cbk_os.path.getsize(path) <= keep:
                return
            with _cbk_io.open(path, "rb") as _f:
                _data = _f.read()
            with _cbk_io.open(path, "wb") as _f:
                _f.write(_data[-keep:])
        except OSError:
            pass

    _CBK_LOG_CAP = 40000  # 字节；OC-2 预算 50,000 B，留 10K 余量

    def _cbk_log(_s):
        try:
            try:
                if _cbk_os.path.getsize(store._CBK_LOG) > _CBK_LOG_CAP:
                    _cbk_trim_log(store._CBK_LOG)
            except OSError:
                pass
            with _cbk_io.open(store._CBK_LOG, "a", encoding="utf-8", newline="") as _f:
                _f.write(_s + "\n")
        except Exception as _e:
            renpy.log("probe log fail: %r" % _e)

    # 🔴🔴 2026-10-28 修（**严重**）：原代码**无条件**把 `namemap["start"]` 改成探针 label。
    #   危害：任何人设了 `RENPY_SKIP_MAIN_MENU=1`（或在会跳过主菜单的环境里跑），
    #   游戏会**直接跳进探针、跑完 renpy.quit()** ⇒ 玩家根本进不去游戏。
    #   且它没有任何 armed 门控，属「无门控 + 无条件篡改 start」双重风险。
    #   ⇒ 改为：① 门控（env `YYZA_CORRIDOR_PROBE`）② ⛔ 不再动 namemap，改挂 splashscreen
    #     （与 `_search_probe`／其余 12 个探针同款；该模式在 `_voice_probe.rpy` 文件头有判据 35mx 依据）。
    store._cbk_enabled = bool(_cbk_os.environ.get("YYZA_CORRIDOR_PROBE"))
    if store._cbk_enabled:
        _cbk_log("[probe] armed via YYZA_CORRIDOR_PROBE（挂 splashscreen）")


label _cbk_probe_label:

    $ _cbk_fail = 0

    # ---- 块 1：门牌规格（10 条 / id 全在 QUINN_WORKS / layer 一致）----
    $ _cbk_specs = store.CORRIDOR_PLATE_SPECS
    $ _cbk_log("[probe] spec count = {0} (expect 10)".format(len(_cbk_specs)))
    $ _cbk_fail += 0 if len(_cbk_specs) == 10 else 1

    $ _cbk_ids = set(w["id"] for w in QUINN_WORKS)
    $ _cbk_by_id = dict((w["id"], w) for w in QUINN_WORKS)
    $ _cbk_bad_id = [s["id"] for s in _cbk_specs if s["id"] not in _cbk_ids]
    $ _cbk_log("[probe] unknown ids = {0}".format(_cbk_bad_id))
    $ _cbk_fail += 1 if _cbk_bad_id else 0

    $ _cbk_bad_layer = [s["id"] for s in _cbk_specs if s["layer"] != _cbk_by_id[s["id"]]["reveal_layer"]]
    $ _cbk_log("[probe] layer mismatch = {0}".format(_cbk_bad_layer))
    $ _cbk_fail += 1 if _cbk_bad_layer else 0

    # ---- 块 2：乱序成立（≠ QUINN_WORKS 数组序）----
    $ _cbk_seq = [s["id"] for s in _cbk_specs]
    $ _cbk_src = [w["id"] for w in QUINN_WORKS]
    $ _cbk_same = (_cbk_seq == _cbk_src)
    $ _cbk_log("[probe] order == QUINN_WORKS order ? {0} (expect False)".format(_cbk_same))
    $ _cbk_fail += 1 if _cbk_same else 0

    # ---- 块 3：坐标齐全且落在 1280×720 可视区 ----
    $ _cbk_bad_pos = [s["id"] for s in _cbk_specs if not (0 <= s["x"] <= 1280 and 0 <= s["y"] <= 720)]
    $ _cbk_log("[probe] bad positions = {0}".format(_cbk_bad_pos))
    $ _cbk_fail += 1 if _cbk_bad_pos else 0

    # ---- 块 4：屏已注册 ＋ 门牌文本无顺序暗示 ----
    #   🔴 屏不是 store 属性（hasattr 恒 False）→ 走 renpy.display.screen.screens
    $ _cbk_screen = False
    python:
        import renpy.display.screen as _cbk_scrmod
        _cbk_names = set()
        for _k in _cbk_scrmod.screens.keys():
            _cbk_names.add(_k[0] if isinstance(_k, tuple) else _k)
        _cbk_screen = ("break_corridor_plates" in _cbk_names)
        _cbk_log("[probe] screen names n={0}  registered={1}".format(len(_cbk_names), _cbk_screen))
    $ _cbk_fail += 0 if _cbk_screen else 1

    $ _cbk_ordered = [s["id"] for s in _cbk_specs if any(t in s["text"] for t in ("第", "之三", "之七"))]
    $ _cbk_log("[probe] ordered-mark texts = {0} (expect [])".format(_cbk_ordered))
    $ _cbk_fail += 1 if _cbk_ordered else 0

    # ---- 块 5：手帐空白展示态 ----
    $ _cbk_bk = getattr(store, "_bk_blank", None)
    $ _cbk_log("[probe] _bk_blank default = {0!r} (expect False)".format(_cbk_bk))
    $ _cbk_fail += 0 if _cbk_bk is False else 1

    $ _cbk_nb_src = ""
    python:
        import os as _cbk_os2
        _cbk_nb_p = _cbk_os2.path.join(config.gamedir, "systems", "notebook_3d.rpy")
        with _cbk_io.open(_cbk_nb_p, encoding="utf-8", newline="") as _f:
            _cbk_nb_src = _f.read()
    $ _cbk_nb_ok = ("_bk_blank" in _cbk_nb_src)
    $ _cbk_log("[probe] notebook_3d _bk_blank wired = {0}".format(_cbk_nb_ok))
    $ _cbk_fail += 0 if _cbk_nb_ok else 1

    # ---- 块 6：崩坏段接线 ＋ 零 hidden_clue_ids / 零 add_clue ----
    $ _cbk_root = config.basedir
    $ _cbk_mr = ""
    python:
        _cbk_mr_p = _cbk_os.path.join(config.gamedir, "script", "manor.rpy")
        with _cbk_io.open(_cbk_mr_p, encoding="utf-8", newline="") as _f:
            _cbk_mr = _f.read()
    $ _cbk_lines = _cbk_mr.replace("\r\n", "\n").split("\n")
    $ _cbk_i = _cbk_lines.index("label ch3_break_corridor:")
    $ _cbk_j = next(k for k, l in enumerate(_cbk_lines) if "jump ch3_receipt_e6" in l)
    $ _cbk_seg = "\n".join(_cbk_lines[_cbk_i:_cbk_j + 1])
    $ _cbk_has_jump = ("jump ch3_break_corridor" in _cbk_mr)
    $ _cbk_has_label = ("label ch3_break_corridor:" in _cbk_mr)
    $ _cbk_has_out = ("jump ch3_receipt_e6" in _cbk_seg)
    $ _cbk_log("[probe] manor jump={0} label={1} exit_label={2}".format(_cbk_has_jump, _cbk_has_label, _cbk_has_out))
    $ _cbk_fail += 0 if (_cbk_has_jump and _cbk_has_label and _cbk_has_out) else 1

    # 🔴 数据铁律：整段（含 menu）不得写 hidden_clue_ids / 不得 add_clue
    $ _cbk_writes = [w for w in ("hidden_clue_ids", "add_clue") if w in _cbk_seg]
    $ _cbk_log("[probe] forbidden writes in break段 = {0} (expect [])".format(_cbk_writes))
    $ _cbk_fail += 1 if _cbk_writes else 0

    # 台词逐字在位：前 4 句＝10-03 定稿主线；后 3 句＝v5.5 menu 回应（10-09）
    $ _cbk_lines_txt = [l.strip().strip('"') for l in _cbk_lines[_cbk_i:_cbk_j + 1]
                        if l.strip().startswith('"') and not l.strip().endswith(":")]
    $ _cbk_expect_main = ["（走廊在动。）", "（走了很久。两边都是门。）",
                          "（门后面还是走廊。）", "（我数过。数不清。）"]
    $ _cbk_expect_menu = ["（门没有把手。门板上画着木纹——连门，都是画上去的。）",
                          "（门牌上的字，读着读着就忘了开头。再读一遍，又忘了结尾。）",
                          "（走廊没让我碰任何东西。）"]
    python:
        _cbk_ok_main = (_cbk_lines_txt[:4] == _cbk_expect_main)
        _cbk_ok_menu = (_cbk_lines_txt[4:] == _cbk_expect_menu)
        _cbk_log("[probe] main 4 lines verbatim = {0}  menu 3 lines verbatim = {1}".format(_cbk_ok_main, _cbk_ok_menu))
    $ _cbk_log("[probe] dialogue lines in break段 = {0} (expect 7 = 4 主线 + 3 menu)".format(len(_cbk_lines_txt)))
    $ _cbk_fail += 0 if (_cbk_ok_main and _cbk_ok_menu and len(_cbk_lines_txt) == 7) else 1

    # ---- 块 7：menu 三项（v5.5 互动）在位 ----
    $ _cbk_menu = [o for o in ("（试着推开一扇门）", "（凑近看一块门牌）", "（不碰）") if o in _cbk_seg]
    $ _cbk_log("[probe] v5.5 menu options = {0}/3".format(len(_cbk_menu)))
    $ _cbk_fail += 0 if len(_cbk_menu) == 3 else 1

    # menu 内不得出现 persistent. 写入 / renpy.set_persistent / 存档破坏性调用
    $ _cbk_mi = _cbk_seg.find("menu:")
    $ _cbk_mseg = _cbk_seg[_cbk_mi:] if _cbk_mi >= 0 else ""
    $ _cbk_mbad = [w for w in ("persistent.", "set_persistent", "renpy.retain", "unlink") if w in _cbk_mseg]
    $ _cbk_log("[probe] menu-side side-effects = {0} (expect [])".format(_cbk_mbad))
    $ _cbk_fail += 1 if _cbk_mbad else 0

    # ---- 块 8：视频资产 ＋ vfx 函数（10-07 演进）----
    $ _cbk_movies = []
    python:
        for _m in ("movie/manor_corridor_1.webm", "movie/manor_corridor_2.webm", "movie/manor_corridor_3.webm"):
            _cbk_movies.append(_cbk_os.path.exists(_cbk_os.path.join(config.gamedir, _m)))
    $ _cbk_log("[probe] corridor movies exist = {0} (expect [True, True, True])".format(_cbk_movies))
    $ _cbk_fail += 0 if all(_cbk_movies) and len(_cbk_movies) == 3 else 1

    $ _cbk_vfx = [n for n in ("vfx_fog_on", "vfx_fog_off", "vfx_distortion_heavy", "vfx_distortion_stop")
                  if hasattr(store, n)]
    $ _cbk_log("[probe] vfx funcs in store = {0}/4".format(len(_cbk_vfx)))
    $ _cbk_fail += 0 if len(_cbk_vfx) == 4 else 1

    # ---- 汇总 ----
    if _cbk_fail == 0:
        $ _cbk_log("PROBE ALL PASS")
        $ _cbk_rc = 0
    else:
        $ _cbk_log("PROBE FAIL: {0} assertion(s) failed".format(_cbk_fail))
        $ _cbk_rc = 1

    $ renpy.quit(status=_cbk_rc)
