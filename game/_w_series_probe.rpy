# -*- coding: utf-8 -*-
# ============================================================================
# _w_series_probe.rpy —— 文件22.5 W 系列 P7-b 门控 · 真机验收探针
# ----------------------------------------------------------------------------
# 门控：env YYZA_W_SERIES_PROBE='1' OR flag 文件 tools/_w_series_probe.flag
#       （双通道：Windows launcher 子进程 env 不可靠，_voice_probe.rpy:41 教训）；
#       挂载于 _voice_probe.rpy label splashscreen **最前**（判据 35mx：探针只许挂
#       boot 期确定执行的入口；⛔ 后面任一 armed 门控 jump+quit 会截胡——
#       2026-11-08 实测遗留 _kinuportrait_probe.flag 两次空转真因）。
#       探针入口自清 flag，正常 boot（无 env 无 flag）零副作用。
# 输出：tools/_w_series_probe_result.txt（头部 W_SERIES_PROBE PASS/FAIL）。
#
# 验证项（逐条对**游戏自身函数**取证，⛔ 不用 Python 模拟）：
#   1. W1_CHAIN 链结构：7 环、U-1..U-7 有序、day 升序（1,3,4,4,5,6,7）
#   2. 证据 token 不编造：有证据环恰为 U-1/U-2/U-4/U-6，token 为 行号/Flag/解
#      编号格式（L\d+ / R\d+ / Q\d+）；其余环 evidence == []
#   3. P7-b 门控三条件（§6.9.2.4 揭示节奏）：层不够 / 埋点不足（timeline_marks
#      < 3 日）/ 链上已有证伪 —— 三者缺一即 False
#   4. 证伪一环 → 全链倒（22.5「P7 的可证伪升级版」核心断言）：
#      falsify_ring 返回 False、门控翻 False、台账入账
#   5. reset 恢复；非法入参（'x'/None）返回当前门控值且不腐蚀台账
#   6. AI 注入（w_series_kg_context）：
#      · 门控未达 → 中性提示，不含任何凶手名/环编号（⛔ 不泄底）
#      · 门控达成 → 含「任一环倒」可证伪声明 + U-1..U-7 骨架行 + 叙事依据段
#      · 非关键词提问 → 空串（不注入）
#   7. 零分母：两段注入文本均无 a/b 计数表达
# ============================================================================

init python:
    import os as _wsp_os
    import re as _wsp_re

    _wsp_result_path = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_w_series_probe_result.txt"

    def _wsp_write(lines):
        try:
            with open(_wsp_result_path, "w", encoding="utf-8") as _f:
                _f.write("\n".join(lines) + "\n")
        except Exception:
            pass


label _w_series_probe_entry:
    python:
        # flag 自清（防下次正常 boot 误触发）
        try:
            os.remove(os.path.join(config.basedir, "..", "tools", "_w_series_probe.flag"))
        except Exception:
            pass
        _wsp_write(["W_SERIES_PROBE ENTERED"])
        _wsp_backup = {
            "layer": getattr(store, "layer", 1),
            "timeline_marks": dict(getattr(store, "timeline_marks", {}) or {}),
            "falsified": list(getattr(store, "w_series_falsified_rings", []) or []),
        }
        _wsp_lines = []
        _wsp_fail = [0]

        def _wsp_chk(cond, msg):
            if cond:
                _wsp_lines.append("PASS " + msg)
            else:
                _wsp_fail[0] += 1
                _wsp_lines.append("FAIL " + msg)

        try:
            # ---- 1. 链结构 ----
            _chain = w_series_chain()
            _wsp_chk(len(_chain) == 7, "W1_CHAIN 7 环（实测 %d）" % len(_chain))
            _wsp_chk([r["unit"] for r in _chain] == ["U-%d" % _i for _i in range(1, 8)],
                     "单元 U-1..U-7 有序")
            _wsp_chk([r["day"] for r in _chain] == [1, 3, 4, 4, 5, 6, 7],
                     "day 升序 1,3,4,4,5,6,7")

            # ---- 2. 证据 token 不编造 ----
            _with_ev = [r["unit"] for r in _chain if r["evidence"]]
            _wsp_chk(_with_ev == ["U-1", "U-2", "U-4", "U-6"],
                     "有证据环恰为 U-1/U-2/U-4/U-6（实测 %s）" % (_with_ev,))
            _bad_tok = [t for r in _chain for t in r["evidence"]
                        if not _wsp_re.match(r"^(L\d+|R\d+|Q\d+)$", t)]
            _wsp_chk(not _bad_tok, "证据 token 均为行号/Flag/解编号（异常=%s）" % (_bad_tok or "无"))

            # ---- 3. 门控三条件 ----
            store.layer = 1
            store.timeline_marks = {}
            store.w_series_falsified_rings = []
            _wsp_chk(w_series_p7b_gate() is False, "初始态（L1＋0 埋点＋无证伪）→ 门控 False")
            store.layer = 5
            _wsp_chk(w_series_p7b_gate() is False, "只升 L5、埋点 0 日 → False（埋点不足）")
            store.timeline_marks = {1: {0: True}, 3: {0: True}, 4: {0: True}}
            _wsp_chk(w_series_p7b_gate() is True, "L5＋3 日埋点＋无证伪 → True")
            store.layer = 4
            _wsp_chk(w_series_p7b_gate() is False, "埋点足但层降回 L4 → False（层不够）")
            store.layer = 5

            # ---- 4. 证伪一环 → 全链倒 ----
            _wsp_chk(w_series_falsify_ring(3) is False,
                     "证伪第 3 环（U-4，0-based）→ falsify_ring 返回 False")
            _wsp_chk(w_series_p7b_gate() is False, "证伪后门控 False（任一环倒，全链即倒）")
            _wsp_chk(list(getattr(store, "w_series_falsified_rings", [])) == [3],
                     "证伪台账记录 [3]")

            # ---- 5. reset / 非法入参 ----
            w_series_reset()
            _wsp_chk(w_series_p7b_gate() is True, "reset 后门控恢复 True")
            _wsp_chk(list(getattr(store, "w_series_falsified_rings", [])) == [], "reset 清空台账")
            _wsp_chk(w_series_falsify_ring("x") is True, "非法入参 'x' → 返回当前门控 True")
            _wsp_chk(w_series_falsify_ring(None) is True, "非法入参 None → 返回当前门控 True")
            _wsp_chk(list(getattr(store, "w_series_falsified_rings", [])) == [],
                     "非法入参不写台账")

            # ---- 6. AI 注入 ----
            # （L101-106 留下的状态是「门控 True」——中性分支测试须先降到 L4，
            #   否则函数正确走觉醒分支，中性/泄底断言全红＝探针顺序 bug。）
            store.layer = 4
            _neu = w_series_kg_context("连环清算是怎么回事")
            _killers = ["畝傍", "静马", "香月", "多侍摩", "菅彦",
                        "夕颜", "麦卡托", "雾绘", "伊都", "日纱"]
            _leak = [k for k in _killers if k in _neu]
            _wsp_chk(bool(_neu) and ("还没有走到" in _neu), "门控未达 → 中性提示（非空串）")
            _wsp_chk(not _leak and ("U-" not in _neu),
                     "中性提示不泄底：无凶手名/无环编号（泄=%s）" % (_leak or "无"))
            store.layer = 5
            _awake = w_series_kg_context("每起凶手都不一样吗")
            _wsp_chk("任一环倒" in _awake, "门控达成 → 含「任一环倒」可证伪声明")
            _wsp_chk(all(("U-%d" % _i) in _awake for _i in range(1, 8)),
                     "门控达成 → 含 U-1..U-7 骨架行")
            _wsp_chk("清算链骨架" in _awake, "门控达成 → 含叙事依据段（File 26 §26.3.1 口径）")
            _wsp_chk(w_series_kg_context("今天天气不错") == "", "非关键词提问 → 空串（不注入）")

            # ---- 7. 零分母 ----
            _bad_denom = [_t[:12] for _t in (_neu, _awake)
                          if _wsp_re.search(r"\d+\s*/\s*\d+", _t)]
            _wsp_chk(not _bad_denom, "零分母：两段注入文本无 a/b 计数表达（%s）" % (_bad_denom or "无"))
        except Exception as _e:
            _wsp_lines.append("ERROR " + repr(_e))
            _wsp_fail[0] += 1
        finally:
            store.layer = _wsp_backup["layer"]
            store.timeline_marks = _wsp_backup["timeline_marks"]
            store.w_series_falsified_rings = _wsp_backup["falsified"]

        _wsp_lines.insert(0, "")
        _wsp_lines.insert(0, "W_SERIES_PROBE %s（FAIL=%d）"
                          % ("FAIL" if _wsp_fail[0] else "PASS", _wsp_fail[0]))
        _wsp_write(_wsp_lines)
        renpy.quit(status=1 if _wsp_fail[0] else 0)
