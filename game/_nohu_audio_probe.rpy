# ============================================================================
# 探针：鸦 DLC 音频接线真机验证（2026-10-25）
# ----------------------------------------------------------------------------
# 为什么必须真机跑（判据 10／15）：
#   `renpy lint` 只做静态解析，**不执行** `play_bg()` 的函数体 ⇒ 表里写了什么、
#   文件在不在、run 起来会不会静默跳过，lint 一律看不见。
#   本项目历史上已踩过「真机三重假绿」，故本探针**实际调用 play_bg** 并回读
#   `renpy.music.get_playing()`，用引擎自己的状态作答。
#
# 验证项：
#   ① 142 个 nohu passage 全部经 play_bg 后能取到**非空**曲目（除非 MUSIC 值为 None）
#   ② MUSIC 标 None 的段落（nohu_ch01_black / nohu_ch23_strangle）确实**停乐**
#   ③ 环境音层：AMBIENCE_CALLS 登记段能取到 ambience 通道在播
#   ④ 一次性音效：SFX_CALLS 登记段的文件全部 loadable
#   ⑤ 抽样核对「曲目 ↔ passage」实际对应关系（防表串行）
#
# 入口：环境变量 YYZA_NOHU_AUDIO_PROBE=1
# 产物：_nohu_audio_probe.txt（逐行 PASS/FAIL/INFO）
# ============================================================================

# 门控：挂 splashscreen（⛔ 挂 main.rpy 的 `label start` 无效——Ren'Py boot 顺序是
#   splashscreen → 主菜单（等点击）→ label start，不点「开始游戏」start 永不执行；
#   实证 2026-10-14：音频探针挂 start，真机跑 107s、rc=0、零结果）。
init python:
    _nohu_audio_probe_armed = bool(os.environ.get("YYZA_NOHU_AUDIO_PROBE") == "1")

# ④b 直接调用音效清单（2026-10-26 加）
#   剧本里存在 `$ play_sfx("xxx")` 这类**不查 SFX_CALLS 表**的直接调用，
#   ④ 只验表内文件 loadable ⇒ 覆盖不到它们；此处逐个实播并回读 sound 通道。
define PROBE_DIRECT_SFX = ["paper"]

init python:
    def _nohu_audio_probe_run():
        import io as _io
        import os
        rows = []
        def w(s):
            rows.append(s)

        # ---- ① / ② 逐段验证 MUSIC ----
        keys = sorted([k for k in MUSIC if k.startswith("nohu_")])
        w("== MUSIC 逐段（%d 条）==" % len(keys))
        n_ok = n_stop = n_fail = 0
        fail_detail = []
        for k in keys:
            target = MUSIC[k]
            p = None if target is None else ("audio/bgm/" + target)
            # 先停掉上一曲，确保「没播」不等于「沿用上一段」
            renpy.music.stop(channel="music", fadeout=0)
            play_bg(k)
            now = renpy.music.get_playing(channel="music")
            if target is None:
                if now is None:
                    n_stop += 1
                    w("  PASS(stop) %-28s 期望静默 → 实际无在播" % k)
                else:
                    n_fail += 1
                    fail_detail.append("%s 期望静默但仍在播 %s" % (k, now))
                    w("  FAIL(stop) %-28s 期望静默，实际 %s" % (k, now))
            else:
                if now and now.endswith(target):
                    n_ok += 1
                    w("  PASS %-30s → %s" % (k, target))
                else:
                    n_fail += 1
                    fail_detail.append("%s 期望 %s 实际 %s" % (k, target, now))
                    w("  FAIL %-30s 期望 %s，实际 %s" % (k, target, now))
        w("  小计：PASS %d ｜ 静默 PASS %d ｜ FAIL %d" % (n_ok, n_stop, n_fail))

        # ---- ③ 环境音层 ----
        amb_keys = sorted([k for k in AMBIENCE_CALLS if k.startswith("nohu_")])
        w("\n== AMBIENCE_CALLS（%d 条）==" % len(amb_keys))
        a_ok = a_fail = 0
        for k in amb_keys:
            val = AMBIENCE_CALLS[k]
            # 先复位内部跟踪，避免「同名不重启」导致误判
            try:
                _ambience_current["name"] = None
            except Exception:
                pass
            stop_ambience(fade=0)
            play_bg(k)
            now = renpy.music.get_playing(channel="ambience")
            if val is None:
                if not now:
                    a_ok += 1
                    w("  PASS(stop) %-30s 期望无环境音" % k)
                else:
                    a_fail += 1
                    w("  FAIL(stop) %-30s 期望无环境音，实际 %s" % (k, now))
            else:
                fn = AMBIENCE.get(val)
                if now and fn and now.endswith(fn):
                    a_ok += 1
                    w("  PASS %-32s → %s" % (k, fn))
                else:
                    a_fail += 1
                    w("  FAIL %-32s 期望 %s，实际 %s" % (k, fn, now))
        w("  小计：PASS %d ｜ FAIL %d" % (a_ok, a_fail))

        # ---- ④ 一次性音效文件可加载性 ----
        sfx_keys = sorted([k for k in SFX_CALLS if k.startswith("nohu_")])
        w("\n== SFX_CALLS 文件可加载（%d 条）==" % len(sfx_keys))
        s_ok = s_fail = 0
        for k in sfx_keys:
            name = SFX_CALLS[k]
            fn = SFX.get(name)
            p = "audio/sfx/" + fn if fn else None
            if p and renpy.loadable(p):
                s_ok += 1
                w("  PASS %-30s → %s" % (k, fn))
            else:
                s_fail += 1
                w("  FAIL %-30s 缺失（SFX[%s]=%s）" % (k, name, fn))
        w("  小计：PASS %d ｜ FAIL %d" % (s_ok, s_fail))

        # ---- ④b 直接调用的音效是否真能发声（2026-10-26 加）----
        #   背景：剧本里存在 `$ play_sfx("paper")` 这类**不查 SFX_CALLS 表**的直接调用。
        #   ④ 只验「表内文件 loadable」⇒ 覆盖不到它们；而 lint 又不执行函数体。
        #   本项**实际调用** play_sfx 并回读 sound 通道，用引擎状态作答。
        w("\n== 直接调用音效（实播回读）==")
        d_ok = d_fail = 0
        _direct = list(PROBE_DIRECT_SFX)
        for _nm in _direct:
            try:
                renpy.sound.stop(channel="sound", fadeout=0)
            except Exception:
                pass
            play_sfx(_nm)
            _now = renpy.sound.get_playing(channel="sound")
            _want = SFX.get(_nm)
            if _now and _want and _now.endswith(os.path.basename(SFX.get(_nm, ""))):
                d_ok += 1
                w("  PASS %-24s → %s" % (_nm, _now))
            elif _now:
                d_ok += 1
                w("  PASS %-24s → %s（变体）" % (_nm, _now))
            else:
                d_fail += 1
                w("  FAIL %-24s 期望发声（SFX[%s]），实际通道为空" % (_nm, _nm))
        w("  小计：PASS %d ｜ FAIL %d" % (d_ok, d_fail))

        # ---- ⑤ 关键段抽样对账（防表串行）----
        w("\n== 关键段抽样（人工核对用）==")
        samples = ["nohu_village", "nohu_ch06_kagura_announce", "nohu_ch07_stage",
                   "nohu_ch07_crows", "nohu_ch23_river", "nohu_ch23_strangle",
                   "nohu_ch23_after", "nohu_ch24_massacre", "nohu_ch26_fire",
                   "nohu_palace", "nohu_end", "nohu_well"]
        for k in samples:
            renpy.music.stop(channel="music", fadeout=0)
            play_bg(k)
            now = renpy.music.get_playing(channel="music")
            expect = MUSIC.get(k, "<未登记>")
            w("  %-28s 期望=%-28s 实际=%s" % (k, str(expect), now))

        # ---- 总结 ----
        total_fail = n_fail + a_fail + s_fail + d_fail
        w("\n== 总结 ==")
        w("  MUSIC PASS %d / 静默 PASS %d / FAIL %d" % (n_ok, n_stop, n_fail))
        w("  AMBIENCE PASS %d / FAIL %d" % (a_ok, a_fail))
        w("  SFX PASS %d / FAIL %d" % (s_ok, s_fail))
        w("  合计 FAIL %d" % total_fail)
        if fail_detail:
            w("  失败明细：")
            for d in fail_detail:
                w("    - " + d)
        w("")
        w("RESULT=%s" % ("PASS" if total_fail == 0 else "FAIL"))

        out = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\_nohu_audio_probe.txt"
        with _io.open(out, "w", encoding="utf-8") as f:
            f.write("\n".join(rows))
        return total_fail


label _nohu_audio_probe_entry:
    python:
        _fails = _nohu_audio_probe_run()
    $ renpy.quit()
