################################################################################
## 初始化
################################################################################

init offset = -1


################################################################################
## 样式
################################################################################

style default:
    properties gui.text_properties()
    language gui.language

style input:
    properties gui.text_properties("input", accent=True)
    adjust_spacing False
    ## 2026-09-15 UI-01：输入框悬停走 I-beam 光标（默认样式不绑定 mouse 属性，
    ## 引擎 focus.py 只对 Button 自动取 "button"；config.mouse 见 options.rpy）
    mouse "text"

style gui_text:
    properties gui.text_properties("interface")


style button:
    properties gui.button_properties("button")

style button_text is gui_text:
    properties gui.text_properties("button")
    yalign 0.5


style label_text is gui_text:
    properties gui.text_properties("label", accent=True)

style prompt_text is gui_text:
    properties gui.text_properties("prompt")


style bar:
    ysize gui.bar_size
    left_bar Frame("gui/bar/left.png", gui.bar_borders, tile=gui.bar_tile)
    right_bar Frame("gui/bar/right.png", gui.bar_borders, tile=gui.bar_tile)

style vbar:
    xsize gui.bar_size
    top_bar Frame("gui/bar/top.png", gui.vbar_borders, tile=gui.bar_tile)
    bottom_bar Frame("gui/bar/bottom.png", gui.vbar_borders, tile=gui.bar_tile)

style scrollbar:
    ysize gui.scrollbar_size
    base_bar Frame("gui/scrollbar/horizontal_[prefix_]bar.png", gui.scrollbar_borders, tile=gui.scrollbar_tile)
    thumb Frame("gui/scrollbar/horizontal_[prefix_]thumb.png", gui.scrollbar_borders, tile=gui.scrollbar_tile)

style vscrollbar:
    xsize gui.scrollbar_size
    base_bar Frame("gui/scrollbar/vertical_[prefix_]bar.png", gui.vscrollbar_borders, tile=gui.scrollbar_tile)
    thumb Frame("gui/scrollbar/vertical_[prefix_]thumb.png", gui.vscrollbar_borders, tile=gui.scrollbar_tile)

style slider:
    ysize gui.slider_size
    base_bar Frame("gui/slider/horizontal_[prefix_]bar.png", gui.slider_borders, tile=gui.slider_tile)
    thumb "gui/slider/horizontal_[prefix_]thumb.png"

style vslider:
    xsize gui.slider_size
    base_bar Frame("gui/slider/vertical_[prefix_]bar.png", gui.vslider_borders, tile=gui.slider_tile)
    thumb "gui/slider/vertical_[prefix_]thumb.png"


style frame:
    padding gui.frame_borders.padding
    background Frame("gui/frame.png", gui.frame_borders, tile=gui.frame_tile)



################################################################################
## 游戏内屏幕
################################################################################


## 对话屏幕 ########################################################################
##
## 对话屏幕用于向用户显示对话。它需要两个参数，who 和 what，分别是叙述角色的名字
## 和所叙述的文本。（如果没有名字，参数 who 可以是 None。）
##
## 此屏幕必须创建一个 id 为 what 的文本可视控件，因为 Ren'Py 使用它来管理文本显
## 示。它还可以创建 id 为 who 和 id 为 window 的可视控件来应用样式属性。
##
## https://doc.renpy.cn/zh-CN/screen_special.html#say

## ===========================================================================
## 2026-09-14 P0-2：打字机结束光标（ctc）
## ---------------------------------------------------------------------------
## 打字机逐字显示完毕后，在文本末尾出现一个缓慢呼吸的暗金三角，提示「可点击继续」；
## 打字过程中不显示，点击后消失。呼吸周期 1.6s（0.35↔1.0 alpha），不抢注意力，
## 符合「无系统腔、无闪烁红点」。
##
## ⚠ 8.5.3 真机 lint 结论（config.ctc 写法会直接抛 Exception）：
##   config.ctc / config.ctc_position 都不是合法 config 变量；ctc 是 Character 参数，
##   ctc_position 合法值为 "nestled"（紧跟末字）而非 "nest"。
##   全局入口：所有 Character 默认 kind=adv（defaultstore.py:385 的全局 ADVCharacter），
##   角色在 define 时会**快照** adv.display_args。⚠ data/characters.rpy 顶部用了
##   `init offset = -5`（22 个角色在 init -5 就创建），故这里必须更早 —— 用 init -100，
##   确保角色快照前 adv 已带 ctc，一处全局生效，无需逐角色加参数。
## ===========================================================================
init -100:

    transform ctc_breathe:
        alpha 0.35
        linear 0.8 alpha 1.0
        linear 0.8 alpha 0.35
        repeat

    ## 2026-09-14 P1-4：关键词轻微抖动（振幅 1px，0.16s 一个来回后停顿 0.3s 循环）
    ## 只做水平微抖，不做缩放/旋转，避免「癫痫感」；配合下划线+加粗，三重不靠颜色。
    transform kw_shake:
        xoffset 0
        linear 0.04 xoffset 1
        linear 0.04 xoffset -1
        linear 0.04 xoffset 1
        linear 0.04 xoffset 0
        pause 0.3
        repeat

init -100:

    image yyza_ctc = At(Text("▼", color="#b8924a", size=18), ctc_breathe)

init -100 python:
    ## 给全局基础 adv 注入 ctc（init -100 早于角色的 init offset=-5，
    ## 22 个角色 + narrator 创建快照时即可继承到 ctc）
    adv.display_args["ctc"] = renpy.displayable("yyza_ctc")
    adv.display_args["ctc_position"] = "nestled"


screen say(who, what):

    ## P0-2 红字断言演出（2026-09-20）：断言模式下文本样式切换
    ## 级别 1=N4（暗金），2=N5（朱红），3=N6′（朱红+加大），0=正常
    $ _al = getattr(store, "assertion_level", 0)
    $ _assert_color = "#b8924a" if _al == 1 else ("#a03030" if _al >= 2 else None)
    $ _assert_size = int(gui.text_size * preferences.text_size_scale * 1.12) if _al >= 3 else int(gui.text_size * preferences.text_size_scale)

    ## 2026-09-14 方案C：对话推进时清除追记浮层（追记只在解锁后的那一条对话显示）
    on "replace" action Function(clear_latest_annotation)

    ## 2026-09-14 P0-3：v3.6 §4.1 键位（Tab=历史，S=手帐）
    ## Tab/S 已在 init 块从默认功能解绑，此处绑定到对应屏幕；Ctrl 按住快进走引擎默认。
    key "K_TAB" action ShowMenu("history")
    ## 2026-09-17 修复：原 Call("open_notebook") 在 say screen 交互中抛
    ## "Cannot start an interaction in the middle of an interaction"；
    ## 改用 Show("screen") 非阻塞叠加（不启动新交互），关闭走 Hide / renpy.hide_screen。
    ## 🔴 2026-10-03 修（严重）：原写 `ShowScreen(...)`／注释里的 `HideScreen`
    ##   —— **Ren'Py 根本没有这两个名字**（SDK：`renpy/common/00action_control.rpy`
    ##   只有 `class Show` / `class Hide`）。后果：quick_menu 是常驻 overlay，
    ##   构建到这些按钮时抛 `NameError: name 'ShowScreen' is not defined`
    ##   → **任何 interact（＝游戏一开对话）即崩**。本轮由截图探针 ⓪ 基线抓到；
    ##   lint 与 python-only 探针均测不出。已把 7 处 `ShowScreen("` 全改为 `Show("`。
    ##   ⛔ 今后写屏幕动作用 `Show`／`Hide`，勿再造 `ShowScreen`／`HideScreen`。
    ## 2026-09-18 修复：统一入口为 3D 翻页手帐（_standalone=True → ESC/关闭走
    ## HideScreen，不打断 say 交互；modal True 封住点击穿透推进对话；
    ## _tag 独立标识避免与 menu 类屏互斥）。
    ## 2026-10-01 修复：show_diagram_overlay 返回 True/False，作 Function action 时
    ##   非 None 返回值会停止交互（对话被打断/宿主屏关闭）。改用 open_diagram_from_ui
    ##   包装（一律 return None），叠加层留在对话上方、交互不中断。
    key "c" action Function(open_diagram_from_ui)
    key "s" action [SetVariable("journal_closed", True), Function(renpy.show_screen, "notebook_3d_screen", _standalone=True, _tag="journal_ovl")]

    ## 2026-09-14 改善6：隐藏UI走 Ren'Py 原生 HideInterface（H键/鼠标中键/快捷栏按钮），
    ##   引擎自动隐藏所有窗口与 overlay，再按 H 或点击恢复，无需自定义状态变量。

    ## ── 2026-11-19 第四刀（A 案）：框顶上方 64px 垂直渐变 ────────────────────
    ## 目的：消掉「硬金线横贯全屏」的切线感，让案卷上沿向画面自然晕开。
    ## 口径：切图 ui_dialog_top_fade.png（1920×64，alpha = t² → 200，#0b0906），
    ##   末端 alpha 与框体 alpha(200) 相等 ⇒ 与框顶交接无台阶。
    ## ⚠ 必须放在 window **之前**（下层）：渐变只覆盖框外 64px，与框体不重叠；
    ##   放在 window 之后会把上沿金线本身糊掉。
    ## ⚠ 2026-11-19 主人裁定：手机版暂缓（small 变体已移除），渐变条恒给。
    if renpy.loadable("images/ui/ui_dialog_top_fade.png"):
        $ _fade_scale = getattr(preferences, "text_size_scale", 1.0)
        add "images/ui/ui_dialog_top_fade.png":
            xpos 0
            ypos (config.screen_height - saywindow_height(_fade_scale) - 64)

    window:
        id "window"

        if who is not None:

            window:
                id "namebox"
                style "namebox"

                ## 2026-09-14 T28 修复说明：此处显式写 style "namebox" 只是兜底；
                ##   真正生效的角色样式由 config.character_id_prefixes 机制经
                ##   _widget_properties 注入（SLDisplayable.execute slast.py:985
                ##   keywords.update(screen.widget_properties[id]) 会覆盖本行）。
                ##   ⚠ 关键：config.character_id_prefixes 必须在 Character 构造前注册
                ##   （见本文件 `init -100 python` 段），否则 namebox_style 会落入 who_args，
                ##   本行就永远是 base 兜底。切勿在此处用 renpy.game.character —— 该属性不存在。

                ## 2026-09-13 设计说明 B 段：6px 金色圆点 + 角色名。
                ## ⚠ 本 SDK 无 Circle displayable，圆点用文字 "●"（U+25CF，字体有字形）实现。
                hbox:
                    spacing 16
                    yalign 0.5

                    text "●" color gui.accent_color size 11 yalign 0.5

                    text who id "who" size int(gui.name_text_size * preferences.text_size_scale) font serif_font("nameplate", preferences.text_size_scale)   # EP01-S08补: ADR-005 §3.6 名牌尺寸=基准×scale

        ## P1-3 对话框文字层异变（2026-09-20）：二周目特定句子临时覆盖文本
        $ _glitch = getattr(store, "text_glitch_text", None)
        $ _what_display = _glitch if _glitch is not None else what

        ## P1-7 拼音异变化（2026-09-30）：运行时文本变形管线
        ##   扫描 [[pinyin:...]] [[kana:...]] [[kana-k:...]] [[variant:...]] [[reverse]] 标记
        ##   ⚠ 性能：已加缓存，同一句话多次渲染只扫描一次；预计开销 <1ms
        ##   ⚠ 反白检测：[[reverse]] 标记在 apply_metamorphosis 之前检测并清除
        $ _reverse = "[[reverse]]" in _what_display
        $ _what_display = _what_display.replace("[[reverse]]", "")
        $ _what_display = apply_metamorphosis(_what_display)

        ## Ren'Py 用 what 控制逐字显示和菜单旁白；视觉替换不能改写这个控件的原文。
        if _what_display == what and not _reverse:
            if _assert_color is None:
                text what id "what" size _assert_size
            else:
                text what id "what" color _assert_color size _assert_size
        else:
            $ _what_props = renpy.get_widget_properties("what")
            $ _display_style = "reverse_text" if _reverse else (_what_props.get("style") or ("narration" if who is None else "say_dialogue"))
            $ _display_color = _what_props.get("color", _assert_color)
            $ _display_size = _what_props.get("size", _assert_size)
            $ _display_slow_cps = _what_props.get("slow_cps", None)
            if _assert_color is None:
                text what id "what" size _display_size at Transform(alpha=0.0)
            else:
                text what id "what" color _assert_color size _display_size at Transform(alpha=0.0)
            if _display_color is None:
                text _what_display style _display_style size _display_size slow_cps _display_slow_cps
            else:
                text _what_display style _display_style color _display_color size _display_size slow_cps _display_slow_cps

        ## 异变持续时长到期后自动恢复原文（timer 仅在异变激活时存在）
        if _glitch is not None:
            $ _gd = getattr(store, "text_glitch_duration", 1.5)
            timer _gd action Function(end_text_glitch)


    ## 如果有对话框头像，会将其显示在文本之上。
    ## 2026-11-19 主人裁定：手机版暂缓（small 变体已移除），恒显示。
    add SideImage() xalign 0.0 yalign 1.0

    ## 2026-09-14 方案C：追记浮层——对话框显示「最新一条」追问，即时提醒；
    ##   手帐详情页显示「全部历史」追记列表（notebook.rpy），二者不重复。
    ## ⚠ 锚底修复（真机截图实测）：必须放在 window **外侧**（screen 层）。
    ##   window 内区高度由正文 fit-content 撑开，在其内部 yalign 1.0 会锚到
    ##   正文行所在的小高度底部 → 浮层反贴对话框顶部、压住正文首行。
    ##   screen 层相对全屏，对话框贴屏幕底（textbox_yalign=1.0 / 高 360）。
    ##   ⚠ 不用 yalign 1.0：外层 fixed 尺寸 fit-content（900×120），实测 yalign
    ##      会退化为贴顶（window 内贴对话框顶、screen 层贴屏幕顶）。改用显式
    ##      yanchor 1.0 + 绝对 ypos（逻辑坐标，引擎按 gui 自动缩放），底边锚到
    ##      屏幕底上方 12px = 对话框底部内侧、主文本下方，任何分辨率都稳定。
    $ _la = get_latest_annotation()
    if _la is not None:
        ## 定位写在 tracing_overlay 根 fixed 内（use 语句不支持透传 style 属性，
        ## 8.5.3 lint 实测；该浮层仅 say screen 使用，位置由组件自身负责）。
        use tracing_overlay(_la)

    ## ── 2026-11-19 第七刀（B 案）：正文右下角「等待符」极淡 ▼ ────────────────
    ## 目的：本作默认 AFM/打字机推进，屏幕静下来时没有任何「可继续」的视觉信号，
    ##   玩家容易误以为卡住。加一个不抢戏的 ▼ 作节拍器。
    ## 口径：切图 ui_say_caret.png（26×14，#c9a75a，alpha 80 **预烘焙**）——
    ##   不用 text "▼"（serif 字体字形覆盖不可控，且 alpha 粒度写不进 color）。
    ## ⚠ 位置从**屏幕底**锚定（框底贴底 textbox_yalign=1.0）⇒ 全档一致，
    ##   不受 saywindow_height() 亚线性高度影响；距右边 62px / 距底 38px。
    ## ⚠ 放 window **之后**（screen 层）：▼ 在右下角空白处，不压正文；
    ##   若放进 window 内会参与 vbox 布局、把正文下推 14px。
    if renpy.loadable("images/ui/ui_say_caret.png"):
        add "images/ui/ui_say_caret.png":
            xpos (config.screen_width - 62 - 26)
            ypos (config.screen_height - 38 - 14)


## 通过 Character 对象使名称框可用于样式化。
## ─────────────────────────────────────────────────────────────────────────
## ⚠ 2026-09-14 T28 关键修复：必须用 `init -100`（实测优先级 -101），
##   早于 data/characters.rpy 的 Character 构造（该文件 `init offset = -5`，
##   故 define 落在 priority -5）。若用 `init python:`（priority 0）或
##   `init -1`（叠加本文件 init offset=-1 得 -2），都会晚于 -5 →
##   namebox_style 落入 who_args（真机实测 who_args 含 'namebox_style'），
##   方案 B「按角色配色」永远走 base 兜底（T27 实测描边 86% 金）。
##   根因链：Character.__init__（character.py:1119-1127）在构造时读
##   config.character_id_prefixes 做 kwarg 分流；此刻 'namebox' 未注册 →
##   namebox_style 被当普通属性并入 who_args，永不作用于名牌框。
##   改到 -101 后，注册先于所有 Character 构造，分流正确，
##   再由 say screen 的 _widget_properties 机制（slast.py:985）把
##   properties['namebox'] 注入 id "namebox" widget，覆盖 base style。
init -100 python:
    config.character_id_prefixes.append('namebox')

## ── 2026-09-14 名牌色卡（v3.7 / 方案 B 双层 Composite）：21 角色动态描边色 ──
## 权威：design/art-bible/v3.7_名牌色卡权威_20260914.md §1.5
## 机制（方案 B · 2026-09-14 04:XX）：ui_name_box 拆两层，Composite 叠加：
##   ① ui_name_box_fill.png   内部深褐 (18,15,9,200)——吃 TintMatrix 染色，
##                              微染角色色调（深黑 × 角色色 → 深色调偏移）
##   ② ui_name_box_border.png  外环纯白 (255,255,255,255)——吃 TintMatrix 精确染色，
##                              白 × (r,g,b) = (r,g,b) → 描边精确目标色
## 优势：fill 层也吃染色，内部不再是纯黑而是"深黑+微角色色调"，与彩色描边呼应
##       （方案 A 纯黑内部×色=黑，无法达成此效果）。
## namebox_<code> 样式由 config.character_id_prefixes（见本文件 :147 init -100）驱动匹配。
## ⚠ SDK 8.5.3 无 renpy.styleDefine，用 renpy.style.get_or_create_style +
##   add_properties（ast.py:2671 同款 API）。
## ⚠⚠ 2026-09-14 T28 更正：旧注释「Ren'Py 自动按首个下划线取 parent」是**错的**。
##   Ren'Py 样式命名规则是「下划线**后缀**为父级」（screen 语言 style prefix 机制）：
##   namebox_<code> 自动继承的是 <code>，而非 namebox。实测 probe：
##     namebox_kisarazu.parent == ('kisarazu',)，xpos/ypos/xanchor 全 None。
##   故变体样式拿不到 base namebox 的定位 → 必须在循环里显式补
##   xpos/ypos/xanchor/padding（见下方 add_properties）。详见循环内注释。
##   （也不能用 set_parent("namebox")：defer_styles 下 base 于 rebuild 期才建，
##    set_parent 会在 build_style 期崩溃 "Style 'namebox' does not exist"。）
## ⚠ Composite 签名 (layout.py:294)：Composite(size, *args)——size 是 (w,h) 元组，
##   args 是「(x,y) 元组 + displayable」交替序列（zip(args[0::2], args[1::2])）；
##   不能传 list 作 size（width,height = size 会失败）。固定 (260, 56)（方案 B 扩容）与资产一致。
init python:
    CHARACTER_COLORS = {
        "kisarazu":      "#5A7BA8",   # 侦探蓝    🟢 主色
        "kozuki":        "#A67B48",   # 驼金      🟢 主色
        "makkato":       "#E8E8E8",   # 雪白      🟢 主色
        "mitsue":        "#F5F0E8",   # 祭品白    🟢 主色
        "yugao":         "#8A7080",   # 深紫      🟢 主色
        "kanae":         "#E8B8C0",   # 淡粉      🔵 次组
        "marie":         "#E8B8C0",   # 淡粉      🔵 次组（双胞胎共用）
        "ito":           "#5A8098",   # 青蓝      🔵 次组
        "shizuma":       "#8A6A55",   # 少年褐    🔵 次组
        "arima":         "#8A6B3D",   # 马厩深褐  🔵 次组
        "tashima":       "#A09878",   # 枯草灰    🔵 次组
        "kinuyo":        "#B5466B",   # 酒红      🔵 次组
        "sugihiko":      "#A8A0A8",   # 银灰      ⚪ 中性
        "unebi":         "#B8A890",   # 微光灰    ⚪ 中性
        "shiizuki":      "#8A8078",   # 褪色褐    ⚪ 中性
        "hiasa":         "#5A4A3A",   # 家政灰褐  ⚪ 中性
        "tsujimura":     "#B08858",   # 卡其沙    ⚪ 中性
        "horii":         "#6E7A92",   # 冷钢灰    ⚪ 中性
        "nakamori":      "#C09888",   # 暖米      ⚪ 中性
        "yamabe":        "#A68A5A",   # 泥黄      ⚪ 中性
        "kawaramachi":   "#98908A",   # 浅灰驼    ⚪ 中性
    }
    for _code, _col in CHARACTER_COLORS.items():
        _s = renpy.style.get_or_create_style("namebox_" + _code)
        _s.add_properties({
            ## 🔴 2026-11-19 第五刀（C 案）：Composite((260,56)) → Frame 双层九宫格
            ##   背景：Composite 画布尺寸是**写死**的，名牌宽度永远 260×s，1.75 档
            ##   455×98 只装「日纱」两字、右侧空 260+（真机截图实锤）。
            ##   Frame(list) 支持多层（同 screens.rpy:2629 confirm_frame 的用法），
            ##   每层各自九宫格拉伸 ⇒ 宽度可变、边框粗细不变（外框实测 8 px）。
            ##   ⚠ border 必须 ≥8（ui_name_box_border.png 外框厚度实测 8 px），
            ##     小于 8 会把边框切进拉伸区、拉成粗边。
            ##   ⚠ 染色走 **外层 Transform**，不能塞进 Frame 的 list：
            ##     实测 `Frame([Transform(...), ...])` 抛
            ##     `TypeError: argument of type 'Transform' is not iterable`
            ##     （Frame 把 list 当字符串路径列表处理）。故 fill+border 先合成
            ##     单张 ui_name_box_9slice.png，再整体 TintMatrix —— 内部 (18,15,9)
            ##     被乘暗、外框 255 被乘成角色色，与旧两层分别染色等价。
            "background": Transform(
                Frame("images/ui/ui_name_box_9slice.png", 8, 8, 8, 8),
                matrixcolor=TintMatrix(_col)),
            ## 高度仍固定（等 _apply_namebox_scale 按档写入）；宽度交给内容
            "yminimum": 56,
            ## ⚠ 原来这里是 "xsize": 260 —— 宽度锁死的主犯，第五刀删除。
            ##   ⛔ 不要再写 xsize/xmaximum 常量：写死就回到「短名空荡」的老路。
            ## ── T28 关键修复（2026-09-14）：补 base namebox 的定位/内边距 ──
            ## 必须显式补，不能靠 auto-parent！Ren'Py 样式命名规则是「下划线后缀为父级」
            ## （即 namebox_<code> 自动继承的是 <code>，不是 namebox；实测
            ##  probe parent=('kisarazu',)），故这些变体样式拿不到 base namebox 的
            ##  xpos/ypos/xanchor/padding。T27 前因 namebox_style 从未生效、一直走 base
            ##  兜底才"看似正常"；T28 让变体真正生效后若不补，名牌框会跳到 (0,0)——
            ##  实测 xpos/ypos 均 None，渲染在左上角，T27 的定位修复被抹掉。
            ## ⚠ 也不能用 _s.set_parent("namebox")：config.defer_styles=True 下 base
            ##   namebox 的 style 语句被延后到 rebuild 期才生效，set_parent 会在
            ##   build_style 期 lookup 失败崩溃（实测 "Style 'namebox' does not exist"）。
            ##   故此处直接复制 base style（screens.rpy 下方 `style namebox:`）的定位值。
            "xpos": gui.name_xpos,
            "ypos": gui.name_ypos,
            "xanchor": gui.name_xalign,
            "padding": gui.namebox_borders.padding,
        })

    ## ======================================================================
    ## 2026-09-15 I-01：正文随「文字大小」设置缩放（say/choice/history/nvl）
    ## ----------------------------------------------------------------------
    ## 机制（三选一实验后的最终裁定，全部真机验证）：
    ##   ⛔ 方案 A「say screen text what 显式 size」无效——id="what" 的文本
    ##      经 slast.py:985 keywords.update(widget_properties["what"]) 被
    ##      Character 的 what_args（style）覆盖，显式 size 永不生效。
    ##   ⛔ 方案 B「运行时改 style say_dialogue.size / add_properties」不可靠
    ##      ——config.defer_styles=True 下 style 语句 rebuild 期重建，运行时
    ##      修改被冲掉/破坏（实测渲染回退 default 22px）。
    ##   ✅ 方案 C「Character.what_prefix/suffix 注入 {size} 文本 tag」
    ##      ——文本 tag 走渲染管线不受 style 覆盖影响；{size=N} 在 8.5.3 打字机
    ##      （cps=28）下真机实测生效（66px 字行高 53px，2026-09-15 验证）。
    ##      ⚠ 8.5.3 坑：Character 是工厂函数（character.py:1704），实例类为
    ##      ADVCharacter（:1004）；isinstance(_, renpy.character.Character) 会炸
    ##      TypeError（arg 2 非 type）。遍历 store 时还会遇到 config 等宽大
    ##      属性对象，鸭子类型 hasattr(what_prefix) 会误判——必须 isinstance ADVCharacter。
    ## 触发：设置页切档 action = [SetField(...), Function(apply_text_scale)]；
    ##   启动时 init 末尾调用一次（persistent 里存的 scale 需在 Character 重建后恢复）。
    ## 零侵入：scale==1.0 时 prefix/suffix 为空串，默认渲染路径完全不变。
    ## 兼容：history 用 filter_text_tags(allow=...) 渲染，{size} 被过滤 → 历史页
    ##   走 history 显式 size（本文件 history screen）；互不冲突。
    ## ======================================================================
    ## ⚠ 2026-09-15 修正（叠加取代覆盖）：原实现 `_ob.what_prefix = tag` 是
    ##   整条赋值，scale==1.0 时 tag=="" 等价于把 Character 自带的业务前缀
    ##   在 init 首轮整条抹掉。实测后果：data/characters.rpy 的
    ##   kisarazu_phone(what_prefix="〔電話〕——") 真机正文前缀不渲染，而
    ##   what_color 走 resolve_say_attributes 独立路径故正常存活——两条路径
    ##   分叉即此根因。现改为首次遇到该 Character 时缓存其原始 prefix/suffix
    ##   为业务基础值，size 标签只作外层包裹：
    ##     what_prefix = "{size=N}" + 业务前缀
    ##     what_suffix = 业务后缀 + "{/size}"
    ##   → 标签仍完整包裹全部正文（含业务前缀），缩放语义不变；
    ##   → 21 名既有角色基础值均为空串，行为与旧实现逐字节相同（零回归）。
    ## 顺序无关：基础值在覆盖前从实例现值读取，故不论本 init 调用先于还是
    ##   后于 data/characters.rpy 的 define 执行，业务前缀都能被正确捕获。
    _TEXT_SCALE_BASES = {}
    ## 已应用档位缓存：_text_scale_boot_sync 的 dirty 比较基准（None＝尚未应用过）
    _TEXT_SCALE_APPLIED = None

    def apply_text_scale(skip_rebuild=False):
        """把 preferences.text_size_scale 作为外层标签叠加到全部 Character 的
        what_prefix/what_suffix 之上（保留各自的业务前缀/后缀）。
        幂等；1.0 时标签为空串（业务前缀原样保留、不抹除）。
        2026-09-17 追加：名牌框同步缩放（见 _apply_namebox_scale）。
        2026-10-17 追加 skip_rebuild：init 尾调用传 True——init 期样式未 build，
          scale 各函数的 setattr 写在定义对象上会被启动期 build 吸收（官方
          __apply_styles 同款），此处的全量 rebuild 纯属白跑（实测省 ~100ms）；
          运行时切档路径（设置页 action）保持默认 False 立即生效。"""
        global _TEXT_SCALE_APPLIED
        s = getattr(preferences, "text_size_scale", 1.0)
        if s == 1.0:
            tag, endtag = "", ""
        else:
            tag = "{size=%d}" % int(gui.text_size * s)
            endtag = "{/size}"
        for _nm in dir(store):
            if _nm.startswith("_"):
                continue
            _ob = getattr(store, _nm)
            if isinstance(_ob, renpy.character.ADVCharacter):
                _base = _TEXT_SCALE_BASES.get(_nm)
                if _base is None:
                    _base = (_ob.what_prefix or "", _ob.what_suffix or "")
                    _TEXT_SCALE_BASES[_nm] = _base
                _ob.what_prefix = tag + _base[0]
                _ob.what_suffix = _base[1] + endtag
        # 名牌框随档位同步缩放（setattr 已 build 实例 + rebuild 生效）
        # 2026-10-17 起前面先做 say 窗口等比与历史页条目等比（共用本次 rebuild）
        _apply_saywindow_scale(s)
        _apply_history_scale(s)
        _apply_namebox_scale(s, do_rebuild=not skip_rebuild)
        _TEXT_SCALE_APPLIED = s

    def _text_scale_boot_sync():
        """config.interact_callbacks：冷启动正文档位兜底补齐。
        ⚠ 真机探针实证（2026-10-15 tools/_nbsync_probe，持久档 1.25 模拟）：
          引擎 main.py 顺序＝ build_styles → 跑 init（持久档 1.25 未挂载，init 期
          apply_text_scale 读到的仍是默认 1.0）→ persistent._preferences 从盘恢复
          → 二次 build_styles（:454）。
          后果＝持久档非 1.0 的玩家冷启动后，名牌框已由 _namebox_sync_from_prefs
          按档位放大（实测 325×70@1.25），但正文 {size} tag 停在 1.0（探针
          PREFIX[say-live] what_prefix=''）→ 框大字小、档不一致。
        修复＝首交互比较缓存与当前 preferences，不等才补 apply 一次
          （切档 action 路径经 apply_text_scale 已同步缓存，此回调随即短路；
           1.0 默认档缓存初值即等 ⇒ 全程零开销）。
        机制对齐官方 00stylepreferences.rpy __update（interact 回调＋dirty 门控＋
          必要时 rebuild）——官方样板证明交互建立期调 rebuild 合法。"""
        s = getattr(preferences, "text_size_scale", 1.0)
        if _TEXT_SCALE_APPLIED == s:
            return
        apply_text_scale()

    config.interact_callbacks.append(_text_scale_boot_sync)


    ## ======================================================================
    ## 2026-09-17 主人报：文字大小切「大」后名牌文字上下溢出框外。
    ## ----------------------------------------------------------------------
    ## 根因：say screen 名牌文字 size=int(36*s) 随档缩放，但 namebox 背景
    ##   Composite 固定 (260,56)（方案 B 双层切图）+ xsize/ysize 固定
    ##   （init 循环 :274-302）不缩放 → 1.25 档 45px 字行高约 60px+padding
    ##   超出 56px 框高，上下溢出（实测截图"也"字压出框底）。
    ## 修复一（运行时）：切档 action 走本函数（apply_text_scale），对已 build
    ##   的 namebox_<code> 实例 setattr xminimum/xmaximum/yminimum/ymaximum/
    ##   ypos/四边 padding/background，再 renpy.style.rebuild() 生效。
    ##   ⛔ 不用 add_properties：v4 探针实证 build 后 add_properties 写入的
    ##   properties list 不驱动渲染（实测 ypos 恒 -55/名牌宽恒 260）。
    ##   ⛔ 不 setattr xsize/ysize（非 Style 属性名，只写普通 instance attr 无效）：
    ##     v3 探针实证读回恒 260/56，正确属性名是 xminimum/xmaximum 等。
    ##   ✅ v5 探针实证 setattr xminimum=325 等 + rebuild → 读回全生效，
    ##      这是引擎官方机制（00stylepreferences.rpy 同款：setattr +
    ##      renpy.style.rebuild()，config.build_styles_callbacks 挂 __apply_styles）。
    ## 修复二（启动/rebuild 同步）：config.build_styles_callbacks 追加
    ##   _namebox_sync_from_prefs()——每次 build（含启动首建与运行时 rebuild）
    ##   后按当前 preferences 档位重设，保证持久档位非 1.0 时启动即正确、
    ##   任何 rebuild 后不被定义值冲回。
    ## 等比语义：几何上等价于 1.0 档名牌整体放大 s 倍（1.0 档无溢出是
    ##   T28 已验证设计，等比后必无溢出）。s=1.0 时写入值 = init 定义值
    ##   （260/56/10/-55）＝零回归。
    ## ypos 等比（-55*s）：名牌底边相对文本框顶 = (-55+56)*s ≈ 恒定贴顶，
    ##   保持 T27「底边描边脱离文本框顶」关系，框变高不压文本框描边。
    ## xpos 不缩放（恒 300）：保持与立绘左半区对齐的设计锚点，向右延伸。
    ## ======================================================================
    def _box_size(s):
        """1.0 档基准 (260,56)/(10,10)/(−55) × s → (w,h,pad,ypos)"""
        return (int(260 * s), int(56 * s), int(10 * s), int(gui.name_ypos * s))

    def _apply_namebox_scale(s, do_rebuild=True):
        _w, _h, _pad, _yp = _box_size(s)
        for _code, _col in CHARACTER_COLORS.items():
            try:
                _ns = renpy.style.get_style("namebox_" + _code)
            except Exception:
                continue  # 未 build 或未生成则跳过（启动同步兜底）
            ## 🔴 2026-11-19 第五刀：宽度改 fit-content（短名不再空荡）
            ##   ⛔ 不要再写 xminimum/xmaximum/xsize=_w：三者任一都会把宽度锁死。
            ##   高度仍按档位（_h = 56·s），否则 1.75 档 63px 字会压穿框。
            _ns.xminimum = int(_h * 2.4)   # 宽度下限＝2.4×框高（1.0→134／1.75→235），
                                           # 只为防 2 字名被压成「竖条」；长名照常自适应
            _ns.xmaximum = None
            _ns.xsize = None
            _ns.yminimum = _h
            _ns.ymaximum = _h
            _ns.ypos = _yp
            _ns.left_padding = _ns.right_padding = _pad
            _ns.top_padding = _ns.bottom_padding = _pad
            _ns.background = Transform(
                Frame("images/ui/ui_name_box_9slice.png", 8, 8, 8, 8),
                matrixcolor=TintMatrix(_col))
        if do_rebuild:
            # ✅ v5 实证：setattr 已 build 实例 + renpy.style.rebuild() 组合
            #    使属性写读全部生效（读回 xminimum=325/yminimum=70/ypos=-68），
            #    且 125/150 档真机截图名牌框 325×70/390×84 完美匹配期望。
            #    ⚠ rebuild 在语句执行中途调用会与交互循环抢帧（探针日志
            #    cut 后 AFM 推进出现 48s 间隔），但功能正确；设置页单次切档
            #    场景无影响。后续如要优化可改官方 dirty 标记模式。
            try:
                renpy.style.rebuild()
            except Exception:
                pass  # 未 build 期（init 尾部）rebuild 可能不可用，由启动同步兜底

        ## ── 2026-11-19 第三刀：base style "namebox" 同步缩放 ────────────────
        ## 背景：上面的循环只遍历 CHARACTER_COLORS（namebox_<code> 变体）；
        ##   base "namebox" 的背景 Composite 与 xminimum/yminimum 恒为
        ##   (260,56)，任何没走变体样式的路径（临时 Character、未登记 code
        ##   的配角、namebox_style 未分流的调用）在非 1.0 档姓名就会溢出：
        ##   真机探针实锤 1.75 档 63px 字压穿 56px 框、上沿被金线切字。
        ## 修法：与变体同款 setattr（base 用 gui.accent_color 兜底染色），
        ##   1.0 档写入值 = init 定义值（260/56/10/-55）＝零回归。
        try:
            _bs = renpy.style.get_style("namebox")
            ## 第五刀（2026-11-19）：base 同样改 fit-content；宽度不再写死 260·s
            _bs.xminimum = int(_h * 2.4)
            _bs.xmaximum = None
            _bs.xsize = None
            _bs.yminimum = _h
            _bs.ymaximum = _h
            _bs.ypos = _yp
            _bs.left_padding = _bs.right_padding = _pad
            _bs.top_padding = _bs.bottom_padding = _pad
            _bs.background = Transform(
                Frame("images/ui/ui_name_box_9slice.png", 8, 8, 8, 8),
                matrixcolor=TintMatrix(gui.accent_color))
        except Exception:
            pass  # base 未创建（init 早期）由 build_styles_callbacks 兜底

    def saywindow_height(s):
        """say 窗高度：1.0 基准 240；向高字号档**亚线性**增长，避免 1.75 档框体过大。

        2026-11-19 主人续批「对话框太大」第二轮：原等比 1.75 → 420px（占屏 38.9%）。
        改为 1 + 0.5×(s−1)：0.75/1.0/1.25/1.5/1.75 → 210/240/270/300/330。

        🔴 **2026-11-19 第九刀（真机实测后定档）**：0.5 → **0.72**，1.75 档 330 → **369**。
        起因：真机跑超限长句时发现 1.75 档第 4 行会被框底裁掉。实测行高 = **字号 × 1.36**
        （SourceHanSerif 的 ascent+descent 撑开），不是「字号+行距」：1.75 档单行 78.5px、
        +行距 10 = 88.5px ⇒ **3 行净高 255.5 + ypos 56 = 311.5**（330 时余 18px，勉强）、
        **4 行 344 + 56 = 400**（330/380 都会裁）。
        合规剧本受 `check_line_len80` 限制 ≤80 字 ⇒ 1.75 档最多 3 行（行容量 ≈27 字），
        **4 行只出现在超限句**。故取 369：3 行余 58px（比 330 的 18px 稳），
        ⛔ 不为 4 行把框顶到 400px（占屏 37%，违背「框不能太大」）。
        ⚠ 若将来放宽字数上限，本函数必须重算（4 行需 ≥400）。
        全局唯一真源；tracing_overlay 的框顶锚点也读本函数，避免两处漂移。
        """
        s = max(0.75, min(1.75, s))
        return int(getattr(gui, "textbox_height", 240) * (1.0 + 0.72 * (s - 1.0)))

    def saywindow_ypos(s):
        """正文首行距框顶；gui.dialogue_ypos 为 1.0 基准 38。

        2026-11-19 第三刀：1.75 档原 38×1.75=66.5，3 行（≤80 字）步进约 88px 后
        末行距框底仅 9px（真机像素带实测：截图 8px / 0.905 = 9px），视觉贴底、
        给 ctc 与下沿描边的余量归零。改为「1.0 及以下按比例、1.0 以上亚线性」：
          0.75 / 1.0 / 1.25 / 1.5 / 1.75 → 29 / 38 / 44 / 50 / 56
        1.75 档 3 行末底距框底 19px（上 56 + 下 19），垂直分布更平衡。
        ⛔ 与 saywindow_height() 同属几何唯一真源；tracing_overlay 只读高度，不受影响。
        """
        s = max(0.75, min(1.75, s))
        base = getattr(gui, "dialogue_ypos", 38)
        if s <= 1.0:
            return int(round(base * s))
        return int(round(base + 24.0 * (s - 1.0)))

    def _apply_saywindow_scale(s):
        """say 窗口布局随字号档位缩放（2026-10-17 主人拍板方案 A，§六百三十二）。
        历史背景：1.75「最大」档在旧几何（300/860/75）下只容 3 行净空，全库 225 条
        >60 字台词第 4 行被底缘裁切（探针 _assert_probe_s4.png 实锤）→ 窗口几何随
        档位缩放，使各档位「每行字数＋行数容量」与 1.0 档一致。
        2026-11-19 主人续批（「对话框太大 / 正文区过窄」）→ 基准几何改为
          gui.textbox_height=240 / gui.dialogue_width=1400 / gui.dialogue_ypos=38。
        高度不再等比（2026-11-19 第二刀）：见 saywindow_height()，1.75 档 420→330。
        缩放要素（真实属性名，xsize/ysize 是简写不可 setattr）：
          window.ymin/ymaximum   = saywindow_height(s)            框变高、底边贴底（yalign 1.0 不变）
          say_dialogue.xmin/xmax = min(int(gui.dialogue_width × s), 屏宽 − xpos − 72)
          say_dialogue.ypos      = int(gui.dialogue_ypos × s)     正文随框顶下移
        🔴 2026-11-19 去硬编码：三个数此前写死 300/860/75 —— 真机实测
          build_styles_callbacks（_namebox_sync_from_prefs）每次 build 都会把它们
          写回，只改 gui.rpy 不生效（本轮探针读到 window ymin/ymax=525、
          say_dialogue xmax=1505，即 300×1.75 / 860×1.75）。改读 gui.* 后几何只有
          gui.rpy 一个真源，杜绝二次漂移。
        右溢出钳制加强：可用区间 = 屏宽 − dialogue_xpos − 72（右侧留白）。
          1.0 档 1400 ≤ 1548 不生效；1.75 档 1400×1.75=2450 → 钳到 1548（右缘 1848、
          余 72px），不再像旧 860×1.75=1505 那样只剩 13px 贴屏边。
        ⛔ dialogue_xpos 恒 300 不缩放：立绘区锚点（与名牌 xpos 恒 300 同哲学）。
        ⚠ 存量问题（非本轮引入）：nohu DLC 个别 >130 字台词在 1.0 档本就超出净空
          容量（如 nohu_ch16.rpy:194 共 202 字），任何档位都裁——属内容侧分段问题，
          不在本机制射程内。
        ⚠ rebuild 由调用方控制：apply_text_scale 里与名牌共享同一次 rebuild；
          build_styles_callbacks 路径（_namebox_sync_from_prefs）为 do_rebuild=False。
        """
        _wh = saywindow_height(s)   # 亚线性高度（1.75 → 330，非 420）
        _dw = int(getattr(gui, "dialogue_width", 1400) * s)
        _dy = saywindow_ypos(s)     # 亚线性首行偏移（1.75 → 56，平衡上下留白）
        # 右溢出钳制：可用区间 ＝ 屏宽 - dialogue_xpos - 72（右侧留白，替代旧的零余量）
        _dx = getattr(gui, "dialogue_xpos", 300)
        _sw = getattr(config, "screen_width", 1920)
        _dw = min(_dw, max(0, _sw - _dx - 72))   # 1.0 档 1400 ≤ 1446 不生效；仅大档位生效
        for _sn in ("window", "say_dialogue"):
            try:
                _st = renpy.style.get_style(_sn)
            except Exception:
                continue
            if _sn == "window":
                _st.yminimum = _wh
                _st.ymaximum = _wh
            else:
                _st.xminimum = _dw
                _st.xmaximum = _dw
                _st.ypos = _dy
                ## 2026-11-19 第九刀：框高定 369（见 saywindow_height 注释），行距保持等比。
                _st.line_spacing = int(6 * s)

    def chalk_yalign(i):
        """ch3_wall_materials 九档粉笔词纵向位置随字号档位收放（2026-11-07 主人裁定）。

        几何依据（真实读数，非估算）：
          say 窗高 = int(gui.textbox_height × s)、底边贴底（_apply_saywindow_scale 同步）
            ⇒ 窗顶 y = 1080 − 240·s｜s=0.75/1.0/1.25/1.5/1.75 → 900/840/780/720/660
            （2026-11-19 基准由 300 改 240，窗顶整体下移 60·s；本函数只算相对
             屏幕的比例位置，窗变矮只会加大末字底与窗顶的余量，不产生新的遮挡）
          Position(xalign=.5, yalign=v) 同时设 ypos 与 yanchor=v（锚点取同值）
            ⇒ 字顶 = v·(1080−42)、字底 = v·(1080−42)+42（42＝{size=42} 实际字高）
        固定数值只对 1.0 档成立：0.130…0.660 的末档字底 727 在 1.75 档（窗顶 555）
        会被 92% 暗底窗压住「孪生／美国／帽子」（真机 s=1.75 实锤）⇒ 两端点随 s 线性收放：
          y1(s) = 0.130 − 0.040·(s−1)｜1.0 档 0.130（原舒展值）／1.75 档 0.100
          y9(s) = 0.660 − 0.256·(s−1)｜1.0 档 0.660（原舒展值）／1.75 档 0.468
        各档末字底 vs 窗顶余量：0.75→61 / 1.0→53 / 1.25→44 / 1.5→36 / 1.75→27（px）
        ⛔ 只算坐标：不改词、不改文案、不产生计数（零分母）；s 越出档位表时钳到 [0.75, 1.75]。
        """
        s = getattr(preferences, "text_size_scale", 1.0)
        s = max(0.75, min(1.75, s))
        _y1 = 0.130 - 0.040 * (s - 1.0)
        _y9 = 0.660 - 0.256 * (s - 1.0)
        return _y1 + (_y9 - _y1) * (i - 1) / 8.0

    def _apply_history_scale(s):
        """历史页条目框随档等比（2026-10-17 · say 窗口等比的同族修复）。
        1.75 档正文 57px、条目框固定 210 高 → >76 字（4 行）条目溢出框外
        与下一条重叠（历史页伤害主源）。条目框等比 int(210×s) 后 1.75 档容
        5 行×19 字=95 字，消除绝大多数重叠。
        ⛔ name/text 区几何本轮不动：viewport 恒 1380（game_menu_viewport），
          字放大后横向容量必然缩水，name 等比会引发 text_xpos/width 链式
          挤压（446+1110=1556>1380）——57px 名牌在 233 宽内换行竖排为
          已知瑕疵（可读），与 96–120 字残余溢出一并留待历史页布局
          重构时统一处理（另行立项）。
        NVL 屏全库零使用（0 条 nvl 语句）不修。
        1.0 档写入值＝init 定义值（210）＝零回归。
        """
        try:
            _st = renpy.style.get_style("history_window")
        except Exception:
            return
        _h = int(210 * s)            # gui.history_height
        _st.yminimum = _h
        # ⛔ 不设 ymaximum：重构后条目 vbox 由内容自适应撑开（name 顶行 +
        #    text 全宽多行），设上限会把长条目重新夹死溢出重叠（本轮实证）。

    def _namebox_sync_from_prefs():
        """config.build_styles_callbacks：每次样式 build 后按当前档位重设。
        （v5 实证 setattr 作用于 build 后实例；挂此回调避免 rebuild 后
          被 init 定义值（260/56）冲回。）
        2026-10-17 起兼管 say 窗口等比（_apply_saywindow_scale，无 rebuild）。
        """
        _s = getattr(preferences, "text_size_scale", 1.0)
        _apply_saywindow_scale(_s)
        _apply_history_scale(_s)
        _apply_namebox_scale(_s, do_rebuild=False)

    try:
        config.build_styles_callbacks.append(_namebox_sync_from_prefs)
    except Exception:
        pass

    # 启动即同步（persistent 的 scale 可能非 1.0，Character 重建后需恢复注入）
    # 2026-10-17：skip_rebuild=True——init 期样式未 build，rebuild 纯白跑（省 ~100ms）；
    #   setattr 由启动期 build_styles 吸收，冷启动档位由 build_styles_callbacks 兜底。
    apply_text_scale(skip_rebuild=True)

style window is default
style say_label is default
style say_dialogue is default
style say_thought is say_dialogue
style narration is say_dialogue   # 旁白：继承 say_dialogue 的位置/尺寸，仅覆盖颜色
                                  # ⚠ 旁白由 data/characters.rpy 的 narrator(what_style="narration") 选中；
                                  #   切勿在上方 say screen 里用 `if who is None: style "narration"`——
                                  #   widget_properties 会在 slast.py 覆盖 screen 内 style，该分支永远无效。

style namebox is default
style namebox_label is say_label

## 2026-09-13 设计说明 B 段：思源宋体 Regular + 字距 2px。
## ⚠ Ren'Py 8.5.3 无 letterspacing 参数，字母间距用 kerning 实现（单位：像素）。
style namebox_label:
    font "fonts/SourceHanSerifSC-Regular.otf"
    kerning gui.name_kerning


style window:
    xalign 0.5
    xsize gui.textbox_width      # 2026-09-13：显式宽度（原 xfill True），便于描边定位
    yalign gui.textbox_yalign
    ysize gui.textbox_height

    ## 2026-09-13 设计说明 A 段：92% 暗色底 + 2px 金描边。
    ## ⚠ 三条实测教训（Ren'Py 8.5.3），勿再踩：
    ##   (1) Frame 收四个独立 int，不是 4 元组。`Frame(img, (4,4,4,4), ...)` 把 tuple 当 left，
    ##       渲染期 `left < right` 抛 TypeError: '<' not supported between 'int' and 'tuple'。
    ##       （imagelike.py:145-248 Frame.__init__(image, left, top, right, bottom, ...)）
    ##   (2) `outline` / `outline_color` 是 Text 专属属性，全库仅 text.py 引用；
    ##       挂在 Frame 上被静默忽略 —— **不报错、lint 全绿、但不出描边**。
    ##       → 描边只能烘焙进 9-slice 切图（见 tools/_bake_ui_outline.py），
    ##         border=4 时金线须落在 cols 0-3 / rows 0-3 / rows H-4..H-1。
    ##   (3) 本 SDK 无 RoundRect/LinearGradient，PNG 实测为直角实心矩形（alpha 全域 228），
    ##       「圆角」与「顶部内光」均无法实现，故省略。
    background Frame("images/ui/ui_dialog_box.png", 4, 4, 4, 4,
                     background=gui.dialog_bg,
                     xalign=0.5, yalign=1.0)

style namebox:
    xpos gui.name_xpos
    xanchor gui.name_xalign
    xsize gui.namebox_width
    ypos gui.name_ypos
    ysize gui.namebox_height

    ## 2026-09-14 方案 B：base style 用双层 Composite + TintMatrix 兜底染 accent 金，
    ##   与 namebox_<code> 循环（:174-180）同款结构，仅颜色换成 gui.accent_color。
    ## ⚠ ui_name_box.png 已归档为 .bak.t22（方案 B 拆成 fill + border 两层），
    ##   继续引用会导致 Frame 加载失败、真机渲染 "Couldn't find 'ui_name_box.png'" 报错文字
    ##  （2026-09-14 T24 主人发现，P0 修复）。
    ## 🔴 2026-11-19 第五刀：Composite → Frame(list) 九宫格，宽度随姓名自适应
    ##   （与 namebox_<code> 循环同款；外框厚度 8 px ⇒ border=8）。
    background Transform(
        Frame("images/ui/ui_name_box_9slice.png", 8, 8, 8, 8),
        matrixcolor=TintMatrix(gui.accent_color))
    padding gui.namebox_borders.padding

style say_label:
    properties gui.text_properties("name", accent=True)
    xalign gui.name_xalign
    yalign 0.5

style say_dialogue:
    properties gui.text_properties("dialogue")

    xpos gui.dialogue_xpos
    xsize gui.dialogue_width
    ypos gui.dialogue_ypos

    adjust_spacing False

    ## 2026-11-19 专业排版对齐：行距按实测 44px（1.33×33）偏紧，补 +6px → 50px（1.52×）。
    ##   基准：正文行高 1.4–1.6×（UIGuides / Bringhurst 系；中文正文同理），
    ##   Ren'Py 默认行高≈1.33×；本作补齐到 1.52×，3 行仍净空 52px（240 框）。
    ##   ⚠ 由 _apply_saywindow_scale 按档位等比写入（int(6*s)），勿只改此处。
    line_spacing 6
    drop_shadow (2, 2)                  # 2026-09-13 设计说明 C 段：统一 2px 描边保暗底读性
    drop_shadow_color gui.text_outline

style narration:
    color gui.narration_color   # 方案 C：#c8bfae，与对话色 #ece7dd 拉开层次，对比度 6.2:1
    drop_shadow (2, 2)
    drop_shadow_color gui.text_outline

## 2026-09-13 设计说明 C 段：内心独白 = 暗紫 #b9a0d4，区别于旁白的暖灰（主观心理 vs 客观叙述）。
style thought is narration
style thought:
    color gui.thought_color

## 2026-09-14 P1-4：关键词样式（{kw}...{/kw} 使用）
## bold+underline 是样式属性，通过 style="kw" 传入 Text()；
## Text() 构造器不直接接受 bold/underline 关键字参数（Ren'Py 8.5.3）。
style kw is narration:
    bold True
    underline True

## 内心独白角色。⚠ **不改剧本**：现有叙述行仍走 narrator（what_style="narration"）；
## 该角色仅作预留，后续需要独白时逐句显式改用 inner，避免把客观叙述误判为主观心理。
define inner = Character(None, what_style="thought")

## 输入屏幕 ########################################################################
##
## 此屏幕用于显示 renpy.input。prompt 参数用于传递文本提示。
##
## 此屏幕必须创建一个 id 为 input 的输入可视控件来接受各种输入参数。
##
## https://doc.renpy.cn/zh-CN/screen_special.html#input

screen input(prompt):
    style_prefix "input"

    window:

        vbox:
            xanchor gui.dialogue_text_xalign
            xpos gui.dialogue_xpos
            xsize gui.dialogue_width
            ypos gui.dialogue_ypos

            text prompt style "input_prompt"
            input id "input"

style input_prompt is default

style input_prompt:
    xalign gui.dialogue_text_xalign
    properties gui.text_properties("input_prompt")

style input:
    xalign gui.dialogue_text_xalign
    xmaximum gui.dialogue_width


## 选择屏幕 ########################################################################
##
## 此屏幕用于显示由 menu 语句生成的游戏内选项。参数 items 是一个对象列表，每个对
## 象都有字幕和动作字段。
##
## https://doc.renpy.cn/zh-CN/screen_special.html#choice

## 2026-11-20：选项组入场——自下方 8px 轻抬 + 淡入 0.16s。
##   落位方式对齐「手帐页落下」的质感，不做弹跳、不回弹（干冷白描，不抢戏）。
transform choice_intro:
    alpha 0.0
    yoffset 8
    easeout 0.16 alpha 1.0 yoffset 0

screen choice(items):
    style_prefix "choice"

    vbox:
        at choice_intro
        ## EP-02 · S03：色盲模式下按选项索引前置符号（第 1/2/3 项 → ●◆▲，
        ## 第 4 项起循环 primary）。关闭时 cb_choice_label 原样返回 caption，
        ## 渲染路径与默认完全一致（零差异）。符号与文字并排，不替换文字。
        ## 2026-11-20：接线 UI 音效（与 navigation 同约定）——
        ##   点击 → action 首项 play_ui_sfx("click")；悬停 → hovered play_ui_sfx("hover")。
        ##   Ren'Py 8.5.3 的 textbutton 无 activate 状态（引擎只发 idle/hover/insensitive），
        ##   故按下态改由 systems/ui_choice_button.rpy 的 PressButton 自绘（压暗＋顶部内阴影）。
        for _cb_idx, i in enumerate(items):
            add choice_press_button(cb_choice_label(_cb_idx, i.caption), [Function(play_ui_sfx, "click"), i.action])


style choice_vbox is vbox
style choice_button is button
style choice_button_text is button_text

style choice_vbox:
    xalign 0.5
    yalign 0.5

    spacing gui.choice_spacing

style choice_button is default:
    properties gui.button_properties("choice_button")
    ## 2026-11-19 第十二刀：padding 收窄以适配 60px 切片（旧 40/14 会把条撑到 77px）
    xpadding 24
    ypadding 5
    hover_xoffset 4

style choice_button_text is default:
    properties gui.text_properties("choice_button")

    ## 2026-11-19 第十二刀：字体从 simhei 黑体改为与名牌/追记同族的 Serif，
    ##   消掉「正文宋/名牌宋/选项黑」的三体混排（旧行：font "fonts/simhei.ttf"）。
    ## 2026-11-20：多行选项的行距 4px，避免两行贴在一起（单行不受影响）。
    line_spacing 4
    drop_shadow (2, 2)
    drop_shadow_color gui.text_outline


## 快捷菜单屏幕 ######################################################################
##
## 快捷菜单显示于游戏内，以便于访问游戏外的菜单。

## ===========================================================================
## 2026-09-14 P2-8：快捷栏按钮——图标优先，缺图文字兜底
## ---------------------------------------------------------------------------
## 图标落位 images/ui/icons/icon_*.png（v3.6 §3.1.3，24×24 暗金线性，1px 线宽）。
##   · 切图存在 → imagebutton：40×32 热区，24px 图标居中；hover 用 TintMatrix 染亮金，
##     selected 染选中金（自动模式等开关态）。
##   · 切图缺失 → 回退 textbutton 文字（当前无 icons 目录，线上即走此分支，0 崩溃风险）。
## 美术只需把对应 icon_*.png 放进 images/ui/icons/ 即自动切换，无需改代码。
## ===========================================================================
screen quick_icon_btn(icon, txt, btn_action, btn_alternate=None):
    $ _icon_path = "images/ui/icons/" + icon
    if renpy.loadable(_icon_path):
        imagebutton:
            style "quick_button"
            background None
            xysize (40, 32)
            ## 甲4（2026-10-25）：只让不透明像素可点。图标缺图时 focus_mask_for() 返回 None
            ## ⇒ 自动退回矩形判定（⛔ 不能因为缺图就点不动）。
            focus_mask focus_mask_for(_icon_path)
            idle Transform(_icon_path, xysize=(24, 24))
            hover Transform(_icon_path, xysize=(24, 24), matrixcolor=TintMatrix("#f3e2bc"))
            selected_idle Transform(_icon_path, xysize=(24, 24), matrixcolor=TintMatrix("#e8cf9a"))
            selected_hover Transform(_icon_path, xysize=(24, 24), matrixcolor=TintMatrix("#f3e2bc"))
            action btn_action
            if btn_alternate is not None:
                alternate btn_alternate
            tooltip txt
    else:
        if btn_alternate is not None:
            textbutton txt action btn_action alternate btn_alternate
        else:
            textbutton txt action btn_action


screen quick_menu():

    ## 确保该菜单出现在其他屏幕之上，
    zorder 100

    ## 2026-09-14 改善6：隐藏UI走引擎原生 HideInterface（H键/鼠标中键亦可触发）
    if quick_menu:

        hbox:
            style_prefix "quick"
            style "quick_menu"

            ## P2-8：统一走 quick_icon_btn（有图标用图标，缺图回退文字）
            use quick_icon_btn("icon_back.png", _("回退"), Rollback())
            ## 自动模式开关（Preference toggle 自带 selected 态，图标模式显示选中金）
            use quick_icon_btn("icon_auto.png", _("自动"), Preference("auto-forward", "toggle"))
            ## 快进：常态 Skip()，长按 alternate 为 fast 确认跳过
            use quick_icon_btn("icon_fastforward.png", _("快进"), Skip(), Skip(fast=True, confirm=True))
            use quick_icon_btn("icon_history.png", _("前文"), ShowMenu('history'))
            ## 2026-09-15 G-01：手帐鼠标入口（原仅 S 键，鼠标玩家触达不到 H/R/U/时间轴）。
            ## 与 say screen 的 S 键行为对齐；缺图标走文字回退。
            ## 2026-09-18 修复：统一为 3D 翻页手帐 overlay（_standalone=True + 独立 tag）。
            use quick_icon_btn("icon_notebook.png", _("手帐"), [SetVariable("journal_closed", True), Function(renpy.show_screen, "notebook_3d_screen", _standalone=True, _tag="journal_ovl")])
            ## 2026-10-02：结案簿回看（2026-11-19 改名，原「我的态度」）——随时回看玩家自己的判断（复用 E6 收据取数，只读）。
            ## 图标缺省回退成文字按钮（quick_icon_btn 内 renpy.loadable 判定）。
            use quick_icon_btn("icon_stance.png", _("结案簿"), Show("my_stance_screen"))
            ## 2026-10-02：统一卡关求助——聚合内心独白倾向 + 手帐元提示方向（只给方向不给答案）。
            use quick_icon_btn("icon_hint.png", _("提示"), Show("stuck_helper_screen"))
            ## 2026-10-02：私人手札——玩家自由写一句自己的猜想，纯记录零判定，E6 收据摊出。
            use quick_icon_btn("icon_notebook.png", _("手札"), Show("private_notebook_screen"))
            ## 2026-11-07：改指新屏（原指 foreshadowing_log_screen，2026-10-02 旧屏）。
            ## 改因＝旧屏按「抵达层」门控，fs3/fs4 在 L5 一进门就写出「他才是主谋」「主谋即神」，
            ## 抢在玩家走完 L5 之前给结论。判据＝真相圣经《约束 #9 详解》判定刀
            ## 「系统做完这一步后，玩家还需要做那个判断吗」⇒ 不需要 ⇒ 属代劳（⛔）。
            ## 新屏数据源 FORESHADOWING_POINTS（6 条、第一人称、按周目 reveal_week 门控、只给违和感）。
            ## 旧屏文件保留备查，两处入口均已撤（另一处见 toolbox_menu）。
            use quick_icon_btn("icon_foreshadow.png", _("伏笔"), Show("thought_cabinet_screen"))
            ## 2026-10-03：双版本重现——同一幕"第一遍所见 vs 高层回看"并排 diff，
            ## 翻出叙述层差异 → 授 R09/R10 读法钥匙（LP 两面为加码项只留痕不授钥匙）。
            ## 只在当前层 ≥ 最低揭示层时开放（低于则不显示，避免提前剧透）。
            if current_layer() >= 4:
                use quick_icon_btn("icon_dual.png", _("对照"), Show("dual_version_compare_screen"))
            ## 2026-10-03：理性边界陈列馆——死结局/被推翻读法/永久未解三区陈列。
            ## 只读回看、不判对错；被推翻结论（RETRO）与永久未解产生后才显意义。
            if current_layer() >= 3:
                use quick_icon_btn("icon_mem.png", _("陈列"), Show("memory_chamber_screen"))
            ## 2026-10-03：今镜家关系网——17 人节点剪影揭名（随 H 线索显影）。
            ## 开局即可看骨架，人名/关系随线索收集逐步揭名；死者留图。
            if current_layer() >= 1:
                use quick_icon_btn("icon_family.png", _("关系"), Show("family_tree_screen"))
            use quick_icon_btn("icon_save.png", _("留底"), ShowMenu('save'))
            ## 2026-11-20：叙事化改名（规格：叙事内文案不用「读档」）。
            ##   缺图标时该处回落为文字按钮，5 字仍在 1920 内（真机截图核过）。
            use quick_icon_btn("icon_load.png", _("回到选择点"), ShowMenu('load'))
            use quick_icon_btn("icon_settings.png", _("设置"), ShowMenu('preferences'))
            ## 2026-09-14 改善6：隐藏UI（引擎原生：隐藏全部窗口，按H/点击恢复）
            use quick_icon_btn("icon_close.png", _("隐藏"), HideInterface())
            ## ⚠️ 8.5.3 无 ToggleFullScreen 这个 action —— 真机运行即报
            ##    NameError: name 'ToggleFullScreen' is not defined（lint 全绿，
            ##    只有真机截图才暴露，2026-09-13 实测）。官方写法见
            ##    common/00preferences.rpy docstring：Preference("display","toggle")
            ##    内部映射到 ToggleField(_preferences, "fullscreen")（:311）。
            ## 全屏无对应线性图标（v3.6 §3.1.3 清单未列），保留文字按钮
            textbutton _("全屏") action Preference("display", "toggle")
            ## 2026-09-16 修复：原写 Return() —— 只在 game_menu 弹层（存档/读档/设置…）
            ## 内部才有效；quick_menu 是游戏覆盖层，其下无"菜单"可退，Return() 静默 no-op。
            ## 改 MainMenu()（同 :1466 「◆ 回到卷首」写法），直接跳 main_menu 屏幕。
            use quick_icon_btn("icon_exit.png", _("回到卷首"), MainMenu())


## 此代码确保只要用户没有主动隐藏界面，就会在游戏中显示 quick_menu 屏幕。
init python:
    config.overlay_screens.append("quick_menu")
    ## 三个状态指示器（idle 箭头 / 自动进度 / 快进提示）均为 overlay
    config.overlay_screens.append("idle_arrow")
    config.overlay_screens.append("auto_advance_bar")
    config.overlay_screens.append("skip_indicate")

    ## 🔴 2026-10-07 主人裁定：**「分层场景视觉畸变」（演出遮罩）整体取消**——
    ##    六层全屏色罩屏 layer_visual_overlay 连同 transform／死变量 visual_layer／
    ##    死函数 set_visual_layer·get_layer_tint·get_layer_bgm／死 label enter_next_layer
    ##    一并从 systems/layer_visual_distortion.rpy 移除，该 .rpy 已删
    ##    （备份 systems/layer_visual_distortion.rpy.bak_20261007_layervis）。
    ##    ⛔ 旧注「要恢复分层染色，把下一行改回 append」**作废**——源文件都没了，
    ##    要恢复得先重建该文件；出处见 §设计报告 1.3（圣经依据 §0.2 第 2 句）。
    ##    （顶部真相层计量器 truth_layer_meter 是另一回事，不受影响；见下行。）
    ## 真相层辉光管计量器（命运石之门 Divergence 风）：常驻右上角；
    ## ⛔ 2026-10-02 修——screen truth_layer_meter 写好却从未 show（死 screen），
    ##   此前所有层名/L5问号/闪光/拿R微涨逻辑玩家一个像素都看不到。现挂 overlay 常驻。
    # config.overlay_screens.append("truth_layer_meter")  # 2026-10-07 主人裁定停挂：该面板常驻浮在画面（含 CG）上，影响观感；screen 定义保留在 systems/truth_layer_meter.rpy:94，想临时回看把本行开头的 # 去掉即可。
    ## 2026-09-15 I-02：快进指示去重——关闭模板 skip_indicator（左上"正在快进 ▸▸▸"），
    ## 只留自定义 skip_indicate（右下 SKIPPING，呼吸不抢注意力）。
    ## 真机实测（warp + 强制渲染截图）：双显确认（左上 517 / 右下 853 亮像素）。
    ## 🔄 2026-10-07 真相层渐晕（vignette）已迁至独立文件 systems/layer_vignette.rpy
    ##    （screen layer_vignette_overlay + 挂载 + 升层瞬闪转场），此处不再内联。


    config.skip_indicator = False

    ## ======================================================================
    ## 2026-09-14 P0-3：键位映射对齐 v3.6 §4.1
    ## ----------------------------------------------------------------------
    ## 默认键位冲突：Tab 默认=切换快进(toggle_skip)，S 默认=截图(screenshot)。
    ## 设计要求：Tab=历史，S=手帐，Ctrl(按住)=快进，F=全屏。
    ## ======================================================================
    ## Tab 从 toggle_skip 移除；快进统一用 Ctrl(按住=skip)，不再设「快进模式开关」键
    ## （快捷栏「快进」按钮仍可鼠标点击切换，不受影响）
    config.keymap["toggle_skip"] = []
    ## S 从截图移除（避免按 S 开手帐时误截图）；截图改到 F12
    config.keymap["screenshot"] = ["K_F12"]
    ## F = 切换全屏/窗口（同时保留默认 F11 与 Alt+Enter）
    config.keymap["toggle_fullscreen"] = ["K_f", "K_F11", "alt_K_RETURN", "alt_K_KP_ENTER"]
    ## Ctrl(按住)快进保持默认 K_LCTRL/K_RCTRL，无需改动；此处显式声明确认
    if "K_LCTRL" not in config.keymap["skip"]:
        config.keymap["skip"].append("K_LCTRL")
    if "K_RCTRL" not in config.keymap["skip"]:
        config.keymap["skip"].append("K_RCTRL")

    ## 2026-09-14 改善4 + P1-4：自定义 text tag（关键词 / 矛盾证词）
    ## 剧本用法：
    ##   {kw}关键词{/kw}        → 下划线+加粗+轻微抖动（不靠颜色，符合色盲安全）
    ##   {contradict}矛盾证词{/contradict} → 红字+删除线+前置竖线（红+形状/纹理，不只靠红）
    ## 2026-09-15 真机修复：签名必须为 (tag, argument, contents) 三参——8.5.3 引擎
    ##   apply_custom_tags 只传三参；曾误带第四参 done 导致 TypeError（探针首轮发现）。
    ##   contents 是 token 列表（(TEXT, 字符串) / (TAG, "tag=value") / (DISPLAYABLE, d)），
    ##   须拼接 TEXT token 取出纯文本；返回值须为 token 列表（嵌 displayable 时）或可再
    ##   tokenize 的字符串。
    def _kw_tag(tag, argument, contents):
        ## P1-4：关键词用 At 包裹 Text，挂 kw_shake transform 实现 1px 水平微抖；
        ## bold+underline 通过 style="kw" 传入（Ren'Py 8.5.3 Text() 构造器不直接接受
        ## bold/underline 关键字参数，它们是样式属性，需用 style= 传递）。
        _txt = "".join(v for t, v in contents if t == renpy.text.text.TEXT)
        return [(renpy.text.text.DISPLAYABLE,
                 At(Text(_txt, style="kw"), kw_shake))]

    def _contradict_tag(tag, argument, contents):
        ## 矛盾证词：红字 + 删除线 + 前置竖线符号（┃）
        ## 竖线=形状，删除线=纹理，红=辅助——三重编码，色盲玩家可由形状/纹理识别
        ## ⚠ 返回值必须是 (kind, value) token 列表（apply_custom_tags 直接遍历，不 re-tokenize）
        _txt = "".join(v for t, v in contents if t == renpy.text.text.TEXT)
        return [
            (renpy.text.text.TAG, "color=#c84040"),
            (renpy.text.text.TAG, "s"),
            (renpy.text.text.TEXT, "┃ " + _txt),
            (renpy.text.text.TAG, "/s"),
            (renpy.text.text.TAG, "/color"),
        ]

    config.custom_text_tags["kw"] = _kw_tag
    config.custom_text_tags["contradict"] = _contradict_tag
    ## ------------------------------------------------------------------
    ## 补 E（2026-10-25）：{fact} 红·不可驳 ／ {claim} 蓝·可驳
    ## ------------------------------------------------------------------
    ## 语义（与宪法同构，⛔ 勿混用）：
    ##   {fact}  = 现象层陈述 —— 不可驳（C7 现象层不可改）
    ##   {claim} = 归因层推测 —— 玩家可驳（归因开放）
    ##
    ## 🔴 三条硬约束：
    ##   ① ⛔ 颜色只标「可驳/不可驳」，**不标对错**（C17）。蓝＝"可被质疑"，
    ##      ⛔ 绝不是"这是错的"。
    ##   ② ⛔ 不得用来暗示「这里有问题」——红蓝是逻辑地位的常态标注，
    ##      ⛔ 不是"重点句高亮"。
    ##   ③ ✅ 色盲安全：红加【】、蓝加〔〕，形状独立于颜色可辨
    ##      （与 `_contradict_tag` 的「红+删除线+┃」同思路）。
    ##
    ## ⚠️ 定制为 (tag, argument, contents) 三参 —— 8.5.3 的 apply_custom_tags
    ##    只传三参（见上方 `_kw_tag` 的 2026-09-15 真机修复注记）。
    ## ------------------------------------------------------------------
    ## 补 F（2026-11-15）：fact/claim 的 textshader 视觉强化（借鉴清单 §二十一·E①）
    ## ------------------------------------------------------------------
    ## 取证＝Ren'Py 官方 textshaders.html；**官方原文就建议**「让现象层更硬、归因层更软」。
    ## 混用前置已真机验证（临时工程 2026-11-15 用例 A–D）：
    ##   A {shader=} 包 {fact} → lint+运行期 clean
    ##   B Character 整段 what_textshader 含 {fact} → clean
    ##   C _fact_tag 返回序列内插 {shader=...}（局部挂载）→ clean
    ##   D 带参数 shader（wave:u__amplitude=…/jitter:…/offset:u__offset=…）→ clean
    ## ⇒ 本仓自定义 tag 不触发官方「text block 要么用要么不用 shader」混用禁令。
    ##
    ## 🔴 宪法边界（借鉴清单 §二十一·F，主人 textshader_full 裁定「严守 shader 不塞语义」）：
    ##   可驳/不可驳的**语义已由颜色+【】〔〕承载**；shader **只加呈现质感**，不加新信息。
    ##   fact=offset 轻微位移（"不可撼动"的视觉隐喻）/ claim=wave 小振幅（"可质疑"的视觉隐喻）
    ##   —— 与官方建议同形，是「同一文字的另一种画法」，⛔ 不暗示「这句是真/假」。
    ##
    ## ⚠️ 默认**关闭**：视觉强化需主人真机目检确认可读性（我无人眼，⛔ 不把未目检效果默认推玩家）。
    ##   主人目检满意后改 True 即全量生效；不满意改回 False 零残留（shader tag 由 _fact_tag 动态拼）。
    ##   ⚠️ u_text_time 是 8.6 新增，本仓锁 8.5.3 **不可用**（用 u_time）——本实装不依赖它。
    ##   ⚠️ 用模块级全局变量而非 config.*：Ren'Py 的 config 是受限对象，挂自定义属性会报
    ##   「config._x is not a known configuration variable」（2026-11-15 lint 实证）。呈现层运行期开关，
    ##   ⛔ 不需存档持久化 ⇒ 不用 define/default。
    _fact_claim_shader = False   # 主人真机目检后改 True 启用
    # 参数极轻量（远小于官方默认：wave 默认 amplitude=5，此处 1.2；jitter 默认 (3,3)，此处 (0.5,0.5)）
    _fact_shader = "offset:u__offset=0.0, 0.6"          # fact：轻微下沉=不可撼动
    _claim_shader = "wave:u__amplitude=1.2:u__frequency=1.0:u__wavelength=30"  # claim：小振幅轻摆=可质疑

    def _fact_tag(tag, argument, contents):
        """红·不可驳：现象层陈述。只改颜色与括注（+可选 shader 质感），不改文字内容。"""
        _txt = "".join(v for t, v in contents if t == renpy.text.text.TEXT)
        _out = [
            (renpy.text.text.TAG, "color=#d85454"),   # 4.79:1 vs 框底（AA 正文级；原 #c84040 仅 3.84）
        ]
        if _fact_claim_shader:
            _out.append((renpy.text.text.TAG, "shader=" + _fact_shader))
        _out.append((renpy.text.text.TEXT, "【" + _txt + "】"))
        if _fact_claim_shader:
            _out.append((renpy.text.text.TAG, "/shader"))
        _out.append((renpy.text.text.TAG, "/color"))
        return _out

    def _claim_tag(tag, argument, contents):
        """蓝·可驳：归因层推测。⛔ 不带删除线（它不是"错的"，只是"可被质疑的"）。"""
        _txt = "".join(v for t, v in contents if t == renpy.text.text.TEXT)
        _out = [
            (renpy.text.text.TAG, "color=#5588bd"),   # 5.09:1 vs 框底（AA 正文级；原 #4a7bb0 仅 4.28）
        ]
        if _fact_claim_shader:
            _out.append((renpy.text.text.TAG, "shader=" + _claim_shader))
        # 目检报告「〔〕笔画细、与蓝字同色 ⇒ 醒目度弱于【】」→ 加粗补足
        _out.append((renpy.text.text.TAG, "b"))
        _out.append((renpy.text.text.TEXT, "〔" + _txt + "〕"))
        _out.append((renpy.text.text.TAG, "/b"))
        if _fact_claim_shader:
            _out.append((renpy.text.text.TAG, "/shader"))
        _out.append((renpy.text.text.TAG, "/color"))
        return _out

    config.custom_text_tags["fact"] = _fact_tag
    config.custom_text_tags["claim"] = _claim_tag


default quick_menu = True
## 2026-09-14 改善6：隐藏UI走 Ren'Py 原生 HideInterface（H键/鼠标中键/快捷栏「隐藏」按钮），
##   无需自定义状态变量；引擎自动隐藏全部窗口与 overlay，再按 H 或点击恢复。

style quick_menu is hbox
style quick_button is default
style quick_button_text is button_text

style quick_menu:
    xalign 1.0
    yalign 1.0
    xpadding 18
    ypadding 10
    spacing 6

style quick_button:
    properties gui.button_properties("quick_button")

style quick_button_text:
    properties gui.text_properties("quick_button")
    color '#9a8f7a'
    hover_color '#e8cf9a'
    size int(gui.quick_button_text_size * 0.86)


################################################################################
## 状态指示器（idle 箭头 / 自动进度条 / 快进提示）
################################################################################
##
## Ren'Py 8.5.3 默认模板已移除 idle_arrow / auto_advance_bar / skip_indicate，
## 本项目从零自建。SDK 只提供 Solid / Frame / Bar 三类 displayable
## （无 RoundRect / Circle / VBar / Progress），因此：
##   底框边 → Frame(image, borders, background=, outline=)
##   进度条 → Bar（水平）
##   圆点   → 文本 "●"
## 2026-09-15 字形轮：正文黑体已换官方全量 CN Regular（旧精简版缺 ≡ ⊞ ⊟ ⚙ ⛶ ✕ ▸ 的病灶随之消除）；skip 指示维持文字 SKIPPING、箭头 ▼ ▶。
##
## ⚠️ 8.5.3 三个易踩的坑（实测 lint 验证）：
##   1. padding 是 style-only 属性：DisplayableParser 的 default_properties 只加
##      ui_properties + position_properties 两组（slparser.py:703），box/window
##      组不会自动附加 → `vbox: xpadding 26` / `text: xpadding` / `bar: ypadding`
##      全部报 "is not a keyword argument"。位移一律用 xoffset / yoffset。
##   2. STYLE_PREFIXES（slparser.py:35）是 "hover_" 不是 "hovered_"
##      → 文本态色写 hover_color，写 hovered_color 报 style property is not known。
##   3. displayable 名区分大小写：parser 注册的是 "bar"，写 Bar() 报
##      "is not a keyword argument or valid child"。
##   4. transform 不能作 text/bar 的子语句（它们 nchildren=0，只接受 if/pass）；
##      且 transform 自身 default_properties=False（无 style/无位置属性）。
##      正解：在任意 displayable 上用 `at transform:` 挂 ATL 动画
##      （slparser.py:308 专门处理该分支）。要同时定位 + 动画，用 fixed 外层定位、
##      内层 displayable 上 at transform 动画。
##
## 状态来源：
##   快进  → renpy.config.skipping（"skip"/"fast"/None，见 character.py:660）
##   自动  → renpy.game.preferences.afm_enable and .afm_time
##           （behavior.py:732 的判定条件；renpy.preferences 是模块非实例，
##             无 .get()，8.5.3 实测踩过）
##   idle  → 自造。SDK 无 renpy.idle_seconds；renpy.event 是 ATL 专用语句
##           （atl.py:1990/2129，screen 体里不可用作子语句），故走两个 config 钩子：
##             重置 → config.statement_callbacks：每条剧本语句执行前回调
##                    （ast.py:546），用户点击推进剧本时触发
##             出现 → config.needs_redraw_callbacks：帧循环问要不要重绘
##                    （core.py:2797）；idle 超阈值仅返回一次 True 触发重绘，
##                    之后返回 False，让引擎继续进 idle 省电
init python:
    import time as _ui_time
    ui_idle_stamp = [_ui_time.time()]      # 墙钟戳
    ui_idle_armed = [False]

    def _ui_idle_reset(name):
        ## 预测（prediction）阶段也在执行语句，不能让预测刷新 idle 戳
        if renpy.display.predict.predicting:
            return
        ui_idle_stamp[0] = _ui_time.time()
        ui_idle_armed[0] = False

    def _ui_idle_redraw():
        if _ui_time.time() - ui_idle_stamp[0] > 1.5:
            if not ui_idle_armed[0]:
                ui_idle_armed[0] = True
                return True                   # 首次越阈值：重绘一次让箭头出现
            return False
        ui_idle_armed[0] = False
        return False

    config.statement_callbacks.append(_ui_idle_reset)
    config.needs_redraw_callbacks.append(_ui_idle_redraw)


screen idle_arrow():
    ## 玩家停止操作 1.5s 后出现 ▼（金色浮动 + 呼吸）
    if _ui_time.time() - ui_idle_stamp[0] > 1.5:

        fixed:
            xfill 1.0
            yalign 1.0
            yoffset -46

            text "▼":
                xalign 1.0
                xoffset -26
                color gui.accent_color
                size 15
                at transform:
                    yoffset -3
                    ease 0.9 yoffset 3
                    ease 0.9 yoffset -3
                    repeat
                    alpha 0.55
                    ease 0.9 alpha 1.0
                    ease 0.9 alpha 0.55
                    repeat


screen auto_advance_bar():
    ## 自动播放开启时，底部一条细金线（呼吸）；关闭即消失
    ## ⚠️ 8.5.3 实测：renpy.preferences 是**模块**（renpy/__init__.py:760
    ##    from . import preferences as preferences），没有 .get()；真正的偏好
    ##    实例是 renpy.game.preferences（game.py:438）。自动前进判定见
    ##    display/behavior.py:732 —— afm_time 与 afm_enable 须同时为真。
    if renpy.game.preferences.afm_enable and renpy.game.preferences.afm_time:

        bar:
            style "progressbar"
            xsize 120
            ysize 2
            xalign 0.5
            yalign 1.0
            yoffset -5
            value 1.0
            range 1
            at transform:
                alpha 0.4
                ease 1.1 alpha 1.0
                ease 1.1 alpha 0.4
                repeat


style progressbar:
    background Solid("#2a2317")
    foreground Solid(gui.accent_color)


screen skip_indicate():
    ## 快进中右下角闪 SKIPPING
    if renpy.config.skipping:

        fixed:
            xfill 1.0
            yalign 1.0
            yoffset -44

            text _("快进中"):
                xalign 1.0
                xoffset -18
                font "fonts/SourceHanSansCN-Regular.otf"
                color gui.accent_color
                size 13
                kerning 2
                at transform:
                    alpha 0.2
                    ease 0.4 alpha 1.0
                    ease 0.4 alpha 0.2
                    repeat


################################################################################
## 标题和游戏菜单屏幕
################################################################################

## 导航屏幕 ########################################################################
##
## 该屏幕包含在标题菜单和游戏菜单中，并提供导航到其他菜单，以及启动游戏。

screen navigation():

    vbox:
        style_prefix "navigation"

        xpos gui.navigation_xpos
        yalign 0.6

        spacing gui.navigation_spacing

        ## 2026-09-16 UI 音效接线（v10 补漏）：
        ##   · 点击音 → action Compound 首项 [Function(play_ui_sfx, "click"), 原 action]
        ##   · 悬停音 → on "hovered" action Function(play_ui_sfx, "hover")（须用 button 块，textbutton 不支持 on 子句）
        ##   · 音效文件：audio/sfx/sfx_click.wav + sfx_hover.wav（均已就位）
        ##   · play_ui_sfx 内置 loadable 探测，缺失静默跳过（无崩风险）
        if main_menu:

            button:
                action [Function(play_ui_sfx, "click"), Start()]
                hovered Function(play_ui_sfx, "hover")
                text _("◆ 开始游戏")

        else:

            button:
                action [Function(play_ui_sfx, "click"), ShowMenu("history")]
                hovered Function(play_ui_sfx, "hover")
                text _("◆ 前文")

            button:
                action [Function(play_ui_sfx, "click"), ShowMenu("save")]
                hovered Function(play_ui_sfx, "hover")
                text _("◆ 留底")

        button:
            action [Function(play_ui_sfx, "click"), ShowMenu("load")]
            hovered Function(play_ui_sfx, "hover")
            text _("◆ 读取游戏")

        button:
            action [Function(play_ui_sfx, "click"), ShowMenu("preferences")]
            hovered Function(play_ui_sfx, "hover")
            text _("◆ 设置")

        button:
            action [Function(play_ui_sfx, "click"), ShowMenu("cg_gallery")]
            hovered Function(play_ui_sfx, "hover")
            text _("◆ 档案")

        ## 2026-09-18 修复：3D 翻页手账入口（原 Jump 会中断主菜单交互上下文，
        ##   手帐关闭后脚本流失控直落 start =「点一下就进游戏」；改非阻塞 overlay。
        ##   ⛔ _tag 用独立标识 journal_ovl：若用默认 tag=menu 会与主菜单同名
        ##     tag 互斥，把主菜单 screen 顶掉且手帐关闭后不自动恢复（09-18 实锤）。
        ##   副本：systems/notebook_3d.rpy screen notebook_3d_screen(_standalone=True)）
        if main_menu:
            button:
                # 🔴 2026-10-15 修 Bug：仅标题界面入口归零 journal_current 与筛选
                #   残留态，从主菜单进入 = 全新浏览态；游戏内入口（S 键 / 快捷栏）
                #   **保留**上次浏览页与线索详情视图，符合"重开继续看"直觉。
                # ⛔ 2026-10-21 修 Bug #6：去掉 journal_sel_clue / journal_sel_node
                #   归零——它们本就被 L115「合上手账时清选中态」纪律在会话内清掉，
                #   主菜单入口时值已为 None，归零属多余；仅 day/status_filter
                #   无合上清理机制、会跨会话残留，才需主菜单入口归零。
                # ⛔ 2026-10-21 修 Bug #8：补归零 journal_dir——剧本 ESC（Return()
                #   路径）不走 _journal_force_close，journal_dir 残留 -1 会让主菜单
                #   重开手账瞬间叶片首帧方向闪一下；主菜单入口 = 干净浏览态，
                #   方向归默认右翻 1（与 day/status_filter 同款"主菜单归零、游戏内保留"
                #   语义，游戏内 S 键/快捷栏入口不动）。
                action [
                    Function(play_ui_sfx, "click"),
                    SetVariable("journal_closed", True),
                    SetVariable("journal_current", 0),
                    SetVariable("journal_day_filter", -1),
                    SetVariable("journal_status_filter", -1),
                    SetVariable("journal_dir", 1),
                    Function(renpy.show_screen, "notebook_3d_screen", _standalone=True, _tag="journal_ovl"),
                ]
                hovered Function(play_ui_sfx, "hover")
                text _("◆ 手账（3D）")

        ## 🔴 2026-10-12 撤：旧版手账对比入口（原 :1091-1101）——主人裁定撤下。
        ##   理由：① 本按钮是**旧账**（systems/notebook.rpy）的**唯一入口**
        ##   （旧账 `label open_notebook` 全库无调用者），撤掉后旧账整体零可达；
        ##   ② 旧账底部那个「抽屉」按钮（notebook.rpy:920 `Show("toolbox_menu")`）
        ##   会把玩家送进工具箱里 5 个「模型未初始化 ⇒ 全屏黑 modal」入口
        ##   ⇒ 撤此按钮同时消灭那条软锁路径。
        ##   ✅ 工具箱入口已改挂**新账**：systems/notebook_3d.rpy 底部「抽屉」按钮
        ##   （action `Function(renpy.show_screen, "toolbox_menu")`）。
        ##   ⚠️ 旧账 .rpy 文件本身未删（现零可达，留作对比）；如需连带清理请另行授权。

        ## ⛔ 2026-09-15 删除：暗章主菜单入口移除。
        ##   原因：返回按钮在 call_in_new_context 下失效；玩家裁定"没必要"。
        ##   剧情内两处自动弹出（d4_sizuma show_genealogy / d7_church ch2_show_genealogy）保留。

        ## 2026-11-14「回响」总览入口（标题画面 · 主人后续「补独立收束总览入口」）。
        ##   仅标题显示；零分母只列已解锁收束，无 x/N。用独立 _tag 防与主菜单同名
        ##   tag 互斥（承 :1240 journal_ovl 教训）。
        if main_menu:
            button:
                action [Function(play_ui_sfx, "click"),
                        Function(renpy.show_screen, "nohu_echo_screen", _tag="nohu_echo_ovl")]
                hovered Function(play_ui_sfx, "hover")
                text _("◆ 回响")

        if _in_replay:

            button:
                action [Function(play_ui_sfx, "click"), EndReplay(confirm=True)]
                hovered Function(play_ui_sfx, "hover")
                text _("◆ 结束回放")

        elif not main_menu:

            button:
                action [Function(play_ui_sfx, "click"), MainMenu()]
                hovered Function(play_ui_sfx, "hover")
                text _("◆ 回到卷首")

        ## 2026-12-10：片尾制作人员（仅标题界面；游戏内不显示）
        if main_menu:
            button:
                action [Function(play_ui_sfx, "click"),
                        Function(renpy.show_screen, "credits_roll", _tag="credits_ovl")]
                hovered Function(play_ui_sfx, "hover")
                text _("◆ 制作人员")

        button:
            action [Function(play_ui_sfx, "click"), ShowMenu("about")]
            hovered Function(play_ui_sfx, "hover")
            text _("◆ 关于")

        if renpy.variant("pc") or (renpy.variant("web") and not renpy.variant("mobile")):

            ## “帮助”对移动设备来说并非必需或相关。
            button:
                action [Function(play_ui_sfx, "click"), ShowMenu("help")]
                hovered Function(play_ui_sfx, "hover")
                text _("◆ 帮助")

        if renpy.variant("pc"):

            ## 退出按钮在 iOS 上是被禁止使用的，在安卓和网页上也不是必要的。
            button:
                action [Function(play_ui_sfx, "click"), Quit(confirm=not main_menu)]
                hovered Function(play_ui_sfx, "hover")
                text _("◆ 退出")


style navigation_button is gui_button
style navigation_button_text is gui_button_text
## 2026-09-16 缺口修复：navigation screen 用的是 button+text 结构，SL2 样式前缀
## 传导下 text 子节点实际命中的是 navigation_text（prefix+"_text"），该样式此前
## 未定义 → 文字掉到默认色 #ece7dd 恒亮，navigation_button_text 上的 font/color
## 全部落空（09-16 早间"按钮乱码/颜色"两次修复无效的根因）。别名到
## navigation_button_text 让中文字体与 idle/hover 状态色真正生效。
style navigation_text is navigation_button_text

style navigation_button:
    size_group "navigation"
    properties gui.button_properties("navigation_button")
    ## 2026-11-20：悬停/键盘焦点右移 4px，与选项按钮同一套「位置通道」反馈。
    ##   hover_xoffset 只位移不改布局，vbox/尺寸组不重排。
    hover_xoffset 4

style navigation_button_text:
    properties gui.text_properties("navigation_button")
    ## 2026-09-16 修复：button+text 的 text 子节点应用 button_text style（非 textbutton_text），
    ## 默认无中文字体 → 乱码。显式指定中文字体，与 textbutton 行为对齐。
    font gui.interface_text_font
    ## 2026-09-16 复原版菜单交互（主人拍板）：默认暗色 gui.idle_color #9a8f7a（原版截图采样
    ## #99907f 吻合），悬停亮色 gui.hover_color。撤销同日早间误加的常亮
    ## color "#f3e2bc"——它把明暗状态差吞掉了，导致菜单恒亮、hover 无反馈。
    ## 09-16 续拍板：hover_color 由暖金 #e8cf9a 改为暖白 #f3e2bc（= 撤销前那版亮色），
    ## 要的是「白色的亮的字体」而非暖金，定义已移到 gui.rpy:44（备份 gui_rpy_backup_20260916_hover.rpy）。
    idle_color gui.idle_color
    hover_color gui.hover_color
    selected_color gui.selected_color


## 标题菜单屏幕 ######################################################################
##
## 用于在 Ren'Py 启动时显示标题菜单。
##
## https://doc.renpy.cn/zh-CN/screen_special.html#main-menu

screen main_menu():

    ## 此语句可确保替换掉任何其他菜单屏幕。
    tag menu

    ## 主菜单背景音乐：进入主菜单即播放 OP（语义名 "op"，曲目单点定义在 data/audio_map.rpy 的 CUE 表）
    ## 换曲只改 OP_TRACK 一行，此处不用动；游戏内 play_bg 会接管/停止 music 通道
    ## 2026-09-13 修复：主菜单曲每次进入即解锁（档案·音乐鉴赏中可见）
    ## 2026-09-14 单点化：OP 路径/track_id 改由 cue_id()/play_cue() 提供，消除硬编码
    on "show" action [Function(unlock_music, cue_id("op")), Function(play_cue, "op"),
                      ## 2026-12-10：首次进标题弹一次内容警示（persistent 标记，确认一次即止）
                      If(not getattr(persistent, "content_warning_ack", False),
                         Function(renpy.show_screen, "content_warning_notice", _tag="cw_ovl"),
                         NullAction())]

    add gui.main_menu_background at mainmenu_bg_zoom
    # 特效 P2-8：主菜单浮尘光点（纯 UI 氛围）。用 add 而非 renpy.show——
    #   renpy.show 落 main layer，menu 在 gui layer 且背景不透明，光点会被完全遮住；
    #   放在 screen 树内随菜单一起增删，无需 _off。
    add SnowBlossom("vfx_spark_img", count=40, border=40,
                    xspeed=(-10, 10), yspeed=(-20, -60), start=2.0, fast=True)

    ## ⛔ mm_cast「角色群像剪影」未启用（2026-09-14 主人裁定：先不实装，系统留档打磨）。
    ## 启用时取消下面两行注释：
    ##   add Solid("#0000004d")
    ##   use mm_cast_layer
    ## 系统与埋点：systems/mm_cast.rpy | tools/mm_cast_mark.py | mark_mm_unlocked() 已埋 15/21

    ## 此空框可使标题菜单变暗。
    frame:
        style "main_menu_frame"

    ## 左上角英文副标题（2026-09-16 复原版：颜色 #b8924a→gui.idle_color #9a8f7a——原版截图
    ## 像素采样 #9f987b 与 idle 色吻合（B 通道 123 排除金色假说）；位置经帽高/左缘反推与
    ## 原版一致（帽顶 y≈33、左缘 x≈124），维持 120/20 不动；字号 30+kerning 3 像素宽度校验吻合）
    vbox:
        xpos 120
        ypos 20
        spacing 14
        text "DARK WINGS":
            color gui.idle_color
            size 30
            kerning 3
            font gui.nameplate_font

    ## use 语句将其他的屏幕包含进此屏幕。标题屏幕的实际内容在导航屏幕中。
    use navigation

    if gui.show_name:

        vbox:
            style "main_menu_vbox"

            ## 主标题（2026-09-16 复核：几何维持 (520,248)@vbox(5,82)——合成验证证明参考截图
            ## 的 logo 就是此参数（内核预测 373×151 vs 实测 382×156，JPEG 泛光容差内吻合）；
            ## 此前据"亮核占比=全内容占比"的链式误推改成的 (393,187)@(60,94) 已撤销）
            add "images/ui/ui_title_logo_gothic.png":
                at mainmenu_title_appear
                size (520, int(520 * 864 / 1811))


style main_menu_frame is empty
style main_menu_vbox is vbox
style main_menu_text is gui_text
style main_menu_title is main_menu_text
style main_menu_version is main_menu_text

style main_menu_frame:
    xsize 540
    yfill True

    background Solid("#0d0a083c")

style main_menu_vbox:
    ## 2026-09-16 复核：维持 (5, 82)——合成验证证明与参考截图一致（见主标题处注释）
    xalign 0.0
    xoffset 5
    xmaximum 1200
    yalign 0.0
    yoffset 82

style main_menu_text:
    properties gui.text_properties("main_menu", accent=True)

style main_menu_title:
    ## 2026-09-13：衬线体 + 宽字距 + 暗金色 + 三层金色光晕（outlines）
    properties gui.text_properties("title")
    font gui.nameplate_font
    size 62
    kerning 14
    color "#b8924a"
    outlines [(2.0, "#b8924a44", 0, 0), (5.0, "#b8924a2e", 0, 0), (9.0, "#b8924a1a", 0, 0)]

style main_menu_version:
    properties gui.text_properties("version")


## 主菜单氛围动画：背景缓慢推拉（Ken Burns）+ 标题暗金色淡入上浮 + outlines 光晕
transform mainmenu_bg_zoom:
    zoom 1.0
    linear 30.0 zoom 1.08
    linear 30.0 zoom 1.0
    repeat

transform mainmenu_title_appear:
    alpha 0.0 yoffset 30
    easein 1.2 alpha 1.0 yoffset 0

## 2026-10-21 P2：game_menu 系屏（关于/存档/读档/设置/历史/帮助）整体淡入。
## 由 screen game_menu 的根 fixed 承载（一处改，五屏生效）。
## ⏱ 时长与 gui.ui_transition_time 保持一致（此处用字面量：transform 定义在 init 期，
##    与 gui.rpy 的 define 求值顺序无保证，故不引用变量，改时长两处同步）。
transform ui_menu_fade:
    alpha 0.0
    linear 0.15 alpha 1.0


## 游戏菜单屏幕 ######################################################################
##
## 此屏幕列出了游戏菜单的基本共同结构。可使用屏幕标题调用，并显示背景、标题和导
## 航菜单。
##
## scroll 参数可以是 None，也可以是 viewport 或 vpgrid。此屏幕旨在与一个或多个子
## 屏幕同时使用，这些子屏幕将被嵌入（放置）在其中。

screen game_menu(title, scroll=None, yinitial=0.0, spacing=0):

    style_prefix "game_menu"

    fixed:
        at ui_menu_fade


        if main_menu:
            add gui.main_menu_background
        else:
            add gui.game_menu_background

        # Let the slot buttons handle right-click before the menu fallback.
        if main_menu:
            key "game_menu" action ShowMenu("main_menu")

        frame:
            style "game_menu_outer_frame"

            hbox:

                ## 导航部分的预留空间。
                frame:
                    style "game_menu_navigation_frame"

                frame:
                    style "game_menu_content_frame"

                    if scroll == "viewport":

                        viewport:
                            yinitial yinitial
                            scrollbars "vertical"
                            mousewheel True
                            draggable True
                            pagekeys True

                            side_yfill True

                            vbox:
                                spacing spacing

                                transclude

                    elif scroll == "vpgrid":

                        vpgrid:
                            cols 1
                            yinitial yinitial

                            scrollbars "vertical"
                            mousewheel True
                            draggable True
                            pagekeys True

                            side_yfill True

                            spacing spacing

                            transclude

                    else:

                        transclude

        use navigation

        textbutton _("返回"):
            style "return_button"

            action Return()

        label title

        # 屏幕四角哥特角花（覆盖 存档/读档/设置/历史 三界面，公共领域纹样染金 #b8924a，2026-09-13）
        add "images/ui/ui_orn_corner_ul.png" xpos 0 ypos 0 size (80, 80)
        add "images/ui/ui_orn_corner_ur.png" xpos 1920 ypos 0 xanchor 1.0 size (80, 80)
        add "images/ui/ui_orn_corner_dl.png" xpos 0 ypos 1080 yanchor 1.0 size (80, 80)
        add "images/ui/ui_orn_corner_dr.png" xpos 1920 ypos 1080 xanchor 1.0 yanchor 1.0 size (80, 80)


style game_menu_outer_frame is empty
style game_menu_navigation_frame is empty
style game_menu_content_frame is empty
style game_menu_viewport is gui_viewport
style game_menu_side is gui_side
style game_menu_scrollbar is gui_vscrollbar

style game_menu_label is gui_label
style game_menu_label_text is gui_label_text

style game_menu_label_text:
    font gui.nameplate_font

style return_button is navigation_button
style return_button_text is navigation_button_text

style game_menu_outer_frame:
    bottom_padding 45
    top_padding 180

    background "gui/overlay/game_menu.png"

style game_menu_navigation_frame:
    xsize 420
    yfill True

style game_menu_content_frame:
    left_margin 60
    right_margin 30
    top_margin 15

style game_menu_viewport:
    xsize 1380

style game_menu_vscrollbar:
    unscrollable gui.unscrollable

style game_menu_side:
    spacing 15

style game_menu_label:
    xpos 75
    ysize 180

style game_menu_label_text:
    size 75
    color gui.accent_color
    yalign 0.5

style return_button:
    xpos gui.navigation_xpos
    yalign 1.0
    yoffset -45


## 关于屏幕 ########################################################################
##
## 此屏幕提供有关游戏和 Ren'Py 的制作人员和版权信息。
##
## 此屏幕没有什么特别之处，因此它也可以作为一个例子来说明如何制作一个自定义屏
## 幕。

screen about():

    tag menu

    ## 此 use 语句将 game_menu 屏幕包含到了这个屏幕内。子级 vbox 将包含在
    ## game_menu 屏幕的 viewport 内。
    use game_menu(_("关于"), scroll="viewport"):

        style_prefix "about"

        vbox:

            ## 2026-09-13: 顶部 logo（原孤儿资源接入复用；4:1 比例随字号缩放）
            add "images/ui/ui_logo_small.png":
                xalign 0.5
                size (int(400 * preferences.text_size_scale), int(100 * preferences.text_size_scale))

            text _("版本 [config.version!t]\n")

            ## gui.about 通常在 options.rpy 中设置。
            if gui.about:
                text "[gui.about!t]\n"

            text _("引擎：{a=https://www.renpy.org/}Ren'Py{/a} [renpy.version_only]\n\n[renpy.license!t]")

            ## 2026-12-10：内容警示随时可重看（首发弹窗的一次性口径不变）
            textbutton _("内容警示"):
                action Function(renpy.show_screen, "content_warning_notice", _tag="cw_ovl")
                text_size 18
                text_color "#cdbfa0"
                text_hover_color "#f3e2bc"


style about_label is gui_label
style about_label_text is gui_label_text
style about_text is gui_text

style about_label_text:
    size gui.label_text_size


## 读取和保存屏幕 #####################################################################
##
## 这些屏幕负责让用户保存游戏并能够再次读取。由于它们几乎完全一样，因此这两个屏
## 幕都是以第三个屏幕 file_slots 来实现的。
##
## https://doc.renpy.cn/zh-CN/screen_special.html#save https://doc.renpy.cn/zh-
## CN/screen_special.html#load

screen save():

    tag menu

    use file_slots(_("留底"), is_save=True)


screen load():

    tag menu

    use file_slots(_("读取游戏"), is_save=False)


init python:
    def _yyza_confirm_slot_delete(page, slot):
        return Confirm(
            _("确定要删除该存档吗？此操作不可恢复。"),
            FileDelete(slot, confirm=False, page=page),
            None,
        )

    @renpy.pure
    class YYZASafeFileLoad(FileLoad):
        def __init__(self, name, confirm=True, page=None, newest=True, cycle=False,
                     slot=False, yyza_autosaved=False):
            super(YYZASafeFileLoad, self).__init__(name, confirm, page, newest, cycle, slot)
            self.yyza_autosaved = yyza_autosaved

        def __call__(self):
            if not self.get_sensitive():
                return

            if not main_menu:
                _page = self.page if self.page is not None else persistent._file_page
                _is_auto_slot = (str(self.name).startswith("auto-") if self.slot
                                 else str(_page) == "auto")
                if (config.autosave_on_quit and not _is_auto_slot
                        and not self.yyza_autosaved):
                    renpy.loadsave.force_autosave()
                if self.confirm:
                    layout.yesno_screen(
                        layout.LOADING,
                        YYZASafeFileLoad(self.name, False, self.page, slot=self.slot,
                                         yyza_autosaved=True),
                    )
                    return

            try:
                return super(YYZASafeFileLoad, self).__call__()
            except Exception as e:
                renpy.log("[save] failed to load %s: %r" % (self.name, e))
                renpy.notify(_("此存档已损坏，无法读取。请选择其他存档。"))

    def _yyza_delete_focused_save():
        # GetTooltip returns the current focus, not the last hovered slot.
        target = GetTooltip()
        if not isinstance(target, tuple) or len(target) != 3 or target[0] != "yyza_file_slot":
            return
        _, page, slot = target
        if page == FileCurrentPage() and FileLoadable(slot, page=page):
            renpy.run(_yyza_confirm_slot_delete(page, slot))


screen file_slots(title, is_save=False):

    default page_name_value = FilePageNameInputValue(pattern=_("第 {} 页"), auto=_("自动存档"), quick=_("快速存档"))
    ## 2026-10-07 四不准则：⛔ 不显示 N1~N4 / E1~E4 编号（剧透"有 4 个关键节点 / N 类结局"）。
    ## 只取"最近"的一个 checkpoint / 结局槽，按钮用叙事文案。
    default _cp_recent_slot = None
    default _end_recent_slot = None
    ## 2026-10-25 甲10：章首直达（chapter-* 槽此前只写不读）
    ## 宪法 C3 零分母：只取**最近一个**，⛔ 不列全章、不显示数量
    default _chapter_recent_slot = None
    python:
        _cp_recent_slot = None
        # Title-menu startup has no active run; use the profile history there.
        _checkpoint_week = (getattr(persistent, "week_ever_reached", 1) or 1) if main_menu else week_count
        if not is_save and _checkpoint_week >= 2:
            try:
                _cp_recent_slot = recent_checkpoint_slot()
            except Exception as _e:
                renpy.log("[screens] 选择点槽探测失败: %r" % (_e,))
        _end_recent_slot = None
        if not is_save:
            _achieved = getattr(persistent, "achieved_endings", None) or ()
            # Keep highest-layer priority, but skip unlocked marks without a save.
            for _ending_layer in range(7, 0, -1):
                if _ending_layer in _achieved:
                    _candidate = "ending-E{}".format(_ending_layer)
                    if named_resume_slot_available(_candidate):
                        _end_recent_slot = _candidate
                        break
        _chapter_recent_slot = None
        if not is_save:
            try:
                _chapter_recent_slot = recent_chapter_slot()
            except Exception as _e:
                renpy.log("[screens] 章首槽探测失败: %r" % (_e,))

    use game_menu(title):

        fixed:

            ## 2026-10-02：回档=改稿主题皮（§6.6）——不重做 UI，只加一行元文案
            ##   把"存档/读档"包装成一行元文案（原「写稿」包装已于 2026-10-10 主人裁定删除：香月不写作——早期遗留、出戏）。
            ## 2026-10-03：二周目起读档文案叙事化为"划掉这一页，重写？"。
            ##   纪律：本作点槽即读、不弹确认框（不增操作成本、不牺牲可用性），
            ##   这句只是旁白式提示，不是 Confirm。
            python:
                if is_save:
                    _slot_meta_line = "记下这一刻。"
                elif week_count >= 2:
                    _slot_meta_line = "抹掉这一段，重来？"
                else:
                    _slot_meta_line = "回到那一刻。"
            text _slot_meta_line:
                style "slot_time_text"
                italic True
                xalign 0.5
                ypos 70

            ## 此代码确保输入控件在任意按钮执行前可以获取 enter 事件。
            order_reverse True

            ## 页面名称，可以通过单击按钮进行编辑。
            button:
                style "page_label"

                key_events True
                xalign 0.5
                action page_name_value.Toggle()

                input:
                    style "page_label_text"
                    value page_name_value

            ## 存档位网格。
            grid gui.file_slot_cols gui.file_slot_rows:
                style_prefix "slot"

                xalign 0.5
                yalign 0.5

                spacing gui.slot_spacing

                for i in range(gui.file_slot_cols * gui.file_slot_rows):

                    $ slot = i + 1
                    $ _slot_exists = FileLoadable(slot)
                    $ _slot_unreadable = _slot_exists and not isinstance(FileJson(slot), dict)

                    button:
                        if is_save:
                            action FileSave(slot, confirm=False)
                        elif _slot_unreadable:
                            action Notify(_("此存档无法读取。请尝试其他存档。"))
                        else:
                            action YYZASafeFileLoad(slot, confirm=False)
                        alternate (Show("slot_context_menu", slot=slot, page=FileCurrentPage()) if _slot_exists else None)
                        tooltip ("yyza_file_slot", FileCurrentPage(), slot)

                        ## 2026-10-03 手稿皮（§6.6）：槽底铺手帐纸纹，FileScreenshot 不透明盖住中部，
                        ## 纸纹只露四周边框＝"存档是一页稿纸"。不压缩略图、不改其尺寸。
                        background "images/ui/journal_paper_l.png"

                        has vbox

                        add FileScreenshot(slot) xalign 0.5

                        text FileTime(slot, format=_("{#file_time}%Y-%m-%d %H:%M"), empty=_("空存档位")):
                            style "slot_time_text"

                        if _slot_unreadable:
                            text _("无法读取"):
                                style "slot_name_text"
                            text "":
                                style "slot_name_text"
                        else:
                            text (FileJson(slot, "yyza_week", empty="", missing="") or FileSaveName(slot)):
                                style "slot_name_text"
                            text FileJson(slot, "chapter", empty="", missing=""):
                                style "slot_name_text"

            ## 用于访问其他页面的按钮。
            vbox:
                style_prefix "page"

                xalign 0.5
                yalign 1.0

                hbox:
                    xalign 0.5

                    spacing gui.page_spacing

                    textbutton _("<") action FilePagePrevious()
                    key "save_page_prev" action FilePagePrevious()

                    if config.has_autosave:
                        textbutton _("自动") action FilePage("auto")

                    if config.has_quicksave:
                        textbutton _("快速") action FilePage("quick")

                    ## range(1, 10) 给出 1 到 9 之间的数字。
                    for page in range(1, 10):
                        textbutton "[page]" action FilePage(page)

                    textbutton _(">") action FilePageNext()
                    key "save_page_next" action FilePageNext()

                ## ── 2026-09-15 选择点独立槽位读取条（真相圣经 L770）─────────
                ## N 节点入口由 systems/autosave.rpy 的 node_autosave() 无声写入
                ## checkpoint-n1~n4（与手动页存档、引擎 auto 轮换槽互不覆写）。
                ## 2026-09-17 更新：方案 B 改进版——仅二周目起显示，且只显示已解锁节点。
                ## 避免初见剧透（显示 N1~N4 = 告诉玩家有 4 个关键节点）。
                ## 按钮文案避免内置字体缺字的「·」符号（项目字形清单）。
                if CurrentScreenName() == "load" and _checkpoint_week >= 2:
                    null height gui.page_spacing

                    hbox:
                        xalign 0.5

                        spacing gui.page_spacing

                        text _("选择点："):
                            style "page_button_text"

                        ## 2026-10-07 四不准则：不显示 N1~N4 编号，只显示"回到上次选择点"。
                        textbutton _("回到上次选择点"):
                            id "yyza_recent_checkpoint"
                            action (YYZASafeFileLoad(_cp_recent_slot, confirm=False, slot=True) if _cp_recent_slot is not None else NullAction())
                            sensitive _cp_recent_slot is not None and renpy.can_load(_cp_recent_slot)

                ## ── 章首存档行（2026-10-25 甲10）──
                ## chapter_autosave() 一直在写 chapter-<id> 槽，但此前**没有任何读取端**＝死代码。
                ## 这里只放一个按钮：文案不点章名（C1 不剧透）、不提数量（C3 零分母）。
                if not is_save and _chapter_recent_slot is not None:
                    null height gui.page_spacing

                    hbox:
                        xalign 0.5
                        spacing gui.page_spacing

                        text _("章节："):
                            style "page_button_text"

                        textbutton _("回到这一章的开头"):
                            action YYZASafeFileLoad(_chapter_recent_slot, confirm=False, slot=True)
                            sensitive renpy.can_load(_chapter_recent_slot)

                ## ── 结局存档行（C-5 · 2026-09-18）──
                ## record_ending 自动写入 ending-E{layer} 命名槽
                ## 2026-10-07 四不准则：⛔ 不显示 E1~E4 编号（剧透"有 N 类结局"）。
                ## 只显示一个"回到结局"按钮（取已达成且有存档的最深结局），变体文字保留。
                if CurrentScreenName() == "load" and _end_recent_slot is not None:
                    null height gui.page_spacing

                    hbox:
                        xalign 0.5
                        spacing gui.page_spacing

                        text _("结局："):
                            style "page_button_text"

                        textbutton _("回到结局"):
                            id "yyza_replay_ending"
                            action YYZASafeFileLoad(_end_recent_slot, confirm=False, slot=True)
                        ## 变体标记：✓ 真 / 悬 悬案 / 灭 灭口（仅已达成时出现，不暴露层号）
                        if 4 in set(getattr(persistent, "achieved_endings", []) or []):
                            $ _l4v = persistent.l4_variants or []
                            if "truth" in _l4v:
                                text _("✓"):
                                    style "page_button_text"
                            if "unresolved" in _l4v:
                                text _("悬"):
                                    style "page_button_text"
                            if "killed" in _l4v:
                                text _("灭"):
                                    style "page_button_text"

                if config.has_sync:
                    if CurrentScreenName() == "save":
                        textbutton _("上传同步"):
                            action UploadSync()
                            xalign 0.5
                    else:
                        textbutton _("下载同步"):
                            action DownloadSync()
                            xalign 0.5


    key "save_delete" action Function(_yyza_delete_focused_save) capture False


style page_label is gui_label
style page_label_text is gui_label_text
style page_button is gui_button
style page_button_text is gui_button_text

style slot_button is gui_button
style slot_button_text is gui_button_text
style slot_time_text is slot_button_text
style slot_name_text is slot_button_text
style slot_delete_btn is gui_button
style slot_delete_btn_text is slot_delete_btn
style slot_delete_btn:
    size (24, 24)
    padding (4, 4)
style slot_delete_btn_text:
    color "#8B0000"
    hover_color "#DC143C"
    selected_color "#8B0000"
    selected_hover_color "#DC143C"

style page_label:
    xpadding 75
    ypadding 5
    xalign 0.5

style page_label_text:
    textalign 0.5
    layout "subtitle"
    hover_color gui.hover_color

style page_button:
    properties gui.button_properties("page_button")

style page_button_text:
    properties gui.text_properties("page_button")

style slot_button:
    properties gui.button_properties("slot_button")

style slot_button_text:
    properties gui.text_properties("slot_button")


## 设置屏幕 ########################################################################
##
## 设置屏幕允许用户配置游戏，使其更适合自己。
##
## https://doc.renpy.cn/zh-CN/screen_special.html#preferences

screen preferences():

    tag menu

    use game_menu(_("设置"), scroll="viewport"):

        vbox:

            ## 2026-11-19 主人 m（A・改两列）：原先是 hbox + box_wrap，五个组横挤一行，
            ## 第五组「辅助功能」贴右边界(x≈1500)、左右高度悬殊（推理展示到 y≈830，
            ## 文字大小只到 y≈570）中间大片空洞。改两列：列内各组仍用原 style_prefix。
            hbox:
                spacing 340

                ## 左列：显示 / 快进 / 辅助功能
                vbox:
                    spacing (2 * gui.pref_spacing)

                    vbox:
                        style_prefix "radio"
                        label _("显示")
                        textbutton _("窗口") action Preference("display", "window")
                        textbutton _("全屏") action Preference("display", "fullscreen")

                    vbox:
                        style_prefix "check"
                        label _("快进")
                        textbutton _("未读文本") action Preference("skip", "toggle")
                        textbutton _("选项后继续") action Preference("after choices", "toggle")
                        textbutton _("忽略转场") action InvertSelected(Preference("transitions", "toggle"))

                    ## EP-02 · S02：色盲辅助开关（ADR-006 §3.2）。
                    vbox:
                        style_prefix "check"
                        label _("辅助功能")
                        textbutton _("色盲辅助") action ToggleField(preferences, "colorblind")

                ## 右列：文字大小 / 推理展示
                vbox:
                    spacing (2 * gui.pref_spacing)

                    vbox:
                        style_prefix "radio"
                        label _("文字大小")
                        # 2026-09-15 I-01：三档(0.5/1.0/1.5) → 五档(0.75~1.75)。0.5 档废弃：
                        # 名牌 36→18px 近不可读；正文自本轮起随 scale 缩放（apply_text_scale 注入
                        # {size} tag 到全部 Character），切档即时生效于下一条对话。
                        textbutton _("小") action [SetField(preferences, "text_size_scale", 0.75), Function(apply_text_scale)]
                        textbutton _("中") action [SetField(preferences, "text_size_scale", 1.0), Function(apply_text_scale)]
                        textbutton _("大") action [SetField(preferences, "text_size_scale", 1.25), Function(apply_text_scale)]
                        textbutton _("特大") action [SetField(preferences, "text_size_scale", 1.5), Function(apply_text_scale)]
                        textbutton _("最大") action [SetField(preferences, "text_size_scale", 1.75), Function(apply_text_scale)]

                    ## 推理展示档位（2026-12-19 新增）
                    ## 用通俗术语（"结论"/"推导"/"证明"）替代 L1/L2/L3 代号，零门槛。
                    ## 持久化到 persistent.reasoning_mode，reasoning_chain_ui 读取作为默认档。
                    vbox:
                        style_prefix "radio"
                        label _("推理展示")
                        textbutton _("结论") action [SetVariable("persistent.reasoning_mode", "L1")]:
                            selected persistent.reasoning_mode == "L1"
                        textbutton _("推导") action [SetVariable("persistent.reasoning_mode", "L2")]:
                            selected persistent.reasoning_mode == "L2"
                        textbutton _("证明") action [SetVariable("persistent.reasoning_mode", "L3")]:
                            selected persistent.reasoning_mode == "L3"

            ## 2026-11-19：4×→2×。原值把滑块组推到可视区外，首屏「自动前进时间」「音效音量」
            ## 只露半截标题；压下 2×pref_spacing（约省 80px）让首屏能看全两行滑块。
            null height (2 * gui.pref_spacing)

            hbox:
                style_prefix "slider"
                box_wrap True

                vbox:

                    label _("文字速度")

                    bar value Preference("text speed")

                    label _("自动前进时间")

                    bar value Preference("auto-forward time")

                vbox:

                    if config.has_music:
                        label _("音乐音量")

                        hbox:
                            bar value Preference("music volume")

                    if config.has_sound:

                        label _("音效音量")

                        hbox:
                            bar value Preference("sound volume")

                            if config.sample_sound:
                                textbutton _("测试") action Play("sound", config.sample_sound)


                    ## 环境音独立滑块（2026-10-25）：ambience 已从 sfx mixer 拆出，
                    ## 用 Preference("mixer <mixer> volume") 形式绑定自定义 mixer。
                    if renpy.music.channel_defined("ambience"):

                        label _("环境音音量")

                        hbox:
                            bar value Preference("mixer ambience volume")

                    if config.has_voice:
                        label _("语音音量")

                        hbox:
                            bar value Preference("voice volume")

                            if config.sample_voice:
                                textbutton _("测试") action Play("voice", config.sample_voice)

                    if config.has_music or config.has_sound or config.has_voice:
                        null height gui.pref_spacing

                        textbutton _("全部静音"):
                            action Preference("all mute", "toggle")
                            style "mute_all_button"


style pref_label is gui_label
style pref_label_text is gui_label_text
style pref_vbox is vbox

style radio_label is pref_label
style radio_label_text is pref_label_text
style radio_button is gui_button
style radio_button_text is gui_button_text
style radio_vbox is pref_vbox

style check_label is pref_label
style check_label_text is pref_label_text
style check_button is gui_button
style check_button_text is gui_button_text
style check_vbox is pref_vbox

style slider_label is pref_label
style slider_label_text is pref_label_text
style slider_slider is gui_slider
style slider_button is gui_button
style slider_button_text is gui_button_text
style slider_pref_vbox is pref_vbox

style mute_all_button is check_button
style mute_all_button_text is check_button_text

style pref_label:
    top_margin gui.pref_spacing
    bottom_margin 3

style pref_label_text:
    yalign 1.0

style pref_vbox:
    xsize 338

style radio_vbox:
    spacing gui.pref_button_spacing

style radio_button:
    properties gui.button_properties("radio_button")
    foreground "gui/button/radio_[prefix_]foreground.png"

style radio_button_text:
    properties gui.text_properties("radio_button")

style check_vbox:
    spacing gui.pref_button_spacing

style check_button:
    properties gui.button_properties("check_button")
    foreground "gui/button/check_[prefix_]foreground.png"

style check_button_text:
    properties gui.text_properties("check_button")

style slider_slider:
    xsize 525

style slider_button:
    properties gui.button_properties("slider_button")
    yalign 0.5
    left_margin 15

style slider_button_text:
    properties gui.text_properties("slider_button")

style slider_vbox:
    xsize 675


## 历史屏幕 ########################################################################
##
## 这是一个向用户显示对话历史的屏幕。虽然此屏幕没有什么特别之处，但它必须访问储
## 存在 _history_list 中的对话历史记录。
##
## https://doc.renpy.cn/zh-CN/history.html

screen history():

    tag menu

    ## 避免预缓存此屏幕，因为它可能非常大。
    predict False

    use game_menu(_("前文"), scroll=("vpgrid" if gui.history_height else "viewport"), yinitial=1.0, spacing=gui.history_spacing):

        style_prefix "history"

        for h in _history_list:

            window:

                ## 2026-10-17 历史页布局重构（主人批准立项）：name 左栏 233 宽
                ## 在 1.75 档 57px 名牌下换行竖排（可读瑕疵）→ 改 name 顶部横排、
                ## text 全宽的 vbox 自动堆叠结构：
                ##   · has fixed(yfit) → has vbox：name/text 纵向自然堆叠，
                ##     条目高度由内容撑开（window 样式同步改 yminimum 保底，见下）
                ##   · history_name/text 样式删左栏绝对定位（见样式块注释）
                ##   · 正文字号钳制撤销：text 全宽 1340 后 1.75 档 23 字/行，
                ##     自适应高度下容量充足，全档位字号统一（57px@1.75）
                ## 2026-10-18 美化：name 与正文之间加 2px 半透明暗金细线
                ##   （accent 色 #b8924a @52 透明度，暗金哥特语言；旁白条目无
                ##   name 不加线），spacing 8 统一三段间距。
                has vbox:
                    spacing 8

                if h.who:

                    label h.who:
                        style "history_name"
                        substitute False

                        ## 从 Character 对象中获取叙述角色的文字颜色，如果设置了
                        ## 的话。
                        if "color" in h.who_args:
                            text_color h.who_args["color"]

                    add Solid("#b8924a52") ysize 2

                $ what = renpy.filter_text_tags(h.what, allow=gui.history_allow_tags)
                text what:
                    substitute False
                    size int(gui.text_size * preferences.text_size_scale)   # 2026-09-15 I-01: 历史正文随字号缩放（重构后全宽自适应，钳制撤销）

        if not _history_list:
            label _("尚无对话历史记录。")


## 此代码决定了允许在历史记录屏幕上显示哪些标签。

define gui.history_allow_tags = { "alt", "noalt", "rt", "rb", "art" }


style history_window is empty

style history_name is gui_label
style history_name_text is gui_label_text
style history_text is gui_text

style history_label is gui_label
style history_label_text is gui_label_text

style history_window:
    ## 2026-10-17 布局重构：ysize 固定 → yminimum 保底（内容 vbox 自适应撑开，
    ## 长条目不再被 210/等比值夹死溢出）；left_padding 统一 name/text 左缘。
    yminimum gui.history_height
    left_padding 20
    right_padding 20
    top_padding 8
    bottom_padding 8

style history_name:
    ## 2026-10-17 布局重构：原左栏定位（xpos 233/xanchor 1.0/xsize 233/
    ## min_width 233）随 name 上移横排全部删除，vbox 内自然占顶行；
    ## 57px 名牌不再受 233 宽竖排挤压。xsize 233 残留同步删除（横排行全宽）。
    xalign 0.0
    yalign 0.0

style history_name_text:
    ## 2026-10-17 布局重构：min_width 233 删除、textalign 右对齐改左对齐
    ## （顶部横排行 name 自然靠左，与正文左缘对齐）。
    xalign 0.0
    textalign 0.0

style history_text:
    ## 2026-10-17 布局重构：原左栏定位（xpos 255/ypos 3/xsize 1110）删除，
    ## vbox 全宽自适应（viewport 1380 − window padding 40 = 1340 可用）；
    ## xsize/min_width 1110 同步删除（残留会重新夹死全宽）。
    xfill True
    textalign gui.history_text_xalign
    layout ("subtitle" if gui.history_text_xalign else "tex")

style history_label:
    xfill True

style history_label_text:
    xalign 0.5


## 帮助屏幕 ########################################################################
##
## 提供有关键盘和鼠标映射信息的屏幕。它使用其它屏幕（keyboard_help、mouse_help
## 和 gamepad_help）来显示实际的帮助内容。

screen help():

    tag menu

    default device = "keyboard"

    use game_menu(_("帮助"), scroll="viewport"):

        style_prefix "help"

        vbox:
            spacing 23

            hbox:

                textbutton _("键盘") action SetScreenVariable("device", "keyboard")
                textbutton _("鼠标") action SetScreenVariable("device", "mouse")

                if GamepadExists():
                    textbutton _("手柄") action SetScreenVariable("device", "gamepad")

            if device == "keyboard":
                use keyboard_help
            elif device == "mouse":
                use mouse_help
            elif device == "gamepad":
                use gamepad_help


screen keyboard_help():

    hbox:
        label _("回车")
        text _("推进对话并激活界面。")

    hbox:
        label _("空格")
        text _("在没有选择的情况下推进对话。")

    hbox:
        label _("方向键")
        text _("导航界面。")

    hbox:
        label _("Esc")
        text _("访问游戏菜单。")

    hbox:
        label _("Ctrl")
        text _("按住时快进已读对话。")

    hbox:
        label _("Tab")
        text _("打开对话历史。")

    hbox:
        label "F / F11"
        text _("切换全屏 / 窗口；Alt+Enter 也可切换。")

    hbox:
        label "PageUp"
        text _("回退至先前的对话。")

    hbox:
        label "PageDown"
        text _("向前至后来的对话。")

    hbox:
        label "H"
        text _("隐藏用户界面。")

    hbox:
        label "S"
        text _("打开手帐（线索 / 时间轴 / 图鉴 / 成就 / 档案）。")

    hbox:
        label "M"
        text _("尾声密室庄段：打开 / 关闭平面图。")

    hbox:
        label _("鼠标")
        text _("搜索场景中点击立绘，可与角色对话。")

    hbox:
        label "F12"
        text _("截图。")

    hbox:
        label "V"
        text _("切换辅助{a=https://doc.renpy.cn/zh-CN/self_voicing.html}机器朗读{/a}。")

    hbox:
        label "Shift+A"
        text _("打开无障碍菜单。")


screen mouse_help():

    hbox:
        label _("左键点击")
        text _("推进对话并激活界面。")

    hbox:
        label _("中键点击")
        text _("隐藏用户界面。")

    hbox:
        label _("右键点击")
        text _("访问游戏菜单。")

    hbox:
        label _("鼠标滚轮上")
        text _("回退至先前的对话。")

    hbox:
        label _("鼠标滚轮下")
        text _("向前至后来的对话。")


screen gamepad_help():

    hbox:
        label _("右扳机键\nA/底键")
        text _("推进对话并激活界面。")

    hbox:
        label _("左扳机键\n左肩键")
        text _("回退至先前的对话。")

    hbox:
        label _("右肩键")
        text _("向前至后来的对话。")

    hbox:
        label _("十字键，摇杆")
        text _("导航界面。")

    hbox:
        label _("开始，向导，B/右键")
        text _("访问游戏菜单。")

    hbox:
        label _("Y/顶键")
        text _("隐藏用户界面。")

    textbutton _("校准") action GamepadCalibrate()


style help_button is gui_button
style help_button_text is gui_button_text
style help_label is gui_label
style help_label_text is gui_label_text
style help_text is gui_text

style help_button:
    properties gui.button_properties("help_button")
    xmargin 12

style help_button_text:
    properties gui.text_properties("help_button")

style help_label:
    xsize 375
    right_padding 30

style help_label_text:
    size gui.text_size
    xalign 1.0
    textalign 1.0



################################################################################
## 其他屏幕
################################################################################


## 确认屏幕 ########################################################################
##
## 当 Ren'Py 需要询问用户有关确定或取消的问题时，会调用确认屏幕。
##
## https://doc.renpy.cn/zh-CN/screen_special.html#confirm

screen confirm(message, yes_action, no_action):

    ## 显示此屏幕时，确保其他屏幕无法输入。
    modal True

    zorder 200

    style_prefix "confirm"

    add "gui/overlay/confirm.png"

    frame:

        vbox:
            xalign .5
            yalign .5
            spacing 45

            label _(message):
                style "confirm_prompt"
                xalign 0.5

            hbox:
                xalign 0.5
                spacing 150

                textbutton _("确定") action yes_action
                textbutton _("取消") action no_action

    ## 右键点击退出并答复 no（取消）。
    key "game_menu" action no_action


screen slot_context_menu(slot, page):

    modal True
    zorder 150

    style_prefix "slot_context"

    frame:
        xalign 0.5
        yalign 0.5
        background "#1a1a1aee"
        padding (12, 8)
        
        vbox:
            spacing 4

            textbutton _("删除存档"):
                style "slot_context_btn"
                action [Hide("slot_context_menu"), _yyza_confirm_slot_delete(page, slot)]

            textbutton _("关闭"):
                style "slot_context_btn"
                action Hide("slot_context_menu")

    key "game_menu" action Hide("slot_context_menu")


style slot_context_frame is gui_frame
style slot_context_frame:
    background "#1a1a1aee"
    padding (12, 8)

style slot_context_btn is gui_button
style slot_context_btn_text is gui_button_text
style slot_context_btn:
    xsize 160
    ysize 36
style slot_context_btn_text:
    color "#e0c4a0"
    hover_color "#ffcc88"
    selected_color "#e0c4a0"
    selected_hover_color "#ffcc88"


style confirm_frame is gui_frame
style confirm_prompt is gui_prompt
style confirm_prompt_text is gui_prompt_text
style confirm_button is gui_medium_button
style confirm_button_text is gui_medium_button_text

style confirm_frame:
    background Frame([ "gui/confirm_frame.png", "gui/frame.png"], gui.confirm_frame_borders, tile=gui.frame_tile)
    padding gui.confirm_frame_borders.padding
    xalign .5
    yalign .5

style confirm_prompt_text:
    textalign 0.5
    layout "subtitle"

style confirm_button:
    properties gui.button_properties("confirm_button")

style confirm_button_text:
    properties gui.text_properties("confirm_button")


## 快进指示屏幕 ######################################################################
##
## 2026-09-15 I-02：快进指示去重——本 screen 置空（禁模板左上"正在快进 ▸▸▸"），
## 只留自定义 skip_indicate（右下 SKIPPING，overlay 挂载，呼吸不抢注意力）。
## ⚠ 引擎逻辑（renpy/common/00library.rpy:240-258 `_skip_indicator`）：**只要定义了
##   screen skip_indicator 就无条件 show 它**（`renpy.has_screen` 分支直接 return），
##   `config.skip_indicator` 只在**未定义**该 screen 时才生效（显示 "Skip Mode" 文字）。
##   → 关模板必须置空本 screen（config.skip_indicator=False 保留为双保险，
##   防止未来有人删掉本 screen 后冒出引擎默认 "Skip Mode"）。
##
## https://doc.renpy.cn/zh-CN/screen_special.html#skip-indicator

screen skip_indicator():
    pass


## 此变换用于一个接一个地闪烁箭头。
transform delayed_blink(delay, cycle):
    alpha .5

    pause delay

    block:
        linear .2 alpha 1.0
        pause .2
        linear .2 alpha 0.5
        pause (cycle - .4)
        repeat


style skip_frame is empty
style skip_text is gui_text
style skip_triangle is skip_text

style skip_frame:
    ypos gui.skip_ypos
    background Frame("gui/skip.png", gui.skip_frame_borders, tile=gui.frame_tile)
    padding gui.skip_frame_borders.padding

style skip_text:
    size gui.notify_text_size

style skip_triangle:
    ## 我们必须使用包含“▸”（黑色右旋小三角）字形的字体。
    font "DejaVuSans.ttf"


## 通知屏幕 ########################################################################
##
## 通知屏幕用于向用户显示消息。（例如，当游戏快速保存或进行截屏时。）
##
## https://doc.renpy.cn/zh-CN/screen_special.html#notify-screen

screen notify(message):

    zorder 100
    style_prefix "notify"

    frame at notify_appear:
        text "[message!tq]"

    timer 3.25 action Hide('notify')


transform notify_appear:
    on show:
        alpha 0
        linear .25 alpha 1.0
    on hide:
        linear .5 alpha 0.0


style notify_frame is empty
style notify_text is gui_text

style notify_frame:
    ypos gui.notify_ypos

    background Frame("gui/notify.png", gui.notify_frame_borders, tile=gui.frame_tile)
    padding gui.notify_frame_borders.padding

style notify_text:
    properties gui.text_properties("notify")


## NVL 模式屏幕 ####################################################################
##
## 此屏幕用于 NVL 模式的对话和菜单。
##
## https://doc.renpy.cn/zh-CN/screen_special.html#nvl


screen nvl(dialogue, items=None):

    window:
        style "nvl_window"

        has vbox:
            spacing gui.nvl_spacing

        ## 在 vpgrid 或 vbox 中显示对话框。
        if gui.nvl_height:

            vpgrid:
                cols 1
                yinitial 1.0

                use nvl_dialogue(dialogue)

        else:

            use nvl_dialogue(dialogue)

        ## 显示菜单，如果给定的话。如果 config.narrator_menu 设置为 True，则菜单
        ## 可能显示不正确。
        for i in items:

            textbutton i.caption:
                action i.action
                style "nvl_button"

    add SideImage() xalign 0.0 yalign 1.0


screen nvl_dialogue(dialogue):

    for d in dialogue:

        window:
            id d.window_id

            fixed:
                yfit gui.nvl_height is None

                if d.who is not None:

                    text d.who:
                        id d.who_id

                text d.what:
                    id d.what_id
                    size int(gui.text_size * preferences.text_size_scale)   # 2026-09-15 I-01: NVL 正文随字号缩放


## 此语句控制一次可以显示的 NVL 模式条目的最大数量。
define config.nvl_list_length = gui.nvl_list_length

style nvl_window is default
style nvl_entry is default

style nvl_label is say_label
style nvl_dialogue is say_dialogue

style nvl_button is button
style nvl_button_text is button_text

style nvl_window:
    xfill True
    yfill True

    background "gui/nvl.png"
    padding gui.nvl_borders.padding

style nvl_entry:
    xfill True
    ysize gui.nvl_height

style nvl_label:
    xpos gui.nvl_name_xpos
    xanchor gui.nvl_name_xalign
    ypos gui.nvl_name_ypos
    yanchor 0.0
    xsize gui.nvl_name_width
    min_width gui.nvl_name_width
    textalign gui.nvl_name_xalign

style nvl_dialogue:
    xpos gui.nvl_text_xpos
    xanchor gui.nvl_text_xalign
    ypos gui.nvl_text_ypos
    xsize gui.nvl_text_width
    min_width gui.nvl_text_width
    textalign gui.nvl_text_xalign
    layout ("subtitle" if gui.nvl_text_xalign else "tex")

style nvl_thought:
    xpos gui.nvl_thought_xpos
    xanchor gui.nvl_thought_xalign
    ypos gui.nvl_thought_ypos
    xsize gui.nvl_thought_width
    min_width gui.nvl_thought_width
    textalign gui.nvl_thought_xalign
    layout ("subtitle" if gui.nvl_text_xalign else "tex")

style nvl_button:
    properties gui.button_properties("nvl_button")
    xpos gui.nvl_button_xpos
    xanchor gui.nvl_button_xalign

style nvl_button_text:
    properties gui.text_properties("nvl_button")


## 对话气泡屏幕 ######################################################################
##
## 对话气泡屏幕用于以对话气泡的形式向玩家显示对话。对话气泡屏幕的参数与 say 屏幕
## 相同，必须创建一个 id 为 what 的可视控件，并且可以创建 id 为 namebox、who 和
## window 的可视控件。
##
## https://doc.renpy.cn/zh-CN/bubble.html#bubble-screen

screen bubble(who, what):
    style_prefix "bubble"

    window:
        id "window"

        if who is not None:

            window:
                id "namebox"
                style "bubble_namebox"

                text who:
                    id "who"

        text what:
            id "what"

        default ctc = None
        showif ctc:
            add ctc

style bubble_window is empty
style bubble_namebox is empty
style bubble_who is default
style bubble_what is default

style bubble_window:
    xpadding 30
    top_padding 5
    bottom_padding 5

style bubble_namebox:
    xalign 0.5

style bubble_who:
    xalign 0.5
    textalign 0.5
    color "#000"

style bubble_what:
    align (0.5, 0.5)
    text_align 0.5
    layout "subtitle"
    color "#000"

define bubble.frame = Frame("gui/bubble.png", 55, 55, 55, 95)
define bubble.thoughtframe = Frame("gui/thoughtbubble.png", 55, 55, 55, 55)

define bubble.properties = {
    "bottom_left" : {
        "window_background" : Transform(bubble.frame, xzoom=1, yzoom=1),
        "window_bottom_padding" : 27,
    },

    "bottom_right" : {
        "window_background" : Transform(bubble.frame, xzoom=-1, yzoom=1),
        "window_bottom_padding" : 27,
    },

    "top_left" : {
        "window_background" : Transform(bubble.frame, xzoom=1, yzoom=-1),
        "window_top_padding" : 27,
    },

    "top_right" : {
        "window_background" : Transform(bubble.frame, xzoom=-1, yzoom=-1),
        "window_top_padding" : 27,
    },

    "thought" : {
        "window_background" : bubble.thoughtframe,
    }
}

define bubble.expand_area = {
    "bottom_left" : (0, 0, 0, 22),
    "bottom_right" : (0, 0, 0, 22),
    "top_left" : (0, 22, 0, 0),
    "top_right" : (0, 22, 0, 0),
    "thought" : (0, 0, 0, 0),
}



## ---------------------------------------------------------------------------
## P1-1 案发现场勘验屏（2026-09-20）
##   全屏 CG + 透明热点 + 点击收集 H 类线索。
##   视觉纪律（D-3①）：热点完全不可见，仅光标变化；不做计数/提示。
##   收集齐 required 后自动关闭（timer 每 0.5s 检查）。
## ---------------------------------------------------------------------------
# 勘验收束过渡动画（打磨4）：遮罩缓合 + 文字浮入
transform inv_cover_in:
    alpha 0.0
    linear 0.8 alpha 1.0

transform inv_text_in:
    alpha 0.0
    yoffset 14
    linear 0.7 alpha 1.0
    linear 0.3 yoffset 0

# ============================================================================
# 勘验屏热点交互反馈（2026-10-03 · 纸嫁衣借鉴 · 方案 A：hover + 涟漪）
# ----------------------------------------------------------------------------
# 🔴 动因：原热点 `background None` + 仅 `mouse "button"`，玩家**画面上完全看不见
#    可点区域**，只能靠鼠标扫过时光标变手型去猜 → 基础可发现性缺失。
#
# ⛔ 纪律（与 design/演出与分镜规范.md §3.7「静态人偶纪律」**不冲突**）：
#    §3.7 三条条款（禁表情差分／禁姿势切换／仅 CTC 呼吸）**只约束角色立绘层**，
#    原文边界已写明「本纪律主要作用于 AVG 段的立绘层」「CG 段不受本纪律约束」。
#    本处是勘验屏 **CG 层之上的交互热区**，属"操作确认"而非"表演"，故不受辖。
#    ⛔ 即便如此仍严守四条上限：alpha ≤ 0.10 · 无缩放 · 无位移 · 不循环常亮。
# ============================================================================

# L2 hover 呼吸：极淡光晕，仅 hovered 触发（不常驻），无缩放无位移
transform inv_hotspot_hover:
    alpha 0.0
    linear 0.18 alpha 0.10
    linear 0.18 alpha 0.06

# L3 点击涟漪：0→峰值→0，一次性 0.25s（真机标定：0.13 峰值局部 MAD 仅 2.06 太弱；
#    0.40 峰值局部 MAD≈9 可辨，峰值像素仍 <90/255 不刺眼）
transform inv_hotspot_ripple:
    alpha 0.0
    linear 0.06 alpha 0.70
    linear 0.19 alpha 0.0

# 热点光晕底图（径向渐变 PNG，边缘全透明 → 无硬边方块）
#   ⚠️ 勿改回 Solid()：实测 Solid 渲成硬边矩形（真机截图 2_hover 见 7 个浅色方块）。
#   生成脚本：tools/_gen_inv_glow.py（tools/generate_assets 下可再生）
image inv_hotspot_glow = "images/ui/inv_hotspot_glow.png"

# ----------------------------------------------------------------------------
# 可复用热点按钮（H 型未收集 / 已收集可重用 / ambient 已开启，三处同构）
#   用法：use inv_hotspot_button(site_id, hs)
#   ⛔ 零分母：光晕/涟漪纯视觉，不显示任何文字、图标、进度。
# ----------------------------------------------------------------------------
# ============================================================================
# 热点坐标换算（2026-10-04 · 真机发现系统性偏移）
# ----------------------------------------------------------------------------
# 🔴 坐标语义澄清：`hs["x"]/["y"]` 是**相对比例**（0.5=正中），非 1920 像素坐标。
#   原实现写死 `int(hs['x']*1920)` 在 1850 宽窗口下整体偏移（最大 63px）；
#   现统一走 hotspot_pos()，按实际渲染分辨率换算，任意分辨率都正确。
define HSPOS_BASE_W = 1920    # 仅文档说明用：数据表标定时的画布尺寸
define HSPOS_BASE_H = 1080

init -1 python:
    def hotspot_pos(hs):
        """热点坐标 → 实际渲染像素。
        ⚠️ 坐标语义（2026-10-04 修正）：`hs['x']/['y']` 本身就是**相对比例**
        （0.5 = 画面正中），数据表基准 1920×1080 只是「当初标定时的画布尺寸」。
        ⛔ 勿再除以 1920/1080——那会把 0.585 算成 0（实测热点全挤在左上角）。
           正确：`像素 = 比例 × 当前渲染分辨率`（比例缩放天然正确，与分辨率无关）。
        """
        _w, _h = renpy.config.screen_width, renpy.config.screen_height
        _x = int(round(hs['x'] * _w))
        _y = int(round(hs['y'] * _h))
        # 按钮以 120×120 居中于热点 → 左上角要减去半径
        return (_x - 60, _y - 60)

screen inv_hotspot_button(site_id, hotspot):
    $ _hx, _hy = hotspot_pos(hotspot)
    # 开发用：截图探针可强制常亮光晕（模拟"鼠标停住"的 hover 稳态）
    #   ⛔ 平时恒为 False，不影响任何真机行为；仅探针置位时生效。
    if getattr(store, "_invfb_demo_hover", False):
        add "images/ui/inv_hotspot_glow.png":
            xpos _hx - 40
            ypos _hy - 40
            xysize (200, 200)
            alpha 0.45
    button:
        xpos _hx
        ypos _hy
        xsize 120
        ysize 120
        background None
        mouse "button"
        action Function(investigation_hotspot_action, site_id, hotspot)
        # L2 hover 光晕（⛔ 无缩放、无位移、非 hover 时完全不可见）
        #   ⚠️ 规格 200×200 / alpha=0.45：真机三次标定——
        #      ①120×120/0.09 局部 MAD 1.57 不可辨
        #      ②120×120/0.18 局部 MAD 3.15 仍偏弱（暗背景只 +2~10%）
        #      ③200×200/0.45 真机实测暗背景 +33.9%，肉眼清晰可辨
        hover_background Transform("inv_hotspot_glow", alpha=0.45, xysize=(200, 200))

# ----------------------------------------------------------------------------
# 涟漪层：单独一层遍历，绘制在所有热点按钮之上（避免按钮遮挡动画）
#   ⛔ timer 0.3s 后清 store.hotspot_ripple → ATL 播完即失效，不残留
# ----------------------------------------------------------------------------
screen inv_ripple_layer(site_id, site):
    $ _ripple = getattr(store, "hotspot_ripple", None)
    # 每次点击单独启动动画和计时；相邻点击不沿用上一次的剩余时间。
    for _event index (_event[2]) in ([_ripple] if _ripple and _ripple[0] == site_id else []):
        for hs in site.get('hotspots', []):
            if hs["id"] == _event[1]:
                $ _rx, _ry = hotspot_pos(hs)
                add "images/ui/inv_hotspot_glow.png":
                    xpos _rx - 40
                    ypos _ry - 40
                    xysize (200, 200)
                    at inv_hotspot_ripple
        timer 0.3 action Function(clear_hotspot_ripple, _event[2])


screen investigation(site_id):
    zorder 50
    $ site = INVESTIGATION_SITES.get(site_id, {})
    $ cg_name = site.get('cg', 'cg_gate')

    # 全屏现场 CG
    # no_bg 现场（二周目异变场景）不 add 背景：透明叠加在 label 已 scene 的
    # get_week2_bg_progressive(...) 动态异变 BG 上，避免静态图盖住渐进异化。
    if not site.get("no_bg"):
        add cg_name

    # 右上角退出按钮（极简文字，不干扰画面）
    textbutton "（离开）":
        xalign 1.0
        yalign 0.0
        xoffset -20
        yoffset 15
        text_size 13
        text_color "#555555"
        background None
        action Return(None)

    # 顶部收集进度
    # 🔴 2026-10-10 修（宪法 C3 零分母）：原写
    #   `text "已查看 {}/{}".format(_got_count, len(_required))`
    #   —— x/N 计数，暴露「这个现场还有几处没看」＝缺口（§一·补2 b3.3 第①＋④类）。
    #   ⇒ 改为**不带计数**的提示语。玩家仍可从现场内的交互（点过/没点过）自判，
    #      ⛔ 不需要系统报数。
    $ _required = site.get('required', [])
    $ _got_count = sum(1 for _r in _required if _r in investigation_collected.get(site_id, set()))
    if _required:
        text "（看过的，会留在这里）":
            xalign 0.5
            yalign 0.03
            size 13
            color "#666666"
    elif site.get("free_mode"):
        text "（可自由查看，点「离开」继续）":
            xalign 0.5
            yalign 0.03
            size 13
            color "#666666"

    # 热点层（透明热区，悬停光标变化，点击走统一入口）
    # 统一入口 investigation_hotspot_action：有选中物证时尝试使用，否则默认行为
    #
    # 🔴 2026-10-11 修（可收集热点优先绘制 · 看板 §三百九十三）：
    #   原 `for hs in site.get('hotspots', [])` 的**绘制顺序＝数据表顺序**，
    #   ⇒ 后绘者（多为 ambient 氛围点）在上层，**夺走可收集热点的中心点**：
    #     实测 hellgate `hs_h18`（H18＝required ＋ P2-A 仪式第一步）仅剩 **45%** 可点区；
    #     ito_room `hs_h29`（唯一 required）剩 63.8%；共 6 处（另 ossuary/greenhouse/
    #     rose_pergola/lake_boat）。
    #   ⛔ 按钮 background None（不可见）⇒ 玩家看不到边界，点错只回一句氛围旁白。
    #   ⭐ 修法＝**排序后再画：ambient 先、H/R 可收集后**（后者在上层 ⇒ 中心归它）。
    #      ⚠️ 取证：全表无注释说明热点顺序语义、screens 无 reversed()/排序逻辑
    #         ⇒ 顺序未被依赖，本改为纯修复（⛔ 不改坐标、不改数据）。
    #      ⚠️ 稳定排序：仅按「是否 ambient」分两组，组内保持原数据顺序（零回归）。
    $ _hs_list = site.get('hotspots', [])
    $ _hs_sorted = ([h for h in _hs_list if str(h.get('type', 'H')).lower() == 'ambient']
                    + [h for h in _hs_list if str(h.get('type', 'H')).lower() != 'ambient'])
    for hs in _hs_sorted:
        $ _hs_type = hs.get('type', 'H')
        if _hs_type == 'H':
            $ _collected = hs['clue_id'] in investigation_collected.get(site_id, set())
            if not _collected:
                # 🆕 2026-10-03 方案 A：改用可复用热点按钮（hover 光晕 + 点击涟漪）
                use inv_hotspot_button(site_id, hs)
            else:
                # 已收集热点：默认只显示暗淡✓；当选中了该热点接受的物证时，
                # 热区重新激活（用于"再观察/再使用"类物证交互，如H16在断头台上再观察）
                $ _can_reuse = hotspot_accepts_evidence(hs, get_selected_evidence())
                if _can_reuse:
                    use inv_hotspot_button(site_id, hs)
                # 🔴 Bug#56 修正：原 `text "✓": xpos _hx - 10` —— `_hx/_hy` 只在
                #   inv_hotspot_button（use 内，Ren'Py use 为独立作用域）定义，父作用域
                #   不可见 → 已收集热点一渲染就 NameError（勘验屏直接崩）。此处按同一
                #   helper 现取坐标（口径与 use 内一致），不依赖跨作用域变量。
                python:
                    _hx2, _hy2 = hotspot_pos(hs)
                text "✓":
                    xpos _hx2 - 10
                    ypos _hy2 - 10
                    size 16
                    color "#44554488"
        elif _hs_type == 'R':
            # 🔴 2026-10-10 修（彻底修复 R 类热点）：39c5c7c 加 mk_jpbook（type="R"，
            #   R08 探证点路径）但渲染层漏分支 ⇒ 玩家看不到/点不到（不可达）。
            #   ① R 类与 H 类同构（有 clude_id/title/text），走相同收集逻辑；
            #   ② ⛔ R 类热点不支持"物证复用"（无 accepts_evidence）⇒ 不渲染 reuse 按钮，
            #      只处理 未收集→按钮 / 已收集→暗淡✓ 两态即可。
            $ _collected = hs['clue_id'] in investigation_collected.get(site_id, set())
            if not _collected:
                use inv_hotspot_button(site_id, hs)
            else:
                python:
                    _hx2, _hy2 = hotspot_pos(hs)
                text "✓":
                    xpos _hx2 - 10
                    ypos _hy2 - 10
                    size 16
                    color "#44554488"
        elif _hs_type == 'hidden_contradiction':
            # 🔴 2026-10-26 接线（判据 29ey·补4 查出的死数据：数据层有、代码层无消费者）：
            #   数据层早已存在 `type="hidden_contradiction"` 热点
            #   （`data/investigation_sites.rpy` 的 ossuary.obs_bloodstain，
            #    contradiction_id=`L4_bloodstain_pattern`），但本屏此前只有
            #    H / R / ambient 三分支 ⇒ 该热点**永不渲染、永不点击**（玩家不可达）。
            #   此处补第四分支，⛔ 不改数据、不改坐标。
            #   门控三层（任一不满足 ⇒ **静默不渲染**，⛔ 不给「这里还有一处」的提示）：
            #     ① 周目：`week_count >= week_lock`（该条 week_lock=2 ⇒ 二周目才出现）
            #     ② 线索：`check_hidden_contradiction_available`（`required_clues` 齐）
            #     ③ 已捕捉：走成本系的暗淡 ✓（与 H/R 两态一致，可复盘、不可重点）
            #   🔴 判据单点：可见性判据只写在 `hidden_contradiction_hotspot_state(hs)`
            #      （systems/flags.rpy），屏幕层与真机探针共用 ⇒ ⛔ 不各写一份（防漂移）。
            #   ⛔ 宪法 C3 零分母：不计「已捕捉 N 处」、不显示进度、不提示未解锁。
            $ _hc_visible, _hc_caught = hidden_contradiction_hotspot_state(hs)
            if _hc_visible:
                if not _hc_caught:
                    use inv_hotspot_button(site_id, hs)
                else:
                    python:
                        _hx2, _hy2 = hotspot_pos(hs)
                    text "✓":
                        xpos _hx2 - 10
                        ypos _hy2 - 10
                        size 16
                        color "#44554488"
        elif _hs_type == 'ambient':
            # 🆕 B-★1 道具作钥匙（2026-10-03·纸嫁衣借鉴）
            #   locked=True 且未开启 → **不渲染按钮**（道具是"钥匙"：先有钥匙才看得见门）
            #   ⛔ 零分母：locked_narration 为 None 时不给任何"锁着/需要钥匙"提示，静默。
            #   ⛔ 重复开启幂等：unlock_hotspots 走 set，同一 hotspot 只解锁一次。
            $ _hs_locked = hs.get("locked", False)
            $ _hs_unlocked = site_id in store.investigation_unlocked_hotspots and \
                             hs["id"] in store.investigation_unlocked_hotspots[site_id]
            if _hs_locked and not _hs_unlocked:
                if hs.get("locked_narration"):
                    use inv_hotspot_button(site_id, hs)
            else:
                # 🆕 B-1b 物件异化·现象重读（2026-10-10）：
                #   revisit_only 热点（如储藏室白粉分置点）首发**不渲染**——只有
                #   前日查过＋门控满足（_should_show_revisit）才出现，避免首发剧透"这里还有可查的"。
                #   普通 ambient 热点重读条件满足时仍渲染（点击切换重读版旁白）。
                if hs.get("revisit_only"):
                    if _should_show_revisit(site_id, hs):
                        use inv_hotspot_button(site_id, hs)
                else:
                    # 环境叙事物件：始终可点击；有选中物证时走使用逻辑，否则播放旁白
                    use inv_hotspot_button(site_id, hs)

    # 🆕 2026-10-03 方案 A：涟漪层（绘制在所有热点按钮之上，不被遮挡）
    use inv_ripple_layer(site_id, site)

    # 物证袋栏（收束过渡开始后隐藏；free_mode 纯观察现场不显示，避免无意义物证使用）
    if not store.investigation_finishing.get(site_id, False) and not site.get("free_mode") \
            and not store.investigation_closeup:
        use evidence_bag

    # 打磨4：收集齐收束过渡——黑幕缓合 + 一句勘明 + 自动离开（替代原先生硬的瞬关）
    if store.investigation_finishing.get(site_id, False):
        # 全屏 button：黑幕遮罩，消费点击、屏蔽下层热点；
        #   ⭐ 2026-10-14 B1 修：加 action Return(None) —— 玩家点屏幕即可跳过 2.2s 过渡，
        #      不必干等（二周目回访尤其需要）。原"无 action"会吞掉点击强制等满。
        button:
            xfill True
            yfill True
            background Solid("#000000e6")
            at inv_cover_in
            action Return(None)
        text "（此处，已勘明。）":
            at inv_text_in
            xalign 0.5
            yalign 0.5
            size 26
            color "#9a9a9a"
        timer 2.2 action Return(None)
    elif not store.investigation_closeup:
        # 兜底不能提前关闭正在阅读的特写；关闭特写时会另行检查收束。
        timer 1.0 repeat True action If(
            investigation_complete(site_id),
            Function(force_investigation_finishing, site_id),
            None)

    # 物证特写 / 旋转观察浮层（点关键热点弹大图＋旁白；点任意处关闭，关闭后若集齐则收束）
    use investigation_closeup_overlay


# ------------------------------------------------------------------
# screen investigation_closeup_overlay —— 勘验特写 / 物证旋转观察浮层
#   2026-10-13 抽出为独立屏：① 便于真机探针直接渲染验证（判据 17i）；② 承载 A08 旋转视频分支。
#   🆕 A08：_cu 带 "video" 键 → 播 360° 旋转视频；否则显示静态特写图（原行为不变）。
#     🔴 视频用「通道模式」：帧由 EV_ROTATE_CHANNEL("_ev_rotate") 上的 renpy.music.play 驱动，
#        `add Movie(channel=...)` 只负责显示。⛔ 不用 `play=`（屏内收不到 "show" 事件 ⇒ 黑屏）。
# ------------------------------------------------------------------
screen investigation_closeup_overlay():
    if store.investigation_closeup:
        $ _cu = store.investigation_closeup
        $ _cu_is_video = bool(_cu.get("video"))
        key "K_ESCAPE" action Function(close_investigation_closeup)
        $ _cu_hint = "（点击任意处关闭）" if _cu_is_video else "（点击任意处继续）"
        button:
            xfill True
            yfill True
            background Solid("#050607f4")
            action Function(close_investigation_closeup)
        if _cu_is_video:
            add Movie(channel="_ev_rotate", size=(1280, 720)):
                xalign 0.5
                yalign 0.44
        else:
            add _cu["image"]:
                fit "contain"
                xsize 1280
                ysize 780
                xalign 0.5
                yalign 0.44
        text _cu["caption"]:
            xalign 0.5
            yalign 0.86
            xsize 1500
            text_align 0.5
            size 22
            color "#cfcfcf"
        text _cu_hint:
            xalign 0.5
            yalign 0.95
            size 14
            color "#666666"


# ============================================================================
# 调查阶段体验升级（2026-09-20 · MVP）
#   screen evidence_bag —— 物证卡片栏（嵌入勘验屏底部）
#   screen investigation_map —— 场景选择屏（search_hub可视化升级）
#   关联：design/调查阶段体验升级_信息版道具系统_挂点方案_20260920.md
# ============================================================================

# ------------------------------------------------------------------
# screen evidence_bag —— 物证卡片栏
#   嵌入勘验屏底部，横向滚动显示当前可交互的物证卡片。
#   交互：点击卡片=选中/取消选中；已有选中时点击另一张=尝试组合。
#   选中的物证可以拖拽/点击到场景热点上使用（由勘验屏热点逻辑处理）。
# ------------------------------------------------------------------
screen evidence_bag():
    zorder 60
    # 读取并重置flash变量（实现短暂高亮）
    $ _flash_combine = getattr(store, "combine_flash", False)
    $ _flash_use = getattr(store, "evidence_use_flash", False)
    $ store.combine_flash = False
    $ store.evidence_use_flash = False
    # 底部半透明栏背景
    frame:
        xalign 0.5
        yalign 1.0
        yoffset -10
        if _flash_combine or _flash_use:
            background Solid("#2a2510cc")
        else:
            background Solid("#0a0a0a88")
        padding (10, 8)
        hbox:
            spacing 8
            # 左侧标签+筛选按钮
            vbox:
                yalign 0.5
                spacing 4
                $ _bag_count = len(get_evidence_bag_items())
                text "物证 ({})".format(_bag_count):
                    size 18
                    color "#888888"
                    xalign 0.5
                hbox:
                    spacing 3
                    xalign 0.5
                    $ _filters = [("全部", "all"), ("身体", "body"), ("物品", "object"), ("文档", "document")]
                    for _fname, _fval in _filters:
                        $ _f_active = (getattr(store, "evidence_filter", "all") == _fval)
                        textbutton _fname:
                            xsize 36
                            ysize 18
                            text_size 10
                            if _f_active:
                                background Solid("#4a4020")
                                text_color "#e0d0a0"
                            else:
                                background Solid("#2a2a2a")
                                text_color "#666666"
                            action SetField(store, "evidence_filter", _fval)
            # 物证卡片横向滚动区
            viewport:
                xsize 1400
                ysize 80
                scrollbars "horizontal"
                hbox:
                    spacing 6
                    $ _bag_items = get_evidence_bag_items()
                    if len(_bag_items) == 0:
                        text "（暂无可用物证）":
                            size 16
                            color "#555555"
                            yalign 0.5
                    for _cid in _bag_items:
                        $ _card = get_evidence_card(_cid)
                        if _card:
                            $ _is_selected = (get_selected_evidence() == _cid)
                            button:
                                xsize 130
                                ysize 64
                                if _is_selected:
                                    background Solid("#4a4020")
                                else:
                                    background Solid(_card.get("card_color", "#3a3a3a"))
                                action Function(select_evidence, _cid)
                                vbox:
                                    xfill True
                                    yalign 0.5
                                    spacing 2
                                    if _card.get("icon"):
                                        add "images/evidence_icons/" + _card["icon"]:
                                            xsize 36
                                            ysize 36
                                            xalign 0.5
                                    text _card.get("name", _cid):
                                        size 14
                                        color "#e0e0e0"
                                        xalign 0.5
                                    if _card.get("usable", False):
                                        text "●可用":
                                            size 11
                                            color "#88aa88"
                                            xalign 0.5
            # 右侧详情（选中物证时显示：名称+基础描述+门控追加描述）
            $ _selected_id = get_selected_evidence()
            if _selected_id is not None:
                $ _sel_card = get_evidence_card(_selected_id)
                vbox:
                    yalign 0.5
                    xsize 280
                    text _sel_card.get("name", _selected_id):
                        size 16
                        color "#ffd700"
                    text _sel_card.get("front_text", ""):
                        size 12
                        color "#cccccc"
                    # P0-A 门控追加描述（持有特定R钥匙后显示，灰色小字）
                    for _gt in _sel_card.get("gated_texts", []):
                        if has(_gt["requires"]):
                            text _gt["text"]:
                                size 11
                                color "#888888"
                    # 🆕 B-★3 可读物即 UI（2026-10-03·纸嫁衣借鉴）
                    #   物主笔记：把"物证怎么被发现的"写成角色手记，使物证本身承载叙事。
                    #   ⛔ 零分母：纯叙事文本，不含线索、不影响判定；样式刻意区别于 front_text。
                    if _sel_card.get("owner_note"):
                        null height 4
                        text _sel_card["owner_note"]:
                            size 11
                            color "#7a6a58"
                            line_leading 16
                    # 🆕 A08 · 2026-10-13：3D 旋转观察（玩家主动——点按钮全屏播放 360° 旋转视频）
                    if get_evidence_rotate_video(_selected_id):
                        null height 6
                        textbutton "◆ 旋转观察":
                            text_size 13
                            text_color "#e0d0a0"
                            background Solid("#3a3520")
                            hover_background Solid("#5a5030")
                            padding (10, 4)
                            action Function(open_evidence_rotate, _selected_id)
                    null height 4
                    text "（选中后点现场使用；或选另一物证对照）":
                        size 10
                        color "#555555"


# ------------------------------------------------------------------
# screen investigation_map —— 场景选择屏
#   search_hub 文本menu的可视化升级。按天显示可调查场景卡片列表。
#   仍然是按日解锁的有限场景选择，不是自由探索地图。
#   交互：点击场景卡片=Jump到对应label；未解锁场景灰化不可点。
# ------------------------------------------------------------------
screen investigation_map(day):
    zorder 50
    # 背景：大厅BG（复用现有BG，不新做美术）
    add "bg_hall"
    # 半透明遮罩
    add Solid("#00000099")

    vbox:
        xalign 0.5
        yalign 0.5
        spacing 15
        xsize 900

        # 标题
        text "（接下来，从哪里看起？）":
            size 24
            color "#cccccc"
            xalign 0.5

        # 场景卡片列表
        $ _locations = get_investigation_locations(day)
        vbox:
            spacing 10
            for _loc in _locations:
                $ _unlocked = _loc.get("unlocked", True)
                $ _completed = _loc.get("completed", False)
                button:
                    xfill True
                    ysize 90
                    if _unlocked:
                        background Solid("#1a1a1acc")
                        hover_background Solid("#2a2a2acc")
                        action [Function(record_window_visit, day, _loc.get("id", "")), Jump(_loc["jump_label"])]
                    else:
                        background Solid("#0a0a0a88")
                        sensitive False
                    hbox:
                        xfill True
                        yalign 0.5
                        spacing 15
                        # 缩略图（左侧小图）
                        if _loc.get("thumbnail"):
                            add _loc["thumbnail"]:
                                xsize 120
                                ysize 70
                                if not _unlocked:
                                    alpha 0.3
                        vbox:
                            xfill True
                            yalign 0.5
                            text _loc["name"]:
                                size 20
                                color ("#e0e0e0" if _unlocked else "#555555")
                            text _loc.get("desc", ""):
                                size 14
                                color ("#888888" if _unlocked else "#444444")
                        # 完成状态+收集进度（右侧）
                        vbox:
                            yalign 0.5
                            xalign 1.0
                            spacing 2
                            if _completed:
                                text "✓ 已调查":
                                    size 14
                                    color "#66aa66"
                                    xalign 1.0
                            elif not _unlocked:
                                null
                            # 🔴 2026-10-10 修（宪法 C3 零分母）：此处原有
                            #   `text "{}/{}".format(_got, len(_req))`（x/N 计数 ＋
                            #   完成度变色 `"#88aa88" if _got == len(_req)`）——
                            #   命中 §一·补2 b3.3 第①类。
                            #   ⚠️ 甄别：上方 `:3201` 已有 **「✓ 已调查」二元状态**，
                            #      足以承担"这个地点查完没有"的操作信息 ⇒ 计数**冗余**。
                            #   ⇒ 整段删除（含变色），⛔ 不另补文本。

        # 分隔线
        null height 10

        # 通用选项（从 INVESTIGATION_MAP_COMMON 动态渲染）
        hbox:
            spacing 20
            xalign 0.5
            for _opt in INVESTIGATION_MAP_COMMON:
                $ _act = _opt.get("action", "")
                if _act == "notebook":
                    button:
                        # 🔴 2026-10-03 修复（新旧账入口分裂）：原写
                        #   Show("notebook_screen", initial_tab="H") —— 指向**旧账**！
                        #   而 S 键／快捷栏「手帐」／主菜单「手账（3D）」三处均开**新账**
                        #   notebook_3d_screen。后果：同一枚「翻开手帐」按钮，在调查阶段
                        #   （本屏由 renpy.call_screen 打开）给出旧账、在对话中给出新账，
                        #   两套 UI 混用 = 玩家可见的不一致。
                        #   ✅ 统一为新账 overlay 模式（_standalone=True → ESC/合上走
                        #   Hide("journal_ovl")，绝不 Return，不打断宿主 call_screen）。
                        action [SetVariable("journal_closed", True),
                                SetVariable("journal_current", 0),
                                Function(renpy.show_screen, "notebook_3d_screen",
                                         _standalone=True, _tag="journal_ovl")]
                        padding (8, 4)
                        text _opt["name"]:
                            color "#888888"
                            hover_color "#cccccc"
                elif _act == "leave":
                    button:
                        action Return(None)
                        padding (8, 4)
                        text _opt["name"]:
                            color "#555555"
                            hover_color "#888888"


# ------------------------------------------------------------------
# screen evidence_present_screen —— 出示物证问询（轻井泽借鉴 #1/#2/#3 · 2026-10-10）
#   玩家在自由窗交互点调用（call screen evidence_present_screen, scene_id, persons）：
#     第 1 步：选在场之人（persons 列表，复用立绘视觉）
#     第 2 步：选要出示的物证（已持有的 H 类）
#     → 命中 EVIDENCE_PRESENT_REACTIONS[scene][person][evidence] → 播现象层口供
#       （含 P2 追问：PERSON_REVISIT_LINES 在 gate 满足时追加）；未命中→静默。
#   ⛔ 纪律：① 口供只给现象层（谁在哪/谁做过什么），归因永不出口；
#            ② 未命中静默零提示（#9，试错即推理）；③ 零分母（A.5）。
# ------------------------------------------------------------------
screen evidence_present_screen(scene_id, persons):
    modal True
    zorder 50
    add "bg_hall"
    add Solid("#00000099")

    if evidence_reaction_pending:
        use evidence_reaction_screen(evidence_reaction_pending)
    else:
        # 第 1 步：选人
        $ _available_persons = persons_with_evidence_to_offer(scene_id, persons)
        vbox:
            xalign 0.5
            yalign 0.5
            spacing 15
            xsize 900
            text "（向在场之人出示物证……）":
                size 24
                color "#cccccc"
                xalign 0.5
            if _available_persons:
                for _pid in _available_persons:
                    $ _person = AI_CHARACTERS.get(_pid, {"display": EVIDENCE_PRESENT_NAMES.get(_pid, _pid)})
                    $ _revisit_lines = _should_show_person_revisit(scene_id, _pid)
                    button:
                        xfill True
                        ysize 80
                        background Solid("#1a1a1acc")
                        hover_background Solid("#2a2a2acc")
                        action [SetVariable("ep_person", _pid),
                                Show("evidence_pick_screen", scene_id=scene_id, person_id=_pid)]
                        hbox:
                            xalign 0.0
                            xoffset 20
                            yalign 0.5
                            spacing 15
                            text _person.get("display", _pid):
                                size 20
                                color "#e0e0e0"
                            if _revisit_lines:
                                text "（有欲言又止的模样……）":
                                    size 14
                                    color "#b8924a"
                            else:
                                text "（出示物证）":
                                    size 14
                                    color "#888888"
            else:
                text "（暂时没有可出示的物证。）":
                    size 18
                    color "#888888"
                    xalign 0.5
            null height 10
            textbutton "（收起来）" action Return(None):
                xalign 0.5
                style "ai_style_button"


# 证人口供需要玩家读完再关闭；长内容可滚动。
screen evidence_reaction_screen(lines):
    add Solid("#000000bb")
    frame:
        xalign 0.5
        yalign 0.5
        xsize 1100
        ysize 650
        padding (45, 35)
        background Solid("#171719f2")
        vbox:
            spacing 20
            xfill True
            viewport:
                xfill True
                ysize 495
                mousewheel True
                draggable True
                scrollbars "vertical"
                vbox:
                    spacing 18
                    xfill True
                    for line in lines:
                        text line:
                            size 26
                            color "#e0e0e0"
            textbutton "继续" action SetVariable("evidence_reaction_pending", None):
                xalign 0.5
                style "ai_style_button"


# 第 2 步：选物证（已持有的 H 类，过滤 evidence_present 表里该 person 有反应的）
screen evidence_pick_screen(scene_id, person_id):
    modal True
    zorder 55
    add "bg_hall"
    add Solid("#000000e6")

    vbox:
        xalign 0.5
        yalign 0.5
        spacing 12
        xsize 900
        $ _who = AI_CHARACTERS.get(person_id, {"display": EVIDENCE_PRESENT_NAMES.get(person_id, person_id)})
        text "（你打算出示什么？——%s）" % _who.get("display", person_id):
            size 22
            color "#cccccc"
            xalign 0.5
        $ _rows = evidence_present_available_rows(scene_id, person_id)
        $ _shown = 0
        for _row in _rows:
            $ _ev = _row.get("evidence")
            if _ev:
                $ _shown += 1
                $ _title = CLUES.get(_ev, {}).get("title", _ev)
                button:
                    xfill True
                    ysize 64
                    background Solid("#1a1a1acc")
                    hover_background Solid("#2a2a2acc")
                    action [Function(use_evidence_on_person, scene_id, person_id, _ev),
                            Hide("evidence_pick_screen")]
                    hbox:
                        xalign 0.0
                        xoffset 20
                        yalign 0.5
                        text _title:
                            size 18
                            color "#e0e0e0"
        if _shown == 0:
            text "（你身上没有能让对方多看几眼的东西。）":
                size 16
                color "#777777"
                xalign 0.5
        null height 10
        textbutton "（放回怀里）" action Hide("evidence_pick_screen"):
            xalign 0.5
            style "ai_style_button"
