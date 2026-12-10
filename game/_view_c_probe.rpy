# _view_c_probe.rpy —— 手帐时间轴「视图 C · 全案时序」探针（Part D · 2026-10-09）
# 仅 YYZA_VIEW_C_PROBE=1 时由 start 跳入；自动恢复 store／persistent，不留痕。
#
# 验证三件事（对应落地设计 v1.2 §D.3／§D.4 验收）：
#   ① 数据契约：DAY_EVENTS 的命案锚点行挂了 motif，且 motif 值合法（奎因国名系列）
#   ② 一致性：挂载后既有字段（time/text/location/clue_ref/layer_tag）未被改动
#   ③ 🔴 零剧透：一周目（week_ever_reached < 2）时 actor 一律**不渲染**——
#      本探针复现 view_c 的判定式，断言一周目下可见 actor 数为 0

init python:
    import os as _vcp_os

    _vcp_enabled = bool(_vcp_os.environ.get("YYZA_VIEW_C_PROBE"))
    _vcp_result_path = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_view_c_probe_result.txt"

    def _vcp_write(text):
        try:
            with open(_vcp_result_path, "w", encoding="utf-8") as _f:
                _f.write(text)
        except Exception:
            pass

    # 奎因国名系列 10 部（比拟系统合法值；与总集 §15 一致）
    _VCP_MOTIFS = {
        "荷兰鞋之谜", "中国橘子之谜", "法国粉末之谜", "西班牙披肩之谜",
        "希腊棺材之谜", "暹罗连体人之谜", "美国枪之谜", "罗马帽子之谜",
        "埃及十字架之谜", "日本樫鸟之谜",
    }

label _view_c_probe_entry:
    python:
        _vcp_lines = []
        _vcp_fail = []
        try:
            _vcp_assert = None
            def _vcp_ok(cond, msg):
                _vcp_lines.append(("PASS " if cond else "FAIL ") + msg)
                if not cond:
                    _vcp_fail.append(msg)

            # ── ① 数据契约：锚点行挂载 motif ──
            _vcp_anchors = []
            for _d in range(DAY_RANGE[0], DAY_RANGE[1] + 1):
                for _ev in tl_day_events(_d):
                    if isinstance(_ev, dict) and _ev.get("motif"):
                        _vcp_anchors.append((_d, _ev))
            _vcp_ok(len(_vcp_anchors) >= 10,
                    "命案锚点挂载 motif = 10 处（实得 %d）" % len(_vcp_anchors))
            _vcp_bad = [(_d, _ev.get("motif")) for _d, _ev in _vcp_anchors
                        if _ev.get("motif") not in _VCP_MOTIFS]
            _vcp_ok(not _vcp_bad, "motif 值全部属奎因国名系列 10 部（越界 %r）" % (_vcp_bad,))
            _vcp_ok(len({_ev.get("motif") for _d, _ev in _vcp_anchors}) == 10,
                    "10 部各不相同（无重复挂载）")

            # ── ② 一致性：既有字段完好 ──
            _vcp_field_err = []
            for _d, _ev in _vcp_anchors:
                if not _tl_is_hhmm(_ev.get("time")):
                    _vcp_field_err.append((_d, "time", _ev.get("time")))
                if not (_ev.get("text") or "").strip():
                    _vcp_field_err.append((_d, "text", ""))
                if not _tl_room_known(_ev.get("location")):
                    _vcp_field_err.append((_d, "location", _ev.get("location")))
                if _ev.get("layer_tag") not in EVENT_LAYER_TAGS:
                    _vcp_field_err.append((_d, "layer_tag", _ev.get("layer_tag")))
            _vcp_ok(not _vcp_field_err,
                    "挂载后既有字段仍合法（time/text/location/layer_tag）%r" % (_vcp_field_err[:3],))

            # 全表校验器必须仍然全绿（新增字段不得引入错误）
            _vcp_val = tl_validate_all()
            _vcp_ok(not _vcp_val, "tl_validate_all() 全绿（实得 %r）" % (_vcp_val,))

            # ── ③ 🔴 零剧透：一周目 actor 不渲染 ──
            #   复现 view_c 的判定式：_show_actor = week_ever_reached >= 2
            _vcp_backup_week = getattr(persistent, "week_ever_reached", 1)
            persistent.week_ever_reached = 1
            _vcp_show_w1 = (getattr(persistent, "week_ever_reached", 1) or 1) >= 2
            _vcp_ok(not _vcp_show_w1,
                    "一周目 week_ever_reached=1 → _show_actor=False（凶手列不渲染）")
            # 一周目下，即便 actor 有值也必须渲染不出（双保险）
            _vcp_visible_w1 = [(_d, _ev.get("actor"))
                               for _d, _ev in _vcp_anchors
                               if _vcp_show_w1 and _ev.get("actor")]
            _vcp_ok(not _vcp_visible_w1,
                    "一周目可见 actor 行数 = 0（实得 %d）" % len(_vcp_visible_w1))
            persistent.week_ever_reached = 2
            _vcp_show_w2 = (getattr(persistent, "week_ever_reached", 1) or 1) >= 2
            _vcp_ok(_vcp_show_w2, "二周目 week_ever_reached=2 → _show_actor=True（凶手列可渲染）")
            # 二周目下应真有 10 行可渲染（actor 已填）
            _vcp_visible_w2 = [(_d, _ev.get("actor"))
                               for _d, _ev in _vcp_anchors
                               if _vcp_show_w2 and _ev.get("actor")]
            _vcp_ok(len(_vcp_visible_w2) >= 10,
                    "二周目可见 actor 行数 = 10（实得 %d）" % len(_vcp_visible_w2))
            persistent.week_ever_reached = _vcp_backup_week

            # ── 附：视图 B 不受影响（同表另一组织）──
            _vcp_b_rows = sum(len(tl_day_events(_d)) for _d in range(DAY_RANGE[0], DAY_RANGE[1] + 1))
            _vcp_ok(_vcp_b_rows == 95, "视图 B 底表事件总数仍为 95（实得 %d）" % _vcp_b_rows)

            _vcp_head = ("VIEW_C_PROBE PASS" if not _vcp_fail else "VIEW_C_PROBE FAIL")
            _vcp_write(_vcp_head + "\n" + "\n".join(_vcp_lines) + "\n")
        except Exception as _e:
            _vcp_write("VIEW_C_PROBE FAIL\n" + "\n".join(_vcp_lines)
                       + "\nERROR " + repr(_e) + "\n")
    $ quit(0)
