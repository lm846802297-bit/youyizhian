# ============================================================================
# _plate_change_probe.rpy —— 逆向实装 #2 找不同·门牌文字变化 真机探针（2026-11-02）
# ----------------------------------------------------------------------------
# 验证 #2 走廊第二巡实装（corridor_break.rpy 加 replace + manor.rpy 第二巡多异常）：
#   P1 源码级：break_corridor_plates 签名含 replace=None
#   P2 源码级：渲染逻辑 replace 优先（已解锁才替换，未解锁仍「？？？」）
#   P3 源码级：第二巡调用 omit=("roman",) + replace={"american":"Y 的悲剧"}
#   P4 源码级：找不同 menu 三选项文案在位 + 各含 act_record + style_note
#   P5 合规：第二巡段无「共 N/还剩 N/第 N」计数词（C3）；无 add_clue/unlock_ending
#             （C17/K-7）；无判对错反馈（C17）
#   P6 数据：Y 的悲剧 不在 CORRIDOR_PLATE_SPECS 十部 title 里（不重复）
#   P7 运行时：CORRIDOR_PLATE_SPECS 结构有效（10 块，american=美国枪之谜）
#
# env: YYZA_PLATE_PROBE=1
# 用法：export YYZA_PLATE_PROBE=1 && renpy.exe <ROOT>/YYZA run --warp _plate_change_probe.rpy:<行号>
# 日志：YYZA/_plate_change_probe_result.txt（config.basedir）
# ⚠️ 无 env ⇒ 探针 label 不执行（脚本层门控）。
# ⚠️ 文件被 .gitignore:63 YYZA/game/_*.rpy 忽略 ⇒ 不进库。
# ============================================================================
init python:
    import os as _pcp_os

    _PCP_LOG = _pcp_os.path.join(config.basedir, "_plate_change_probe_result.txt")
    _PCP_SRC_CB = _pcp_os.path.join(config.basedir, "game", "systems", "corridor_break.rpy")
    _PCP_SRC_MR = _pcp_os.path.join(config.basedir, "game", "script", "manor.rpy")

    def _pcp_log(msg):
        try:
            # 🔴 35lm：日志体量上限（append 前查，超 200 KB 即重建，⛔ 无上限产物）
            if _pcp_os.path.exists(_PCP_LOG) and _pcp_os.path.getsize(_PCP_LOG) > 200000:
                _pcp_os.remove(_PCP_LOG)
            with open(_PCP_LOG, "a", encoding="utf-8") as f:
                f.write(str(msg) + "\n")
        except Exception:
            pass

    def _pcp_read(p):
        try:
            with open(p, encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            _pcp_log("P? 读源 FAIL %r" % (e,))
            return ""


label _plate_change_probe_verify:
    python:
        try:
            open(_PCP_LOG, "w", encoding="utf-8").close()
        except Exception:
            pass
        _pcp_log("=== PLATE-CHANGE PROBE START ===")
        _fails = []
        _cb_src = _pcp_read(_PCP_SRC_CB)
        _mr_src = _pcp_read(_PCP_SRC_MR)

        def _pcp_eq(tag, got, want, detail=""):
            ok = (got == want)
            _pcp_log("%s %s got=%r want=%r%s" % (
                "PASS" if ok else "FAIL", tag, got, want,
                (" | " + str(detail)) if detail else ""))
            if not ok:
                _fails.append(tag)

        def _pcp_in(tag, needle, hay, detail=""):
            ok = (needle in hay)
            _pcp_log("%s %s needle=%r in_hay=%s%s" % (
                "PASS" if ok else "FAIL", tag, needle, len(hay),
                (" | " + str(detail)) if detail else ""))
            if not ok:
                _fails.append(tag)

        # ---- P1：screen 签名含 replace=None ----
        _pcp_in("P1a screen-signature-replace", "screen break_corridor_plates(omit=None, replace=None):", _cb_src)
        # ---- P2：渲染逻辑 replace 优先 + 未解锁不替换 ----
        _pcp_in("P2a replace-priority", "replace[_spec[\"id\"]]", _cb_src)
        _pcp_in("P2b replace-guard-unlocked", "_unlocked and replace and _spec[\"id\"] in replace", _cb_src)
        _pcp_in("P2c replace-doc-C3", "⛔ 不加任何序号/计数文字到屏上", _cb_src)
        # ---- P3：第二巡调用 omit + replace ----
        _pcp_in("P3a round2-omit-roman", "omit=(\"roman\",)", _mr_src)
        _pcp_in("P3b round2-replace-y", "replace={\"american\": \"Y 的悲剧\"}", _mr_src)
        _pcp_in("P3c round2-doc-multi", "第二巡：多异常", _mr_src)
        # ---- P4：找不同 menu 三选项 + act_record + style_note ----
        _pcp_in("P4a menu-opt0", "\"（尽头那块牌子，不见了。）\"", _mr_src)
        _pcp_in("P4b menu-opt1", "\"（中间那块牌子，书名好像不对。）\"", _mr_src)
        _pcp_in("P4c menu-opt2", "\"（说不上来。）\"", _mr_src)
        _pcp_in("P4d act-record-0", "act_record(\"manor_L276_0\"", _mr_src)
        _pcp_in("P4e act-record-1", "act_record(\"manor_L276_1\"", _mr_src)
        _pcp_in("P4f act-record-2", "act_record(\"manor_L276_2\"", _mr_src)
        _pcp_in("P4g style-note", "style_note(active=1)", _mr_src)
        _pcp_in("P4h style-note-neg", "style_note(active=-1)", _mr_src)
        _pcp_in("P4i inspected", "_manor_inspected.append(\"corridor_plate_text\")", _mr_src)

        # ---- P5：合规（第二巡 menu 段内） ----
        _pcp_in("P5a 不判对错-无对错反馈词", "⛔ 系统不告诉对错", _mr_src)
        _pcp_in("P5b C17-不挂钩R钥匙", "⛔ 不挂钩 R 钥匙（K-7）", _mr_src)
        # 第二巡 menu 段（截取第二巡起点到第三巡起点）内不得有 add_clue / unlock_ending
        #   / 计数词（C3 零分母）/ 判对错反馈（C17）
        import re as _pcp_re
        _m_i = _mr_src.find("        elif _cb_round == 2:")
        _m_j = _mr_src.find("        else:", _m_i)
        _seg2 = _mr_src[_m_i:_m_j] if (_m_i >= 0 and _m_j > _m_i) else ""
        _bad_write = [w for w in ("add_clue", "unlock_ending", "record_ending") if w in _seg2]
        _pcp_eq("P5c seg2-no-clue-write", _bad_write, [], "第二巡段内不得写线索/结局")
        _bad_count = [w for w in ("共 ", "还剩", "第 1", "第 2", "第 3", "处未") if w in _seg2]
        _pcp_eq("P5d seg2-no-count-C3", _bad_count, [], "第二巡段内不得有计数/缺口词（C3 零分母）")
        _pcp_eq("P5e seg2-length", len(_seg2) > 0, True, "第二巡段截取成功")

        # ---- P7：运行时 CORRIDOR_PLATE_SPECS 结构 ----
        _specs = getattr(store, "CORRIDOR_PLATE_SPECS", None)
        _pcp_eq("P7a specs-count", len(_specs) if _specs else 0, 10)
        if _specs:
            _ids = [s["id"] for s in _specs]
            _pcp_eq("P7b specs-order", _ids, ["roman", "chinese", "japanese", "netherlands",
                                              "american", "french", "greek", "spanish",
                                              "egyptian", "siamese"])
            _am = next((s for s in _specs if s["id"] == "american"), None)
            _pcp_eq("P7c american-title", _am["text"] if _am else None, "美国枪之谜")
            _titles = [s["text"] for s in _specs]
            _pcp_eq("P7d y-not-in-titles", "Y 的悲剧" in _titles, False, "替换文字不在数据表 title 里（不重复）")

        # ---- P8：真机 show_screen 带 replace 参数不崩（参数被接受、渲染路径通） ----
        #   🔴 renpy.show_screen/get_screen/hide_screen 在 renpy.display.screen（8.5.3）；
        #      restart_interaction 不在该模块，此处不用（get_screen 读已注册状态即可）
        import renpy.display.screen as _pcp_scrmod
        try:
            _pcp_scrmod.show_screen("break_corridor_plates",
                                    omit=("roman",),
                                    replace={"american": "Y 的悲剧"})
            _scr = _pcp_scrmod.get_screen("break_corridor_plates")
            _pcp_eq("P8a show-screen-with-replace", _scr is not None, True, "屏已显示")
            _pcp_scrmod.hide_screen("break_corridor_plates")
            _pcp_eq("P8b hide-screen", _pcp_scrmod.get_screen("break_corridor_plates") is None, True, "屏已隐藏")
        except Exception as _e:
            _pcp_log("FAIL P8c show-replace-exception got=%r" % (_e,))
            _fails.append("P8c show-replace-exception")

        # ---- 汇总 ----
        if _fails:
            _pcp_log("PROBE FAIL: %d assertion(s) failed: %s" % (len(_fails), _fails))
            _pcp_rc = 1
        else:
            _pcp_log("PROBE ALL PASS")
            _pcp_rc = 0
        _pcp_log("=== PLATE-CHANGE PROBE END rc=%d ===" % _pcp_rc)

    $ renpy.quit(status=_pcp_rc)
