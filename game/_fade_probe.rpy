# ============================================================================
# 探针：fadeout=0.2 生效验证（2026-10-26 · 主人选 D 之后的收尾）
# ----------------------------------------------------------------------------
# 要验三件事：
#   ① 加了 fadeout 后，换曲仍能正常切过去（不会卡住/静音）
#   ② 同曲 passage 仍**不重启**（get_playing 与原判定一致，且不触发切曲）
#   ③ 快速连切 20 次无异常（淡出期间的 play 不会冲突）
#
# 入口：--warp 到本文件 label
# ============================================================================

init python:
    def _fade_probe():
        import io as _io
        rows = []
        def w(s):
            rows.append(s)

        A = "audio/bgm/bgm_nohu_ruin.ogg"
        B = "audio/bgm/bgm_nohu_dread.ogg"

        w("== ① 换曲能正常切过去 ==")
        renpy.music.stop(channel="music", fadeout=0)
        play_bg("nohu_ch03_ruin_lab")          # → ruin
        renpy.pause(1.0, hard=True)
        p1 = renpy.music.get_playing(channel="music")
        d1 = renpy.music.get_duration(channel="music")
        w("  起点: %s duration=%s" % (p1, d1))

        play_bg("nohu_ch03_knife")             # → dread（换曲）
        renpy.pause(1.0, hard=True)
        p2 = renpy.music.get_playing(channel="music")
        d2 = renpy.music.get_duration(channel="music")
        ok1 = bool(p2 and p2.endswith("dread.ogg"))
        w("  换曲后: %s duration=%s ⇒ %s" % (p2, d2, "PASS" if ok1 else "FAIL"))

        w("\n== ② 同曲 passage 仍不重启 ==")
        # 切回 ruin，然后连续调多个都映射到 ruin 的 passage
        play_bg("nohu_ch03_ruin_lab")
        renpy.pause(0.8, hard=True)
        base = renpy.music.get_playing(channel="music")
        same_keys = ["nohu_ch03_ruin", "nohu_ch03_ruin_lab_2", "nohu_ch03_ruin_lab_3",
                     "nohu_ch03_ruin_lab_4", "nohu_ch03_ruin_kitchen"]
        changed = 0
        for k in same_keys * 2:
            play_bg(k)
            renpy.pause(0.05, hard=True)
            cur = renpy.music.get_playing(channel="music")
            if cur != base:
                changed += 1
                w("  🔴 %s 导致曲目变化: %s" % (k, cur))
        w("  同曲 passage 连调 %d 次：曲目变化 %d 次 ⇒ %s"
          % (len(same_keys) * 2, changed, "PASS（未重启）" if changed == 0 else "FAIL"))

        w("\n== ③ 快速连切 20 次（淡出期间再 play）==")
        seq = [A, B, "audio/bgm/bgm_nohu_village_calm.ogg",
               "audio/bgm/bgm_nohu_well.ogg", "audio/bgm/bgm_nohu_unease.ogg"]
        errs = 0
        for i in range(20):
            try:
                renpy.music.play(seq[i % len(seq)], channel="music", loop=True,
                                 fadein=0.3, fadeout=0.2)
            except Exception as e:
                errs += 1
                w("  #%d 异常: %s" % (i + 1, str(e)[:70]))
        renpy.pause(1.0, hard=True)
        cur = renpy.music.get_playing(channel="music")
        is_playing = renpy.music.is_playing(channel="music")
        w("  20 次后: playing=%s is_playing=%s 异常=%d ⇒ %s"
          % (cur, is_playing, errs,
             "PASS" if (cur and is_playing and errs == 0) else "FAIL"))

        w("\n== ④ 换到静默段（None）仍正常停 ==")
        play_bg("nohu_ch23_strangle")
        # ⚠️ MUSIC=None 时 play_bg 走 renpy.music.stop(fadeout=1.5)
        #    ⇒ 必须等 >1.5s 才停干净（首版等 0.6s 误判为 FAIL）
        renpy.pause(2.2, hard=True)
        m = renpy.music.get_playing(channel="music")
        w("  ch23 掐杀段 BGM=%s ⇒ %s" % (m, "PASS（仍静默）" if m is None else "FAIL"))

        fails = sum(1 for r in rows if "FAIL" in r and "PASS" not in r.split("FAIL")[0][-6:])
        fails = sum(1 for r in rows if "⇒ FAIL" in r or "🔴" in r)
        w("\n== 总结 ==")
        w("  FAIL 计数 = %d" % fails)
        w("RESULT=%s" % ("PASS" if fails == 0 else "FAIL"))

        out = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\_fade_probe.txt"
        with _io.open(out, "w", encoding="utf-8") as f:
            f.write("\n".join(rows))


label _fade_probe_entry:
    python:
        _fade_probe()
    $ renpy.quit()