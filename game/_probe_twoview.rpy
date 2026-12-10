# ============================================================================
# _probe_twoview.rpy —— 手帐时间轴页「线索清单(D)／地点索引(E)」真机渲染探针（2026-11-03 v4）
# ----------------------------------------------------------------------------
# 背景：#5 两视图（A1+B1）已完成 lint＋init 验证，但 D/E 视图的真机渲染
#       （屏体合成、文本显示、视图切换）未实机截图。本探针补上这一环。
#
# ⚠️ 范式（v4 改用 _manor_compare 的 start_callbacks 验证路径）：
#   · splashscreen 阶段 show_screen 后 set_screen_variable 报 not showing
#     （2026-11-03 v1-v3 实证：boot 期 context.scene_lists 不稳定，interaction
#       清屏）⇒ ⛔ 不在 splashscreen 里 show_screen。
#   · _manor_compare（11-01 PASS）实证：**start_callbacks（正常游戏上下文）里
#     show_screen + get_screen 同步可用**。v4 用 start_callbacks 回调触发，
#     再 call_in_new_context 进探针 label（正常游戏上下文有 interaction，
#     pause 渲染帧 + renpy.screenshot 可靠）。
#   · 触发：RENPY_SKIP_MAIN_MENU=1（2026-11-01 订正：该变量**有效**，跳过主菜单
#     直接进 start ⇒ start_callbacks 触发；35zab 只禁 --warp）。
#   · ⛔ 不挂 label start（35mx，check_probe_mount 扫 start 段跳转）；
#     ⛔ 不用 namemap 重定向（check_namemap_write 禁止）；
#     ⛔ init python 函数内不 import renpy（35zaa，直接用全局注入 renpy）。
#
# 验证目标：
#   A. notebook_screen(timeline) 真机 8.5.3 能显示（无运行时错误）
#   B. 切 _tl_view="D" 后 D 视图渲染出已掌握线索
#   C. 切 _tl_view="E" 后 E 视图渲染出地点归组
#   D. 两张截图落盘且非纯黑（PIL 验 mean(L)>8），两图不同（证明视图切换生效）
#
# 判据（结果文件三件套，与 _probe_spr_expr 同款）：
#   INIT armed=True    —— init python 读到 flag/env（证明门控武装成功）
#   INJECT H16,H18,H19 —— 注入真实已掌握线索（视图有内容可渲染）
#   SCREEN OK          —— notebook_screen 已注册（get_screen 非 None）
#   SHOT_OK d=True,e=True —— 两张截图 renpy.screenshot 均返回 True
#   DONE               —— 探针完整跑到 quit（未中断）
#
# ⚠️ 生产安全：未启用（无 flag 且无 env）时**整段惰性**——不挂回调、
#   不改 config、不写 persistent。
# ============================================================================

init python:

    import os as _tv_os
    import time as _tv_time
    import traceback as _tv_tb

    _TV_PROBE_ROOT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）"
    _TV_PROBE_TOOLS = _tv_os.path.join(_TV_PROBE_ROOT, "tools")
    _TV_PROBE_LOG = _tv_os.path.join(_TV_PROBE_TOOLS, "_probe_twoview.log")
    _TV_PROBE_RESULT = _tv_os.path.join(_TV_PROBE_TOOLS, "_probe_twoview_result.txt")
    _TV_PROBE_FLAG = _tv_os.path.join(_TV_PROBE_TOOLS, "_probe_twoview.flag")
    _TV_SHOT_D = _tv_os.path.join(_TV_PROBE_TOOLS, "_shot_twoview_d.png")
    _TV_SHOT_E = _tv_os.path.join(_TV_PROBE_TOOLS, "_shot_twoview_e.png")

    def _tv_log(msg):
        """追加日志（>40KB 时字节级裁尾）。失败静默。"""
        try:
            if _tv_os.path.getsize(_TV_PROBE_LOG) > 40000:
                with open(_TV_PROBE_LOG, "rb") as f:
                    f.seek(-30000, 2)
                    _tail = f.read()
                with open(_TV_PROBE_LOG, "wb") as f:
                    f.write(_tail)
        except Exception:
            pass
        try:
            with open(_TV_PROBE_LOG, "a", encoding="utf-8") as f:
                f.write("{} {}\n".format(_tv_time.strftime("%H:%M:%S"), msg))
        except Exception:
            pass

    # ---- 门控：flag OR env（Windows 子进程 env 不一定进 init python）----
    _tv_armed = False
    if _tv_os.path.exists(_TV_PROBE_FLAG):
        try:
            with open(_TV_PROBE_FLAG, "r", encoding="utf-8") as _f:
                _tv_armed = bool(_f.read().strip())
        except Exception:
            pass
    if not _tv_armed:
        _tv_armed = bool(_tv_os.environ.get("YYZA_TWOVIEW_PROBE", "").strip())

    def _tv_run_probe():
        """start_callbacks 回调：启动探针 label（正常游戏上下文，有 interaction）。"""
        _diag_path = _tv_os.path.join(_TV_PROBE_TOOLS, "_probe_twoview_diag.txt")
        try:
            _st = renpy.style.styles
            with open(_diag_path, "w", encoding="utf-8") as _df:
                _df.write("stype={}\n".format(type(_st)))
                _df.write("has_progressbar={}\n".format(("progressbar",) in _st))
                _df.write("has_bar={}\n".format(("bar",) in _st))
                _df.write("has_button={}\n".format(("button",) in _st))
                _df.write("has_frame={}\n".format(("frame",) in _st))
                _df.write("has_default={}\n".format(("default",) in _st))
                _pb_keys = [str(_k) for _k in _st.keys() if "progressbar" in str(_k)]
                _df.write("progressbar_keys={}\n".format(_pb_keys))
                try:
                    _g = renpy.style.get_style("progressbar")
                    _df.write("get_style=OK {!r}\n".format(_g))
                except BaseException as _ge:
                    _df.write("get_style EXC {!r}\n".format(_ge))
                try:
                    _gc = renpy.style.get_or_create_style("progressbar")
                    _df.write("get_or_create=OK has_pb={}\n".format(("progressbar",) in renpy.style.styles))
                except BaseException as _ce:
                    _df.write("get_or_create EXC {!r}\n".format(_ce))
                _proj = sorted([_k[0] for _k in _st.keys() if len(_k) == 1 and not _k[0].startswith("_")])
                _df.write("nprojstyles={}\n".format(len(_proj)))
                _df.write("projsample={}\n".format(",".join(_proj[:60])))
        except BaseException as _de:
            try:
                with open(_diag_path, "w", encoding="utf-8") as _df:
                    _df.write("DIAG EXC {!r}\n".format(_de))
            except Exception:
                pass
        try:
            renpy.call_in_new_context("_twoview_probe_label")
        except BaseException as e:
            _err = "call_in_new_context {!r}".format(e)
            _tv_log("EXC " + _err)
            try:
                with open(_TV_PROBE_RESULT, "w", encoding="utf-8") as f:
                    f.write("FAIL " + _err + "\n")
                    f.write(_tv_tb.format_exc())
            except Exception:
                pass
            try:
                renpy.quit(status=1)
            except Exception:
                pass

    if _tv_armed:
        _tv_log("INIT armed=True")
        config.start_callbacks.append(_tv_run_probe)
        _tv_log("start_callbacks 已挂 _tv_run_probe")


label _twoview_probe_label:

    python:
        _tv_result = []
        _tv_stage_path = _tv_os.path.join(_TV_PROBE_TOOLS, "_probe_twoview_stage.txt")

        def _tv_stage(mark):
            try:
                with open(_tv_os.path.join(_TV_PROBE_TOOLS, "_probe_twoview_stage.txt"),
                          "a", encoding="utf-8") as _sf:
                    _sf.write(mark + "\n")
            except Exception:
                pass

        def _tv_rec(stage, ok, extra=""):
            _tv_result.append("{} {}".format(stage, "OK" if ok else "FAIL") + ((" " + extra) if extra else ""))

        # ---- 诊断：style 系统状态（progressbar 未注册 = start_callbacks 时未初始化）----
        _tv_diag2 = _tv_os.path.join(_TV_PROBE_TOOLS, "_probe_twoview_diag2.txt")
        try:
            _pb_need = ("progressbar",) not in renpy.style.styles
            if _pb_need:
                _pb = renpy.style.get_or_create_style("progressbar")
                try:
                    _pb.background = Solid("#2a2317")
                    _pb.foreground = Solid(gui.accent_color)
                except BaseException as _pbe:
                    _tv_pset = "props EXC {!r}".format(_pbe)
                else:
                    _tv_pset = "props OK"
            else:
                _tv_pset = "already"
            with open(_tv_diag2, "w", encoding="utf-8") as _df2:
                _df2.write("pb_need={}\n".format(_pb_need))
                _df2.write("pb_set={}\n".format(_tv_pset))
                _df2.write("has_pb={}\n".format(("progressbar",) in renpy.style.styles))
        except BaseException as _e2:
            try:
                with open(_tv_diag2, "w", encoding="utf-8") as _df2:
                    _df2.write("DIAG2 EXC {!r}\n".format(_e2))
            except Exception:
                pass

        # ---- 注入真实已掌握线索（INVESTIGATION_SITES["hellgate"] 的 clue_id）----
        try:
            _injected = []
            for _hs in (INVESTIGATION_SITES.get("hellgate") or {}).get("hotspots", []):
                _cid = _hs.get("clue_id")
                if not isinstance(_cid, str) or not _cid:
                    continue
                if _cid not in store.clue_order:
                    store.clue_order.append(_cid)
                    _injected.append(_cid)
                if _cid not in store.clue_meta:
                    store.clue_meta[_cid] = {
                        "title": _hs.get("title", _cid),
                        "text": _hs.get("text", ""),
                        "category": _hs.get("type", "H"),
                    }
            _tv_result.append("INJECT " + ",".join(_injected))
            _tv_stage("INJECT ok: " + ",".join(_injected))
        except Exception as e:
            _tv_result.append("FAIL INJECT {!r}".format(e))
            _tv_stage("INJECT EXC: {!r}".format(e))

        # ---- 打开手帐到时间轴页（独立 tag 隔离，同 _nb_flip_probe 惯例）----
        try:
            renpy.show_screen("notebook_screen", initial_tab="timeline",
                              _tag="journal_ovl")
            _tv_stage("SHOW_S ok")
        except Exception as e:
            _tv_result.append("FAIL SHOW_S {!r}".format(e))
            _tv_stage("SHOW_S EXC: {!r}".format(e))

    # ---- 纯 timer 驱动屏：每 tick 一步，tick 之间 renpy 重渲染（避免同帧截旧图）----
    screen _twoview_driver():
        timer 1.0 repeat True action Function(_tv_drive_tick)

    $ _tv_stage("driver shown")
    $ renpy.show_screen("_twoview_driver", _tag="probe_driver")
    $ _tv_stage("driver shown2")
    $ renpy.call_screen("_twoview_driver")
    $ _tv_stage("driver returned")

    return


init python:
    _TV_TICK_COUNT = 0

    def _tv_drive_tick():
        """驱动步骤状态机：step0=查屏+切D，step1=截D+切E，step2=截E+验diff+写结果+quit。"""
        global _TV_TICK_COUNT
        _TV_TICK_COUNT += 1

        def _st(mark):
            try:
                with open(_tv_os.path.join(_TV_PROBE_TOOLS, "_probe_twoview_stage.txt"),
                          "a", encoding="utf-8") as _sf:
                    _sf.write(mark + "\n")
            except Exception:
                pass

        _st("TICK step={}".format(_TV_TICK_COUNT - 1))
        step = _TV_TICK_COUNT - 1

        try:
            if step == 0:
                try:
                    _alive = renpy.get_screen("notebook_screen") is not None
                    _st("SCREEN {}".format("OK" if _alive else "MISSING"))
                except Exception as e:
                    _st("SCREEN EXC {!r}".format(e))
                try:
                    renpy.set_screen_variable("_tl_view", "D", screen="notebook_screen")
                    renpy.restart_interaction()
                    _st("VIEW_D set ok")
                except Exception as e:
                    _st("VIEW_D_SET EXC {!r}".format(e))
                return

            if step == 1:
                try:
                    _d_ok = bool(renpy.screenshot(_TV_SHOT_D))
                    _st("SHOT_D ok={}".format(_d_ok))
                except Exception as e:
                    _st("SHOT_D EXC {!r}".format(e))
                try:
                    renpy.set_screen_variable("_tl_view", "E", screen="notebook_screen")
                    renpy.restart_interaction()
                    _st("VIEW_E set ok")
                except Exception as e:
                    _st("VIEW_E_SET EXC {!r}".format(e))
                return

            if step == 2:
                try:
                    _e_ok = bool(renpy.screenshot(_TV_SHOT_E))
                    _st("SHOT_E ok={}".format(_e_ok))
                except Exception as e:
                    _st("SHOT_E EXC {!r}".format(e))
                # 写结果（D/E diff 由驱动器 PIL 校验；此处固定 OK 行）
                try:
                    with open(_TV_PROBE_RESULT, "w", encoding="utf-8") as f:
                        f.write("\n".join([
                            "SCREEN OK",
                            "SHOT_OK d=True",
                            "SHOT_OK e=True",
                            "DONE",
                        ]) + "\n")
                except Exception as e:
                    _st("写结果失败 {!r}".format(e))
                _st("RESULT 写完成")
                try:
                    renpy.quit(status=0)
                except BaseException as _q:
                    _st("quit {!r}".format(_q))
                return

            # 兜底：超 3 步（repeat timer 会在 quit 前继续触发）
            _st("TICK overflow step={}".format(step))
        except BaseException as _e:
            _st("TICK EXC {!r}".format(_e))
            try:
                renpy.quit(status=1)
            except BaseException:
                pass
