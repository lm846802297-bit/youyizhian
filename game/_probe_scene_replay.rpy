# -*- coding: utf-8 -*-
# ============================================================================
# _probe_scene_replay.rpy —— 场景重看三重编码 #3 真机探针（一次性）
# ----------------------------------------------------------------------------
# 验证对象：data/scene_index.rpy（SCENE_INDEX d6_hisae_room 条目）＋
#   systems/z_scene_replay_labels.rpy（scene_replay_d6_hisae_room label）。
# ⛔ 探针 init python ⛔ 不 import renpy（判据 35zaa：init 阶段 renpy 模块
#   运行时注入未完成，重新绑定会 AttributeError）。
# ⛔ 不用 --warp（判据 35zab：当前工程普遍失败）——splashscreen 门控范式。
# ⛔ 不 jump 推进主线；回放 label 以 return 收束回探针上下文。
#
# 门控：_probe_scene_replay_armed（_voice_probe.rpy splashscreen 注入，
#   由 _probe_scene_replay.flag 武装）——无 flag 时零副作用。
#
# 验证项：
#   A. scene_index_cast_names 映射（yugao→夕颜 / yamabe→山部 / hisae→日纱）
#   B. scene_index_match 命中：d2 (2, portrait_hall, yugao) → d2_portraits
#      d3 (3, corridor, yamabe) / (3, corridor, hisae) → d3_amine_case
#   C. 未命中静默：day 对 place 错（2, hall, yugao）→ None；
#      place 对 cast 不在场（2, portrait_hall, hisae）→ None
#   D. 回放 label 启动且 return 收束：renpy.call_in_new_context(d2/d3)
#   E. SCENE_INDEX 条目字段完整（day/place/cast/replay/unlock_by/hint）
# ============================================================================
init offset = -1

init python:
    # 门控：flag 为主（Windows launcher 子进程 env 不可靠），env 为辅。
    import os as _os_probe
    _PROBE_SCENE_REPLAY_ROOT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）"
    _PROBE_SCENE_REPLAY_TOOLS = _os_probe.path.join(_PROBE_SCENE_REPLAY_ROOT, "tools")
    _PROBE_SCENE_REPLAY_FLAG = _os_probe.path.join(_PROBE_SCENE_REPLAY_TOOLS, "_probe_scene_replay.flag")
    _probe_scene_replay_flag_hit = _os_probe.path.exists(_PROBE_SCENE_REPLAY_FLAG)
    _probe_scene_replay_env_hit = bool(_os_probe.environ.get("YYZA_SCENE_REPLAY_PROBE"))
    _probe_scene_replay_armed = _probe_scene_replay_flag_hit or _probe_scene_replay_env_hit

label _probe_scene_replay_label:

    python:
        import os as _os
        import traceback as _tb

        _log_path = _os.path.join(_PROBE_SCENE_REPLAY_TOOLS, "_probe_scene_replay_result.txt")
        _lines = []

        def _plog(msg):
            _lines.append(str(msg))
            try:
                with open(_log_path, "a", encoding="utf-8") as _f:
                    _f.write(str(msg) + "\n")
            except Exception:
                pass

        try:
            # 清空旧结果
            try:
                with open(_log_path, "w", encoding="utf-8") as _f:
                    _f.write("")
            except Exception:
                pass

            _plog("=== scene_replay probe (d2/d3) @ " + __import__("time").strftime("%Y-%m-%d %H:%M:%S") + " ===")

            # ── 前置：确认 SCENE_INDEX 结构 ──
            _index = SCENE_INDEX
            _plog("SCENE_INDEX entries = %d" % len(_index))
            _plog("  keys = %s" % sorted(_index.keys()))

            # ── E. 条目字段完整 ──
            for _eid in ("d1_hall", "d7_lecture", "d2_portraits", "d3_amine_case", "d6_hisae_room", "d4_morning", "d5_arrive"):
                _e = _index.get(_eid)
                if _e is None:
                    _plog("E[FAIL] %s 不存在" % _eid)
                    continue
                _need = ("day", "place", "cast", "cast_display", "replay", "unlock_by", "hint")
                _miss = [k for k in _need if k not in _e]
                if _miss:
                    _plog("E[FAIL] %s 缺字段 %s" % (_eid, _miss))
                else:
                    _plog("E[PASS] %s day=%s place=%s cast=%s display=%s replay=%s unlock=%s" % (
                        _eid, _e["day"], _e["place"], _e["cast"], _e["cast_display"],
                        _e["replay"], _e["unlock_by"]))

            # ── A. cast_names 映射 ──
            _nm = scene_index_cast_names(["yugao"])
            _plog("A[yugao] %s %s" % ("PASS" if _nm == ["夕颜"] else "FAIL", _nm))
            _nm = scene_index_cast_names(["yamabe"])
            _plog("A[yamabe] %s %s" % ("PASS" if _nm == ["山部"] else "FAIL", _nm))
            _nm = scene_index_cast_names(["hisae"])
            _plog("A[hisae] %s %s" % ("PASS" if _nm == ["日纱"] else "FAIL", _nm))
            _nm = scene_index_cast_names(["tsujimura"])
            _plog("A[tsujimura] %s %s" % ("PASS" if _nm == ["辻村"] else "FAIL", _nm))

            # ── B. match 命中（需先持有 unlock_by 线索）──
            # d2_portraits unlock_by=[H58]；d3_amine_case unlock_by=[H08]；d6_hisae_room unlock_by=[H12]
            _h58 = has("H58")
            _h08 = has("H08")
            _h12 = has("H12")
            _plog("B[pre] has(H58)=%s has(H08)=%s has(H12)=%s" % (_h58, _h08, _h12))

            # B[pre-unlock] 未持有时 match 应返回 None（unlock_by 门控·静默纪律）
            _m_pre = scene_index_match(2, "portrait_hall", "yugao")
            _plog("B[pre-unlock] (2,portrait_hall,yugao) 未持线索 -> %s (期望 None)" % (
                "PASS" if _m_pre is None else "FAIL(返回 %r)" % _m_pre))

            # 模拟持有：直接注入线索（has() 读 store.collected——用 append 写入）
            try:
                _collected = getattr(store, "collected", None)
                if _collected is not None:
                    for _cid in ("H58", "H08", "H12", "H26", "H09"):
                        if _cid not in _collected:
                            _collected.append(_cid)
            except Exception as _e:
                _plog("B[warn] 注入线索失败: %r" % _e)

            _m1 = scene_index_match(2, "portrait_hall", "yugao")
            _plog("B[d2] (2,portrait_hall,yugao) -> %s %s" % (
                "PASS" if (_m1 is not None and _m1.get("replay") == "scene_replay_d2_portraits") else "FAIL",
                None if _m1 is None else _m1.get("replay")))

            _m2 = scene_index_match(3, "corridor", "yamabe")
            _plog("B[d3-yamabe] (3,corridor,yamabe) -> %s %s" % (
                "PASS" if (_m2 is not None and _m2.get("replay") == "scene_replay_d3_amine_case") else "FAIL",
                None if _m2 is None else _m2.get("replay")))

            _m3 = scene_index_match(3, "corridor", "hisae")
            _plog("B[d3-hisae] (3,corridor,hisae) -> %s %s" % (
                "PASS" if (_m3 is not None and _m3.get("replay") == "scene_replay_d3_amine_case") else "FAIL",
                None if _m3 is None else _m3.get("replay")))

            # d6_hisae_room unlock_by=[H12]；现场（日纱自室）在场者=辻村（单选命中）
            _m4 = scene_index_match(6, "hisae_room", "tsujimura")
            _plog("B[d6] (6,hisae_room,tsujimura) -> %s %s" % (
                "PASS" if (_m4 is not None and _m4.get("replay") == "scene_replay_d6_hisae_room") else "FAIL",
                None if _m4 is None else _m4.get("replay")))

            # d4_morning unlock_by=[H26]；门厅（hall）在场者=木更津（单选命中）
            _m5 = scene_index_match(4, "hall", "kisarazu")
            _plog("B[d4] (4,hall,kisarazu) -> %s %s" % (
                "PASS" if (_m5 is not None and _m5.get("replay") == "scene_replay_d4_morning") else "FAIL",
                None if _m5 is None else _m5.get("replay")))

            # d5_arrive unlock_by=[H09]；门厅（hall）在场者=麦卡托/香月（单选命中）
            _m6 = scene_index_match(5, "hall", "makkato")
            _plog("B[d5-makkato] (5,hall,makkato) -> %s %s" % (
                "PASS" if (_m6 is not None and _m6.get("replay") == "scene_replay_d5_arrive") else "FAIL",
                None if _m6 is None else _m6.get("replay")))
            _m7 = scene_index_match(5, "hall", "kozuki")
            _plog("B[d5-kozuki] (5,hall,kozuki) -> %s %s" % (
                "PASS" if (_m7 is not None and _m7.get("replay") == "scene_replay_d5_arrive") else "FAIL",
                None if _m7 is None else _m7.get("replay")))

            # ── C. 未命中静默 ──
            _n1 = scene_index_match(2, "hall", "yugao")      # day 对、place 错
            _plog("C[place错] (2,hall,yugao) -> %s (期望 None)" % (
                "PASS" if _n1 is None else "FAIL(返回 %r)" % _n1))
            _n2 = scene_index_match(2, "portrait_hall", "hisae")  # place 对、cast 不在场
            _plog("C[cast不在场] (2,portrait_hall,hisae) -> %s (期望 None)" % (
                "PASS" if _n2 is None else "FAIL(返回 %r)" % _n2))
            _n3 = scene_index_match(6, "hall", "tsujimura")  # d6 day 对、place 错
            _plog("C[d6-place错] (6,hall,tsujimura) -> %s (期望 None)" % (
                "PASS" if _n3 is None else "FAIL(返回 %r)" % _n3))
            _n4 = scene_index_match(6, "hisae_room", "makkato")  # d6 place 对、cast 不在场
            _plog("C[d6-cast不在场] (6,hisae_room,makkato) -> %s (期望 None)" % (
                "PASS" if _n4 is None else "FAIL(返回 %r)" % _n4))

            # ── D. 回放 label 启动且 return 收束 ──
            try:
                renpy.call_in_new_context("scene_replay_d2_portraits")
                _plog("D[d2回放] call_in_new_context(scene_replay_d2_portraits) 正常返回 = PASS")
            except Exception as _e:
                _plog("D[d2回放] FAIL: %r" % _e)
                _plog(_tb.format_exc())
            try:
                renpy.call_in_new_context("scene_replay_d3_amine_case")
                _plog("D[d3回放] call_in_new_context(scene_replay_d3_amine_case) 正常返回 = PASS")
            except Exception as _e:
                _plog("D[d3回放] FAIL: %r" % _e)
                _plog(_tb.format_exc())
            try:
                renpy.call_in_new_context("scene_replay_d6_hisae_room")
                _plog("D[d6回放] call_in_new_context(scene_replay_d6_hisae_room) 正常返回 = PASS")
            except Exception as _e:
                _plog("D[d6回放] FAIL: %r" % _e)
                _plog(_tb.format_exc())
            try:
                renpy.call_in_new_context("scene_replay_d4_morning")
                _plog("D[d4回放] call_in_new_context(scene_replay_d4_morning) 正常返回 = PASS")
            except Exception as _e:
                _plog("D[d4回放] FAIL: %r" % _e)
                _plog(_tb.format_exc())
            try:
                renpy.call_in_new_context("scene_replay_d5_arrive")
                _plog("D[d5回放] call_in_new_context(scene_replay_d5_arrive) 正常返回 = PASS")
            except Exception as _e:
                _plog("D[d5回放] FAIL: %r" % _e)
                _plog(_tb.format_exc())

            _plog("=== probe done ===")

        except Exception as _e:
            _plog("EXC: %r" % _e)
            _plog(_tb.format_exc())

        renpy.quit()

    return
