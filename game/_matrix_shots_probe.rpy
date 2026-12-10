# -*- coding: utf-8 -*-
# _matrix_shots_probe.rpy —— 22.2/11.3/22.4 三矩阵 UI 截图探针（2026-11-08 重建版）
# ----------------------------------------------------------------------------
# 产物（全部落 tools/）：
#   _shot_presence_timeline_empty.png  在场者总表·空台账（仅各日动线空带）
#   _shot_presence_timeline_day3.png   在场者总表·第 3 天埋点（昼在场/夜缺席）
#   _shot_presence_timeline_day5.png   在场者总表·第 5 天埋点（昼/夜全在场）
#   _shot_co_conspiracy_open.png       共犯潜力屏（手帐真实入口打开后）
#   _shot_co_conspiracy_return.png     关闭共犯屏后回到手帐
#   _shot_dead_relay_tab.png           死者接力 tab（共用共犯屏第二页）
#   _matrix_shots_probe.log            过程日志（MATRIX_SHOTS_PROBE ALL PASS/FAIL）
# 门控：_voice_probe.rpy label splashscreen 首位（38bt）；env YYZA_MATRIX_SHOTS_PROBE=1
#       或 flag tools/_matrix_shots_probe.flag（双通道，本机 launcher env 不可靠教训）。
# 体例：modal 屏不挂死靠 renpy.pause(N, modal=False)；手帐入口走真实入口卡
#       （focus_at_point 扫描，考古自原 _dead_relay_probe.rpy 476b5d36，已验证）。
# ----------------------------------------------------------------------------
init 1 python:
    import os, time, traceback
    _MS_ROOT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）"
    _MS_TOOLS = os.path.join(_MS_ROOT, "tools")
    _MS_LOG = os.path.join(_MS_TOOLS, "_matrix_shots_probe.log")
    _MS_FLAG = os.path.join(_MS_TOOLS, "_matrix_shots_probe.flag")

    def _ms_log(msg):
        try:
            with open(_MS_LOG, "a", encoding="utf-8") as f:
                f.write("{} {}\n".format(time.strftime("%H:%M:%S"), msg))
        except Exception:
            pass

    def _ms_shot(name):
        p = os.path.join(_MS_TOOLS, "_shot_%s.png" % name)
        ok = renpy.screenshot(p)
        try:
            sz = os.path.getsize(p)
        except Exception:
            sz = -1
        _ms_log("SHOT %s ok=%s size=%s" % (name, ok, sz))
        return ok and sz > 0

    def _ms_hit(x, y):
        try:
            return renpy.display.render.focus_at_point(x, y)
        except Exception:
            return None

    def _ms_dispatch(d):
        w = getattr(d, "widget", None) or d
        act = getattr(w, "action", None) or getattr(d, "arg", None)
        acts = act if isinstance(act, (list, tuple)) else [act]
        for a in acts:
            cb = getattr(a, "callable", None)
            if cb is not None:
                args = getattr(a, "args", ())
                kwargs = getattr(a, "kwargs", {})
                if args:
                    cb(*args, **kwargs)
                else:
                    try:
                        a()
                    except Exception:
                        pass
        return True

    def _ms_find_entry():
        """扫手帐「共犯潜力」入口卡（action args 以 co_conspiracy_player 开头）。"""
        for x in range(40, 1240, 20):
            for y in range(40, 700, 20):
                d = _ms_hit(x, y)
                if d is None:
                    continue
                w = getattr(d, "widget", None) or d
                act = getattr(w, "action", None)
                acts = act if isinstance(act, (list, tuple)) else [act]
                for a in acts:
                    args = getattr(a, "args", ())
                    if any(str(v).startswith("co_conspiracy_player") for v in args):
                        return (x, y, d)
        return None

    def _ms_close_co():
        """关共犯潜力屏：扫 Return action 触发，hide_screen 兜底。"""
        _close = None
        for x in range(0, 1360, 20):
            for y in range(0, 900, 20):
                d = _ms_hit(x, y)
                if d is None:
                    continue
                w = getattr(d, "widget", None) or d
                act = getattr(w, "action", None)
                acts = act if isinstance(act, (list, tuple)) else [act]
                for a in acts:
                    if type(a).__name__ == "Return":
                        _close = d
                        break
                if _close:
                    break
            if _close:
                break
        if _close is not None:
            w = getattr(_close, "widget", None) or _close
            act = getattr(w, "action", None)
            acts = act if isinstance(act, (list, tuple)) else [act]
            for a in acts:
                if type(a).__name__ == "Return":
                    a()
        renpy.hide_screen("co_conspiracy_player")

    def _ms_open_co_from_journal():
        """手帐真实入口 → 共犯潜力屏。返回 (x, y, 页号)；失败 assert。"""
        pages = get_journal_pages()
        _page = next((i for i, p in enumerate(pages) if p.get("title") == "共犯潜力"), -1)
        assert _page >= 0, "手帐未生成共犯潜力页"
        store.journal_current = _page
        store.journal_closed = False
        renpy.show_screen("notebook_3d_screen", _standalone=False)
        renpy.pause(1.0, modal=False)
        assert renpy.get_screen("notebook_3d_screen") is not None, "手帐屏未显示"
        _e = _ms_find_entry()
        assert _e is not None, "未找到手帐共犯潜力入口"
        _ms_log("ENTRY found point=(%s,%s) page=%s" % (_e[0], _e[1], _page))
        _ms_dispatch(_e[2])
        renpy.pause(0.8, modal=False)
        assert renpy.get_screen("co_conspiracy_player") is not None, "入口未打开共犯潜力屏"
        return (_e[0], _e[1], _page)

label _matrix_shots_entry:
    python:
        _old_marks = dict((k, dict(v)) for k, v in (getattr(store, "timeline_marks", {}) or {}).items())
        _old_current = getattr(store, "journal_current", 0)
        _old_closed = getattr(store, "journal_closed", True)
        try:
            # ⓪ 自清 flag（38bt：入口自清，防遗留 flag 永久 armed 截胡）
            try:
                if os.path.exists(_MS_FLAG):
                    os.remove(_MS_FLAG)
                    _ms_log("flag self-cleared")
            except Exception:
                pass

            # ① 在场者总表三连拍（timeline_screen：modal＋use notebook_timeline）
            store.timeline_marks = {}
            renpy.show_screen("timeline_screen")
            renpy.pause(1.2, modal=False)
            assert renpy.get_screen("timeline_screen") is not None, "timeline_screen 未显示"
            assert _ms_shot("presence_timeline_empty"), "空台账截图失败"
            _ms_log("PASS presence empty")

            add_timeline_mark(3, 0, True)
            add_timeline_mark(3, 1, False)
            renpy.restart_interaction()
            renpy.pause(0.8, modal=False)
            assert _ms_shot("presence_timeline_day3"), "第 3 天截图失败"
            _ms_log("PASS presence day3")

            store.timeline_marks = {5: {0: True, 1: True}}
            renpy.restart_interaction()
            renpy.pause(0.8, modal=False)
            assert _ms_shot("presence_timeline_day5"), "第 5 天截图失败"
            _ms_log("PASS presence day5")

            renpy.hide_screen("timeline_screen")
            renpy.pause(0.3, modal=False)

            # ② 共犯潜力 open / return（走手帐真实入口卡，端到端）
            _ms_open_co_from_journal()
            # modal 屏（zorder 330）盖住手帐（zorder 320）：先合上手帐再拍
            renpy.hide("notebook_3d_screen")
            renpy.pause(0.4, modal=False)
            assert _ms_shot("co_conspiracy_open"), "共犯潜力 open 截图失败"
            _ms_log("PASS co_conspiracy open")

            _ms_close_co()
            assert renpy.get_screen("co_conspiracy_player") is None, "共犯屏未关闭"
            renpy.show_screen("notebook_3d_screen", _standalone=False)
            renpy.pause(0.8, modal=False)
            assert _ms_shot("co_conspiracy_return"), "回到手帐截图失败"
            _ms_log("PASS co_conspiracy return (back at journal)")
            renpy.hide("notebook_3d_screen")
            renpy.pause(0.3, modal=False)

            # ③ 死者接力 tab：二轮真实入口 → 合手帐 → 切 relay_tab → 拍
            _ms_open_co_from_journal()
            renpy.hide("notebook_3d_screen")
            renpy.pause(0.4, modal=False)
            try:
                renpy.set_screen_variable("_tab", "relay_tab", screen="co_conspiracy_player")
                renpy.restart_interaction()
                renpy.pause(0.6, modal=False)
                _ms_log("TAB switched via set_screen_variable(_tab, relay_tab)")
            except Exception as _e:
                _ms_log("WARN set_screen_variable failed: %r" % (_e,))
            assert _ms_shot("dead_relay_tab"), "死者接力 tab 截图失败"
            _ms_log("PASS dead relay tab")
            _ms_close_co()
            assert renpy.get_screen("co_conspiracy_player") is None

            _ms_log("=== MATRIX_SHOTS_PROBE ALL PASS ===")
        except Exception:
            _ms_log("FAIL %s" % traceback.format_exc())
            renpy.quit(status=1)
        finally:
            try:
                renpy.hide_screen("co_conspiracy_player")
                renpy.hide_screen("notebook_3d_screen")
                renpy.hide_screen("timeline_screen")
            except Exception:
                pass
            try:
                store.timeline_marks = _old_marks
                store.journal_current = _old_current
                store.journal_closed = _old_closed
            except Exception:
                pass
        renpy.quit(status=0)
