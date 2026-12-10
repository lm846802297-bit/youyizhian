# -*- coding: utf-8 -*-
# ============================================================================
# screens/estate_scene_screen.rpy —— 苍鸦城馆内「地点场景」屏（探索玩法 · 第 5 件套）
# ----------------------------------------------------------------------------
# 出处：主人 m00001「建议把探索做成跟鸦一样，有地图，有图标，点图标到场景后显示
#       bg，再显示在场的人物立绘，点击人物立绘可以和人物对话」
#   形态原型＝`screens/nohu_scene_screen.rpy`（鸦 DLC 地点场景屏：底图＋热点＋离开）
#   增量＝**在场人物立绘**与「点立绘说话」——鸦的场景屏没有这一层，本屏是主体新增。
#
# 分工（⛔ 屏里不写规则、不写数据）：
#   · 底图 ⇒ `systems/estate_scene.rpy:estate_scene_bg()`（二周目异变同源 get_week2_bg）
#   · 在场立绘 ⇒ `estate_cast_present()`（投影 ESTATE_CAST，⛔ 第二份日程）
#   · 点立绘听哪一句 ⇒ `estate_cast_talk_entry()`／`estate_cast_idle_line()`（hub 分派）
#   · 往里走 ⇒ `estate_scene_forward()` 报（剧情段／勘验站），本屏只管按钮在不在
#
# ⚠️ 已踩过的屏坑（同 nohu_map_screen.rpy 头注，⛔ 别重犯）：
#   ① ⛔ `text "[f()]"`（插值不认函数调用）⇒ 一律先 `$` 算好再插变量名
#   ② 立绘原图高约 1400px（`_SPR_SIZE`）⇒ 必须经 `spr_fit_alpha(name, 800)` 等比缩放，
#      ⛔ 直接 `add "spr_xxx"` 会顶出 1080 屏
#   ③ 立绘 `yalign 1.0`（同 `systems/stage.rpy:sprite_*` 的底对齐），
#      ⛔ 不要按顶对齐摆（脚会悬在半空）
#   ④ 屏内 ⛔ 不用三元表达式（判据 23）⇒ 一律 if/elif 块
#
# ⛔ 玩家面纪律：⛔ 不显示在场人数／遭遇条数（零分母 C3）；⛔ 不写「可交谈」标记、
#   ⛔ 不预告谁有话说（走过去、点一下才知道——同地图屏「不写某某在这里」的既定形态）。
#
# 出口（必须存在，判据 35fm／`check_modal_screen_return.py`）：
#   `Return("talk:<who>")` / `Return("in")` / `Return("leave")`
# ============================================================================


init python:
    ## 立绘上屏：等比缩到 h 高；hover 时整体提亮一档（⛔ 不换图、⛔ 不画框）
    def estate_scene_spr(name, h=800, glow=False):
        _t = spr_fit_alpha(name, h)
        if glow:
            return Transform(_t, matrixcolor=BrightnessMatrix(0.05))
        return _t


screen estate_scene_screen():
    modal True
    zorder 240
    ## 悬停中的人物（底行提示）——屏内变量，⛔ 不写进 store
    default _hov = ""
    default _hov_who = ""

    ## ---- 预计算（text 插值不认函数调用）----
    $ _pid = estate_here
    $ _p = estate_place(_pid)
    $ _nm = _p.get("name", "")
    $ _ds = _p.get("desc", "")
    $ _now = estate_time_label()
    $ _bg = estate_scene_bg(_pid)
    $ _fk, _fv = estate_scene_forward(_pid)
    $ _peo = estate_cast_present(_pid)
    $ _nn = len(_peo)
    $ _slots = estate_scene_slots(_nn)

    ## ---- 底图：到这儿了 ----
    add _bg
    add Solid("#00000022")

    ## ---- 顶部：这是哪儿、眼下什么时候（⛔ 无分母、⛔ 无探索度）----
    ## 宽度取画布实宽：`gui.init(1920, 1080)`，⛔ 写死 1280（只盖 2/3 宽，实测踩过）
    add Solid("#000000aa") xysize (config.screen_width, 112) ypos 0

    text _nm:
        xalign 0.5 ypos 12 size 36 color "#efe2bd" bold True

    text "（眼下：%s。）" % _now:
        xalign 0.5 ypos 64 size 22 color "#b3a68c"

    ## ---- 在场人物立绘：直接站在那儿，点一下说话 ----
    ## ⚠️ 2026-10-23 真机截图实证：底条（152px）会盖住立绘下半身 ⇒ 整体上提 152px，
    ##    让靴子/裙摆正好落在底条上沿；名字**另起一行**压在底条内侧（⛔ 不塞进按钮 vbox，
    ##    否则名字会跟底条里的「所在所见」那行字叠在一起——实测叠过）。
    for _i in range(_nn):
        $ _c = _peo[_i]
        $ _who = _c["who"]
        $ _cnm = _c["nm"]
        $ _hint = "（点一下%s。）" % _cnm
        if _hov_who == _who:
            $ _simg = estate_scene_spr(_c["spr"], 800, True)
        else:
            $ _simg = estate_scene_spr(_c["spr"], 800, False)
        button:
            ## 语义 id：供真机点击探针（`tools/probe_estate_click.py`）按 `click id` 定位。
            ## ⛔ 不影响渲染、⛔ 不参与玩法判定——纯测试锚点（判据 35qf）。
            id "estate_cast_%s" % _who
            xalign _slots[_i]
            yalign 1.0
            yoffset -152
            padding (0, 0)
            background None
            hover_background None
            action Return("talk:%s" % _who)
            hovered [SetScreenVariable("_hov", _hint), SetScreenVariable("_hov_who", _who)]
            unhovered [SetScreenVariable("_hov", ""), SetScreenVariable("_hov_who", "")]

            add _simg

    add Solid("#000000aa") xysize (config.screen_width, 152) ypos (config.screen_height - 152)

    ## ---- 立绘脚边的名字：跟立绘同一列，压在底条上沿内侧（⛔ 零分母：只写名字）----
    for _i in range(_nn):
        $ _n2 = _peo[_i]["nm"]
        if _n2:
            text _n2:
                xalign _slots[_i]
                ypos 932
                size 22
                color "#eedcb0"
                outlines [(1, "#000000cc", 0, 0)]

    ## ---- 底部：所见／悬停提示 ＋ 操作 ----
    if _hov:
        text _hov:
            xalign 0.5 ypos 958 size 23 color "#d8c9a4"
    else:
        if _ds:
            text _ds:
                xalign 0.5 ypos 960 size 21 color "#a89c86"
        else:
            text "（四下里静着。）":
                xalign 0.5 ypos 960 size 21 color "#a89c86"

    hbox:
        xalign 0.5 ypos 1000 spacing 44

        if _fk == "label":
            textbutton "（往里头走。）":
                text_size 25 text_color "#e2d3ad"
                action Return("in")
        elif _fk == "site":
            textbutton "（在这里仔细看看。）":
                text_size 25 text_color "#e2d3ad"
                action Return("in")

        textbutton "（回身。）":
            text_size 25 text_color "#8f8a7e"
            action Return("leave")
