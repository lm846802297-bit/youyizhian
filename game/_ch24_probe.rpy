# ============================================================================
# _ch24_probe.rpy —— 《鸦》DLC 野户村篇 · ch24 雨天气态真机探针（函数级·零 pause）
# ----------------------------------------------------------------------------
# 用途：真机验证 ch24 雨接线三条链路（2026-11-09 探索氛围差分方案 §1.4）。
#   ① 显式接线：play_bg("nohu_ch24_senbon_rain") → ambience_rain.mp3（章段内硬接线）
#   ② 状态驱动：nohu_rain 经 nohu_play_ambience()→nohu_ambience_for(rain=True)→"rain"
#   ③ 章末复位：nohu_set_rain(False) → nohu_play_ambience() 切离雨声
#
# 架构（2026-11-09 复盘重做）：⛔ 零 pause、不跳进 ch24 章段 label。
#   首版曾插检查点到 ch24.rpy 再 jump 进章段——但章段含 ~150 行 pause/scene/say，
#   无头跑会等玩家点击而卡死；且 Ren'Py pause 的 skip 短路语义未查清。
#   故改为**函数级采样**：门控内直接调 ch24.rpy:215 同一个 play_bg(...) 与
#   nohu_set_rain()/nohu_play_ambience()，用引擎状态作答（get_playing／状态位）。
#   与项目已验证的 _nohu_audio_probe 同款范式：秒级、自退、绝不卡死。
#   ⚠️ 局限（如实声明）：本探针证明「接线与状态切换在真实引擎里正确」，
#      不等于「真实演出到 D 段那一拍雨声主观听感成立」——后者须人工听感确认。
#
# 入口：环境变量 YYZA_CH24_PROBE=1（挂 _voice_probe.rpy label splashscreen 分发，
#   判据 35mx：探针只许挂全项目唯一 boot 期入口，⛔ 不自建 label splashscreen）。
# 产物：_ch24_probe.txt（项目根，逐行 PASS/FAIL/INFO ＋ RESULT= 行）
# 产品文件：⛔ 零改动（不碰 ch24.rpy／ending_main.rpy）。
# 编码护栏：stdout/stderr 强制 UTF-8，且必须在任何非 GBK 输出之前；sys 导入不可省。
# ============================================================================

init python:
    # ---- 编码护栏：须在 sys 导入之后设置；缺 import 会被 try/except 吞成假护栏 ----
    import sys as _ch24p_sys
    try:
        _ch24p_sys.stdout.reconfigure(encoding="utf-8")
        _ch24p_sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


init python:
    def _ch24_probe_run():
        """函数级采样：验证 ch24 雨接线三链路。返回 fail 计数。"""
        import io as _io
        import os as _os
        rows = []
        fail_detail = []

        def w(s):
            rows.append(s)

        n_pass = n_fail = 0

        def rec(ok, ok_msg, fail_msg):
            nonlocal n_pass, n_fail
            if ok:
                n_pass += 1
                w("  PASS %s" % ok_msg)
            else:
                n_fail += 1
                fail_detail.append(fail_msg)
                w("  FAIL %s" % fail_msg)

        w("== ch24 雨天气态真机探针（函数级）==")
        w("  INFO 起点 nohu_rain=%s  nohu_time=%s"
          % (getattr(store, "nohu_rain", "?"), getattr(store, "nohu_time", "?")))

        # ---- 链路①：显式接线（ch24.rpy:215 同一个 play_bg 调用）----
        w("\n-- 链路① 显式接线：play_bg(\"nohu_ch24_senbon_rain\") --")
        _amb_key = AMBIENCE_CALLS.get("nohu_ch24_senbon_rain")
        w("  INFO AMBIENCE_CALLS[nohu_ch24_senbon_rain] = %r" % _amb_key)
        _amb_fn = AMBIENCE.get(_amb_key) if _amb_key else None
        _amb_path = ("audio/sfx/" + _amb_fn) if _amb_fn else None
        rec(bool(_amb_path and renpy.loadable(_amb_path)),
            "显式接线目标文件可加载 = %s" % _amb_path,
            "显式接线目标文件不可加载（key=%r fn=%r）" % (_amb_key, _amb_fn))
        try:
            # 复位内部跟踪，避免「同名不重复播」短路造成误判
            try:
                _ambience_current["name"] = None
            except Exception:
                pass
            stop_ambience(fade=0.0)
            play_bg("nohu_ch24_senbon_rain")
            _now = renpy.music.get_playing(channel="ambience")
            rec(bool(_now and _amb_fn and _now.endswith(_amb_fn)),
                "显式接线 ambience = %s" % _now,
                "显式接线 期望 %s，实际 %s" % (_amb_fn, _now))
        except Exception as _e:
            rec(False, "", "显式接线 play_bg 抛 %s: %s" % (type(_e).__name__, _e))

        # ---- 链路②：状态驱动（nohu_rain=True → rain）----
        w("\n-- 链路② 状态驱动：nohu_rain=True --")
        try:
            nohu_set_rain(True)
            w("  INFO 已置 nohu_rain = %s" % getattr(store, "nohu_rain", "?"))
            try:
                _ambience_current["name"] = None
            except Exception:
                pass
            stop_ambience(fade=0.0)
            nohu_play_ambience()
            _now2 = renpy.music.get_playing(channel="ambience")
            _want2 = AMBIENCE.get("rain")
            rec(bool(_now2 and _want2 and _now2.endswith(_want2)),
                "状态驱动(rain=True) nohu_play_ambience → %s" % _now2,
                "状态驱动(rain=True) 期望 %s，实际 %s" % (_want2, _now2))
        except Exception as _e:
            rec(False, "", "状态驱动(rain=True) 抛 %s: %s" % (type(_e).__name__, _e))

        # ---- 链路③：章末复位（nohu_rain=False → 切离雨声）----
        w("\n-- 链路③ 章末复位：nohu_rain=False --")
        try:
            nohu_set_rain(False)
            w("  INFO 已复位 nohu_rain = %s" % getattr(store, "nohu_rain", "?"))
            try:
                _ambience_current["name"] = None
            except Exception:
                pass
            stop_ambience(fade=0.0)
            nohu_play_ambience()
            _now3 = renpy.music.get_playing(channel="ambience")
            if _now3 and _now3.endswith("ambience_rain"):
                rec(False, "复位后仍播雨声 %s（应已切离 rain）" % _now3,
                    "复位后仍播雨声 %s（应已切离 rain）" % _now3)
            elif _now3:
                rec(True, "复位后切离雨声 → %s" % _now3,
                    "复位后切离雨声（ok分支，fail_msg 不适用）")
            else:
                # 视 nohu_cur_place/time 而定，可能落到 wind/stream/None（非缺陷）
                w("  INFO 复位后 ambience 通道无在播（视 cur_place/time 而定，非缺陷）")
        except Exception as _e:
            rec(False, "", "链路③ 复位 抛 %s: %s" % (type(_e).__name__, _e))

        # ---- 总结 ----
        w("\n== 总结 ==")
        w("  PASS %d ｜ FAIL %d" % (n_pass, n_fail))
        if fail_detail:
            w("  失败明细：")
            for _d in fail_detail:
                w("    - " + _d)
        w("")
        w("RESULT=%s" % ("PASS" if n_fail == 0 else "FAIL"))

        _out = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\_ch24_probe.txt"
        with _io.open(_out, "w", encoding="utf-8") as f:
            f.write("\n".join(rows))
        return n_fail


# ============================================================================
# 入口：由 _voice_probe.rpy label splashscreen 分发（YYZA_CH24_PROBE=1）跳入。
#   ⛔ 全程零 pause／零 say／零模态屏 ⇒ 无头跑秒级自退，绝不卡死。
# ============================================================================
label _ch24_probe_gate:
    python:
        _fails = _ch24_probe_run()
    $ renpy.quit()
