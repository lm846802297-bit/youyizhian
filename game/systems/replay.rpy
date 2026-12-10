# ============================================================================
# systems/replay.rpy —— 结局视角回放引擎（P2 真相回放 · 方案 B）
# ----------------------------------------------------------------------------
# ★ 目的：通关后从结局画面点「证据回放」→ 进入 replay_screen，读
#   clue_order 顺序逐条复盘，每条线索下方追一行「结局视角批注」
#   （数据源：data/ending_replay.rpy ENDING_REPLAY_ANNOTATIONS）。
# ★ 承载：麻耶崩坏系「翻回去重读发现伏笔全是误导」的回顾性震撼——
#   信息没变，读法变了。
# ★ 入口：notebook.rpy ending_screen 的「〔证据回放〕」按钮（仅通关后可点）。
# ★ 纪律：
#   · 回放是纯读操作，不修改 collected / clue_order / timeline_marks；
#   · 批注走 ENDING_REPLAY_ANNOTATIONS 静态表，不动 runtime_annotations；
#   · 不碰 R 类判定链与 U11 公平性区；
#   · 不新增数据层（复用 clues.rpy CLUES + ending_replay.rpy 过滤表）。
# ★ init offset = -1：与其他系统同阶。
# ============================================================================
init offset = -1

init python:
    def _prepare_evidence_replay(ending_layer=None):
        if replay_layer(ending_layer) is None:
            return False
        # P4 挂点③：改写现有 R13 的标题与文字，保留原文信息、编号和持有状态。
        replace_clue("R13",
            title="（未署）",
            text="『——闭幕。』由他写下——拉上帷幕的人，即获得神的资格。这份手帐的每一个字，是谁写的？")
        return True

    def open_ending_evidence_replay(ending_layer=None):
        if _prepare_evidence_replay(ending_layer):
            # 保持调用中的结局屏，关掉回放后仍须由玩家选重试或结束。
            renpy.invoke_in_new_context(
                renpy.call_screen, "replay_screen", ending_layer=ending_layer)

    def open_replay_clue_graph():
        # 关闭线索图后回到原来的回放页。
        renpy.invoke_in_new_context(renpy.call_screen, "clue_graph_screen")


## ---- 入口 label ----
label replay_entry:
    # 保留旧脚本入口。结局屏按钮在独立交互中打开回放。
    if not _prepare_evidence_replay():
        return
    # [P4 挂点③ · M4 身份置换 · 结局后回放入口前 · 2026-09-16]
    #   依据：docs/01_剧本与改编/P4剧本挂点使用指南_20260916.md §四 候选③；
    #         design/Meta化转译设计_崩坏系_20260916.md §5.5 M4 模式；
    #         真相圣经 §1.7 悬置纪律（H27 不动）+ U11 公平性铁律（信息不删）。
    #   ⛔ 纪律（三条同时守住）：
    #     1) C.3b —— 只写追问不写结论；「（未署）」是现象层空位，不给名字
    #     2) E7 执笔者信息不删 —— R13 原文「由他写下——拉上帷幕的人，即获得神的资格」
    #        完整保留（L5 达成核心），M4 只改标题 + 追加一句追问
    #     3) R 类判定链不受影响 —— 只动 clue_meta 的 title/text，
    #        不改 category / cid / collected / clue_order；has("R13") 仍 True
    #   ⛔ 目标选 R13 而非 H27 的理由：H27 已挂 M2 追记（P4 挂点②），M4 会破坏悬置纪律；
    #     R13 是 L5 三钥匙之一，原文本已指向"执笔者"身份，M4 置换标题为「（未署）」
    #     是把这条线索从"现象"提升为"元信息"——正是「这份手帐，是谁写的？」的落点。
    #   ⛔ 幂等：覆写型（覆盖 title/text 同值），重复进入回放无副作用
    #   ⛔ 不设周目门控 —— M4 触发条件＝"通关后主动进入回放"，一周目通关后点回放
    #     即见（最佳 meta 冲击点）；与 P3-E ◆ 印记（二周目+被动提示）互补不冲突
    $ _ret = renpy.call_screen("replay_screen")
    return


## ---- 回放界面 ----
screen replay_screen(initial_idx=0, ending_layer=None):
    tag menu
    modal True

    # 初始化导航状态
    # ⛔ 2026-09-16 14:5x 加 initial_idx 参数：供截图探针 P4 q2 直达 R13（M4 置换目标）
    #   向后兼容：默认 0，与既有 call_screen("replay_screen") 无参调用行为一致。
    default idx = initial_idx
    $ _rl_layer = replay_layer(ending_layer)
    $ _rl_ids = replay_clue_ids(_rl_layer)
    $ _rl_total = len(_rl_ids)
    $ _rl_label = replay_filter(_rl_layer).get("label", "未知结局")

    add Solid("#060504cc")

    frame:
        xalign 0.5
        yalign 0.5
        xsize 1100
        ysize 720
        background "images/ui/ui_notebook_panel.png"

        vbox:
            spacing 12
            xoffset 36
            yoffset 28
            xsize 1028
            ysize 664

            # ── 标题栏 ──
            hbox:
                spacing 16
                text "证据回放" size 32:
                    color "#f3e2bc"
                text "·  [_rl_label]" size 26:
                    color "#8a8075"
                # 🔴 2026-10-10 修（宪法 C3 零分母）：原写
                #   `text "[idx + 1] / [_rl_total]"` —— x/N 计数 ＋ 序数暴露
                #   （§一·补2 b3.3 第①＋③类）。
                #   ⇒ 整行删除：`[_rl_label]` 已标明当前看的是哪条证据，
                #     翻页由既有「前／后」控件承担 ⇒ ⛔ 不缺信息。
                null width 80

            null height 4
            # 分隔线
            add Solid("#3a2a18"):
                xsize 1028
                ysize 2

            null height 12

            # ── 当前线索区 ──
            if _rl_total == 0:
                text "——还没有线索可回放。" size 24:
                    xalign 0.5
                    color "#6a6055"
            else:
                $ _cid = _rl_ids[idx]
                $ _info = store.clue_meta.get(_cid, {})
                $ _title = _info.get("title", _cid)
                $ _cat = _info.get("cat", "?")
                $ _text = _info.get("text", "")
                $ _ann = replay_annotation(_cid, _rl_layer)

                # 分类标签
                hbox:
                    spacing 10
                    $ _cat_label = "[" + _cat + "]"
                    text "{color=#8a7a5a}[_cat_label]{/color}" size 22:
                        color "#8a7a5a"
                    text "[_cid]" size 22:
                        color "#6a6055"

                # 标题
                text "[_title]" size 28:
                    color "#f3e2bc"

                # 原文（现象层）
                if _text:
                    text "[_text]" size 22:
                        color "#c8b898"
    
                null height 8

                # 结局视角批注（如有）
                if _ann:
                    # 分隔线（淡）
                    add Solid("#2a1a08"):
                        xsize 960
                        ysize 1
                    null height 6
                    text "[_ann]" size 24:
                        color "#d4b86a"
                        italic True
    
            # ── 底部导航 ──
            null height 20

            hbox:
                xalign 0.5
                spacing 40
                # ⛔ 2026-09-16 14:2x 真机抓 bug（P4 探针 q2 首次走通 replay_screen 底部导航）：
                #   ① Pass 在 8.5.3 未定义（NameError）→ 改 Null()
                #   ② 〈（U+3008 IDEOGRAPHIC LESS-THAN）被 lexer 当语法字符
                #      → SyntaxError: invalid character '〈'。
                #      原因：Ren'Py 的 .rpy lexer 对全角符号支持不完整；
                #      〈 恰在「可作 statement 前缀」的字符集里（与 > < 类同）。
                #      p5/p6 老探针从未走 replay_screen 底部导航，此坑潜伏至今。
                #      修法：改用 ASCII 连字符前缀，避免 lexer 陷阱。
                # ⛔ 2026-09-16 14:3x 三连坑（P4 探针 q2 首次走通 replay_screen 底部导航）：
                #   ① Pass 在 8.5.3 未定义（NameError）→ 改 Null()
                #   ② 〈（U+3008 IDEOGRAPHIC LESS-THAN）被 lexer 当语法字符
                #      → SyntaxError: invalid character '〈'（.rpy lexer 全角符号支持不完整）
                #   ③ [-- 序列被 text 解析器当变量前缀（[--x] = -x 语法）
                #      → NameError: name 'e'上一条'' is not defined。
                #      修法：textbutton 内容用双引号包裹，强制按字符串解析，
                #      避免 lexer 与 text 解析器的字符陷阱。
                textbutton "← 上一条":
                    action If(idx > 0,
                              SetScreenVariable("idx", idx - 1),
                              Null())
                    text_color "#a89878"
                textbutton "下一条 →":
                    action If(idx < _rl_total - 1,
                              SetScreenVariable("idx", idx + 1),
                              Null())
                    text_color "#a89878"
                # ⛔ 2026-09-16 14:4x 第四坑：
                #   "[合上]" 里的 [合上] 被 text 解析器当变量引用（Ren'Py text 语法 [var]）
                #   → NameError: name '合上' is not defined（中文字符不在 Python 合法 identifier 内）
                #   修法：去掉方括号，直接用纯文本（与"← 上一条" / "下一条 →" 同风格）
                textbutton "线索图":
                    action Function(open_replay_clue_graph)
                    text_color "#a89878"
                textbutton "合上":
                    action Return()
                    text_color "#a89878"


## ===========================================================================
## 复盘线索图（2026-09-17 · P1 v1 · C-3 裁定：只进复盘模式）
## ---------------------------------------------------------------------------
## ★ 节点 = 已收集 H 类（get_visible_relations；**无层过滤**——2026-09-18 裁定删除空转的
##   layer 闸门，见 notebook.rpy get_visible_relations 头注；连接线不构成剧透）；
##   边 = data/clue_relations.rpy CLUE_RELATIONS（H↔H 无向）。
## ★ 交互 v1：viewport 拖动平移（drag_scrolling）· 节点点击看详情（title/text/关联）。
##   ⛔ 缩放（zoom）列为 v2——8.5.3 的 transform zoom 与命中坐标换算有坑，v1 不做；
##   椭圆布局 32 节点 1200×660 画布，拖动即可看全。
## ★ 纪律：只读（不写 collected/clue_order/timeline_marks）；R/U 不设节点；
##   不显示计数/数字分母（神秘感守则）。
## ============================================================================

## ---- 布局与边几何（init 期一次定义）----
init python:
    import math

    def _graph_probe_active():
        """线索图探针门控：env `YYZA_GRAPH_PROBE` 或 flag 文件（tools/_graph_probe.flag）。
        生产环境两者皆无 → False，零副作用（与 _nb_probe 同款纪律）。"""
        import os
        if os.environ.get("YYZA_GRAPH_PROBE"):
            return True
        # ⚠ 2026-10-11 实测修正：basedir=项目根，flag 在 `..\tools`（原 `..\..\tools` 指向桌面根、恒不命中）
        flag = os.path.join(renpy.config.basedir, "..", "tools", "_graph_probe.flag")
        if os.path.exists(flag):
            return True
        # 2026-10-11 补（路线B · 族模式）：与 _mr/_search/_voice 探针一致的门控留痕日志；
        # 依赖同轮重建的 _graph_probe.rpy 提供 _gp_log。
        try:
            _gp_log("GRAPH_PROBE 未启用 → 整段惰性（0 副作用）")
        except Exception:
            pass
        return False

    def _graph_probe_shot_path():
        import os
        # 2026-10-11 同 `_graph_probe_active` 修正：basedir=项目根 ⇒ tools 在其上一级
        return os.path.join(renpy.config.basedir, "..", "tools", "_shot_graph.png")

    def _ellipse_perimeter(rx, ry):
        """Ramanujan 近似（自适应布局判断单环容量用）。"""
        h = ((rx - ry) ** 2) / float((rx + ry) ** 2) if (rx + ry) else 0.0
        return math.pi * (rx + ry) * (1.0 + 3.0 * h / (10.0 + math.sqrt(4.0 - 3.0 * h)))

    def clue_graph_layout():
        """自适应环形布局：全部已收集 H 节点 + 两端都在图内的边。

        🔴 布局策略（09-17 v2 定稿，取代「放大画布」方案）：
          不放大画布，而是**在视口尺寸内自适应加环**——曾把 >14 节点改成
          2400×1300 画布 + 双环，结果画布超出视口（1768×834），初始视野里
          选中的节点被裁在框外，必须先拖才看得到。改为：
            · n ≤ 14 → 单环 (560,300)（＝原视觉，零回归）
            · n >  14 → 外环放大到 (700,380) 上限，装不下就按 0.72 递减加环；
              各环周长 ÷ 该环节点数 ≥ 150px 才算「装得下」（节点框宽 132）
          实测：20 节点 → 单环 (700,380)；33 节点 → 4 环，全部落在 1700×900 内
        """
        nodes = get_visible_relations()
        n = len(nodes)  # 空线索不硬造节点（否则下面访问 nodes[0] 越界）；n=0 走空布局

        def pack(max_rx, max_ry, max_rings):
            """首个满足「周长÷该环节点数 ≥ 150px」的环配置；都不满足则给最密的那套。"""
            best = None
            for R in range(1, max_rings + 1):
                rings = [(int(max_rx * (0.72 ** k)), int(max_ry * (0.72 ** k)))
                         for k in range(R)]
                base = n // R
                counts = [base + (1 if i < n % R else 0) for i in range(R)]
                good = True
                for (rx, ry), c in zip(rings, counts):
                    if c > 1 and _ellipse_perimeter(rx, ry) / c < 150.0:
                        good = False
                        break
                if good:
                    return rings, counts
                best = (rings, counts)
            return best

        # 画布尺寸 **严格等于视口内容区**（1768×834）——曾取 1700×900，两个毛病：
        #   · 高 900 > 视口 834 → 底部 66px 永远看不到（底部节点被裁）；
        #   · 宽 1700 < 视口 1768 → 右侧露 68px 底条（画布渐变压不住）。
        # 又试过给 fixed 加 yoffset 预平移视野——**无效**：Viewport 直接渲染子节点，
        # 不吃子节点的 xoffset/yoffset 属性（2026-09-17 实测）。
        # 最终方案＝布局自身保证装得下：中心取视口正中，外环上限 700×380
        # （884±766 = 118..1650 ⊂ [0,1768]；417±410 = 7..827 ⊂ [0,834]）。
        cx, cy = 884, 417
        size = (1768, 834)
        if n <= 14:
            rings, counts = [(560, 300)], [n]
        else:
            rings, counts = pack(700, 380, 8)

        groups, i0 = [], 0
        for c in counts:
            groups.append(list(range(i0, i0 + c)))
            i0 += c

        pos = {}
        for ri, idxs in enumerate(groups):
            rx, ry = rings[ri]
            k = max(len(idxs), 1)
            off = 0.0 if ri == 0 else 0.5 / k
            for j, i in enumerate(idxs):
                ang = 2.0 * math.pi * (j / float(k) + off) - math.pi / 2.0
                # 🔴 坐标必须取 int（2026-09-17 真机实测，lint 查不出）：Ren'Py 把**浮点**
                #   位置值当「可用空间的比例」解释——`830 + 560*cos` 得 830.0 会被算成
                #   830 倍屏宽，节点全部飞出屏幕且不报错（对照：同位置 int 字面量正常、
                #   float 字面量 400.0 亦不渲染）。故一律 round→int。
                pos[nodes[i]["cid"]] = (int(round(cx + rx * math.cos(ang))),
                                        int(round(cy + ry * math.sin(ang))))

        # 边：CLUE_RELATIONS 无向去重；两端都要在图内（未收集的线索不连线）
        edges = []
        seen = set()
        for a, lst in CLUE_RELATIONS.items():
            for b in lst:
                if a not in pos or b not in pos:
                    continue
                key = (a, b) if a <= b else (b, a)
                if key in seen:
                    continue
                seen.add(key)
                pa, pb = pos[a], pos[b]
                edges.append((
                    a, b,
                    (pa[0] + pb[0]) // 2, (pa[1] + pb[1]) // 2,
                    int(round(math.hypot(pb[0] - pa[0], pb[1] - pa[1]))),
                    math.degrees(math.atan2(pb[1] - pa[1], pb[0] - pa[0])),
                ))
        # 图上实际出现的案件日（供图例只列相关的日，而非无脑铺 10 个）
        days = sorted({CLUE_DAYS[nodes[i]["cid"]] for i in range(n)
                       if nodes[i]["cid"] in CLUE_DAYS})
        return {"nodes": nodes, "pos": pos, "edges": edges, "days": days,
                "rings": rings, "center": (cx, cy), "size": size}

    def graph_center_pan(adjx, adjy, px, py, zoom, vw, vh, cw, ch):
        """把视野居中到 child 坐标 (px, py)。

        为什么需要：放大后 Viewport 的滚动量是「内容像素」，初始 0 会导致视野停在
        **内容左上角**（2026-09-17 实测：1.6× 时 H02 等右侧节点全在屏外）。
        范围自算（内容×缩放 − 视口）而不是读 adjustment.range——后者要等 render
        才写入，构建期是初值 1。zoom=1.0 时范围 0 → 本调用等价于不动 ✓。
        """
        try:
            rx = max(0, int(cw * zoom) - vw)
            ry = max(0, int(ch * zoom) - vh)
            adjx.change(min(max(0, int(px * zoom) - vw // 2), rx))
            adjy.change(min(max(0, int(py * zoom) - vh // 2), ry))
        except Exception:
            pass

    def graph_new_adjustments():
        """自持滚动调整量注入 viewport（Viewport.__init__ 明确接受自定义 xadjustment）。

        为什么要自己持有：**引擎的拖拽惯性是挂在 adjustment 上的**——
        松手时 Viewport 调 `adjustment.inertia(v0, config.viewport_inertia_time_constant, st)`
        做指数衰减滑行（`renpy.config.viewport_inertia_amplitude` 默认 20.0 即开启，
        见 display/viewport.py:391-424）。自持后还能把 range/value 打进探针日志，
        用于确认「缩放后确实产生了可拖拽余量」＝惯性可达。
        """
        return (renpy.display.behavior.Adjustment(1, 0),
                renpy.display.behavior.Adjustment(1, 0))

    def graph_step_sel(nodes, cur, delta):
        """键盘 ←/→ 切换选中节点（按环序步进，回绕）。无可选时返回 None。"""
        ids = [d["cid"] for d in nodes]
        if not ids:
            return None
        if cur not in ids:
            return ids[0]
        return ids[(ids.index(cur) + delta) % len(ids)]

    # ---- 关联邻接（CLUE_RELATIONS 是「无向语义、有向存储」，此处双向合并）----
    CLUE_ADJ = {}
    for _a, _lst in CLUE_RELATIONS.items():
        for _b in _lst:
            CLUE_ADJ.setdefault(_a, set()).add(_b)
            CLUE_ADJ.setdefault(_b, set()).add(_a)

    def clue_focus_levels(focus, pos):
        """聚焦层级：{cid: 0/1/2/3} —— 0 焦点 / 1 直接关联 / 2 间接关联 / 3 无关。

        焦点无效（None 或不在图内）→ 返回 {}，调用方视作「无聚焦」（全图正常亮度）。
        只走 CLUE_RELATIONS 的硬关联边（物证／同案／同一人），不做任何归因推断。
        """
        if focus is None or focus not in pos:
            return {}
        lv = {focus: 0}
        for c in CLUE_ADJ.get(focus, ()):
            if c in pos:
                lv[c] = 1
        for c in list(lv):
            if lv[c] != 1:
                continue
            for d in CLUE_ADJ.get(c, ()):
                if d in pos and d not in lv:
                    lv[d] = 2
        for cid in pos:
            lv.setdefault(cid, 3)
        return lv

    def graph_step_adj(nodes, cur, delta):
        """键盘 ↑/↓：**沿关联链路行走**——从当前位置按环序向前/后找第一个相邻线索。

        无相邻（或不在图内）则原地不动；用于顺着一条线索链在图上跳。
        """
        ids = [d["cid"] for d in nodes]
        if not ids:
            return cur
        if cur not in ids:
            return ids[0]
        i = ids.index(cur)
        n = len(ids)
        for k in range(1, n):
            j = (i + delta * k) % n
            if ids[j] in CLUE_ADJ.get(cur, ()):
                return ids[j]
        return cur


## ---- 线索图动效（09-17 精修 v2：呼吸光晕 / 金尘 / 流动光点 / 自转罗盘环）----
## ⚠️ ATL 参数位置一律由调用方传 int（浮点位置＝比例，见 clue_graph_layout 注释）
transform graph_halo_pulse(hx, hy):
    anchor (0.5, 0.5)
    pos (hx, hy)
    alpha 0.34
    linear 2.4 alpha 0.66
    linear 2.4 alpha 0.34
    repeat

transform graph_dust(dx, dy, dly):
    pos (dx, dy)
    alpha 0.0
    pause dly
    linear 3.4 alpha 0.50
    linear 4.6 alpha 0.0
    repeat

# 焦点连线的「逐条点亮」入场：焦点变化 → 热边按序号错相亮起（读作「线索一条条接通」）
# ⚠️ 缩放用 xzoom（不用 size）——ATL 里 size 属性行为不如 zoom 系直白
transform graph_edge_ignite(delay, target, mx, my, xz, ang):
    anchor (0.5, 0.5)
    pos (mx, my)
    xzoom xz
    rotate ang
    alpha 0.0
    pause delay
    linear 0.30 alpha target

# 沿边游走的「线索」光点：从 a 端走到 b 端，两端被节点框盖住 → 像线索在两端之间流动
# peak＝亮度峰值（v3：按聚焦层级给，让无关链路的光点也一起退到背景）
transform graph_flow(fx, fy, tx, ty, dur, delay, peak=0.80):
    pos (fx, fy)
    alpha 0.0
    pause delay
    alpha peak
    linear dur pos (tx, ty)
    alpha 0.0
    pause 0.45
    repeat

# 选中节点外的自转罗盘环：导轨资产自带 8 向刻度，旋转才看得出来
# （xzoom/yzoom 0.152 → 1024×0.152 ≈ 156px，略大于 132 宽的节点框）
transform graph_sel_dial(sx, sy):
    anchor (0.5, 0.5)
    pos (sx, sy)
    xzoom 0.152
    yzoom 0.152
    alpha 0.52
    rotate 0
    linear 14.0 rotate 360
    repeat



## ---- 入口 label（replay_screen「线索图」按钮跳入）----
label clue_graph_entry:
    # 复盘线索图（v1）：模态图屏，Return 回到回放。
    call screen clue_graph_screen
    return


## ---- 线索图屏 ----
screen clue_graph_screen():
    tag menu
    modal True

    default _graph = clue_graph_layout()
    # 默认选中：生产为 None；探针可预置 store._graph_probe_sel（如 "H01"）验证高亮
    default _sel = getattr(store, "_graph_probe_sel", None)
    # 悬停节点：不点选即可预览其全部关联（与 _sel 分离，避免「光晕跟着鼠标跑」的歧义）
    default _hov = None
    # 缩放（v4）：1.0＝整幅适配；放大后 viewport 产生可拖余量 → 引擎原生惯性/阻尼生效
    default _zoom = getattr(store, "_graph_probe_zoom", 1.0)
    # 自持滚动调整量（惯性挂在它身上；同时便于探针核对 range）
    # ⚠️ SL2 的 default 不支持元组解包 → 只能分两行取
    default _adjx = graph_new_adjustments()[0]
    default _adjy = graph_new_adjustments()[1]

    $ _gw, _gh = _graph["size"]
    $ _gw_z, _gh_z = int(_gw * _zoom), int(_gh * _zoom)
    # 视口内容区（与下方 viewport 的 xsize/ysize 一致）
    $ _vpw, _vph = 1768, 834
    # 打开时与每次缩放后把视野居中；锚点优先取**焦点节点**（放大后仍盯住当前线索），
    # 无焦点才用画布中心。_need_center 只在「刚打开/刚缩放」为真 → 那个 timer 只在
    # 这些时刻存在，静止时不常驻（避免周期性重建打断 ATL 动画）
    default _need_center = True
    $ _cx, _cy = _graph["center"]
    $ _nodes = _graph["nodes"]
    $ _pos = _graph["pos"]
    # 焦点＝悬停优先；无悬停时用选中（连线高亮 / 关联高亮都看它）
    $ _focus = _hov if _hov is not None else _sel
    # 🔴 v3 聚焦层级：0 焦点 / 1 直接关联 / 2 间接关联 / 3 无关；空 dict＝无聚焦（全图正常亮度）
    $ _lv = clue_focus_levels(_focus, _pos)
    # 视野居中的锚点（须在 _pos/_focus 之后算）：优先焦点节点，否则画布中心
    $ _ctr = _pos.get(_focus, (_gw // 2, _gh // 2))
    if _need_center:
        timer 0.12 action [Function(graph_center_pan, _adjx, _adjy,
                                    _ctr[0], _ctr[1], _zoom,
                                    _vpw, _vph, _gw, _gh),
                           SetScreenVariable("_need_center", False)]

    # 探针钩子（门控关闭时零副作用）：1.0s 后截图并自动返回
    $ _gp = _graph_probe_active()
    if _gp:
        # 布局 + 聚焦层级诊断（供 tools/_verify_graph_layout.py 核对；生产不执行）
        $ _gp_log("layout: n={} rings={} size={} center={} pos={}".format(
            len(_nodes), _graph["rings"], _graph["size"], _graph["center"],
            sorted(_pos.items())))
        $ _gp_log("focus: sel={} hov={} lv={}".format(_sel, _hov, sorted(_lv.items())))
        # 按日着色链路核对：节点 → 案件日 → 实际使用的资产文件名
        $ _gp_log("daycheck: H52→{} file={} | H01→{} file={}".format(
            CLUE_DAYS.get("H52"),
            "d{}".format(CLUE_DAYS.get("H52")) if CLUE_DAYS.get("H52") is not None else "x",
            CLUE_DAYS.get("H01"),
            "d{}".format(CLUE_DAYS.get("H01")) if CLUE_DAYS.get("H01") is not None else "x"))
        # 缩放 × 可拖余量：放在**渲染之后**读（range 由 Viewport.update_offsets 在 render 时写入）
        timer 0.6 action Function(_gp_pan_note, _adjx, _adjy, _zoom)
        timer 1.0 action [Function(renpy.screenshot, _graph_probe_shot_path()), Return()]

    # 键盘：ESC 合上 / ←→ 按环序切换选中 / ↑↓ 沿关联链路行走（⛔ 不写计数，只移动焦点）
    key "K_ESCAPE" action Return()
    key "K_LEFT" action SetScreenVariable("_sel", graph_step_sel(_nodes, _sel, -1))
    key "K_RIGHT" action SetScreenVariable("_sel", graph_step_sel(_nodes, _sel, 1))
    key "K_UP" action SetScreenVariable("_sel", graph_step_adj(_nodes, _focus, -1))
    key "K_DOWN" action SetScreenVariable("_sel", graph_step_adj(_nodes, _focus, 1))
    # 缩放：-／= 步进、0 复位、滚轮缩放（viewport 自身的 mousewheel 已关，避免抢事件）
    # 每次缩放都置 _need_center → 视野重新居中（否则放大后停在内容左上角）
    key "K_MINUS" action [SetScreenVariable("_zoom", max(0.75, round(_zoom - 0.15, 2))), SetScreenVariable("_need_center", True)]
    key "K_EQUALS" action [SetScreenVariable("_zoom", min(2.4, round(_zoom + 0.15, 2))), SetScreenVariable("_need_center", True)]
    key "K_0" action [SetScreenVariable("_zoom", 1.0), SetScreenVariable("_need_center", True)]
    key "viewport_wheeldown" action [SetScreenVariable("_zoom", max(0.75, round(_zoom - 0.15, 2))), SetScreenVariable("_need_center", True)]
    key "viewport_wheelup" action [SetScreenVariable("_zoom", min(2.4, round(_zoom + 0.15, 2))), SetScreenVariable("_need_center", True)]

    # 底：压暗当前场景，让线索图独占视线
    add Solid("#040302ee")

    # ── 标题栏（饰线 + 标题 + 提示）──
    #    ⚠️ 勿用 ui_orn_flourish(_r).png —— 那是实心大色块，1:1 贴上来是两块难看的
    #       米色梯形（2026-09-17 实测）；标题饰线改自绘 ui_graph_rule.png
    add "images/ui/ui_graph_rule.png" at Transform(xpos=500, ypos=50)
    text "线 索 图 · 复 盘":
        size 33
        xalign 0.5
        ypos 8
        color "#f3e2bc"
        outlines [(2, "#2a1d0a99", 0, 0)]
    text "点选可见关联链路　｜　← → 换线索　↑ ↓ 沿链路走　｜　拖拽平移（松手有惯性）　｜　－ = 缩放　｜　ESC 合上":
        size 15
        xalign 0.5
        ypos 70
        color "#8a8075"

    text "缩放 " + ("%.2f" % _zoom).rstrip("0").rstrip(".") + "×":
        xpos 1600
        ypos 42
        size 15
        color "#8a8075"

    # ── 画布框（四角饰纹固定不随拖拽移动，作出「画框」感）──
    add "images/ui/ui_orn_corner_ul.png" at Transform(xpos=40, ypos=96, alpha=0.52)
    add "images/ui/ui_orn_corner_ur.png" at Transform(xpos=1680, ypos=96, alpha=0.52)
    add "images/ui/ui_orn_corner_dl.png" at Transform(xpos=40, ypos=802, alpha=0.52)
    add "images/ui/ui_orn_corner_dr.png" at Transform(xpos=1680, ypos=802, alpha=0.52)

    frame:
        xpos 40
        ypos 96
        xsize 1780
        ysize 846
        background Solid("#070604")
        viewport:
            id "graph_vp"
            xadjustment _adjx
            yadjustment _adjy
            draggable True
            mousewheel False
            child_size (_gw_z, _gh_z)
            # frame 样式自带 6px padding → 内容区 = 1780-12 × 846-12，viewport 取等值防溢出
            xsize 1768
            ysize 834
            fixed:
                xsize _gw
                ysize _gh
                # 🔴 zoom 的命中换算已核（display/transform.py:1095 `event` 里
                #    `cx, cy = self.forward.transform(cx, cy)`——把屏幕坐标反变换回子坐标
                #    再转发，故缩放/旋转后按钮照样点得中，无需手工换算）
                at Transform(zoom=_zoom)
                # ① 画布底：细网格 + 颗粒 + 外缘压暗（拉伸到 child 尺寸；导轨/徽记已拆出）
                #    （资产由 tools/gen_graph_ui_assets.py 生成，勿手改 PNG）
                add "images/ui/ui_graph_canvas.png" at Transform(size=(_gw, _gh))

                # ② 环形导轨：按布局 rings 动态摆放（>14 节点双环时自动跟随）
                for _rx, _ry in _graph["rings"]:
                    add "images/ui/ui_graph_ring.png" at Transform(anchor=(0.5, 0.5), pos=(_cx, _cy), size=(2 * _rx, 2 * _ry), alpha=0.95)

                # ③ 中心徽记
                add "images/ui/ui_graph_emblem.png" at Transform(anchor=(0.5, 0.5), pos=(_cx, _cy))

                # ④ 金尘（按 child 尺寸比例布点，随画布缩放）
                add "images/ui/ui_particle_gold_2.png" at graph_dust(int(_gw * 0.147), int(_gh * 0.200), 0.0)
                add "images/ui/ui_particle_gold_3.png" at graph_dust(int(_gw * 0.835), int(_gh * 0.256), 1.1)
                add "images/ui/ui_particle_gold_1.png" at graph_dust(int(_gw * 0.194), int(_gh * 0.767), 2.2)
                add "images/ui/ui_particle_gold_2.png" at graph_dust(int(_gw * 0.794), int(_gh * 0.711), 3.0)
                add "images/ui/ui_particle_gold_3.png" at graph_dust(int(_gw * 0.412), int(_gh * 0.144), 4.1)
                add "images/ui/ui_particle_gold_1.png" at graph_dust(int(_gw * 0.518), int(_gh * 0.889), 5.2)
                add "images/ui/ui_particle_gold_2.png" at graph_dust(int(_gw * 0.676), int(_gh * 0.478), 2.7)

                # ⑤ 连线（画在节点下层）
                #    🔴 位置/尺寸一律 int；rotate 用 float（角度非位置，不受比例规则影响）
                #    v3：边的层级＝两端较近者的层级（0 焦点边 / 1 一跳边 / 2 二跳边 / 3 无关）
                #    _ig＝热边序号，用于「逐条点亮」的错相延迟
                $ _ig = 0
                for _ea, _eb, _mx, _my, _ln, _ang in _graph["edges"]:
                    $ _el = min(_lv.get(_ea, 3), _lv.get(_eb, 3)) if _lv else -1
                    $ _hot = (_el == 0)
                    $ _e_al = ({0: 0.95, 1: 0.62, 2: 0.30, 3: 0.13}.get(_el, 0.52) if _lv
                               else (0.52 if _ln <= 420 else max(0.16, 0.52 * 420.0 / _ln)))
                    if _hot:
                        # 焦点连线：逐条点亮（0.09s 一档，序号 _ig 只在热边间递增）
                        $ _e_xz = _ln / 320.0
                        add "images/ui/ui_graph_edge_sel.png" at graph_edge_ignite(0.09 * _ig, 0.95, _mx, _my, _e_xz, _ang)
                        $ _ig = _ig + 1
                    else:
                        add "images/ui/ui_graph_edge.png" at Transform(anchor=(0.5, 0.5), pos=(_mx, _my), size=(_ln, 12), rotate=_ang, alpha=_e_al)

                # ⑥ 流动光点：每条边一颗，沿边游走（两端被节点框盖住 → 「线索在流动」）
                #    时长随边长伸缩，delay 按序号错相位，避免所有边同时闪；亮度随层级衰减
                for _ei, _e in enumerate(_graph["edges"]):
                    $ _fa = _pos[_e[0]]
                    $ _fb = _pos[_e[1]]
                    $ _pk = ({0: 0.85, 1: 0.58, 2: 0.30, 3: 0.12}.get(min(_lv.get(_e[0], 3), _lv.get(_e[1], 3)), 0.80) if _lv else 0.80)
                    add "images/ui/ui_particle_gold_1.png" at graph_flow(_fa[0], _fa[1], _fb[0], _fb[1], max(1.3, _e[4] / 240.0), 0.42 * (_ei % 5), _pk)

                # ⑦ 选中：呼吸光晕 + 自转罗盘环（压在所有节点之下）
                if _sel is not None and _sel in _pos:
                    $ _hx, _hy = _pos[_sel]
                    add "images/ui/ui_graph_halo.png" at graph_halo_pulse(_hx, _hy)
                    add "images/ui/ui_graph_ring.png" at graph_sel_dial(_hx, _hy)

                # ⑧ 节点
                #    🔴 8.5.3 两个实测坑（lint 全绿但真机不显示）：
                #      · 坐标必须是 int——浮点位置被当「比例」解释 → 全部飞出屏幕
                #      · 状态背景勿在 button 块内用 if/elif 逐条赋 background
                #        （实测整个 button 不渲染）→ Python 侧选好 _node_bg 单次赋值
                for _nd in _nodes:
                    $ _cid = _nd["cid"]
                    $ _px, _py = _pos[_cid]
                    $ _is_sel = (_sel == _cid)
                    $ _is_hov = (_hov == _cid)
                    # v3 聚焦层级：-1＝无聚焦（全图正常）／0 焦点／1 直接关联／2 间接／3 无关
                    $ _lvl = _lv.get(_cid, 3) if _lv else -1
                    # 节点标题转义（当前 CLUES 无 `[`/`{`，防御性处理）
                    $ _nt = _nd["title"].replace("[", "[[").replace("{", "{{")
                    # 节点底：**色相＝案件日**（CLUE_DAYS，来自 data/clue_days.rpy），
                    # **明度/描边＝状态**（idle/rel/sel）——两个维度分离，互不遮蔽。
                    # 未登记天数的线索（如尚未挂点的 H52）回落中性暗金资产。
                    $ _day = CLUE_DAYS.get(_cid)
                    $ _st = "sel" if _is_sel else ("rel" if _lvl in (0, 1) else "idle")
                    $ _node_bg = Frame("images/ui/ui_graph_node_{}.png".format(
                        "{}_{}".format("d{}".format(_day), _st) if _day is not None else _st),
                        16, 16, 16, 16)
                    # 层级 → 整体透明度 / 文字色（无关节点退到背景，链路浮出来）
                    $ _node_a = {0: 1.0, 1: 1.0, 2: 0.62, 3: 0.30}.get(_lvl, 1.0)
                    $ _nt_col = ("#fff2d6" if (_is_sel or _is_hov) else
                                 ("#ded0b2" if _lvl in (-1, 1) else
                                  ("#9a8b74" if _lvl == 2 else "#6d6355")))
                    button:
                        xpos _px - 66
                        ypos _py - 30
                        xsize 132
                        ysize 60
                        background Transform(_node_bg, alpha=_node_a)
                        hover_background Frame("images/ui/ui_graph_node_sel.png", 16, 16, 16, 16)
                        action SetScreenVariable("_sel", _cid)
                        hovered SetScreenVariable("_hov", _cid)
                        unhovered SetScreenVariable("_hov", None)
                        text _nt:
                            size 14
                            xalign 0.5
                            yalign 0.5
                            color _nt_col

    # ── 图例（左下，画布框下方）──
    hbox:
        xpos 62
        ypos 1006
        spacing 10
        text "■":
            size 15
            color "#ffd778"
        text "选中":
            size 14
            color "#7d7365"
        text "　■":
            size 15
            color "#d4b86a"
        text "关联":
            size 14
            color "#7d7365"
        text "　■":
            size 15
            color "#6b6152"
        text "其他":
            size 14
            color "#7d7365"
        text "　·　":
            size 14
            color "#5f564a"
        text "连线＝物证／同案关联　·　聚焦后：亮＝直接关联／中＝间接／暗＝无关":
            size 14
            color "#7d7365"

    # ── 图例·案件日色（只列图上实际出现的日；色源＝data/clue_days.rpy）──
    hbox:
        xpos 62
        ypos 1032
        spacing 6
        text "案件日":
            size 13
            color "#5f564a"
        for _d in _graph["days"]:
            text "■":
                size 14
                color CLUE_DAY_COLORS.get(_d, "#8a7a52")
            text CLUE_DAY_LABEL.get(_d, str(_d)):
                size 13
                color "#8a8075"
            text " ":
                size 13

    # ── 详情框（右下；选中节点时显示）──
    if _sel:
        $ _m = clue_meta.get(_sel, {})
        $ _rel = CLUE_RELATIONS.get(_sel, [])
        # 🔴 8.5.3 坑（2026-09-17 实测 NameError: name 'H' is not defined）：
        #   text 里的 ASCII `[` 是插值起始符，`"[H] "` 会去求值变量 H → 当场抛异常
        #   并挂住错误屏（进程不退出）。分类括注改全角【】，正文一律转义 `[`/`{`
        #   （`[[`→`[`、`{{`→`{`），对今后含括号的线索文本免疫。
        $ _lab = "【" + _m.get("category", "H") + "】" + _m.get("title", _sel).replace("[", "[[").replace("{", "{{")
        $ _body = _m.get("text", "").replace("[", "[[").replace("{", "{{")
        frame:
            xalign 1.0
            yalign 1.0
            xoffset -46
            yoffset -84
            xsize 470
            # 九宫格边界 (20, 52, 20, 24)：上边 52px 原样保留 → 面板顶部金线不被拉伸
            background Frame("images/ui/ui_graph_detail.png", 20, 52, 20, 24)
            padding (26, 62, 26, 22)
            vbox:
                spacing 9
                text _lab:
                    size 21
                    color "#ffd778"
                text _body:
                    size 16
                    color "#c8b898"
                if _rel:
                    text "关联线索":
                        size 13
                        color "#7d7365"
                    text " · ".join(_rel):
                        size 15
                        color "#d4b86a"

    # ── 合上（右上角，避开底部快捷菜单）──
    textbutton "合 上":
        xpos 1744
        ypos 34
        xsize 132
        ysize 52
        background Frame("images/ui/ui_graph_node_idle.png", 16, 16, 16, 16)
        hover_background Frame("images/ui/ui_graph_node_sel.png", 16, 16, 16, 16)
        text_size 18
        text_color "#cbb994"
        text_hover_color "#ffd778"
        action Return()
