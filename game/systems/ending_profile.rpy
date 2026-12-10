# ============================================================================
# systems/ending_profile.rpy —— 多结局画像引擎（DLC 第二功能 · M1 + M2 引擎）
# ----------------------------------------------------------------------------
# ★ 归属：docs/02_系统设计/DLC_多结局分支系统设计_20260921.md
#   数据表：data/ending_variants.rpy（ENDING_VARIANTS / ENDING_TITLES /
#           ENDING_LINE_7）；界面：screens/ending_gallery.rpy
# ★ 职责（三层，单向调用，不反向）：
#     M1 ending_profile()      聚合画像（trust / collect / exp / week）
#     M1 ending_variant(layer) 画像 → 变体 key（perfect / trust / doubt）
#     M2 ending_apply_variant  取变体 → 追加追记（幂等）→ 剧本唯一入口
# ★ 复用真实接口，零虚构函数（推理链 Playtest 教训）：
#     读  trust_kazuki（data/variables.rpy）/ completed_reasoning_chains
#         （systems/reasoning_system.rpy）/ hidden_contradictions_caught ＋
#         get_hidden_contradictions_total()（systems/hidden_contradictions.rpy）/
#         investigation_exp / REASONING_CHAINS
#     写  append_annotation()（systems/flags.rpy:136）/ persistent.ending_weeks
# ★ 四条红线：
#     1) 画像数值永不向玩家显示（UX 铁律：trust_kazuki 不显示）。
#     2) C.3b —— 变体文案只写追问，不点破结论。
#     3) 公平性区零接触 —— 不动 collected / clue_order / timeline_marks。
#     4) 幂等 —— append_annotation 同 (cid, layer, line) 不重复；
#        ending_variant_log / ending_weeks 均判重或取更优值。
# ★ 加载顺序：init offset = -6（在 data/ 之后、玩法层之前）。
#   所有跨文件符号都在**函数体内**取（运行时解析），不依赖 define 加载次序。
# ============================================================================

init offset = -6

## ---- 本 run 收束日志（run state，随存档回退；只读展示，零判定）----
## { 结局层: 变体 key } —— 记录「这次结局是以什么流收束的」。
## 追记本体在 store.runtime_annotations（M2 运行时追记表），此处只做镜像记账。
default ending_variant_log = {}

init python:

    # ========================================================================
    # M1 · 画像聚合
    # ========================================================================

    def ending_profile():
        """聚合当前 run 的结局画像（只读快照；数值永不显示给玩家）。

        Returns dict:
          trust     trust_kazuki（0–100，初值 70；trust_choice 每次 ±5）
          collect   收集度 0–100 ＝（推理链完成数 ＋ 隐性矛盾捕捉数）
                    ／（推理链总数 ＋ 隐性矛盾总数），四舍五入取整
          exp       investigation_exp（累计调查经验，只统计不判定）
          week      当前周目（run state week_count）
          rc_done   已完成推理链数
          rc_total  推理链总数
          hc_caught 已捕捉隐性矛盾数
          hc_total  隐性矛盾总数

        ⛔ 画像本身不参与任何判定，只喂给 ending_variant()；
        ⛔ 不写「x/总数」这类分母文案（零分母铁律）。
        """
        _rc_done = len(getattr(store, "completed_reasoning_chains", None) or set())
        _rc_total = max(1, len(getattr(store, "REASONING_CHAINS", {}) or {}))
        _hc_caught = len(getattr(store, "hidden_contradictions_caught", None) or set())
        _hc_total = max(1, int(get_hidden_contradictions_total() or 0))

        _collect = int(round(100.0 * (_rc_done + _hc_caught)
                             / (_rc_total + _hc_total)))
        _collect = min(100, max(0, _collect))

        return {
            "trust":     int(getattr(store, "trust_kazuki", 70) or 0),
            "collect":   _collect,
            "exp":       int(getattr(store, "investigation_exp", 0) or 0),
            "week":      int(getattr(store, "week_count", 1) or 1),
            "rc_done":   _rc_done,
            "rc_total":  _rc_total,
            "hc_caught": _hc_caught,
            "hc_total":  _hc_total,
        }

    def ending_variant(layer):
        """按（结局层, 画像）取收束变体 key。

        Returns:
          "p1"      —— 仅 E5，持 R16（孪生兄弟/最大受益者）＋ R14（正好就在）
                      触发 P1 双胞胎共谋解（E5 变体 B）
          "p2"      —— 仅 E5，持 H31（第一发现人·夕颜）＋ R19（梅德韦杰夫之死疑点）
                      触发 P2 夕颜共谋解（E5 变体 C）
          "p5"      —— 仅 E5，持 U51（理想主人公）＋ U52（靠的根本不是推理）
                      触发 P5 木更津代言解（E5 变体 D）
                      ⚠ 前提：L5 已达成（R11+R12+R13 已集齐）
          "p4"      —— 仅 E4，持 H10（棺中斩首）＋ R19（梅德韦杰夫之死疑点）
                      触发 P4 多侍摩遗解
           "p10"     —— 待核手法假说，不进入运行时结局变体
                      ＋ R02（斩首的功能）＋ U11（时间轴上的空白）

          "p9"      —— 可叠加于任意层，持 H29（未拆的信）＋ R03（委托信冒名伪造）
                      触发 P9 未拆之信解（前史补充，解释伊都之死与委托信伪造）
          "p8"      —— 可叠加于 E4/E5，持 R02（斩首的功能）＋ H10（棺中斩首）
                      触发 P8 首身二次错置解（假说式，不指认具体对象）
          "p12"     —— ⛔ **已于 2026-09-29 回退**（圣经《支线价值表》「P12 ｜ 假设数 4 ｜ ✗ 建议不做」
                      ＋ 详述文档「暂不实装」）—— 不再参与判定
          "perfect" —— 仅 E7，且收集度 100% ＋ trust ≥ 80（全收集且高度信任）
          "trust"   —— trust ≥ 65：接受这份手帐 → 维持 ENDING_LINE 原文案，不追加
          "doubt"   —— trust < 65：在手帐追加一条终局追问

        优先级（同一层内）：
          E5：p1 > p2 > p5 > doubt（P10 不参与运行时判定）
          E4：p4 > trust（P10 不参与运行时判定）
          E7：perfect > doubt
        """
        _p = ending_profile()
        _lv = int(layer)
        # E5 横向变体 —— 🔴 2026-09-28 分层澄清（原注释写「P1/P2/P5/P10 互斥」，
        #   与 p8/p9/p10 定义处自标的「可叠加」冲突；现按语义分两层）：
        #   · **归因层**：p1 > p2 > p5（哪个凶手／主谋 —— 语义真互斥，只能取一）
        #   · **叠加层**：p9 > p8（补注/补丁，自定位「可叠加」）· ⛔ p12 已于 2026-09-29 回退
        #   本函数只返回**一个"主变体" key**（记账 + 主追记用）；叠加层**不会因此丢失** ——
        #   ending_apply_variant 会按 `_stackable_variant_keys()` 另行逐个追加。
        if _lv == 5:
            if has("R16") and has("R14"):
                return "p1"
            if has("H31") and has("R19"):
                return "p2"
            if has("U51") and has("U52"):
                return "p5"
            # P10 已降级为待核假说，不进入主变体判定。
            if has("H29") and has("R03"):
                return "p9"
            if has("R02") and has("H10"):
                return "p8"
        # E4：P4 > P10 > P9 > P8 > trust（⛔ P12 已于 2026-09-29 回退）
        if _lv == 4:
            # E4 原作尾声一周目只保留主线解答；并列解答追记统一二周目开放。
            if int(getattr(store, "week_count", 1) or 1) < 2:
                return "trust"
            if has("H10") and has("R19"):
                return "p4"
            # P10 已降级为待核假说，不进入主变体判定。
            if has("H29") and has("R03"):
                return "p9"
            if has("R02") and has("H10"):
                return "p8"
        # E3/E6 及其他层：P9 前史补注（H29+R03 触发）
        if has("H29") and has("R03"):
            return "p9"
        # E7 完美/追问
        if _lv == 7 and _p["collect"] >= 100 and _p["trust"] >= 80:
            return "perfect"
        if _p["trust"] >= 65:
            return "trust"
        return "doubt"

    def _stackable_variant_keys(layer):
        """返回该层**已满足条件的「叠加层」变体 key**（补注/补丁；不含归因层互斥项）。

        🔴 2026-09-28 新增 —— 修复「叠加解追记被互斥链吞掉」：
          P8/P9/P12 的定义处自标「**可叠加**于 E4/E5 ／ 任意层」（见 ending_variant docstring），
          但原先它们与 p1/p2/p5/p4 同处一条 `return` 互斥链 →
          只要归因层解成立，叠加解追记**永久丢失**（实测：P1+P10 同满足时只记 p1）。
          这与**演出轨**行为不一致（演出块是独立 `if`、满足几条播几条）→ 两轨信息不对等。
          本函数把「叠加层」的条件判据独立出来，供 ending_apply_variant 逐个追加。

        ⛔ 判据必须与 `script/epilogue.rpy` 的 P 演出块**同源**
           （verify 的「P 系列条件可达性自检」会做双源交叉核对）。
        """
        _out = []
        _lv = int(layer)
        if _lv in (4, 5):
            if _lv == 4 and int(getattr(store, "week_count", 1) or 1) < 2:
                return _out
        # P10 已降级为待核假说，不进入叠加层判定。
        if has("H29") and has("R03"):
            _out.append("p9")
        if has("R02") and has("H10"):
            _out.append("p8")
        # [P13 料及者]（2026-09-29 联动研究级别 2）——元层纹章：单周目驳回≥10 种假设。
        #   计量源＝hs_results（假设提交系统 runtime）；不改 perfect 达成（公平性：
        #   不提交也 perfect，只少纹章）。追记-only（无演出块——双源自检按单源处理）。
        _hs_rj = sum(1 for _r in getattr(store, "hs_results", {}).values() if _r == "rejected")
        if _hs_rj >= 10:
            _out.append("p13")
        # ⛔ p12 已于 2026-09-29 回退（圣经《支线价值表》「P12 ｜ 假设数 4 ｜ ✗ 建议不做」）
        # [P14 推理的深潜者]（2026-09-29 跨系统 B 新增·元层纹章）
        #   触发：单周目解锁 ≥5 个推理成就（hs_achievements 运行时计数）
        #   挂载层：E4 / E5 / E7（推理者纹章只在"接近真相"的结局里出现）
        #   与 p13 区别：p13 量"驳回数量"，p14 量"推理面貌"（成就广度）
        #   语义：追记-only；不改 perfect 达成；不改归因（真凶仍是香月）
        if _lv in (4, 5, 7):
            if _lv == 4 and int(getattr(store, "week_count", 1) or 1) < 2:
                return _out
            _ach = getattr(store, "hs_achievements", {}) or {}
            _ach_count = sum(1 for _v in _ach.values() if _v)
            if _ach_count >= 5:
                _out.append("p14")
        # [P15 仪式的清醒者]（2026-09-29 觉醒结局·另一解答·追记-only）
        #   触发（双条件 AND，严格稀有）：
        #     ① hs_reflect_fired ≥ 10   （14 条 C_ 反思线索中 ≥10 条被驳回触发过，
        #        表示玩家完成了 ≥70% 的"读法切换"练习）
        #     ② hs_ai_reflect_fired ≥ 6 （AI KG 命中 reflection_clue ≥ 6 次，
        #        表示玩家主动与角色对话触及"另一个视角"≥6 次）
        #   挂载层：E5 / E7（觉醒独白只在"真相已揭"的结局里出现——E4 尚不知真相，觉醒没意义）
        #   与 p14 区别：p14 量"推理面貌"（成就广度），p15 量"读法切换"（另一种框架）
        #   语义：追记-only；不改 perfect 达成；不改归因（真相仍是绢代+雾绘+麦卡托）
        #   ⚠️ 觉醒独白只是"另一种读法"，不替代原作解答——两者可并存（同一结局下 p14+p15 追记共存）
        if _lv in (5, 7):
            _rf = getattr(store, "hs_reflect_fired", {}) or {}
            _ai_rf = getattr(store, "hs_ai_reflect_fired", {}) or {}
            # P15 仪式的清醒者（hs_reflect_fired >= 10 AND hs_ai_reflect_fired >= 6）
            #   门控只有反思计数——与 epilogue 菜单、结局矩阵 §51 同源（矩阵仅 P17 有额外周目/收集门槛）。
            if len(_rf) >= 10 and len(_ai_rf) >= 6:
                _out.append("p15")
                if "awakened_reader" not in (getattr(store, "hs_achievements", {}) or {}):
                    store.hs_achievements["awakened_reader"] = True
                    store.hs_achievement_toast = "awakened_reader"
            # P16 献祭者（hs_reflect_fired >= 12，比 P15 高 2）
            if len(_rf) >= 12:
                _out.append("p16")
                if "sacrificer" not in (getattr(store, "hs_achievements", {}) or {}):
                    store.hs_achievements["sacrificer"] = True
                    store.hs_achievement_toast = "sacrificer"
            # P17 共谋者（hs_reflect_fired >= 14，全部 14 条 C_ 反思，最严格；三周目门槛见矩阵 §51）
            if int(getattr(store, "week_count", 1) or 1) >= 3 and len(_rf) >= 14:
                _out.append("p17")
                if "complicit_reader" not in (getattr(store, "hs_achievements", {}) or {}):
                    store.hs_achievements["complicit_reader"] = True
                    store.hs_achievement_toast = "complicit_reader"
            # ────────────────────────────────────────────────────────────
            # [pd1 雾绘之死·他杀线]（2026-10-09 · P3② 定案 · 丰富度优先）
            #   来源：`P3四项_定案_20261009.md` ②；`解答总集 §18`【P-D1】
            #   ⭐ P-D1 ＝ **全部 P 系列中唯一在文本内不被排除者**；
            #      只改「**怎么做到的**」，⛔ **不改「是谁」**（凶手仍是绢代／L4）。
            #   🔴 形态＝**叠加层**（与 p8/p9/p13/p14/p15/p17 同级），
            #      ✅ **与 E7 可叠加**（非互斥）——P-D1 与 E7（夕颜独谋）**不冲突**。
            #   ⚠️ 挂载层＝E5／E7（与 p15 同：只在"真相已揭"的结局里有意义）
            #   ⛔ **宪法边界**：
            #      · ⛔ **不给结论**——P-D1 是开放项（乙型），追记只能**并置两读**；
            #      · ⛔ **不补钥匙缺口**（红线 17：那是 L4 的领域）；
            #      · ⛔ **不回收悬置**（红线 19）；
            #      · ⛔ 不占 E 槽位（矩阵约束 #2），但**必须登记**矩阵 §2.2.1-C。
            #   触发（双 AND，与 p15 同型——"读到过雾绘死状的两处破绽"）：
            #      ① has("R08")「译名破绽」——她看不懂日语（不识日语者不可能利落自刎）
            #      ② has("H50")「无尾晚礼服」——叙述者把人当物（同一段的叙述层破绽）
            #   ⭐ 用这两条的理由：都是**玩家亲手拿到的现象层线索**，
            #      ⛔ 不依赖角色权威，⛔ 不提前泄漏 L4/L5。
            # ────────────────────────────────────────────────────────────
            if has("R08") and has("H50"):
                _out.append("pd1")
        return _out

    # ========================================================================
    # M2 · 结局收束（剧本唯一入口）
    # ========================================================================

    def ending_apply_variant(layer, include_primary=True, record_week=True):
        """结局收束；未达成该层结局时可关闭跨存档的周目登记。"""

        # 记录主变体与周目，并按条件追加叠加层追记。
        _lv = int(layer)
        _vkey = ending_variant(_lv)

        # 2) 本 run 收束日志（幂等覆盖；同层重复调用只留最后一次）
        if getattr(store, "ending_variant_log", None) is None:
            store.ending_variant_log = {}
        if include_primary:
            store.ending_variant_log[_lv] = _vkey

        # 3) 达成周目（跨存档；「第几周一击达成」取最小周目＝最早的一次）
        if getattr(persistent, "ending_weeks", None) is None:
            persistent.ending_weeks = {}
        _wk = int(getattr(store, "week_count", 1) or 1)
        _cur = persistent.ending_weeks.get(_lv)
        if record_week and (_cur is None or _wk < int(_cur)):
            persistent.ending_weeks[_lv] = _wk

        # 3.5) 变体跨周目记录（persistent · E 遗留「结局变体记录层」· 2026-10）——
        #   结构 {layer: {变体key: 首次达成周目}}：**按层嵌套**消解归层歧义
        #   （p9/p8/p13… 可属多层，平铺 key 无法回溯是哪层触发的）。
        #   幂等取最早（红线4）；只记已触发（零分母晒出的前提）。
        #   主变体与叠加变体均记；trust 流的主 key 也在 return 前记录
        #   （读取端＝ending_variant_seen_list() → ending_gallery 回看晒出）。
        if getattr(persistent, "ending_variant_seen", None) is None:
            persistent.ending_variant_seen = {}
        _vs_lv = persistent.ending_variant_seen.setdefault(_lv, {})
        if include_primary and _vkey not in _vs_lv:
            _vs_lv[_vkey] = _wk

        # 4) 追加终局追问（trust 流仅在主变体模式下提前返回）
        if include_primary and _vkey == "trust":
            return _vkey
        _variants = ENDING_VARIANTS.get(_lv, None) or {}
        # 4a) 主变体（互斥取一）
        if include_primary:
            _variant = _variants.get(_vkey)
            if _variant:
                append_annotation(_variant[0], _lv, _variant[1])
        # 4b) 叠加层（P8/P9/P12，自定位「可叠加」；同 key 跳过避免重复）
        for _k in _stackable_variant_keys(_lv):
            if _k not in _vs_lv:
                _vs_lv[_k] = _wk
            if include_primary and _k == _vkey:
                continue
            _v = _variants.get(_k)
            if _v:
                append_annotation(_v[0], _lv, _v[1])
        return _vkey

    L5_COLLECTION_KEYS = (
        "l5_narrator", "l5_kiyohara", "l5_p1_twin", "l5_p2_yugao",
        "l5_p5_writer", "l5_p7_unresolved", "l5_p8_body_swap",
        "l5_p9_unopened_letter", "l5_p11_innocent", "l5_p13",
        "l5_p14_deep_diver", "l5_p15_awakened", "l5_p16_sacrificer",
        "e7_yugao_mastermind", "l6_p17_complicit",
    )

    def l5_collection_index():
        """返回二周目解答索引；未体验项目不暴露名称或条件。"""
        _seen = getattr(persistent, "ending_variant_seen", {}) or {}
        _rows = []
        for _key in L5_COLLECTION_KEYS:
            _layer = 6 if _key == "l6_p17_complicit" else (7 if _key == "e7_yugao_mastermind" else 5)
            _bucket = _seen.get(_layer, {}) or {}
            _done = _key in _bucket
            _display_key = _key
            if _key == "l5_p2_yugao" and not _done and "l5_p2_yugao_superseded" in _bucket:
                _done = True
                _display_key = "l5_p2_yugao_superseded"
            # 旧存档兼容：E7 过去曾错误记录在 L5 层。
            if _key == "e7_yugao_mastermind" and not _done:
                _done = _key in (_seen.get(5, {}) or {}) or "l5_e7_yugao_mastermind" in (_seen.get(5, {}) or {})
            if _done:
                _rows.append((ending_variant_name(_display_key), True))
        return _rows

    def ending_variant_name(key):
        """变体 key → 显示名（回看中心晒出用）。"""
        _m = {
            "p1": _p("孪生共谋"), "p2": _p("夕颜共谋"), "p5": _p("代言之解"),
            "l5_p2_yugao_superseded": _p("夕颜共谋·已由E7覆盖"),
            "p4": _p("遗言之解"), "p8": _p("首身错置"), "p9": _p("未拆之信"),
            "p13": _p("料及者"), "l5_p13": _p("L5-P13·料及者"), "l5_narrator": _p("香月主谋·叙述者"), "p13_master": _p("香月主谋"), "l5_kiyohara": _p("香月主谋·清原执行"), "l5_p1_twin": _p("香月与麦卡托共谋"), "l5_p2_yugao": _p("香月与夕颜共谋"), "l5_p5_writer": _p("木更津代言"), "l5_p7_unresolved": _p("无人解"), "l5_p8_body_swap": _p("首身错置"), "l5_p9_unopened_letter": _p("未拆之信"), "l5_p11_innocent": _p("香月无辜"), "l5_p14_deep_diver": _p("深潜者"), "l5_p15_awakened": _p("清醒者"), "l5_p16_sacrificer": _p("献祭者"), "e7_yugao_mastermind": _p("E7·夕颜独谋"), "l6_p17_complicit": _p("共谋者"), "p14": _p("深潜者"), "p15": _p("清醒者"), "p16": _p("献祭者"), "p17": _p("共谋者"), "perfect": _p("完美收束"), "trust": _p("接纳"), "doubt": _p("追问"), "mk": _p("礼拜堂·那半步"),
        }
        return _m.get(key, key)

    def ending_variant_seen_list(layer):
        """某结局层曾收束过的变体（跨周目累积 · 只读 · 零分母）。

        Returns: [(显示名, 首次达成周目), ...] 按首次周目升序。
        ⛔ 只列 persistent 里已记录的（从未触发的变体不出现在任何输出里）。"""
        _seen = (getattr(persistent, "ending_variant_seen", None) or {}).get(int(layer), {}) or {}
        _out = [(ending_variant_name(k), int(w)) for k, w in _seen.items()]
        _out.sort(key=lambda x: x[1])
        return _out

    L5_REQUIRED_VARIANTS = (
        "l5_narrator", "l5_kiyohara", "l5_p1_twin", "l5_p2_yugao",
        "l5_p11_innocent",
    )

    def l5_e7_seen():
        """识别现行与旧版的 E7 完成记录。"""
        seen = getattr(persistent, "ending_variant_seen", {}) or {}
        old = seen.get(5, {}) or {}
        return ("e7_yugao_mastermind" in (seen.get(7, {}) or {})
                or "e7_yugao_mastermind" in old
                or "l5_e7_yugao_mastermind" in old)

    def l5_can_revisit_e7_memory():
        """三周目已开始后，未走过 E7 的存档仍可主动回看原来的场景。"""
        return getattr(store, "week_count", 1) >= 3 and not l5_e7_seen() and not has("R18")

    def all_l5_required_endings_seen():
        """二周目主归因结局与E7隐藏结局均已体验；P2可由E7覆盖记录满足收集门槛。"""
        _seen = (getattr(persistent, "ending_variant_seen", {}) or {}).get(5, {}) or {}
        _p2_seen = "l5_p2_yugao" in _seen or "l5_p2_yugao_superseded" in _seen
        return all(_key in _seen for _key in ("l5_narrator", "l5_kiyohara", "l5_p1_twin", "l5_p11_innocent")) \
            and _p2_seen \
            and l5_e7_seen()

    def record_l5_p2_superseded():
        """记录P2支点已满足但被E7更高层读法覆盖；不伪记P2独立演出。"""
        return record_l5_variant("l5_p2_yugao_superseded", 5)

    def l5_e7_ready():
        """当前L5接受路线是否具备E7三件套。"""
        return bool(getattr(store, "_l5_accepted", False)) and has("H31") and has("R20") and has("R18")

    def l5_combo_policy(primary):
        """返回主归因与E7的组合策略：overlay / supersede / separate。"""
        if primary == "p1":
            return "overlay" if l5_e7_ready() else "separate"
        if primary == "p2":
            return "supersede" if l5_e7_ready() else "separate"
        return "separate"

    def l5_p17_ready(reflect_count=None):
        """P17仅在三周目、L5/E7/P2收集齐全且完成全部反思后开放。"""
        _rf_count = len(getattr(store, "hs_reflect_fired", {}) or {}) if reflect_count is None else int(reflect_count)
        return int(getattr(store, "week_count", 1) or 1) >= 3 \
            and all_l5_required_endings_seen() \
            and _rf_count >= 14 \
            and not l5_variant_seen("l6_p17_complicit", 6)

    def all_endings_and_p17_seen():
        """全部L5主归因+E7+P17均已完成；三周目密室庄的完整前置。"""
        _seen6 = (getattr(persistent, "ending_variant_seen", {}) or {}).get(6, {}) or {}
        return all_l5_required_endings_seen() and "l6_p17_complicit" in _seen6

    def record_l5_variant(key, layer=5):
        """记录L5/L6独立解答；与主结局ending_variant分离，幂等取首次周目。"""
        _seen = dict(getattr(persistent, "ending_variant_seen", {}) or {})
        _lv = int(layer)
        _bucket = dict(_seen.get(_lv, {}) or {})
        _wk = int(getattr(store, "week_count", 1) or 1)
        if key not in _bucket:
            _bucket[key] = _wk
        _seen[_lv] = _bucket
        persistent.ending_variant_seen = _seen
        return key

    def p_award_achievement(key):
        """授予觉醒系推理成就，并在**首次授予**时准备演出 toast。

        供 epilogue 菜单在 call p15/p16/p17_anti_ending **之前**调用——
        成就卡 label 在演出末尾消费 hs_achievement_toast，而
        ending_apply_variant 在菜单之后才执行；若不在菜单侧先授予，
        首次观看演出时 toast 尚未设置，成就卡会被跳过、toast 滞留。
        已授予时不再重设 toast（幂等，避免成就反复公告/残留）。
        """
        if getattr(store, "hs_achievements", None) is None:
            store.hs_achievements = {}
        if key not in store.hs_achievements:
            store.hs_achievements[key] = True
            store.hs_achievement_toast = key
        return key

    def l5_variant_seen(key, layer=5):
        _seen = (getattr(persistent, "ending_variant_seen", {}) or {}).get(int(layer), {}) or {}
        return key in _seen

    def ending_variant_label(layer):
        """变体流的显示名（回看中心标注用；零分母、零计数）。"""
        _name = {"perfect": _p("完美收束"), "trust": _p("接纳"), "doubt": _p("追问"), "l5_p13": _p("L5-P13·料及者"), "l5_narrator": _p("香月主谋·叙述者"), "p13_master": _p("香月主谋"), "l5_kiyohara": _p("香月主谋·清原执行"), "l5_p1_twin": _p("香月与麦卡托共谋"), "l5_p2_yugao": _p("香月与夕颜共谋"), "l5_p5_writer": _p("木更津代言"), "l5_p7_unresolved": _p("无人解"), "l5_p8_body_swap": _p("首身错置"), "l5_p9_unopened_letter": _p("未拆之信"), "l5_p11_innocent": _p("香月无辜"), "l5_p14_deep_diver": _p("深潜者"), "l5_p15_awakened": _p("清醒者"), "l5_p16_sacrificer": _p("献祭者"), "e7_yugao_mastermind": _p("E7·夕颜独谋"), "l6_p17_complicit": _p("共谋者")}
        return _name.get(ending_variant_log.get(int(layer)), "")

    # ========================================================================
    # M3 · 回看中心数据源（只读）
    # ========================================================================

    def ending_line_text(layer):
        """取结局终局文案（调用时解析，避免跨文件 define 加载顺序依赖）。

        E1–E5 / E0 取 script/endings.rpy 的 ENDING_LINE；
        E6 取 ENDING_SECRET_MANOR（密室庄终局，EP-03 S07）；
        E7 取 data/ending_variants.rpy 的 ENDING_LINE_7。
        """
        _lv = int(layer)
        if _lv == 6:
            return ENDING_SECRET_MANOR
        if _lv == 7:
            return ENDING_LINE_7
        return ENDING_LINE.get(_lv, ENDING_LINE.get(0, ""))

    def ending_achieved_list():
        """回看中心列表：已达成结局，保序 E1 → E7。

        Returns:
          [(layer, 标题, 终局文案, 达成周目 或 None), ...]

        ⛔ E7 未达成前不出现在列表（隐藏结局的隐藏性不靠 UI 技巧维持）；
        ⛔ 未达成的层一律不占位（零分母：不写「——」「x/7」「未解锁」）。
        """
        _ach = getattr(persistent, "achieved_endings", None) or []
        _weeks = getattr(persistent, "ending_weeks", None) or {}
        _out = []
        for _lv in sorted(set(int(x) for x in _ach)):
            if _lv == 0 or _lv not in ENDING_TITLES:
                continue          # E0 兜底文案不算达成；未知层不显示
            _wk = _weeks.get(_lv)
            _out.append((_lv,
                         ENDING_TITLES[_lv],
                         ending_line_text(_lv),
                         int(_wk) if _wk is not None else None))
        return _out

    def ending_review_annotations(layer):
        """取某结局层已追加的变体追问（回看中心重读用；只读）。

        只收**本次变体表里挂在该层**的追问（同 (cid, layer) 且文案来自
        ENDING_VARIANTS），避免把手帐里其它追记误当成结局批注一起展示。
        """
        _lv = int(layer)
        _variants = ENDING_VARIANTS.get(_lv, None) or {}
        _ann = getattr(store, "runtime_annotations", None) or {}
        _want = set()
        for _k, (_cid, _line) in _variants.items():
            _want.add((_cid, _line))
        _out = []
        for (_cid, _line) in _want:
            for (_thr, _t) in (_ann.get(_cid, None) or []):
                if int(_thr) == _lv and _t == _line:
                    _out.append(_t)
        return sorted(_out)

    # ========================================================================
    # M3 · 分支结案版本标记（2026-10-11 补**读取侧** · 只读 · 零分母）
    # ------------------------------------------------------------------------
    # ★ 来历（判据 35dw「写了 ≠ 读得到 ⇒ 两侧同改」；同族先例＝2026-10-11
    #   `persistent.e_bad_ends` → 陈列馆【走岔的路】区）：
    #   `persistent.l3_variants`（写点 `script/n3_vote.rpy:360` /
    #   `script/n3_branch_unwritten.rpy:78-79`）与 `persistent.l4_variants`
    #   （写点 `script/d8_l4_reveal.rpy:1548` / `:1742` / `:1784`）长期**只写不读**：
    #     · l4 的三个键只有 1 个读取点（`screens.rpy:1650-1660` 读档屏单字标记），
    #     · l3 的全部键**零消费者** ⇒ 玩家面看不见「走的是哪一版」。
    # ★ 纪律：本表**只做「键 → 玩家面措辞」**；函数**纯只读**，⛔ 不新增/不写任何 persistent 键。
    #   ⛔ 未走过的版本不出现（零分母：无占位、无 x/N、无「未解锁」）。
    #   ⛔ 未登记键静默忽略（零吸引，不给未登记内容留缝）。
    # ★ 门禁：`tools/check_ending_variant_marks.py` 断言
    #   「全库 `l3_variants`/`l4_variants` 写侧键集 ↔ 本表键集**双向相等**」＋
    #   「本函数有真实消费侧（回看中心 / 陈列馆）」⇒ 以后谁再追加变体键而忘了登记或接线，
    #   门禁直接红（这是本条最贵的产出：把 35dw 变成机器可验）。
    # ========================================================================
    ENDING_BRANCH_KEYS = {3: "l3_variants", 4: "l4_variants"}

    ## 键 → 玩家面措辞；⛔ 用**纯字面量**（`_p` 在取用时才套，避免 define 期加载顺序依赖）
    ENDING_BRANCH_MARK_TEXT = {
        # l3_variants（L3 比拟杀人 · 同一结局格的不同版本）
        "nobody": "谁都没有附和",
        "unwritten": "那一条，没有记",
        # l4_variants（L4 安娜斯塔西亚 · 与读档屏 `screens.rpy:2104-2115` 同义）
        "truth": "真",
        "unresolved": "悬案",
        "killed": "灭口",
        "maid_watched": "门没锁",
    }

    def ending_branch_mark_name(key):
        """分支结案版本 key → 玩家面措辞（⛔ 未登记键返回空串 ⇒ 静默忽略）。"""
        _t = ENDING_BRANCH_MARK_TEXT.get(key, "")
        return _p(_t) if _t else ""

    def ending_branch_marks(layer):
        """某层**分支结案版本**（跨周目累积 · 只读 · 零分母）。

        Returns: [玩家面措辞, ...]（按登记表声明序 ⇒ 输出稳定，⛔ 不受 `list(set(...))` 乱序影响）
        ⛔ 只列 persistent 里**已留痕**的版本；从未走过的不出现（无占位、无计数）。
        """
        _layer = int(layer)
        # 灭口线会提前留下 L4 历史标记，但只有玩家后来真正达成 L4，
        # 才能在回看界面看到它；这个标记本身不解锁结局层。
        if _layer == 4 and 4 not in (getattr(persistent, "achieved_endings", None) or []):
            return []
        _key = ENDING_BRANCH_KEYS.get(_layer, "")
        if not _key:
            return []
        _raw = getattr(persistent, _key, None) or []
        _out = []
        for _k in ENDING_BRANCH_MARK_TEXT:
            if _k in _raw:
                _n = ending_branch_mark_name(_k)
                if _n:
                    _out.append(_n)
        return _out
