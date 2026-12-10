# ============================================================================
# _fontcmp_probe.rpy —— 字体豆腐块 A/B/C 对照探针（2026-11-04）
# ----------------------------------------------------------------------------
# 目的：让 Ren'Py **亲自渲染**同一句中文，分三组对照，分流豆腐块根因。
#   A = 裸字体 fonts/SourceHanSansCN-Regular.otf
#   B = 生产写法 FontGroup().add(path,None,None) + _GLYPH_REMAP.remap（gui.rpy 同款）
#   C = 生产写法 + 额外 remap 0x0041('A')→0x25CF('●')  // 仅本地一次性注入对照
#
# 归因判据（看 _fontcmp_shot_*.png）：
#   A 豆腐块 ⇒ 加载链/环境态问题（与 remap 无关）
#   A 正常 + B 豆腐块 ⇒ remap 修复(9ad17dc7)引入
#   A 正常 + B 正常 ⇒ 生产写法没问题，豆腐块来自具体文本/字体名/别处覆盖
#
# 范式：复用 _probe_twoview 的 start_callbacks + timer 驱动屏（pause 会卡死）。
# 生产安全：无 flag 且无 env 时整段惰性。
# ============================================================================
init python:

    import os as _fc_os
    import time as _fc_time
    import traceback as _fc_tb

    _FC_ROOT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）"
    _FC_TOOLS = _fc_os.path.join(_FC_ROOT, "tools")
    _FC_RESULT = _fc_os.path.join(_FC_TOOLS, "_fontcmp_result.txt")
    _FC_STAGE = _fc_os.path.join(_FC_TOOLS, "_fontcmp_stage.txt")
    _FC_FLAG = _fc_os.path.join(_FC_TOOLS, "_fontcmp.flag")
    _FC_SHOT_A = _fc_os.path.join(_FC_TOOLS, "_fontcmp_shot_a.png")
    _FC_SHOT_B = _fc_os.path.join(_FC_TOOLS, "_fontcmp_shot_b.png")
    _FC_SHOT_C = _fc_os.path.join(_FC_TOOLS, "_fontcmp_shot_c.png")
    _FC_SHOT_D = _fc_os.path.join(_FC_TOOLS, "_fontcmp_shot_d.png")

    def _fc_stage(mark):
        try:
            # 🔴 35lm：日志体量上限（append 前查，超 200 KB 即重建，⛔ 无上限产物）
            if _fc_os.path.exists(_FC_STAGE) and _fc_os.path.getsize(_FC_STAGE) > 200000:
                _fc_os.remove(_FC_STAGE)
            with open(_FC_STAGE, "a", encoding="utf-8") as _sf:
                _sf.write("{} {}\n".format(_fc_time.strftime("%H:%M:%S"), mark))
        except Exception:
            pass

    # ---- 门控：flag OR env ----
    _fc_armed = False
    if _fc_os.path.exists(_FC_FLAG):
        try:
            with open(_FC_FLAG, "r", encoding="utf-8") as _f:
                _fc_armed = bool(_f.read().strip())
        except Exception:
            pass
    if not _fc_armed:
        _fc_armed = bool(_fc_os.environ.get("YYZA_FONTCMP_PROBE", "").strip())

    def _fc_build_b():
        """生产写法：FontGroup + 全量 remap（与 gui.rpy _yyza_font 同款）。"""
        try:
            _f = FontGroup().add("fonts/SourceHanSansCN-Regular.otf", None, None)
            for _a, _b in _GLYPH_REMAP.items():
                _f.remap(_a, _b)
            return _f
        except BaseException as _e:
            _fc_stage("buildB EXC {!r}".format(_e))
            return "fonts/SourceHanSansCN-Regular.otf"

    def _fc_build_c():
        """生产写法 + 本地一次性注入对照 remap（把 'A' 映射为 ●）。"""
        try:
            _f = _fc_build_b()
            _f.remap(0x0041, 0x25CF)  # A → ●  （阳性对照：若 remap 生效，C 组的 A 变圆点）
            return _f
        except BaseException as _e:
            _fc_stage("buildC EXC {!r}".format(_e))
            return "fonts/SourceHanSansCN-Regular.otf"

    def _fc_run_probe():
        """start_callbacks 回调：进探针 label。"""
        try:
            renpy.call_in_new_context("_fontcmp_probe_label")
        except BaseException as e:
            _fc_stage("call EXC {!r}\n{}".format(e, _fc_tb.format_exc()))
            try:
                renpy.quit(status=1)
            except Exception:
                pass

    if _fc_armed:
        _fc_stage("INIT armed=True")
        config.start_callbacks.append(_fc_run_probe)
        _fc_stage("start_callbacks 已挂 _fc_run_probe")


label _fontcmp_probe_label:

    python:
        _fc_stage("label entered")
        _fc_fontA = "fonts/SourceHanSansCN-Regular.otf"
        _fc_fontB = _fc_build_b()
        _fc_fontC = _fc_build_c()
        _fc_stage("fonts built A={} B={} C={}".format(
            type(_fc_fontA).__name__, type(_fc_fontB).__name__, type(_fc_fontC).__name__))
        _fc_stage("gui.text_font type={} fontB_type={}".format(
            type(gui.text_font).__name__, type(_fc_fontB).__name__))
        # 诊断：默认字体链实际解析出的 font 值（手帐 D/E 无 font 属性，走这条链）
        try:
            _sd = renpy.style.get_style("default")
            _sd_font = getattr(_sd, "font", "NO_ATTR")
            _fc_stage("DIAG style.default.font type={} repr={:.120}".format(
                type(_sd_font).__name__, repr(_sd_font)))
            # 与 gui.text_font / fontB 是否同一对象
            _fc_stage("DIAG default.font is gui.text_font? {} | is fontB? {}".format(
                _sd_font is gui.text_font, _sd_font is _fc_fontB))
        except BaseException as _de:
            _fc_stage("DIAG style.default EXC {!r}".format(_de))
        # 强制注册 progressbar（start_callbacks 阶段 screens.rpy style 未 apply，
        # call_screen 渲染 Bar 组件时会抛 Style 'progressbar' does not exist —— 同 twoview 探针）
        if ("progressbar",) not in renpy.style.styles:
            _pb = renpy.style.get_or_create_style("progressbar")
            _pb.background = Solid("#2a2317")
            _pb.foreground = Solid(gui.accent_color)
            _fc_stage("progressbar registered (get_or_create)")
        else:
            _fc_stage("progressbar already")

    # ---- 纯 timer 驱动屏：step0=截A, step1=截B, step2=截C, step3=写结果+quit ----
    screen _fontcmp_driver():
        timer 0.6 repeat True action Function(_fc_drive_tick)

    $ renpy.show_screen("_fontcmp_driver", _tag="fontcmp_driver")
    $ _fc_stage("driver shown")
    $ renpy.call_screen("_fontcmp_driver")
    $ _fc_stage("driver returned")
    return


init python:
    _FC_TICK = 0

    def _fc_drive_tick():
        """驱动状态机：每次 tick 渲染一组并截图，tick 之间 Ren'Py 重渲染。"""
        global _FC_TICK
        _FC_TICK += 1
        step = _FC_TICK - 1

        def _fin(lines, status):
            try:
                with open(_FC_RESULT, "w", encoding="utf-8") as _f:
                    _f.write("\n".join(lines) + "\n")
            except Exception as e:
                _fc_stage("写结果失败 {!r}".format(e))
            _fc_stage("RESULT 写完成 status={}".format(status))
            try:
                renpy.quit(status=status)
            except BaseException as _q:
                _fc_stage("quit {!r}".format(_q))

        try:
            if step == 0:
                _fc_stage("STEP0 渲染A 裸字体")
                renpy.hide_screen("_fontcmp_driver")
                renpy.show_screen("_fontcmp_group_a")
                return
            if step == 1:
                _fc_stage("STEP1 截A + 渲染B")
                renpy.screenshot(_FC_SHOT_A)
                renpy.hide_screen("_fontcmp_group_a")
                renpy.show_screen("_fontcmp_group_b")
                return
            if step == 2:
                _fc_stage("STEP2 截B + 渲染C")
                renpy.screenshot(_FC_SHOT_B)
                renpy.hide_screen("_fontcmp_group_b")
                renpy.show_screen("_fontcmp_group_c")
                return
            if step == 3:
                _fc_stage("STEP3 截C + 渲染D（默认链，手帐写法）")
                renpy.screenshot(_FC_SHOT_C)
                renpy.hide_screen("_fontcmp_group_c")
                renpy.show_screen("_fontcmp_group_d")
                return
            if step == 4:
                _fc_stage("STEP4 截D + 渲染E（修复对照：style.default.font=gui.text_font）")
                renpy.screenshot(_FC_SHOT_D)
                # 阳性对照：把默认链的 font 强制设为 gui.text_font（FontGroup），
                # 若 E 组豆腐块消失 ⇒ 证明修复方向正确（默认链须指向 FontGroup）
                try:
                    _sdef = renpy.style.get_style("default")
                    _sdef.font = gui.text_font
                    renpy.restart_interaction()
                    _fc_stage("STEP4 style.default.font 已设为 gui.text_font")
                except BaseException as _se:
                    _fc_stage("STEP4 set font EXC {!r}".format(_se))
                renpy.hide_screen("_fontcmp_group_d")
                renpy.show_screen("_fontcmp_group_e")
                return
            if step == 5:
                _fc_stage("STEP5 截E + 写结果")
                renpy.screenshot(_FC_SHOT_E)
                _fin(["A_BARE", "B_GROUP_REMAP", "C_GROUP_REMAP_PLUS_A",
                      "D_DEFAULT_CHAIN", "E_DEFAULT_CHAIN_FIXED", "DONE"], 0)
                return
            _fc_stage("TICK overflow step={}".format(step))
        except BaseException as e:
            _fc_stage("TICK EXC {!r}\n{}".format(e, _fc_tb.format_exc()))
            try:
                renpy.quit(status=1)
            except BaseException:
                pass


# ---- 三个对照屏：同句中文（真实手帐文案）+ emoji + 拉丁，仅字体不同 ----
# 阳性对照：C 组含 'A'，若 remap(0x0041→●) 生效则显示为圆点而非字母 A。
# ⚠️ 文本改用真实手帐文案（标题/筛选/章节行），确保覆盖触发豆腐块的字符集。
screen _fontcmp_group_a():
    frame:
        xfill True yfill True
        background Solid("#1a1410")
        vbox:
            spacing 14
            xalign 0.5 yalign 0.5
            text "A·裸字体（无 remap）" font "fonts/SourceHanSansCN-Regular.otf" size 40 color "#ffffff"
            text "线索清单 第1章 归档记录" font "fonts/SourceHanSansCN-Regular.otf" size 34 color "#f0e6c8"
            text "地点：书房 走廊 密室 玄关 中庭 餐厅 浴室 客房 书房" font "fonts/SourceHanSansCN-Regular.otf" size 30 color "#d4a855"
            text "第1章·第3章·第4章 第5章 第6章 第7章" font "fonts/SourceHanSansCN-Regular.otf" size 30 color "#ffffff"
            text "已掌握 未掌握 归档 筛选 排序 清空 返回 上页 下页" font "fonts/SourceHanSansCN-Regular.otf" size 30 color "#f0e6c8"
            text "Aa 线索 Latin 中文" font "fonts/SourceHanSansCN-Regular.otf" size 30 color "#ffffff"

screen _fontcmp_group_b():
    frame:
        xfill True yfill True
        background Solid("#1a1410")
        vbox:
            spacing 14
            xalign 0.5 yalign 0.5
            text "B·生产写法 FontGroup+remap" font _fc_fontB size 40 color "#ffffff"
            text "线索清单 第1章 归档记录" font _fc_fontB size 34 color "#f0e6c8"
            text "地点：书房 走廊 密室 玄关 中庭 餐厅 浴室 客房 书房" font _fc_fontB size 30 color "#d4a855"
            text "第1章·第3章·第4章 第5章 第6章 第7章" font _fc_fontB size 30 color "#ffffff"
            text "已掌握 未掌握 归档 筛选 排序 清空 返回 上页 下页" font _fc_fontB size 30 color "#f0e6c8"
            text "Aa 线索 Latin 中文" font _fc_fontB size 30 color "#ffffff"

screen _fontcmp_group_c():
    frame:
        xfill True yfill True
        background Solid("#1a1410")
        vbox:
            spacing 14
            xalign 0.5 yalign 0.5
            text "C·生产写法+A→● 对照" font _fc_fontC size 40 color "#ffffff"
            text "线索清单 第1章 归档记录" font _fc_fontC size 34 color "#f0e6c8"
            text "地点：书房 走廊 密室 玄关 中庭 餐厅 浴室 客房 书房" font _fc_fontC size 30 color "#d4a855"
            text "第1章·第3章·第4章 第5章 第6章 第7章" font _fc_fontC size 30 color "#ffffff"
            text "已掌握 未掌握 归档 筛选 排序 清空 返回 上页 下页" font _fc_fontC size 30 color "#f0e6c8"
            text "Aa 线索 Latin 中文" font _fc_fontC size 30 color "#ffffff"


# ---- D 组：完全复现手帐写法——⛔ 不写 font 属性，走默认字体链（style default → gui.text_font）。
# 手帐 D/E 视图那行 text size 15 没写 font，走的就是默认链；A/B/C 都写了显式 font，
# 从未测过默认链。若仅 D 组豆腐块 ⇒ 默认链（gui.text_font）才是豆腐块载体。
screen _fontcmp_group_d():
    frame:
        xfill True yfill True
        background Solid("#1a1410")
        vbox:
            spacing 14
            xalign 0.5 yalign 0.5
            ## 与手帐 notebook_evidence_view_d.rpy L36 完全同款：无 font、size 15
            text "·　已记下的线索" size 15 color "#8f7a55"
            text "·　按地点归拢" size 15 color "#8f7a55"
            ## 中等字号同样不写 font（手帐 size 16/33 同走默认链）
            text "线索清单 第1章 归档记录" size 33 color "#f0e6c8"
            text "地点：书房 走廊 密室 玄关 中庭 餐厅 浴室 客房 书房" size 33 color "#d4a855"
            text "已掌握 未掌握 归档 筛选 排序 清空 返回 上页 下页" size 33 color "#ffffff"
            text "Aa 线索 Latin 中文" size 33 color "#f0e6c8"


# ---- E 组：修复对照——style.default.font 已在 STEP4 里被强制设为 gui.text_font，
# 若 E 组豆腐块消失 ⇒ 证明修复方向正确（默认链须指向 FontGroup）。
# E 组屏写法与 D 组完全一致（无 font 属性，走修复后的默认链）。
screen _fontcmp_group_e():
    frame:
        xfill True yfill True
        background Solid("#1a1410")
        vbox:
            spacing 14
            xalign 0.5 yalign 0.5
            text "·　已记下的线索" size 15 color "#8f7a55"
            text "·　按地点归拢" size 15 color "#8f7a55"
            text "线索清单 第1章 归档记录" size 33 color "#f0e6c8"
            text "地点：书房 走廊 密室 玄关 中庭 餐厅 浴室 客房 书房" size 33 color "#d4a855"
            text "已掌握 未掌握 归档 筛选 排序 清空 返回 上页 下页" size 33 color "#ffffff"
            text "Aa 线索 Latin 中文" size 33 color "#f0e6c8"
