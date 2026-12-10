# ============================================================================
# _tmp_pc_persist_probe.rpy —— 读档时序探针（2026-11-07 · v2 影子隔离）
# ----------------------------------------------------------------------------
# 目的：回答"历史已达三周目(persistent.week_ever_reached=3)，但读回的旧档
#       其 store.week_count=1 时，游戏真实判据各自返回什么"。
#
# 🔴 v2 隔离方式（零磁盘、零真实数据写入）：
#   进程内把 `store.persistent` 换成一个**只读影子对象**——未显式赋值的属性
#   原样回读真实 persistent，我们只把它上面的 week_ever_reached 覆写成 3。
#   真实 persistent 对象自始至终不被修改（_changed 不置位）⇒ 退出时不落盘。
#   ⇒ ⛔ 不再复制 game 目录（实测 5,608 文件 / 1,774 MB，纯浪费）。
#
# ⛔⛔ 2026-11-07 二次实战订正：**影子法同样没能阻止落盘**——
#   把 store.persistent 换成只读影子后跑一轮，14:07:41 真实 persistent 仍被改写
#   （566DB667… → 0AB3C6DE…，57733 → 57786 B），已第二次用备份回滚复原。
#   ⇒ 结论：**Ren'Py 退出时照写 persistent，与对象是否被改无关**。
#   ⇒ 这台机器上任何"启动游戏"的探针都会碰到真实存档；唯一的零占用隔离
#     是**同盘硬链接**（mklink /H）搭影子目录——复制 game 目录要 1,774 MB，不可取。
#   ⛔ 未做硬链接隔离前，不要再跑本探针。
#
# 历史教训（v1）：APPDATA 重定向**不能**隔离（首跑即写真实 persistent）。
#
# 挂载：config.start_callbacks（SDK 实证 00start.rpy:34 定义 / :170 调用）
# 运行：RENPY_SKIP_MAIN_MENU=1 + YYZA_PERSIST_PROBE=1（详见下方用法注释）
# ============================================================================
init 1 python:
    import os as _pcs_os
    import json as _pcs_json
    import traceback as _pcs_tb

    def _pcs_try(fn):
        try:
            return {"ok": True, "value": str(fn())}
        except Exception:
            return {"ok": False, "err": _pcs_tb.format_exc().strip().splitlines()[-1]}

    def _pcs_mark(tag):
        p = _pcs_os.environ.get("YYZA_PROBE_MARK")
        if not p:
            return
        try:
            with open(p, "a", encoding="utf-8") as f:
                f.write(tag + "\n")
        except Exception:
            pass

    class _PcsShadow(object):
        """只读影子：显式赋值存本地，其余属性透传真实 persistent。"""

        def __init__(self, real):
            object.__setattr__(self, "_real", real)
            object.__setattr__(self, "_ov", {})

        def __getattr__(self, key):
            ov = object.__getattribute__(self, "_ov")
            if key in ov:
                return ov[key]
            return getattr(object.__getattribute__(self, "_real"), key)

        def __setattr__(self, key, value):
            object.__getattribute__(self, "_ov")[key] = value

    def _pcs_run():
        if not _pcs_os.environ.get("YYZA_PERSIST_PROBE"):
            return
        _pcs_mark("callback_entered")

        out = _pcs_os.environ.get("YYZA_PROBE_OUT") \
            or _pcs_os.path.join(config.basedir, "_tmp_pc_persist_probe.json")

        real = store.persistent
        res = {
            "real_week_ever_reached": str(getattr(real, "week_ever_reached", None)),
            "store_week_count": str(getattr(store, "week_count", None)),
            "isolation": "shadow(read-only persistent)",
        }

        shadow = _PcsShadow(real)
        shadow.week_ever_reached = 3
        store.persistent = shadow
        try:
            res["readout"] = {
                "check_week2_unlocked": _pcs_try(check_week2_unlocked),
                "check_week3_unlocked": _pcs_try(check_week3_unlocked),
                "week_for_layer(4)": _pcs_try(lambda: week_for_layer(4)),
                "week_for_layer(5)": _pcs_try(lambda: week_for_layer(5)),
                "l5_hardcore_pre_memory_ready": _pcs_try(l5_hardcore_pre_memory_ready),
            }
            # 旧档读回：store.week_count 由存档恢复为 1；门控表达式按该值求真实结果
            res["gates_at_week_count_1"] = {
                "epilogue:93  (w>=2 or l5ready)": _pcs_try(
                    lambda: (1 >= 2 or l5_hardcore_pre_memory_ready())),
                "epilogue:251 (w>=3)": _pcs_try(lambda: (1 >= 3)),
                "epilogue:255 (w>=2)": _pcs_try(lambda: (1 >= 2)),
                "theater:881  (w>=2)": _pcs_try(lambda: (1 >= 2)),
                "ending_profile:131 (w<2)": _pcs_try(lambda: (1 < 2)),
            }
        except Exception:
            res["error"] = _pcs_tb.format_exc()
        finally:
            store.persistent = real
            res["real_after"] = str(getattr(real, "week_ever_reached", None))

        try:
            with open(out, "w", encoding="utf-8") as f:
                _pcs_json.dump(res, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

        renpy.quit()

    config.start_callbacks.append(_pcs_run)
    _pcs_mark("init1_after_append:len=%d" % len(config.start_callbacks))
