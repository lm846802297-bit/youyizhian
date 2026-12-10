# -*- coding: utf-8 -*-
# ============================================================================
# _u_reach_probe.rpy —— U120–U135（16 条新增「未解之物」）**发放可达性** runtime 核实
# ----------------------------------------------------------------------------
# 由来（2026-10-06）：verify 报「U 静态未现 16 条」＝U120–U135 无字面 add_clue。
#   静态追查显示它们走形态③（包装函数＋变量实参），三条真实发放口：
#     A 出示物证  use_evidence_on_person(scene, person, evidence) → row["clue"]   (U120–U126)
#     B 人物翻转  PERSON_FLIP_LINES ← 同一函数 flip 分支 → _fl["clue"]            (U127–U131)
#     C 对话扳机  use_trigger_on_line(scene, line_id) → row["clue"]               (U132–U135)
#   ⛔ chapter_reflect **不发放**：flags.rpy:1009 `has(o["cid"])` 只是把已持有 cid
#      当选项显示（Bug#51 运行时强制），别把它当第四条通道。
#   静态只能证明「表里有、函数会调」，⛔ 证明不了「真能写进 collected」——故本探针用
#   **运行时真实 API** 把三条通道都走一遍。
#
# 用法（⛔ --warp 必须给**行号**，给 label 名 → ValueError）：
#   "C:\Renpy\renpy-8.5.3-sdk\renpy.exe" "<项目根>\YYZA" \
#       run --warp _u_reach_probe.rpy:<行号> > tools/_u_reach_stdout.txt 2>&1
#   跑前先 grep -n "^label _u_reach_probe" YYZA/game/_u_reach_probe.rpy
#
# 判定（进程退出码）：0＝PASS（16 条全部入 collected）／1＝FAIL（逐条列出缺口）
#
# ⚠ 能力边界（读了别当「玩家必然拿到」）：
#   · 验的是**发放路径可达**：数据存在且 API 调得通、能写进 collected。
#   · 前置（requires/present_gate/gate）由探针用 add_flag 直接补足＝模拟"玩家已持有"，
#     ⛔ 不验玩家是否真能玩到那个交互点（分支／时间窗／槽位解锁都不论）。
#
# 生产安全：逻辑全在 label 内，正常流程不会进入，零副作用；本文件除定义函数外
#           无任何 init 期执行代码。
# ============================================================================

init python:
    import io
    import os

    _U_LOG = "tools/_u_reach_probe.log"

    def _u_noop(*args, **kwargs):
        """屏蔽 UI 副作用（notify / 音效）。"""
        return None

    def _u_prepare(ids):
        """把前置 id 补进 collected（模拟玩家已持有）。用 add_flag 避开 add_clue
        的组合触发等副作用——本探针只验「U 能否被发放」，不验组合链。"""
        got = []
        for _h in (ids or []):
            if isinstance(_h, (list, tuple)):
                for _x in _h:
                    if _x and _x not in store.collected:
                        store.collected.append(_x)
                        got.append(_x)
            elif _h and _h not in store.collected:
                store.collected.append(_h)
                got.append(_h)
        return got

    def u_reach_run():
        lines = []
        # UI/音效副作用屏蔽（本探针只验数据落账）
        _saved_notify = renpy.notify
        renpy.notify = _u_noop
        try:
            play_ui_sfx and None
        except Exception:
            pass

        targets = ["U%d" % n for n in range(120, 136)]
        lines.append("目标：U120–U135 共 %d 条" % len(targets))
        for t in targets:
            if t not in CLUES_U:
                lines.append("  ⛔ %s 未在 CLUES_U 注册" % t)
        lines.append("CLUES_U 注册总数：%d" % len(CLUES_U))

        # ---- 通道 A + B：出示物证 / 人物翻转（同一函数两个分支）----
        a_ok, b_ok = [], []
        try:
            ep = EVIDENCE_PRESENT_REACTIONS or {}
        except Exception:
            ep = {}
        try:
            pf = PERSON_FLIP_LINES or {}
        except Exception:
            pf = {}

        for scene_id, persons in (ep or {}).items():
            for person_id, rows in (persons or {}).items():
                for row in (rows or []):
                    cid = row.get("clue")
                    if not cid or cid not in targets:
                        continue
                    ev = row.get("evidence")
                    if not ev:
                        continue
                    # 补足 requires / present_gate 前置
                    _u_prepare(row.get("requires"))
                    _u_prepare(row.get("present_gate"))
                    _u_prepare(ev)
                    try:
                        use_evidence_on_person(scene_id, person_id, ev)
                    except Exception as e:
                        lines.append("  ⛔ A 调用异常 %s/%s/%s：%r" % (scene_id, person_id, ev, e))
                        continue
                    if cid in store.collected:
                        a_ok.append(cid)
                    else:
                        lines.append("  ⚠ A 未落账：%s（%s/%s/%s）" % (cid, scene_id, person_id, ev))

        # 通道 B：flip（需先有对应 evidence 触发，同一函数内分支）
        for scene_id, persons in (pf or {}).items():
            for person_id, fl in (persons or {}).items():
                if not isinstance(fl, dict):
                    continue
                cid = fl.get("clue")
                if not cid or cid not in targets:
                    continue
                ev = fl.get("unlock_evidence")
                if not ev:
                    continue
                _u_prepare(fl.get("gate"))
                _u_prepare(ev)
                try:
                    use_evidence_on_person(scene_id, person_id, ev)
                except Exception as e:
                    lines.append("  ⛔ B 调用异常 %s/%s：%r" % (scene_id, person_id, e))
                    continue
                if cid in store.collected:
                    b_ok.append(cid)
                else:
                    lines.append("  ⚠ B 未落账：%s（%s/%s）" % (cid, scene_id, person_id))

        # ---- 通道 C：对话扳机 ----
        c_ok = []
        try:
            tl = TRIGGER_LINES or {}
        except Exception:
            tl = {}
        for scene_id, rows in (tl or {}).items():
            for row in (rows or []):
                cid = row.get("clue")
                if not cid or cid not in targets:
                    continue
                line_id = row.get("id")
                if not line_id:
                    continue
                try:
                    use_trigger_on_line(scene_id, line_id)
                except Exception as e:
                    lines.append("  ⛔ C 调用异常 %s/%s：%r" % (scene_id, line_id, e))
                    continue
                if cid in store.collected:
                    c_ok.append(cid)
                else:
                    lines.append("  ⚠ C 未落账：%s（%s/%s，fake=%s）"
                                 % (cid, scene_id, line_id, row.get("fake")))

        lines.append("通道 A（出示物证 reaction）：%d 条 → %s" % (len(a_ok), ", ".join(sorted(set(a_ok)))))
        lines.append("通道 B（人物翻转 flip）　　：%d 条 → %s" % (len(b_ok), ", ".join(sorted(set(b_ok)))))
        lines.append("通道 C（对话扳机 trigger） ：%d 条 → %s" % (len(c_ok), ", ".join(sorted(set(c_ok)))))

        # ---- 断言 ----
        missing = [t for t in targets if t not in store.collected]
        # ---- 卡面文案断言（10-07 补）：可达性之外，卡面黄金值也要有 guard ----
        #   U130/U131 卡面 = clues.rpy L297/L298；说话人须与 PERSON_FLIP_LINES 挂载 person 一致
        #   ⛔ 只用 dict.get 取值，⛔ 绝不写 dict 点属性访问（§二·31 头号渲染即崩家族）
        #   ⛔ 必须放在下面的 `for ln in lines: print(ln)` **之前**，否则结论进不了 log。
        lines.append("-" * 62)
        if missing:
            lines.append("❌ FAIL 缺口 %d 条：%s" % (len(missing), ", ".join(missing)))
        else:
            lines.append("✅ PASS：U120–U135 共 %d 条全部可达（collected 已含）" % len(targets))
        cardfail = []
        card_gold = {
            "U130": ("死后抚平的额发",
                     "辻村说：额发遮着眉眼，看不见脸。日纱是夜里死的，她脸上还覆着额发——那是死后才被抚平的。",
                     "辻村"),
            "U131": ("左手的钥匙",
                     "菅彦说：有马倒在地上——右手压在身下，朝外摊着的是左手；那把钥匙，却攥在他左手里。",
                     "菅彦"),
        }
        for cid in ("U130", "U131"):
            card = CLUES_U.get(cid)
            if not card:
                cardfail.append(cid + " 未在 CLUES_U 注册")
                continue
            gtitle, gtext, gspk = card_gold[cid]
            got_title = card.get("title")
            got_text = card.get("text")
            got_spk = (got_text.split("：")[0] if got_text else "")
            while got_spk and got_spk[-1] in ("说", "问", "答", "道"):
                got_spk = got_spk[:-1]
            if got_title != gtitle:
                cardfail.append(cid + " 运行时 title 与黄金值不符")
            if got_text != gtext:
                cardfail.append(cid + " 运行时 text 与黄金值不符")
            if got_spk != gspk:
                cardfail.append(cid + " 说话人是 " + got_spk + "，应为 " + gspk)
        if cardfail:
            lines.append("❌ FAIL 卡面 %d 项：%s" % (len(cardfail), " | ".join(cardfail)))
        else:
            lines.append("✅ PASS：U130/U131 卡面黄金值＋说话人一致（runtime 实测）")
        for ln in lines:
            print(ln)

        # 日志落在项目级 tools/（gamedir=YYZA/game → ../.. = 项目根）
        try:
            game = getattr(renpy.config, "gamedir", None) or os.path.join(renpy.config.basedir, "game")
            _hp = os.path.normpath(os.path.join(game, "..", "..", _U_LOG.replace("/", os.sep)))
            with io.open(_hp, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
        except Exception:
            pass
        renpy.notify = _saved_notify
        return (0 if (not missing and not cardfail) else 1), lines


label _u_reach_probe:
    $ _u_status, _u_lines = u_reach_run()
    # ⛔ renpy.quit 抛 QuitException，必须放在 try/except 之外（MEMORY §二13）
    $ renpy.quit(status=_u_status)
