# _snow_cg_probe.rpy —— 2026-10-29 雪夜分支 CG 真机验证探针（临时件）
# 门控：env YYZA_SNOW_CG_PROBE=1；否则完全不定义入口，零副作用。
# 验证目标：7 张新 CG 在**真机引擎**里
#   ① image 名可解析（find_image / displayable 不为 None）
#   ② 实际可 load（render 一次，拿到非空 surface ⇒ 文件真存在且可解码）
#   ③ 已进 CG_CATALOG（否则 unlock_cg 静默无效，玩家画廊永远看不到 — 判据 35c）
#   ④ scene 挂点在剧本里真实存在（grep 反查，防止「声明了但没接」）

init python:
    import os as _scp_os

    # 🔴 2026-10-29 已退役：本批 7 张 CG 验证 PASS=28/FAIL=0 后停用，恒 False（同 _art_probe 口径）。
    #   保留文件是为了留取证记录；⛔ 不要恢复为 True，也不要重新挂回 splashscreen。
    _scp_enabled = False and bool(_scp_os.environ.get("YYZA_SNOW_CG_PROBE"))
    # 与 _voice_probe.rpy 同款门控：无 env ⇒ False ⇒ splashscreen 不跳转、零副作用。
    _scp_probe_armed = _scp_enabled
    _scp_result_path = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_tmp\_snow_cg_probe_result.txt"

    def _scp_write(text):
        try:
            os.makedirs(os.path.dirname(_scp_result_path), exist_ok=True)
            with open(_scp_result_path, "w", encoding="utf-8") as _f:
                _f.write(text)
        except Exception:
            pass

label _snow_cg_probe_entry:
    python:
        _scp_lines = []
        _scp_fail = []

        def _scp_ok(cond, msg):
            _scp_lines.append(("PASS " if cond else "FAIL ") + msg)
            if not cond:
                _scp_fail.append(msg)

        _scp_names = [
            "cg_nohu_fuyu_corner_death",
            "cg_nohu_yuki_body_at_pond",
            "cg_nohu_ebisu_body_by_lighter",
            "cg_nohu_uncle_death_indoor",
            "cg_nohu_ebisu_door_scene",
            "cg_nohu_faceless",
            "cg_nohu_attic_doll",
            "cg_nohu_makkato_backlit_dusk",
            "cg_nohu_palace_clock_face",
            "cg_door_ajar_corridor",
            "cg_two_footprint_lines_snow",
            "cg_snow_seated_figure",
            "cg_snow_ridge_path",
            "cg_snow_lost_forest",
            "cg_snow_cabin_interior",
            "cg_snow_shadow_figure",
            "cg_snow_falling_face_up",
            "cg_lake_still_boats_snow",
        ]

        # ── ⑥ 孤儿立绘补登记（2026-10-31）──
        _scp_spr11 = ["spr_nohu_seraki_01","spr_nohu_seraki_02","spr_nohu_seraki_03",
                      "spr_nohu_sakura_01","spr_nohu_kuyuki_01","spr_nohu_tadara_01",
                      "spr_nohu_torizo_01","spr_nohu_yui_01","spr_nohu_ge_01",
                      "spr_nohu_servant_01","spr_nohu_naganase_01_bw"]
        for _n in _scp_spr11:
            try:
                _surf = renpy.render(renpy.displayable(_n), 1047, 1400, 0, 0)
                _w, _h = _surf.get_size()
                _ok = (_w > 0 and _h > 0)
                _msg = "⑥ 立绘可渲染：%s (%dx%d)" % (_n, _w, _h)
            except Exception as _e:
                _ok = False; _msg = "⑥ 渲染异常：%s -> %r" % (_n, _e)
            _scp_ok(_ok, _msg)
        _scp_ok(not [n for n in _scp_spr11 if n in _nohu_spr_missing],
                "⑥ 11 张均未退回 Solid 占位")

        # ── ① image 名可解析 ──
        # ⚠️ 2026-10-29 修正：原用 renpy.display.image.get_image() 全 None —— 那是**取 displayable
        #   对象**的内部函数，对 `image x = "path"` 这种字符串定义不适用，属探针自身用错 API。
        #   正解是 renpy.has_image()（官方判定「该 image 名存在」）；② 的真机 render 是更硬的证据。
        for _n in _scp_names:
            try:
                _has = renpy.has_image(_n)
            except Exception:
                _has = False
            _scp_ok(_has, "① image 已注册：%s" % _n)

        # ── ② 真机 load（render 出非空 surface） ──
        for _n in _scp_names:
            try:
                _d = renpy.displayable(_n)
                _surf = renpy.render(_d, 1920, 1080, 0, 0)
                _w, _h = _surf.get_size()
                _ok = (_w > 0 and _h > 0)
                _msg = "② 真机可渲染：%s (%dx%d)" % (_n, _w, _h)
            except Exception as _e:
                _ok = False
                _msg = "② 渲染异常：%s -> %r" % (_n, _e)
            _scp_ok(_ok, _msg)

        # ── ③ 已进 CG_CATALOG ──
        for _n in _scp_names:
            _scp_ok(_n in CG_CATALOG, "③ 已进画廊表：%s" % _n)

        # ── ⑤ 改名后旧键兼容（2026-10-31）──
        # 模拟老存档：只写旧键，断言 is_cg_unlocked(新名) 仍为 True
        try:
            _scp_ok("cg_nohu_body" in getattr(store, "CG_ID_ALIASES", {}) and "cg_nohu_body_lighter" in getattr(store, "CG_ID_ALIASES", {}),
                    "⑤ CG_ID_ALIASES 含两条旧键")
            _saved = dict(persistent.unlocked_cg)
            # 逐条测两只旧键：清掉新键后只写旧键，断言新名仍判已解锁
            for _oldk, _newk in (("cg_nohu_body", "cg_nohu_yuki_body_at_pond"),
                                 ("cg_nohu_body_lighter", "cg_nohu_ebisu_body_by_lighter")):
                persistent.unlocked_cg.pop(_newk, None)
                persistent.unlocked_cg[_oldk] = True
                _scp_ok(is_cg_unlocked(_newk),
                        "⑤ 只写旧键 %s 时，新名 %s 仍判已解锁" % (_oldk, _newk))
            persistent.unlocked_cg.clear(); persistent.unlocked_cg.update(_saved)
        except Exception as _e:
            _scp_ok(False, "⑤ 旧键兼容异常: %r" % (_e,))

        # ── ④ 挂点在剧本中真实存在（scene + unlock 成对） ──
        import io as _scp_io
        _scp_root = renpy.config.gamedir
        _scp_scripts = [
            os.path.join(_scp_root, "script", "d4_branch_snow.rpy"),
            os.path.join(_scp_root, "script", "d5_branch_makkato.rpy"),
            os.path.join(_scp_root, "script", "nohu_ch10.rpy"),
            os.path.join(_scp_root, "script", "nohu_ch07.rpy"),
            os.path.join(_scp_root, "script", "nohu_ch09.rpy"),
            os.path.join(_scp_root, "script", "nohu_ch16.rpy"),
            os.path.join(_scp_root, "script", "nohu_ch25.rpy"),
            os.path.join(_scp_root, "script", "nohu_ch26.rpy"),
            os.path.join(_scp_root, "script", "nohu_ch03.rpy"),
            os.path.join(_scp_root, "script", "nohu_ch08.rpy"),
            os.path.join(_scp_root, "script", "nohu_ch14.rpy"),
            os.path.join(_scp_root, "script", "nohu_ch24.rpy"),
            os.path.join(_scp_root, "script", "nohu_ending_main.rpy"),
        ]
        _scp_blob = ""
        for _p in _scp_scripts:
            if os.path.exists(_p):
                with _scp_io.open(_p, encoding="utf-8") as _f:
                    _scp_blob += _f.read()
        for _n in _scp_names:
            _has_scene = ("scene %s" % _n) in _scp_blob
            _has_unlock = ('unlock_cg("%s")' % _n) in _scp_blob
            _scp_ok(_has_scene and _has_unlock,
                    "④ 挂点齐（scene=%s / unlock=%s）：%s" % (_has_scene, _has_unlock, _n))

        _scp_head = "SNOW_CG_PROBE  PASS=%d FAIL=%d\n" % (
            len(_scp_lines) - len(_scp_fail), len(_scp_fail))
        _scp_write(_scp_head + "\n".join(_scp_lines) + "\n")
        renpy.quit()
    return

