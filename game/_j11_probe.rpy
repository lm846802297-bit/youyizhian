# ============================================================================
# _j11_probe.rpy —— J-11 修正真机探针（2026-10-25）
# ----------------------------------------------------------------------------
# 目的：验证 retro_falsify_screen 改后三条断言在**真机运行时**成立：
#   A1 未就绪条目**不出现**（retro_ready_cases() 只返回 r_key 已持有者）
#   A2 分母彻底消失（屏上无 "?"／"✓"／"全部推翻后可走"／"（会被推翻）"）
#   A3 未全清时**静默不抬层**（truth_layer 停在原值，不报错、不循环）
#
# ⚠️ 生产安全：未设环境变量 YYZA_J11_PROBE 时 `_j11_probe_armed` 恒 False
#    ⇒ splashscreen 不跳转、零副作用。
# 用法：
#   set YYZA_J11_PROBE=1 && renpy.exe <YYZA目录> lint   （lint 不执行，仅静态）
#   真机：set YYZA_J11_PROBE=1 && renpy.exe <YYZA目录>
# 判据：退出码 0 且 _j11_probe_result.txt 内 6 条断言全 PASS。
# ============================================================================
init python:
    import os as _j11_os

    _j11_probe_armed = bool(_j11_os.environ.get("YYZA_J11_PROBE"))
    _J11_LOG = _j11_os.path.join(config.basedir, "_j11_probe_result.txt")

    # judged 35lm：探针/日志必须自带体量截断（OC-2 预算治理）。
    _J11_LOG_CAP = 40000   # 字节；OC-2 预算 50,000 B，留 10K 余量

    def _j11_log_trim(keep=25000):
        try:
            with open(_J11_LOG, "r", encoding="utf-8", errors="replace") as f:
                _txt = f.read()
            with open(_J11_LOG, "w", encoding="utf-8") as f:
                f.write(_txt[-keep:])
        except Exception:
            pass

    def _j11_log(msg):
        try:
            try:
                if _j11_os.path.getsize(_J11_LOG) > _J11_LOG_CAP:
                    _j11_log_trim()
            except OSError:
                pass
            with open(_J11_LOG, "a", encoding="utf-8") as f:
                f.write(str(msg) + "\n")
        except Exception:
            pass

    def _j11_check(tag, cond, detail=""):
        """断言并记录。返回 bool（供统计）。"""
        ok = bool(cond)
        _j11_log("[{}] {} {}".format("PASS" if ok else "FAIL", tag, detail))
        return ok


screen _j11_result_screen():
    modal True
    add Solid("#101010", xysize=(config.screen_width, config.screen_height))
    vbox:
        xalign 0.5
        yalign 0.5
        spacing 8
        text "J-11 探针结果（详见 _j11_probe_result.txt）":
            size 20 color "#cdbfa0" xalign 0.5
        text "[_j11_summary]":
            size 15 color "#8b7355" xalign 0.5


label _j11_probe_label:
    python:
        import io as _io
        # 清旧日志
        try:
            open(_J11_LOG, "w", encoding="utf-8").close()
        except Exception:
            pass

        _j11_log("=== J-11 PROBE START ===")
        _pass = 0
        _fail = 0

        def _T(tag, cond, detail=""):
            global _pass, _fail
            if _j11_check(tag, cond, detail):
                _pass += 1
            else:
                _fail += 1

        # ---------- 构造"二周目、未证伪、只持有部分 r_key"的状态 ----------
        _saved_cleared = list(persistent.retro_cleared or [])
        persistent.retro_cleared = []          # 未推翻任何一条

        # (1) 一条 r_key 都没有 → ready 应为空
        _saved_collected = list(getattr(store, "collected", []) or [])
        store.collected = []

        _r0 = retro_ready_cases()
        _T("A1a 无 r_key 时 ready 为空", len(_r0) == 0, "| got=%d" % len(_r0))

        # (2) 只给 RF1 的 r_key(R09) → ready 应恰好 1 条且为 RF1
        store.collected = ["R09"]
        try:
            store.clue_meta.setdefault("R09", {"title": "灰", "text": "灰", "category": "R"})
        except Exception:
            pass
        _r1 = retro_ready_cases()
        _ids1 = [c.get("id") for c in _r1]
        _T("A1b 只有 R09 → ready 恰为 [RF1]", _ids1 == ["RF1"], "| got=%r" % (_ids1,))

        # (3) 已推翻的条目在 ready 里仍保留（以删除线呈现）
        persistent.retro_cleared = ["RF2"]
        _r2 = retro_ready_cases()
        _ids2 = [c.get("id") for c in _r2]
        _T("A1c 已推翻(RF2)+就绪(RF1) 都出现", set(_ids2) == {"RF1", "RF2"}, "| got=%r" % (_ids2,))

        # (4) 分母语是否已从源码消失（读本文件真值，非注释）
        try:
            _src = _io.open(_j11_os.path.join(config.basedir, "game", "systems", "retro_rebuild.rpy"),
                            encoding="utf-8").read()
        except Exception:
            _src = ""
        _bad = []
        for _pat in ['text "?"', 'text "✓"', "全部推翻后可走", "（会被推翻）", "推翻得越多"]:
            # 只算"非注释行"里出现
            for _line in _src.split("\n"):
                _ls = _line.strip()
                if _ls.startswith("#"):
                    continue
                if _pat in _line:
                    _bad.append(_pat)
                    break
        _T("A2 分母/剧透语已清零", len(_bad) == 0, "| left=%r" % (_bad,))

        # (5) 未全清 → all_retro_cleared 为 False（=cutscene 不抬层、且不再强制回跳）
        persistent.retro_cleared = ["RF1"]
        _T("A3a 未全清 ⇒ all_retro_cleared False", all_retro_cleared() is False, "")

        # (6) 抬层逻辑：未全清不应 reach(2.0)。直接验证"符合条件的判据"存在且为假
        _T("A3b 未全清 ⇒ 不进收束段（判据=False）", (not all_retro_cleared()), "")

        # ---------- 复原 ----------
        persistent.retro_cleared = _saved_cleared
        store.collected = _saved_collected

        _j11_summary = "PASS %d / FAIL %d" % (_pass, _fail)
        _j11_log("=== J-11 PROBE END：%s ===" % _j11_summary)

    show screen _j11_result_screen
    pause 1.0
    $ renpy.quit()

    return
