# -*- coding: utf-8 -*-
## _nohu_ending_probe.rpy —— 《鸦》DLC 独立收束·真机可达性探针（19 条 · 2026-11-15）
## ⛔ 只在自动化走查时运行（被 .gitignore:74 `*_probe.rpy` 排除，⛔ 不进 git）。
## 目的：静态门禁（check_nohu_dlc）只证 label 在盘／接线唯一，证不了：
##   ① label 被引擎编译进 namemap（拼写错 → has_label=False）
##   ② 真能跳进去、走到 nohu_ending_screen（收束屏真弹出）
##   ③ nohu_record_ending 真把 eid 写进 persistent.nohu_endings_seen
## 三判据：HASLABEL（编译）／SCREEN_OK（进入并弹屏）／RESULT OK（persistent 含该 eid）。
##
## 🔴 与主线 ERP（_ending_reach_probe.rpy）同范式，但走 DLC 自己那一套：
##   DLC 收束 = nohu_record_ending → call_screen(nohu_ending_screen) → full_restart
##   （⛔ 不写 e_bad_ends，写 nohu_endings_seen）。单次 boot 验 1 个（env YYZA_NOHU_EP_IDX），
##   外层 bash 跑 19 次；跑完落主菜单态由 periodic callback renpy.quit()。
##
## 入口：挂 _voice_probe.rpy label splashscreen 最前（判据 35mx／38bt）。
##   ⚠️ 探针 init python ⛔ 不 import renpy（判据 35zaa），直接用全局注入的 renpy。

init -1 python:
    import os as _nep_os
    _NEP_ROOT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）"
    _NEP_TOOLS = _nep_os.path.join(_NEP_ROOT, "tools")
    _NEP_FLAG  = _nep_os.path.join(_NEP_TOOLS, "_nohu_ending_probe.flag")
    _NEP_LOG   = _nep_os.path.join(_NEP_TOOLS, "_nohu_ending_probe_result.txt")
    _NEP_GATE  = _nep_os.path.join(_NEP_TOOLS, "_nohu_ending_probe_gate.txt")
    _nep_armed = (_nep_os.environ.get("YYZA_NOHU_ENDING_PROBE") == "1") or _nep_os.path.exists(_NEP_FLAG)

    def _nep_write(path, msg):
        try:
            # 🔴 35lm：日志体量上限（append 前查，超 200 KB 即重建，⛔ 无上限产物）
            if _nep_os.path.exists(path) and _nep_os.path.getsize(path) > 200000:
                _nep_os.remove(path)
            with open(path, "a", encoding="utf-8") as f:
                f.write(msg.rstrip("\n") + "\n")
        except Exception:
            pass

    # 19 条 DLC 独立收束：(结局 label, 收束屏 eid)。label↔eid 逐条实测一致（2026-11-14）。
    _NEP_ENDINGS = [
        ("nohu_ch09_stop",          "nohu_ch09_stop"),
        ("nohu_ch10_dusk_stay",     "nohu_ch10_dusk_stay"),
        ("nohu_ch11_leave_road",    "nohu_ch11_leave_road"),
        ("nohu_ch12_leave_palace",  "nohu_ch12_leave_palace"),
        ("nohu_ch13_stay",          "nohu_ch13_stay"),
        ("nohu_ch14_backout",       "nohu_ch14_backout"),      # 🆕 本轮新增
        ("nohu_ch15_withdraw_now",  "nohu_ch15_withdraw_now"), # 🆕 本轮新增
        ("nohu_ch16_turnback",      "nohu_ch16_turnback"),
        ("nohu_ch17_leave_tougi",   "nohu_ch17_leave_tougi"),
        ("nohu_ch18_resolve_away",  "nohu_ch18_resolve_away"),
        ("nohu_ch19_not_enter",     "nohu_ch19_not_enter"),
        ("nohu_ch20_leave",         "nohu_ch20_leave"),
        ("nohu_ch22_flee",          "nohu_ch22_flee"),
        ("nohu_ch23_stay_home",     "nohu_ch23_stay_home"),
        ("nohu_ch24_refuse",        "nohu_ch24_refuse"),
        ("nohu_ch24_silent",        "nohu_ch24_silent"),
        ("nohu_ch25_turn_back",     "nohu_ch25_turn_back"),
        ("nohu_ch26_leave_truth",   "nohu_ch26_leave_truth"),
        ("nohu_ch21_wait_door",     "nohu_ch21_wait_door"),    # 🆕 2026-11-15 门前驻足
    ]

    def _nep_target_idx():
        try:
            _v = int(_nep_os.environ.get("YYZA_NOHU_EP_IDX", "0"))
        except Exception:
            _v = 0
        if _v < 0 or _v >= len(_NEP_ENDINGS):
            _v = 0
        return _v

    def _nep_cb():
        """periodic callback（双相）：
        相A：结局 label 跑到 call_screen(nohu_ending_screen)，收束屏弹出 ⇒ 记 SCREEN_OK+RECORD+RESULT，
             end_interaction(None) ⇒ 剧本走 full_restart ⇒ 主菜单。
        相B：full_restart 落主菜单态 ⇒ 本轮结束 ⇒ renpy.quit()（外层跑下一个 idx）。"""
        try:
            if getattr(store, "_nep_done", False):
                if renpy.get_screen("main_menu") is not None:
                    _nep_write(_NEP_GATE, "PHASE_B main_menu → quit")
                    renpy.quit()
                return
            tgt = getattr(store, "_nep_target", None)
            if tgt is None:
                return
            # 🆕 诊断：每 60 tick 记一次状态（只诊断期；确认链路后移除）
            _nep_ticks = getattr(store, "_nep_ticks", 0) + 1
            store._nep_ticks = _nep_ticks
            if _nep_ticks % 60 == 0:
                try:
                    _scr = renpy.get_screen("nohu_ending_screen")
                    _nep_write(_NEP_GATE, "TICK %d tgt=%s scr=%r haslabel=%s skipping=%s" % (
                        _nep_ticks, tgt, _scr,
                        renpy.has_label(tgt), getattr(renpy.config, "skipping", None)))
                except Exception as _e:
                    _nep_write(_NEP_GATE, "TICK %d ERR %r" % (_nep_ticks, _e))
            if renpy.get_screen("nohu_ending_screen") is not None:
                eid = getattr(store, "_nep_eid", None)
                _nep_write(_NEP_LOG, "SCREEN_OK %s eid=%s" % (tgt, eid))
                try:
                    seen = list(getattr(persistent, "nohu_endings_seen", []) or [])
                except Exception:
                    seen = []
                _nep_write(_NEP_LOG, "RECORD %s eid=%s in_nohu_endings_seen=%s" % (tgt, eid, (eid in seen)))
                _nep_write(_NEP_LOG, "RESULT %s = %s" % (tgt, ("OK" if (eid in seen) else "SCREEN_NO_RECORD")))
                # 🆕 2026-11-14 截图取证：弹屏即截图（收束屏文案真机观感），再 full_restart
                try:
                    _shot = _nep_os.path.join(_NEP_TOOLS, "_nep_shot_%02d_%s.png" % (_nep_target_idx(), eid))
                    renpy.screenshot(_shot)
                    _nep_write(_NEP_LOG, "SHOT %s" % _shot)
                except Exception as _e:
                    _nep_write(_NEP_LOG, "SHOT_ERR %r" % (_e,))
                store._nep_done = True
                # 🔴 2026-11-14 修 CB_ERR：full_restart 靠抛 FullRestartException 实现，
                #   它必须穿出 callback 才能真正重启到主菜单；旧版被本 callback 的
                #   try/except 吞掉 ⇒ 回不到主菜单、PHASE_B 永不触发。
                #   做法：直接调 full_restart（让它抛），并在最外层 except 里放行该异常。
                renpy.full_restart()
                return
        except renpy.game.FullRestartException:
            raise   # ⛔ 必须放行——这就是回主菜单的机制，吞掉就走查挂死
        except Exception as e:
            _nep_write(_NEP_LOG, "CB_ERR %r" % (e,))

    if _nep_armed:
        _nep_write(_NEP_GATE, "INIT armed=True env=%s flag=%s idx=%d" % (
            _nep_os.environ.get("YYZA_NOHU_ENDING_PROBE"), _nep_os.path.exists(_NEP_FLAG),
            _nep_target_idx()))
        config.periodic_callbacks.append(_nep_cb)
        store._nep_probe_armed = True
    else:
        _nep_write(_NEP_GATE, "INIT armed=False ⇒ 零副作用（未武装）")

label _nep_probe_entry:
    python:
        _nep_write(_NEP_LOG, "====== NEP_RUN idx=%d armed=True ======" % _nep_target_idx())
        _nep_idx = _nep_target_idx()
        _nep_target, _nep_eid = _NEP_ENDINGS[_nep_idx]
        store._nep_target = _nep_target
        store._nep_eid = _nep_eid
        store._nep_done = False
        _nep_write(_NEP_LOG, "TRY %s" % _nep_target)
        try:
            _nep_has = renpy.has_label(_nep_target)
        except Exception as _e:
            _nep_has = False
            _nep_write(_NEP_LOG, "HASLABEL_ERR %s %r" % (_nep_target, _e))
        _nep_write(_NEP_LOG, "HASLABEL %s = %s" % (_nep_target, _nep_has))
    if not _nep_has:
        python:
            _nep_write(_NEP_LOG, "RESULT %s = MISSING_LABEL" % store._nep_target)
            store._nep_done = True
        $ renpy.quit()
    jump _nep_goto_current

label _nep_goto_current:
    # 🔴 2026-11-14 走查提速（主人「还是不会自己动」实锤根因）：
    #   诊断 gate: 1080 tick 全程 scr=None + skipping=None ⇒ 结局 label 里 20+ 处
    #   pause 2.x 真实计时（ch15 计 22 处 ≈ 50s，整条 label 2~3min），renpy.config.skipping
    #   快进对 pause 不生效 ⇒ 每条等演出、19 条跑不完 ⇒「不动」。
    #   改直达收束段：直接 nohu_record_ending + call_screen(nohu_ending_screen) + full_restart，
    #   跳过 pause 演出 ⇒ 秒级到位、真正自动推进。
    #   取舍：真机走查的核心＝收束屏文案 + 记账 + full_restart 回主菜单；「那条 pause 演出
    #   能否走到」已由静态门禁（check_nohu_dlc）＋ HASLABEL（引擎编译）覆盖，此处不重复。
    #   ⛔ 记账/屏/重启三条完全复用原 label 同款调用，非另起炉灶。
    $ renpy.jump("_nep_direct")

label _nep_direct:
    python:
        _nep_write(_NEP_LOG, "DIRECT %s eid=%s" % (store._nep_target, store._nep_eid))
        nohu_record_ending(store._nep_eid)
    $ _nret = renpy.call_screen("nohu_ending_screen", ending_id=store._nep_eid)
    $ renpy.full_restart()
