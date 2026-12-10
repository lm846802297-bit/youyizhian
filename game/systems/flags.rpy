# ============================================================================
# systems/flags.rpy —— 线索/进度读写接口（唯一写入入口）
# ----------------------------------------------------------------------------
# ★ 剧本禁止直接改裸变量（$ layer = ... / collected.append(...)）——
#   必须走 has / add_flag / add_clue / bump / set_layer（控制清单 C-09）。
# ★ canonical ID = H/R/U（定义在 data/clues.rpy）；JSON 的 f_xxx 经 has_alias 兼容。
# ★ init offset = -1：在 data/ 之后、玩法层之前。
# ============================================================================
init offset = -1

default evidence_reaction_pending = None

## ---- 载入 f_xxx -> canonical 映射（D1）----
init python:
    import json
    FLAG_ALIAS = {}
    try:
        _raw = renpy.file("data/flag_map.json").read().decode("utf-8")
        FLAG_ALIAS = json.loads(_raw).get("map", {})
    except Exception:
        FLAG_ALIAS = {}
    # 🔴 2026-09-18：叠加代码内别名（A 系列改名带来的旧键兼容）。
    #   R_QUANT_WINDOW → A_QUANT_WINDOW：旧存档可能仍持有旧键名，
    #   解析层统一改写，避免旧档批注/手帐条目失联。
    #   ⛔ 别名只做"旧名→新名"单向解析，不反向、不占 R 编号。
    try:
        FLAG_ALIAS.update(dict(CLUES_R_LEGACY_ALIASES))
    except Exception:
        pass


init python:

    def resolve_flag_id(cid):
        """把旧/别名键名解析为当前 canonical id（非别名则原样返回）。"""
        return FLAG_ALIAS.get(cid, cid)

    def has(cid):
        """canonical ID 是否已持有。例：has("R01")。"""
        return resolve_flag_id(cid) in store.collected

    def has_alias(name):
        """兼容分支图 JSON 的 f_xxx：先查别名表，再当 canonical。"""
        return FLAG_ALIAS.get(name, name) in store.collected

    def add_flag(cid):
        """写入一条硬/读法 flag（等价于'已观察到'）。幂等。"""
        if cid not in store.collected:
            store.collected.append(cid)

    def can_obtain_r_key(cid):
        """P8 跨章记忆钩子：检查 R 线索的 prerequisite_h 前置条件是否满足。

        数据源：data/clues.rpy CLUES_R 条目的 prerequisite_h 字段（H 系 cid 列表）。
        - 无 prerequisite_h → True（不门控）
        - 有 → all(has(h) for h in prereq)；未满足时调用方静默跳过，不提示
        """
        _meta = CLUES_R.get(cid, {})
        _prereq = _meta.get("prerequisite_h", [])
        if not _prereq:
            return True
        return all(has(h) for h in _prereq)

    def record_r_key_achievement_ids():
        """Count distinct registered R keys across runs; merge IDs from loaded saves."""
        known = set(getattr(persistent, "r_key_ach_ids", None) or ())
        known.update(resolve_flag_id(cid) for cid in store.collected
                     if resolve_flag_id(cid) in CLUES_R)
        persistent.r_key_ach_ids = known
        if len(known) >= 5:
            unlock_achievement("five_rkeys")
        if len(known) >= 10:
            unlock_achievement("ten_rkeys")

    def add_clue(cid, title=None, text=None, category=None, silent=False):
        """写入手帐条目（H/R/U）。

        写法要点（格式规范 §2）：调用必须**紧贴产出它的那句文本**，不要攒到场景末尾。
        silent 参数保留给 U 类的"无声写入"（不弹提示/不加红点），UI 层据此处理。

        幂等且**与调用顺序无关**：collected（状态位）与 clue_order（手帐排列）
        各自独立判重。这样即便调用方先 add_flag 再 add_clue，也不会漏写 clue_order。

        🔴 2026-09-18：写入前先过 resolve_flag_id，旧键名自动归一到新 canonical
        （例：add_clue("R_QUANT_WINDOW") → 存为 "A_QUANT_WINDOW"），
        保证新旧存档在 collected / clue_order / clue_meta 三处都只出现一个键。
        """
        cid = resolve_flag_id(cid)
        info = CLUES.get(cid, CLUES_H_NEW.get(cid, {}))
        if category is None:
            category = info.get("cat", cid[:1])
        # P8 跨章记忆钩子：R 线索前置检查（静默，不提示）
        if category == "R" and not can_obtain_r_key(cid):
            return
        was_new = cid not in store.collected      # J 微反馈：捕获是否首次获取（幂等重入为 False）
        if cid not in store.collected:
            store.collected.append(cid)
        if cid not in store.clue_order:
            store.clue_order.append(cid)
        # 合并：保留基线 CLUES 中的扩展字段（如 visual_ref），不被剧本调用覆盖
        _existing = store.clue_meta.get(cid, {})
        store.clue_meta[cid] = {
            "title": title if title is not None else _existing.get("title", info.get("title", cid)),
            "text":  text  if text  is not None else _existing.get("text", info.get("text", "")),
            "category": category,
            "silent": silent,
            # P2-3 彩蛋元数据只影响呈现/全集口径，不改变 canonical ID。
            "easter_egg": bool(info.get("easter_egg", False)),
            "easter_egg_type": info.get("easter_egg_type"),
            "source_ref": info.get("source_ref"),
            # 保留视觉参考（多模态线索 P4），不因剧本重调而丢失
            "visual_ref": _existing.get("visual_ref", info.get("visual_ref")),
            # P8 跨章记忆钩子：前置 H 系线索（只读，供 UI/调试参考）
            "prerequisite_h": _existing.get("prerequisite_h", info.get("prerequisite_h", [])),
            # source_trust（Portopia 借鉴 §2.1 · 2026-10-10 P2）：来源信任三态
            # ⛔ 只改来源标注，不改 raw_description（#1）；不进 RC 前置判定；
            #    角标不可点击（#9）；不显示信任类数字分母（A.5）。缺省 verified。
            "source_trust": _existing.get("source_trust", info.get("source_trust", "verified")),
            # 🔴 2026-10-11 P6 接通（修静默失效）：`keywords` 只存在于 `data/clues.rpy`
            #   的静态表，本合并块此前从不拷贝它 ⇒ `clue_meta` 永无该键 ⇒
            #   手帐「关键词」行与 `extract_keywords()` 恒空、`keyword_bank` 永远空
            #   （整条 P6 链静默失效，自初始提交起即如此）。与 `visual_ref` 同款
            #   「`_existing` 优先、`info` 兜底」；旧存档缺该键时由 `info` 自动补齐。
            "keywords": _existing.get("keywords", info.get("keywords", [])),
        }
        # 新增：如果是 H 类线索，检查是否可以与已收集的线索组合成 R 类
        # 真相层联动：拿到 R 钥匙 → 走统一入口 on_r_key_obtained()（层内小数位微涨、
        #   绝不越过下一层整数门；封顶/钳制/辉光微亮都在 truth_layer_meter.rpy 内唯一实现）。
        # ⛔ 2026-10-02 修：原写法直接 truth_layer+=0.05、封顶写死 5.999，绕过了"不越层门"钳制，
        #   且 on_r_key_obtained() 定义了却无人调用（死函数）。现统一收口。
        if category == "R":
            record_r_key_achievement_ids()
        if was_new and category == "R":
            try:
                on_r_key_obtained(cid)
            except:
                pass
        if category == "H":
            check_combination(cid)
        # J 微反馈（2026-10 · GDD §3.1 允许 · 阅读隧道清单 §② J 类）：
        #   新获非 silent 线索 → 0.8s「＋ 手帐」角标（systems/clue_toast.rpy）；
        #   silent（U 类无声写入）不触发；幂等重入不重复触发（was_new 为 False）。
        #   不弹提示/不计数/不给结论；show_screen 失败不影响线索写入（try/except 护栏）。
        if was_new and not silent:
            try:
                unlock_achievement("first_clue")
            except Exception:
                pass
            try:
                renpy.show_screen("acquired_toast")
            except Exception:
                pass

    # ------------------------------------------------------------------
    # 已注册才解锁（判据 29ey·补5 · 玩家面防腐）
    # 背景：`unlock_clue("C_…")` 全库 6 处调用，而 `data/clues.rpy` 里 `"C_` 计数＝0 ⇒
    #   `add_clue` 对未知 id 会落一条「标题＝原始 id、正文为空」的手帐条目
    #   ⇒ 玩家面直接出现「C_真实意图」这种开发 id（撞硬红线「无开发者术语」）。
    # 处理：先查三个真源（CLUES／CLUES_H_NEW／CLUE_COMBINATIONS），命中才写；
    #   未注册一律**不写**并返回 False（调用方据此换一句不带 id 的提示）。
    #   ⛔ 不在此处凭空造条目：正文必须来自已注册数据，否则只是把空壳挪了个地方。
    # ------------------------------------------------------------------
    def unlock_clue_if_registered(cid):
        """已注册才解锁线索；未注册返回 False（不产生带开发 id 的条目）。"""
        if cid in CLUES:
            add_clue(cid)
            return True
        try:
            if CLUES_H_NEW.get(cid):
                add_clue(cid)
                return True
        except Exception:
            pass
        try:
            combo = CLUE_COMBINATIONS.get(cid)
        except Exception:
            combo = None
        if combo:
            add_clue(cid, title=combo.get("title"), text=combo.get("text"),
                     category=combo.get("cat"))
            return True
        return False

    # ------------------------------------------------------------------
    # 未解之物（U 栏）全集判定（2026-09-28 · P7 动态触发的唯一真源）
    #   依据：真相圣经「U 栏全集」（条数随立号增长，⛔ **不在注释里写死**——见下条铁律）。
    #   ⛔ 铁律：判定点不得罗列 ID、不得写死条数（立号会过时）——
    #     全集由 CLUES_U 注册表**派生**，只排除语义不属「未解之物」的两组：
    #     · U20–U50：AI 对话 scripted 线索（圣经明定语义属「知识」）
    #     · U51／U52：P5 反结局挂载用的元叙述条目（非未解之物）
    #   新增 U 条目只要不落在这两组内，即自动进入全集，无需改判定代码。
    # ------------------------------------------------------------------
    _U_AI_DIALOGUE_LO = 20      # AI 对话 scripted 线索下界（含）
    _U_AI_DIALOGUE_HI = 50      # AI 对话 scripted 线索上界（含）
    _U_NON_UNRESOLVED = frozenset(["U51", "U52"])   # P5 挂载·不计入未解之物

    def _is_unresolved_cid(cid):
        """该 U 号是否属「未解之物」口径（不属则 False）。"""
        if not isinstance(cid, str) or not cid.startswith("U"):
            return False
        # P2-3 彩蛋是作者层呼吸点，不是正式 U，不得扩大 P7 全集。
        try:
            if CLUES_U.get(cid, {}).get("easter_egg", False):
                return False
        except Exception:
            pass
        if cid in _U_NON_UNRESOLVED:
            return False
        try:
            n = int(cid[1:])
        except ValueError:
            return False
        if _U_AI_DIALOGUE_LO <= n <= _U_AI_DIALOGUE_HI:
            return False
        return True

    def restore_guillotine_clue_after_load():
        """Split the two old U05 sources without awarding a new discovery."""
        legacy = "U05"
        angle = "U_GUILLOTINE_ANGLE"
        meta = store.clue_meta
        row = meta.get(legacy, {})
        evidence_log = getattr(store, "evidence_used_log", ()) or ()
        result = next(e for h in INVESTIGATION_SITES["hellgate"]["hotspots"]
                      if h["id"] == "hs_h16" for e in h["accepts_evidence"]
                      if e.get("result_clue") == angle)
        old_angle = row.get("title") == result["result_clue_title"]
        if not old_angle and ("hs_h16", "H16") not in evidence_log:
            return
        # R12 and the dialogue U05 are recorded together in the epilogue.
        # It is safe to restore the dialogue only when its source is known.
        dialogue = not old_angle or "R12" in store.collected
        if angle not in store.collected:
            store.collected.append(angle)
        if angle not in meta:
            meta[angle] = dict(row) if old_angle else {
                "title": result["result_clue_title"], "text": result["result_clue_text"],
                "category": "U", "silent": True,
            }
        order = store.clue_order
        hidden = getattr(store, "hidden_clue_ids", ()) or ()
        positions = getattr(store, "hidden_clue_positions", {}) or {}
        # Old saves can record erasure in the position map alone. Match
        # notebook visibility: a currently visible ID takes precedence.
        was_hidden = legacy not in order and (legacy in hidden or legacy in positions)
        angle_recorded = angle in order or angle in hidden or angle in positions
        if old_angle and was_hidden and not dialogue and not angle_recorded:
            if legacy in hidden:
                hidden[hidden.index(legacy)] = angle
            if legacy in positions:
                renamed = [(angle if key == legacy else key, value)
                           for key, value in positions.items()]
                positions.clear()
                positions.update(renamed)
        elif not angle_recorded:
            if old_angle and not dialogue and legacy in order:
                order[order.index(legacy)] = angle
            else:
                order.append(angle)
        if old_angle:
            if dialogue:
                canonical = CLUES_U[legacy]
                meta[legacy] = {"title": canonical["title"], "text": canonical["text"],
                                "category": "U", "silent": True}
            else:
                if legacy in store.collected:
                    store.collected.remove(legacy)
                if legacy in order:
                    order.remove(legacy)
                meta.pop(legacy, None)

    def unresolved_clue_ids():
        """未解之物全集（ID 列表，顺序按 CLUES_U 注册序）。"""
        return [cid for cid in CLUES_U if _is_unresolved_cid(cid)]

    def has_all_unresolved():
        """U 栏是否已集齐：已获条目 ⊇ 全集（动态比较，不比对写死列表/条数）。"""
        return set(unresolved_clue_ids()).issubset(store.collected)

    # ------------------------------------------------------------------
    # 手帐解构接口（2026-09-16 · P0-B/P1-C 实装）
    #   依据：design/Meta化转译设计_崩坏系_20260916.md §5.5（原 §5.5 建议稿落盘）
    #   ⛔ 铁律：全部幂等；只动显示面（clue_meta / clue_order / runtime_annotations）；
    #      绝不碰 collected（判定面）与 timeline_marks（公平性禁区）。
    # ------------------------------------------------------------------
    def add_ink(cid, under, layer=4):
        """墨痕：给已入手帐的条目压一道「被涂掉的旧文本」（under 层，现象层措辞）。

        详情页渲染为涂改痕迹（不可读）；玩家点开 → open_ink() 后显示 under 全文。
        layer：现身层闸门——reached_layer() >= layer 后墨痕才在详情页浮现
              （默认 L4：回看时引发 meta 打击，避免过早现形破坏原作节奏）。
        幂等：已有 under 则跳过。under 是「被盖住的那层字」，不是解释、不是结论。
        """
        if cid not in store.clue_meta:
            return
        if store.clue_meta[cid].get("under") is None:
            store.clue_meta[cid]["under"] = under
            store.clue_meta[cid]["ink_layer"] = layer

    def open_ink(cid):
        """翻开墨痕：只记录状态（ink_opened[cid]=True），零判定、零提示。"""
        store.ink_opened[cid] = True

    def ink_uncovered(cid):
        """墨痕是否已翻开（UI 取数用；只读）。"""
        return bool(store.ink_opened.get(cid))

    def mutate_clue_text(cid, title=None, text=None):
        """M1 覆写：改写已入账条目的标题/正文（下次打开手帐即见新文本）。"""
        if cid not in store.clue_meta:
            return
        if title is not None:
            store.clue_meta[cid]["title"] = title
        if text is not None:
            store.clue_meta[cid]["text"] = text

    def replace_clue(cid, title=None, text=None, category=None, under=None):
        """M4 身份置换：同一 cid 换一副面孔（cid / collected / clue_order 均不动）。"""
        if cid not in store.clue_meta:
            return
        if title is not None:
            store.clue_meta[cid]["title"] = title
        if text is not None:
            store.clue_meta[cid]["text"] = text
        if category is not None:
            store.clue_meta[cid]["category"] = category
        if under is not None:
            store.clue_meta[cid]["under"] = under

    def hide_clue(cid):
        """M3 隐藏：从显示面移除（clue_order 删除），判定面 collected 不动。

        效果：条目从手帐列表消失；has(cid) 仍为 True。
        2026-09-16 起：同步记入 store.hidden_clue_ids（保序），
          notebook UI 左栏据此在**原位置**渲染一行「（已抹）」占位——空缺本身即叙事。
        2026-09-16 14:0x 修正：追加记录 original index（store.hidden_clue_positions）
          ——避免 UI 把占位行 append 到末尾（真机截图 q1/q4 抓到的坑）。
        ⛔ 仅用于「手帐被谁动过」的 meta 挂点；使用前确认该 cid 无后置正剧依赖。
        ⛔ C.09：只碰 clue_order + hidden_clue_ids + hidden_clue_positions；
          collected / timeline_marks 全不动。
        """
        if cid in store.clue_order:
            # 记录被移除时的原位置（在 remove 之前取；之后 index 无效）
            if not hasattr(store, "hidden_clue_positions"):
                store.hidden_clue_positions = {}
            store.hidden_clue_positions[cid] = store.clue_order.index(cid)
            store.clue_order.remove(cid)
        if not hasattr(store, "hidden_clue_ids"):
            store.hidden_clue_ids = []
        if cid not in store.hidden_clue_ids:
            store.hidden_clue_ids.append(cid)

    def append_annotation(cid, layer, line):
        """M2 动态追记：写入运行时追记表（与 CLUE_ANNOTATIONS 合并显现）。

        纪律 C.3b：只写「追问」不写「结论」。幂等：同 (cid, layer, line) 不重复。
        """
        if cid not in store.runtime_annotations:
            store.runtime_annotations[cid] = []
        if (layer, line) not in store.runtime_annotations[cid]:
            store.runtime_annotations[cid].append((layer, line))

    def trust_choice(stance, cid, line=None, layer=None):
        """P2-D 信任度杠杆：终局对质点「采信/质疑叙述者的记录」（2026-09-16 实装）。

        stance="trust" → trust_kazuki +5；"doubt" → -5 并即时浮出一条追问
        （append_annotation；layer 取传参与当前达成层的较大者＝立即可见）。
        ⛔ 纪律：line 只写追问（C.3b）；不判对错、不计数、不显示信任度
           （trust_kazuki 0-100 后台累计，UX 铁律"不显示给玩家"）。
        用法（剧本 menu 内）：$ trust_choice("doubt", "R12", "——……？", 4)
        """
        lv_now = max(getattr(store, "layer", 0),
                     getattr(persistent, "max_layer_ever", 0))
        lv = max(int(layer) if layer else 0, lv_now)
        if stance == "doubt":
            bump("trust_kazuki", -5)
            if line:
                append_annotation(cid, lv, line)
        else:
            bump("trust_kazuki", 5)

    def check_combination(new_cid):
        """检查新获得的 H 类线索是否可以与已收集的线索组合成 R 类。
        
        激活条件：当 H 类线索是某个组合的一部分，且该组合的其他部分都已收集时，
        在手帐界面显示提示（触发式，非随时可用）。
        """
        for r_cid, combo in CLUE_COMBINATIONS.items():
            if r_cid in store.collected:
                continue  # 已经揭示过了
            
            # 检查是否满足组合条件
            required = combo["required"]
            if new_cid in required:
                # 新线索是组合的一部分，检查其他部分是否已收集
                other_cids = [c for c in required if c != new_cid]
                if all(c in store.collected for c in other_cids):
                    # 可以组合，提示玩家
                    show_combination_hint(new_cid, other_cids, r_cid)

    def attempt_combination(cid1, cid2):
        """尝试组合两条线索，返回 (success, r_cid, error_count, feedback_msg)。

        P7 部分反馈门控：
        - success=True: 完全正确（R 钥匙揭示）
        - success=False, error_count<=tolerance: 部分正确，返回模糊反馈文案
        - success=False, error_count>tolerance: 完全错误，无提示
        """
        key = tuple(sorted((cid1, cid2)))
        # 确保 pending_r_keys 存在（幂等初始化）
        if not hasattr(store, "pending_r_keys"):
            store.pending_r_keys = set()
        selected = {cid1, cid2}
        partial_match = None
        for r_cid, combo in CLUE_COMBINATIONS.items():
            required = set(combo["required"])
            if len(selected) == 2 and selected == required:
                # 组合正确：一律先进待确认池（pending 只增不减，保 P0-3 语义）
                store.pending_r_keys.add(r_cid)
                if key not in store.attempt_keys:
                    store.attempt_keys.add(key)
                    store.attempt_log.append({"c1": cid1, "c2": cid2})
                # 🔴 2026-09-28：按「是否层门钥匙」分流（详见 docstring）
                _is_layer_key = any(r_cid in _grp
                                    for _grp in LAYER_CONFIRMATION_GROUPS.values())
                if _is_layer_key:
                    # 层门钥匙：保持静默，error_count=0 表示"需等待门控"
                    return True, r_cid, 0, None
                # 非层门钥匙（R14/R15/R16）：立即揭示，恢复 09-16 组合设计
                if r_cid not in store.collected:
                    add_clue(r_cid, title=combo["title"], text=combo["text"])
                return True, r_cid, 0, None

            # P7: 替换一条线索同时产生缺项和多余项，只计一次。
            error_count = max(len(required - selected), len(selected - required))
            if partial_match is None and 0 < error_count <= combo.get("tolerance", 0):
                partial_match = (error_count, combo)

        # 完全命中优先，只有找不到确切组合才给部分正确的反馈。
        if key not in store.attempt_keys:
            store.attempt_keys.add(key)
            store.attempt_log.append({"c1": cid1, "c2": cid2})
        if partial_match is not None:
            error_count, combo = partial_match
            # 使用 Ren'Py 随机源，让存档和回滚保持一致。
            feedback = renpy.random.choice(combo.get("partial_feedback", ["再想想。"]))
            return False, None, error_count, feedback
        return False, None, 2, None

    def check_layer_lock(layer):
        """P0-3 成组静默锁定：提交层解答时整体校验该层所需 R 钥匙。

        检查该层确认组（LAYER_CONFIRMATION_GROUPS[layer]）中的所有 R 钥匙
        是否都已在 pending_r_keys 待确认池中。

        返回：
          True  —— 该层所有 R 钥匙集齐，一次性揭示全部，层门可开启
          False —— 缺任一个 R 钥匙，静默失败（不提示、不计数）

        纪律（P0-3 红线）：
          - 不做「错误次数」「完成度 X/Y」任何分母显示（铁律 A）
          - 不做弹框解释缺哪个
          - pending_r_keys 只增不减（玩家尝试过的正确组合永久保留，防回退丢失）
          - 已揭示的 R 钥匙不重复揭示（幂等）
        """
        if not hasattr(store, "pending_r_keys"):
            store.pending_r_keys = set()
        required = LAYER_CONFIRMATION_GROUPS.get(layer, [])
        if not required:
            return True  # 该层无确认组要求，直接通过
        # 检查是否全部集齐（推理拼图待确认池 OR 已收集——N节点可能直接add_clue）
        all_collected = all(r in store.pending_r_keys or r in store.collected for r in required)
        if not all_collected:
            return False  # 静默失败
        # 一次性揭示该层所有 R 钥匙（已揭示的跳过，幂等）
        for r_cid in required:
            if r_cid not in store.collected and r_cid in CLUE_COMBINATIONS:
                combo = CLUE_COMBINATIONS[r_cid]
                add_clue(r_cid, title=combo["title"], text=combo["text"])
        return True

    def get_pending_r_keys():
        """获取当前待确认的 R 钥匙列表（供调试/UI 使用，不向玩家展示）。"""
        if not hasattr(store, "pending_r_keys"):
            return []
        return sorted(store.pending_r_keys)

    def show_combination_hint(new_cid, other_cids, r_cid):
        """提示玩家有线索可以组合。
        
        在手帐界面显示提示（触发式，非随时可用）。
        """
        if not hasattr(store, "combination_hints"):
            store.combination_hints = []
        
        # 检查是否已有相同提示（避免重复）
        for hint in store.combination_hints:
            if hint["r_cid"] == r_cid:
                return  # 已有提示，不重复
        
        # 在手帐界面显示提示
        store.combination_hints.append({
            "new_cid": new_cid,
            "other_cids": other_cids,
            "r_cid": r_cid,
            "hint": CLUE_COMBINATIONS[r_cid]["hint"],
        })

    def get_combination_hints():
        """Render saved hints only while the current clue state permits them."""
        collected = getattr(store, "collected", ()) or ()
        hidden = getattr(store, "hidden_clue_ids", ()) or ()
        pending = getattr(store, "pending_r_keys", ()) or ()
        visible = []
        seen = set()
        for row in getattr(store, "combination_hints", ()) or ():
            r_cid = row.get("r_cid") if isinstance(row, dict) else None
            if not isinstance(r_cid, str) or r_cid in seen:
                continue
            combo = CLUE_COMBINATIONS.get(r_cid)
            if not combo or r_cid in collected or r_cid in pending or r_cid in hidden:
                continue
            if any(h not in collected or h in hidden for h in combo["required"]):
                continue
            visible.append(dict(row, hint=combo["hint"]))
            seen.add(r_cid)
        return visible

    # ------------------------------------------------------------------
    # P6 词库式线索索引（2026-10-04）
    #   store.keyword_bank = list of str，存储玩家已提取的关键词
    #   extract_keywords(cid) 从线索元数据提取 keywords 字段
    # ------------------------------------------------------------------
    store.keyword_bank = []

    def extract_keywords(cid):
        """从线索元数据提取 keywords 字段，追加到 store.keyword_bank（幂等）。

        返回：list of str — 本次提取到的关键词（可能为空）。
        """
        if cid not in store.clue_meta:
            return []
        _kws = store.clue_meta[cid].get("keywords", [])
        if not _kws:
            return []
        # 幂等：只追加未在 bank 中的词
        _added = [kw for kw in _kws if kw not in store.keyword_bank]
        store.keyword_bank.extend(_added)
        return _added

    def extract_keywords_ui(cid):
        """UI 包装：吞掉 extract_keywords 的返回值（⛔ 不可把 extract_keywords 直接作 action）。

        🔴 2026-10-11 修：Ren'Py 约定 —— Function action 的 callable 返回非 None
        即「结束当前交互」（SDK 原文 `renpy/common/00action_other.rpy:572-574`：
        "If the function returns a non-None value, the interaction stops and
        returns that value."）。extract_keywords 首次提取必返回**非空 list**
        ⇒ 直接作 `Function(extract_keywords, cid)` 会把手帐一按即关
        （`_standalone=True` 四入口）／推进宿主对话（S 键 overlay 语境）。
        本项目同族前例（照抄形态）：`systems/diagram_system.rpy:208`、
        `systems/hypothesis_system.rpy:22/525`（`hs_submit_ui` 吞返回值）、
        `systems/notebook_3d.rpy:788-789/808-812`（原 return True/False 致
        「手账翻一页即被关闭」的真机报障）。

        ⛔ 一律 return None；提取结果由同屏「（已记下）」只读反馈呈现，
        不靠返回值传递，也不弹提示、不计数（C3）。
        """
        extract_keywords(cid)
        return None

    def get_keyword_bank():
        """返回词库全部内容（供 UI 渲染）。"""
        if not hasattr(store, "keyword_bank"):
            return []
        return list(store.keyword_bank)

    def can_analyze():
        """检查分析系统是否可用（至少有一条 H 类线索）。"""
        return len(clues_by_cat("H")) > 0

    def bump(counter, delta):
        """counter 增减，带 min/max 夹取（范围见 data/variables.rpy COUNTER_RANGE）。"""
        lo, hi = COUNTER_RANGE.get(counter, (None, None))
        v = getattr(store, counter) + delta
        if lo is not None:
            v = max(lo, v)
        if hi is not None:
            v = min(hi, v)
        setattr(store, counter, v)

    def set_layer(n):
        """升层：写单稿 layer，并刷新跨稿 max_layer_ever（供追记/谱系图）。
        2026-09-14 方案C：真正升层时触发追记浮层（对话框显示最新一条追问）。"""
        store.layer = n
        _old = getattr(persistent, "max_layer_ever", 0)
        if n > _old:
            persistent.max_layer_ever = n
            # 方案C：升层后检查是否有新追记解锁，有则写入 latest_annotation
            # （tracing_overlay.rpy 定义；say screen 读取并渲染浮层）
            try:
                update_latest_annotation(n)
            except Exception:
                pass
            # 排除三态（Portopia 借鉴 §1 P1）：L4 达成 → 已排除卡翻转 revisited
            # （D-20 P3 特例：L4 解锁后 P-P3 卡追记浮现「这个读法是错的」）
            # ⛔ 静默单向翻转：不演出、不弹提示、不回退（约束 #9/A.5）。
            try:
                if n >= 4:
                    hs_mark_revisited(min_layer=4)
            except Exception:
                pass
            # 听觉畸变（弟切草借鉴）：真正升层时把环境床音抽到本层系数（L6 全静）。
            # 运行时调用，audio_map 早已加载；异常静默，不拦升层。
            try:
                apply_layer_audio(n)
            except Exception:
                pass
            # 真相层渐晕（2026-10-07 四不准则）：⛔ 不再随 set_layer 常驻驱动——
            #    常驻渐晕＝泄底结构（玩家会联想"有 6 档真相"）+ 出戏。
            #    函数保留在 systems/layer_vignette.rpy，仅在关键叙事节点显式调用。
            #    异常静默，不拦升层。（原调用 _apply_layer_vignette(n) 已移除）

    def current_layer():
        return store.layer

    def record_ending(layer, week=None):
        """记录一次结局（跨稿元状态；供谱系图 / 复盘）。

        week（EP-03 S03）：达成结局时所处周目（run state week_count）。
          缺省 None → 取当前 store.week_count。
        写入分两路（相互独立、均幂等）：
          · ADR-004 既有语义（不变）：persistent.achieved_endings 追加 layer；
            persistent.max_layer_ever 取 max
          · ADR-007 周目层（新增接入）：record_ending_reached(layer, week) 推进
            persistent.week_ever_reached（历史最高周目）并置位 persistent.locked_features
        """
        if layer not in persistent.achieved_endings:
            persistent.achieved_endings.append(layer)
        _old = getattr(persistent, "max_layer_ever", 0)
        if layer > _old:
            persistent.max_layer_ever = layer
            # 2026-09-14 方案C：结局升层时同样触发追记浮层
            try:
                update_latest_annotation(layer)
            except Exception:
                pass
        # --- ADR-007 周目层接入（EP-03 S03）：最小侵入，既有两路语义不动 ---
        _wk = week if week is not None else getattr(store, "week_count", 1)
        record_ending_reached(layer, _wk)
        # --- 结局自动存档（C-5 槽位 meta · 2026-09-18）---
        #   通关时自动写入 ending-E{layer} 命名槽，读档界面结局行可直达
        try:
            renpy.save("ending-E{}".format(layer), extra_info="结局 E{}".format(layer))
        except Exception:
            pass
        # 2026-12-10：成就——第一次迎来一个结局（幂等；⛔ 不参与结局判定）
        try:
            unlock_achievement("first_ending")
        except Exception:
            pass
        # 🔧 2026-10-10 修：原此处**重复调用** record_ending_reached（L521 已调）——
        #   虽因幂等不出错，但会让「周目推进」的调用点语义含混。
        #   ⛔ 周目推进的唯一入口＝上方 L521（本次删除第 2 次调用）。
        #   备份：flags.rpy.bak_dupfix_*

    # ==================================================================
    # 🔴 失败结局 / 回主线足迹：**独立于层号**的两个登记函数
    #   （2026-10-11 主人裁定 A+C1；判据 35ea）
    # ==================================================================
    # ⭐ 来历（取证）：5 处坏结局（d1_gate_wrong / d4_snow_killed / _lost /
    #   _death / d7_cost_skip）原先都调 `record_ending(N)`，而 N 是**层号**
    #   （week.rpy:43 `week_for_layer` 权威）⇒ 连带污染：
    #     · `persistent.achieved_endings` 追加 1 或 2
    #       ⇒ 玩家面 6 个消费者误报：结局档案显示「〔E1〕演出说」、
    #         陈列馆「死结局」区把它当一层解答、读档页「回到结局」指向被覆盖的
    #         `ending-E1`/`ending-E2`、成就「初见解答·达成任意结局」被死法点亮。
    #     · `persistent.max_layer_ever` 被顶高 ⇒ 追记 / 卡片解锁 / 心理倾向提前。
    #     · `renpy.save("ending-E{}")` 覆盖真结局的命名槽。
    #     · `ending_weeks` / `ending_variant_seen` 被写入（层 1「曾这样收束」）。
    #   ⇒ 现改为**独立键 ＋ 有序 append ＋ 当场收尾屏**，照抄既有 `l4_variants`
    #     先例（screens.rpy:1649-1660：层号记层、独立键记变体性质，玩家面不暴露层号）。
    #   ⛔ 铁律：本函数**不写** achieved_endings / max_layer_ever / ending_weeks /
    #     ending_variant_seen / ending-E* 槽位，⛔ 不推进周目。
    def register_bad_end(bad_id):
        """登记一次**失败结局**（死亡 / 迷失 / 误判密室 / 中途离席）。

        语义：玩家走进了走不回来的那一条 ⇒ ⛔ 不是「一层的解答」。
        写入：`persistent.e_bad_ends` **有序 append**（幂等：同 id 只记首次）。
        """
        _lst = getattr(persistent, "e_bad_ends", None)
        if _lst is None:
            _lst = []
            persistent.e_bad_ends = _lst
        if bad_id not in _lst:
            _lst.append(bad_id)

        # 2026-12-10：成就——第一次走进走不回来的那一条（⛔ 不写层号/结局值）
        try:
            unlock_achievement("first_bad_end")
        except Exception:
            pass

    def register_rejoin_trace(trace_id):
        """登记一次**回主线足迹**（走到了别处，但主线继续）。

        语义：⛔ 不是失败、⛔ 不是结局——只是「你曾经到过那里」。
        写入：`persistent.e_rejoin_traces` **有序 append**（幂等：同 id 只记首次）。
        """
        _lst = getattr(persistent, "e_rejoin_traces", None)
        if _lst is None:
            _lst = []
            persistent.e_rejoin_traces = _lst
        if trace_id not in _lst:
            _lst.append(trace_id)


# ------------------------------------------------------------------
# P1-3 对话框文字层异变（2026-09-20）
#   ⛔ 铁律：只动 say screen 显示面；绝不碰 collected / timeline_marks /
#      判定链 / 历史记录原文。一周目幂等跳过（建立信任是手帐解构 §5.1 第一步）。
#   关联：三类AVG玩法借鉴清单 §五-②；design/P1-3_对话框文字层异变_设计方案_20260920.md
# ------------------------------------------------------------------
init python:
    store.text_glitch_text = None      # 当前异变覆盖文本，None=正常显示原文
    store.text_glitch_duration = 1.5   # 异变持续时长（秒）

    def start_text_glitch(glitch_text, duration=1.5):
        """启动对话框文字异变：二周目门控，一周目幂等跳过。

        参数：
          glitch_text — 异变期间显示的文本（涂黑块/漏字版/乱码版）
          duration    — 持续秒数，到期自动调用 end_text_glitch() 恢复原文

        行为：
          1. 一周目（check_week2_unlocked()=False）→ 直接 return，零副作用
          2. 二周目 → 设置 text_glitch_text + text_glitch_duration
          3. renpy.restart_interaction() 触发 say screen 重绘
          4. say screen 内 timer 倒计时 duration 后自动调用 end_text_glitch()

        幂等：重复调用以最后一次为准（覆盖前值）。
        """
        if not check_week2_unlocked():
            return
        store.text_glitch_text = glitch_text
        store.text_glitch_duration = duration
        renpy.restart_interaction()

    def end_text_glitch():
        """结束文字异变，恢复原文。幂等：已结束则零副作用。"""
        if store.text_glitch_text is not None:
            store.text_glitch_text = None
            renpy.restart_interaction()


# ------------------------------------------------------------------
# P1-1 案发现场勘验屏（2026-09-20）
#   玩家主动点击场景物证收集 H 类线索，替代文本自动投放。
#   零判定：只动 collected 显示面（与原文本投放一致），不碰判定链。
#   关联：data/investigation_sites.rpy（现场与热点数据表）
#         screens.rpy screen investigation（勘验屏 UI）
# ------------------------------------------------------------------
# 特写可在一个 screen 交互尚未结束时打开并存档；default 使其始终进入存档数据。
default investigation_closeup = None
default investigation_finishing = {}
default selected_evidence = None
default ambient_seen = {}
default investigation_unlocked_hotspots = {}
default hellgate_ritual_step = 0
default hellgate_ritual_done = False

default notebook_r08_room_seen = False  # saved per run, not reset with hotspot UI
default investigation_collected = {}  # site_id -> set of clue_id
default investigation_left = {}       # site_id -> True（已离开）/ False（仍在现场）
default investigation_left_ready = False
# 调查足迹需要写进存档，不能只在 init 里创建一个字典。
default day_window_order = {}

init python:
    def reset_investigation(site_id):
        """勘验开始前重置收集状态（幂等）。"""
        if site_id == "makkato_room" and "R08" in store.investigation_collected.get(site_id, ()):
            store.notebook_r08_room_seen = True  # Preserve a recorded source in older saves.
        store.investigation_collected[site_id] = set()
        # 2026-11-16：进场即标「未离开」——中途存档读档时不得把它当已离开补满
        store.investigation_left[site_id] = False
        store.investigation_left_ready = True
        # 清理物证交互状态：每次进入勘验现场，选中态/闪光/防重复计数全部重置
        store.selected_evidence = None
        store.combine_flash = False
        store.evidence_use_flash = False
        store.evidence_used_log = set()
        # 🔴 2026-10-11 修 Bug#E1：物证袋**筛选**必须随进场复位。
        #   原只在 `clear_evidence_selection()`（场景选择屏/离开勘验屏时）复位 ⇒
        #   玩家把筛选切到「文档」后进下一现场，`evidence_filter` 仍是 "document"：
        #   地狱之门所需物证（H16/H18/H20/H19）**全为 object** ⇒ 物证袋里一件都看不见，
        #   P2-A 仪式（H18→H16→H20 顺序使用）**无法完成**。
        #   实测：进 hellgate 后物证袋仅剩 document 类 2 件（运行时探针 _ext_probe）。
        #   ⚠️ 「全部」按钮恒在屏上（screens.rpy:3028）⇒ 玩家可自救，非硬性卡死，但属
        #   明显的体验缺陷与"持有却用不了"的误导。
        store.evidence_filter = "all"
        store.investigation_finishing[site_id] = False  # 收束过渡复位（打磨4）
        store.investigation_closeup = None  # 关闭可能残留的特写
        store.hotspot_ripple = None  # 上个现场的点击反馈不带进新现场
        store.investigation_backdrop = None
        _ritual_reset(site_id)  # P2-A：重置地狱之门仪式进度
        # 🆕 B-★2 自发异常（2026-10-03·纸嫁衣借鉴）：进场自动播一条环境异常旁白
        #   ⛔ 零分母：不进收集统计、不显示"异常"字样、⛔ 不投任何线索
        #   ⛔ 每现场每 run 一次（_anomaly_seen 幂等），二周目不重播
        if not hasattr(store, "_anomaly_seen"):
            store._anomaly_seen = set()
        # 2026-11-19 修（数据迁版）：数据已改为**现场内字段**（investigation_sites.rpy 各 site
        #   的 "ambient_anomaly"），此处读取改为「先现场内、再回落顶层表」——两种结构都兼容。
        #   ⛔ 只读顶层表 ⇒ 取值为 None ⇒ 自发异常旁白 0 触发（运行时读数：top_level=None /
        #   site_level='（电扇在转。屋里没有别人。）'）。
        _site_data = INVESTIGATION_SITES.get(site_id) or {}
        _anom = ((_site_data.get("ambient_anomaly") if isinstance(_site_data, dict) else None)
                 or (INVESTIGATION_SITES.get("ambient_anomaly") or {}).get(site_id) or "").strip()
        if _anom and site_id not in store._anomaly_seen:
            store._anomaly_seen.add(site_id)
            try:
                renpy.notify(_anom)
            except Exception:
                pass

    def collect_investigation_clue(site_id, clue_id, title, text, defer_finish=False,
                                   silent=False, record_ritual=True, grant_clue=True):
        """玩家点击热点收集线索：add_clue + 记录（幂等）。
        defer_finish=True 时暂不触发收束（用于先弹特写、关闭后再收束）。
        silent=True 时不弹「＋手帐」角标（兜底补收/读档迁移用）。
        record_ritual=False 时不写 P2-A 仪式点击序列（非玩家点击路径）。
        grant_clue=False 用于重读已有线索，只记录本次勘验，不改写手帐。"""
        if site_id not in store.investigation_collected:
            store.investigation_collected[site_id] = set()
        if clue_id not in store.investigation_collected[site_id]:
            _cid = resolve_flag_id(clue_id)
            if grant_clue:
                _category = CLUES.get(_cid, CLUES_H_NEW.get(_cid, {})).get("cat", _cid[:1])
                if _category == "R" and not can_obtain_r_key(_cid):
                    return
                # Keep the deduction already recorded through another R08 source.
                if (site_id, _cid) == ("makkato_room", "R08") and has(_cid) and _cid in store.clue_meta:
                    add_clue(clue_id, silent=silent)
                else:
                    add_clue(clue_id, title=title, text=text, silent=silent)
            store.investigation_collected[site_id].add(clue_id)
            if (site_id, _cid) == ("makkato_room", "R08"):
                store.notebook_r08_room_seen = True
        if record_ritual:
            _ritual_record_click(site_id, clue_id)  # P2-A：记录地狱之门仪式点击顺序
        # 打磨4：集齐最后一个required → 触发收束过渡（skip模式不触发，直接返回）
        if not defer_finish and not getattr(config, "skipping", False) and investigation_complete(site_id):
            if not store.investigation_finishing.get(site_id, False):
                store.investigation_finishing[site_id] = True
                try:
                    play_ui_sfx("investigate_done", volume=0.18)
                except Exception:
                    pass

    def investigation_complete(site_id):
        """检查该现场 required 线索是否全部收集。
        free_mode 现场（如开棺后的入殓所，线索已由剧情投放）不自动收束，
        由玩家点「（离开）」手动退出，便于自由调查。"""
        site = INVESTIGATION_SITES.get(site_id)
        if not site:
            return True
        if site.get("free_mode"):
            return False
        collected = store.investigation_collected.get(site_id, set())
        return all(req in collected for req in site["required"])

    def investigation_required_all(site_id):
        """地图卡「✓ 已调查」判据（2026-11-16）：该现场 required **全部**收齐。
        背景：原卡面用单线索 `has('H18')` ⇒ 只拿小孔就显示已调查，但 H16/H19 仍缺，
             与「未点满不放行」的语义不符；本函数把地图口径与勘验收束口径统一。
        ⛔ free_mode / 无 required / 未登记现场 ⇒ 恒 False（同 has('H_NONE')，
           不可空返 True——`_eval_investigation_condition` 对空表达式会 fail-open）。
        """
        site = INVESTIGATION_SITES.get(site_id)
        if not site or site.get("free_mode"):
            return False
        required = site.get("required") or []
        if not required:
            return False
        collected = store.investigation_collected.get(site_id, set())
        return all(req in collected for req in required)

    def force_investigation_finishing(site_id):
        """screen兜底：complete但finishing未置位时补触发（含收束闷钟）。"""
        if (not store.investigation_closeup and investigation_complete(site_id)
                and not store.investigation_finishing.get(site_id, False)):
            store.investigation_finishing[site_id] = True
            try:
                play_ui_sfx("investigate_done", volume=0.18)
            except Exception:
                pass

    def _collect_missing_required(site_id, silent=True, record_ritual=True):
        """乙方案（2026-11-16 主人裁定）：提前点「（离开）」时静默补齐 required。
        ⛔ 零分母：不提示、不计数、不播完成音、不弹「＋手帐」——只把该现场必收的线索
           补进手帐，使「提前离开」路径与原文本投放的线索集合一致，防推理链缺线（不卡关）。
        ⛔ 只补 required 里、且数据表确有 H/R 热点的条目；ambient 不参与。
        """
        site = INVESTIGATION_SITES.get(site_id, {})
        if site.get("free_mode"):
            return
        collected = store.investigation_collected.get(site_id, set())
        for clue_id in site.get("required", []):
            if clue_id in collected:
                continue
            for hs in site.get("hotspots", []):
                if hs.get("clue_id") == clue_id and hs.get("type") in ("H", "R"):
                    # defer_finish=True：不触发收束过渡/完成音，离场路径保持静默
                    collect_investigation_clue(site_id, hs["clue_id"], hs["title"], hs["text"],
                                               defer_finish=True, silent=silent,
                                               record_ritual=record_ritual)
                    break

    def _backfill_visited_required():
        """读档兼容（2026-11-16）：对**已离开**、且可能在乙方案前提前离开的现场补 required。
        ⛔ 只在读档后调用；不记仪式点击、不弹 toast、不播完成音；add_clue 幂等。
        判定面：
          · 本次运行写过 `investigation_left` ⇒ 只补 True（已离开）的现场；
            中途存档（False）不补，保留剩余搜证。
          · 旧档无标记（`investigation_left_ready=False`）⇒ 兼容旧行为：补所有进入过的现场，
            并回写标记，避免下次读档反复走兼容分支。
        """
        try:
            if not getattr(store, "investigation_left_ready", False):
                visited = list(store.investigation_collected.keys())
                for site_id in visited:
                    store.investigation_left[site_id] = True
                store.investigation_left_ready = True
            else:
                visited = [sid for sid, left in store.investigation_left.items() if left]
        except Exception:
            return
        for site_id in visited:
            _collect_missing_required(site_id, silent=True, record_ritual=False)

    def prepare_investigation(site_id, backdrop=None):
        """新进场才重置；主动快进走与离场相同的静默补齐，不代领可选热点。"""
        reset_investigation(site_id)
        store.investigation_backdrop = backdrop
        if renpy.is_skipping():
            finish_investigation(site_id)
            return False
        return True

    def finish_investigation(site_id):
        store.investigation_left[site_id] = True
        _collect_missing_required(site_id, record_ritual=False)

    def start_investigation(site_id, backdrop=None):
        """供存量调试探针使用；剧情统一使用可恢复勘验进度的 play_investigation。"""
        if prepare_investigation(site_id, backdrop):
            renpy.call_screen("investigation", site_id)
            finish_investigation(site_id)


    # ------------------------------------------------------------------
    # P2-1 环境叙事物件（2026-09-20）
    #   场景中「无关」物件点击触发一句旁白，承担环境叙事与伏笔。
    #   纯氛围：不投放线索、不影响判定、可全部错过。
    #   复用 P1-1 勘验屏热点组件（type="ambient"）。
    # ------------------------------------------------------------------
    def play_ambient(site_id, ambient_id, narration, clue_id=None):
        """环境物件点击：播放旁白（renpy.notify）+ 记录（幂等）。
        可选 clue_id：静默投放 U 类线索（add_clue 幂等，重复投放无害）。
        纯氛围物件不传 clue_id；有对应 U 类的物件传 clue_id，作为玩家主动探索获取路径。
        """
        if site_id not in store.ambient_seen:
            store.ambient_seen[site_id] = set()
        if ambient_id not in store.ambient_seen[site_id]:
            store.ambient_seen[site_id].add(ambient_id)
        # 🔴 2026-10-31 按长度分流（判据 35zu）：
        #   screen notify 的 timer 只有 3.25 秒（screens.rpy:2565），中文约 7 字/秒
        #   ⇒ 只读得完约 23 字。全库 narration/revisit_narration 有 2 条超 60 字
        #   （investigation_sites.rpy:449 72 字 / :453 64 字，均为「重访旁白」），
        #   notify 一闪而过 ⇒ 玩家读不完。
        #   ⇒ 短句仍走 notify（保留"点了就弹、不打断探索"的手感，⛔ 不改 70 条既有体感）；
        #     长句走 renpy.say 进对话流（玩家点击推进，无时长上限）。
        if narration and len(narration) > 60:
            try:
                renpy.say(None, narration)
            except Exception:
                renpy.notify(narration)   # 兜底：不可交互上下文退回原行为
        else:
            renpy.notify(narration)
        # 可选：静默投放 U 类线索（玩家主动探索获取路径；add_clue 幂等）
        if clue_id:
            add_clue(clue_id, silent=True)

    # ------------------------------------------------------------------
    # 物件异化·现象重读（B-1b · 2026-10-10 主人核准 · §2.6）
    #   ⛔ 现场不变，变的是玩家"此刻能读出什么"：重读版旁白只引用真相圣经
    #     §0.2/§0.1/原作 L 明文的物理事实，零归因（谁干的/为什么不得写进现象旁白）。
    #   触发条件：热点有 revisit_narration 字段 ＋ has(revisit_gate) 满足 ＋
    #     get_window_visits(cur-1) 含该地点（玩家前一日在自由窗查过此地）。
    #   ⛔ 叙述者腔（铁律 3）：不出现"你上次查过/第 N 次来"——玩家自己记得，系统不替他数。
    #   ⛔ 零分母（A.5）：重读版不额外投放任何线索/进度，纯现象层旁白切换。
    # ------------------------------------------------------------------
    # 🔴 2026-10-10 bug 修复：勘验屏 site_id 与窗口卡 map_id 命名不一致——
    #   INVESTIGATION_SITES 键（storage/lake_boat）≠ INVESTIGATION_MAP 卡 id
    #   （storage_room/lakeboat），导致 _should_show_revisit 用 site_id 查
    #   get_window_visits 永远 false（储藏室/湖船 4 处重读版成死代码）。
    #   修复：site_id → map_id 映射后比对；新增站点须在此注册（探针断言 8 校验）。
    _SITE_TO_MAP_ID = {
        "hellgate": "hellgate",
        "ito_room": "ito_room",
        "arima_room": "arima_room",
        "hisae_room": "hisae_room",
        "ossuary": "ossuary",
        "storage": "storage_room",
        "lake_boat": "lakeboat",
    }

    def _should_show_revisit(site_id, hs):
        """判断热点是否应显示"现象重读版"旁白（B-1b）。
        条件：revisit_narration 存在 ＋ revisit_gate（H 或 H 列表）满足 ＋ 前一日查过该地点。
        🔴 site_id → map_id 映射后比对 get_window_visits（两表 id 命名不一致）。"""
        _rv = hs.get("revisit_narration")
        if not _rv:
            return False
        _gate = hs.get("revisit_gate")
        if _gate:
            _req = _gate if isinstance(_gate, (list, tuple)) else [_gate]
            if not all(has(_h) for _h in _req):
                return False
        _cur = int((ai_config or {}).get("current_day", 7) or 7)
        if _cur <= 1:
            return False
        # 🔴 Bug#28 修正：原只查"前一日"（get_window_visits(_cur-1)）——玩家 d3 查过储藏室、
        #   d5 才重访（隔日）会丢失重读（规格 B3 只测"同日/次日"，未覆盖隔日）。
        #   改为查"任何之前日"（≤ _cur-1）：只要曾在窗内查过该地点，重读就触发。
        #   ⛔ 不含同日（range 从 2 到 _cur-1）——B3"同日不切"语义保持。
        _map_id = _SITE_TO_MAP_ID.get(site_id, site_id)  # 未注册站点退化为自身 id
        for _d in range(2, _cur):
            if _map_id in get_window_visits(_d):
                return True
        return False


    # ------------------------------------------------------------------
    # 调查阶段体验升级（2026-09-20 · MVP）
    #   物证袋（选中/使用/组合）+ 场景选择屏 + 调查阶段入口
    #   关联：design/调查阶段体验升级_信息版道具系统_挂点方案_20260920.md
    #   数据：data/evidence_cards.rpy / data/investigation_map.rpy
    # ------------------------------------------------------------------

    # 🆕 B-★1 道具作钥匙（2026-10-03·纸嫁衣借鉴）：site_id -> {已开启热点id}
    #   ⛔ 零分母：此表**只增不减、不进任何进度显示**，玩家看不到"还锁着几处"。
    #   ⛔ 单周目有效（随 save 回滚），跨周目不继承——钥匙得重新找。
    def select_evidence(evidence_id):
        """选中/取消选中物证。
        已选中同一物证→取消；已选中另一物证→先尝试现场组合，命中则清除选中，未命中（静默）则切换。"""
        if not can_select_evidence(evidence_id):
            return
        selected = get_selected_evidence()
        if selected == evidence_id:
            store.selected_evidence = None
            return
        if selected is not None:
            _ok, _rid = try_combine_evidence(selected, evidence_id)
            if _ok:
                store.selected_evidence = None
                return
            # 组合未命中：守推理静默铁律，不提示，切换选中到新物证
        store.selected_evidence = evidence_id

    def clear_evidence_selection():
        """清除物证选中状态（离开勘验屏/场景选择屏时调用）。"""
        store.selected_evidence = None
        store.evidence_filter = "all"          # 重置物证袋筛选
        store.combine_flash = False
        store.evidence_use_flash = False
        store.evidence_used_log = set()

    def use_evidence_on_hotspot(site_id, hotspot_id, evidence_id):
        """在勘验屏热点上使用物证。返回 (success, result_text)。
        同一物证在同一热点只播放一次结果（防重复），但仪式交互不受此限。"""
        if not evidence_id or not has(evidence_id):
            return False, None
        # 防重复：记录已使用过的 (hotspot, evidence) 组合
        if not hasattr(store, "evidence_used_log"):
            store.evidence_used_log = set()
        _use_key = (hotspot_id, evidence_id)
        _already_used = _use_key in store.evidence_used_log
        site = INVESTIGATION_SITES.get(site_id, {})
        for hs in site.get("hotspots", []):
            if hs["id"] == hotspot_id:
                for ae in hs.get("accepts_evidence", []):
                    if ae["evidence_id"] == evidence_id:
                        result_text = ae.get("result_text", "")
                        # P2-A：物证使用路径也记录仪式顺序（严格绑定热点，避免在门锁上误用H18启动仪式）
                        _ritual_record_click(site_id, evidence_id, hotspot_id)
                        # P2-A：仪式交互检查优先（不受防重复限制，仪式需要按顺序多次使用）
                        _rit_triggered, _rit_text = _ritual_check_trigger(site_id, hotspot_id, evidence_id)
                        if _rit_triggered and _rit_text:
                            result_text = _rit_text
                        elif _already_used:
                            # 防重复：非仪式的已使用组合只显示极简提示 + 极轻闷响
                            store.selected_evidence = None
                            try:
                                play_ui_sfx("evidence_miss", volume=0.10)
                            except Exception:
                                pass
                            _repeat_text = "（……没有新的发现。）"
                            renpy.notify(_repeat_text)
                            return True, _repeat_text
                        if result_text:
                            renpy.notify(result_text)
                        if ae.get("result_clue"):
                            _rc_title = ae.get("result_clue_title")
                            _rc_text = ae.get("result_clue_text")
                            if _rc_title and _rc_text:
                                add_clue(ae["result_clue"], title=_rc_title, text=_rc_text,
                                         category=ae.get("result_clue_category", "U"), silent=True)
                            else:
                                add_clue(ae["result_clue"], silent=True)
                        if ae.get("unlock_hotspots"):
                            if not hasattr(store, "investigation_unlocked_hotspots"):
                                store.investigation_unlocked_hotspots = {}
                            store.investigation_unlocked_hotspots.setdefault(site_id, set())
                            for hid in ae["unlock_hotspots"]:
                                store.investigation_unlocked_hotspots[site_id].add(hid)
                        store.evidence_used_log.add(_use_key)
                        store.selected_evidence = None
                        store.evidence_use_flash = True   # 物证使用成功视觉反馈
                        # 打磨3：普通成功=低沉机械确认音；仪式音由_ritual_check_trigger自行处理
                        if not _rit_triggered:
                            try:
                                play_ui_sfx("evidence_hit", volume=0.32)
                            except Exception:
                                pass
                        return True, result_text
                return False, None
        return False, None

    def evidence_present_prerequisites_met(row):
        for field in ("present_gate", "requires"):
            gate = row.get(field)
            if gate:
                required = gate if isinstance(gate, (list, tuple)) else [gate]
                if not all(has(cid) for cid in required):
                    return False
        return True

    def can_offer_evidence_to_person(person_id, row):
        cid = row.get("evidence")
        used = getattr(store, "evidence_present_used_log", set())
        return bool(cid and has(cid) and ("person", person_id, cid) not in used
                    and evidence_present_prerequisites_met(row))

    def evidence_present_available_rows(scene_id, person_id):
        """物证屏只列出当前确实可触发、且尚未问过的反应。"""
        rows = EVIDENCE_PRESENT_REACTIONS.get(scene_id, {}).get(person_id, [])
        return [row for row in rows if can_offer_evidence_to_person(person_id, row)]

    def persons_with_evidence_to_offer(scene_id, persons):
        scene = EVIDENCE_PRESENT_REACTIONS.get(scene_id, {})
        return [person_id for person_id in persons if any(
            can_offer_evidence_to_person(person_id, row)
            for row in scene.get(person_id, []))]

    def use_evidence_on_person(scene_id, person_id, evidence_id):
        """出示物证问询（轻井泽借鉴 #1 · 2026-10-10 · data/evidence_present.rpy）。
        玩家在窗内交互点选"出示物证"→ 指向在场 NPC → 命中反应表则播现象层口供；
        未命中→静默"（他没什么反应。）"（#9 零提示，试错即推理）。
        🔴 2026-10-07 修复：原 return (True, ...) 元组——button action 列表
            [Function(本函数), Hide("evidence_pick_screen")] 中 Function 返回非 None
            → 交互立即结束且 Hide 不执行 → evidence_pick_screen（modal，无关闭按钮）
            残留卡死＋出示流程中断。改为纯副作用函数 return None（调用方仅 screen
            action 一处，不依赖返回值）。
        ⛔ 纪律：① 反应只给现象层口供（谁在哪/谁做过什么），归因永不从 NPC 嘴出；
            ② 同 (person, evidence) 只触发一次（独立集合 evidence_present_used_log）；
            ③ 零分母：不显示"已出示 N/总数"（A.5）。"""
        if not evidence_id or not has(evidence_id):
            return None
        if not hasattr(store, "evidence_present_used_log"):
            store.evidence_present_used_log = set()
        _use_key = ("person", person_id, evidence_id)
        if _use_key in store.evidence_present_used_log:
            return None
        _scene = EVIDENCE_PRESENT_REACTIONS.get(scene_id, {})
        _person_rows = _scene.get(person_id, [])
        for row in _person_rows:
            if row.get("evidence") != evidence_id:
                continue
            # 与可出示列表共用前置判据。
            if not evidence_present_prerequisites_met(row):
                return None
            _react = row.get("reaction", "")
            # 反应和翻版一起交给阅读界面，玩家关闭前不会自动消失。
            _flip_key = ("flip", scene_id, evidence_id, person_id)
            _flip_lines = []
            if _flip_key not in store.evidence_present_used_log:
                _fl = PERSON_FLIP_LINES.get(scene_id, {}).get(person_id)
                if _fl and _fl.get("unlock_evidence") == evidence_id:
                    _fgate = _fl.get("gate")
                    if _fgate:
                        _fr = _fgate if isinstance(_fgate, (list, tuple)) else [_fgate]
                        if not all(has(_h) for _h in _fr):
                            _fl = None
                    if _fl:
                        _flip_lines = list(_fl.get("lines", []))
                        store.evidence_present_used_log.add(_flip_key)
            if _react or _flip_lines:
                _combined = []
                if _react:
                    _combined.append(_react)
                _combined.extend(_flip_lines)
                store.evidence_reaction_pending = _combined
            if row.get("clue"):
                add_clue(row["clue"], silent=True)
            if _flip_lines and _fl and _fl.get("clue"):
                add_clue(_fl["clue"], silent=True)
            store.evidence_present_used_log.add(_use_key)
            store.selected_evidence = None
            store.evidence_use_flash = True
            try:
                play_ui_sfx("evidence_hit", volume=0.32)
            except Exception:
                pass
            return None
        # 未命中：静默零提示（#9）——但记入防重复（避免每次出示都问一遍）
        store.evidence_present_used_log.add(_use_key)
        return None

    def trigger_available(scene_id):
        """御神乐推理 Trigger（2026-10-10 · 🔴 c3+ 版）：当前对话段是否还有可扣扳机的机会。
        段预算＝该段**命中句数**（不含 fake）——**扣错 fake 也消耗预算**（御神乐"乱扣有代价"，
        紧张感来自"全对刚好拿全，错一次就不够"）；预算用尽→"（追问）"选项消失。
        隐藏计数（A.5）：不显示剩余次数。⛔ "（继续听。）"跳过不消耗。
        🔴 2026-10-10 研究落地：原预算＝全部句数（含 fake）→ 玩家全扣刚好够 → 扣错不损失。
        改＝命中数上限：段内含 fake → 玩家不能全扣 → 扣错 fake 必错过 1 个命中。
        🔴 Bug#36 修正：`_n` 须数**所有句**（含 fake）的触发——若只数命中句，扣 fake 不消耗
        预算（玩家扣 1 命中+1 fake 后仍可扣第 2 命中→拿全→扣错无代价），与"扣错有代价"矛盾。"""
        _used = getattr(store, "trigger_used_log", {})
        _all = TRIGGER_LINES.get(scene_id, [])
        _hits = [r for r in _all if not r.get("fake")]
        if not _hits:
            return False
        _n = sum(1 for r in _all if _used.get("%s|%s" % (scene_id, r["id"])))
        return _n < len(_hits)

    def use_trigger_on_line(scene_id, line_id):
        """对话即时扣扳机（御神乐借鉴 #1 · 2026-10-10 · data/trigger_lines.rpy）。
        玩家在对话流中对可扣句选"追问"→ 查 TRIGGER_LINES：
          命中（非 fake）→ 播深挖现象层口供（deepen）＋静默挂 U flag；
          未中（fake）→ 完全静默（无专属台词、无角色指责——#9 试错即推理），
          只记一次使用（防重复）；盘问机会隐藏计数（trigger_available 控制）。
        返回 (success, result_text)。
        ⛔ 纪律：① 深挖口供只给现象层（谁在哪/谁做过什么/物件状态），归因留玩家；
            ② fake 静默零提示（御神乐"错误的 Trigger 不指责"）；③ 零分母（A.5）；
            ④ 独立 trigger_used_log（防勘验屏 reset 污染，同 Bug#26 处理）。"""
        if not hasattr(store, "trigger_used_log"):
            store.trigger_used_log = {}
        _rows = TRIGGER_LINES.get(scene_id, [])
        for row in _rows:
            if row.get("id") != line_id:
                continue
            _key = "%s|%s" % (scene_id, line_id)
            if store.trigger_used_log.get(_key):
                return False, None  # 防重复（同 id 只触发一次）
            store.trigger_used_log[_key] = True
            if row.get("fake"):
                return False, None  # 静默扣机会（无台词无指责）
            _deepen = row.get("deepen", "")
            if _deepen:
                # 🔴 2026-10-30 改：renpy.notify → renpy.say(None, ...)
                #   原用 notify，但 screen notify 的 timer 只有 3.25 秒（screens.rpy:2565），
                #   而中文约 7 字/秒 ⇒ 只能读完约 23 字。实测 t_no_alibi 的 deepen 有 154 字
                #   ⇒ 85% 内容玩家读不到（真机探针 6 PASS 取证）。
                #   ⇒ 改走对话流：玩家自己点击推进，⛔ 无时长上限。
                #   先例：systems/internal_monologue.rpy:109 同法（init python 里 renpy.say）。
                #   ⚠️ renpy.say 会阻塞等交互——这正是要的（原 notify 不阻塞，一闪而过）。
                try:
                    renpy.say(None, _deepen)
                except Exception:
                    # 兜底：若在不可交互上下文调用失败，退回 notify，
                    # ⛔ 宁可短一点也不能让 trigger 抛错中断剧情。
                    renpy.notify(_deepen)
            if row.get("clue"):
                add_clue(row["clue"], silent=True)
            return True, _deepen
        return False, None

    def _should_show_person_revisit(scene_id, person_id):
        """P2 二次追问门控（轻井泽 #2/#3 · 2026-10-10）。
        与 B-1b（场景重读）同构，主体从"场景"换成"人"：
        前一日窗内查过该 scene 对应地点 ＋ PERSON_REVISIT_LINES[scene][person].gate 已持
        → 追加二次追问口供（现象层）。
        返回 list（追问口供行，无则空 list）。"""
        _cfg = globals().get("ai_config") or {}
        _cur = int(_cfg.get("current_day", 7) or 7)
        if _cur <= 1:
            return []
        _entry = PERSON_REVISIT_LINES.get(scene_id, {}).get(person_id)
        if not _entry:
            return []
        _gate = _entry.get("gate")
        if _gate:
            _req = _gate if isinstance(_gate, (list, tuple)) else [_gate]
            if not all(has(_h) for _h in _req):
                return []
        # 🔴 Bug#28 修正（同 _should_show_revisit）：原只查"前一日"（get_window_visits(_cur-1)）——
        #   隔日追问（d3 窗内查过→d5 才出示追问）会丢失。改为查"任何之前日有窗口活动"。
        #   ⛔ 不含同日——同日追问不触发（与 B-1b"同日不切"一致）。
        _any_prev = False
        for _d in range(2, _cur):
            if get_window_visits(_d):
                _any_prev = True
                break
        if not _any_prev:
            return []
        return list(_entry.get("lines", []))

    def collect_person_revisits(scene_id, persons):
        """P2 追问口供合并收集（start_evidence_present 入口用）。
        对 persons 逐个调 _should_show_person_revisit，合并非空行。"""
        _out = []
        for _pid in (persons if isinstance(persons, (list, tuple)) else [persons]):
            _out += _should_show_person_revisit(scene_id, _pid)
        return _out

    def try_combine_evidence(cid1, cid2):
        """现场物证组合：查 EVIDENCE_COMBINATIONS（与手帐R钥匙组合表分离）。
        命中→静默投放一条U类现场洞察 + 极短八音盒 + 闪光 + notify；未命中→完全无声（防穷举）。
        已组合过（洞察已入手帐）也静默。返回 (success, result_id)。"""
        if not (can_select_evidence(cid1) and can_select_evidence(cid2)):
            return False, None
        _key = tuple(sorted((cid1, cid2)))
        _combo = EVIDENCE_COMBINATIONS.get(_key)
        if _combo and not has(_combo["result"]):
            add_clue(_combo["result"], title=_combo["title"], text=_combo["text"],
                     category="U", silent=True)
            renpy.notify(_combo.get("insight", _combo["text"]))
            try:
                play_ui_sfx("evidence_combine", volume=0.18)
            except Exception:
                pass
            store.combine_flash = True          # 组合成功视觉闪光
            return True, _combo["result"]
        return False, None

    def chapter_reflect(day):
        """每章末轻量推理确认点（神宫寺借鉴 · P3 · 2026-10-10 · data/chapter_reflect.rpy）。
        播 menu（复用 N 节点式，非新屏）——玩家选"本章印象最深的正确现象"（无对错，
        零惩罚）；选一项→手帐追记"（你留意了 X）"（runtime_annotations[cid] 追加，幂等）。
        ⛔ 纪律：① 选项全是本章已收集线索的现象（不新投/零剧透）；② 追记只记现象
        （铁律 3：零归因）；③ 无对错/无计数（A.5/#9）；④ 幂等：每章已选过不重弹
        （二周目跳过）；⑤ 复用 N 节点式 menu，非新屏。"""
        _cfg = CHAPTER_REFLECT.get(day)
        if not _cfg:
            return
        # 🔴 Bug#54：skip/auto 下直接返回——display_menu 在 skip 时会自动选第一项
        #   （即 prompt，值 None），而下方 while 循环只在非 None 时退出 → **无限循环卡死**。
        #   且节奏仪式对 skip 玩家无意义（skip 即要快速跳过）。同 start_investigation_phase 口径。
        #   不标 done：skip 本就没"确认"过，语义保持"未确认"。
        if renpy.is_skipping():
            return
        _done = getattr(store, "chapter_reflect_done", {})
        if _done.get(day):
            return  # 该章已确认过（幂等，二周目跳过）
        _all_opts = _cfg.get("options", [])
        if not _all_opts:
            return
        # 🔴 Bug#51：只展示玩家**确实已收集**的 cid 选项——cid 未收集时追记挂在
        #   手帐里不存在的卡上（不可见＝死选项，玩家选了没痕迹）。data 层"选项全是
        #   本章已收集线索"的承诺在此**运行时强制**（可覆盖可选触发点 U133/U135/U23
        #   等——玩家没触发该 Trigger/没问过该 AI 时，该选项自动隐藏）。
        #   全部未收集 → 静默跳过整个确认点（不留死 moment，不假承诺）。
        _opts = [o for o in _all_opts if has(o["cid"])]
        if not _opts:
            return
        _items = [(o["text"], o["cid"]) for o in _opts]
        # 🔴 Bug#52：prompt 是 items 里可点的首项——点它原逻辑直接 return（未标 done），
        #   整个确认点**静默永久丢失**（调用点已过、不会重弹）。改为循环重弹，
        #   玩家只能选真实选项（无对错，必能选定）。⛔ 无死循环风险：真实选项恒可点。
        #   [已确认幂等] skip 短路 + 二周目 chapter_reflect_done 跳过 + 真实选项恒可点
        #   ⇒ 读档重放不卡死（check_py_block_while_interact 白名单 · 借鉴清单 §三十一·J·②）。
        while True:
            _picked = renpy.display_menu(
                [(_cfg.get("prompt", "（……）"), None)] + _items,
                interact=True, screen="choice",
            )
            if _picked is not None:
                break
        # 追记（幂等）：🔴 Bug#53 修正——原用纯字符串追加 runtime_annotations[cid]，
        #   但该表格式是 **(layer, line) 元组**（variables.rpy:30 M2 定义），字符串会让
        #   visible_annotations 的 sorted(key=lambda x: x[0]) 取到单字符 str、再与 int 层号
        #   比较 → **TypeError → 手帐打开即崩**。改用既有 append_annotation（正确格式+幂等）。
        #   layer=0：第一层（表象层）即可见，任何玩家任何时候都能看到这条追记。
        for o in _opts:
            if o["cid"] == _picked:
                _note = o.get("note", "")
                if _note:
                    append_annotation(o["cid"], 0, _note)
                store.chapter_reflect_done = dict(_done)
                store.chapter_reflect_done[day] = True
                break
        return

    def _eval_investigation_condition(expr):
        """安全执行场景解锁/完成条件表达式（只允许 has() / check_week2_unlocked()）。"""
        if not expr:
            return True
        try:
            return bool(eval(expr, {"__builtins__": {}}, {
                "has": has,
                "check_week2_unlocked": check_week2_unlocked,
                "investigation_required_all": investigation_required_all,
            }))
        except Exception:
            return True

    def get_investigation_locations(day):
        """获取当天可调查场景列表（含解锁状态、完成状态、A′ 逐卡 earliest_day 剧透锁）。
        A′ 模型（docs/02_系统设计/日中自由调查窗_设计规格_20261010.md §2.5 已裁定）：
        第 N 天只显示 earliest_day ≤ N 的卡片——剧透面逐卡可控。
        当前日由 ai_config["current_day"] 提供（dX_*.rpy 各 label 首行已设）。"""
        locs = INVESTIGATION_MAP.get(day, [])
        cur_day = int((ai_config or {}).get("current_day", 7) or 7)
        result = []
        for loc in locs:
            earliest = loc.get("earliest_day", 1)
            if cur_day < earliest:
                continue  # ⛔ 剧透锁：未到的日子，这张卡根本不进列表（铁律 2 / D2）
            if not _eval_investigation_condition(loc.get("visible_condition")):
                continue  # 同一天也可能尚未发生相关剧情；此时不展示地点卡
            unlocked = _eval_investigation_condition(loc.get("unlock_condition"))
            completed = _eval_investigation_condition(loc.get("complete_check"))
            result.append({**loc, "unlocked": unlocked, "completed": completed})
        return result

    def start_investigation_phase(day):
        """启动调查阶段：清除物证选中 + call 场景选择屏。skip/auto下直接返回。
        自由调查窗 A′（2026-10-10）：设 store.investigation_window_active=True 标记窗内流；
        段尾拦截点（search_*_room / ch02_start 前）据此判断 Return（回选择屏）还是 jump（主线继续）。"""
        clear_evidence_selection()
        if renpy.is_skipping():
            store.investigation_window_active = False
            return
        store.investigation_window_active = True
        # 🔴 Bug#55（2026-10-10 _fin_jump_probe 实测）：原用 try/finally——玩家**点卡
        #   Jump** 时 finally 照样执行 → active 被提前清成 False → 段尾分叉恒走"主线兜底"
        #   → **窗内点卡误走主线重放**（如 d3 点储藏室卡读完后跳 d3_interview 问讯段重放）。
        #   实测：Jump 抛 `JumpException`（链唯一），故 Jump 路径**不清** active（段尾需 True
        #   → jump search_hub 回窗）；正常 Return（"结束搜查"）才清；真异常清（防存档泄漏）。
        try:
            renpy.call_screen("investigation_map", day)
        except BaseException as _e:
            # 双保险判定 Jump：① Ren'Py 公共属性（跨版本稳定，renpy.exc.JumpException
            #   带 .name == "JumpException"）② 类名字符串（当前实测链唯一=JumpException）。
            #   两者皆非 Jump → 真异常 → 清 active（防存档泄漏）；是 Jump → **不清**
            #   （段尾需 True → jump search_hub 回窗）。⚠️ 不可改回 try/finally（Bug#55）。
            _is_jump = (getattr(_e, "name", None) == "JumpException"
                        or type(_e).__name__ == "JumpException"
                        or type(_e).__name__.endswith("JumpException"))
            if not _is_jump:
                store.investigation_window_active = False
            raise
        store.investigation_window_active = False

    def in_investigation_window():
        """段尾拦截点判断：当前是否处于自由调查窗（窗内重访流 → Return 回选择屏；主线流 → 继续 jump）。"""
        return getattr(store, "investigation_window_active", False)

    # ------------------------------------------------------------------
    # 自由调查窗行为史（P3 · 2026-10-10）
    #   store.day_window_order[day] = 玩家当日的地点点击顺序（现象层行为记录，不进判定链）。
    #   供二周目重读/物件异化追记引用（铁律 3：只记"查过 X"，不判"X 意味着什么"）。
    #   record_window_visit(day, loc_id) 在 investigation_map 屏点卡片时调用（静默登记）。
    # ------------------------------------------------------------------

    def record_window_visit(day, loc_id):
        """玩家点击场景卡片时静默登记当日顺序（零判定·纯现象层行为史）。
        🔴 2026-10-10 bug 修复：key 统一为"纯数字字符串"（去 d 前缀）——
        screen 传 "d2"，而 get_window_visits 传 int 2；若 key 留住 "d2" 则两处
        永远对不上（重读判定永假）。此处剥掉非数字前缀再存。"""
        d = str(day).lstrip("d")
        order = store.day_window_order.setdefault(d, [])
        if loc_id not in order:
            order.append(loc_id)

    def get_window_visits(day):
        """取某日的玩家点击顺序（供二周目物件异化追记引用）。key＝纯数字字符串。"""
        return list(store.day_window_order.get(str(day), []))


    def hotspot_accepts_evidence(hs, evidence_id):
        """判断热点是否接受指定物证（screen渲染已收集热点时用于决定是否重新激活）。"""
        if not evidence_id:
            return False
        for ae in hs.get("accepts_evidence", []):
            if ae.get("evidence_id") == evidence_id:
                return True
        return False

    # ------------------------------------------------------------------
    # 勘验屏热点交互反馈（2026-10-03 · 纸嫁衣借鉴 · 方案 A）
    #   store.hotspot_ripple = (site_id, hotspot_id, serial)
    #   屏幕层据此叠加一次性涟漪；热点点击时调用 trigger_hotspot_ripple。
    #   ⛔ 零分母：不进任何进度/收集统计，不影响判定，纯视觉确认。
    # ------------------------------------------------------------------
    store.hotspot_ripple = None
    store.hotspot_ripple_serial = 0

    def trigger_hotspot_ripple(site_id, hotspot_id):
        """热点被点击 → 触发一次性涟漪（视觉确认"点中了这里"）。"""
        store.hotspot_ripple_serial = (getattr(store, "hotspot_ripple_serial", 0) or 0) + 1
        store.hotspot_ripple = (site_id, hotspot_id, store.hotspot_ripple_serial)

    def hotspot_ripple_active(site_id, hotspot_id):
        """屏幕层判断：本帧是否为该热点的涟漪动画帧。"""
        rp = getattr(store, "hotspot_ripple", None)
        return bool(rp) and rp[0] == site_id and rp[1] == hotspot_id

    def clear_hotspot_ripple(serial=None):
        """只清除计时器所对应的点击，避免旧计时器擦掉新涟漪。"""
        _ripple = getattr(store, "hotspot_ripple", None)
        if serial is None or (_ripple and _ripple[2] == serial):
            store.hotspot_ripple = None

    def hidden_contradiction_hotspot_state(hs):
        """`type="hidden_contradiction"` 热点的可见态 —— 返回 `(visible, caught)`。

        🔴 判据单点（2026-10-26 接线，判据 29ey·补4）：屏幕层 `screens.rpy` 的
           investigation 屏与真机探针 `tools/_probe_hidden_wire.py` **共用本函数**，
           ⛔ 不各写一份（两份判据一起写错＝假绿，见 29ey 教训「交叉验证的两路不许一起错」）。

        门控三层（任一不满足 ⇒ 不可见，静默）：
          ① 周目 `week_count >= week_lock`（数据里 L4 两条 = 2 ⇒ 二周目才出现）
          ② 线索 `check_hidden_contradiction_available(hc_id)`（required_clues 齐）
          ③ 已捕捉 ⇒ 仍可见但走暗淡 ✓（可复盘，不可重复发奖）
        ⛔ 宪法 C3 零分母：本函数只返回状态，不产生任何「还差几条」类读数。
        """
        hc_id = str(hs.get("contradiction_id") or "")
        if not hc_id:
            return (False, False)
        caught = hc_id in getattr(store, "hidden_contradictions_caught", set())
        week_ok = int(getattr(store, "week_count", 1) or 1) >= int(hs.get("week_lock") or 1)
        if not week_ok:
            return (False, caught)
        return (caught or check_hidden_contradiction_available(hc_id), caught)

    def investigation_hotspot_action(site_id, hs):
        """勘验屏热点点击统一入口：有选中物证时尝试使用，否则执行热点默认行为。
        使用成功则不执行默认行为；使用失败（静默）则继续默认行为。
        """
        # 🆕 2026-10-03 方案 A：点击即触发一次性涟漪（视觉确认"点中了这里"）
        #   ⛔ 放在最前：无论后续走"用物证"还是"默认行为"，点击都有反馈。
        #   ⛔ locked 未开启的热点不在屏幕层渲染 button，故不会触发此处。
        trigger_hotspot_ripple(site_id, hs["id"])
        selected = get_selected_evidence()
        hs_type = hs.get("type", "H")
        if selected and hs.get("accepts_evidence"):
            success, _ = use_evidence_on_hotspot(site_id, hs["id"], selected)
            if success:
                return
            # 该物件接受物证、但不接受当前这张 → 极轻闷响提示"此处无效"，再走默认行为
            try:
                play_ui_sfx("evidence_miss", volume=0.10)
            except Exception:
                pass
        _cu = hs.get("closeup")
        # 🔴 2026-10-10 修：原 `if hs_type == "H":` 不含 R 类 —— mk_jpbook（type="R"，
        #   R08 探证点路径）点击后无分支静默落空（不可达）。R 类与 H 类同构
        #   （有 clude_id/title/text，走相同收集逻辑），故并入。彻底修复：渲染层
        #   screens.rpy 已加 elif _hs_type=='R' 分支，此处动作层同步并入。
        if hs_type in ("H", "R"):
            # 🆕 B-1b 物件异化·现象重读（2026-10-10）：H 热点**全局已收集**＋前日查过＋门控满足
            #   → 不重复 add_clue（幂等），改播重读版现象旁白（零归因·叙述者腔）。
            # 🔴 2026-10-10 bug 修复：原用 store.investigation_collected[site_id]（site 级，
            #   被 reset_investigation 每次清空 → 永假 → 重读版永不触发）；改 has(clue_id)
            #   （全局 add_clue 集合，收集过即永久存在）。主判据仍是 _should_show_revisit
            #   （其内部 revisit_gate 已做 has() 检查）。
            if (hs.get("clue_id") and has(hs["clue_id"])
                    and _should_show_revisit(site_id, hs)):
                play_ambient(site_id, hs["id"], hs.get("revisit_narration", hs.get("text", "")), None)
                collect_investigation_clue(site_id, hs["clue_id"], hs["title"], hs["text"],
                                           grant_clue=False)
            elif _cu:
                # 带特写的关键物证：先收集（延迟收束）→ 弹特写大图，关闭后再判定收束
                collect_investigation_clue(site_id, hs["clue_id"], hs["title"], hs["text"], defer_finish=True)
                store.investigation_closeup = {"site": site_id, "image": _cu["image"],
                                               "caption": _cu.get("caption") or hs.get("text", "")}
            else:
                collect_investigation_clue(site_id, hs["clue_id"], hs["title"], hs["text"])
        elif hs_type == "ambient":
            if _cu:
                # 带特写的环境物件：记录已看（静默投放可选U类），弹特写、不重复 notify
                if site_id not in store.ambient_seen:
                    store.ambient_seen[site_id] = set()
                store.ambient_seen[site_id].add(hs["id"])
                if hs.get("clue_id"):
                    add_clue(hs["clue_id"], silent=True)
                store.investigation_closeup = {"site": site_id, "image": _cu["image"],
                                               "caption": _cu.get("caption") or hs.get("narration", "")}
            else:
                # 🆕 B-★1 道具作钥匙（2026-10-03·纸嫁衣借鉴）：已开启的 locked 热点播 unlock_text
                #   （首次点击＝发现视角；之后回落到 narration，避免重复提示）
                _unl = hs.get("unlock_text")
                _is_unlocked = hs.get("locked") and site_id in store.investigation_unlocked_hotspots \
                               and hs["id"] in store.investigation_unlocked_hotspots[site_id]
                if _unl and _is_unlocked and hs["id"] not in store.ambient_seen.get(site_id, set()):
                    play_ambient(site_id, hs["id"], _unl, None)
                else:
                    # 🆕 B-1b 物件异化·现象重读（2026-10-10）：前日查过＋门控满足 → 重读版旁白
                    _backdrop = getattr(store, "investigation_backdrop", None)
                    _narration = hs.get("variant_narration", {}).get(_backdrop, hs.get("narration", ""))
                    if _should_show_revisit(site_id, hs):
                        _narration = hs.get("revisit_narration", _narration)
                    play_ambient(site_id, hs["id"], _narration, hs.get("clue_id"))
        elif hs_type == "hidden_contradiction":
            # 🔴 2026-10-26 接线（判据 29ey·补4 死数据）：数据层有 `type="hidden_contradiction"` 热点
            #   （ossuary.obs_bloodstain → 矛盾 `L4_bloodstain_pattern`），但本函数此前只处理
            #   H/R/ambient ⇒ 点击无分支、静默落空。此处补同名分支。
            #   走 `renpy.call_in_new_context(label)`（本仓同类交互既有先例：
            #   systems/contradiction_match.rpy / chessboard_reasoning.rpy /
            #   courtroom_rebuttal.rpy / fill_blank_puzzle.rpy）——新 context 里跑推理小剧场，
            #   `return` 后回到勘验屏（不入主线调用栈、坏了也不影响剧情流）。
            #   ⛔ 三不：不代劳推理（只把玩家带到现场观察）、不剧透（label 自身带周目/线索门控）、
            #      不做成「点一下就自动得答案」（捕捉动作由 label 内的 menu 决定，玩家自己选）。
            _hc_visible, _hc_caught = hidden_contradiction_hotspot_state(hs)
            _hc_cmd = str(hs.get("on_click") or "").strip()
            _hc_label = _hc_cmd[5:].strip() if _hc_cmd.startswith("call ") else ""
            if _hc_visible and not _hc_caught and _hc_label:
                # 条件满足（与屏幕层同一判据）⇒ 进推理小剧场
                renpy.call_in_new_context(_hc_label)
            elif _hc_caught:
                # 已捕捉：播放现象旁白（可复盘，⛔ 不重复发奖、不重复 add_journal_note）
                play_ambient(site_id, hs["id"], hs.get("narration", ""), None)
            else:
                # 未满足条件：⛔ 不提示「需要什么线索」（零分母）；且**未到周目连旁白都不播**
                #   （该旁白本身点破矛盾形态 ⇒ 一周目播＝剧透），只留一次涟漪反馈。
                if int(getattr(store, "week_count", 1) or 1) >= int(hs.get("week_lock") or 1):
                    play_ambient(site_id, hs["id"], hs.get("narration", ""), None)

    def close_investigation_closeup():
        """关闭勘验特写 lightbox；若现场已集齐则补触发收束过渡。"""
        _cu = store.investigation_closeup
        store.investigation_closeup = None
        if not _cu:
            return
        # A08 旋转观察（2026-10-13）：关闭时停掉专用 movie 通道（否则关闭后仍在后台解码）
        if _cu.get("video"):
            try:
                renpy.music.stop(channel=getattr(store, "EV_ROTATE_CHANNEL", "_ev_rotate"), fadeout=0)
            except Exception:
                pass
        _site = _cu.get("site")
        if _site and not getattr(config, "skipping", False) and investigation_complete(_site):
            force_investigation_finishing(_site)


    # ------------------------------------------------------------------
    # P2-A 地狱之门仪式性交互（2026-09-20 · 纸嫁衣设计融合）
    #   三步顺序：门上小孔(H18) → 断头台(H16) → 使用H20钥匙点击门锁
    #   顺序对则触发仪式演出；顺序不对则静默失败（普通反馈+进度重置）
    #   不投放新线索，不影响判定——只是演出增强。
    #   每次进入勘验屏重置进度；仪式完成后不再触发。
    #   关联：design/纸嫁衣设计融合_挂点方案_20260920.md §3.17
    # ------------------------------------------------------------------
    def _ritual_record_click(site_id, clue_id, hotspot_id=None):
        """记录仪式点击顺序（collect路径不传hotspot_id；use路径传hotspot_id严格绑定）。
        第一步=小孔hs_h18，第二步=断头台hs_h16；在其他热点使用H18/H16不推进仪式。"""
        if site_id != "hellgate" or store.hellgate_ritual_done:
            return
        if clue_id == "H18" and (hotspot_id is None or hotspot_id == "hs_h18"):
            if store.hellgate_ritual_step == 0:
                store.hellgate_ritual_step = 1
        elif clue_id == "H16" and (hotspot_id is None or hotspot_id == "hs_h16"):
            if store.hellgate_ritual_step == 1:
                store.hellgate_ritual_step = 2
            else:
                store.hellgate_ritual_step = 0  # 顺序不对，重置

    def _ritual_check_trigger(site_id, hotspot_id, evidence_id):
        """检查是否触发仪式演出（在use_evidence_on_hotspot中调用）。
        返回 (triggered, ritual_text)——triggered=True时调用方应使用ritual_text替代普通反馈。
        """
        if site_id != "hellgate" or store.hellgate_ritual_done:
            return (False, None)
        if evidence_id == "H20" and hotspot_id == "amb_gate_lock":
            if store.hellgate_ritual_step == 2:
                # 仪式完成！触发演出
                store.hellgate_ritual_done = True
                store.hellgate_ritual_step = 0
                # 极轻钥匙转动金属声（贴合H20开锁，音量极低似有若无）
                try:
                    renpy.music.play("audio/sfx/sfx_key_turn.mp3", channel="sound", relative_volume=0.30)
                except Exception:
                    pass
                ritual_text = "（钥匙插进锁孔的瞬间——断头台的刀片，不在原来的位置了。）"
                return (True, ritual_text)
            else:
                # 顺序不对，重置进度
                store.hellgate_ritual_step = 0
        return (False, None)

    def _ritual_reset(site_id):
        """重置仪式进度（在reset_investigation中调用）。不重置ritual_done。"""
        if site_id == "hellgate":
            store.hellgate_ritual_step = 0


label play_investigation(site_id, backdrop=None):
    # 新进场与屏幕各自是独立语句。读档回到屏幕，而不是再执行 reset。
    if not prepare_investigation(site_id, backdrop):
        return
    $ renpy.retain_after_load()
    call screen investigation(site_id)
    $ finish_investigation(site_id)
    return
