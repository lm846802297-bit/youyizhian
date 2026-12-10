# -*- coding: utf-8 -*-
# =============================================================================
# _search_probe.rpy —— 搜查阶段端到端逻辑探针（勘验热点／物证交互／仪式三步／组合判定）
# -----------------------------------------------------------------------------
# 目的：把 d1／d6 等搜查阶段的验证从「启动/渲染不崩」级，提到「逻辑全链断言」级——
#   覆盖实际点选热点的等价路径（直接调引擎函数，不做 UI 像素输入）。
#
# 覆盖范围（9 块）：
#   块 1  INVESTIGATION_SITES 数据表完整性（11 现场／热点类型契约／required 可集齐）
#   块 2  勘验收集逻辑（collect 幂等／investigation_complete／free_mode／容错）
#   块 3  物证使用（accepts_evidence 命中·未命中／result_clue 投放／防重复）
#   块 4  物证组合（EVIDENCE_COMBINATIONS 命中／幂等／未命中无声／卡完整性）
#   块 5  仪式三步（H18→H16→H20@门锁；顺序错重置；热点绑定；done 幂等；reset 不清 done）
#   块 6  组合判定·层门（CLUE_COMBINATIONS 引用完整性／LAYER_CONFIRMATION_GROUPS／check_layer_lock）
#   块 7  场景选择屏数据（INVESTIGATION_MAP／jump_label 存在／complete_check 可执行／COMMON）
#   块 8  接线孤儿（每个现场都有 start_investigation 调用点——防孤儿现场）
#   块 9  收束接口（investigation_finishing／force_investigation_finishing／close_investigation_closeup）
#
# ★ 双通道门控（照抄 _rc_probe / _end_probe / _mr_probe 惯例）：
#     flag 文件 tools/_search_probe.flag  或  环境变量 YYZA_SEARCH_PROBE=1
#   ⚠️ renpy.exe launcher 会消费 flag 文件再派生 worker → worker 拿不到 flag，
#      故真机跑一律走环境变量：YYZA_SEARCH_PROBE=1
#
# ⛔ 命名隔离铁律（2026-09-27 踩坑）：
#   本探针初版用 `_sp_` 前缀 —— ⛔ 与 `_stage_probe.rpy` 撞名（它也用 `_SP_LOG` /
#   `_sp_log`）→ 两文件同一 store，后 load 者的定义覆盖前者 ⇒ 日志被写进
#   `tools/_stage_probe.log`、本体日志空 ⇒ 探针「像没执行」。
#   ⛔ 新探针必须用**全库唯一前缀**；本文件统一 `_srch_` / `_SRCH_`（已 grep 确认无占用）。
#   快速自检：`grep -rl "_srch_\|_SRCH_" game/*.rpy | grep -v _search_probe` 应为空。
#
# 用法（8.5.3 无 config.start_label；--warp 只认 file:line 且 script 下 label 顶层不可达
#      会失效——改走 namemap["start"] 重定向，同 _spr_pilot_probe.rpy 机制）：
#   RENPY_SKIP_MAIN_MENU=1 YYZA_SEARCH_PROBE=1 \
#     "C:\Renpy\renpy-8.5.3-sdk\renpy.exe" "<项目>\YYZA" run
#   成功 → PROBE ALL PASS + renpy.quit(status=0)（tools/_search_probe.log）
#   失败 → 异常捕获写日志 + 还原环境 + renpy.quit(status=1)（不弹窗挂起）
#
# ⛔ 退出 API 三坑（承 _mr_probe 教训）：
#   ① 8.5.3 已删 renpy.exit()；② renpy.quit 签名 (relaunch=False, status=0)，
#      位置参数会把值绑到 relaunch → 必须写 renpy.quit(status=N)；
#   ③ renpy.quit 靠抛 QuitException 退出 → 所有 renpy.quit 必须放 try 之外。
#
# ★ 隔离纪律（必须在主人真实存档上安全可反复执行）：
#   备份 store 若干项 + persistent 落盘字节；失败分支也必还原 + 读回核对。
#   ⚠️ persistent 每次赋值即落盘，内存备份救不了 → 另存文件字节。
# =============================================================================

init python:
    import os
    import time
    import traceback
    import copy
    import glob
    import io
    import re  # [2026-10-26] 断言过期修正用（下文 L653 起 re.search）

    _SRCH_ROOT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）"
    _SRCH_TOOLS = os.path.join(_SRCH_ROOT, "tools")
    _SRCH_FLAG = os.path.join(_SRCH_TOOLS, "_search_probe.flag")
    _SRCH_LOG = os.path.join(_SRCH_TOOLS, "_search_probe.log")
    _SRCH_PFILE = os.path.join(renpy.config.savedir, "persistent")

    def _trim_log(path, keep=25000):
        """字节级裁尾：只留最后 keep 字节（并丢掉前半行）。失败静默。"""
        try:
            with open(path, "rb") as f:
                f.seek(-keep, 2)
                tail = f.read()
            i = tail.find(b"\n")
            with open(path, "wb") as f:
                f.write(tail[i + 1:] if i >= 0 else tail)
        except Exception:
            pass

    def _srch_log_trim():
        _trim_log(_SRCH_LOG)

    _SRCH_LOG_CAP = 40000  # 字节；OC-2 预算 50,000 B，留 10K 余量

    def _srch_log(msg):
        try:
            try:
                if os.path.getsize(_SRCH_LOG) > _SRCH_LOG_CAP:
                    _srch_log_trim()
            except OSError:
                pass
            with open(_SRCH_LOG, "a", encoding="utf-8") as f:
                f.write("{} {}\n".format(time.strftime("%H:%M:%S"), msg))
        except Exception:
            pass

    _srch_enabled = os.path.exists(_SRCH_FLAG) or bool(os.environ.get("YYZA_SEARCH_PROBE"))
    if _srch_enabled:
        try:
            os.remove(_SRCH_FLAG)
        except Exception:
            pass
        # 🔴 2026-10-28 迁移：原用 `namemap["start"]` 重定向 + 依赖 `RENPY_SKIP_MAIN_MENU=1`
        #   让 common `_start` jump 到 start ⇒ 但该变量在本项目**无效**（判据 35mx 实证：
        #   主菜单照样等点击、label start 永不达）⇒ 本探针此前只打出「启用」标记、**断言段零运行**。
        #   现改为挂 `label splashscreen`（全项目唯一 boot 期确定执行入口），与另 12 个探针同款。
        #   ⛔ 不再改 namemap（改 start 的语义会与其它探针互相踩）。
        _srch_log("====== SEARCH_PROBE 启用（挂 splashscreen → _search_probe_label）======")
    else:
        _srch_log("SEARCH_PROBE 未启用 → 跳过（0 副作用）")

    # ---- 断言器：过则记 OK，不过则记 FAIL 并抛 ----
    def _srch_chk(cond, msg):
        if not cond:
            _srch_log("FAIL: " + msg)
            raise Exception("PROBE FAIL: " + msg)
        _srch_log("OK: " + msg)

    # ---- 备份/还原 ----
    _SRCH_STORE_KEYS = [
        "collected", "clue_order", "clue_meta", "pending_r_keys",
        "hellgate_ritual_step", "hellgate_ritual_done",
        "investigation_collected", "investigation_finishing", "investigation_closeup",
        "ambient_seen", "evidence_used_log", "selected_evidence", "layer",
        "investigation_unlocked_hotspots", "combine_flash", "evidence_use_flash",
        # 2026-09-28 补：块 10/11 会写这两项 → 必须纳入备份/还原，否则污染玩家存档
        "runtime_annotations", "ending_variant_log",
        # 2026-09-29 补：块 12 会调记忆重构巡检（写基线）→ 同样需还原
        "_mr_prev_available", "_rc_prev_available",
    ]

    def _srch_backup():
        _bak = {}
        _had = {}
        for k in _SRCH_STORE_KEYS:
            if hasattr(store, k):
                _bak[k] = copy.deepcopy(getattr(store, k))
                _had[k] = True
            else:
                _bak[k] = None
                _had[k] = False
        store._srch_bak = _bak
        store._srch_had = _had
        try:
            with open(_SRCH_PFILE, "rb") as f:
                store._srch_praw = f.read()
            _srch_log("落盘字节备份完成（{} 字节）".format(len(store._srch_praw)))
        except Exception as _e:
            store._srch_praw = None
            _srch_log("WARN: persistent 字节备份失败（{}）——继续".format(_e))
        _srch_log("store 备份完成（{} 项）".format(len(_SRCH_STORE_KEYS)))

    def _srch_restore():
        if not hasattr(store, "_srch_bak"):
            _srch_log("RESTORE 跳过：无备份")
            return False
        for k in _SRCH_STORE_KEYS:
            if store._srch_had.get(k):
                setattr(store, k, copy.deepcopy(store._srch_bak[k]))
            else:
                try:
                    del store.__dict__[k]
                except Exception:
                    pass
        # persistent 字节回灌（硬保险）
        if getattr(store, "_srch_praw", None) is not None:
            try:
                with open(_SRCH_PFILE, "wb") as f:
                    f.write(store._srch_praw)
            except Exception as _e:
                _srch_log("WARN: persistent 字节回灌失败（{}）".format(_e))
        # 读回核对（必须在删备份前）
        _bad = []
        for k in _SRCH_STORE_KEYS:
            if store._srch_had.get(k):
                if getattr(store, k, None) != store._srch_bak.get(k):
                    _bad.append(k)
        for k in ("_srch_bak", "_srch_had", "_srch_praw"):
            try:
                del store.__dict__[k]
            except Exception:
                pass
        if _bad:
            _srch_log("RESTORE 读回不一致 -> " + ", ".join(_bad))
            return False
        _srch_log("环境已还原（store {} 项 + persistent 字节，读回核对通过）".format(len(_SRCH_STORE_KEYS)))
        return True

    # ---- 辅助：把 EVIDENCE_CARDS 的 id 集合取出（供组合卡完整性检查）----
    def _srch_evidence_ids():
        try:
            return set(EVIDENCE_CARDS.keys())
        except Exception:
            return set()


label _search_probe_label:
    python:
        try:
            print("SEARCH_PROBE: label entered, enabled={}".format(_srch_enabled))
        except Exception:
            pass
        _srch_log("[标记] 标签被命中（enabled={}）".format(_srch_enabled))
        store._srch_rc = 0
        if _srch_enabled:
            _srch_backup()
            try:
                _srch_chk(True, "块 0 环境已备份，开始断言")

                # =========================================================
                # 块 1：INVESTIGATION_SITES 数据表完整性
                # =========================================================
                _sites = INVESTIGATION_SITES
                # 🔴 2026-10-07 修：数据里除 11 个现场外，另有顶层键 `ambient_anomaly`
                #   （B-★2 自发异常·site→文本 表，**非现场**）——原断言「==11」自 10-03 起 FAIL，
                #   **探针失效多日**（Bug#25 半修即因此漏网）。现认 12 键并把该表排除出逐站检查。
                _exp = {"hellgate", "ito_room", "hisae_room", "arima_room", "ossuary",
                        "raven_tower", "greenhouse", "rose_pergola", "storage",
                        "lake_boat", "makkato_room", "ambient_anomaly"}
                # 🔴 2026-10-28 修（**同一个坑第三次**）：原断言钉死「==12」。
                #   历史：`:208-211` 的注释自己记着「原断言==11 自 10-03 起 FAIL、探针失效多日」。
                #   现况：`investigation_sites.rpy` 已扩到 14 键（新增密室庄 explore 三站
                #   `estate_hall`／`estate_corridor`／`estate_chapel`，见看板 :23303）⇒ 钉死数又 FAIL。
                #   ⇒ 正解：**不钉死总数**，改判「11 个基线现场必须都在」＋「ambient_anomaly 在场」
                #     ＋「新增键必须过下面逐站检查」。⛔ 新增现场是合法功能扩张，不该判红；
                #     但**基线现场被删**必须判红（那才是真回归）。
                _srch_chk(_exp.issubset(set(_sites.keys())),
                        "块 1：11 基线现场＋ambient_anomaly 全部存在（缺失 {}）".format(
                            sorted(_exp - set(_sites.keys()))))
                _srch_chk(len(_sites) >= 12,
                        "块 1：现场表 ≥12 键（实得 {}，新增属合法扩张）".format(len(_sites)))
                _srch_chk(isinstance(_sites.get("ambient_anomaly"), dict)
                          and set(_sites["ambient_anomaly"]).issubset(set(_sites) - {"ambient_anomaly"}),
                        "块 1：ambient_anomaly 表键均为已定义现场")
                for _sid, _site in _sites.items():
                    if _sid == "ambient_anomaly":
                        continue
                    _srch_chk(bool(_site.get("cg")), "块 1：{} 有 cg".format(_sid))
                    _hs = _site.get("hotspots", [])
                    _srch_chk(len(_hs) > 0, "块 1：{} 有热点".format(_sid))
                    _ids = [h["id"] for h in _hs]
                    _srch_chk(len(_ids) == len(set(_ids)), "块 1：{} 热点 id 唯一".format(_sid))
                    _h_clues = set()
                    for _h in _hs:
                        _t = _h.get("type", "H")
                        # 🔴 2026-10-28 修：补 `R` 型。R 类与 H 类**同构**
                        #   （有 clue_id/title/text，走相同收集逻辑），实装 2026-10-10 已并入：
                        #   `systems/flags.rpy:771` `if hs.get("type") in ("H", "R"):`；
                        #   `:1332` 注释明写「原 if hs_type=="H": 不含 R 类 —— mk_jpbook（type="R"）
                        #   点击后无分支静默落空（不可达）」＋渲染层 screens.rpy 已加 elif R 分支。
                        #   ⇒ 探针此条一直是「合法的存量类型被判非法」，属断言过期。
                        _srch_chk(_t in ("H", "R", "ambient", "hidden_contradiction"),
                                "块 1：{}.{} 类型合法（{}）".format(_sid, _h["id"], _t))
                        if _t in ("H", "R"):
                            _srch_chk(_h.get("clue_id") and _h.get("title") and _h.get("text"),
                                    "块 1：{}.{} H 型有 clue/title/text".format(_sid, _h["id"]))
                            _h_clues.add(_h["clue_id"])
                        if _t == "ambient":
                            # 2026-10-07 修：补「重访专用」形态——`revisit_only:True` 的 ambient
                            #   文本在 `revisit_narration`（`narration` 恒为空），原断言未覆盖 → 旧 FAIL。
                            _srch_chk(bool(_h.get("narration") or _h.get("closeup")
                                           or (_h.get("revisit_only") and _h.get("revisit_narration"))),
                                    "块 1：{}.{} ambient 有 narration/closeup（或重访 narration）".format(_sid, _h["id"]))
                        if _t == "hidden_contradiction":
                            _srch_chk(_h.get("contradiction_id") and _h.get("week_lock"),
                                    "块 1：{}.{} 隐性矛盾有 id+week_lock".format(_sid, _h["id"]))
                        if "x" in _h and "y" in _h:
                            _srch_chk(0.0 <= _h["x"] <= 1.0 and 0.0 <= _h["y"] <= 1.0,
                                    "块 1：{}.{} 坐标在 0..1".format(_sid, _h["id"]))
                        for _ae in _h.get("accepts_evidence", []):
                            _srch_chk(bool(_ae.get("evidence_id")),
                                    "块 1：{}.{} accepts_evidence 有 evidence_id".format(_sid, _h["id"]))
                            _srch_chk(_ae.get("result_text") is not None,
                                    "块 1：{}.{} accepts 有 result_text".format(_sid, _h["id"]))
                    for _req in _site.get("required", []):
                        _srch_chk(_req in _h_clues,
                                "块 1：{}.required {} 必须由 H 热点投放（否则永不可集齐→卡死）".format(_sid, _req))
                _srch_chk(True, "块 1：11 现场热点契约全部合规")

                # =========================================================
                # 块 2：勘验收集逻辑
                # =========================================================
                reset_investigation("hellgate")
                collect_investigation_clue("hellgate", "H16", "断头台", "x")
                collect_investigation_clue("hellgate", "H16", "断头台", "x")  # 重复
                _srch_chk(has("H16"), "块 2：collect 后 has(H16)（幂等）")
                _srch_chk(investigation_complete("hellgate") is False, "块 2：缺 H18/H19 → 未完成")
                collect_investigation_clue("hellgate", "H18", "孔", "x")
                collect_investigation_clue("hellgate", "H19", "暗道", "x")
                _srch_chk(investigation_complete("hellgate") is True, "块 2：集齐 H16/H18/H19 → 完成")
                _srch_chk(investigation_complete("ossuary") is False, "块 2：free_mode 现场恒 False（不自动收束）")
                _srch_chk(investigation_complete("__no_such__") is True, "块 2：未知 site → True（容错）")

                # =========================================================
                # 块 3：物证使用
                # =========================================================
                store.hellgate_ritual_step = 0
                store.hellgate_ritual_done = False
                reset_investigation("hellgate")
                _ok, _txt = use_evidence_on_hotspot("hellgate", "hs_h18", "H18")
                _srch_chk(_ok and _txt, "块 3：hs_h18 接受 H18 → (True, text)")
                _ok2, _ = use_evidence_on_hotspot("hellgate", "hs_h16", "H16")
                _srch_chk(_ok2 and has("U_GUILLOTINE_ANGLE"), "块 3：hs_h16 用 H16 → 投放铡刀角度异常（result_clue）")
                _ok3, _txt3 = use_evidence_on_hotspot("hellgate", "hs_h16", "H16")
                _srch_chk(_ok3 and ("没有新的发现" in (_txt3 or "")),
                        "块 3：重复使用 → 极简提示（防重复）")
                _ok4, _txt4 = use_evidence_on_hotspot("hellgate", "hs_h18", "H16")
                _srch_chk((not _ok4) and _txt4 is None, "块 3：热点不接受该物证 → (False, None)")
                _srch_chk(hotspot_accepts_evidence(
                    {"accepts_evidence": [{"evidence_id": "H20"}]}, "H20"),
                    "块 3：hotspot_accepts_evidence 命中")
                _srch_chk(not hotspot_accepts_evidence(
                    {"accepts_evidence": [{"evidence_id": "H20"}]}, "H16"),
                    "块 3：hotspot_accepts_evidence 未命中")

                # =========================================================
                # 块 4：物证组合（现场洞察）
                # =========================================================
                _ev_ids = _srch_evidence_ids()
                for _k in EVIDENCE_COMBINATIONS:
                    for _e in _k:
                        _srch_chk(_e in _ev_ids,
                                "块 4：组合件 {} 必须在 EVIDENCE_CARDS 中".format(_e))
                _srch_chk(("H16", "H18") in EVIDENCE_COMBINATIONS, "块 4：H16+H18 组合表存在")
                _okc, _rid = try_combine_evidence("H16", "H18")
                _srch_chk(_okc and _rid == "V20" and has("V20"),
                        "块 4：组合 H16+H18 → V20 且已投放（2026-09-27 物证组合改 V## 前缀）")
                _okc2, _ = try_combine_evidence("H16", "H18")
                _srch_chk(not _okc2, "块 4：已组合过 → (False, None)（幂等）")
                _okc3, _ = try_combine_evidence("H16", "H99")
                _srch_chk(not _okc3, "块 4：未命中 → (False, None)（防穷举无声）")

                # =========================================================
                # 块 5：仪式三步（地狱之门）
                # =========================================================
                store.hellgate_ritual_step = 0
                store.hellgate_ritual_done = False
                _ritual_record_click("hellgate", "H16", "hs_h16")   # 顺序错：先断头台
                _srch_chk(store.hellgate_ritual_step == 0, "块 5：先断头台 → 重置为 0")
                _ritual_record_click("hellgate", "H18", "hs_h18")
                _srch_chk(store.hellgate_ritual_step == 1, "块 5：第一步（小孔）→ step=1")
                _ritual_record_click("hellgate", "H16", "hs_h16")
                _srch_chk(store.hellgate_ritual_step == 2, "块 5：第二步（断头台）→ step=2")
                _trig, _rtxt = _ritual_check_trigger("hellgate", "amb_gate_lock", "H20")
                _srch_chk(_trig and bool(_rtxt) and store.hellgate_ritual_done,
                        "块 5：第三步（H20@门锁）→ 触发仪式演出 + done=True")
                _trig2, _ = _ritual_check_trigger("hellgate", "amb_gate_lock", "H20")
                _srch_chk((not _trig2), "块 5：done 后不再触发")
                store.hellgate_ritual_step = 0
                store.hellgate_ritual_done = False
                _ritual_record_click("hellgate", "H18", "hs_h16")   # 错误热点
                _srch_chk(store.hellgate_ritual_step == 0, "块 5：错误热点不推进（严格绑定）")
                _ritual_record_click("ito_room", "H18", "hs_h18")
                _srch_chk(store.hellgate_ritual_step == 0, "块 5：非 hellgate 现场不记录")
                store.hellgate_ritual_done = True
                _ritual_reset("hellgate")
                _srch_chk(store.hellgate_ritual_done is True, "块 5：reset 不清 done（持久）")
                store.hellgate_ritual_done = False

                # =========================================================
                # 块 6：组合判定·层门
                # =========================================================
                for _r, _c in CLUE_COMBINATIONS.items():
                    for _h in _c.get("required", []):
                        _srch_chk(_h in CLUES_H_NEW,
                                "块 6：{} required {} 已在 CLUES_H_NEW 注册".format(_r, _h))
                    _srch_chk(bool(_c.get("title")) and bool(_c.get("text")) and bool(_c.get("hint")),
                            "块 6：{} 有 title/text/hint".format(_r))
                _srch_chk(set(LAYER_CONFIRMATION_GROUPS.keys()) == {1, 2, 3, 4, 5},
                        "块 6：层确认组覆盖 L1–L5")
                # 🔴 2026-10-28 修（断言基于**已知错误的前提**）：原断言「R08 同属 L3 与 L4」。
                #   实装 `data/clue_combinations.rpy:194` 已于 2026-10-10 **审计 C1 修正**：
                #   L3 从 ["R08"] 改为 ["R06","R07","R25"]，理由原文——
                #   「R08 是**第四层**的钥匙，不是第三层」「原值会让第三层整个塌掉」。
                #   依据：圣经 A.3 L2723／D.2 L2858／C.4.1（L3＝R06+R07(＋R25)；L4＝R08+R09+R10）。
                #   ⇒ 探针该条等于**在替一个已知错误把关**，必须改判：
                #     L3 与 L4 的钥匙集**不相交**，且各自与圣经一致。
                _srch_chk(set(LAYER_CONFIRMATION_GROUPS[3]) == {"R06", "R07", "R25"},
                        "块 6：L3 钥匙＝R06+R07+R25（审计 C1，R08 属 L4）")
                _srch_chk(("R08" not in LAYER_CONFIRMATION_GROUPS[3])
                          and ("R08" in LAYER_CONFIRMATION_GROUPS[4]),
                        "块 6：R08 仅属 L4，不属 L3（防第三层塌掉）")
                store.pending_r_keys = set()
                _srch_chk(check_layer_lock(1) is False, "块 6：L1 缺 R01 → 静默失败 False")
                # 🔴 2026-10-28 修：L1 已从 ["R01"] 补为 ["R01","R02"]（2026-10-10 卷 4 审计，
                #   依据圣经 C.4.1 L3912／D.2 L2855／§4.1 L8375 一致写成 R01+R02）。
                #   原探针只塞 R01 ⇒ 按新门槛当然 False ⇒ 判「集齐」必失败。改为塞齐两把。
                store.pending_r_keys = {"R01", "R02"}
                _srch_chk(check_layer_lock(1) is True, "块 6：L1 集齐（R01+R02）→ True")
                store.pending_r_keys = {"R01"}
                _srch_chk(check_layer_lock(1) is False, "块 6：L1 只 R01 缺 R02 → False（防退回旧门槛）")
                _srch_chk(check_layer_lock(99) is True, "块 6：无确认组的层 → True（容错）")
                # 🔴 2026-09-27 L2 门槛对齐检查：C.4.1 ＝ L1＋R05＋**R26**（game 原只 ["R05"]）
                store.collected = ["R05"]
                store.pending_r_keys = set()
                _srch_chk(check_layer_lock(2) is False, "块 6：L2 仅 R05 → False（缺 R26）")
                store.collected = ["R05", "R26"]
                store.pending_r_keys = set()
                _srch_chk(check_layer_lock(2) is True, "块 6：L2 R05＋R26 → True（对齐 C.4.1）")
                # ⭐ 2026-09-28 修订（原只记了一半）：check_layer_lock 的「一次性揭示」
                #    只遍历该层 LAYER_CONFIRMATION_GROUPS，且要求 r_cid ∈ CLUE_COMBINATIONS。
                #    两集合**互不相交** → 该揭示循环对现行 5 层**恒不触发**：
                #      · 层门钥匙（R01/R05/R08–R13/R26）不在 CLUE_COMBINATIONS；
                #      · 组合表钥匙（R14/R15/R16）不在任何层组。
                #    ⛔ 后者正是 2026-09-28 发现的缺陷：R15/R16 组合成功却永不揭示
                #       → P1 / 推理链 RC_L5_002·003 / E7「perfect」不可达。
                #       已在 flags.rpy 修复（attempt_combination 对非层门钥匙立即 add_clue）。
                _reveal_hit = [r for r in set(sum(LAYER_CONFIRMATION_GROUPS.values(), []))
                               if r in CLUE_COMBINATIONS]
                _srch_log("INFO: 层门钥匙中落在 CLUE_COMBINATIONS 者 = {} （该揭示循环覆盖率）"
                        .format(_reveal_hit))

                # 🔴 2026-09-28 新增断言：组合钥匙可达性（R14/R15/R16）
                #   非层门钥匙组合成功 → 立即揭示（进 collected）且返回值带 r_cid；
                #   层门钥匙的组合仍走 pending（静默），由 check_layer_lock 揭示。
                store.collected = []
                store.clue_order = []
                store.clue_meta = {}
                store.pending_r_keys = set()
                store.attempt_keys = set()
                store.attempt_log = []
                _r15_r = attempt_combination("H_奎因签名权", "H_奎因译名破绽")
                _srch_chk(_r15_r[0] is True and _r15_r[1] == "R15",
                        "块 6：组合 R15 → (True, 'R15', ...)（非层门钥匙立即揭示）")
                _srch_chk("R15" in store.collected, "块 6：组合后 R15 ∈ collected（可达）")
                _srch_chk("R15" in store.pending_r_keys,
                        "块 6：组合后 R15 亦入 pending（P0-3 语义保留）")
                _r16_r = attempt_combination("H_麦卡托之死", "H_继承顺位")
                _srch_chk(_r16_r[0] is True and _r16_r[1] == "R16",
                        "块 6：组合 R16 → (True, 'R16', ...)")
                _srch_chk("R16" in store.collected, "块 6：组合后 R16 ∈ collected（可达）")
                _r14_r = attempt_combination("H_咖啡馆不在场", "H_时间矛盾")
                _srch_chk(_r14_r[0] is True and _r14_r[1] == "R14",
                        "块 6：组合 R14 → (True, 'R14', ...)")
                _srch_chk("R14" in store.collected, "块 6：组合后 R14 ∈ collected（可达）")
                # 🔴 2026-09-28：双路文案一致性（防再度漂移）——R14/R15/R16 的
                #   组合件文案必须与注册表 CLUES 同句；否则玩家走不同路径会看到不同文本。
                for _rk in ("R14", "R15", "R16"):
                    _srch_chk(CLUE_COMBINATIONS[_rk]["text"] == CLUES[_rk]["text"],
                            "块 6：{} 组合件文案与注册表一致（防双路漂移）".format(_rk))
                # 两揭示路径互斥（结构性自检）：层门钥匙 ∩ 组合表钥匙 = ∅
                _srch_chk(all(not (_k in CLUE_COMBINATIONS) for _k in
                              set(sum(LAYER_CONFIRMATION_GROUPS.values(), []))),
                        "块 6：层门钥匙与组合表钥匙互斥（两揭示路径不重叠）")

                # =========================================================
                # 块 7：场景选择屏数据
                # =========================================================
                _srch_chk("d1" in INVESTIGATION_MAP and "d6" in INVESTIGATION_MAP,
                        "块 7：INVESTIGATION_MAP 含 d1/d6")
                # 2026-10-07 修：`portrait_hall`（肖像廊）按《日中自由调查窗_设计规格》§2.1c
                #   **无勘验屏站点**（重访走"现象层重读旁白"）→ 豁免"必须是现场"这条。
                #   ⛔ 卡 id 与 site 键命名不一致（flags.rpy:687 `_SITE_TO_MAP_ID`）：
                #     storage→storage_room、lake_boat→lakeboat；portrait_hall 无站点。
                # 🔴 2026-10-28 补：`agency`（木更津侦探社）＝**纯回看段，无勘验屏站点**，
                #   与 portrait_hall 同类。依据 `investigation_map.rpy` 该条 `complete_check:
                #   "has('H_NONE')"` 的注释「纯回看段无收集物」＋看板 :13145「A-2 甲方案：
                #   search_agency 由『雨夜自造待机』改为原作场面『有据回看』（主人 m02843 2026-10-11）」。
                #   ⇒ 它合法地不在 INVESTIGATION_SITES 里，必须进豁免集，否则被误判「指向未定义现场」。
                _noscreen7 = {"portrait_hall", "storage_room", "lakeboat", "agency"}
                for _day, _locs in INVESTIGATION_MAP.items():
                    for _loc in _locs:
                        _srch_chk(_loc["id"] in INVESTIGATION_SITES or _loc["id"] in _noscreen7,
                                "块 7：{}.{} 指向已定义现场".format(_day, _loc["id"]))
                        _srch_chk(bool(_loc.get("jump_label")),
                                "块 7：{}.{} 有 jump_label".format(_day, _loc["id"]))
                        _eval_investigation_condition(_loc.get("unlock_condition"))
                        _eval_investigation_condition(_loc.get("complete_check"))
                        _srch_chk(renpy.game.script.namemap.get(_loc["jump_label"]) is not None,
                                "块 7：jump_label {} 已定义".format(_loc["jump_label"]))
                _common_ids = [c["id"] for c in INVESTIGATION_MAP_COMMON]
                _srch_chk("notebook" in _common_ids and "leave" in _common_ids,
                        "块 7：通用项含 notebook/leave")
                _locs_d1 = get_investigation_locations("d1")
                # 🔴 2026-10-28 修（**同「钉死总数」坑**）：原断言「d1 返回 3 项」。
                #   d1 已增至 4 项（新增 `agency` 木更津侦探社纯回看段，看板 :13145 主人 m02843）。
                #   ⇒ 改判「≥3 项且每项都带 unlocked/completed 状态位」——⛔ 不钉死条目数；
                #     但**每项必须有状态位**这条硬要求保留（那是选择屏渲染的前提）。
                _srch_chk(len(_locs_d1) >= 3 and all("unlocked" in l and "completed" in l for l in _locs_d1),
                        "块 7：get_investigation_locations('d1') 返回 ≥3 项且均含状态位（实得 {}）".format(len(_locs_d1)))

                # =========================================================
                # 块 8：接线孤儿（每个现场都要有 start_investigation 调用点）
                # =========================================================
                _srctext = ""
                for _p in glob.glob(os.path.join(renpy.config.gamedir, "script", "*.rpy")):
                    try:
                        with open(_p, encoding="utf-8") as _f:
                            _srctext += _f.read()
                    except Exception:
                        pass
                for _sid in INVESTIGATION_SITES:
                    if _sid == "ambient_anomaly":
                        continue   # 2026-10-07：非现场（B-★2 自发异常表），无勘验屏调用点
                    # 🔴 2026-10-28 补豁免：`estate_*` 三站属**密室庄探索系统**，
                    #   由 `data/estate_map.rpy:211-213` 的 `{"hall":"estate_hall", …}` 映射消费，
                    #   ⛔ 不经 `start_investigation()`（那套是野户村勘验屏）。
                    #   两套玩法共用数据表但入口不同 ⇒ 判「孤儿」是前提错误。
                    #   （依据：看板 :23303「investigation_sites.rpy 新增三站」＋ estate_map.rpy 映射实证）
                    if _sid.startswith("estate_"):
                        continue
                    _srch_chk(('start_investigation("%s")' % _sid) in _srctext,
                            "块 8：现场 {} 有 start_investigation 调用点（无孤儿）".format(_sid))

                # =========================================================
                # 块 9：收束接口
                # =========================================================
                store.investigation_finishing = {}
                reset_investigation("hellgate")
                collect_investigation_clue("hellgate", "H16", "t", "x")
                collect_investigation_clue("hellgate", "H18", "t", "x")
                collect_investigation_clue("hellgate", "H19", "t", "x")
                _srch_chk(store.investigation_finishing.get("hellgate") is True,
                        "块 9：集齐 required → investigation_finishing 置位（收束过渡）")
                store.investigation_finishing = {}
                force_investigation_finishing("hellgate")
                _srch_chk(store.investigation_finishing.get("hellgate") is True,
                        "块 9：force_investigation_finishing 兜底置位")
                store.investigation_closeup = {"site": "hellgate", "image": "x", "caption": "y"}
                close_investigation_closeup()
                _srch_chk(store.investigation_closeup is None, "块 9：close_investigation_closeup 清空特写")

                # =========================================================
                # 块 10：R15/R16 修复的端到端连锁（2026-09-28 新增）
                #   验证修复后：组合 → collected → 推理链可完成 → collect=100 可达
                #   （修复前：R15/R16 永不入 collected → 两链不可完成 → perfect 不可达）
                # =========================================================
                store.collected = []
                store.clue_order = []
                store.clue_meta = {}
                store.pending_r_keys = set()
                store.attempt_keys = set()
                store.attempt_log = []
                for _h in ("H_奎因签名权", "H_奎因译名破绽", "H_麦卡托之死",
                           "H_继承顺位", "H_咖啡馆不在场", "H_时间矛盾"):
                    store.collected.append(_h)
                attempt_combination("H_奎因签名权", "H_奎因译名破绽")
                attempt_combination("H_麦卡托之死", "H_继承顺位")
                attempt_combination("H_咖啡馆不在场", "H_时间矛盾")
                _srch_chk(all(_c in store.collected for _c in ("R14", "R15", "R16")),
                        "块 10：三把组合钥匙全部入 collected（R14/R15/R16）")
                # 补齐推理链其余前置，只验「R15/R16 到位后链能否完成」
                for _c in ("R08", "U03", "R11", "R12"):
                    if _c not in store.collected:
                        store.collected.append(_c)
                store.completed_reasoning_chains = set()
                store.reasoning_chain_attempts = {}
                _old_trc = int(getattr(persistent, "total_reasoning_chains_completed", 0) or 0)
                _rc2 = rc_try_complete("RC_L5_002", ["R08", "R15", "U03"])
                _srch_chk(_rc2.get("success") is True,
                        "块 10：RC_L5_002 可完成（需 R15）—— 修复前不可达")
                _rc3 = rc_try_complete("RC_L5_003", ["R11", "R12", "R16"])
                _srch_chk(_rc3.get("success") is True,
                        "块 10：RC_L5_003 可完成（需 R16）—— 修复前不可达")
                persistent.total_reasoning_chains_completed = _old_trc
                # collect=100 可达（E7「perfect」的前提）
                store.completed_reasoning_chains = set(REASONING_CHAINS.keys())
                store.hidden_contradictions_caught = set(HIDDEN_CONTRADICTIONS.keys())
                store.trust_kazuki = 80
                _p10 = ending_profile()
                _srch_chk(_p10.get("collect") >= 100, "块 10：collect 可达 100（E7 perfect 前提）")
                _srch_chk(ending_variant(7) == "perfect", "块 10：E7「perfect」变体可达")

                # =========================================================
                # 块 11：P 系列可达性（2026-09-28 新增）
                #   逐条设置条件 → 断言 ending_variant() 命中正确 key；
                #   并断言 9 个反结局 label 存在（epilogue 的 call 目标）。
                #   🔴 立此断言之由：P1 曾因条件 R16 不可获得而全链断裂。
                # =========================================================
                # ⛔ p12_anti_ending 已于 2026-09-29 回退（圣经《支线价值表》「P12 ｜ 假设数 4 ｜ ✗ 建议不做」）
                for _lb in ("p1_anti_ending", "p2_anti_ending", "p5_anti_ending",
                            "p7_anti_ending", "p8_anti_ending", "p9_anti_ending",
                            "p11_anti_ending"):
                    _srch_chk(renpy.game.script.namemap.get(_lb) is not None,
                            "块 11：label {} 存在（可被 call）".format(_lb))

                def _p_setv(_flags, _layer):
                    store.collected = list(_flags)
                    store.clue_order = []
                    store.clue_meta = {}
                    store.pending_r_keys = set()
                    store.attempt_keys = set()
                    store.attempt_log = []
                    store.completed_reasoning_chains = set()
                    store.hidden_contradictions_caught = set()
                    store.trust_kazuki = 50      # <65 → doubt，不与 P 变体竞争
                    # 🔴 2026-10-07 修：E4 判定（ending_profile.rpy:131）自 09-29 起
                    #   加「并列解答追记统一二周目开放」——week_count<2 一律 return "trust"，
                    #   而探针未设 week_count（默认 1）→ P4 断言长期 FAIL（块 11 唯一漏网）。
                    store.week_count = 2
                    store.layer = _layer

                _p_setv(["R16", "R14"], 5)
                _srch_chk(ending_variant(5) == "p1", "块 11：P1 条件(R16+R14) → 变体 p1")
                _p_setv(["H31", "R19"], 5)
                _srch_chk(ending_variant(5) == "p2", "块 11：P2 条件(H31+R19) → 变体 p2")
                _p_setv(["U51", "U52"], 5)
                _srch_chk(ending_variant(5) == "p5", "块 11：P5 条件(U51+U52) → 变体 p5")
                _p_setv(["H22", "H23", "R02", "U11"], 5)
                _srch_chk(ending_variant(5) != "p10", "块 11：P10 待核，不进入运行时变体")
                _p_setv(["H29", "R03"], 5)
                _srch_chk(ending_variant(5) == "p9", "块 11：P9 条件(H29+R03) → 变体 p9")
                _p_setv(["R02", "H10"], 5)
                _srch_chk(ending_variant(5) == "p8", "块 11：P8 条件(R02+H10) → 变体 p8")
                # 🔴 2026-09-29 回退 P12 —— 改为**反向断言**：条件满足时不再命中 p12（回退前会命中）
                _p_setv(["H14", "H08"], 5)
                _srch_chk(ending_variant(5) != "p12",
                        "块 11：P12 已回退 —— 条件(H14+H08)满足时**不再**命中 p12")
                _p_setv(["H10", "R19"], 4)
                _srch_chk(ending_variant(4) == "p4", "块 11：P4 条件(H10+R19) → E4 变体 p4")
                # 优先级互斥（ending_profile：E5 = p1 > p2 > p5 > p10 > doubt）
                _p_setv(["R16", "R14", "H31", "R19", "U51", "U52"], 5)
                _srch_chk(ending_variant(5) == "p1",
                        "块 11：P1/P2/P5 条件同时满足 → 优先级命中 p1（互斥）")
                # P7：U 全集齐 → has_all_unresolved() True
                _p_setv([_c for _c in CLUES_U
                         if _c.startswith("U") and _c not in ("U51", "U52")
                         and not (20 <= int(_c[1:]) <= 50)], 5)
                _srch_chk(has_all_unresolved() is True,
                        "块 11：P7 条件（U 全集齐）→ has_all_unresolved() True")
                # P11：U04+U05+U06 且 layer >= 5
                _p_setv(["U04", "U05", "U06"], 5)
                _srch_chk(has("U04") and has("U05") and has("U06") and current_layer() >= 5,
                        "块 11：P11 条件(U04+U05+U06 且 layer>=5) 成立")
                # P10 已降级为待核，组合同时满足时也不生成P10追记。
                _p_setv(["R16", "R14", "H22", "H23", "R02", "U11"], 5)
                store.runtime_annotations = {}
                store.ending_variant_log = {}
                _vk_fix = ending_apply_variant(5)
                _srch_chk(_vk_fix == "p1", "块 11：P1 主变体仍优先")
                _ra = getattr(store, "runtime_annotations", {}) or {}
                _srch_chk(len(_ra.get("R16", []) or []) >= 1, "块 11：P1 追记已写入（R16 条目）")
                _srch_chk(len(_ra.get("R02", []) or []) == 0, "块 11：P10 待核，不写入R02追记")
                # 反向用例：trust 流应仍「不追加任何追记」
                #   ⚠️ 必须**清空 collected** —— 否则 R16+R14 会命中 p1，根本走不到 trust 分支
                #      （首版即因此误报 FAIL：测的是 p1 分支而非 trust 流）
                _p_setv([], 5)
                store.trust_kazuki = 70          # >=65 → trust 流
                store.runtime_annotations = {}
                store.ending_variant_log = {}
                _vk_tr = ending_apply_variant(5)
                _srch_chk(_vk_tr == "trust", "块 11：trust 流 → 变体 key＝trust")
                _srch_chk(len(getattr(store, "runtime_annotations", {}) or {}) == 0,
                        "块 11：trust 流不追加任何追记（维持原文案）")

                # =========================================================
                # 块 12：M6b 记忆重构「正常路径」验证（2026-09-29 新增）
                #   补 L4 覆盖缺口 —— 此前仅调试直达入口（_mr_playtest_helper），
                #   正常链路由 epilogue 的 mr_trigger_W2 驱动，从未 runtime 验证。
                # =========================================================
                for _lb in ("mr_trigger_L3", "mr_trigger_L4", "mr_trigger_L5", "mr_trigger_W2"):
                    _srch_chk(renpy.game.script.namemap.get(_lb) is not None,
                            "块 12：触发 label {} 存在".format(_lb))
                _mf = getattr(store, "mr_check_all_newly_available", None)
                _srch_chk(callable(_mf), "块 12：mr_check_all_newly_available 可调用（巡检唯一判定入口）")
                _srch_chk(isinstance(_mf(), int),
                        "块 12：巡检返回 int（0＝无新增；三重门控由引擎内部把关）")
                _scn = getattr(store, "MEMORY_SCENARIOS", None)
                # 🔴 2026-10-07 修：看板 §3 记「MR 场景 13 个＝6 原始＋7 重审证成」——
                #   探针原断言「==5」是 09-29 旧值（当时仅 5 主线场景），10 月新增 8 个
                #   retrial 场景后长期 FAIL。13＝设计定稿，非误增。
                _srch_chk(isinstance(_scn, dict) and len(_scn) >= 13,
                        "块 12：MEMORY_SCENARIOS 共 13 场景（实得 {}）".format(len(_scn) if _scn else 0))
                # 🔴 2026-10-28：上一条 `>=` 只保「不缩水」；下面保「基线样本还在」。
                #   ⛔ 两者缺一不可：`>=` 挡不住「删了 A 加了 B」。
                _srch_chk(set(["MR_L1_001", "MR_L3_001", "MR_L5_001"]) <= set(_scn), "_scn：基线样本仍在")
                _srch_chk({"MR_L1_001", "MR_L3_001", "MR_L4_001", "MR_L5_001", "MR_W2_001"} <= set(_scn),
                        "块 12：5 个主线场景仍在（MR_L1/L3/L4/L5/W2_001）")
                for _api in ("mr_open_panel", "mr_fragment_lines", "mr_submit_seq", "mr_requirements_met"):
                    _srch_chk(callable(getattr(store, _api, None)),
                            "块 12：判定／UI API {} 可调用".format(_api))
                _epi_src12 = io.open(os.path.join(renpy.config.gamedir, "script", "epilogue.rpy"),
                                     encoding="utf-8").read()
                _srch_chk(_epi_src12.count("call mr_trigger_W2") == 1,
                        "块 12：epilogue 调用 mr_trigger_W2 恰 1 处（＝正常路径接线）")
                _srch_chk(0 <= _epi_src12.find("# [R13]") < _epi_src12.find("set_layer(5)")
                          < _epi_src12.find("call mr_trigger_W2"),
                        "块 12：epilogue 顺序 R13 挂载 < set_layer(5) < mr_trigger_W2")

                # =========================================================
                # 块 13：E6 收据数据源（三周目 reject → 收据厚度）（2026-09-29 新增）
                # =========================================================
                _srch_chk("R23" in CLUES, "块 13：R23 已注册（收据数据源）")
                _srch_chk(_epi_src12.count('add_clue("R23"') == 1, "块 13：R23 挂点唯一（epilogue）")
                _srch_chk("rejected_count = rejected_count + 1" in _epi_src12,
                        "块 13：reject 分支有 rejected_count 累积（＝收据厚度）")
                _srch_chk(renpy.game.script.namemap.get("ch3_world_break") is not None,
                        "块 13：ch3_world_break（reject 去向）存在")
                _srch_chk(hasattr(store, "ENDING_SECRET_MANOR"),
                        "块 13：E6 终局文案常量 ENDING_SECRET_MANOR 存在")
                # [2026-10-26 修 · 断言过期] 实装于 2026-10-25 05:59 改为 `getattr(store, "week_count", 1)`
                #   （兼容旧存档／跳章时临时布尔未同步，见 docs/02_系统设计/L5结局门控_P13_E5角色互换_设计方案_20261015.md）
                #   探针写于 2026-10-16 11:29、未同步 ⇒ 一跑即假红。改断言为**语义等价的正则**：
                #   既认裸属性 `store.week_count`，也认 `getattr(store, "week_count", 默认值)` 形态。
                _srch_chk(re.search(r'if\s+(?:getattr\(\s*store\s*,\s*"week_count"\s*,[^)]*\)|store\.week_count)\s*>=\s*3\s*:', _epi_src12) is not None,
                        "块 13：reject 选项门控 ＝ week_count >= 3（三周目专属）")

                # =========================================================
                # 块 14：Q11 挂点与前置链（2026-09-29 新增）
                # =========================================================
                # ⚠️ 查证：Q 类是「**无注册表的自由类别**」（`clues.rpy` 只有 CLUES_H／R／U，**无 CLUES_Q**）——
                #   Q11 靠 `add_clue` **自带 title/text** 落账；全库无 `has("Q11")` 引用 ⇒ 不影响 check_rpy C-06。
                #   ⛔ 若将来写 `has("Q11")` 或不带 title/text 调用 → 会触发 C-06／手帐占位，此处留 INFO 记录。
                _srch_log("INFO: 块 14 —— Q11 不在 CLUES 注册表（Q 类无注册表，属已知设计；且无 has() 引用）")
                _d8_src = io.open(os.path.join(renpy.config.gamedir, "script", "d8_l4_reveal.rpy"),
                                  encoding="utf-8").read()
                _srch_chk(_d8_src.count('add_clue("Q11"') == 1, "块 14：Q11 挂点唯一（d8_l4_reveal）")
                _srch_chk('add_clue("Q11", title=' in _d8_src,
                        "块 14：Q11 挂点**自带 title/text**（无注册表时必需，否则手帐显占位）")
                _srch_chk(_d8_src.count('add_clue("R22"') == 1, "块 14：R22 挂点唯一")
                _srch_chk(_d8_src.find('add_clue("Q11"') < _d8_src.find('add_clue("R22"'),
                        "块 14：Q11 挂载先于 R22（R22 注释声明「需 Q11 已持有」）")
                _srch_chk("H32" in CLUES and "H10" in CLUES,
                        "块 14：Q11 前置 H32／H10 均已注册")

                # =========================================================
                # 块 15：重访防线（2026-10-07 新增 · 承 Bug#25「修复只做一半」）
                # =========================================================
                # 🔴 病根：Bug#25 把四个重访 label 改成「简短过渡＋勘验屏」（《日中自由调查窗_
                #   设计规格_20261010》§2.1c），但 `data/investigation_map.rpy` 的 jump_label
                #   若仍指**主线 label**，跨日重访就会整段重放主线演出（＝Bug#25 复发），
                #   且重访 label 变死码（2026-10-07 实测：入殓所卡正是如此）。
                #   本块两向兜底：① 地图不得指主线段 ② 重访 label 本体不得 jump 主线段、须有承接。
                import re as _re15
                #   ⛔ 卡 id（地图键）≠ site 键（flags.rpy:687 `_SITE_TO_MAP_ID`：storage→storage_room）
                _REVISIT = [
                    ("storage_room",  "search_storage_room",   "d3_storage",     "d3_amine.rpy"),
                    ("ossuary",       "search_ossuary_window", "search_ossuary", "d4_sizuma.rpy"),
                    ("lakeboat",      "search_lakeboat",       "ch2_lake_scene", "d5_makkato.rpy"),
                    ("portrait_hall", "search_portrait_hall",  "d2_portraits",   "d2_encounter.rpy"),
                ]
                _mainlines = set(_x[2] for _x in _REVISIT)
                # ① 地图任何卡的 jump_label 都不得指向主线 label
                _bad15 = []
                for _d, _locs in INVESTIGATION_MAP.items():
                    for _loc in _locs:
                        if _loc.get("jump_label") in _mainlines:
                            _bad15.append("{}·{}→{}".format(_d, _loc.get("id"), _loc.get("jump_label")))
                _srch_chk(not _bad15,
                        "块 15：地图 jump_label 无指向主线 label（违例 {}）".format(_bad15))
                # ② 四类「重访对应」的卡必须全部指向重访版 label
                for _key, _win, _main, _f in _REVISIT:
                    _vals = [_loc.get("jump_label") for _d, _locs in INVESTIGATION_MAP.items()
                             for _loc in _locs if _loc.get("id") == _key]
                    _srch_chk(bool(_vals) and all(_v == _win for _v in _vals),
                            "块 15：地图 id={} 的卡须全指重访版 {}（现={}）".format(_key, _win, _vals))
                    _srch_chk(renpy.game.script.namemap.get(_win) is not None,
                            "块 15：重访 label {} 已定义".format(_win))
                # ③ 重访 label 本体：不得 jump 主线段；须含勘验屏或旁白承接（注释行不计）
                for _key, _win, _main, _f in _REVISIT:
                    _s15 = io.open(os.path.join(renpy.config.gamedir, "script", _f),
                                   encoding="utf-8").read()
                    _m15 = _re15.search(r'^label\s+' + _win + r'\s*:(.*?)(?=^label\s|\Z)',
                                        _s15, _re15.M | _re15.S)
                    _body15 = _m15.group(1) if _m15 else ""
                    _code15 = "\n".join(_l for _l in _body15.splitlines()
                                        if not _l.strip().startswith("#"))
                    _srch_chk(bool(_m15) and ("jump " + _main) not in _code15,
                            "块 15：{} 本体不得 jump 主线段 {}".format(_win, _main))
                    _srch_chk(("start_investigation(" in _code15) or ("（" in _code15),
                            "块 15：{} 含勘验屏/旁白承接".format(_win))

                _srch_log("====== PROBE ALL PASS ======")
            except Exception as _e:
                _srch_log("EXCEPTION: {!r}".format(_e))
                _srch_log(traceback.format_exc())
                store._srch_rc = 1
            try:
                _srch_restore()
            except Exception as _e:
                _srch_log("RESTORE 异常: {!r}".format(_e))
                store._srch_rc = 1
        else:
            _srch_log("未启用 → 0 副作用退出")

    python:
        renpy.quit(status=store._srch_rc)
