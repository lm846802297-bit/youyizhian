# -*- coding: utf-8 -*-
#=============================================================================
# systems/vfx_probe.rpy —— 挂点真机验证探针（开发专用，正篇零侵入）
#=============================================================================
# 目的：核对 P0/P1/P2 挂点在**真机渲染**上是否真的生效。
#   vfx.rpy 的 vfx_demo 只验证「函数能渲染出效果」（模块级、统一 bg_hall、
#   默认参数）；本探针验证「挂点处按挂点自己的参数调用的同一个函数，
#   在挂点自己的场景上下文里是否渲染出来」。
#
# 两个开关（环境变量，缺省全部关闭 → 正篇行为零变化）：
#   YYZA_VFX_ANCHOR=1   包装 vfx_*：调用即自动截图，然后**执行原函数**。
#                       截图文件名带模式前缀 ANCHOR + 调用点 file:line。
#   YYZA_VFX_NULL=1     包装 vfx_*：调用即自动截图，然后**不执行**（空操作）。
#                       截图文件名前缀 NULL。
#                       ← 两条通道截同一挂点，逐像素差分即该特效的净贡献。
#   YYZA_AFMCHECK=1     开 AFM 并记录当前语句推进轨迹（确认 --warp 能穿过
#                       say 语句到达深部挂点；CAP 通道也依赖它）。
#
# 为什么必须两通道，而不是「开特效 vs 特效落定后」单通道：
#   闪色/震动是自清除效果，理论上拍「中」和「后」两帧即可自证。但实测
#   MAD=0.00——两帧完全相同。原因是 renpy.screenshot() 在 renpy.pause()
#   阻塞期间抓不到中间态。所以改走 NULL 基线通道，这是唯一可判定的路径。
#
# 实现要点：
#   1. 不修改 vfx.rpy 一行代码——用 renpy.store 重绑定包装器实现钩子
#      （脚本里的 $ vfx_xxx(...) 运行时查 renpy.store，故重绑定生效）。
#   2. 调用点定位：renpy.game.contexts[-1].current → script.lookup() →
#      node.filename / node.linenumber，即 `$ vfx_xxx` 那一行。
#      ⚠️ 这个定位**只能在包装器内**做：包装器内 ctx.current 仍指向该
#      $ 语句（行号正确）；语句执行完后 ctx.current 已推进到下一句，
#      在 redraw 回调里读会得到 +1 的行号。故截图触发必须放包装器里，
#      不能靠回调按行号匹配。
#   3. 截图走 renpy.screenshot() 取**游戏内部渲染缓冲**（surftree），
#      绕开 Windows 窗口层级，窗口被遮挡也能抓到真实画面。
#   4. 闪色须「先登记、后调用」：renpy.with_statement → do_with →
#      interact(trans_pause=True)（display/core.py:1478-1480）同步阻塞到
#      转场播完，返回后再登记就抓不到转场中段帧。
#   5. 震动特例：vfx_shake_scene(strength, duration) 在 duration>0 时
#      函数内部 renpy.pause() 阻塞，回调排队、截图落到 pause 结束之后
#      （层已复位）→ MAD 0。故包装器强制 duration=0（持续震动到进程被杀）。
#      vfx.rpy:283 的 vfx_demo 用同样办法绕开。
#   6. ⚠️ init 语句在 full_restart 后会**重跑**（--warp 就是 full_restart），
#      故：日志用 append 模式、回调去重、包装器加一次性标记，否则日志被截断、
#      回调重复、包装器层层套娃。
#   7. ⚠️ init python 的局部变量全部落进 renpy.store 共享命名空间。本文件
#      所有临时变量一律带 _vp_ 前缀——曾误用 _p，覆盖 options.rpy 的 _p()
#      包装器，导致启动即 TypeError: 'Preferences' object is not callable。
#   8. 冻结 AFM：截图窗口内 afm_enable=False，让对话框停在原地。两条通道
#      截到同一句台词 → 差分不含台词推进噪声。窗口结束后恢复。
#=============================================================================

init python:
    import os as _vp_os
    import time as _vp_time

    # ⚠️ 跳过启动画面（splash screen）：--warp 在启动画面之后才执行，
    #    启动画面不响应输入，key_press/AFM 均无法推进。
    renpy.config.boot_load_screen = None

    # 截图目录：驱动通过 YYZA_VFX_SHOTDIR 传入本轮 run 目录（run_<毫秒>），
    # 只增不删——绕开安全删除守卫的批量删除阈值，历史 run 可回溯比对。
    _VP_DIR = _vp_os.environ.get("YYZA_VFX_SHOTDIR") or (
        _vp_os.path.join(config.basedir, "..", "tools"))
    try:
        _vp_os.makedirs(_VP_DIR, exist_ok=True)
    except Exception:
        pass
    _VP_ON = _vp_os.environ.get("YYZA_VFX_ANCHOR") == "1"
    _VP_NULL = _vp_os.environ.get("YYZA_VFX_NULL") == "1"
    _VP_AFM = _vp_os.environ.get("YYZA_AFMCHECK") == "1"
    _VP_LOGPATH = _VP_DIR + "\\_anchor_afm.log"
    # 模式前缀：两通道截图分属不同文件名，供逐像素差分对齐
    _VP_MODE = "NULL" if _VP_NULL else ("ANCHOR" if _VP_ON else "PLAIN")

    # 各特效的截图延迟（秒）：真机实测校准值，来自 vfx.rpy 的 vfx_demo
    #   flash 0.16 —— Fade 转场播放中段
    #   shake 0.01 —— ⚠️ 必须是震动周期**峰值附近**。vfx_shake_t 一轮 9×0.02
    #                 =0.18s，各段端点偏移依次为 ±s, ±0.6s, ±0.3s, ±0.15s, 0
    #                 —— 0.14s 恰落在 ±0.15s 的衰减尾，位移近乎为 0，实测
    #                 best_shift=0.0px 会误判为 WEAK。取 0.01 落在第一段
    #                 0→+s 的上升沿，回调最多再滞后一帧（~0.016s），仍在峰值区。
    #   noise 0.60 / snow 1.40 / spark 1.40 —— 粒子已铺开
    #   fog   3.40 —— 走完 2.5s 淡入
    #   off   0.50 —— 收束后确认图层已消失
    _VP_DELAY = {
        "flash": 0.16, "shake": 0.01, "noise": 0.60,
        "snow": 1.40, "spark": 1.40, "fog": 3.40, "off": 0.50,
    }

    # (函数名, 标签)
    _VP_TARGETS = [
        ("vfx_flash",       "flash"),
        ("vfx_shake_scene", "shake"),
        ("vfx_noise_on",    "noise"),
        ("vfx_snow_on",     "snow"),
        ("vfx_spark_on",    "spark"),
        ("vfx_fog_on",      "fog"),
        ("vfx_noise_off",   "off"),
        ("vfx_snow_off",    "off"),
        ("vfx_spark_off",   "off"),
        ("vfx_fog_off",     "off"),
    ]

    # ---- 一次性状态（init 重跑时读回，避免重复初始化）----
    _vp_st = getattr(renpy.store, "_vp_state", None)
    if not isinstance(_vp_st, dict):
        _vp_st = {"pending": [], "log": None, "last_log": 0.0,
                  "hooked": False, "tick_name": None,
                  "unfreeze_at": 0.0}
        renpy.store._vp_state = _vp_st
    _vp_pending = _vp_st["pending"]
    _vp_log = _vp_st["log"]
    if _vp_log is None and (_VP_ON or _VP_AFM):
        try:
            _vp_log = open(_VP_LOGPATH, "a", encoding="utf-8")
            _vp_st["log"] = _vp_log
        except Exception:
            _vp_log = None
    _vp_last_log = _vp_st["last_log"]

    def _vp_site():
        """当前正在执行的语句的 (filename, linenumber)。"""
        try:
            ctx = renpy.game.contexts[-1]
            node = renpy.game.script.lookup(ctx.current)
            return (getattr(node, "filename", "?"),
                    getattr(node, "linenumber", 0))
        except Exception:
            return ("?", 0)

    def _vp_shot(tag, fn, ln):
        safe = ("%s_%d" % (str(fn).replace("\\", "/").replace("/", "_")
                           .replace(".rpy", "").replace(".", "_"), ln)
                ).replace(" ", "")
        path = _VP_DIR + "\\_anchor_%s_%s_%s.png" % (_VP_MODE, tag, safe)
        try:
            renpy.screenshot(path)
        except Exception as _e:
            try:
                _lg = renpy.store._vp_state.get("log")
                if _lg is not None:
                    _lg.write("SHOTERR%-8s %-8s %s\n" % (_VP_MODE, tag, _e))
                    _lg.flush()
            except Exception:
                pass

    def _vp_sched(tag, delay):
        fn, ln = _vp_site()
        _vp_pending.append((_vp_time.time() + delay, tag, fn, ln))

    def _vp_tick():
        st = renpy.store._vp_state
        now = _vp_time.time()
        # ⚠️ --warp = full_restart() 会清空 init 阶段设的 afm_enable / text_cps，
        #    且游戏自身代码会在运行期反复覆盖偏好。
        #    故每帧检查：afm_enable 一旦被置 False 立即恢复。
        #    同时用 key_press 推进启动序列（引擎卡在 splash/main menu 阶段）。
        if _VP_AFM:
            try:
                _p = renpy.game.preferences
                _p.afm_enable = True
                _p.afm_time = 1
                _p.using_afm_enable = False
                _p.afm_after_click = False
                _p.text_cps = 0
                if not st.get("_vp_last_click") or now - st["_vp_last_click"] > 0.1:
                    renpy.key_press("mouse1")
                    st["_vp_last_click"] = now
            except Exception:
                pass
        pend = st["pending"]
        lg = st["log"]
        for i in range(len(pend) - 1, -1, -1):
            at, tag, fn, ln = pend[i]
            if now >= at:
                pend.pop(i)
                _vp_shot(tag, fn, ln)
                if lg is not None:
                    try:
                        lg.write("SHOT%7.2f %-8s %-30s %s:%d\n"
                                 % (now, _VP_MODE, tag, fn, ln))
                        lg.flush()
                    except Exception:
                        pass
        # 冻结窗口结束 → 恢复 AFM
        if st.get("unfreeze_at") and now >= st["unfreeze_at"]:
            try:
                renpy.game.preferences.afm_enable = True
            except Exception:
                pass
            st["unfreeze_at"] = 0.0
        if lg is not None and _VP_AFM and now - st["last_log"] > 0.25:
            st["last_log"] = now
            fn, ln = _vp_site()
            try:
                lg.write("%7.2f %-36s %6d\n" % (now, fn, ln))
                lg.flush()
            except Exception:
                pass
        return False

    # 截图/日志回调：按函数名去重（init 重跑会新建函数对象，is 判断无效）
    if _VP_ON or _VP_NULL or _VP_AFM:
        _cb = renpy.config.needs_redraw_callbacks
        if _vp_st["tick_name"] not in [getattr(c, "__name__", "")
                                       for c in _cb]:
            _cb.append(_vp_tick)
            _vp_st["tick_name"] = "_vp_tick"

    # ---- AFM：让 say 自动前进，使 --warp 能穿过对话到达深部挂点 ----
    if _VP_AFM:
        try:
            renpy.game.preferences.afm_enable = True
            renpy.game.preferences.afm_time = 40
            renpy.game.preferences.using_afm_enable = False
            renpy.game.preferences.afm_after_click = False
            renpy.game.preferences.text_cps = 0
        except Exception:
            pass

    # ---- 两通道都用包装器：ANCHOR 执行原函数，NULL 空操作 ----
    if (_VP_ON or _VP_NULL) and not _vp_st["hooked"]:
        _vp_wrapped = []
        for _vp_n, _vp_t in _VP_TARGETS:
            try:
                _vp_f = getattr(renpy.store, _vp_n)
            except Exception:
                continue
            def _mk(fn, tag, do_call):
                def _w(*a, **kw):
                    _vp_sched(tag, _VP_DELAY[tag])
                    try:
                        _lg0 = renpy.store._vp_state.get("log")
                        if _lg0 is not None:
                            _fn0, _ln0 = _vp_site()
                            _lg0.write("CALL%7.2f %-8s %-8s %s:%d\n"
                                       % (_vp_time.time(), _VP_MODE, tag,
                                          _fn0, _ln0))
                            _lg0.flush()
                    except Exception:
                        pass
                    # 冻结 AFM：截图窗口内对话框不推进，两通道截到同一句
                    # 台词 → 差分只含特效净贡献，不含台词变化噪声。
                    try:
                        renpy.game.preferences.afm_enable = False
                        renpy.store._vp_state["unfreeze_at"] = (
                            _vp_time.time() + _VP_DELAY[tag] + 0.15)
                    except Exception:
                        pass
                    if tag == "shake" and do_call and len(a) >= 2:
                        a = list(a)
                        a[1] = 0.0
                    return fn(*a, **kw) if do_call else None
                return _w
            setattr(renpy.store, _vp_n,
                    _mk(_vp_f, _vp_t, _VP_ON))
            _vp_wrapped.append(_vp_n)
        _vp_st["hooked"] = True
        if _vp_log is not None:
            try:
                _vp_log.write("%s wrapped(%d): %s\n"
                              % (_VP_MODE, len(_vp_wrapped),
                                 ",".join(_vp_wrapped)))
                _vp_log.flush()
            except Exception:
                pass
