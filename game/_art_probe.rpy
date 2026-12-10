# -*- coding: utf-8 -*-
## 美术补图批真机渲染探针（2026-10-29 · 已验收退役 VERDICT: PASS）
## 门控：env YYZA_ARTPROBE=1；否则零副作用。

init python:
    import os as _ap_os
    _art_probe_armed = False
    _AP_NAMES = [
        "cg_e7_reveal_record", "cg_storage_cement_floor",
        "cg_anastasia_corner_figure", "cg_catscradle_star",
        "cg_gold_cross", "cg_armor_pair_stair",
        "cg_nohu_sakura_empty_room",
    ]
    _AP_SPR = ["spr_nohu_ge_01_ti","spr_nohu_ebisu_01_st"]

label _art_probe_label:
    python:
        _L = ["=== 美术补图批 真机渲染验收 ==="]
        _ok = True
        for _nm in _AP_NAMES:
            try:
                _key = tuple(_nm.split())
                _reg = _key in renpy.display.image.images
                _p2 = "images/cg/%s.jpg" % _nm
                _loadable = renpy.loadable(_p2)
                # 真正渲染一次看能否出尺寸
                _r = renpy.render(renpy.display.image.Image(_p2), 1920, 1080, 0, 0)
                _w, _h = _r.get_size()
                _path = "%dx%d" % (_w, _h)
                _L.append("%-30s loadable=%s registered=%s path=%s"
                          % (_nm, _loadable, _reg, _path))
                if not (_loadable and _reg):
                    _ok = False
            except Exception as _e:
                _ok = False
                _L.append("%-30s ERROR %r" % (_nm, _e))
        _L.append("")
        for _nm in _AP_SPR:
            try:
                _key = tuple(_nm.split())
                _reg = _key in renpy.display.image.images
                # 子目录按 _NOHU_SPR 注册表取：
                #   "spr" → images/spr/<名>.png ｜ "expr" → images/spr/expr/<名>.png
                _sub = "spr"
                for _e in _NOHU_SPR:
                    if _e[0] == _nm:
                        _sub = _e[1]
                        break
                if _sub == "spr":
                    _p2 = "images/spr/%s.png" % _nm
                else:
                    _p2 = "images/spr/%s/%s.png" % (_sub, _nm)
                _ld = renpy.loadable(_p2)
                _r = renpy.render(renpy.display.image.Image(_p2), 1920, 1080, 0, 0)
                _sz = _r.get_size()
                _L.append("%-26s loadable=%s registered=%s render=%dx%d"
                          % (_nm, _ld, _reg, _sz[0], _sz[1]))
                if not (_ld and _reg): _ok = False
            except Exception as _e:
                _ok = False
                _L.append("%-26s ERROR %r" % (_nm, _e))
        _L.append("")
        _L.append("VERDICT: %s" % ("PASS" if _ok else "FAIL"))
        try:
            with open(renpy.config.basedir + "/../tools/_art_probe_result.txt",
                      "w", encoding="utf-8") as _f:
                _f.write("\n".join(_L) + "\n")
        except Exception:
            pass
    $ renpy.quit()
    return
