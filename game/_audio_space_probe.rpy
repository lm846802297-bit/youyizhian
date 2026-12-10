# -*- coding: utf-8 -*-
# ============================================================================
# _audio_space_probe.rpy —— 空间听感层契约探针（2026-10-25）
# ----------------------------------------------------------------------------
# 门控：set YYZA_AUDIOPROBE=1
# 输出：tools/_audio_space_probe.txt
#
# 由来：Ren'Py 8.5.3 内置实时音频滤波器 renpy.audio.filter（Cython，16 类），
#   调用口 renpy.music.set_audio_filter(channel, filter, replace, duration)
#   （renpy/audio/music.py:659）。项目此前误以为「8 无实时低通」，
#   systems/audio_space.rpy v1.0 起用它做空间听感分区。
#
# 本探针要证的事（任一失败即 FAIL）：
#   1. 每一类空间滤镜**都能构建并施加**（不抛异常）——滤镜类名/参数写错会在这里露；
#   2. 施加后状态可读回（audio_space_now）；
#   3. 未知空间名安全返回 False（防御分支有效，不炸不生效）；
#   4. 层抽离时**额外叠 Lowpass**（_build_space 返回列表而非单对象）；
#   5. 环境音真的还在播（滤镜没把通道弄哑）——引擎事实：加滤镜不应中断播放；
#   6. play_ambience 自动挂空间（室外雨 → outdoor）；
#   7. stop_ambience 复位为 clear（不把混响尾巴留给下一场）。
# ============================================================================

init python:
    # 门控：无 env 时恒 False ⇒ splashscreen 不跳、零副作用
    _audio_space_probe_armed = os.environ.get("YYZA_AUDIOPROBE") == "1"

    # 35lm（探针产物必须自带体量截断）：① 开跑先清空；② 写入前卡 64KB 上限
    _AUDIOS_LOG = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_audio_space_probe.txt"
    if _audio_space_probe_armed:
        try:
            if os.path.isfile(_AUDIOS_LOG):
                os.remove(_AUDIOS_LOG)
        except Exception:
            pass

    def _audios_write(text):
        try:
            if os.path.isfile(_AUDIOS_LOG) and os.path.getsize(_AUDIOS_LOG) > 65536:
                return
            _f = open(_AUDIOS_LOG, "a", encoding="utf-8")
            _f.write(text + "\n")
            _f.close()
        except Exception:
            pass


label _audio_space_entry:
    python:
        _ok = [True]

        def _chk(cond, msg):
            _audios_write(("PASS " if cond else "FAIL ") + msg)
            if not cond:
                _ok[0] = False

        _audios_write("=== 空间听感层契约探针 ===")
        _audios_write("renpy.audio.filter 模块存在: %r" % (hasattr(renpy.audio, "filter"),))

        # ---- 1/2. 逐类空间滤镜：能构建、能施加、能读回 ----
        _kinds = sorted(store.SPACE_BUILDERS.keys())
        _audios_write("已登记空间 %d 类: %s" % (len(_kinds), ", ".join(_kinds)))
        for _k in _kinds:
            try:
                _r = store.set_space(_k, fade=0.05)
                _chk(bool(_r) and store.audio_space_now("ambience") == _k,
                     "空间 %-9s 构建+施加+读回" % (_k,))
            except Exception as _e:
                _audios_write("FAIL 空间 %s 抛 %s: %s" % (_k, type(_e).__name__, _e))
                _ok[0] = False

        # ---- 3. 未知空间名：安全返回 False，且不改变现有状态 ----
        _before = store.audio_space_now("ambience")
        try:
            _bad = store.set_space("__no_such_space__", fade=0.05)
            _chk(_bad is False and store.audio_space_now("ambience") == _before,
                 "未知空间名返回 False 且状态不变（防御分支）")
        except Exception as _e:
            _audios_write("FAIL 未知空间名抛 %s: %s" % (type(_e).__name__, _e))
            _ok[0] = False

        # ---- 4. 层抽离：额外叠 Lowpass（_build_space 出列表） ----
        _lp = store._layer_lowpass_for(0.28)
        _chk(_lp == 1400, "层 5（系数 0.28）额外低通截止 = %r（期望 1400）" % (_lp,))
        _chk(store._layer_lowpass_for(1.0) is None, "层 1（系数 1.00）不叠低通")
        _built = store._build_space("outdoor", 1400)
        _chk(isinstance(_built, list) and len(_built) == 2,
             "层抽离构建结果为 2 段串联（空间 + 低通），实际 %r" % (type(_built).__name__,))

        # ---- 5/6. 真播放：环境音在播 + 自动挂空间 ----
        _amb = "rain" if renpy.loadable("audio/sfx/" + store.AMBIENCE.get("rain", "")) else None
        if _amb is None:
            for _cand in sorted(store.AMBIENCE.keys()):
                if renpy.loadable("audio/sfx/" + store.AMBIENCE[_cand]):
                    _amb = _cand
                    break
        if _amb:
            store.play_ambience(_amb)
            _chk(renpy.music.get_playing("ambience") is not None,
                 "环境音 %r 播放中（滤镜未把通道弄哑）" % (_amb,))
            _chk(store.audio_space_now("ambience") == store.SPACE_BY_AMBIENCE.get(_amb, "clear"),
                 "play_ambience(%r) 自动挂空间 = %r" % (_amb, store.audio_space_now("ambience")))
        else:
            _audios_write("SKIP 无可用环境音文件，跳过播放臂")

        # ---- 6b. 自动映射表完整性：每个 AMBIENCE 槽指向的空间名必须已登记 ----
        _bad = []
        for _k, _sp in sorted(store.SPACE_BY_AMBIENCE.items()):
            if _sp not in store.SPACE_BUILDERS:
                _bad.append((_k, _sp))
            if _k not in store.AMBIENCE:
                _bad.append((_k, "<AMBIENCE 表里没有这个槽>"))
        _chk(not _bad, "自动映射表自洽（%d 条），异常=%r" % (len(store.SPACE_BY_AMBIENCE), _bad))
        _audios_write("自动映射: " + ", ".join("%s→%s" % (_k, _v)
                      for _k, _v in sorted(store.SPACE_BY_AMBIENCE.items())))

        # ---- 7. stop_ambience 复位 ----
        try:
            store.stop_ambience(0.2)
            _chk(store.audio_space_now("ambience") == "clear",
                 "stop_ambience 复位空间为 clear")
        except Exception as _e:
            _audios_write("FAIL stop_ambience 抛 %s: %s" % (type(_e).__name__, _e))
            _ok[0] = False

        # ---- 顺带：refresh 按当前环境音重算 ----
        try:
            store._ambience_current = {"name": "water_well"}
            store.refresh_ambience_filter(fade=0.05)
            _chk(store.audio_space_now("ambience") == "well",
                 "refresh_ambience_filter 按 water_well 重算为 well")
        except Exception as _e:
            _audios_write("FAIL refresh 抛 %s: %s" % (type(_e).__name__, _e))
            _ok[0] = False

        _audios_write("AUDIO_SPACE_PROBE " + ("PASS" if _ok[0] else "FAIL"))
        _audios_write("=== 结束 ===")
    $ quit(0 if _ok[0] else 1)
