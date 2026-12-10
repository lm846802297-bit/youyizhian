# ============================================================================
# screens/nohu_map_screen.rpy —— 《鸦》DLC（野户村）· 村庄地图屏
# ----------------------------------------------------------------------------
# 出处：docs/02_系统设计/鸦DLC_野户村篇_探索玩法设计方案_20261012.md §三·3.1
#
# 形态（主人 m13495 拍板「甲：点相邻节点移动」）：
#   · 全屏底图 ＋ 当前所在地标记 ＋ **只有相邻节点可点**（其余只留「来过」的暗记）
#   · ⛔ 不画几何连线（`Solid` 无法任意角度旋转、ATL `rotate` 增崩屏面）
#   · ⛔ 零分母：不显示「已去过 x/N」，去过的用一枚**压暗的节点图标**表示「来过」
#   · ⛔ 不写「某某在这里」（走过去才知道）
#
# ⚠️ 屏内两条已踩过的坑（判据见 skill renpy-dev-troubleshooting）：
#   ① ⛔ `text "[f()]"` 不成立（插值不认函数调用）⇒ 一律先 `$` 算好再插变量名
#   ② 节点坐标是**屏幕相对**的 0–1 ⇒ 必须直接挂在 screen 下，
#      ⛔ 不要包在带 yalign 的 frame 里（那样坐标会相对 frame，位置全错）
#
# ⚠️ 图标（2026-10-17 批 A）：12 个节点用 `images/ui/icon_nohu_<pid>.png`。
#   ① 素材是**金线稿 ＋ 纯黑底、无 alpha 通道**（实测 PNG color type=2／RGB）
#      ⇒ 直接 `add` 会在图上盖出黑方块。
#   ② 解法＝`blend="add"`（GL 加法混合：黑＝加 0 ⇒ 天然当透明；金线提亮）。
#      该模式是 Ren'Py 8 默认混合表内建（SDK `renpy/config.py:1681`
#      `gl_blend_func["add"] = (GL_FUNC_ADD, GL_ONE, GL_ONE, …)`）⇒ ⛔ 无需自定义。
#      ⚠️ 已排除的替代方案：`matrixcolor` 取 alpha＝R+G+B（**16 元素** `Matrix`；
#      ⛔ 不是过时的 20/25 元素 `im.matrix` 形式——传列表或 20 元素都抛异常）。
#      浅底实验室实测（`tools/_probe_map_icons.py`）：加法＝无残留方块；matrix 法
#      虽也能抠黑，但预乘语义会在图标周围留一层极淡的**亮色方雾** ⇒ 取加法。
#   ③ 缩放走 `Transform(…, xysize=(n, n))`（同 `screens.rpy` 既有图标写法），
#      ⛔ 不改素材、⛔ 不派生新图（那 12 张是美术方按清单交付的原件）。
#   ④ 尺寸实测（真机截图裁图放大，`tools/_crop_icon_probe.py`）：线稿由 1536px 缩到
#      **40px 时线宽不足一像素 ⇒ 几乎不可见**；现取 已去过 72／当前 96／可去 72。
#
# ⚠️ 点位与版面（2026-10-18 主人「位置的好像不对，优化一下UI」后重排）：
#   ① 坐标按底图地物重排（`tools/_probe_map_layout.py` 叠网格核对，`_probe_map_proposed.py`
#      出对照图）：千本家一系五点（千本家/后院/仓库/柿子树后的井/阁楼）收进画中真实
#      村舍群（旧值把后院/仓库/阁楼/井散到稻田与山脊上）；鹭之池落到西侧水田、
#      镜川落到村南水道、废屋/屋檐下的井落到村舍群东缘。
#   ② **图标中心**落在坐标上（原先把「图标＋名字」整块居中 ⇒ 视觉偏高半个卡片）；
#      名字只在图标下方一行 —— desc 与「（往这边走）」不再压在地图上，
#      改为**悬停时**在底部脚注行显示（屏内变量 `_hov`，⛔ 不落地、⛔ 不计数）。
#   ③ 贴边节点夹到 0.055–0.945（原 0.09 的节点卡片会被屏幕左缘裁掉一半）。
#   ④ 可达节点＝金色名字 ＋ 悬停底色；去过的＝压暗图标（无名字）⇒ 一眼分得开。
#
# 出口（必须存在，判据 35fm/check_modal_screen_return.py）：
#   `Return("move:<pid>")` / `Return("look:<pid>")` / `Return("rest")` / `Return("end")`
# ============================================================================


init python:
    ## 节点图标（黑底金线稿 ⇒ 加法混合抠黑，见文件头注②）
    ##   size：显示边长（像素）；dim>0 时同时压暗（去过的地方＝暗一档）
    def nohu_map_icon(pid, size, dim=0.0):
        _ic = Transform(
            "images/ui/icon_nohu_%s.png" % pid,
            xysize=(size, size),
            blend="add",
        )
        if dim:
            return Transform(_ic, matrixcolor=BrightnessMatrix(-dim))
        return _ic

    ## 横坐标夹到安全区：⛔ 防贴边节点被屏幕左右缘裁掉（屏幕相对 0–1）
    def nohu_map_x(v):
        return min(max(float(v), 0.055), 0.945)

    ## 地图屏时段氛围（2026-11-09 探索氛围差分方案 §2.2）
    ##   返回 (底图 image 名, 叠加色罩 RGBA hex 字符串)。
    ##   夜/黄昏切 bg_nohu_village_night 差分，早/昼用基础图；
    ##   色罩按方案 §2.2 查表（早极淡暖白／昼无色罩／黄昏暖橙／夜冷蓝）。
    def nohu_map_ambience():
        _t = getattr(store, "nohu_time", "早")
        if _t == "夜":
            return "bg_nohu_village_night", "#1a2a4a47"
        if _t == "黄昏":
            return "bg_nohu_village_night", "#c87a3a2e"
        if _t == "早":
            return "bg_nohu_village", "#fff4e00f"
        # 昼：无色罩
        return "bg_nohu_village", "#ffffff00"


screen nohu_map_screen():
    modal True
    zorder 240
    ## 悬停中那一处的所见（底部脚注行）——屏内变量，⛔ 不写进 store
    default _hov = ""

    ## 进屏 Ken Burns 整图缓推（2026-11-09 探索氛围差分方案 · A1）
    ##   底图＋色罩＋全部节点层进同一个 zoom 容器（整图动 ⇒ 节点与地物不错位）；
    ##   顶部日时栏/底部脚注/操作栏留容器外（UI 覆盖层不参与镜头）。
    ##   zoom 锚左上角（探针 _probe_zoom_anchor 实测该形态下 button 命中区跟随缩放，
    ##   不会点空）；从 zoom 1.04 缓收到 1.0，1.2s easein，动画结束节点精确归位。
    ##   ⛔ 只加镜头，不动节点坐标/出口/任何玩法语义。

    ## ---- 预计算：Ren'Py 的 text 插值不认函数调用（`[f()]` 会 NameError 挂死）----
    $ _here = nohu_here()
    $ _here_p = nohu_place(_here) or {}
    $ _can = nohu_neighbors(_here)
    $ _when_line = "%s · %s" % (nohu_day_label(), nohu_time_label())
    $ _here_line = "（眼下：%s）" % _here_p.get("name", "")
    $ _look_val = "look:%s" % _here

    ## ---- Ken Burns 容器：底图＋色罩＋节点图标层＋节点按钮层 ----
    fixed:
        at transform:
            zoom 1.04
            easein 1.2 zoom 1.0
        xysize (1920, 1080)
        add Solid("#241e17")

        $ _map_bg, _map_tint = nohu_map_ambience()
        add _map_bg
        add Solid(_map_tint)

        ## ---- 地图区：节点坐标相对整屏（0–1），纵向可用区 0.10–0.88 ----
        $ _ymap = 0.10
        $ _yspan = 0.78
        ## 图标半高（px ÷ 1080）：让**图标中心**落在坐标上
        $ _ih96 = 0.0445
        $ _ih72 = 0.0333

        ## 去过的地方：一枚压暗的节点图标（⛔ 不显示名字/次数/总数）
        ##   ⚠️ 同时又是「可去」的地方由下面的 button 画 ⇒ 这里跳过，免得同一处画两遍
        for _pid in (getattr(store, "nohu_visited", None) or []):
            if _pid != _here and _pid not in _can:
                $ _vp = nohu_place(_pid) or {}
                add nohu_map_icon(_pid, 72, dim=0.30):
                    xpos nohu_map_x(_vp.get("x", 0.5))
                    ypos (_ymap + _vp.get("y", 0.5) * _yspan)
                    xanchor 0.5
                    yanchor 0.5

        ## 当前所在地：图标 ＋ 金框名字（图标中心＝坐标点）
        if _here_p:
            vbox:
                xpos nohu_map_x(_here_p.get("x", 0.5))
                ypos (_ymap + _here_p.get("y", 0.5) * _yspan - _ih96)
                xanchor 0.5
                yanchor 0.0
                spacing 3

                add nohu_map_icon(_here, 96):
                    xalign 0.5

                text _here_p.get("name", ""):
                    xalign 0.5
                    size 20
                    color "#f0e0b0"
                    bold True

        ## 可去的地方：图标 ＋ 名字（desc 走底部脚注行，⛔ 不压在地图上）
        for _pid in _can:
            $ _p = nohu_place(_pid) or {}
            $ _px = nohu_map_x(_p.get("x", 0.5))
            $ _py = _ymap + _p.get("y", 0.5) * _yspan
            button:
                xpos _px
                ypos (_py - _ih72)
                xanchor 0.5
                yanchor 0.0
                xpadding 8
                ypadding 4
                background None
                hover_background Solid("#b8924a2e")
                action Return("move:%s" % _pid)
                hovered SetScreenVariable("_hov", _p.get("desc", ""))
                unhovered SetScreenVariable("_hov", "")

            vbox:
                spacing 3
                xalign 0.5

                add nohu_map_icon(_pid, 72):
                    xalign 0.5

                text _p.get("name", ""):
                    xalign 0.5
                    size 18
                    color "#e6d5ab"

    ## ---- 顶部：日与时段（UI 覆盖层，留容器外）----
    text _when_line:
        xalign 0.5 ypos 18 size 24 color "#e8dcc0"

    text _here_line:
        xalign 0.5 ypos 52 size 18 color "#b8ab90"

    ## ---- 底部脚注：默认提示；悬停某一处时换成那一处的所见（⛔ 不显示计数）----
    if _hov:
        text _hov:
            xalign 0.5 ypos 884 size 17 color "#cbbf9f"
    else:
        text "（点一处地方，就往那边走。）":
            xalign 0.5 ypos 884 size 16 color "#8d8474"

    ## ---- 底部操作（位置 950：最高节点图标下沿 ≈ y856、名字下沿 ≈ y884）----
    hbox:
        xalign 0.5 ypos 950 spacing 40

        textbutton "（在这里看看。）":
            text_size 19 text_color "#cfc3a8"
            action Return(_look_val)

        textbutton "（在这里等一会儿。）":
            text_size 19 text_color "#cfc3a8"
            action Return("rest")

        textbutton "（合上手帐。）":
            text_size 19 text_color "#807a70"
            ## 🆕 2026-11-15 二次确认下移到脚本层（nohu_loop 收到 "end" 后先 call screen confirm）。
            ##   ⛔ 不在屏内用 Confirm(..., Return("end"), None)：Confirm 在 yes action 恒 selected
            ##   （Return 恒 selected）时会跳过确认直接执行 ⇒ 确认屏永不弹、误触保护失效（§14 静默失败）。
            ##   这里只回传 "end" 意图，由脚本层拦一道确认（防误触整局重启）。
            action Return("end")

        textbutton "（鸦手账。）":
            text_size 19 text_color "#cfc3a8"
            action Show("nohu_bird_notebook_screen")

## ============================================================================
## 🆕 2026-11-15 「合上手帐」二次确认屏（防误触整局重启）
## ----------------------------------------------------------------------------
## 为什么单设一屏（⛔ 不复用 screens.rpy:2436 的 `confirm`／⛔ 不用 Confirm action）：
##   ① 地图屏是 renpy.call_screen 的宿主（nohu_loop 用 _nres = call_screen(nohu_map_screen)），
##      ⛔ 屏内不能 `call screen confirm`（call_screen 不可嵌套）。
##   ② `Confirm(..., Return("end"), None)` 的 __call__：`if get_selected(): run(yes)` 直接跑——
##      Return 恒 selected ⇒ 确认屏永不弹、误触保护完全失效（lint 全绿的静默失败，§14）。
##   ③ layout.yesno_screen 走 show_screen（非 call）＋restart_interaction，宿主屏内行为不确定。
## 本屏用 `call screen nohu_map_leave_confirm` 由脚本层调用，确定/取消/右键都干净 Return 布尔。
## 玩家面纪律：C4 确认文案不含「结局／路线／选项／DLC」出戏词；不剧透收束性质。
## ============================================================================
screen nohu_map_leave_confirm():
    modal True
    zorder 240
    style_prefix "confirm"

    add "gui/overlay/confirm.png"

    frame:
        vbox:
            xalign 0.5
            yalign 0.5
            spacing 45

            label _("（要合上手帐了吗？）"):
                style "confirm_prompt"
                xalign 0.5

            hbox:
                xalign 0.5
                spacing 150

                textbutton _("确定"):
                    action Return(True)
                textbutton _("取消"):
                    action Return(False)

    ## 右键＝取消（回地图，不离开）
    key "game_menu" action Return(False)
