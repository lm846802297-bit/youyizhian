# _bird_ux_probe.rpy —— 鸦手账「提交区体验微调」真机断言探针（2026-10-18）
# 一次性验证件（`_` 前缀＝.gitignore 忽略；跑完归档）。
#
# 验证 _bird_feedback_text 三条清洗（投放表 §七 体验微调批）：
#   ① 剥原作行号/驳回符号（hs_player_text 管线）——违四不的「开发者术语」不上屏
#   ② 剥计数句「（还有 N 条没亮出来。）」——宪法 C3 零分母（动态盲区）
#   ③ 去重：反馈行与详情区当前可见反证同文 ⇒ 删（同句不播两遍）
# 外加 ④ 手账屏详情区渲染路径：hs_player_text 清洗后 summary 无 L 行号。
#
# 跑法：renpy.exe YYZA run --warp _bird_ux_probe.rpy:<label行号>

init python:
    import os as _ux_os
    _ux_dir = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools"
    _ux_log = _ux_dir + r"\_bird_ux_probe.log"
    _ux_fails = []

    def _ux_w(text):
        # 35lm：append 日志带体量截断（OC-2 预算 50000 B）
        def _trim(_p, _cap=40000):
            try:
                if _ux_os.path.getsize(_p) > _cap:
                    _raw = open(_p, "rb").read()[-_cap // 2:]
                    open(_p, "wb").write(b"[truncated]\n" + _raw)
            except Exception:
                pass
        try:
            with open(_ux_log, "a", encoding="utf-8") as _f:
                _f.write(text + "\n")
            _trim(_ux_log)
        except Exception:
            pass

    def _ux_check(tag, cond):
        _ux_w("%s %s" % ("PASS" if cond else "FAIL", tag))
        if not cond:
            _ux_fails.append(tag)


label _bird_ux_verify:
    python:
        try:
            with open(_ux_log, "w", encoding="utf-8") as _f:
                _f.write("=== 鸦手账体验微调断言探针 ===\n")
        except Exception:
            pass

    python:
        # ──  剥行号/符号：模拟终局全摘要（A5 @ ch26 的 hs_submit 文本形态）──
        store.nohu_chapter = 25  # ch26 下标
        _a5 = SOLUTION_CARDS["C1-A5"]
        _full = "✗ 被证据彻底驳倒。\n" + "\n".join(str(r) for r in _a5["rebuttals"])
        _clean = _bird_feedback_text(_full, "C1-A5")
        _ux_check("1a 无 L 行号", "L8878" not in _clean and "L2258" not in _clean and "L8888" not in _clean)
        _ux_check("1b 无 ✗ 符号", "✗" not in _clean)
        # ──  去重：A5 三条反证 ch26 全可见 ⇒ 全摘要里三行与详情区同文 ⇒ 全删，只剩叙事句 ──
        _ux_check("3a 反证行已去重", "麦卡托" not in _clean and "乙骨" not in _clean and "帘幕" not in _clean)
        _ux_check("3b 叙事句保留", "被证据彻底驳倒" in _clean)

        # ── ② 剥计数句：渐进揭示中间态（ch15 的 A1：可见反证 0 条→不去重只剥）──
        store.nohu_chapter = 14  # ch15
        _mid = "（又一个软肋——）\n**L8866** 他是拿刀刺向自己之后。\n（还有 2 条没亮出来。）"
        _clean2 = _bird_feedback_text(_mid, "C1-A1")
        _ux_check("2a 计数句已剥", "没亮出来" not in _clean2 and "2 条" not in _clean2)
        _ux_check("2b 行号已剥", "L8866" not in _clean2)
        _ux_check("2c 引导句保留", "又一个软肋" in _clean2)

        # ── ④ 详情区管线：summary 经 hs_player_text 后无开发标记 ──
        _s = hs_player_text(str(_a5.get("summary", "")))
        _ux_check("4 summary 清洗可运行", isinstance(_s, str) and "L" not in _s[:2])

        # ──  thought 分支文本（门控②拦截句）不受影响 ──
        _t = _bird_feedback_text("（你把这个念头记了下来。）", "C1-A5")
        _ux_check("5 thought 文本原样", "记了下来" in _t)

        _ux_w("UXPROBE %s (fails=%d)" % ("PASS" if not _ux_fails else "FAIL", len(_ux_fails)))
        if _ux_fails:
            _ux_w("failed: " + ", ".join(_ux_fails))
        renpy.quit()
