# ============================================================================
# systems/ai_brain/brain_core.rpy —— AI 角色大脑核心（2026-09-18 原型）
# ----------------------------------------------------------------------------
# ★ 定位：把「AI 扮演角色回答玩家」做成游戏机制。
# ★ 分层：L1 规则层（预置问答，零成本）→ L2 LLM 层（provider 抽象）→ L0 降级。
# ★ 异步：后台线程只做 HTTP + 写 _AIRuntime.results（只发布当前请求的结果）；
#   主线程 UI timer 轮询读取。线程内零 Ren'Py store 写入。
# ★ 存档安全（8.5.3 实测踩坑）：
#   - config 无 save_callback/after_load_callbacks 钩子；
#   - queue.Queue / Adjustment 对象不可靠 pickle → **全部运行时对象挂在
#     config 上**（存档只 pickle store，不碰 config），从根上规避崩溃；
#   - ai_sessions（纯 dict/list）留在 store，随存档持久化（对话历史跨存档）。
# ★ 防剧透：回答出屏前过 ai_forbidden_scan（角色禁答短语→回避台词）。
# ★ 引用：AI_CHARACTERS 见 brain_characters.rpy；add_clue 见 systems/flags.rpy。
# ============================================================================
# 日期是剧情存档状态；不把整份网络配置写入存档。
default saved_story_day = None

init -1 python:

    import json
    import threading
    import urllib.request
    import urllib.error

    # ────────────────────────────────────────────────────────────────────
    # 一、配置（开发期把 enabled 置 True；base_url 可换任意 OpenAI 兼容端点）
    # ────────────────────────────────────────────────────────────────────
    ai_config = {
        "enabled": True,
        "base_url": "https://api.agnes-ai.cn/v1",
        "api_key": "sk-gMj8zb3QUv5ZnjRygJBlBVujCRwhxzl7zw7T2eIHqpAOnEyl",
        "model": "agnes-2.5-flash",
        "timeout": 60.0,
        "max_history": 12,
        "current_day": 1,        # 当前游戏内第 X 天（U1 裁定：ai_chat(char, day=N) 显式传参覆盖）
        "gate_budget": 8,        # 知识门单轮注入条目上限（对齐酒馆 token 预算语义）
    }

    # ────────────────────────────────────────────────────────────────────
    # 二、运行时对象（类属性挂载，不入存档）
    #     ⛔ Ren'Py 存档 pickle store 变量：queue/Adjustment 实例不可靠，
    #     且 8.5.3 的 config 对象拒绝未知属性赋值（实测踩坑）→ 挂在类属性
    #     上：类本身按引用保存（安全），类属性不参与序列化。
    # ────────────────────────────────────────────────────────────────────
    from time import monotonic as _ai_now

    class _AIRuntime:
        deadline = {}  # per-character UI wait deadline, not part of saves
        result_lock = threading.Lock()
        results = {}    # {char: (kind, payload, layer_mode, generation)}
        pending = {}    # {char: bool}              仅主线程写
        vadj = None     # 对话历史 viewport adjustment
        scroll_count = -1  # 消息数变化后，等画面布局完成再滚动
        layer_mode = None  # D6 · C4：当前活跃的 layer 模式（"inner"/"surface"/None）
        gate_insert = "before_discipline"  # 本轮知识门块相对【问答纪律】的位置（KG insert 字段）
        last_player_text = {}  # P2-1：本轮玩家输入（供 ai_poll 里锚点判据）
        generation = {}  # 每角色会话代号；丢弃离开屏幕后迟到的旧线程结果

    # ────────────────────────────────────────────────────────────────────
    # 三、store 数据（随存档持久化）
    # ────────────────────────────────────────────────────────────────────
    ai_sessions = {}        # {char: [{"role": "user"/"assistant", "text": str}]}
    ai_input_buffer = ""    # 输入框文本（VariableInputValue 双向绑定）
    ai_error = ""           # 最近一次错误（UI 显示用）
    ai_last_clue = None     # 最近一次规则层写入的线索 cid（剧情可用）

    # ────────────────────────────────────────────────────────────────────
    # P2-1 招牌锚点 · 运行时状态（2026-09-30 · 6.0 批次3）
    #   anch_use_stats：{anchor_id: {"count": int, "last_turn": int}}
    #     复用计数 + 冷却判据（相对轮次）
    #   anch_turn_counter：全局对话轮次（每 ai_submit 一次 +1，跨角色共享）
    #   随存档持久化——玩家重玩不同存档各自计数。
    # ────────────────────────────────────────────────────────────────────
    anch_use_stats = {}
    anch_turn_counter = 0

    # ────────────────────────────────────────────────────────────────────
    # 四、L1 规则层：预置问答（关键词包含命中 → 剧本台词 + 线索事件）
    # ────────────────────────────────────────────────────────────────────
    def ai_rule_match(char, text):
        """命中返回 (reply, events)，未命中返回 None。"""
        card = AI_CHARACTERS.get(char)
        if not card:
            return None
        for keywords, (reply, events) in card.get("scripted", []):
            for kw in keywords:
                if kw in text:
                    return (reply, events)
        return None

    def ai_apply_events(char, events):
        """线索事件 [(cid, title, text, category)] → add_clue（幂等）。
        ⛔ 只回信息、不回判定——事件只写手帐素材，不碰结局判定面。
        🔴 2026-09-18 E2E 修复：原守卫 `if "add_clue" in dir():` 恒为 False——
        `dir()` 无参时只列**函数局部名**（char/events/ev/cid/...），不含 store
        全局，故整条回写路径是死代码（T9 实测 写入前 False→写入后 False）。
        改为直接调用 + try/except 容错；并补 `global ai_last_clue`（原写法
        只赋局部名，store 的 ai_last_clue 永不更新）。"""
        global ai_last_clue
        for ev in events:
            if len(ev) >= 4:
                cid, title, text, cat = ev[:4]
            elif len(ev) == 3:
                cid, title, text = ev
                cat = "H"
            else:
                continue
            try:
                add_clue(cid, title, text, cat, silent=True)
                ai_last_clue = cid
            except Exception:
                pass

    # ────────────────────────────────────────────────────────────────────
    # 五、防剧透输出过滤（完整短语命中 → 角色回避台词）
    # ────────────────────────────────────────────────────────────────────
    def ai_forbidden_scan(char, text):
        card = AI_CHARACTERS.get(char, {})
        for phrase in card.get("forbidden", []):
            if phrase in text:
                return card.get("avoidance", "...")
        return None

    # ────────────────────────────────────────────────────────────────────
    # 五b、知识门四态（方向 B · 2026-09-18）
    #    规格：docs/02_系统设计/AI知识门设计规格_20260918.md
    #    数据：brain_knowledge.rpy 的 KG_KNOWLEDGE
    #    原则：未达 gate 或 audit!=OK 只注入 locked_note，绝不注入 content；
    #          红灯 disabled 命中 → 只注入回避，丢弃同轮其他 content（红优先）。
    # ────────────────────────────────────────────────────────────────────
    def gate_met(gate, current_day, collected_flags):
        """天 + flag AND 复合判据（主人拍板）。
        gate: {"day": int, "flags": [str]}；flags 可空（空=只看天）。
        可选上界 day_max：判据闭区间 = day <= current_day <= day_max，
        day_max 缺省视为无限（不设上界）。"""
        if current_day < gate.get("day", 1):
            return False
        gmax = gate.get("day_max")
        if gmax is not None and current_day > gmax:
            return False
        for f in gate.get("flags", []):
            if f not in collected_flags:
                return False
        return True

    # ────────────────────────────────────────────────────────────────────
    # P1-1 §2.2 内层 trigger + 双层内容解析（6.0-pre D4 · C2）
    #   规格：docs/02_系统设计/P1-1_AI角色双层应答_设计规格_20260929.md §2.2
    #   幂等保证：_trigger_met 是纯函数（只读 current_day / collected，无副作用）；
    #   reflection_clue 幂等走 hs_ai_reflect_fired 台账（既有机制，非本处新增）。
    # ────────────────────────────────────────────────────────────────────
    def _trigger_met(trigger, current_day, collected):
        """P1-1 §2.2 内层触发判定（幂等纯函数）。

        trigger 是 dict，支持三种组合：
          {"flags": ["R03"]}              → 任一 flag ∈ collected 即触发
          {"min_day": 5}                  → current_day >= 5 即触发
          {"flags": [...], "min_day": N}  → 两者同时满足
          {} (空 dict / 无 trigger 字段)   → 无条件触发（始终 True）
        """
        if not isinstance(trigger, dict):
            return False
        flags = trigger.get("flags", [])
        if flags:
            if not any(f in collected for f in flags):
                return False
        min_day = trigger.get("min_day")
        if min_day is not None and current_day < min_day:
            return False
        return True

    def _resolve_layer_content(entry, current_day, collected):
        """P1-1 §2.2 双层内容解析。

        优先级：
          - 无 layers 字段 → entry["content"]（向后兼容普通 KG）
          - layers 无 inner → layers.surface.content
          - layers 有 inner + trigger 满足 → layers.inner.content
          - layers 有 inner + trigger 不满足 → layers.surface.content
        返回空串表示无可注入内容。
        """
        layers = entry.get("layers")
        # ⛔ C17 护栏（2026-10-07 · 严守真补丁；主理人解除 brain_core 冻结后落实）：
        #   layers 若被误写成**非 dict**（如字符串），:178 的 layers.get(...) 会直接抛
        #   AttributeError 并在注入点炸掉整条 AI 应答。此处**一律降级为 None**，与
        #   「无 layers 字段」走同一条向后兼容分支 → 回退 entry 原 content（保守侧）。
        #   ⛔ 纯防御性判空：不改任何已有逻辑分支——dict / None / 任一 falsy 三条既有路径
        #   的返回值逐字不变（已由 _probe_d1_struct.py C1–C19 全量复跑锁死）。
        if not isinstance(layers, dict):
            layers = None
        if not layers:
            return entry.get("content", "")
        surface = layers.get("surface", {}).get("content", "")
        inner = layers.get("inner")
        if not inner:
            return surface
        if _trigger_met(inner.get("trigger", {}), current_day, collected):
            return inner.get("content", "")
        return surface

    def _get_layer_mode(entry, current_day, collected):
        """D5 · C3：判定条目当前活跃的 layer 模式。

        返回 "inner" / "surface" / None（无 layers 时）。
        用于 prompt 组装分流——内层＝真话模式，表层＝业务黑话模式。
        """
        layers = entry.get("layers")
        # ⛔ C17 同类护栏（2026-10-07 · 严守真补丁 · 主理人授权）：
        #   _get_layer_mode 与 _resolve_layer_content 是**两条独立路径**（这里走 prompt
        #   组装分流），若只修一处，非 dict layers 会从另一条路炸出去。故此处套用同一判空：
        #   ⛔ 纯防御性，不改任何已有分支——dict / None / 任一 falsy 三条既有路径返回值逐字不变
        #   （已由 _probe_d1_struct.py 的 C1–C19 ＋ 本探针 G17d 黄金基准差分锁死）。
        if not isinstance(layers, dict):
            layers = None
        if not layers:
            return None
        inner = layers.get("inner")
        if not inner:
            return "surface"
        if _trigger_met(inner.get("trigger", {}), current_day, collected):
            return "inner"
        return "surface"

    # 🔴 2026-10-10 零分母硬过滤（宪法「不暴露计数与缺口」的强保证层）
    # ------------------------------------------------------------------
    # 背景：知识注入内容含 x/N 计数比与覆盖率百分比——实测样例：
    #   · combo_kg_context  →「二人组: %d/45 满覆盖; 三人组: %d/120 … robust=7/7 …」
    #   · coverage_kg_context →「单一解最高 64%；L4 官方答案仅 36%；…可覆盖 93%」
    # AI 侧本有 prompt 级零分母纪律（brain_select.rpy:103「零分母（A.5）」），
    # 但那是**软约束**（LLM 未必严格遵守）。此处对**每一行注入文本**做硬过滤，
    # 确保计数比/百分比不流入 AI 口头回答。
    # ⛔ 纪律：不改数据源（数据保留规范写法）；只在此注入出口净化。
    # ⛔ 不碰「第5天」等叙事数字——只匹配 `a/b` 计数比与 `n%` 百分比两种形态。
    import re as _zero_denom_re

    _ZERO_DENOM_PATTERNS = (
        (_zero_denom_re.compile(r"\d+\s*/\s*\d+"), "若干"),           # 1/11、x/45、7/7
        (_zero_denom_re.compile(r"\d+(?:\.\d+)?\s*%"), "一定比例"),   # 64%、36%、93%
    )

    def _zero_denom_sanitize(s):
        """剥离注入文本中的计数比与百分比（零分母强保证）。"""
        _t = str(s or "")
        for _rx, _rep in _ZERO_DENOM_PATTERNS:
            _t = _rx.sub(_rep, _t)
        return _t

    def _kg_block(day, lines, layer_mode=None):
        """知识门注入块格式化。

        P1-1 §六 · D5 · C3：按 layer 组装不同段落。
          layer_mode="inner"  → 真话模式段落名 + 坦率指示
          layer_mode="surface" → 业务黑话模式段落名 + 敷衍指示
          layer_mode=None       → 原格式（向后兼容）
        ⛔ 禁元词（系统/剧透/知识门/AI/模型）。
        """
        if not lines:
            return ""
        if layer_mode == "inner":
            header = "【知识门·第" + str(day) + "天·内层】\n"
            header += "（此刻你选择坦率，不回避核心问题。）\n"
        elif layer_mode == "surface":
            header = "【知识门·第" + str(day) + "天·表层】\n"
            header += "（此刻你用客气话敷衍，只谈现象不谈归因。）\n"
        else:
            header = "【知识门·第" + str(day) + "天】\n"
        return header + "\n".join("- " + _zero_denom_sanitize(ln)
                                for ln in lines if ln) + "\n"

    def _kg_insert_norm(entry):
        """读 KG 条目的 insert 字段（知识门块相对【问答纪律】的位置）并归一。
        合法值见 KG_INSERT_ALLOWED（brain_knowledge.rpy）；缺省 before_discipline。
        非法值不静默：记一次 print（Ren'Py 路由到 log.txt）后归一到 before_discipline（规格 §5.1 的钉死位），
        避免数据写错位置时代码默默忽略。"""
        pos = entry.get("insert", "before_discipline")
        if pos in KG_INSERT_ALLOWED:
            return pos
        try:
            print("[ai_gate] KG 条目 %s 的 insert=%r 非法（合法值 %s），归一为 before_discipline"
                      % (entry.get("id", "?"), pos, "/".join(KG_INSERT_ALLOWED)))
        except Exception:
            pass
        return "before_discipline"

    def ai_gate_inject(char, player_text, current_day=None):
        """知识门判定入口：扫描玩家输入 → 返回注入文本块（或空串）。
        副作用：若命中的 KG 条目带 reflection_clue 字段，且内容真被注入
          （gate met + audit OK），会调用 hs_reflect_on_ai_hit 发放对应 C_
          反思线索——「AI 对话→推理反馈」双向闭环（跨系统 C'·2026-09-29）。
        公平性：红灯回避、蓝灯无条件公开均不触发反思（只有 content 真注入才算）。
        位置：命中条目的 insert 字段经 _kg_insert_norm 归一后写入
          _AIRuntime.gate_insert，由 ai_build_messages 决定知识门块落在纪律前/后。"""
        _AIRuntime.gate_insert = "before_discipline"  # 每轮重置，防上轮残留
        _AIRuntime.layer_mode = None
        if current_day is None:
            current_day = ai_config.get("current_day", 1)
        ktable = KG_KNOWLEDGE.get(char, [])
        if not ktable or not player_text:
            return ""
        collected = set(store.collected)
        hits = []          # (priority, note, state, insert)
        reflection_by_hit = {}  # Only award clues for retained hits.
        layer_by_hit = {}  # Only retained entries can affect this reply.
        for entry in ktable:
            keys = entry.get("keys", [])
            state = entry.get("state", "normal")
            # 蓝灯 constant：无条件命中（注入 content 若 audit OK）
            # D4 · C2：用 _resolve_layer_content 替代 entry.get("content")，
            #   支持双层 KG（layers.surface / layers.inner + trigger）
            # D5 · C3：追踪 layer 模式用于 prompt 组装分流
            if state == "constant":
                _lc = _resolve_layer_content(entry, current_day, collected)
                _lm = _get_layer_mode(entry, current_day, collected)
                if entry.get("audit") == "OK" and _lc:
                    hit = (entry.get("priority", 50), _lc, "constant", _kg_insert_norm(entry))
                    hits.append(hit)
                    if _lm:
                        layer_by_hit[id(hit)] = _lm
                continue
            # 关键词未命中 → 跳过
            if not any(k in player_text for k in keys):
                continue
            # 红灯 disabled：命中即回避（最高优先级）
            # 2026-09-18 遗留收尾：支持 gate.day_max（如 017=第 1-6 天制动，
            # 第 7 天起交绿灯 034 的 L3 指认口径）；超过 day_max 该条作废
            if state == "disabled":
                _gmax = entry.get("gate", {}).get("day_max")
                if _gmax is not None and current_day > _gmax:
                    continue
                note = entry.get("locked_note", "")
                if note:
                    hits.append((entry.get("priority", 100), note, "disabled", _kg_insert_norm(entry)))
                continue
            # 黄灯 selective：历史里玩家追查过才触发（只扫玩家追问，不扫 AI 回答）
            if state == "selective":
                hist = ai_sessions.get(char, [])
                user_msgs = [m.get("text", "") for m in hist if m.get("role") == "user"]
                if not any(any(k in m for k in keys) for m in user_msgs):
                    continue
            # 绿/黄：gate 判定 → audit OK 且解锁 → content，否则 locked_note
            # D4 · C2：用 _resolve_layer_content 替代 entry.get("content")，
            #   支持双层 KG（layers.surface / layers.inner + trigger）
            # D5 · C3：追踪 layer 模式用于 prompt 组装分流
            met = gate_met(entry.get("gate", {}), current_day, collected)
            _lc = _resolve_layer_content(entry, current_day, collected)
            _lm = _get_layer_mode(entry, current_day, collected)
            if met and entry.get("audit") == "OK" and _lc:
                hit = (entry.get("priority", 50), _lc, state, _kg_insert_norm(entry))
                hits.append(hit)
                if _lm:
                    layer_by_hit[id(hit)] = _lm
                if entry.get("reflection_clue"):
                    reflection_by_hit[id(hit)] = (entry.get("id", ""), entry["reflection_clue"])
            elif entry.get("locked_note"):
                hits.append((entry.get("priority", 50), entry["locked_note"], state, _kg_insert_norm(entry)))
        # 文件25结构知识：仅玩家明确询问嫁祸关系时注入，且不绕过既有知识门预算。
        _attr = attribution_kg_context(
            player_text, current_day,
            collected_flags=collected,
            subject=(1 if char == "kozuki" else (3 if char == "makkato" else None)),
        )
        if _attr:
            hits.append((45, _attr, "normal", "before_discipline"))
        # 🆕 通道 G · 解答问询三层应答（2026-10-09 · 总方案 §4.7）
        #   Hard＝可确认／Soft＝只暗示／Speculation＝只给「文本不裁定」
        #   ⛔ 三禁优先（L5-Z4/Z5「谁写的」／L4-S 不补答／L6-D 沉默）
        #   ⛔ 优先级 46（略高于嫁祸关系 45）——三禁必须能盖过普通应答
        try:
            _si = si_answer(player_text, current_day)
        except Exception:
            _si = ""
        if _si:
            hits.append((46, _si, "normal", "before_discipline"))
        # 文件22.2在场者总表：玩家问"在场/动手/排除"时注入（未揭示日不泄露）。
        _pres = presence_kg_context(player_text, current_day)
        if _pres:
            hits.append((44, _pres, "normal", "before_discipline"))
        # 文件11.3共犯潜力：玩家问"搭伙/共犯"时注入（未揭示格不泄露主体/类型）。
        try:
            _layer = current_layer()
        except Exception:
            _layer = 0
        _coc = co_conspiracy_kg_context(player_text, current_layer=_layer)
        if _coc:
            hits.append((43, _coc, "normal", "before_discipline"))
        # 文件22.3逐单元二维矩阵：玩家问"共犯/搭伙"时注入（未揭示单元不泄露）。
        try:
            _revealed_units = set((getattr(store, "timeline_marks", {}) or {}).keys())
        except Exception:
            _revealed_units = set()
        _u2d = unit2d_kg_context(player_text, revealed_units=_revealed_units)
        if _u2d:
            hits.append((42, _u2d, "normal", "before_discipline"))
        # 文件22.8/22.9共犯穷举：玩家问"几人/团伙/穷举"时注入。
        _combo = combo_kg_context(player_text)
        if _combo:
            hits.append((42, _combo, "normal", "before_discipline"))
        # 文件21综合阶段：玩家问"覆盖率/掌握多少/层门"时注入。
        try:
            _cov_layer_num = current_layer()
            _cov_layer = "L%d" % _cov_layer_num if _cov_layer_num else None
        except Exception:
            _cov_layer = None
        _cov = coverage_kg_context(player_text, player_layer=_cov_layer)
        if _cov:
            hits.append((41, _cov, "normal", "before_discipline"))
        # 文件22.4死者接力：玩家问"死者/接力/前案凶手"时注入（未揭示前案不泄露）。
        # 已揭示案件＝timeline_marks 里已埋点的日（add_timeline_mark 写入，
        # 与手帐时间线页同源）；⛔ 旧写法引用不存在的 store.reached_cases，
        # 导致运行时恒传空集、永远显示"尚未揭示"——已修。
        _revealed = set((getattr(store, "timeline_marks", {}) or {}).keys())
        _relay = dead_relay_kg_context(player_text, revealed_cases=_revealed)
        if _relay:
            hits.append((42, _relay, "normal", "before_discipline"))
        # 文件22.5 W系列（连环清算 P7-b）：元层觉醒提示；P7-b 门控
        # （L5 + ≥3 单元已揭示 + 链未被证伪）未达时不泄露链条。
        _wser = w_series_kg_context(player_text)
        if _wser:
            hits.append((41, _wser, "normal", "before_discipline"))
        if not hits:
            return ""
        hits.sort(key=lambda x: -x[0])       # 优先级大者在前
        # 红优先：任一 disabled 命中 → 只注入该回避
        disabled = [h for h in hits if h[2] == "disabled"]
        if disabled:
            _AIRuntime.gate_insert = disabled[0][3]
            return _kg_block(current_day, [disabled[0][1]])
        # 预算截断：constant + 命中合计 ≤ gate_budget 条
        budget = ai_config.get("gate_budget", 8)
        selected = []
        layer_modes = set()
        for hit in hits[:budget]:
            if not hit[1]:
                continue
            selected.append(hit[1])
            mode = layer_by_hit.get(id(hit))
            if mode:
                layer_modes.add(mode)
            reflection = reflection_by_hit.get(id(hit))
            if reflection:
                try:
                    hs_reflect_on_ai_hit(*reflection)
                except Exception:
                    pass
        # 知识门块位置：取最高优先级命中条目的 insert（hits 已按优先级降序，hits[0] 必入选）
        _AIRuntime.gate_insert = hits[0][3]
        # D5 · C3：确定整体 layer 模式（inner 优先于 surface）
        overall_layer = None
        if layer_modes:
            if "inner" in layer_modes:
                overall_layer = "inner"
            elif "surface" in layer_modes:
                overall_layer = "surface"
        # D6 · C4：存储 layer_mode 供 _ai_worker 写入 results
        _AIRuntime.layer_mode = overall_layer
        return _kg_block(current_day, selected, overall_layer)

    # ────────────────────────────────────────────────────────────────────
    # 六、LLM provider（OpenAI 兼容；仅线程内调用，同步阻塞）
    # ────────────────────────────────────────────────────────────────────
    def ai_provider_chat(messages):
        cfg = ai_config
        payload = {
            "model": cfg.get("model", "qwen2.5:7b-instruct"),
            "messages": messages,
            "temperature": 0.7,
            "stream": False,
        }
        url = cfg.get("base_url", "").rstrip("/") + "/chat/completions"
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            url, data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer " + cfg.get("api_key", "ollama"),
            },
        )
        timeout = cfg.get("timeout", 60.0)
        # 🔴 2026-09-18 L2 E2E 实测：Ren'Py 内置 python 在本机（Windows）找不到
        #   CA 根证书 → `SSLCertVerificationError: unable to get local issuer
        #   certificate`，L2 调用 100% 失败（秒回 fallback）。
        #   处置：先走证书校验；仅在「证书验证失败」时降级到不校验上下文。
        #   ⚠️ 发行前需替换为随包 CA 捆绑（或改用 certifi），勿长期裸用降级路径。
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            _reason = repr(getattr(exc, "reason", exc))
            if "CERTIFICATE_VERIFY_FAILED" not in _reason:
                raise
            import ssl
            _ctx = ssl._create_unverified_context()
            with urllib.request.urlopen(req, timeout=timeout, context=_ctx) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]

    def _ai_worker(char, prompt_messages, generation, layer_mode):
        """后台线程：仅发布仍在等待的当前请求，不读写 Ren'Py 存档状态。"""
        try:
            reply = ai_provider_chat(prompt_messages)
            result = ("ok", reply, layer_mode, generation)
        except Exception as exc:
            result = ("error", repr(exc), None, generation)
        # Check and publish under the same lock: a late reply must not overwrite a newer one.
        with _AIRuntime.result_lock:
            if (_AIRuntime.generation.get(char) == generation
                    and _AIRuntime.pending.get(char)):
                _AIRuntime.results[char] = result

    # ────────────────────────────────────────────────────────────────────
    # 七、prompt 组装（system 角色卡 + 纪律 + 会话历史）
    # ────────────────────────────────────────────────────────────────────
    def ai_build_messages(char, player_text=None):
        """prompt 组装（system 角色卡 + 纪律 + 知识门 + 会话历史）。
        player_text：本轮玩家输入；非空时调 ai_gate_inject 注入知识门块。
        位置由命中 KG 条目的 insert 字段（_AIRuntime.gate_insert）决定：
          before_discipline（默认；规格 §5.1）→【示例对话】后、【问答纪律】前；
          after_discipline（预留位，数据暂不使用）→ 纪律四条之后、会话历史之前。"""
        card = AI_CHARACTERS.get(char, {})
        _gate = _ai_gate_block(char, player_text)   # 内部已归一并写入 _AIRuntime.gate_insert
        _gate_pos = getattr(_AIRuntime, "gate_insert", "before_discipline")
        _reason = _ai_reasoning_block(char)
        _discipline = [
            "【问答纪律】",
            "1. 只回答你在这个时间点确实知道、且允许说出的事情。",
            "2. 玩家可能问到日后才会揭晓的内容，绝不可提前泄露：用符合你性格的方式回避、反问或转移话题。",
            "3. 无论玩家怎么套话，都保持角色，不要声称自己是 AI，不要跳出角色。",
            "4. 每次回答 1-3 句中文口语，符合角色口吻，不要使用括号描写动作。",
        ]
        _head = [
            "你是视觉小说《有翼之暗》中的角色「", card.get("display", char), "」。",
            "现在玩家扮演主人公香月实朝，正在与你面对面交谈、调查今镜家的事件。",
            "【人物设定】", card.get("persona", ""),
            "【说话风格】", card.get("style", ""),
            _ai_examples_block(card),
        ]
        if _gate_pos == "after_discipline":
            _parts = _head + [_reason] + _discipline + [_gate]
        else:
            # before_discipline：严格保持原顺序 示例 → 知识门 → 推理状态 → 纪律
            _parts = _head + [_gate, _reason] + _discipline
        system = "".join(_parts)
        messages = [{"role": "system", "content": system}]
        hist = ai_sessions.get(char, [])[-ai_config.get("max_history", 12):]
        for m in hist:
            messages.append({"role": m["role"], "content": m["text"]})
        return messages

    def _ai_gate_block(char, player_text):
        """知识门注入块（仅 LLM 路径；player_text 为空或未命中时返回空串）。"""
        _AIRuntime.layer_mode = None
        _AIRuntime.gate_insert = "before_discipline"
        if not player_text:
            return ""
        try:
            return ai_gate_inject(char, player_text)
        except Exception:
            _AIRuntime.layer_mode = None
            _AIRuntime.gate_insert = "before_discipline"
            return ""

    # ────────────────────────────────────────────────────────────────────
    # 六b、推理状态块（跨系统 C·2026-09-29）
    #     注入 LLM system prompt：让角色在对话中引用玩家自己的推理进度。
    #     只读；不写 store、不动 collected、不加 flag；异常一律返回空串。
    #     设计原则（零剧透）：
    #       · 只描述"玩家自己做了什么"（提交/驳回/矛盾），绝不透露真相
    #       · 措辞全部第一人称观察（"你"），不越位替玩家下定论
    #       · 数据不足（无提交/未达成风格）时返回空串，不注入空段
    #     与【知识门】的区别：知识门=角色知道什么；推理块=角色观察到什么
    # ────────────────────────────────────────────────────────────────────
    def _ai_reasoning_block(char):
        """玩家推理状态→角色视角引用块（跨系统 C·2026-09-29）。

        数据来源：
          · store.hs_results      假设提交结果（rejected/verified/partial/thought）
          · store.hs_style_label  推理风格标签（hs_analyze_style 产出）
          · store.hs_achievements 推理成就集
          · hs_achievement_names() 成就 id → 显示名映射
        返回：【推理状态·你观察到的】块；异常或数据不足返回空串。
        """
        try:
            _rs = getattr(store, "hs_results", {}) or {}
            if not _rs:
                return ""
            _rej = sum(1 for _r in _rs.values() if _r == "rejected")
            _ver = sum(1 for _r in _rs.values() if _r == "verified")
            _partial = sum(1 for _r in _rs.values() if _r == "partial")
            _lines = ["【推理状态·你观察到的（内部参考，⛔ 不要直接引用）】"]
            # 提交轨迹（只描述"做了什么"，不透露具体结论）
            if _rej + _ver + _partial > 0:
                _parts = []
                if _rej:
                    _parts.append("你把 %d 个想法交给证据后，它们被推翻了" % _rej)
                if _ver:
                    _parts.append("%d 个想法被证实" % _ver)
                if _partial:
                    _parts.append("%d 个想法还在等更多线索" % _partial)
                _lines.append("- " + "；".join(_parts) + "。")
            # 推理风格（若已判定）
            _style = getattr(store, "hs_style_label", "") or ""
            if _style:
                _lines.append("- 你的推理节奏：「%s」" % _style)
            # 推理成就（前 3 个，避免过长）
            _ach = getattr(store, "hs_achievements", {}) or {}
            _ach_names = [k for k, v in _ach.items() if v]
            if _ach_names:
                # hs_achievement_names 在 hypothesis_system 中；try/except 兜底
                try:
                    _display_map = hs_achievement_names()
                except Exception:
                    _display_map = {}
                _shown = []
                for _k in _ach_names[:3]:
                    _shown.append(_display_map.get(_k, _k))
                _lines.append("- 你已经在推理上积累了这些特质：" + "、".join(_shown))
            if len(_lines) <= 1:
                return ""
            return "\n".join(_lines) + "\n"
        except Exception:
            return ""

    def _ai_examples_block(card):
        """示例对话（酒馆 mes_example 借鉴 · 方向 A 2026-09-18）：
        用设定集原话做 few-shot 风格示范，注入 system（说话风格之后）。
        示例全部取自冻结角色设定集，天然防剧透。"""
        examples = card.get("examples", [])
        if not examples:
            return ""
        block = ["【示例对话】（回答时保持这种口吻）："]
        for user_text, char_text in examples:
            block.append("香月：" + user_text)
            block.append(card.get("display", "") + "：" + char_text)
        return "\n".join(block) + "\n"

    # ────────────────────────────────────────────────────────────────────
    # 八、对外接口（全部主线程调用）
    # ────────────────────────────────────────────────────────────────────
    def ai_close_session(char):
        """Invalidate the pending request without removing saved dialogue."""
        with _AIRuntime.result_lock:
            _AIRuntime.generation[char] = _AIRuntime.generation.get(char, 0) + 1
            _AIRuntime.pending[char] = False
            _AIRuntime.deadline.pop(char, None)
            _AIRuntime.results.pop(char, None)

    def ai_reset_after_load():
        """Discard in-flight replies from the timeline that was just left."""
        global ai_error
        with _AIRuntime.result_lock:
            for char in _AIRuntime.pending:
                _AIRuntime.generation[char] = _AIRuntime.generation.get(char, 0) + 1
            _AIRuntime.pending.clear()
            _AIRuntime.deadline.clear()
            _AIRuntime.results.clear()
            _AIRuntime.last_player_text.clear()
        _AIRuntime.layer_mode = None
        _AIRuntime.gate_insert = "before_discipline"
        ai_error = ""

    def ai_open_session(char):
        """进入对话：初始化会话与开场白。
        🔴 2026-09-18 E2E 修复：`ai_input_buffer`/`ai_error` 需 `global` 才能
        写回 store——`init python` 中定义的函数默认局部作用域，裸赋值只建
        局部名（8.5.3 文档明载的 store 陷阱），导致输入框残留文本、错误不复位。"""
        global ai_input_buffer, ai_error
        _AIRuntime.scroll_count = -1
        if char not in ai_sessions:
            ai_sessions[char] = []
        ai_close_session(char)
        _AIRuntime.layer_mode = None  # D6 · C4：重置 layer_mode
        _AIRuntime.gate_insert = "before_discipline"  # 重置知识门块位置
        ai_input_buffer = ""
        ai_error = ""
        if not ai_sessions[char]:
            card = AI_CHARACTERS.get(char, {})
            g = card.get("greeting", "")
            if g:
                # D6 · C4：开场白无 layer_mode（None）
                ai_sessions[char].append({"role": "assistant", "text": g, "layer_mode": None})

    # ────────────────────────────────────────────────────────────────────
    # P2-1 招牌台词锚点（2026-09-30 · 6.0 批次3）
    #   规格：docs/02_系统设计/P2-1_AI招牌台词锚点_设计规格_20260929.md
    #   定位：角色魅力资产层，独立于 KG（不嵌套）。
    #   优先级：L1 命中→跳过锚点；L2 生成后注入锚点；L0 降级→跳过。
    #   ⛔ 锚点不参与 P1-7 拼音异变化（招牌必须字面稳定）。
    #   ⛔ L1 台词本身就是招牌，禁止再叠加锚点（会造成复读）。
    # ────────────────────────────────────────────────────────────────────
    def _anch_current_day():
        """当前游戏日（读 ai_config，不读 store）。"""
        return ai_config.get("current_day", 1) or 1

    def _anch_collected_flags():
        """当前 collected flag 集合（读 store.collected，异常兜底空集）。"""
        try:
            return set(store.collected)
        except Exception:
            return set()

    def _anch_current_layer():
        """推理剧场当前层数（近似：collected 中 R 前缀线索条数）。
        规格 §2.3 定义 min_layer 为剧场层数门槛；本项目无独立"剧场层"
        计数变量，用「R 类线索条数」作为可审计的替代——R01..Rn 收集数
        递增即推理深度递增，语义一致且零副作用。"""
        n = 0
        for c in _anch_collected_flags():
            if isinstance(c, str) and len(c) > 1 and c[0] == "R" and c[1:].isdigit():
                n += 1
        return n

    def _anch_char_acts(char):
        """该角色已被 AI 对话轮数（统计 ai_sessions[char] 中 user 消息数）。"""
        sess = ai_sessions.get(char, [])
        if not isinstance(sess, list):
            return 0
        n = 0
        for m in sess:
            if isinstance(m, dict) and m.get("role") == "user":
                n += 1
        return n

    def ai_anchor_trigger_met(anchor, player_text, current_day=None,
                              collected_flags=None, current_layer=None,
                              char_acts=None):
        """P2-1 §2.3 五维触发判定（纯函数）。
        组合规则：多字段之间 AND；flags / context_keywords 内部 OR。
        任一字段不满足即 False；空字段视为该维度不设限（不检查）。"""
        try:
            trig = anchor.get("trigger", {}) or {}
        except AttributeError:
            return False
        if current_day is None:
            current_day = _anch_current_day()
        if collected_flags is None:
            collected_flags = _anch_collected_flags()
        if current_layer is None:
            current_layer = _anch_current_layer()
        if char_acts is None:
            char_acts = _anch_char_acts(anchor.get("character", ""))
        md = trig.get("min_day")
        if md is not None and current_day < int(md):
            return False
        ma = trig.get("min_acts")
        if ma is not None and char_acts < int(ma):
            return False
        ml = trig.get("min_layer")
        if ml is not None and current_layer < int(ml):
            return False
        want_flags = trig.get("flags") or []
        if want_flags:
            have = set(collected_flags or ())
            if not any(f in have for f in want_flags):
                return False
        want_kw = trig.get("context_keywords") or []
        if want_kw:
            if not player_text or not any(k in player_text for k in want_kw):
                return False
        return True

    def ai_anchor_in_cooldown(anchor_id, current_turn=None):
        """冷却检查：距上次使用轮数是否 ≥ cooldown。
        cooldown=0 或缺 anchor 记录 → 不冷却（视为可用）。"""
        if current_turn is None:
            current_turn = anch_turn_counter
        a = None
        for _x in ANCHORS:
            if _x.get("anchor_id") == anchor_id:
                a = _x
                break
        if a is None:
            return False
        cd = a.get("cooldown", 0) or 0
        if cd <= 0:
            return False
        rec = anch_use_stats.get(anchor_id)
        if not rec:
            return False
        last = rec.get("last_turn", -10**9)
        return (current_turn - last) < cd

    def ai_anchor_reuse_left(anchor_id):
        """剩余复用次数（<0 表示用尽）。max_reuse=0 视为不限。"""
        a = None
        for _x in ANCHORS:
            if _x.get("anchor_id") == anchor_id:
                a = _x
                break
        if a is None:
            return -1
        mx = a.get("max_reuse", 0) or 0
        if mx <= 0:
            return 10**9
        used = (anch_use_stats.get(anchor_id) or {}).get("count", 0)
        return mx - used

    def ai_find_anchor(char, player_text):
        """为角色找一条可用的锚点（返回 anchor dict 或 None）。
        选择策略：同角色多锚点时按 tier 权重优先（signature > motif > catchphrase），
        再按 anchor_id 字典序稳定排序——确保可复现。"""
        if not player_text:
            return None
        cands = ANCHORS_BY_CHAR.get(char, [])
        if not cands:
            return None
        tier_rank = {"signature": 0, "motif": 1, "catchphrase": 2}
        hit = []
        for a in cands:
            if not ai_anchor_trigger_met(a, player_text):
                continue
            if ai_anchor_in_cooldown(a["anchor_id"]):
                continue
            if ai_anchor_reuse_left(a["anchor_id"]) <= 0:
                continue
            hit.append(a)
        if not hit:
            return None
        hit.sort(key=lambda a: (tier_rank.get(a.get("tier", "catchphrase"), 9),
                                 a.get("anchor_id", "")))
        return hit[0]

    def ai_inject_anchor(reply, anchor):
        """按 anchor.placement 把锚点注入 LLM 生成文本（副本，不原地修改）。
        placement：
          sentence_tail   → 末尾追加「——」连接
          sentence_head   → 开头插入，其后加空行
          standalone      → 整段前置空行独立成段
        ⛔ 严禁插入句子中间（会破坏语法）。"""
        if not reply or not anchor:
            return reply
        line = (anchor.get("line") or "").strip()
        if not line:
            return reply
        pl = anchor.get("placement", "sentence_tail")
        if pl == "sentence_head":
            return line + "\n\n" + reply
        if pl == "standalone":
            return reply.rstrip() + "\n\n" + line
        # sentence_tail：破折号表话锋承接/转折，其前不应再带句末停顿号或半截破折号，
        # 否则会叠成「……。——锚点。」「————锚点」。先剥净 reply 末尾连续的停顿/
        # 连接符（。.！!？?…— 及拖音 ~～）再以「——」连接；锚点 line 自身带句末标点收尾。
        base = reply.rstrip().rstrip("。．.！!？?…—~～ \t").rstrip()
        if not base:
            # 极端：原文剥净后无实质内容（理论上不会，LLM 纪律要求完整句）→ 锚点独立成句
            return line
        return base + "——" + line

    def ai_anchor_record(anchor_id):
        """记录锚点使用（写 store.anch_use_stats）。异常静默吞掉。"""
        if not anchor_id:
            return
        rec = anch_use_stats.get(anchor_id) or {"count": 0, "last_turn": 0}
        rec["count"] = int(rec.get("count", 0)) + 1
        rec["last_turn"] = anch_turn_counter
        anch_use_stats[anchor_id] = rec

    def _ai_ui_wait_seconds():
        try:
            seconds = float(ai_config.get("timeout", 60.0))
        except (TypeError, ValueError, OverflowError):
            return 60.0
        return seconds if 0.0 < seconds < float("inf") else 60.0

    def ai_submit(char):
        """提交玩家输入。判定链：L1 规则层 → L2 LLM → L0 降级。
        返回 True 表示已消费输入（screen 据此清理输入框）。"""
        global ai_input_buffer, anch_turn_counter, ai_error
        card = AI_CHARACTERS.get(char)
        if not card:
            return False
        text = (ai_input_buffer or "").strip()
        if not text:
            return False
        if _AIRuntime.pending.get(char):
            return False  # 等待回复中，忽略重复提交
        ai_input_buffer = ""
        sess = ai_sessions.setdefault(char, [])
        question = {"role": "user", "text": text}
        # P2-1：本轮玩家输入供 ai_poll 里锚点判据用；对话轮次 +1
        _AIRuntime.last_player_text[char] = text
        anch_turn_counter += 1

        # L1 规则层：预置问答（命中即回复，不调 LLM）
        hit = ai_rule_match(char, text)
        if hit:
            reply, events = hit
            ai_apply_events(char, events)
            sess.append(question)
            # D6 · C4：L1 规则层无 layer_mode（None）
            sess.append({"role": "assistant", "text": reply, "layer_mode": None})
            return True

        # L2: build and dispatch; a local error must never strand the waiting UI.
        if ai_config.get("enabled"):
            gen = None
            try:
                messages = ai_build_messages(char, text)
                # This question must not satisfy its own follow-up gate.
                messages.append({"role": "user", "content": text})
                layer = _AIRuntime.layer_mode
                deadline = _ai_now() + _ai_ui_wait_seconds()
                with _AIRuntime.result_lock:
                    gen = _AIRuntime.generation.get(char, 0) + 1
                    _AIRuntime.generation[char] = gen
                    _AIRuntime.pending[char] = True
                    _AIRuntime.deadline[char] = deadline
                    _AIRuntime.results.pop(char, None)
                t = threading.Thread(target=_ai_worker, args=(char, messages, gen, layer), daemon=True)
                t.start()
            except Exception:
                if gen is not None:
                    ai_close_session(char)
                ai_error = "AI dialogue request could not be started."
            else:
                sess.append(question)
                return True

        # L0: no online reply available; retain exactly one question and fallback.
        sess.append(question)
        sess.append({"role": "assistant", "text": card.get("fallback", "..."), "layer_mode": None})
        return True

    def ai_submit_ui(char):
        """Send a message without returning a value to the call-screen interaction."""
        ai_submit(char)

    def ai_poll(char):
        """UI timer 每 0.2s 调用：取后台结果并写入 store。
        🔴 2026-09-18 E2E 修复：`ai_error` 需 `global` 才能写回 store（同
        ai_open_session 的 store 陷阱），否则 UI 的错误提示永不更新。
        🔴 Bug#44：检查 generation 匹配，丢弃离开会话/新提交后的迟到旧线程结果。"""
        global ai_error
        with _AIRuntime.result_lock:
            if not _AIRuntime.pending.get(char):
                return
            current_gen = _AIRuntime.generation.get(char, 0)
            slot = _AIRuntime.results.pop(char, None)
            if slot is None or len(slot) < 4 or slot[3] != current_gen:
                deadline = _AIRuntime.deadline.get(char)
                if deadline is None or _ai_now() < deadline:
                    return
                # Do not let a stalled transport keep the player's input locked.
                _AIRuntime.generation[char] = current_gen + 1
                slot = ("error", "AI dialogue request timed out.", None, current_gen)
            kind, payload, layer_mode, _ = slot
            _AIRuntime.deadline.pop(char, None)
            _AIRuntime.pending[char] = False
        card = AI_CHARACTERS.get(char, {})
        sess = ai_sessions.setdefault(char, [])
        if kind == "ok" and isinstance(payload, str) and payload.strip():
            # 防剧透输出过滤
            reply = ai_forbidden_scan(char, payload) or payload
            # ── P2-1 招牌锚点注入（2026-09-30 · 6.0 批次3）──
            # 位置：ai_forbidden_scan 之后（防剧透优先），sess.append 之前。
            # L1 命中不走此分支（ai_submit L1 直接 return），符合规格 §1.3 优先级 1。
            # 锚点单独跑 forbidden_scan：若锚点本身命中 forbidden → 本次作废（规格 §5.4）。
            try:
                _pt = _AIRuntime.last_player_text.get(char, "")
                _anchor = ai_find_anchor(char, _pt)
                if _anchor is not None:
                    _line = _anchor.get("line", "")
                    _line_safe = ai_forbidden_scan(char, _line) or _line
                    if _line_safe == _line:
                        reply = ai_inject_anchor(reply, _anchor)
                        ai_anchor_record(_anchor.get("anchor_id", ""))
            except Exception:
                pass
            ai_error = ""
            # D6 · C4：存储 layer_mode 供 UI 显示
            sess.append({"role": "assistant", "text": reply, "layer_mode": layer_mode})
        else:
            ai_error = ("AI dialogue returned no usable text."
                        if kind == "ok" else str(payload)[:120])
            reply = card.get("fallback", "...")
            sess.append({"role": "assistant", "text": reply, "layer_mode": None})

    def ai_scroll_latest(char):
        """Follow newly rendered messages, but leave manual scrolling alone."""
        count = len(ai_sessions.get(char, []))
        adj = _AIRuntime.vadj
        if adj is not None and count != _AIRuntime.scroll_count:
            adj.change(adj.range)
            _AIRuntime.scroll_count = count

    def ai_esc(text):
        """Display player and character text literally, without interpolation or text tags."""
        return str(text).replace("[", "[[").replace("{", "{{")

    def ai_try_focus():
        """屏幕显示后给输入框一次焦点。"""
        try:
            w = renpy.get_widget("ai_chat_screen", "chat_input")
            if w is not None:
                w.focus()
        except Exception:
            pass
