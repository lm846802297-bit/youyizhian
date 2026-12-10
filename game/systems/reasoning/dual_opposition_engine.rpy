## ============================================================
## 双对抗判定引擎（P1-2 · 6.0 批次2 首件必做）
## 2026-09-30 落地
## ============================================================
## 定位（P1-2 设计规格 §7.1 第 1 项）：
##   推理剧场内新增一层「质疑—反击—再驳—落幕」的对抗层，
##   以 4 拍演出（木更津陈词→麦卡托驳斥→木更津再驳→侦探终审）
##   承载 P1-5 假高潮（三伪证结构）与玩家反驳入口。
##
## 🔴 架构原则：外挂式，不改动 rc_try_complete（P0-2 推理链判定）
##   · rc_try_complete 的输入输出契约保持原样（success/conclusion/
##     reward_clue/reward_exp/linked_cards）——已验证的推理链主路径
##     （rc_is_available / rc_available_ids / rc_pending_count /
##     rc_try_complete）一律不动。
##   · 双对抗是一条**平行的判定轨道**：链是否完成仍由 rc_try_complete
##     决定；双对抗只决定「完成之后的演出形态」。
##   · 判定引擎纯数据驱动：所有拍次文本、角色、证据引用、玩家反驳
##     候选均取自 data/dual_opposition_data.rpy 的 DUAL_OPPOSITIONS，
##     引擎不做任何硬编码分支（新增一场只需加一条数据）。
##
## ⚠ 边界与开关（可回滚）
##   · DUAL_OPPOSITION_ENABLED = False → 引擎一律报「未启用」，
##     UI 走原有单层结论展示；rc_try_complete 不受任何影响。
##   · DO_STAGE 状态为 store 级（default 对象），不参与任何线索计数、
##     不写入 completed_reasoning_chains —— 因此禁用后无需清理，
##     状态自然失效（下次 do_reset 归零）。
##   · do_reset() 幂等：跨层推进 / 剧本分支回滚时调用即可复位。
##
## 状态机（4 拍）
##   beat 1 A 陈词（自动播放）
##   beat 2 B 驳斥（自动播放）→ 此后进 player_rebuttal（玩家从 2 候选中选 1）
##   beat 3 A 再驳（选出正确反驳后才推进）
##   beat 4 侦探终审（自动播放，终态）
##   player_rebuttal 选错 → 静默拒绝（不指出错因）+ attempts 计数；
##   选对 → 推进到拍 3。⛔ 绝不因选错而重置进度或泄漏答案（零剧透）。
##
## Ren'Py 8.5.3 注意（MEMORY §三17）
##   · store 级状态一律用 default 对象（跨存档惰性初始化）。
##   · ⛔ 不在 default 初始化时立即求值 init-python 期数据：
##     init python 块内的 DUAL_OPPOSITIONS/DO_STAGES 在 init 期尚不可
##     被 store 访问 —— 故用 _do_ensure() 惰性取表并缓存到 store。
##   · ⛔ init python 内**不**对 store 变量做裸赋值（用 default 对象）。
## ============================================================


## ---- 总开关（False → 全套双对抗失效，UI 回退单层结论展示）----
default DUAL_OPPOSITION_ENABLED = True

## ---- 拍数常量（P1-2 §4.1：4 拍，总时长 90-120 秒）----
default DO_TOTAL_BEATS = 4

## ---- 双对抗状态（store 级，随存档；⛔ 不碰线索计数/推理链集合）----
## 结构：{ pid: {"stage": <拍编号|None>, "attempts": <反驳尝试次数>,
##              "shown": <已播放拍编号列表>, "rebuttal_passed": bool} }
default DO_STAGES = {}

init python:

    # ==========================================================
    # 惰性取表（规避 init 期数据不可达；仅首次求值，之后走缓存）
    # ==========================================================
    def do_ensure():
        # ⚠ DO_STAGES 为 default 对象：只能通过**原地修改**（setdefault/
        #   update）；⛔ 函数内不可对 store 变量裸赋值（会变局部变量）。
        if "_tables" not in DO_STAGES:
            DO_STAGES["_tables"] = DUAL_OPPOSITIONS
        if "_stage_index" not in DO_STAGES:
            DO_STAGES["_stage_index"] = {}
            for _pid, _v in DO_STAGES["_tables"].items():
                _beats = _v.get("beats", [])
                DO_STAGES["_stage_index"][_pid] = dict(
                    enumerate(_beats, 1))
        return DO_STAGES["_tables"]

    def do_tables():
        do_ensure()
        return DO_STAGES["_tables"]

    def do_stage_index():
        do_ensure()
        return DO_STAGES["_stage_index"]

    def do_has(pid):
        """该 pilot 是否定义了双对抗（数据存在性）。"""
        do_ensure()
        return pid in do_tables()

    def is_active(pid):
        """该 pilot 双对抗是否**真正启用**（开关 ∧ 数据存在）。
        UI 与剧本挂点统一走此函数做门控。"""
        if not DUAL_OPPOSITION_ENABLED:
            return False
        return do_has(pid)

    # ==========================================================
    # 状态初始化 / 复位（幂等）
    # ==========================================================
    def do_init(pid, force=False):
        """为某 pilot 初始化双对抗状态。
        force=True 时强制归零（跨层推进 / 分支回滚用）。
        幂等：已存在且非 force 时不动。"""
        if not do_has(pid):
            return False
        if force:
            DO_STAGES[pid] = {"stage": 1, "attempts": 0,
                              "shown": [], "rebuttal_passed": False}
        else:
            DO_STAGES.setdefault(pid, {"stage": 1, "attempts": 0,
                                       "shown": [],
                                       "rebuttal_passed": False})
        return True

    def do_reset(pid=None):
        """复位某个 pilot 的双对抗状态。pid=None 表示全部复位。幂等。"""
        if pid is None:
            # 仅清除 pilot 条目，保留内部缓存键
            for k in list(DO_STAGES.keys()):
                if not k.startswith("_"):
                    DO_STAGES.pop(k, None)
            return True
        DO_STAGES.pop(pid, None)
        return True

    # ==========================================================
    # 只读接口（UI 与剧本挂点使用）
    # ==========================================================
    def do_stage_info(pid):
        """返回 {"stage": int|None, "attempts": int, "shown": list}；
        未初始化返回 None（UI 据此判断是否该走双对抗轨道）。"""
        if pid not in DO_STAGES:
            return None
        st = DO_STAGES[pid]
        return {"stage": st["stage"],
                "attempts": st["attempts"],
                "shown": list(st["shown"])}

    def do_snap(pid):
        """当前拍的完整演出快照；拍越界返回 None。
        每拍 dict 额外附带 "index"（拍编号）与 "beat_type"。
        ⛔ 返回的是浅拷贝，UI 改动不会污染 store 状态。"""
        st = DO_STAGES.get(pid)
        if st is None or st["stage"] is None:
            return None
        return do_get_beat(pid, st["stage"])

    def do_get_beat(pid, n):
        """按拍编号取该拍快照（不触碰 stage / shown，纯只读）。
        供 UI 回看历史拍（拍 1、2、3、4 都要能渲染）；
        拍越界或数据缺失返回 None。
        ⛔ 返回浅拷贝，UI 改动不会污染 store 状态。"""
        st = DO_STAGES.get(pid)
        if st is None:
            return None
        beats = do_stage_index().get(pid, {})
        b = beats.get(n)
        if b is None:
            return None
        out = dict(b)
        out["index"] = n
        return out

    def do_beat_count(pid):
        """该 pilot 的拍数（供 UI 遍历渲染）。无数据返回 0。"""
        return len(do_stage_index().get(pid, {}))

    def do_beat_number(pid):
        """下一个待渲染的拍编号；未初始化/已完成返回 None。
        UI 用此判断「该播哪一拍」。"""
        st = DO_STAGES.get(pid)
        if st is None:
            return None
        if st["stage"] is None:
            return None
        # 若该拍已播完且是最后一拍 → 无下一拍
        if st["shown"] and st["shown"][-1] == st["stage"] \
                and st["stage"] >= DO_TOTAL_BEATS:
            return None
        return st["stage"]

    def do_is_completed(pid):
        """双对抗演出是否已播完 4 拍（终态）。"""
        st = DO_STAGES.get(pid)
        if st is None:
            return False
        return st["stage"] is None and len(st["shown"]) >= DO_TOTAL_BEATS

    def do_is_at_rebuttal(pid):
        """当前是否处于「玩家反驳」窗口（拍 2 已播完、拍 3 待解锁）。
        ⭐ 这是玩家反驳机制的入口门控。"""
        st = DO_STAGES.get(pid)
        if st is None or st["stage"] != 3:
            return False
        return 2 in st["shown"]

    # ==========================================================
    # 推进（自动播放的拍）
    # ==========================================================
    def do_play_next(pid):
        """推进一拍。返回当前拍快照（供 UI 渲染）；无下一拍返回 None。

        规则：
        · 拍 1→2→3 正常推进；
        · 拍 2 播完后停在「玩家反驳」窗口（stage=3 但不推进到拍 3），
          必须由 do_submit_rebuttal 显式推进；
        · 拍 3 推进到拍 4 后再播完拍 4 → 终态（stage=None）。
        ⛔ 本函数不改动任何线索状态、不写 completed_reasoning_chains。
        """
        if not is_active(pid):
            return None
        if pid not in DO_STAGES:
            return None
        st = DO_STAGES[pid]
        if st["stage"] is None:
            return None

        n = st["stage"]

        # ⛔ 进入拍 3 前必须先通过玩家反驳；未通过则不推进、返回 None
        #    （由 do_submit_rebuttal → do_advance_after_rebuttal 驱动）
        if n == 3 and not st.get("rebuttal_passed", False):
            return None

        snap = do_snap(pid)
        if snap is None:
            return None

        # ⛔ 拍 3 由 do_advance_after_rebuttal 负责追加 shown ——
        #    本函数不追加，否则 UI 会把拍 3 渲染两次。
        if n != 3:
            st["shown"].append(n)

        # 拍 2 播完 → 停在反驳窗口，交给玩家
        if n == 2:
            st["stage"] = 3
            return snap

        # 正常推进
        st["stage"] = n + 1 if n < DO_TOTAL_BEATS else None
        return snap

    # ==========================================================
    # ⭐ 玩家反驳（P1-2 §7.1 第 2 项：机制定义）
    # ==========================================================
    def do_submit_rebuttal(pid, choice_id):
        """提交玩家反驳候选。

        返回 dict：
          {"accepted": bool,        # 是否选出击中漏洞的那条
           "count": int,            # 本次反驳尝试计数（含本次）
           "hint_free": bool}       # 是否已给出静默拒绝（不指出错因）

        ⛔ 设计纪律（零剧透）：
        · 选错 → accepted=False，计数 +1，**不指出错在哪、不指出哪条对**
          （只返回"静默拒绝"信号，由 UI 表现为 B 的冷峻沉默）；
        · 选对 → accepted=True，stage 推进到拍 4 之前（拍 3 解锁）；
        · ⛔ 不因选错重置进度、不因选错提前揭露真凶或 P1_EX；
        · ⛔ 不向 clues/flags 写任何东西（纯演出层，不污染判定层）。
        """
        if not is_active(pid):
            return {"accepted": False, "count": 0, "hint_free": True}
        st = DO_STAGES.get(pid)
        if st is None:
            return {"accepted": False, "count": 0, "hint_free": True}
        if st["stage"] != 3 or 2 not in st["shown"]:
            # 未处于反驳窗口（拍 2 未播 / 已播完）→ 静默拒绝
            return {"accepted": False, "count": st["attempts"],
                    "hint_free": True}

        data = do_tables().get(pid, {})
        rr = data.get("player_rebuttal", {})
        correct = rr.get("correct_id")

        st["attempts"] = st["attempts"] + 1

        if choice_id == correct:
            # 选中击中 B 逻辑漏洞的那条 → 解锁拍 3
            st["stage"] = 3  # 保持 stage=3，但标记 rebuttal 已通过
            st["rebuttal_passed"] = True
            return {"accepted": True, "count": st["attempts"],
                    "hint_free": False}
        elif choice_id == "__no_evidence__":
            # ⭐ 2026-10-03 M-5 方案 C：静默让路
            # 玩家承认没有足够证据反驳——不算选错，不计入 attempts，
            # 直接进入拍 4（让对方占上风，但不卡死、不重置进度）
            st["rebuttal_passed"] = False
            return {"accepted": False, "count": st["attempts"],
                    "hint_free": True, "no_evidence": True}
        else:
            # 静默拒绝：不指出错因，不重置进度
            st["rebuttal_passed"] = False
            return {"accepted": False, "count": st["attempts"],
                    "hint_free": True}

    def do_rebuttal_candidates(pid):
        """返回玩家可选反驳候选。

        ⭐ 2026-10-03 精细版：M-5 举证材料约束
        · 过滤掉 evidence 未持有的选项（用户没有该事实，不得拿来反驳）
        · 过滤后若 <2 条，自动插入「无足够证据」选项
          （静默让路：不计入 attempts，不判错，直接进入拍 4）
        ⛔ 返回顺序固定为数据定义顺序（不随机，保证可复现）。
        """
        if not do_has(pid):
            return []
        rr = do_tables().get(pid, {}).get("player_rebuttal", {})
        raw_options = list(rr.get("options", []))
        correct_id = rr.get("correct_id")

        # 过滤未持有的 evidence
        held = set(store.collected)
        available = []
        for o in raw_options:
            evid = o.get("evidence", "")
            if not evid or evid in held:
                available.append(o)

        # 若过滤后 <2 条，插入「无足够证据」占位
        if len(available) < 2:
            available.append({
                "id": "__no_evidence__",
                "text": "……我还没有足够的证据反驳。",
                "evidence": "",
                "kind": "no_evidence",
            })

        return available

    # ==========================================================
    # 拍 3 解锁判断（UI 用）
    # ==========================================================
    def do_beat3_unlocked(pid):
        """拍 3 是否已解锁（玩家反驳通过）。"""
        st = DO_STAGES.get(pid)
        if st is None:
            return False
        return bool(st.get("rebuttal_passed", False))

    def do_advance_after_rebuttal(pid):
        """玩家反驳通过后，从拍 3 继续推进到拍 4 并终态。
        返回拍 3 快照（供 UI 渲染拍 3 文本）。"""
        if not do_beat3_unlocked(pid):
            return None
        st = DO_STAGES.get(pid)
        if st is None or st["stage"] != 3:
            return None
        snap = do_snap(pid)
        st["shown"].append(3)
        st["stage"] = 4
        return snap

    # ==========================================================
    # 调试 / 诊断
    # ==========================================================
    def do_dump(pid):
        """返回当前双对抗状态摘要（诊断用）。"""
        return {
            "enabled": DUAL_OPPOSITION_ENABLED,
            "has_data": do_has(pid),
            "stage": do_stage_info(pid),
            "at_rebuttal": do_is_at_rebuttal(pid),
            "completed": do_is_completed(pid),
        }
