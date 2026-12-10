# -*- coding: utf-8 -*-
## 芹槻立绘（坐姿 01 / 逆光剪影 02）真机渲染验收探针（2026-10-29 · 已完成退役）
## 门控：env YYZA_SERAKI_PROBE=1；否则零副作用。落盘 tools/_seraki_probe_result.txt

init python:
    import os as _os_sk
    # ⚠️ 2026-10-29 验收已通过（VERDICT: PASS），探针退役；门控恒 False 零副作用
    _seraki_probe_armed = False
    _SK_NAMES = ["spr_nohu_seraki_01", "spr_nohu_seraki_02", "spr_nohu_seraki_03", "spr_nohu_jitokuin_01"]

label _seraki_probe_label:
    python:
        _L = ["=== 芹槻坐姿立绘 真机渲染验收 ==="]
        _sz = {}
        _cr = {}
        for _nm in _SK_NAMES:
            try:
                _t = spr_fit_alpha(_nm)
                _size = getattr(_t, "size", None)
                _crop = getattr(_t, "crop", None)
                _cs = (_crop[-2], _crop[-1]) if _crop is not None else None
                if _size:
                    _sz[_nm] = tuple(_size)
                if _cs:
                    _cr[_nm] = _cs
                _L.append("%-26s transform=%s crop=%s fig=%s disp=%s"
                          % (_nm, _size, _cs, _SPR_FIG.get(_nm),
                             _SPR_SERIES_DISP_H.get(_nm)))
            except Exception as _e:
                _L.append("%-26s ERROR %r" % (_nm, _e))

        _L.append("")
        _ok = True
        for _nm in _SK_NAMES:
            if _nm not in _sz or _nm not in _cr:
                _ok = False
                _L.append("  %s 缺数据" % _nm)
                continue
            _z = _sz[_nm][1] / float(_cr[_nm][1])
            _L.append("  %-26s 绘制 %dx%d / crop %dx%d  z=%.4f"
                      % (_nm, _sz[_nm][0], _sz[_nm][1],
                         _cr[_nm][0], _cr[_nm][1], _z))
        # 坐姿断言：显示高应明显小于站姿（坐姿人矮），且不溢出屏幕
        try:
            _hs = _sz["spr_nohu_seraki_01"][1]
            _hj = _sz["spr_nohu_jitokuin_01"][1]
            _ratio = _hs / float(_hj)
            _L.append("")
            _L.append("  坐姿/站姿 显示高比 = %.3f（应 < 0.85）" % _ratio)
            if _ratio >= 0.85:
                _ok = False
            for _nm in _SK_NAMES:
                _w, _h = _sz[_nm]
                if _w > 1920 or _h > 1080:
                    _ok = False
                    _L.append("  ⚠️ %s 溢出屏幕 %dx%d" % (_nm, _w, _h))
        except Exception as _e2:
            _ok = False
            _L.append("断言异常 %r" % (_e2,))

        _L.append("")
        _L.append("VERDICT: %s" % ("PASS" if _ok else "FAIL"))
        _L.append("=== END ===")
        try:
            with open(renpy.config.basedir + "/../tools/_seraki_probe_result.txt",
                      "w", encoding="utf-8") as _f:
                _f.write("\n".join(_L) + "\n")
        except Exception:
            pass
    $ renpy.quit()
    return
