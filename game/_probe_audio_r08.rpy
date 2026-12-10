# ============================================================================
# _probe_audio_r08.rpy —— #6 听觉推理 R08 真机探针（2026-11-03）
# 目的：证明 audio_reasoning_screen 在真机可显示、_audio_begin_mark 命中 cue、
#   mark_cue→check() 接线真跑通（正确/错误两路），补工程到真机层的证据链。
# 门控：_audio_r08_probe_armed（_voice_probe.rpy splashscreen 注入，同款无副作用）。
#   flag=tools/_probe_audio_r08.flag ｜ env=YYZA_AUDIO_R08_PROBE
# 验证五判据（全 PASS 才算真机接线闭环）：
#   A. 屏显示：start_audio_reasoning 后 renpy.showing("audio_reasoning_screen")
#   B. 标记命中：时钟置 c1 段窗(10) → _audio_begin_mark → marking=True, mark_cue_id=="c1"
#   C. 正确标记：sel_room=="corridor"+sel_time==10 → _audio_confirm_mark → check True
#   D. 错误标记：c2 段窗(26) 选错房间 → check False（不投手帐，纯演出）
#   E. 标记完复位：marking 回 False、无残留
# ============================================================================
init offset = 0

init python:
    import os as _os_ar08
    _AR08_ROOT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）"
    _AR08_TOOLS = _os_ar08.path.join(_AR08_ROOT, "tools")
    _AR08_FLAG = _os_ar08.path.join(_AR08_TOOLS, "_probe_audio_r08.flag")
    _probe_audio_r08_flag_hit = _os_ar08.path.exists(_AR08_FLAG)
    _probe_audio_r08_env_hit = bool(_os_ar08.environ.get("YYZA_AUDIO_R08_PROBE"))
    _probe_audio_r08_armed = _probe_audio_r08_flag_hit or _probe_audio_r08_env_hit

    def _ar08_entered():
        try:
            with open(_os_ar08.path.join(_AR08_TOOLS, "_probe_audio_r08_entered.txt"), "w", encoding="utf-8") as _ef:
                _ef.write("entered armed=%s\n" % _probe_audio_r08_armed)
        except Exception:
            pass

    def __audio_r08_probe_body():
        import os as _os
        _log_path = _os.path.join(_AR08_TOOLS, "_probe_audio_r08_result.txt")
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

        _fails = []
        _plog("=== #6 R08 听觉推理真机探针 ===")

        try:
            # ── A. 屏显示 ──
            # 🔴 不用 renpy.pause（warp 后 headless 等渲染帧会阻塞超时）；show_screen 同步入屏表
            start_audio_reasoning("night_of_murder")
            _shown = renpy.showing("audio_reasoning_screen")
            _plog("A[{}] 屏显示 showing={} scene={}".format(
                "PASS" if _shown else "FAIL", _shown,
                getattr(current_audio_scene, "scene_id", None)))
            if not _shown:
                _fails.append("A 屏未显示")

            _s = current_audio_scene
            if _s is None:
                _plog("ABORT current_audio_scene 为 None，无法继续")
                _fails.append("ABORT scene None")
            else:
                # ── B. 标记命中 c1（时钟置 c1 段窗 10）──
                _s.is_playing = True
                _s.current_time = 10
                _audio_advance_clock()  # 接管 current_cue=c1
                _audio_begin_mark()
                _ok_b = (_s.marking is True and _s.mark_cue_id == "c1")
                _plog("B[{}] 标记命中 marking={} cue_id={} (期望 marking=True,cue_id=c1)".format(
                    "PASS" if _ok_b else "FAIL", _s.marking, _s.mark_cue_id))
                if not _ok_b:
                    _fails.append("B 标记未命中 c1")

                # ── C. 正确标记 c1=corridor@10 ──
                _audio_pick_room("corridor")
                _audio_pick_time(10)
                _audio_confirm_mark()
                _c = _s.cues[0]
                _ok_c = (_c.user_room == "corridor" and _c.user_time == 10 and _c.check() is True)
                _plog("C[{}] 正确标记 check={} user_room={} user_time={}".format(
                    "PASS" if _ok_c else "FAIL", _c.check(), _c.user_room, _c.user_time))
                if not _ok_c:
                    _fails.append("C 正确标记未通过")

                # ── D. 错误标记 c2=study@26 → 选错房间 hall ──
                _s.marking = False
                _s.mark_cue_id = None
                _s.current_time = 26
                _audio_advance_clock()  # 接管 current_cue=c2
                _audio_begin_mark()
                _audio_pick_room("hall")   # 错房间
                _audio_pick_time(25)       # 对时间
                _audio_confirm_mark()
                _c2 = _s.cues[1]
                _ok_d = (_c2.user_room == "hall" and _c2.check() is False)
                _plog("D[{}] 错误标记 check={} user_room={} (期望 False·纯演出不投手帐)".format(
                    "PASS" if _ok_d else "FAIL", _c2.check(), _c2.user_room))
                if not _ok_d:
                    _fails.append("D 错误标记未判 False")

                # ── E. 标记完复位（marking=False 无残留）──
                _ok_e = (_s.marking is False and _s.mark_cue_id is None)
                _plog("E[{}] 复位 marking={} mark_cue_id={}".format(
                    "PASS" if _ok_e else "FAIL", _s.marking, _s.mark_cue_id))
                if not _ok_e:
                    _fails.append("E 未复位")

                # ── 收尾：安全回收（hide_audio_reasoning 不用 Return）──
                hide_audio_reasoning()
                _after = renpy.showing("audio_reasoning_screen")
                _plog("F[{}] 安全回收 showing_after_hide={}".format(
                    "PASS" if not _after else "FAIL", _after))
                if _after:
                    _fails.append("F 回收未关屏")
        except Exception as _ex:
            import traceback as _tb
            _plog("EXC {}".format(_ex))
            _plog(_tb.format_exc())
            _fails.append("EXC " + str(_ex))

        _verdict = "ALL PASS" if not _fails else "FAILS: " + " / ".join(_fails)
        _plog("=== 判定: {} ===".format(_verdict))

# 兼容保留顶层 label 入口（门控主路径为直接调用函数；此 label 供手工驱动）
label _probe_audio_r08_label:
    python:
        _ar08_entered()
        __audio_r08_probe_body()
    $ renpy.quit()

