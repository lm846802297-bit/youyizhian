# 探针：鸦 DLC 61 张立绘在「接入 bbox 三表」后的渲染自检（2026-10-25）
#   背景：2026-10-25 把 _NOHU_SPR 61 张纳入 _SPR_FIG/_SPR_BBOX/_SPR_SERIES_DISP_H，
#         并把 _spr_series() 的两级分组修好 ⇒ nohu 换表情从「回落画布对齐」切到
#         「裁 bbox + 按系列基准高缩放」**新分支**。本探针就是为了证明新分支不崩、不撑屏。
#   范式：$ 写 log（⛔别 print）→ quit(0)；warp 指本 label 后第一条语句行。
label _probe_sprbbox:
    $ _r = []
    $ _names = sorted([n for n in _SPR_FIG if n.startswith("spr_nohu_")])
    $ _r.append("bbox_nohu_count=%d" % len(_names))
    $ _r.append("bbox_total=%d" % len(_SPR_FIG))
    $ _bad_series = []
    $ _oversize = []
    $ _errs = []
    python:
        for _n in _names:
            try:
                _t = spr_fit_alpha(_n)
                _sz = getattr(_t, "size", None)
                _s = _spr_series(_n)
                if _s not in _SPR_SERIES_DISP_H:
                    _bad_series.append("%s->%s" % (_n, _s))
                if _sz and (_sz[0] > 1920 or _sz[1] > 1080):
                    _oversize.append("%s size=%s" % (_n, _sz))
                if _sz is None:
                    _errs.append("%s size=None" % _n)
            except Exception as e:
                _errs.append("%s EXC %s" % (_n, e))
    $ _r.append("bad_series=%d %s" % (len(_bad_series), _bad_series[:4]))
    $ _r.append("oversize=%d %s" % (len(_oversize), _oversize[:4]))
    $ _r.append("errors=%d %s" % (len(_errs), _errs[:6]))
    # 4 处本轮新/改挂点：图必须真在盘上且能加载
    $ _wire = ["spr_nohu_akuta_01_su", "spr_nohu_takuro_01_co",
               "spr_nohu_asahagi_01_an", "spr_nohu_kikka_01_sm"]
    $ _miss = []
    python:
        for _w in _wire:
            if not renpy.has_image(_w):
                _miss.append(_w + ":no_image")
            elif not renpy.loadable("images/spr/expr/%s.png" % _w):
                _miss.append(_w + ":not_loadable")
    $ _r.append("wire_missing=%d %s" % (len(_miss), _miss))
    # 抽样快照：取头仪惊讶态 vs 主图，看两类分支都渲染得出来
    $ _fs = open(r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\_probe_sprbbox.txt", "w", encoding="utf-8")
    $ _fs.write("\n".join(_r))
    $ _fs.close()
    $ quit(0)
