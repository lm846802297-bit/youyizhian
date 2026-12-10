# -*- coding: utf-8 -*-
# ============================================================================
# _probe_c9_identify.rpy —— C-9 剪影→认人主动指认 真机探针（一次性）
# ----------------------------------------------------------------------------
# 验证对象：systems/family_tree.rpy（C-9 主动指认：ft_revealed + _ft_try_identify
#   + persistent.ft_confirmed + 剪影格呈现）
# ⛔ 探针 init python ⛔ 不 import renpy（判据 35zaa）。
# ⛔ 不用 --warp（判据 35zab）——splashscreen 门控范式。
#
# 门控：_probe_c9_identify_armed（_voice_probe.rpy splashscreen 注入，
#   由 _probe_c9_identify.flag 武装）——无 flag 时零副作用。
#
# 验证项：
#   A. 未持有线索点击 → 静默（ft_revealed 仍 False，persistent.ft_confirmed 不含 id）
#   B. 持有线索点击 → 揭名（ft_revealed True，persistent.ft_confirmed 含 id）
#   C. 持久化：指认后 persistent.ft_confirmed 含 id（重开家谱仍显名）
#   D. 剪影格资源：ito/arima/mitsue 有 outline PNG；kinuyo 无（回退「？？？」文字）
#   E. _ft_try_identify 幂等：重复指认不重复加入
# ============================================================================
init offset = -1

init python:
    import os as _os_c9
    _C9_ROOT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）"
    _C9_TOOLS = _os_c9.path.join(_C9_ROOT, "tools")
    _C9_FLAG = _os_c9.path.join(_C9_TOOLS, "_probe_c9_identify.flag")
    _probe_c9_identify_flag_hit = _os_c9.path.exists(_C9_FLAG)
    _probe_c9_identify_env_hit = bool(_os_c9.environ.get("YYZA_C9_IDENTIFY_PROBE"))
    _probe_c9_identify_armed = _probe_c9_identify_flag_hit or _probe_c9_identify_env_hit

label _probe_c9_identify_label:

    python:
        import os as _os
        import time as _time
        _log_path = _os.path.join(_C9_TOOLS, "_probe_c9_identify_result.txt")
        _lines = []

        def _plog(msg):
            _lines.append(str(msg))
            try:
                with open(_log_path, "a", encoding="utf-8") as _f:
                    _f.write(str(msg) + "\n")
            except Exception:
                pass

        try:
            with open(_log_path, "w", encoding="utf-8") as _f:
                _f.write("")
        except Exception:
            pass

        _plog("=== C-9 identify probe @ " + _time.strftime("%Y-%m-%d %H:%M:%S") + " ===")

        # ── 节点速查 ──
        _nodes = {n["id"]: n for n in FAMILY_TREE_NODES}
        _plog("FAMILY_TREE_NODES = %d 个" % len(_nodes))

        # ── D. 剪影格资源 ──
        for _cid in ("ito", "arima", "mitsue", "kinuyo"):
            _in_cat = _cid in CHARACTER_CATALOG
            _path = None
            if _in_cat:
                try:
                    _path = char_outline_path(_cid)
                except Exception:
                    _path = None
            if _in_cat and _path is not None:
                _plog("D[PASS] %s 有 outline（%s）" % (_cid, _path))
            elif _cid == "kinuyo":
                _plog("D[PASS] %s 无 outline → 回退「？？？」文字（符合 characters.rpy L15）" % _cid)
            else:
                _plog("D[FAIL] %s outline 缺失" % _cid)

        # ── A/B/C/E. 主动指认逻辑（纯函数级验证，不依赖 UI 点击）──
        # 备份 persistent.ft_confirmed
        _backup = set(getattr(persistent, "ft_confirmed", set()))

        # A. 未持有线索（mitsue 用 H30，先确保未持有）
        _had_h30 = has("H30")
        if _had_h30:
            _plog("A[WARN] 测试环境已持有 H30，无法验证未持有态（跳过 A 静默断言）")
        else:
            _n_mitsue = _nodes["mitsue"]
            _before = _n_mitsue["id"] in persistent.ft_confirmed
            _sel = _ft_try_identify(_n_mitsue)
            _after = _n_mitsue["id"] in persistent.ft_confirmed
            _revealed = ft_revealed(_n_mitsue)
            if not _before and not _after and not _revealed:
                _plog("A[PASS] 未持有 H30：点击 mitsue 静默（未揭名，ft_confirmed 不含 id）")
            else:
                _plog("A[FAIL] 未持有 H30：点击 mitsue 不应揭名（before=%s after=%s revealed=%s）" % (_before, _after, _revealed))

        # B/C. 持有线索（模拟 has() 为 True —— 用临时 flag 验证）
        #   实际游戏 has() 读 flag 库；探针用 add_clue 注入再复原（幂等保护）
        _flags_bak = set()
        # 用 has() 真实路径：临时把 H30 加入 flag（若可行）
        try:
            from store import _flag_data  # 探测 flag 存储结构
            _has_flag_store = True
        except Exception:
            _has_flag_store = False
        _plog("B[INFO] flag 存储可探测 = %s" % _has_flag_store)

        # B 核心：直接验证 _ft_try_identify 在持有线索时的行为
        #   通过注入 flag 临时持有（若有 flag 库）
        _ok_b = False
        try:
            # 尝试通过 add_clue 临时加 H30（幂等：探针用完移除）
            from store import add_clue
            _had_before = has("H30")
            if not _had_before:
                add_clue("H30", silent=True)
            _n_mitsue = _nodes["mitsue"]
            _before_b = _n_mitsue["id"] in persistent.ft_confirmed
            _sel_b = _ft_try_identify(_n_mitsue)
            _after_b = _n_mitsue["id"] in persistent.ft_confirmed
            _revealed_b = ft_revealed(_n_mitsue)
            if _after_b and not _before_b and _revealed_b:
                _plog("B[PASS] 持有 H30：点击 mitsue 揭名（ft_confirmed 含 id，ft_revealed True）")
                _ok_b = True
            else:
                _plog("B[FAIL] 持有 H30：点击应揭名（before=%s after=%s revealed=%s）" % (_before_b, _after_b, _revealed_b))
            if not _had_before:
                # 复原：直接操作 store 三处（collected / clue_order / clue_meta）移除 H30。
                # ⛔ 项目无 remove_clue（flags.rpy 只有 add_clue）；直接删 store 键。
                _removed = False
                try:
                    if "H30" in store.collected:
                        store.collected.remove("H30")
                        _removed = True
                    if "H30" in store.clue_order:
                        store.clue_order.remove("H30")
                    if "H30" in store.clue_meta:
                        del store.clue_meta["H30"]
                    _plog("B[INFO] H30 已从 store 移除（collected/clue_order/clue_meta）" if _removed else "B[INFO] H30 不在 store（无需移除）")
                except Exception as _e2:
                    _plog("B[WARN] H30 移除异常：%s" % _e2)
        except Exception as _e:
            _plog("B[WARN] add_clue 路径异常：%s" % _e)

        # E. 幂等：重复指认不重复加入
        _cnt_before = len(persistent.ft_confirmed)
        _ft_try_identify(_nodes["mitsue"])
        _cnt_after = len(persistent.ft_confirmed)
        if _cnt_after == _cnt_before:
            _plog("E[PASS] 重复指认幂等（set 去重，%d == %d）" % (_cnt_after, _cnt_before))
        else:
            _plog("E[FAIL] 重复指认不幂等（%d != %d）" % (_cnt_after, _cnt_before))

        # C. 持久化：persistent.ft_confirmed 已含指认 id
        if _nodes["mitsue"]["id"] in persistent.ft_confirmed:
            _plog("C[PASS] 指认已持久化到 persistent.ft_confirmed（重开家谱仍显名）")
        else:
            _plog("C[FAIL] 指认未持久化")

        # ── 复原 persistent（避免污染测试态）──
        try:
            persistent.ft_confirmed = _backup
            _plog("RESTORE persistent.ft_confirmed 复原")
        except Exception as _e:
            _plog("RESTORE[WARN] %s" % _e)

        _plog("=== C-9 identify probe DONE ===")

    $ renpy.quit()
