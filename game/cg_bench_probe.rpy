label cg_bench_gold_probe:
    python:
        _f = open(r'..\\tools\\_bench_dump.txt', 'w', encoding='utf-8')
        # 检查 image catalog
        _catalog = renpy.store._image_name_map if hasattr(renpy.store, '_image_name_map') else {}
        _f.write("_image_name_map exists: %s\n" % ('frame_cg_makkato_lecture' in _catalog))
        if 'frame_cg_makkato_lecture' in _catalog:
            _def = _catalog['frame_cg_makkato_lecture']
            _f.write("catalog def type: %s\n" % type(_def).__name__)
            _f.write("catalog def repr: %r\n" % repr(_def)[:500])
        # 也试 renpy.list_images()
        _all = renpy.list_images()
        _matches = [n for n in _all if 'makkato_lecture' in n.lower()]
        _f.write("list_images matches: %r\n" % _matches)
        # 列出所有 makkato 相关
        _makkato = [n for n in _all if 'makkato' in n.lower()]
        _f.write("all makkato images: %r\n" % _makkato)
        # 检查 screen layer 上有没有别的
        _ctx = renpy.game.context()
        _sl = _ctx.scene_lists
        _master = _sl.layers.get('master', [])
        _f.write("master items: %d\n" % len(_master))
        for _i, _scn in enumerate(_master):
            _tag = getattr(_scn, 'tag', '?')
            _f.write("  master[%d] tag=%r\n" % (_i, _tag))
        _f.close()
    scene black
    $ renpy.pause(0.3, hard=True)
    $ renpy.quit()
