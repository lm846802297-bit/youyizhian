# ============================================================================
# _probe_cgfit.rpy —— 单张 frame CG 的「游戏内干净帧」取证（2026-10-27）
# ----------------------------------------------------------------------------
# 与 _probe_cg13.rpy 的区别：那一版由 config.periodic_callbacks 在主菜单阶段触发，
#       截图被主菜单 screen 层污染（实测 x<420 像素级相同 80–87%）。本版配合
#       `run --warp <script>:<line>` 使用：warp 直接进游戏、跳过主菜单 ⇒ 截图干净。
#
# 用法：
#   ① echo frame_cg_xxx > tools/_cgfit_probe.flag      （一行＝要拍的 image 名）
#   ② renpy.exe "<ROOT>/YYZA" run --warp script/d8_l4_reveal.rpy:157
#   ③ 读数：tools/_cgfit_probe.log ；截图：tools/_cgfit_shots/<name>.png
#   ④ 拍完删 flag（撤防）
#
# 两种模式（2026-10-27 补 CAPTURE）：
#   · 裸名字 `frame_cg_xxx` ⇒ SHOW 模式：清 scene ＋ show 这一张（tick 6 拍）
#   · `CAPTURE:label` ⇒ CAPTURE 模式：⛔ 不清 scene、不 show，直接拍「剧本自己叠好的
#     那一帧」（tick 45，等 dissolve 落定）；配套 `BOUNDS:<tag>` 行（可多行）额外记
#     该 tag 的屏幕矩形。用途：量「立绘 ＋ 画框 CG」合成后的真实色温／几何。
#
# ⚠️ 生产安全：无 flag ⇒ _cf_armed=False ⇒ 回调首行即返回，零副作用。
# ⚠️ 被 `.gitignore:63 YYZA/game/_*.rpy` 忽略 ⇒ 不进库。
# ============================================================================

init python:
    import os as _cf_os

    _CF_TOOLS = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools"
    _CF_FLAG = _cf_os.path.join(_CF_TOOLS, "_cgfit_probe.flag")
    _CF_DIR = _cf_os.path.join(_CF_TOOLS, "_cgfit_shots")
    _CF_LOG = _cf_os.path.join(_CF_TOOLS, "_cgfit_probe.log")

    def _cf_log(msg):
        try:
            with open(_CF_LOG, "a", encoding="utf-8") as f:
                f.write(msg + "\n")
        except Exception:
            pass

    _cf_armed = _cf_os.path.exists(_CF_FLAG)
    _cf_name = None
    _cf_capture = False
    _cf_bounds_tags = []
    if _cf_armed:
        try:
            with open(_CF_FLAG, encoding="utf-8") as f:
                for _ln in f:
                    _ln = _ln.strip()
                    if not _ln or _ln.startswith("#"):
                        continue
                    # `BOUNDS:<tag>` ⇒ 只记该 tag 的屏幕矩形，不改场景
                    if _ln.startswith("BOUNDS:"):
                        _cf_bounds_tags.append(_ln.split(":", 1)[1].strip())
                        continue
                    if _cf_name is None:
                        _cf_name = _ln
        except Exception as _e:
            _cf_log("INIT ERR %r" % (_e,))
        if _cf_name and _cf_name.startswith("CAPTURE:"):
            _cf_capture = True
            _cf_name = _cf_name.split(":", 1)[1].strip()
        _cf_log("INIT armed=True name=%r capture=%r bounds_tags=%r"
                % (_cf_name, _cf_capture, _cf_bounds_tags,))
        # 🔴 2026-10-28 实测：`transition.clear()`（n=0）清不掉**已经开跑**的 dissolve，
        #   同一条 warp 连拍两次亮度会漂（content 69.5/57.7、panel 3.2/2.6）；
        #   而靠「多等 40 tick」又会被剧本继续推进打断（tick47 时 tags 已换 ⇒ BOUNDS None、
        #   panel 122）。⇒ 正解＝**开局就把过渡关掉**（transitions=0 ⇒ `with` 立即完成）。
        try:
            _cf_log("TRANS_OFF prev=%r" % (renpy.game.preferences.transitions,))
            renpy.game.preferences.transitions = 0
        except Exception as _e:
            _cf_log("TRANS_OFF_ERR %r" % (_e,))

    _cf_ticks = 0
    _cf_stage = 0
    _cf_done = False
    _cf_hold = 0

    def _cf_cb():
        global _cf_ticks, _cf_stage, _cf_done, _cf_hold
        if not _cf_armed or _cf_done or not _cf_name:
            return
        _cf_ticks += 1
        if _cf_ticks == 1:
            # 🔴 2026-11-06：窗口被 persistent 记成 1440×810（11-04 陈旧
            #   twoview flag 期间的运行所致）⇒ gl2 面按 1440×810 居中放进
            #   DPI 虚拟化的 1851×1041 位图 ⇒ 截图＝3/4 内容＋四周黑边
            #   （尺度扫描实证 scale=1.33、offset=-340）。此处强制拗回。
            try:
                _old = renpy.get_physical_size()
                renpy.set_physical_size((1920, 1080))
                _cf_log("PHYSICAL %r -> %r" % (_old, renpy.get_physical_size()))
            except Exception as _e:
                _cf_log("PHYSICAL_ERR %r" % (_e,))
        # 🔴🔴 2026-11-06 **状态驱动**（取代一切 tick 计数）：
        #   warp 是「从头自动跳过交互」重放，periodic callback 的 tick 与剧本行
        #   **毫无对应关系**（实测 tick2 时画面已是 d7:1689 的雪景＋立绘）。
        #   ⇒ 正解＝每 tick 读 master 层正在显示的 tag，**命中目标 image 名就立刻拍**。
        #   `scene X`（＝`renpy.show(X)` ＋ `renpy.hide` 其它）在 master 层留 tag=X；
        #   剧本下一条 `scene` 会把它换掉 ⇒ 命中窗口＝那一行的存活期（d7:1665 后
        #   有 `pause 1.2` ≈72 tick，足够拍到）。
        try:
            _tags = renpy.get_showing_tags("master")
        except Exception as _e:
            _tags = ()
            _cf_log("TAGS_ERR %r" % (_e,))
        if _cf_name in _tags and _cf_stage == 0:
            _cf_stage = 0
            try:
                _cf_log("HIT master_tags=%r tick=%d" % (_tags, _cf_ticks))
                _cf_log("BOUNDS %r" % (renpy.get_image_bounds(_cf_name),))
                _cf_log("SCREEN_TAGS %r" % (renpy.get_showing_tags("screens"),))
                _cf_os.makedirs(_CF_DIR, exist_ok=True)
                _p = _cf_os.path.join(_CF_DIR, _cf_name + ".png")
                renpy.screenshot(_p)
                _cf_log("SHOT %s" % (_p,))
            except Exception as _e:
                _cf_log("SHOT_ERR %r" % (_e,))
            _cf_done = True
            _cf_log("DONE tick=%d" % _cf_ticks)
            import os
            os._exit(0)
        if _cf_stage == 0:
            try:
                if _cf_capture:
                    # ⛔ 不清 scene、不 show：拍「剧本自己叠好的那一帧」
                    for _s in ("say", "namebox", "quick_menu", "nvl", "choice",
                               "notify", "ctc", "history"):
                        try:
                            renpy.hide_screen(_s)
                        except Exception:
                            pass
                    _cf_log("CAPTURE %s tick=%d" % (_cf_name, _cf_ticks))
                else:
                    renpy.scene()                       # 清 master 层（剧本刚 scene 过）
                    # 🔴 2026-11-06：⛔ 不在这里 hide say——剧本此刻正停在它的
                    # say 交互里，外部 hide 会与 show 赛跑（id 'what' 异常）。
                    # say 框挪到 stage 2（拍帧前一刻）再摘，量测带 y 100-680
                    # 本就避开对话框。
                    renpy.show(_cf_name)
                    _cf_log("SHOW %s tick=%d" % (_cf_name, _cf_ticks))
                    # 🔴 2026-10-27：清掉**正在进行的 transition**，否则拍到的
                    # 是「旧场景 ⇄ 本 CG 的 dissolve 中间态」（实测 makkato 两次
                    # 截图 panel 均值 10.0 vs 32.2、content 42.3 vs 87.3 —— 同一
                    # 探针同一条 warp 行长出来的数字不同，根因就是它）。
                    try:
                        _n = len(renpy.game.interface.transition)
                        renpy.game.interface.transition.clear()
                        renpy.game.interface.transition_time.clear()
                        renpy.game.interface.transition_from.clear()
                        _cf_log("TRANS_CLEAR n=%d" % (_n,))
                    except Exception as _e2:
                        _cf_log("TRANS_CLEAR_ERR %r" % (_e2,))
            except Exception as _e:
                _cf_log("SHOW_ERR %r" % (_e,))
                _cf_done = True
                renpy.quit()
                return
            _cf_stage = 1
            _cf_hold = 0
            return
        if _cf_stage == 1:
            # 🔴 2026-11-06：改为**早拍**后不再 hold（hold 40 tick 会让剧本推进并
            #   scene 掉画框 CG，见上方注释）。tick1 show ＋ tick2 拍。
            _cf_stage = 2
            return
        if _cf_stage == 2:
            # 🔴 2026-11-06 终版：**单 tick 拍帧，⛔ 不 hide 任何交互屏**。
            #   实测史：① hide say ⇒ 与剧本赛跑（id 'what' 异常屏）；② hide
            #   choice ⇒ call screen 交互被拆、剧本前进、CG 被顶掉（BOUNDS
            #   None）；③ hide 后重 show 保底 ⇒ menu 交互中 renpy.show 死锁。
            #   say 框压 y>680、quick_menu 压屏底，量测带 y 100-680 均不受
            #   影响；10-27 的干净帧就是「不 hide、停在第一条 say」拍出来的。
            #   SCREEN_TAGS 只记不摘：若再现 notebook/driver 类赖屏，日志会
            #   点名（正解是清掉对应的陈旧 flag，不是在探针里 hide）。
            try:
                _cf_log("SCREEN_TAGS %r" % (renpy.get_showing_tags("screens"),))
            except Exception as _e:
                _cf_log("SCREEN_TAGS_ERR %r" % (_e,))
            try:
                _cf_log("BOUNDS %r" % (renpy.get_image_bounds(_cf_name),))
            except Exception as _e:
                _cf_log("BOUNDS_ERR %r" % (_e,))
            for _tg in _cf_bounds_tags:
                try:
                    _cf_log("BOUNDS_TAG %s %r" % (_tg, renpy.get_image_bounds(_tg)))
                except Exception as _e:
                    _cf_log("BOUNDS_TAG %s ERR %r" % (_tg, _e))
            try:
                _cf_log("SCREEN %r" % ((config.screen_width, config.screen_height),))
            except Exception:
                pass
            # 🔴 拍前再清一次 transition（CAPTURE 模式同理：0.5s dissolve 未必落定）
            try:
                _n = len(renpy.game.interface.transition)
                renpy.game.interface.transition.clear()
                renpy.game.interface.transition_time.clear()
                renpy.game.interface.transition_from.clear()
                _cf_log("TRANS_CLEAR_PRE_SHOT n=%d" % (_n,))
            except Exception as _e2:
                _cf_log("TRANS_CLEAR_PRE_SHOT_ERR %r" % (_e2,))
            try:
                _cf_os.makedirs(_CF_DIR, exist_ok=True)
                _p = _cf_os.path.join(_CF_DIR, _cf_name + ".png")
                renpy.screenshot(_p)
                _cf_log("SHOT %s" % (_p,))
            except Exception as _e:
                _cf_log("SHOT_ERR %r" % (_e,))
            _cf_done = True
            _cf_log("DONE tick=%d" % _cf_ticks)
            # 2026-11-06 实测：warp 落点的下一条语句若接交互（menu/call screen），
            # renpy.quit() 会被挂起的 interaction 吞掉 ⇒ 进程挂着直到外层超时（SHOT 其实已落盘）。
            # 拍帧日志已全部落盘（_cf_log 逐行 append），此处硬退出即可。
            import os
            os._exit(0)

    config.periodic_callbacks.append(_cf_cb)
