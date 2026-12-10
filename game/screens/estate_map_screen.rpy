# -*- coding: utf-8 -*-
# ============================================================================
# screens/estate_map_screen.rpy —— 苍鸦城馆内地图屏（图标版 · 2026-10-23 第 5 件套）
# ----------------------------------------------------------------------------
# 出处：`docs/00_看板与总览/开发进度.md` §七百五十四（B→A 路线第一批）
#       形态原型＝`screens/nohu_map_screen.rpy`（鸦 DLC 村庄地图：金线稿图标 ＋ 点图标移动）
#       主人 m00001（2026-10-23）：「探索做成跟鸦一样，有地图，有图标，点图标到场景后
#       显示 bg，再显示在场的人物立绘，点击人物立绘可以和人物对话」
#
# 形态：
#   · 深色底 ＋ **14 个金线稿图标**（`images/ui/icon_estate_<pid>.png`，96×96 纯黑底金线，
#     上屏走 `Transform(..., blend="add")` 抠黑——同鸦侧 icon_nohu_*）
#   · 图标**按层排布**（二层／一层／地下／屋外），坐标仍取自 `data/estate_map.rpy` 的 x,y
#     （单一事实源；本屏只做「归一化 → 屏幕像素」的映射，⛔ 不另起一套坐标）
#   · 只有 `estate_visible_places()` 判可见的点才画（同源卡片窗 earliest_day：
#     ⛔ 不灰显占位、不提前露名字）
#   · 当前点＝大图标 ＋ 金框；相邻可去＝亮图标可点；其余可见点＝压暗图标（⛔ 不可点）
#   · ⛔ 不画几何连线（`Solid` 无法任意角度旋转、ATL `rotate` 增崩屏面）
#   · ⛔ 零分母：不显示「已去过 x/N」「还剩 N 处」
#   · ⛔ 不写「某某在这里」（走过去才知道；在场的人由地点场景屏负责）
#
# ⚠️ 屏内三条已踩过的坑（同 nohu_map_screen.rpy 头注）：
#   ① ⛔ `text "[f()]"` 不成立（插值不认函数调用）⇒ 一律先 `$` 算好再插变量名
#   ② 节点坐标是**屏幕相对** 0–1 ⇒ 必须直接挂在 screen 下，
#      ⛔ 不要包在带 yalign 的 frame 里（那样坐标相对 frame，位置全错）
#   ③ 屏内不用三元表达式（判据 23）⇒ 分类一律走 if/elif 块
#   ④ 画布是 `gui.init(1920, 1080)` ⇒ 一切像素尺寸取 `config.screen_width/height`，
#      ⛔ 不写死 1280（旧版压条只盖住 2/3 宽，实测踩过）
#
# ⭐ 美术状态（2026-10-23 续）：馆内**剖面平面底图已出** —— `bg_estate_plan`（1920×1080，
#   `tools/gen_estate_plan.py` 确定性生成）。14 个房间框的中心**逐像素等于**图标坐标
#   （生成器 `--check` 断言），图标落在自己房间里，屏上不再只有「深色底＋浮图标」。
#   · 底图只画结构（墙／楼板／门洞／园囿／小径／水面），⛔ 不烧文字进图（地名仍由屏画）；
#   · 亮像素 2.5% ⇒ 够暗，图标 `blend="add"` 仍是最亮的东西；
#   · 层标签的 y 改为与底图楼板线**同源**（`estate_floor_bands()`），⛔ 不再写死 360/630/840。
#
# 出口（`check_modal_screen_return.py` 要求）：`Return("move:<pid>")` / `Return("end")`
# ============================================================================


init python:
    ## 横坐标夹到安全区：⛔ 防贴边节点被屏幕左右缘裁掉（屏幕相对 0–1）
    def estate_map_x(v):
        return min(max(float(v), 0.06), 0.94)

    ## 纵坐标映射到地图带（避开顶部标题 132px 与底部压条 118px）
    def estate_map_y(v):
        return 0.14 + float(v) * 0.74

    ## 地点图标：金线＋纯黑底 ⇒ 必须 blend="add" 抠黑（同 nohu_map_icon）
    def estate_map_icon(pid, size, dim=0.0):
        _d = Transform("images/ui/icon_estate_%s.png" % pid,
                       xysize=(size, size), blend="add")
        if dim > 0:
            return Transform(_d, matrixcolor=BrightnessMatrix(-dim))
        return _d

    ## 🔴 房间框（屏上画，⛔ 底图画）——2026-10-23 真机截图反腐：
    #   底图曾把 14 个房间框全画出来，而屏上只画**可见**地点的图标
    #   （earliest_day 门控：portrait_hall=2／storage_room=3／ossuary=4／lakeboat=5／
    #    hisae_room=6…）⇒ 空框本身就在说「这儿有个房间」＝**提前揭示**，违 C1 不剧透。
    #   ⇒ 框改在屏上按**当前可见集**逐个画，与图标共用同一套坐标（`estate_map_x/y`），
    #     ⛔ 底图里一个房间框都没有（`tools/gen_estate_plan.py` 头注有同样的禁令）。
    ROOM_HALF = {"2F": (86, 52), "1F": (86, 50), "B1": (86, 46), "室外": (76, 44)}
    CORRIDOR_HALF = (210, 34)

    ## 🔴 门洞腿（2026-10-23 主人选型「门洞腿 L 形」）：房间框＝主矩形＋朝通达侧的
    ##    一条短腿，轮廓成 **L 形**——表达「这间房开在走廊上」（贴近真实走廊结构）。
    ##   · 格式 (edge, end, 宽, 长)：edge＝哪条边伸腿；end＝腿贴在该边的哪一端
    ##     （⛔ 居中＝T 形不是 L 形）；宽 26、长 28（portrait_hall 腿取 24）。
    ##   · corridor 是被接的那个（不长腿）；室外四点独立结构（不长腿）。
    ##   · 腿与邻居框的净空已算过（1.5–36px，⛔ 不压邻居）：portrait_hall 与
    ##     arima_room 同 x 跨度上下相叠 ⇒ 它的腿略短，否则 28px 会压 arima 框上沿。
    ROOM_LEG = {
        "portrait_hall": ("bottom", "right", 26, 24),   # 朝走廊（下方）
        "ito_room":      ("bottom", "right", 26, 28),   # 朝走廊
        "arima_room":    ("bottom", "left", 26, 28),    # 朝走廊
        "hisae_room":    ("bottom", "left", 26, 28),    # 朝走廊
        "hall":          ("top", "left", 26, 28),       # 楼梯→走廊
        "chapel":        ("right", "bottom", 26, 28),   # 朝门厅
        "storage_room":  ("left", "bottom", 26, 28),    # 朝门厅
        "ossuary":       ("top", "right", 26, 28),      # 礼拜堂下来的竖向
        "hellgate":      ("left", "top", 26, 28),       # 朝入殓所
    }

    def estate_map_room_box(pid):
        """该地点的**主矩形**（屏幕像素 x0,y0,x1,y1）；中心严格等于 estate_map_x/y(坐标)。

        ⚠️ 对位契约在此（生成器 `--check` 断言同一个中心）：⛔ 不许因门洞腿挪中心——
           腿只在 `estate_map_room_outline()` 里向外长。
        """
        _p = ESTATE_PLACES.get(pid) or {}
        if not _p:
            return None
        _cx = estate_map_x(_p.get("x", 0.5)) * config.screen_width
        _cy = estate_map_y(_p.get("y", 0.5)) * config.screen_height
        if pid == "corridor":
            _hw, _hh = CORRIDOR_HALF
        else:
            _hw, _hh = ROOM_HALF.get(_p.get("floor", ""), (86, 50))
        return (_cx - _hw, _cy - _hh, _cx + _hw, _cy + _hh)

    def estate_map_room_bounds(pid):
        """房间框＋门洞腿的外接框（屏幕像素）。Composite 画布与 xpos/ypos 用它——
        ⚠️ 腿朝上/朝左长时外接框会越出主矩形，拿主矩形定位＝腿被裁掉。"""
        _b = estate_map_room_box(pid)
        if not _b:
            return None
        _x0, _y0, _x1, _y1 = _b
        _leg = ROOM_LEG.get(pid)
        if _leg:
            _edge, _end, _w, _L = _leg
            if _edge == "bottom":
                _y1 += _L
            elif _edge == "top":
                _y0 -= _L
            elif _edge == "right":
                _x1 += _L
            elif _edge == "left":
                _x0 -= _L
        return (_x0, _y0, _x1, _y1)

    def estate_map_room_outline(pid):
        """房间框轮廓折线（屏幕像素点列，闭合）：无腿＝矩形 4 点；有腿＝L 形 6–7 点。

        ⚠️ 顺序沿轮廓走一圈，腿的「门口」那截**开口**（⛔ 不画）——闭着口就成了凸块，
           不是 L 形（主人选型要的是 L）。
        """
        _b = estate_map_room_box(pid)
        if not _b:
            return None
        x0, y0, x1, y1 = _b
        _leg = ROOM_LEG.get(pid)
        if not _leg:
            return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        _edge, _end, _w, _L = _leg
        if _edge == "bottom" and _end == "right":
            return [(x0, y0), (x1, y0), (x1, y1 + _L), (x1 - _w, y1 + _L),
                    (x1 - _w, y1), (x0, y1)]
        if _edge == "bottom" and _end == "left":
            return [(x0, y0), (x1, y0), (x1, y1), (x0 + _w, y1),
                    (x0 + _w, y1 + _L), (x0, y1 + _L)]
        if _edge == "top" and _end == "left":
            return [(x0, y0 - _L), (x0 + _w, y0 - _L), (x0 + _w, y0),
                    (x1, y0), (x1, y1), (x0, y1)]
        if _edge == "top" and _end == "right":
            return [(x0, y0), (x1 - _w, y0), (x1 - _w, y0 - _L), (x1, y0 - _L),
                    (x1, y1), (x0, y1)]
        if _edge == "right" and _end == "bottom":
            return [(x0, y0), (x1, y0), (x1, y1 - _w), (x1 + _L, y1 - _w),
                    (x1 + _L, y1), (x0, y1)]
        if _edge == "right" and _end == "top":
            return [(x0, y0), (x1, y0), (x1 + _L, y0), (x1 + _L, y0 + _w),
                    (x1, y0 + _w), (x1, y1), (x0, y1)]
        if _edge == "left" and _end == "bottom":
            return [(x0, y0), (x1, y0), (x1, y1), (x0 - _L, y1),
                    (x0 - _L, y1 - _w), (x0, y1 - _w)]
        if _edge == "left" and _end == "top":
            return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0 + _w),
                    (x0 - _L, y0 + _w), (x0 - _L, y0)]
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    def estate_map_room(pid, hi=False):
        """画一个房间框（轮廓折线 → 2px 边线，Composite 拼）。

        🔴 `Composite` 的真实签名（`renpy/display/layout.py:293` 源码实读）：
              Composite(size, pos1, d1, pos2, d2, …)
           —— **扁平交替**：位置元组与 drawable 各占一个位置参数。
           ⚠️ 2026-10-23 真机踩两次（lint 全绿、只有真机崩）：
             · 写成 `(x, y, d)` 三元组 ⇒ `ValueError: too many values to unpack (expected 2)`
             · 写成 `((x, y), d)` 两元组 ⇒ `Exception: Not a displayable: ((0, 98), <Solid …>)`
           ⇒ 本函数把「位置」「drawable」分两次 `_args.append`（结构上保证扁平），
             ⛔ 别再"顺手"合成一个元组（门禁 ⑰ 按 append 对数抓这条）。
        """
        _pts = estate_map_room_outline(pid)
        if not _pts:
            return Null()
        _col = "#b8924a99" if hi else "#6b5c3e66"
        _xs = [_p[0] for _p in _pts]
        _ys = [_p[1] for _p in _pts]
        _ox, _oy = min(_xs), min(_ys)
        _W, _H = int(max(_xs) - _ox), int(max(_ys) - _oy)
        _args = [(_W, _H)]
        for _i in range(len(_pts)):
            _a = _pts[_i]
            _b2 = _pts[(_i + 1) % len(_pts)]
            _ax, _ay = int(_a[0] - _ox), int(_a[1] - _oy)
            _bx, _by = int(_b2[0] - _ox), int(_b2[1] - _oy)
            if _ay == _by:
                _lx, _ly = min(_ax, _bx), _ay
                _lw, _lh = max(abs(_bx - _ax), 1), 2
            else:
                _lx, _ly = _ax, min(_ay, _by)
                _lw, _lh = 2, max(abs(_by - _ay), 1)
            _args.append((int(_lx), int(_ly)))
            _args.append(Solid(_col, xysize=(_lw, _lh)))
        return Composite(*_args)

    ## 🔴 楼层带中心（屏上「二 层／一 层／地 下」三类标签的 y，**绝对像素**）
    #   ⚠️ 2026-10-23 底线图后必须**算出来**：底图的楼板分隔线按「各层房间上下沿取中」
    #      画在固定像素上；屏上标签若仍用旧的写死 ypos（360/630/840）就与楼板线错开
    #      ⇒ 两套事实源（判据 35lz）。
    #   🔴🔴 本函数与 `tools/gen_estate_plan.py:floor_separators()` **逐字同源**，两条铁律：
    #      ① 必须在**像素空间**算，且**算进房间框半高**（`ROOM_HALF`）——只拿地点 y 算
    #         会漏掉半高，实测得 0.531／0.7245，而底图真线在 567／732px（对不上）；
    #      ② 返回值是**绝对像素**，⛔ 别再喂给 `estate_map_y()`（那是归一化→归一化，
    #         会二次套用 0.14+0.74*v 的变换，实测标签飞到别层）。
    #   标签位置＝**该层自己的楼层带中心**（上界＝上一层下沿或建筑顶，下界＝楼板线），
    #   天然不会两层叠在一起（实测首版把 1F/B1 都贴在分隔线下方＋22px ⇒ 叠字）。
    def estate_floor_bands():
        """返回 {floor: 标签 y（绝对像素）}，floor ∈ {2F, 1F, B1, 室外}。"""
        _h = float(config.screen_height)
        _lo, _hi = {}, {}          # 像素空间的房间上下沿（含半高）
        for _pid, _p in ESTATE_PLACES.items():
            _f = _p.get("floor", "")
            _cy = estate_map_y(_p.get("y", 0.5)) * _h
            _hw, _hh = (CORRIDOR_HALF if _pid == "corridor"
                        else ROOM_HALF.get(_f, (86, 50)))
            _lo[_f] = min(_lo.get(_f, _cy - _hh), _cy - _hh)
            _hi[_f] = max(_hi.get(_f, _cy + _hh), _cy + _hh)

        def _sep(_a, _b):
            """相邻两层之间那条楼板线的 y（＝上层最大下沿与下层最小上沿取中）。"""
            if _a not in _hi or _b not in _lo:
                return None
            return (_hi[_a] + _lo[_b]) / 2.0

        _s1 = _sep("2F", "1F")
        _s2 = _sep("1F", "B1")
        _out = {}
        _stack = [f for f in ("2F", "1F", "B1") if f in _lo]
        # 整个馆体的上下界（用于最上一层与最下一层的带边界）
        _top = min(_lo[f] for f in _stack) if _stack else 0.0
        _bot = max(_hi[f] for f in _stack) if _stack else _h
        _bounds = {"2F": (_top, _s1), "1F": (_s1, _s2), "B1": (_s2, _bot)}
        for _f, (_a, _b) in _bounds.items():
            if _f not in _lo:
                continue
            _a = _top if _a is None else _a
            _b = _bot if _b is None else _b
            _out[_f] = (_a + _b) / 2.0
        # 室外：园囿不与馆内楼层共线，取自身房间带中心
        if "室外" in _lo:
            _out["室外"] = (_lo["室外"] + _hi["室外"]) / 2.0
        return _out


screen estate_map_screen():
    modal True
    zorder 240
    ## 悬停中那一处的所见（底部脚注行）——屏内变量，⛔ 不写进 store
    default _hov = ""

    add "bg_estate_plan"
    ## 上下的暗色压条：让地名与脚注不压在节点上（宽度取画布实宽，⛔ 写死 1280）
    ## ⚠️ 2026-10-23 底线图后：压条透明度从 #00000099 收到 #00000066 —— 底图本身够暗，
    ##    99 会把平面图的楼板线整段糊掉；66 既压得住文字又留得住图。
    add Solid("#00000066") xysize (config.screen_width, 168) ypos 0
    add Solid("#00000066") xysize (config.screen_width, 118) ypos (config.screen_height - 118)

    ## ---- 预计算（Ren'Py 的 text 插值不认函数调用）----
    $ _here = estate_here
    $ _here_p = estate_place(_here)
    $ _here_name = _here_p.get("name", "")
    $ _here_desc = _here_p.get("desc", "")
    $ _can = estate_neighbors(_here)
    ## 可见集（同源卡片窗 earliest_day ＋ ESTATE_OFFCARD）驱动上屏：当前点必画
    $ _vis = estate_visible_places()
    $ _shown = [_pid for _pid in ESTATE_PLACES if (_pid in _vis or _pid == _here)]
    ## 时段：⛔ 只显示**时段名**（早／昼／黄昏／夜），⛔ 无「还剩 N 格」
    $ _now = estate_time_label()
    ## 底部脚注默认显示**当前地点**的所见；天黑时换成回头提示（⛔ 不写计数）
    $ _foot = _here_desc
    if not _foot:
        $ _foot = "（点一处地方，就往那边走。）"
    if estate_time_out():
        $ _foot = "（天已经黑透了。该回去了。）"

    ## ---- 顶部：当前所在地（⛔ 无分母、⛔ 无「已探索」）----
    text "（这栋房子，屋里屋外。）":
        xalign 0.5 ypos 16 size 22 color "#8d8474"

    text _here_name:
        xalign 0.5 ypos 48 size 38 color "#f0e0b0" bold True

    text "（眼下：%s。）" % _now:
        xalign 0.5 ypos 98 size 21 color "#b8ab90"

    ## ---- 层的标签：与底图楼板线同源（y 由 estate_floor_bands 算出，⛔ 写死）----
    ## 🔴🔴 position 属性的 float／int 语义陷阱（2026-10-23 真机实测，判据 35qh）：
    ##   Ren'Py 里 `xpos`/`ypos` 传 **float ⇒ 当作屏幕比例**（0.5＝居中）；
    ##   传 **int ⇒ 当作绝对像素**。而 `estate_map_x/y()` 与 `config.screen_width*0.045`
    ##   算出来**全是 float** ⇒ 若直接喂给 xpos/ypos，364.0 会被读成「364 倍屏高」
    ##   ⇒ 标签飞出画面，且 **lint 全绿、门禁全绿**（静态查不出），只有真机截图看得见。
    ##   ⇒ 绝对像素一律 `int(...)` 包一层。⛔ 别再"顺手"省掉这层转换。
    $ _band = estate_floor_bands()
    $ _lx = int(config.screen_width * 0.045)
    $ _rx = int(config.screen_width * 0.635)
    ## ⚠️ _band 的值已是**绝对像素**（见 estate_floor_bands 头注），⛔ 别再套 estate_map_y
    $ _ly2 = int(_band.get("2F", 300)) - 12
    $ _ly1 = int(_band.get("1F", 650)) - 12
    $ _lyb = int(_band.get("B1", 850)) - 12
    $ _lyo = int(_band.get("室外", 640)) - 12
    text "二 层":
        xpos _lx
        ypos _ly2
        size 26 color "#6f6757" bold True
    text "一 层":
        xpos _lx
        ypos _ly1
        size 26 color "#6f6757" bold True
    text "地 下":
        xpos _lx
        ypos _lyb
        size 26 color "#6f6757" bold True
    text "屋 外":
        xpos _rx
        ypos _lyo
        size 26 color "#6f6757" bold True

    ## ---- 地图区：房间框按**当前可见集**在屏上画（⛔ 底图不画，防提前揭示 C1）----
    ##   ⚠️ 必须先画框、再画图标（同一循环内先 add 框）——框在图标下层。
    for _pid in _shown:
        $ _bx = estate_map_room(_pid, _pid == _here)
        $ _bb = estate_map_room_bounds(_pid)
        add _bx:
            xpos int(_bb[0])
            ypos int(_bb[1])

    ## ---- 地图区：只有「当前／可去／来过」三类点会被画出来 ----
    for _pid in _shown:
        $ _p = estate_place(_pid)
        $ _px = estate_map_x(_p.get("x", 0.5))
        $ _py = estate_map_y(_p.get("y", 0.5))
        if _pid == _here:
            ## 当前所在地：大图标 ＋ 金框 ＋ 名字
            frame:
                xpos _px
                ypos _py
                xanchor 0.5
                yanchor 0.5
                padding (14, 10)
                background Solid("#b8924a26")
                vbox:
                    xalign 0.5
                    spacing 3
                    add estate_map_icon(_pid, 92)
                    text _p.get("name", ""):
                        xalign 0.5
                        size 24
                        color "#f5e6bb"
                        bold True
                    ## ── 地图入口：场景重看（推理逆向 · 三重编码 · P1）──
                    ##   当前地点有可重看场景才显示（⛔ 不显示「已解锁 N 处」——C3 零分母）。
                    ##   点「重看此处」→ 预选该 place → 打开三重编码屏（玩家再选 day/cast）。
                    if scene_index_has_place(_pid):
                        textbutton "重看此处":
                            xalign 0.5
                            text_size 16
                            text_color "#cdbfa0"
                            text_hover_color "#f3e2bc"
                            action Function(_scene_replay_from_map, _pid)
        elif _pid in _can:
            ## 可去的地方：图标可点（desc 走底部脚注，⛔ 不压在地图上）
            button:
                xpos _px
                ypos _py
                xanchor 0.5
                yanchor 0.5
                padding (12, 8)
                background None
                hover_background Solid("#b8924a2e")
                action Return("move:%s" % _pid)
                hovered SetScreenVariable("_hov", _p.get("desc", ""))
                unhovered SetScreenVariable("_hov", "")
                vbox:
                    xalign 0.5
                    spacing 3
                    add estate_map_icon(_pid, 74)
                    text _p.get("name", ""):
                        xalign 0.5
                        size 21
                        color "#d9c79c"
        else:
            ## 来过、但此刻走不过去：压暗的图标 ＋ 名字（⛔ 不可点、⛔ 不显示次数）
            vbox:
                xpos _px
                ypos _py
                xanchor 0.5
                yanchor 0.5
                spacing 3
                add estate_map_icon(_pid, 64, dim=0.42)
                text _p.get("name", ""):
                    xalign 0.5
                    size 19
                    color "#5c564c"

    ## ---- 底部脚注：默认提示；悬停某一处时换成那一处的所见（⛔ 不显示计数）----
    if _hov:
        text _hov:
            xalign 0.5 ypos 972 size 23 color "#cbbf9f"
    else:
        text _foot:
            xalign 0.5 ypos 972 size 22 color "#8d8474"

    ## ---- 底部操作 ----
    hbox:
        xalign 0.5 ypos 1022 spacing 40

        textbutton "（回屋里去。）":
            text_size 24 text_color "#807a70"
            action Return("end")
