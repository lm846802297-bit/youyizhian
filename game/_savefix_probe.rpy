# -*- coding: utf-8 -*-
# ============================================================================
# _savefix_probe.rpy —— 手动存档槽位契约探针（2026-10-25）
# ----------------------------------------------------------------------------
# 门控：set YYZA_SAVEFIX=1
# 输出：tools/_savefix_probe.txt
#
# 由来（静态取证链，全部带行号）：
#   screens.rpy:1670  `for i in range(gui.file_slot_cols * gui.file_slot_rows):`
#   screens.rpy:1672  `$ slot = i + 1`            ⇒ slot 是 **int**
#   screens.rpy:1675  `Function(save_with_meta, slot)`
#   systems/autosave.rpy:110  `renpy.save(slot, extra_info=meta)`
#   renpy/loadsave.py:135     `def save(slotname, ...)` —— 全程无 str() 归一
#   renpy/loadsave.py:222     `location.save(slotname, sr)`
#   renpy/savelocation.py:211 `filename = self.filename(slotname)`
#   renpy/savelocation.py:150 `slotname + renpy.savegame_suffix` ⇒ int + str **TypeError**
#   systems/autosave.rpy:111-117 外层 try/except + 降级再 except: pass ⇒ **异常被吞**
#
# 本探针做两臂对照（唯一变量＝槽名类型），用于「改前复现 / 改后回归」：
#   A 臂：save_with_meta(9)     —— int，UI 真实传参形态
#   B 臂：save_with_meta("9-9") —— str，对照组
# 判定：两臂都必须在 savedir 里真实落盘（Ren'Py 自己写文件才算 PASS）。
# ============================================================================

init python:
    # 门控 flag：无 env 时恒 False ⇒ splashscreen 不跳、零副作用
    _savefix_probe_armed = os.environ.get("YYZA_SAVEFIX") == "1"

    # 35lm（探针产物必须自带体量截断）：① 开跑先清空，每次运行从零记；
    # ② 写入前用 os.path.getsize 卡 64KB 上限，防反复 append 无界增长。
    _SAVEFIX_LOG = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_savefix_probe.txt"
    if _savefix_probe_armed:
        try:
            if os.path.isfile(_SAVEFIX_LOG):
                os.remove(_SAVEFIX_LOG)
        except Exception:
            pass

    def _savefix_write(text):
        try:
            if os.path.isfile(_SAVEFIX_LOG) and os.path.getsize(_SAVEFIX_LOG) > 65536:
                return
            _f = open(_SAVEFIX_LOG, "a", encoding="utf-8")
            _f.write(text + "\n")
            _f.close()
        except Exception:
            pass


label _savefix_entry:
    python:
        import os as _os

        _ok = [True]

        def _chk(cond, msg):
            _savefix_write(("PASS " if cond else "FAIL ") + msg)
            if not cond:
                _ok[0] = False

        _savefix_write("=== 手动存档槽位契约探针 ===")
        _sd = renpy.config.savedir
        _suffix = renpy.savegame_suffix
        _savefix_write("savedir = %r" % (_sd,))
        _savefix_write("savegame_suffix = %r" % (_suffix,))

        # ---- A 臂：int 槽名（UI 真实形态）----
        _pa = _os.path.join(_sd, "9" + _suffix)
        try:
            _os.remove(_pa)
        except Exception:
            pass
        store.save_with_meta(9)
        _chk(_os.path.exists(_pa), "A 臂 save_with_meta(9) 落盘 → %s" % (_pa,))

        # ---- B 臂：str 槽名（对照组，唯一变量＝类型）----
        _pb = _os.path.join(_sd, "9-9" + _suffix)
        try:
            _os.remove(_pb)
        except Exception:
            pass
        store.save_with_meta("9-9")
        _chk(_os.path.exists(_pb), "B 臂 save_with_meta('9-9') 落盘 → %s" % (_pb,))

        # ---- C：meta 是否真写进 json（_save_name / chapter 自定义键）----
        _j = None
        try:
            _j = renpy.slot_json("9-9")
        except Exception as _e:
            _savefix_write("INFO slot_json 抛 %s: %s" % (type(_e).__name__, _e))
        _savefix_write("INFO slot_json('9-9') = %r" % (_j,))
        _chk(isinstance(_j, dict) and bool(_j.get("_save_name")),
             "C 臂 槽位 meta 非空（_save_name=%r）" % ((_j or {}).get("_save_name"),))

        # ---- D：extra_json 能否落盘 + get_slot_meta 能否读回（修复的核心契约）----
        _pc = _os.path.join(_sd, "9-8" + _suffix)
        try:
            _os.remove(_pc)
        except Exception:
            pass
        try:
            renpy.save("9-8", extra_info="契约", extra_json={"chapter": "契约测试章"})
            _savefix_write("INFO renpy.save(extra_json=...) 未抛异常")
        except Exception as _e:
            _savefix_write("FAIL renpy.save(extra_json=...) 抛 %s: %s"
                           % (type(_e).__name__, _e))
            _ok[0] = False
        _chk(_os.path.exists(_pc), "D 臂 带 extra_json 的存档落盘")
        _meta = ""
        try:
            _meta = store.get_slot_meta("9-8")
        except Exception as _e:
            _savefix_write("FAIL get_slot_meta(9-8) 抛 %s: %s" % (type(_e).__name__, _e))
            _ok[0] = False
        _chk(_meta == "契约测试章", "D 臂 get_slot_meta 读回 chapter（得到 %r）" % (_meta,))

        # ---- E：空槽 get_slot_meta 不抛且返回空串（存档页默认形态）----
        try:
            _em = store.get_slot_meta("not-a-real-slot")
            _chk(_em == "", "E 臂 空槽 get_slot_meta 返回空串（得到 %r）" % (_em,))
        except Exception as _e:
            _savefix_write("FAIL 空槽 get_slot_meta 抛 %s: %s" % (type(_e).__name__, _e))
            _ok[0] = False

        # ---- 清理：不留测试存档 ----
        for _p in (_pa, _pb, _pc):
            try:
                _os.remove(_p)
            except Exception:
                pass

        # ---- 甲10（2026-10-25）：章首槽读取端 ----
        # chapter_autosave() 一直往 chapter-<id> 写，但此前**没有任何读取端**＝死代码。
        # 现在 screens.rpy 的读取界面有一个「回到这一章的开头」按钮，只取最近一个。
        try:
            _cs = store.recent_chapter_slot()
            _savefix_write("recent_chapter_slot() = %r" % (_cs,))
            if _cs is None:
                _savefix_write("SKIP 该玩家还没有章首槽（首周目早期），按钮不显示＝预期行为")
            else:
                _chk(_cs.startswith("chapter-") and renpy.can_load(_cs),
                     "章首槽可读 %r（screens.rpy「回到这一章的开头」的加载前提）" % (_cs,))
                # 零分母（C3）自检：函数只回答「哪一个」，绝不返回列表/数量
                _chk(isinstance(_cs, str), "章首槽接口返回单个 str，不返回列表/计数（C3 零分母）")
        except Exception as _e:
            _savefix_write("FAIL 章首槽读取抛 %s: %s" % (type(_e).__name__, _e))
            _ok[0] = False

        # ---- 甲7（2026-10-25）：胶片颗粒 shader 真机编译验证 ----
        # lint 查不了 GLSL —— 着色器在**渲染时**才编译。所以这里真渲染一次：
        # 片元着色器若有语法错，renpy.pause(0) 触发渲染时会抛异常，探针就跑不到
        # 下面那行 "SHADER RENDER OK"（这就是最便宜的决定性信号）。
        try:
            _ri = renpy.get_renderer_info()
            _savefix_write("renderer=%r model_based=%r"
                           % (_ri.get("renderer"), _ri.get("model_based", "?")))
            _chk(_film_shader_ok(), "当前渲染器可跑自定义 shader")
            # frame_cg_* 是 declare_cg_frame() 在 init 期构造的 ⇒ 若 shader 被静默丢弃，此处也测得到
            _savefix_write("has frame_cg_makkato_lecture = %r"
                           % (renpy.has_image("frame_cg_makkato_lecture"),))
            _chk(renpy.has_image("frame_cg_makkato_lecture"), "甲7 挂点图存在")
            renpy.show("film_probe", what="frame_cg_makkato_lecture")
            renpy.pause(0.05, hard=True)
            _savefix_write("SHADER RENDER OK（片元着色器编译并出图，无异常）")
            _chk(True, "甲7 胶片颗粒 shader 真机渲染通过")
            renpy.hide("film_probe")
        except Exception as _e:
            _savefix_write("FAIL 甲7 shader 渲染抛 %s: %s" % (type(_e).__name__, _e))
            _ok[0] = False

        # ---- 甲3（2026-10-25）：手帐合页退场副本屏能否真渲染 ----
        # 这是本轮唯一「用了 use 一个带 modal/timer 的整屏」的改动，风险最高：
        # 渲染不成 ⇒ 玩家合手帐时会看见空屏或卡住。所以真渲染一次 + 等它自摘。
        try:
            _chk(callable(store.nb_journal_close), "nb_journal_close 已注册")
            # 没开手帐时调用必须是安全 no-op（ESC 连点/非手帐态误触也走这条路）
            _chk(store.nb_journal_close() is None, "无手帐时 nb_journal_close() 安全返回 None")
            renpy.show_screen("nb_shut_fold_out", _tag="journal_fold", secs=0.2)
            renpy.pause(0.5, hard=True)
            _chk(renpy.get_screen("journal_fold") is None,
                 "退场副本渲染后由 timer 自摘（0.2s 动画后不残留）")
            _chk(renpy.get_screen("journal_ovl") is None and renpy.get_screen("notebook_3d_screen") is None,
                 "收尾后真手帐屏全摘（⛔ 不会把玩家卡在手帐里）")
        except Exception as _e:
            _savefix_write("FAIL 甲3 合页退场抛 %s: %s" % (type(_e).__name__, _e))
            _ok[0] = False

        # ---- 甲4（2026-10-25）：剪影精准命中的判据函数 ----
        try:
            _chk(callable(store.focus_mask_for), "focus_mask_for 已注册")
            _chk(store.focus_mask_for("images/ui/icons/__not_exist__.png") is None,
                 "缺图/探不出 alpha ⇒ 返回 None（回退矩形判定，⛔ 不会点不动）")
            _savefix_write("focus_mask_for(spr_arima_01) = %r" % (store.focus_mask_for("spr_arima_01"),))
        except Exception as _e:
            _savefix_write("FAIL 甲4 focus_mask_for 抛 %s: %s" % (type(_e).__name__, _e))
            _ok[0] = False

        _savefix_write("SAVEFIX_PROBE " + ("PASS" if _ok[0] else "FAIL"))
        _savefix_write("=== 结束 ===")
    $ quit(0)
