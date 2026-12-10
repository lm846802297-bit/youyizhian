# _probe_spr_wire.rpy —— 立绘接线真机断言探针（2026-10-22 接线批）
# 一次性件（`_` 前缀＝gitignore）。跑法：renpy.exe YYZA run --warp _probe_spr_wire.rpy:<行号>
# 判据（35mz／记忆 30）：判「已接线」必须 ① image 已声明 ② 真图 loadable
#   ③ 真机 show 后 tag 确实在场 ④ scene 能清场（否则立绘会跟着整章不散）

init python:
    import os as _pw_os
    _pw_log = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_probe_spr_wire.log"
    _pw_fails = []

    def _pw(tag, got, want):
        ok = (got == want)
        try:
            if _pw_os.path.getsize(_pw_log) > 40000:
                _raw = open(_pw_log, "rb").read()[-20000:]
                open(_pw_log, "wb").write(b"[truncated]\n" + _raw)
        except Exception:
            pass
        try:
            with open(_pw_log, "a", encoding="utf-8") as _f:
                _f.write("%s %-46s got=%r want=%r\n" % ("PASS" if ok else "FAIL", tag, got, want))
        except Exception:
            pass
        if not ok:
            _pw_fails.append(tag)


label _probe_spr_wire:
    python:
        with open(_pw_log, "w", encoding="utf-8") as _f:
            _f.write("=== 立绘接线探针 2026-10-22 ===\n")

    python:
        # ① 声明 ↔ 真图 双向
        _miss_img, _miss_file, _n = [], [], 0
        for _n0, _d, _sz in _NOHU_SPR:
            _n += 1
            if not renpy.has_image(_n0):
                _miss_img.append(_n0)
            _rel = ("images/spr/%s.png" if _d == "spr" else "images/spr/expr/%s.png") % _n0
            if not renpy.loadable(_rel):
                _miss_file.append(_n0)
        _pw("登记条数=57", _n, 57)
        _pw("has_image 缺", len(_miss_img), 0)
        _pw("loadable 缺", len(_miss_file), 0)
        _pw("缺图名单", _miss_img + _miss_file, [])

    scene bg_nohu_river with None
    pause 0.2

    python:
        # ② 真机 show：三个新立绘分位显示
        # ⚠️ 必须经 spr_fit_alpha 缩放：直接 show 原图会 1400px 高出 1080 屏（只看得见腰以下）
        renpy.show("spr_ohagi", what=spr_fit_alpha("spr_nohu_asahagi_01"), at_list=[sprite_left], tag="spr_ohagi")
        renpy.show("spr_kikka", what=spr_fit_alpha("spr_nohu_kikka_01"), at_list=[sprite_center], tag="spr_kikka")
        renpy.show("spr_tatsuto", what=spr_fit_alpha("spr_nohu_tatsuto_01"), at_list=[sprite_right], tag="spr_tatsuto")
        _t = set(renpy.get_showing_tags("master"))
        _pw("show 后 spr_* 集合", sorted([x for x in _t if x.startswith("spr_")]), sorted(["spr_ohagi", "spr_kikka", "spr_tatsuto"]))

    python:
        # ③ 表情差分热换：同 tag 换图不新增 tag
        renpy.show("spr_kikka", what=spr_fit_alpha("spr_nohu_kikka_01_an"), at_list=[sprite_center], tag="spr_kikka")
        _t2 = set(renpy.get_showing_tags("master"))
        _pw("差分热换后 spr_* 集合", sorted([x for x in _t2 if x.startswith("spr_")]), sorted(["spr_ohagi", "spr_kikka", "spr_tatsuto"]))
        _pw("差分热换后 kikka 仍在", "spr_kikka" in _t2, True)

    pause 0.5

    python:
        # ⑤ 真机渲染截图（三人同框，含差分热换后的怒容）
        try:
            renpy.screenshot(r"C:/Users/84680/Desktop/有翼之暗开发项目（副本）/tools/_probe_spr_wire.png")
        except Exception as _e:
            _pw("截图异常", str(_e), "")
        _pw("截图文件存在", _pw_os.path.exists(r"C:/Users/84680/Desktop/有翼之暗开发项目（副本）/tools/_probe_spr_wire.png"), True)

    scene bg_nohu_river with None
    pause 0.2

    python:
        # ④ scene 清场：立绘必须全散（这是「段内 show 一次即可」的前提）
        _t3 = set(renpy.get_showing_tags("master")) - {"master", "bg_nohu_river", "bg"}
        _pw("scene 后残留立绘 tag", sorted([x for x in _t3 if x.startswith("spr_")]), [])

    python:
        try:
            with open(_pw_log, "a", encoding="utf-8") as _f:
                _f.write("PROBE %s  fails=%d\n" % ("ALL PASS" if not _pw_fails else "FAIL", len(_pw_fails)))
        except Exception:
            pass
        renpy.quit()
