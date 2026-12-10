init offset = -1  # 与 theater.rpy 同级，先加载（因文件名 theater_gate 字母序在 theater 之后）

# ============================================================
# systems/theater_gate.rpy —— 推理剧场前置门控
# DLC Feature · 2026-10-04
# ============================================================
# 功能：L5 剧场「三对一验」门槛
#   · 需同时持有专属 R11/R12/R13 三条钥匙才允许进入 theater_l5
#   · 不满足时静默跳过（零分母原则，A.5 神秘感守则）
#   · 检测函数供 epilogue / theater.rpy 调用
#
# 依据：《奥伯拉丁的回归》Rule of Three 借鉴（2026-10-04）
#   Obra Dinn 核心设计：游戏绝不逐条确认答案，必须同时填对≥3条才一次性锁定
#   对应 YYZA：L5 剧场门槛 = R11/R12/R13 三条专属钥匙同时持有
# ============================================================

init python:
    # ---- R 系钥匙计数 ----
    def count_r_keys():
        """统计已持有的 R 系 Flag 数量（R01-R28）。"""
        _count = 0
        for _i in range(1, 29):
            _id = "R%02d" % _i
            if has(_id):
                _count += 1
        return _count

    # ---- 一周目硬核 L5 判定 ----
    def _l5_hardcore_chain_ids():
        """返回一周目可完成的剧情推理链，不把L5后置链和结业挑战算作前置。"""
        _chains = getattr(store, "REASONING_CHAINS", {}) or {}
        _ids = []
        for _cid, _cfg in _chains.items():
            if not (_cid.startswith("RC_L3_") or _cid.startswith("RC_L4_") or _cid == "RC_QUANT_WINDOW"):
                continue
            if int(_cfg.get("layer", 0) or 0) > 4:
                continue
            if int(_cfg.get("week_lock", 1) or 1) > 1:
                continue
            _ids.append(_cid)
        return tuple(_ids)

    def _l5_hardcore_ready(excluded_keys):
        if int(getattr(store, "week_count", 1) or 1) != 1:
            return False
        if not all(has("R%02d" % _i) for _i in range(1, 29)
                   if "R%02d" % _i not in excluded_keys):
            return False
        # RC_L5_002 的正式前置还包含可选线索 U03；未收集时三条终局推理链不可全部完成。
        if not has("U03"):
            return False
        _done = getattr(store, "completed_reasoning_chains", set()) or set()
        return all(_cid in _done for _cid in _l5_hardcore_chain_ids())

    def l5_hardcore_pre_memory_ready():
        """一周目进入额外双线回忆前置；R18由该回忆段产生，故此时暂不检查。"""
        return _l5_hardcore_ready(("R11", "R12", "R13", "R18", "R23", "R24"))

    def l5_hardcore_entry_ready():
        """一周目进入L5对质前置：除终局/后续路线钥匙外，全部可得R与剧情推理链齐全。"""
        # R18 由一周目补开的双线回忆产生；R11-R13由终局对质产生；
        # R23/R24 只在三周目拒绝/庄园路线产生。
        return _l5_hardcore_ready(("R11", "R12", "R13", "R23", "R24"))

    def l5_hardcore_r18_required():
        """硬核首周回忆已触发但尚缺R18时，必须走暗线回放才能继续。"""
        return l5_hardcore_pre_memory_ready() and not has("R18")

    def l5_hardcore_unlock():
        """一周目硬核L5剧场：全部R01-R28与首周前置剧情推理链均已完成。"""
        if not l5_hardcore_entry_ready():
            return False
        return all(has("R%02d" % _i) for _i in range(1, 29)
                   if "R%02d" % _i not in ("R23", "R24"))

    def l5_hardcore_endings_ready():
        """一周目硬核L5结局：剧场前置与L5终局三条推理链均已亲手完成。"""
        if not l5_hardcore_unlock():
            return False
        _done = getattr(store, "completed_reasoning_chains", set()) or set()
        return all(_cid in _done for _cid in ("RC_L5_001", "RC_L5_002", "RC_L5_003"))

    # ---- L5 剧场门控检查 ----
    def theater_l5_gate_ok():
        """二周目以上或一周目硬核解锁，且R11/R12/R13三把钥匙齐全。"""
        _week = int(getattr(store, "week_count", 1) or 1)
        _keys_ok = all(has(_cid) for _cid in ("R11", "R12", "R13"))
        return _keys_ok and (_week >= 2 or l5_hardcore_unlock())

    # ---- 通用门控报告（调试/日志用）----
    def theater_gate_status():
        """返回当前各剧场层的前置状态（供探针/日志用）。"""
        return {
            "r_key_count": count_r_keys(),
            "l5_gate_ok": theater_l5_gate_ok(),
        }
