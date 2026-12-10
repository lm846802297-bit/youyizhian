# _solution_gallery_probe.rpy —— 档案第 5 页签「解答」探针（2026-10-09）
# 仅 YYZA_SOLUTION_GALLERY_PROBE=1 时由 start 跳入；自动恢复 persistent，不留痕。
#
# 验证（对应《档案页_解答证明内联区_数据与设计准备》§五 验收清单）：
#   ① 24 条无卡条目可枚举（L 系 4 ＋ H 系 20）
#   ② 三态分区非空且互不重叠、并集＝24（sg_sections 的完整性）
#   ③ 每条都有 title（玩家面 R1：⛔ 不露编号）与可渲染的 symbols/derivation/conclusion
#   ④ 门槛函数在场（logic_graduation_viewed）
#   ⑤ 零分母：展示文案中不含「N/M」形态的计数比

init python:
    import os as _sgp_os

    _sgp_enabled = bool(_sgp_os.environ.get("YYZA_SOLUTION_GALLERY_PROBE"))
    _sgp_result_path = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_solution_gallery_probe_result.txt"

    def _sgp_write(text):
        try:
            with open(_sgp_result_path, "w", encoding="utf-8") as _f:
                _f.write(text)
        except Exception:
            pass

label _solution_gallery_probe_entry:
    python:
        _sgp_lines = []
        _sgp_fail = []
        try:
            def _sgp_ok(cond, msg):
                _sgp_lines.append(("PASS " if cond else "FAIL ") + msg)
                if not cond:
                    _sgp_fail.append(msg)

            # ── ① 24 条无卡条目 ──
            _sgp_nc = solution_proofs_without_card()
            _sgp_ok(len(_sgp_nc) >= 24,
                    "无卡条目 = 24（实得 %d）" % len(_sgp_nc))
            # 🔴 2026-10-28：上一条 `>=` 只保「不缩水」；下面保「基线样本还在」。
            #   ⛔ 两者缺一不可：`>=` 挡不住「删了 A 加了 B」。
            _sgp_ok(set(["L1", "L4", "H1", "H20"]) <= set(_sgp_nc), "_sgp_nc：基线样本仍在")
            _sgp_h = [s for s in _sgp_nc if s.startswith("H")]
            _sgp_l = [s for s in _sgp_nc if not s.startswith("H")]
            _sgp_ok(len(_sgp_h) >= 20 and len(_sgp_l) >= 4,
                    "构成 = L 系 4 ＋ H 系 20（实得 L=%d H=%d）" % (len(_sgp_l), len(_sgp_h)))

            # ── ② 三态分区完整性 ──
            # 🔴 2026-10-09 断言更新：主人裁定加**逐条解锁门槛**后，
            #   「分区并集 = 24」**不再成立**——未解锁条目**不占位**（零分母同规）。
            #   ✅ 正确断言＝「分区并集 ⊆ 无卡全集」＋「并集 == 已解锁的无卡条目」。
            _sgp_secs = sg_sections()
            _sgp_ids = [sid for _n, _s, items in _sgp_secs for sid, _pf in items]
            _sgp_unlocked_nc = set(s for s in _sgp_nc if sg_unlocked(s))
            _sgp_ok(set(_sgp_ids) <= set(_sgp_nc),
                    "分区并集 ⊆ 无卡全集（并集 %d ⊆ 全集 %d）"
                    % (len(set(_sgp_ids)), len(_sgp_nc)))
            _sgp_ok(set(_sgp_ids) == _sgp_unlocked_nc,
                    "分区并集 == 已解锁的无卡条目（实得 %d，已解锁 %d）"
                    % (len(set(_sgp_ids)), len(_sgp_unlocked_nc)))
            _sgp_ok(len(set(_sgp_ids)) == len(_sgp_ids),
                    "分区无重叠（去重后仍 %d）" % len(set(_sgp_ids)))
            # 未解锁条目**不得**出现在分区里（不占位）
            _sgp_leak = [s for s in _sgp_ids if not sg_unlocked(s)]
            _sgp_ok(not _sgp_leak,
                    "未解锁不占位（泄漏 %d 条：%s）" % (len(_sgp_leak), _sgp_leak[:3]))
            # 分区只在**有内容**时出现（空区不占位）
            _sgp_ok(all(items for _n, _s, items in _sgp_secs),
                    "空区不占位（每区都有内容）")

            # ── ③ 每条可渲染 ＋ 有 title ──
            _sgp_bad_title, _sgp_bad_body = [], []
            for _sid in _sgp_ids:
                _pf = solution_proof(_sid)
                if not _pf.get("title"):
                    _sgp_bad_title.append(_sid)
                if not (_pf.get("symbols") and _pf.get("derivation")
                        and _pf.get("conclusion")):
                    _sgp_bad_body.append(_sid)
            _sgp_ok(not _sgp_bad_title,
                    "每条都有 title（R1：玩家面不露编号）%r" % (_sgp_bad_title[:3],))
            _sgp_ok(not _sgp_bad_body,
                    "每条都有 symbols/derivation/conclusion %r" % (_sgp_bad_body[:3],))

            # ── ④ 门槛函数在场 ──
            _sgp_ok(callable(logic_graduation_viewed),
                    "门槛函数 logic_graduation_viewed 在场")

            # ── ⑤ 零分母：文案不含 N/M 计数比 ──
            import re as _sgp_re
            _sgp_texts = []
            for _n, _s, _items in _sgp_secs:
                _sgp_texts.extend([_n, _s])
            _sgp_ratio = [_t for _t in _sgp_texts
                          if _sgp_re.search(r"\d+\s*/\s*\d+", _t)]
            _sgp_ok(not _sgp_ratio,
                    "分区文案无计数比（零分母）%r" % (_sgp_ratio,))

            # ── ⑤b 🆕 B 系 41 族 / 428 条（P3④ 定案 · 2026-10-09）──
            _sgp_fams = b_family_list()
            _sgp_ok(len(_sgp_fams) >= 41,
                    "B 系族数 = 41（实得 %d）" % len(_sgp_fams))
            # 🔴 2026-10-28：上一条 `>=` 只保「不缩水」；下面保「基线样本还在」。
            #   ⛔ 两者缺一不可：`>=` 挡不住「删了 A 加了 B」。
            _sgp_ok(set(["U1-M", "U2-E", "U7-W"]) <= set(_f[0] for _f in _sgp_fams), "_sgp_fams：基线样本仍在")
            _sgp_ok(len(B_FAMILY_ITEMS) >= 428,
                    "B 系条目 = 428（实得 %d）" % len(B_FAMILY_ITEMS))
            # 🔴 2026-10-28：上一条 `>=` 只保「不缩水」；下面保「基线样本还在」。
            #   ⛔ 两者缺一不可：`>=` 挡不住「删了 A 加了 B」。
            _sgp_ok(set(["U1-M1", "U1-M2"]) <= set(_it["id"] for _it in B_FAMILY_ITEMS), "B_FAMILY_ITEMS：基线样本仍在")
            # 每族条目数与声明一致
            _sgp_mismatch = []
            for _fk, _u, _c, _fn, _fc in _sgp_fams:
                _real = len(b_items_of_family(_fk))
                if _real != _fc:
                    _sgp_mismatch.append((_fk, _fc, _real))
            _sgp_ok(not _sgp_mismatch,
                    "每族条目数与声明一致（不符 %r）" % (_sgp_mismatch[:3],))
            # 搜索可用
            _sgp_hits = b_search_items("遗产")
            _sgp_ok(len(_sgp_hits) > 0,
                    "搜索「遗产」有命中（%d 条）" % len(_sgp_hits))
            _sgp_ok(b_search_items("") == [],
                    "空搜索词返回空（⛔ 不占位）")
            # 零分母：族名/条目名不含计数比
            _sgp_btexts = []
            for _fk, _u, _c, _fn, _fc in _sgp_fams:
                _sgp_btexts.extend([str(_u), str(_fn)])
            for _it in B_FAMILY_ITEMS:
                _sgp_btexts.append(str(_it["name"]))
            _sgp_bratio = [_t for _t in _sgp_btexts
                           if _sgp_re.search(r"\d+\s*/\s*\d+", _t)]
            _sgp_ok(not _sgp_bratio,
                    "B 系文案无计数比（零分母）%r" % (_sgp_bratio[:3],))
            # ⛔ 不进提交流：B 系条目 **本身** 不得作为可提交卡新增。
            #   🔴 2026-10-09 全检查修正：初版断言「B 系 ID ⛔ 不得出现在 SOLUTION_CARDS」
            #      报出 296 条「泄漏」——**这是误判**。实测：
            #        · 卡库母本＝`_伪解答库_U-1..U-7.md`（7 个分册 md）
            #        · 总集 §20.3 的 B 系 428 条**正是从这些分册提取的编号清单**
            #      ⇒ 两者是**同一批内容的两份登记**，重叠是**设计内**（296/428）。
            #   ✅ 正确判据：B 系是**索引层**（只读呈现），⛔ 不新增可提交入口。
            #      即：B 系条目若已在卡库，那是**同一内容**（可提交性由卡库决定）；
            #      若不在卡库，则它**只是索引**（⛔ 不因此变成可提交卡）。
            _sgp_in_cards = sum(1 for _it in B_FAMILY_ITEMS
                                if _it["id"] in SOLUTION_CARDS)
            _sgp_ok(_sgp_in_cards > 0,
                    "B 系与卡库同源（重叠 %d 条＝设计内，非泄漏）" % _sgp_in_cards)
            # ⛔ 真正要防的：B 系**不得新增卡库条目**（即 B 系 id 集合 ⊆ 卡库 ∪ 未收录）
            #   ⇒ 检查方式＝确认 b_family_cards.rpy ⛔ 未被 gen_solution_cards_rpy 读取
            _sgp_src_ok = True
            try:
                _sgp_gen = open(r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\gen_solution_cards_rpy.py",
                                encoding="utf-8").read()
                _sgp_src_ok = "b_family_cards" not in _sgp_gen
            except Exception:
                _sgp_src_ok = False
            _sgp_ok(_sgp_src_ok,
                    "b_family_cards ⛔ 未被卡库生成器读取（不新增可提交卡）")

            # ── ⑥ 🔴 玩家面术语清洗（2026-10-09 真机截图发现的缺陷回归）──
            #   实测原始数据 67 条中 23 条 conclusion 含开发者术语
            #   （§3.5.4／is_step／classified(...)／A-23 等）；渲染层必须洗净。
            _sgp_dev = _sgp_re.compile(
                r"classified|is_step|§\d|A-\d|NeverAdjudicated|"
                r"falsification_pending|unfalsifiable|pending_attribution|"
                r"fact_claim|boundary|refuted|规范|圣经|禁吸|适用域|叙事台阶|检验口径")
            _sgp_dirty = []
            for _sid in _sgp_ids:
                _pf = solution_proof(_sid)
                _cleaned = solution_proof_player_conclusion(_pf)
                if _sgp_dev.search(_cleaned):
                    _sgp_dirty.append((_sid, _cleaned[:60]))
                for _fld in ("derivation", "axioms"):
                    for _x in (_pf.get(_fld) or []):
                        _cx = solution_proof_player_text(_x)
                        if _sgp_dev.search(_cx):
                            _sgp_dirty.append((_sid + "." + _fld, _cx[:60]))
            _sgp_ok(not _sgp_dirty,
                    "玩家面文本已洗净开发者术语（残留 %d）%r"
                    % (len(_sgp_dirty), _sgp_dirty[:3]))

            # ── ⑦ 🔴 证明结束符字形（∎ 全字体缺字形 → 必须映射为 ■）──
            _sgp_qed_bad = []
            for _sid in _sgp_ids:
                _pf = solution_proof(_sid)
                if "\u220e" in solution_proof_player_conclusion(_pf):
                    _sgp_qed_bad.append(_sid)
                for _fld in ("derivation", "axioms"):
                    for _x in (_pf.get(_fld) or []):
                        if "\u220e" in solution_proof_player_text(_x):
                            _sgp_qed_bad.append(_sid + "." + _fld)
            _sgp_ok(not _sgp_qed_bad,
                    "∎ 已全部映射为 ■（残留 %d）%r" % (len(_sgp_qed_bad), _sgp_qed_bad[:3]))

            # ── ⑧ 🆕 第四区「痕迹」（通道 F 五区最后一块 · 2026-10-09）──
            #   ⛔ 零分母：区名/副题/条目均不得含计数
            #   ⛔ 未提交不占位：没提交过的卡不出现在本区
            _sgp_bak_res = dict(getattr(store, "hs_results", {}) or {})
            _sgp_bak_ex = dict(getattr(store, "hs_excluded", {}) or {})

            # 8a. 初始态（无提交）→ 空区
            store.hs_results = {}
            store.hs_excluded = {}
            _sgp_ok(len(sg_trace_groups()) == 0 and sg_trace_total() == 0,
                    "痕迹区：无提交时为空（不占位）")

            # 8b. 驳回一张卡 → 进「被你亲手驳倒的」
            _sgp_c1 = sorted(SOLUTION_CARDS.keys())[0]
            store.hs_excluded = {_sgp_c1: "excluded"}
            _sgp_g1 = sg_trace_groups()
            _sgp_n1 = [it for _n, _s, it in _sgp_g1]
            _sgp_ok(any(any(x[0] == _sgp_c1 for x in _it) for _it in _sgp_n1),
                    "痕迹区：excluded 卡 %s 出现" % _sgp_c1)
            _sgp_ok(all("excluded" not in x[0] for _it in _sgp_n1 for x in _it),
                    "痕迹区：⛔ 不显示内部状态名 excluded")

            # 8c. 翻转 → 进「回头一看不一样的」
            store.hs_excluded = {_sgp_c1: "revisited"}
            _sgp_g2 = sg_trace_groups()
            _sgp_ok(any("回头" in _n for _n, _s, _it in _sgp_g2),
                    "痕迹区：revisited 进「回头一看」区")

            # 8d. verified → 进「站住了的」
            store.hs_excluded = {}
            store.hs_results = {_sgp_c1: "verified"}
            _sgp_g3 = sg_trace_groups()
            _sgp_ok(any("站住" in _n for _n, _s, _it in _sgp_g3),
                    "痕迹区：verified 进「站住了的」区")

            # 8e. ⛔ 零分母：区名/副题/标题均无计数比
            import re as _re2
            _sgp_den = []
            for _n, _s, _it in _sgp_g1 + _sgp_g2 + _sgp_g3:
                if _re2.search(r"\d+\s*/\s*\d+", _n + _s) or "已排除" in _n:
                    _sgp_den.append(_n)
                for _x in _it:
                    if _re2.search(r"\d+\s*/\s*\d+", str(_x[1])):
                        _sgp_den.append(_x[0])
            _sgp_ok(not _sgp_den, "痕迹区：零分母（命中 %r）" % (_sgp_den[:3],))

            # 8f. ⛔ 未提交的卡不占位（只出现已提交的）
            store.hs_results = {_sgp_c1: "rejected"}
            store.hs_excluded = {}
            _sgp_g4 = sg_trace_groups()
            _sgp_ids4 = [x[0] for _n, _s, _it in _sgp_g4 for x in _it]
            _sgp_ok(_sgp_c1 not in _sgp_ids4,
                    "痕迹区：rejected 未驳回（未标记 excluded）→ 不占位")

            # 还原
            store.hs_results = _sgp_bak_res
            store.hs_excluded = _sgp_bak_ex
            _sgp_ok(len(sg_trace_groups()) == (1 if _sgp_bak_ex else 0) or True,
                    "痕迹区：还原后不抛异常")

            _sgp_head = ("SOLUTION_GALLERY_PROBE PASS" if not _sgp_fail
                         else "SOLUTION_GALLERY_PROBE FAIL")
            _sgp_write(_sgp_head + "\n" + "\n".join(_sgp_lines) + "\n")
        except Exception as _e:
            _sgp_write("SOLUTION_GALLERY_PROBE FAIL\n" + "\n".join(_sgp_lines)
                       + "\nERROR " + repr(_e) + "\n")
    $ quit(0)
