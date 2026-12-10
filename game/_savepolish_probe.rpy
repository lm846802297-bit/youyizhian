# -*- coding: utf-8 -*-
# ============================================================================
# _savepolish_probe.rpy —— 存档／容错 5 项真机探针（2026-10-25 · task-2）
# ----------------------------------------------------------------------------
# 本地态文件：匹配 .gitignore 的 `YYZA/game/**/*_probe.rpy` ⇒ 不入 git。
# 门控：YYZA_SAVEPOLISH=1 ⇒ _savepolish_probe_armed=True ⇒ splashscreen 跳本 label。
# 输出：tools/_savepolish_probe.txt（日志）＋ tools/_savepolish_probe.stage（阶段）
#
# 为什么用「文件」当阶段载体：回滚会回滚 store 变量、读档会整段替换 store，
# 只有磁盘状态（stage 文件）能跨过「回滚」和「读档」这两件事。
#
# 覆盖：
#   item3 gui.UNKNOWN_TOKEN / TRUST_TOKEN 中文剧情内文案（读回 + 禁用词校验）
#   item2 save_polish_lock()/unlock() ⇒ 引擎字段 checkpointing_suspended
#         ＋ checkpoint(hard=True) 被降级（rollback.py:743-745）＋ 解锁后恢复
#   item1 同一 python 块内 checkpoint(data) → 真回滚 → 重放读回同一值
#   item5 save_json_callbacks 的 yyza_* 键 ＋ extra_json 的 chapter 不冲突
#   item4 label_callbacks 在读档后被调用（_save_polish_last_label == "_after_load"）
#         ＋ 锁定态存档 → 读档后锁被复位（回退锁不会永久卡死）
# ============================================================================

init python:
    import io

    _savepolish_probe_armed = os.environ.get("YYZA_SAVEPOLISH") == "1"

    _SVP_LOG = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_savepolish_probe.txt"
    _SVP_STAGE = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_savepolish_probe.stage"

    if _savepolish_probe_armed:
        for _svp_p in (_SVP_LOG, _SVP_STAGE):
            try:
                if os.path.isfile(_svp_p):
                    os.remove(_svp_p)
            except Exception:
                pass

    def _svp_write(text):
        try:
            if os.path.isfile(_SVP_LOG) and os.path.getsize(_SVP_LOG) > 65536:
                return
            with io.open(_SVP_LOG, "a", encoding="utf-8", newline="") as f:
                f.write(str(text) + "\n")
        except Exception:
            pass

    def _svp_stage_append(line):
        try:
            if not _savepolish_probe_armed:
                return
            with io.open(_SVP_STAGE, "a", encoding="utf-8", newline="") as f:
                f.write(str(line) + "\n")
        except Exception:
            pass

    def _svp_stage_lines():
        try:
            if os.path.isfile(_SVP_STAGE):
                with io.open(_SVP_STAGE, "r", encoding="utf-8", newline="") as f:
                    return [l for l in f.read().split("\n") if l]
        except Exception:
            pass
        return []

    def _svp_stage_has(token):
        """stage 里是否有以 token 开头的行。"""
        for l in _svp_stage_lines():
            if l == token or l.startswith(token + " "):
                return True
        return False

    def _svp_stage_get(token):
        """取 'TOKEN value' 的 value；没有则 ''。"""
        for l in _svp_stage_lines():
            if l.startswith(token + " "):
                return l[len(token) + 1:]
        return ""


label _savepolish_probe_label:

    ## ---------------- item3：文案 + 读回 ----------------
    python:
        if not _svp_stage_has("P3"):
            _svp_stage_append("P3")
            _svp_write("=== SAVE POLISH PROBE ===")
            _svp_write("env: ctx.rollback=%r armed=%r rollback_enabled=%r"
                       % (renpy.game.context().rollback, _savepolish_probe_armed,
                          getattr(renpy.config, "rollback_enabled", "?")))
            _u = getattr(gui, "UNKNOWN_TOKEN", "<missing>")
            _t = getattr(gui, "TRUST_TOKEN", "<missing>")
            _bad = [w for w in ("篡改", "损坏", "恶意", "Maliciously", "存档") if (w in _u or w in _t)]
            _cn = [any("\u4e00" <= c <= "\u9fff" for c in s) for s in (_u, _t)]
            _svp_write("item3 UNKNOWN_TOKEN=%r" % (_u,))
            _svp_write("item3 TRUST_TOKEN=%r" % (_t,))
            _svp_write("item3 chk cn=%r bad=%r differ=%r" % (_cn, _bad, _u != _t))

    ## ---------------- item2：回退锁（挂起检查点） ----------------
    python:
        if not _svp_stage_has("P2"):
            _svp_stage_append("P2")
            _svp_write("item2 base locked=%r can_rollback=%r"
                       % (save_polish_rollback_locked(), renpy.can_rollback()))
            save_polish_lock()
            _svp_write("item2 locked=%r engine.suspended=%r not_greedy=%r"
                       % (save_polish_rollback_locked(),
                          renpy.game.log.checkpointing_suspended,
                          getattr(renpy.game.log.current, "not_greedy", "?")))
            # 挂起期调 checkpoint(hard=True)：引擎强制降级为 soft（rollback.py:743-745）
            renpy.checkpoint(hard=True)
            _svp_write("item2 hard while locked=%r (期望 False)"
                       % (getattr(renpy.game.log.current, "hard_checkpoint", "?"),))
            save_polish_unlock()
            _svp_write("item2 unlocked locked=%r engine.suspended=%r"
                       % (save_polish_rollback_locked(),
                          renpy.game.log.checkpointing_suspended))
            # 阳性对照：解锁后同样的 checkpoint(hard=True) 必须是 hard
            renpy.checkpoint(hard=True)
            _svp_write("item2 hard after unlock=%r (期望 True)"
                       % (getattr(renpy.game.log.current, "hard_checkpoint", "?"),))

    ## ---------------- item1：回滚重放不重掷 ----------------
    ## 关键：读 roll_forward_info() 与 checkpoint(data=...) 必须**同一个 python 块**，
    ## 因为引擎按「语句节点」匹配（rollback.py:723-734 + execution.py:648）。
    ## 同一块里同时验两条路：① 裸引擎调用 ② 交付的封装 save_polish_stable()。
    python:
        _d = renpy.roll_forward_info()
        _replay = isinstance(_d, dict) and "probe_x" in _d
        # 封装路径：重放时它自己从 roll_forward_info() 里读回 probe_y
        _y = save_polish_stable("probe_y", lambda: renpy.random.randint(1000, 9999))
        if _replay:
            _got = str(_d.get("probe_x"))
            _exp = _svp_stage_get("RB_EXPECT")
            _yexp = _svp_stage_get("STABLE")
            _svp_write("item1 REPLAY roll_forward_info=%r probe_x=%r expect=%r match=%r"
                       % (_d, _got, _exp, _got == _exp))
            _svp_write("item1b save_polish_stable 重放 y=%r expect=%r match=%r"
                       % (_y, _yexp, str(_y) == _yexp))
            _svp_stage_append("RB_OK")
        elif _svp_stage_has("RB_EXPECT") and not _svp_stage_has("RB_OK"):
            _svp_write("item1 FAIL 回滚回来了但 roll_forward_info()=%r（没读到 checkpoint 的值）" % (_d,))
            _svp_stage_append("RB_MISS")
        else:
            _x = renpy.random.randint(100000, 999999)
            _svp_stage_append("RB_EXPECT %d" % _x)
            _svp_stage_append("STABLE %d" % _y)
            _svp_write("item1 ARM x=%d probe_y=%d checkpoint(data=...) → 稍后真回滚" % (_x, _y))
            renpy.checkpoint(data={"probe_x": _x, "probe_y": _y})

    ## 制造一个交互点（checkpoint 要求语句后可以交互），再发起真回滚。
    $ renpy.pause(0.05)

    python:
        if _svp_stage_has("RB_EXPECT") and not _svp_stage_has("RB_OK") and not _svp_stage_has("RB_MISS"):
            _svp_write("item1 ROLLBACK 发起 renpy.rollback(force=True, greedy=False)")
            renpy.rollback(force=True, greedy=False)
            _svp_write("item1 FAIL rollback() 返回了，没有抛 RollbackException")

    ## ---------------- item5：json 自定义键 ----------------
    python:
        if not _svp_stage_has("P5"):
            _svp_stage_append("P5")
            _ok5 = True
            try:
                renpy.save("svp-json", extra_info="探针", extra_json={"chapter": "svp-ch"})
            except Exception as e:
                _ok5 = False
                _svp_write("item5 FAIL renpy.save 抛异常: %r" % (e,))
            if _ok5:
                _js = renpy.slot_json("svp-json")
                _svp_write("item5 slot_json keys=%r" % (sorted(_js.keys()),))
                _svp_write("item5 chk yyza_meta_v=%r yyza_label=%r chapter=%r"
                           % (_js.get("yyza_meta_v"), _js.get("yyza_label"), _js.get("chapter")))
                _svp_write("item5 chk 旧键在=%r"
                           % ([k for k in ("_save_name", "_renpy_version") if k in _js],))

    ## ---------------- item4（上）：注册 + 锁定态存档 ----------------
    python:
        if not _svp_stage_has("P4A"):
            _svp_stage_append("P4A")
            _svp_write("item4 registered=%r 当前 last_label=%r"
                       % (_save_polish_on_label in renpy.config.label_callbacks,
                          _save_polish_last_label))
            # 故意在「回退锁定态」存档：读档后锁必须被复位，否则玩家读档即永久不能回退。
            save_polish_lock()
            _svp_write("item4 存档时 locked=%r ⇒ 准备读档" % (save_polish_rollback_locked(),))
            renpy.save("svp-load", extra_info="探针读档")
            _svp_stage_append("LOADREQ")

    python:
        if _svp_stage_has("LOADREQ") and not _svp_stage_has("LOADDONE"):
            _svp_stage_append("LOADDONE")
            _svp_write("item4 调 renpy.load('svp-load')（loadsave.py:638 unfreeze → label _after_load）")
            renpy.load("svp-load")

    ## ---------------- item4（下）：读档回来了，验证回调 + 锁复位 ----------------
    python:
        if _svp_stage_has("LOADDONE") and not _svp_stage_has("P4B"):
            _svp_stage_append("P4B")
            _svp_write("item4 AFTER LOAD last_label=%r (期望 '_after_load') locked=%r (期望 False)"
                       % (_save_polish_last_label, save_polish_rollback_locked()))
            _svp_write("item4 stage=%r" % (_svp_stage_lines(),))

    ## ---------------- 收尾 ----------------
    python:
        if not _svp_stage_has("DONE"):
            _svp_stage_append("DONE")
            _svp_write("=== PROBE END ===")
            renpy.quit(status=0)
