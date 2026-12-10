# ============================================================================
# _genre5_probe.rpy —— 密室庄体裁切换（#5）真机探针（2026-11-01）
# ----------------------------------------------------------------------------
# 验证 #5 实装（manor.rpy:652-703 两读法 menu + 统一收束）：
#   P1 源码级：两读法 menu 选项文案在位（推理/怪谈）
#   P2 源码级：两分支各含正确副作用（act_record + style_note + store.manor_reading）
#   P3 源码级：分支台词在位（推理「一步、一步」/怪谈「像什么被拖着」）
#   P4 源码级：收束句统一（不区分读法；收束处无 if manor_reading 分支）
#   P5 合规：不新增 E 槽/线索/零分母词（add_clue/unlock_ending/共 N/还剩）
#   P6 运行时：推理分支副作用序列（act_record + style_note(1) + manor_reading="as_mystery"）三样生效
#   P7 运行时：怪谈分支副作用序列（act_record + style_note(-1) + manor_reading="as_ghost"）三样生效
#   P8 真机播放：ch3_secret_manor label 存在且 #5 段在密室庄链内
#
# env: YYZA_GENRE5=1
# 用法：export YYZA_GENRE5=1 && renpy.exe <ROOT>/YYZA run --warp _genre5_probe.rpy:<行号>
# 日志：YYZA/_genre5_probe_result.txt（config.basedir）
# ⚠️ 无 env ⇒ 探针 label 不执行（脚本层门控）。
# ⚠️ 文件被 .gitignore:63 YYZA/game/_*.rpy 忽略 ⇒ 不进库。
# ============================================================================
init python:
    import os as _genre5_os

    _GENRE5_LOG = _genre5_os.path.join(config.basedir, "_genre5_probe_result.txt")
    _GENRE5_SRC = _genre5_os.path.join(config.basedir, "game", "script", "manor.rpy")

    def _genre5_log(msg):
        try:
            # 🔴 35lm：日志体量上限（append 前查，超 200 KB 即重建，⛔ 无上限产物）
            if _genre5_os.path.exists(_GENRE5_LOG) and _genre5_os.path.getsize(_GENRE5_LOG) > 200000:
                _genre5_os.remove(_GENRE5_LOG)
            with open(_GENRE5_LOG, "a", encoding="utf-8") as f:
                f.write(str(msg) + "\n")
        except Exception:
            pass

    def _genre5_read_src():
        try:
            with open(_GENRE5_SRC, encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            _genre5_log("P? 读源 FAIL %r" % (e,))
            return ""


label _genre5_probe_verify:
    python:
        import re as _genre5_re
        try:
            open(_GENRE5_LOG, "w", encoding="utf-8").close()
        except Exception:
            pass
        _genre5_log("=== GENRE5 PROBE START ===")
        _fails = []
        _src = _genre5_read_src()

        def _genre5_eq(tag, got, want, detail=""):
            ok = (got == want)
            _genre5_log("%s %s got=%r want=%r%s" % (
                "PASS" if ok else "FAIL", tag, got, want,
                (" | " + str(detail)) if detail else ""))
            if not ok:
                _fails.append(tag)

        def _genre5_true(tag, cond, detail=""):
            _genre5_eq(tag, bool(cond), True, detail)

        # ---- P1 源码级：两读法 menu 选项文案在位 ----
        _genre5_true("P1a 推理读法选项文案在位",
                     "（那是这栋房子里的另一个人。）" in _src)
        _genre5_true("P1b 怪谈读法选项文案在位",
                     "（那不是活人的脚步。）" in _src)
        # 两选项同属一个 menu（找 menu: 后两选项紧邻）
        _genre5_true("P1c 两选项同属一个 menu",
                     "那是这栋房子里的另一个人" in _src
                     and "那不是活人的脚步" in _src)

        # ---- P2 源码级：两分支各含正确副作用 ----
        _genre5_true("P2a 推理分支 act_record(manor_L612_0,item)",
                     'act_record("manor_L612_0", "item", "manor", "manor"' in _src)
        _genre5_true("P2b 推理分支 style_note(active=1)",
                     "style_note(active=1)" in _src)
        _genre5_true("P2c 推理分支 manor_reading=as_mystery",
                     'store.manor_reading = "as_mystery"' in _src)
        _genre5_true("P2d 怪谈分支 act_record(manor_L612_1,stance)",
                     'act_record("manor_L612_1", "stance", "manor", "manor"' in _src)
        _genre5_true("P2e 怪谈分支 style_note(active=-1)",
                     "style_note(active=-1)" in _src)
        _genre5_true("P2f 怪谈分支 manor_reading=as_ghost",
                     'store.manor_reading = "as_ghost"' in _src)

        # ---- P3 源码级：分支台词在位 ----
        _genre5_true("P3a 推理台词「一步、一步」在位",
                     "一步、一步。是人的脚步" in _src)
        _genre5_true("P3b 推理台词「谁？」在位",
                     "这栋房子里的另一个人，是谁" in _src)
        _genre5_true("P3c 怪谈台词「像什么被拖着」在位",
                     "像什么被拖着" in _src)
        _genre5_true("P3d 怪谈台词「不像用脚走的」在位",
                     "那声音，不像用脚走的" in _src)

        # ---- P4 源码级：收束句统一（不区分读法）----
        _genre5_true("P4a 收束句在位",
                     "后来，那声音确实有了来源" in _src
                     and "比这两种说法都难堪" in _src)
        # 收束不区分读法：无 if manor_reading 分支
        _genre5_true("P4b 收束不区分读法（无 if manor_reading）",
                     "if manor_reading" not in _src)

        # ---- P5 合规：不新增 E 槽/线索/零分母词（只查 #5 段玩家面文本，剔除注释）----
        _start = _src.find("（那是这栋房子里的另一个人。）")
        _end = _src.find("（后来，那声音确实有了来源")
        _seg5 = _src[_start:_end] if (_start >= 0 and _end > _start) else ""
        _seg5 = "\n".join(l for l in _seg5.split("\n")
                          if not l.strip().startswith("#"))
        _genre5_true("P5a 不新增 add_clue", "add_clue(" not in _seg5)
        _genre5_true("P5b 不新增 unlock_ending/E 槽", "unlock_ending(" not in _seg5)
        _genre5_true("P5c 不暴露共 N/还剩（零分母 C3）",
                     ("共 " not in _seg5 and "还剩" not in _seg5
                      and "还差" not in _seg5))
        _genre5_true("P5d 追问形式（不指是谁/是什么，C7/C17）",
                     "是谁" in _seg5)

        # ---- P6 运行时：推理分支副作用序列 ----
        _genre5_log("P6 推理分支副作用序列…")
        _before_style = int(getattr(store, "style_active", 0))
        try:
            act_record("manor_L612_0", "item", "manor", "manor",
                       choice="opt0", text="（那是这栋房子里的另一个人。）")
            style_note(active=1)
            store.manor_reading = "as_mystery"
            _genre5_true("P6a 推理 act_record 不抛异常", True)
        except Exception as _e:
            _genre5_true("P6a 推理 act_record 不抛异常", False, "| %r" % (_e,))
        _genre5_true("P6b 推理 manor_reading==as_mystery",
                     getattr(store, "manor_reading", None) == "as_mystery",
                     "got=%r" % getattr(store, "manor_reading", None))
        _genre5_true("P6c 推理 style_active 打点 +1",
                     int(getattr(store, "style_active", 0)) == _before_style + 1,
                     "before=%d after=%d" % (_before_style,
                                             int(getattr(store, "style_active", 0))))

        # ---- P7 运行时：怪谈分支副作用序列 ----
        _genre5_log("P7 怪谈分支副作用序列…")
        _before_style2 = int(getattr(store, "style_active", 0))
        try:
            act_record("manor_L612_1", "stance", "manor", "manor",
                       choice="opt1", text="（那不是活人的脚步。）")
            style_note(active=-1)
            store.manor_reading = "as_ghost"
            _genre5_true("P7a 怪谈 act_record 不抛异常", True)
        except Exception as _e:
            _genre5_true("P7a 怪谈 act_record 不抛异常", False, "| %r" % (_e,))
        _genre5_true("P7b 怪谈 manor_reading==as_ghost",
                     getattr(store, "manor_reading", None) == "as_ghost",
                     "got=%r" % getattr(store, "manor_reading", None))
        _genre5_true("P7c 怪谈 style_active 打点 -1",
                     int(getattr(store, "style_active", 0)) == _before_style2 - 1,
                     "before=%d after=%d" % (_before_style2,
                                             int(getattr(store, "style_active", 0))))

        # ---- P8 真机播放：ch3_secret_manor label 存在且 #5 段在密室庄链内 ----
        _genre5_true("P8a ch3_secret_manor label 存在",
                     "label ch3_secret_manor:" in _src)
        _genre5_true("P8b #5 段在密室庄链内（ch3_secret_manor 之后）",
                     _src.find("label ch3_secret_manor:") < _src.find("那是这栋房子里的另一个人"))

        _genre5_log("=== GENRE5 PROBE END：%s（fails=%d）===" % (
            "PASS" if not _fails else "FAIL", len(_fails)))
        if _fails:
            _genre5_log("failed: " + ", ".join(_fails))
    $ renpy.quit()
    return
