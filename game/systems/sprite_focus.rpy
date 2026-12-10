## ===========================================================================
## 甲4 · 剪影 / 图标按钮的精准命中（focus_mask）
## ---------------------------------------------------------------------------
## 背景：关系网、角色剪影一类按钮常拿整张立绘 / 图标当 imagebutton 底图，
##       默认焦点判定是**矩形**的 ⇒ 玩家点剪影旁边的空白也会触发（误触观感差）。
##       Ren'Py 的 `focus_mask True` 用按钮自身渲染出来的 **alpha**
##       （renpy/display/behavior.py：`if mask is True: mask = rv` 再
##        `crend.is_pixel_opaque(x, y)`）当遮罩，只让不透明的像素可点。
##
## 本文件提供：focus_mask_for(img)
##   img 可以是「图片文件路径」（如 "images/ui/icons/icon_delete.png"）
##   也可以是 Ren'Py 图片名（如 "spr_arima_01"，按同名文件反查一次）。
##   有透明像素（四周留白 / 内部镂空）⇒ True（按 alpha 精准命中）
##   无透明像素 / 读不出来 / 解不出文件 ⇒ None（回退矩形判定，⛔ 绝不让按钮点不动）
##
## 保底原则：探测拿不准时一律 None（＝ 和现在的 focus_mask None 完全一致），
##           即本工具最坏情况是「维持现状」，不会把能点的按钮变不能点。
##
## 接线（在**调用侧**各改 1 处；本文件不动任何现有 screen）：
##   · game/screens.rpy:786  `screen quick_icon_btn` 里的 icon imagebutton
##       现：focus_mask None
##       改：focus_mask focus_mask_for(_icon_path)
##       理由：同屏 :780 有 `$ _icon_path = "images/ui/icons/" + icon`；icons 是
##             14~24px 小图标，矩形判定会连带点到相邻图标和空白。
##       ⚠️ 今天这条接线**暂时不会生效**：:815~:824 传的 icon_back / icon_auto /
##          icon_fastforward / icon_history / icon_notebook 五个文件目前都不存在，
##          :781 `renpy.loadable` 判负 ⇒ 走 :826 的文字回退按钮。
##          补上图标文件后自动生效，无需再动代码。
##   · game/systems/mm_cast.rpy:208  `screen mm_cast_layer` 的角色剪影 imagebutton
##       现：focus_mask None
##       改：focus_mask focus_mask_for(img)
##       理由：同屏 :196 `img, ew, eh = mm_cast_dim(e)` 给出图片名（"spr_<code>_01"）；
##             剪影立绘四周大面具透明留白，矩形判定的误触最明显。
##   ⛔ 不要给 systems/notebook_3d.rpy:1180 / :1489 / :1499 挂 True：
##      那三处是 `background Solid("#00000000")` 的**全透明热区**，
##      挂 True 会让整块热区不可点（翻页 / 封面点击直接失效）。
## ===========================================================================

init -6 python:

    ## 探测结果缓存 {图片路径: True/False}。读不出来一律记 False（回退矩形）。
    _SF_CACHE = {}

    ## 采样上限：每个方向最多切 40 段 ⇒ 最坏 1600 次取像素，一次性开销可忽略。
    _SF_GRID = 40

    def _sf_probe(surf, w, h):
        """在 surface 上找透明像素。True＝有透明（可精准命中），False＝当作不透明。"""
        try:
            ## 不传 min_alpha：与 SDK 内部 renpy/display/im.py:316 的用法一致（默认＝1）
            bx, by, bw, bh = surf.get_bounding_rect()
        except Exception:
            bx, by, bw, bh = 0, 0, w, h
        if bw <= 0 or bh <= 0:
            return False            ## 整张全透明：没有可见像素可点 ⇒ 回退矩形
        if bx > 0 or by > 0 or bx + bw < w or by + bh < h:
            return True             ## 四周有透明留白
        nx = min(_SF_GRID, w)
        ny = min(_SF_GRID, h)
        for _iy in range(ny):
            y = (2 * _iy + 1) * h // (2 * ny)
            for _ix in range(nx):
                x = (2 * _ix + 1) * w // (2 * nx)
                try:
                    if surf.get_at((x, y))[3] < 255:
                        return True
                except Exception:
                    return False    ## 取不到像素＝不确定，回退矩形
        return False

    def _sf_has_alpha(img):
        """图片是否有可用透明像素（带缓存）。"""
        key = str(img)
        if key in _SF_CACHE:
            return _SF_CACHE[key]
        rv = False
        try:
            surf = renpy.load_surface(img)
            if surf is not None:
                w, h = surf.get_size()
                if w > 0 and h > 0:
                    rv = _sf_probe(surf, w, h)
        except Exception:
            rv = False
        _SF_CACHE[key] = rv
        return rv

    ## 「同名文件」反查索引：{小写文件名主干: game/ 内相对路径}，首次用到才建，只建一次。
    _SF_BYNAME = {}
    ## 同名文件的格式优先级（2=带 alpha 的 png/webp｜1=jpg）——见下面反查索引的注释
    _SF_RANK = {}

    def _sf_resolve_path(img):
        """把「图片文件路径」或「Ren'Py 图片名」解成可加载的文件路径；解不出返回 None。

        为什么需要这层：剪影屏传进来的是图片名（"spr_arima_01"），
        renpy.loadable 只认文件路径 ⇒ 必须先按同名文件反查一次。
        """
        try:
            if renpy.loadable(img):
                return img
        except Exception:
            pass
        if not _SF_BYNAME:
            try:
                for _f in renpy.list_files():
                    _fl = _f.lower()
                    ## 只看本工程的图片：⛔ 排除 SDK 的 renpy/common/ 同名件
                    if _fl.startswith(("renpy/", "common/")) or "/common/" in _fl:
                        continue
                    if _fl.endswith((".png", ".webp", ".jpg", ".jpeg")):
                        _stem = _fl.rsplit("/", 1)[-1].rsplit(".", 1)[0]
                        ## 🔴 同名多格式时必须**优先带透明通道的**（png/webp > jpg）。
                        ## 实证（2026-10-25 真机）：spr_arima_01 同时有 .jpg 和 .png，
                        ## 取先到者的 .jpg ⇒ 永远判「无透明」⇒ focus_mask 恒 None，
                        ## 接线等于白接（而且看不出来，因为回退是静默的）。
                        _rank = 2 if _fl.endswith((".png", ".webp")) else 1
                        _old = _SF_BYNAME.get(_stem)
                        if _old is None:
                            _SF_BYNAME[_stem] = _f
                            _SF_RANK[_stem] = _rank
                        elif _rank > _SF_RANK.get(_stem, 0):
                            _SF_BYNAME[_stem] = _f
                            _SF_RANK[_stem] = _rank
            except Exception:
                return None
        return _SF_BYNAME.get(str(img).rsplit("/", 1)[-1].lower())

    def focus_mask_for(img):
        """给 imagebutton / button 的 focus_mask 用：图片有透明像素取 True，否则 None。

        img 传文件路径或 Ren'Py 图片名均可。Transform / Composite 等 displayable
        无法离线探测 ⇒ 回退 None（矩形判定）——⛔ 宁可偶尔误触，不可点不动。
        """
        if not img or not isinstance(img, str):
            return None
        key = "img:" + img
        if key in _SF_CACHE:
            return _SF_CACHE[key]
        rv = None
        try:
            _p = _sf_resolve_path(img)
            if _p and _sf_has_alpha(_p):
                rv = True
        except Exception:
            rv = None
        _SF_CACHE[key] = rv
        return rv
