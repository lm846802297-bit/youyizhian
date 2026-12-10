################################################################################
## 初始化
################################################################################

## “init offset”语句可使此文件中的初始化语句在任何其他文件中的“init”语句之前运
## 行。
init offset = -2

## 调用 gui.init 会将样式重置为合理的默认值，并设置游戏的宽度和高度（基准分辨
## 率）。
init python:
    gui.init(1920, 1080)

## 启用对屏幕或变换中无效或不稳定属性的检查
define config.check_conflicting_properties = True

## ---- 2026-09-14 对话框改善4：打字机速度 ----
## 基准 35ms/字 ≈ 28.6 字/秒，取 28 cps。
## 角色差异（急促/沉思）由 Character 的 cps 属性逐角色覆盖，此处为全局基准。
## 快进/已读跳过时 Ren'Py 自动忽略 cps（整句瞬显），不影响快进体验。
define config.default_text_cps = 28


################################################################################
## GUI 配置变量
################################################################################


## 颜色 ##########################################################################
##
## 界面中文本的颜色。

## 整个界面中使用的强调色，用于标记和突出显示文本。
define gui.accent_color = '#b8924a'

## 当文本按钮既未被选中也未被悬停时使用的颜色。
define gui.idle_color = '#9a8f7a'

## 小的颜色用于小的文本，需要更亮/更暗才能达到同样的效果。
define gui.idle_small_color = '#aaaaaa'

## 当按钮和滑条被悬停时使用的颜色。
## 2026-09-16（主人拍板）：'#e8cf9a'（暖金）→ '#f3e2bc'（暖白）——标题菜单悬停要回到
## 「之前白色的亮的字体」（09-16 早间被撤销的常亮色），与 #ece7dd 正文白同系更「白」，
## 暖金对比不够白。影响面＝全部走 hover_color 的文本按钮（快捷栏/存档选中悬停含在内），
## 若嫌过宽，改回 '#e8cf9a' 并另建 gui.navigation_button_text_hover_color 单点定义即可。
define gui.hover_color = '#f3e2bc'

## 当文本按钮被选中但非焦点时使用的颜色。当一个按钮为当前屏幕或设置选项值时，会
## 处于选中状态。
define gui.selected_color = '#f0e6cf'

## 当文本按钮无法被选择时使用的颜色。
## 2026-09-17 UI-P1：从通用灰 #8888887f 改为暗金家族低饱和版 #6b615299，
## 与奶油底 #F5F0E8 + 暗金描边 #B8924A 色调统一；opacity 0x99 保证足够对比。
define gui.insensitive_color = '#6b615299'

## 滑条未填充的部分使用的颜色。这些颜色不直接使用，但在重新生成条形图像文件时使
## 用。
define gui.muted_color = '#1a1610'
define gui.hover_muted_color = '#2c2416'

## 对话和菜单选择文本使用的颜色。
define gui.text_color = '#ece7dd'
define gui.interface_text_color = '#ece7dd'

## 旁白文本颜色（2026-09-13 方案 C）：与对话色 #ece7dd 保持层次差但拉到达标对比度 6.2:1。
## 本剧本旁白占 62% 行数 / 67% 字数（83,015 字里 55,560 字是旁白），颜色不能太暗。
define gui.narration_color = '#c8bfae'

## ---- 对话框视觉规格（2026-09-13 设计说明落地）----
## 底框：暗色半透明 + 2px 金描边。
## ⚠ 实现手段修正：设计说明要求「纯程序化 RoundRect + LinearGradient」，但本 SDK
##   (8.5.3.26051504) 只导出 Solid / Frame / Bar —— 无 RoundRect / LinearGradient /
##   Circle / VBar（renpy/display/ 下无 shapes.py / gradient.py）。
##   → 描边改由 9-slice 切图承载（tools/_bake_ui_outline.py 烘焙四边金线）。
##     ⚠ 不能用 `outline` / `outline_color`：那两者是 **Text 专属**属性（全库仅 text.py
##       引用），挂在 Frame 上被静默忽略——不报错、lint 全绿、但不出描边。
##     圆点用文字 "●"（U+25CF 有字形）；进度条用水平 Bar 替代 VBar。
##   → 「圆角」无法实现：ui_dialog_box.png 实测为直角实心矩形（alpha 全域 228），
##     且本 SDK 无 RoundRect，故设计说明的圆角与「顶部内光」均省略。
define gui.textbox_width     = 1920         # 底框显式宽度（原 xfill True）
define gui.dialog_bg         = '#0d0a0800'  # 全透明（Frame 填充色；2026-09-17 由 e8 先降 b2 再归零——
                                            # ⛔ Frame 渲染=填充色与切图 alpha 叠加，b2(70%)+切图178(70%)
                                            #    = 实测 92% 不透明，透明度根本不降；归零后由切图主体
                                            #    alpha 178 单独承载 70% 不透明，金线 255 保留）
define gui.dialog_border     = '#b8924a59'  # 留档：金色描边目标色。⚠ 当前未被引用
                                            #   —— outline 对 Frame 不生效，描边已烘焙进 PNG
                                            #   （#b8924a 全不透明 2px）。保留以免丢失设计意图。
define gui.dialog_radius     = 8            # 留档：设计目标圆角。⚠ 当前无法实现（见上）
define gui.text_outline      = '#000000cc'  # 文本描边色（保暗底上的读性）

## UI 屏出入场淡入时长（秒）——2026-10-21 P2 立。
## 消费方：screens.rpy `transform ui_menu_fade`（game_menu 系屏 = 关于/存档/读档/设置/历史/帮助）。
## 调 UI 出入场节奏改这一处；⛔ theater.rpy 各段用显式 Dissolve(0.4~1.5) 是演出意图，
##   不并入本值（勿统一，见 docs/ux-specs/ui-design-specs.md §11）。
define gui.ui_transition_time = 0.15

## 内心独白：暗紫，与旁白暖灰区分（旁白=客观叙述，独白=主观心理）
define gui.thought_color     = '#b9a0d4'

## 姓名框字距。⚠ Ren'Py 8.5.3 无 letterspacing 参数，字母间距用 style 的 kerning 实现（像素）。
define gui.name_kerning      = 2

## 选项文本：亮金（设计说明 C 段；原为 #888888 灰，存在感过低）
define gui.choice_text_color = '#d4a855'



## 字体和字体大小 #####################################################################

## ---- 🆕 字形回退（2026-10-10）：缺字形 → 字体内替代 ----
## 背景：`SourceHanSansCN-Regular.otf` 缺 **100 个字形**（渲染面口径），其中 **87 个真上屏**
##   （`text "…"` / `return "…"` 字面量，数百处）——含 emoji（📄👤🔒…）与符号（▸ ✗ ⚡ ∎ ⊢…）。
##   ⚠️ 项目 **4 款字体全都缺**这些 emoji ⇒ ⛔ **无法靠字体回退解决**。
## ⭐ 方案：用 Ren'Py 的 `FontGroup.remap()` 在**渲染层**把缺字形映射为字体内已有的近似字符。
##   ✔ 一处定义 ⇒ **覆盖全部文本**（对白 ＋ UI）；✔ 不改任何剧本/数据源；✔ 可随时撤销。
## ⛔ 映射表只含**实测缺失**的码位（构建时已断言），且目标字形**均在字体内**（不会产生新豆腐）。
## 📄 全量清单见 `docs/字形覆盖扫描报告_20261010.md`
init python:
    _GLYPH_REMAP = {
        0x2080: 0x0030,   # ₀ → 0
        0x2081: 0x0031,   # ₁ → 1
        0x2082: 0x0032,   # ₂ → 2
        0x21A9: 0x2190,   # ↩ → ←
        0x21BB: 0x25CB,   # ↻ → ○
        0x220E: 0x25A0,   # ∎ → ■
        0x22A2: 0x2192,   # ⊢ → →
        0x23E9: 0x25B6,   # ⏩ → ▶
        0x23EA: 0x25C0,   # ⏪ → ◀
        0x23F0: 0x2299,   # ⏰ → ⊙
        0x23F1: 0x2299,   # ⏱ → ⊙
        0x23F3: 0x2299,   # ⏳ → ⊙
        0x23F8: 0x2225,   # ⏸ → ∥
        0x241F: 0x30FB,   # ␟ → ・
        0x25B8: 0x25B6,   # ▸ → ▶
        0x265F: 0x25CF,   # ♟ → ●
        0x2691: 0x203B,   # ⚑ → ※
        0x2696: 0x00A7,   # ⚖ → §
        0x26A1: 0x203B,   # ⚡ → ※
        0x26D4: 0x00D7,   # ⛔ → ×
        0x2705: 0x25CB,   # ✅ → ○
        0x2714: 0x25CB,   # ✔ → ○
        0x2709: 0x25AB,   # ✉ → ▫
        0x270D: 0x25AB,   # ✍ → ▫
        0x2715: 0x00D7,   # ✕ → ×
        0x2717: 0x00D7,   # ✗ → ×
        0x2718: 0x00D7,   # ✘ → ×
        0x2726: 0x25C6,   # ✦ → ◆
        0x2728: 0x25C6,   # ✨ → ◆
        0x274C: 0x00D7,   # ❌ → ×
        0x2753: 0x003F,   # ❓ → ?
        0x27F3: 0x25CB,   # ⟳ → ○
        0x27F9: 0x21D2,   # ⟹ → ⇒
        0x2B1C: 0x25A1,   # ⬜ → □
        0x2B50: 0x2605,   # ⭐ → ★
        0x2B55: 0x25CB,   # ⭕ → ○
        0xFE0F: 0x0020,   # ️ →  
        0x1F0CF: 0x25C6,   # 🃏 → ◆
        0x1F309: 0x25C6,   # 🌉 → ◆
        0x1F319: 0x25C6,   # 🌙 → ◆
        0x1F32B: 0x25C6,   # 🌫 → ◆
        0x1F331: 0x25C6,   # 🌱 → ◆
        0x1F3AD: 0x25C6,   # 🎭 → ◆
        0x1F3AF: 0x25C6,   # 🎯 → ◆
        0x1F3C6: 0x25C6,   # 🏆 → ◆
        0x1F3E0: 0x25C6,   # 🏠 → ◆
        0x1F442: 0x25C9,   # 👂 → ◉
        0x1F464: 0x25C9,   # 👤 → ◉
        0x1F465: 0x25C9,   # 👥 → ◉
        0x1F46E: 0x25C9,   # 👮 → ◉
        0x1F48E: 0x25C6,   # 💎 → ◆
        0x1F499: 0x25C6,   # 💙 → ◆
        0x1F4A0: 0x25C6,   # 💠 → ◆
        0x1F4A1: 0x25C6,   # 💡 → ◆
        0x1F4AC: 0x25C6,   # 💬 → ◆
        0x1F4BC: 0x25C6,   # 💼 → ◆
        0x1F4C3: 0x25AA,   # 📃 → ▪
        0x1F4C4: 0x25AA,   # 📄 → ▪
        0x1F4C5: 0x25AA,   # 📅 → ▪
        0x1F4C7: 0x25AA,   # 📇 → ▪
        0x1F4C8: 0x25AA,   # 📈 → ▪
        0x1F4C9: 0x25AA,   # 📉 → ▪
        0x1F4CA: 0x25AA,   # 📊 → ▪
        0x1F4CB: 0x25AA,   # 📋 → ▪
        0x1F4CC: 0x25AA,   # 📌 → ▪
        0x1F4CD: 0x25C6,   # 📍 → ◆
        0x1F4CE: 0x25AA,   # 📎 → ▪
        0x1F4D1: 0x25AA,   # 📑 → ▪
        0x1F4D6: 0x25AA,   # 📖 → ▪
        0x1F4DA: 0x25AA,   # 📚 → ▪
        0x1F4DC: 0x25AA,   # 📜 → ▪
        0x1F4DD: 0x25AA,   # 📝 → ▪
        0x1F4DE: 0x25C6,   # 📞 → ◆
        0x1F504: 0x25C6,   # 🔄 → ◆
        0x1F50A: 0x25C6,   # 🔊 → ◆
        0x1F50D: 0x25C6,   # 🔍 → ◆
        0x1F50E: 0x25CE,   # 🔎 → ◎
        0x1F500: 0x21C4,   # 🔀 → ⇄
        0x1F511: 0x2297,   # 🔑 → ⊗
        0x1F512: 0x2297,   # 🔒 → ⊗
        0x1F517: 0x221E,   # 🔗 → ∞
        0x1F525: 0x25C6,   # 🔥 → ◆
        0x1F52A: 0x25C6,   # 🔪 → ◆
        0x1F52E: 0x25C6,   # 🔮 → ◆
        0x1F534: 0x25CF,   # 🔴 → ●
        0x1F535: 0x25CF,   # 🔵 → ●
        0x1F53A: 0x25B2,   # 🔺 → ▲
        0x1F550: 0x2299,   # 🕐 → ⊙
        0x1F56F: 0x2299,   # 🕯 → ⊙
        0x1F575: 0x25C9,   # 🕵 → ◉
        0x1F578: 0x203B,   # 🕸 → ※
        0x1F5BC: 0x25C6,   # 🖼 → ◆
        0x1F5C2: 0x25AA,   # 🗂 → ▪
        0x1F5E3: 0x25C9,   # 🗣 → ◉
        0x1F5FA: 0x25C6,   # 🗺 → ◆
        0x1F610: 0x25C9,   # 😐 → ◉
        0x1F624: 0x25C9,   # 😤 → ◉
        0x1F62F: 0x25C9,   # 😯 → ◉
        0x1F630: 0x25C9,   # 😰 → ◉
        0x1F631: 0x25C9,   # 😱 → ◉
        0x1F64B: 0x25C9,   # 🙋 → ◉
        0x1F6AA: 0x25C6,   # 🚪 → ◆
        0x1F7E1: 0x25CF,   # 🟡 → ●
        0x1F7E2: 0x25CF,   # 🟢 → ●
        0x1F914: 0x25C9,   # 🤔 → ◉
        0x1F9D1: 0x25C9,   # 🧑 → ◉
        0x1F9E0: 0x25C6,   # 🧠 → ◆
        0x1F9E9: 0x25C6,   # 🧩 → ◆
        0x1F9EA: 0x25C6,   # 🧪 → ◆
    }

    def _yyza_font(path):
        """返回带字形回退的 FontGroup（缺字形 → 字体内替代）。"""
        _f = FontGroup().add(path, None, None)
        for _a, _b in _GLYPH_REMAP.items():
            _f.remap(_a, _b)
        return _f

## 游戏内文本使用的字体。
define gui.text_font = _yyza_font("fonts/SourceHanSansCN-Regular.otf")

## 角色名称使用的字体。
define gui.name_text_font = _yyza_font("fonts/SourceHanSansCN-Regular.otf")

## 游戏外文本使用的字体。
define gui.interface_text_font = _yyza_font("fonts/SourceHanSansCN-Regular.otf")

## ---- ADR-005：Serif 字体别名（正文保持 Sans 不变；Phase 5 EP01-S02 追加）----
define gui.nameplate_font = "fonts/SourceHanSerifSC-Regular.otf"   # 角色名牌（Serif Regular）
define gui.tracing_font   = "fonts/SourceHanSerifSC-Light.otf"     # 追记浮层（Serif Light）
define gui.chapter_font   = "fonts/SourceHanSerifSC-Light.otf"     # 章节页 / 卷标题（Serif Light）

init python:
    ## ADR-005 §3.6：Light→Regular 字重降级（50% 档 Light <12px 过细，自动换 Regular）
    ## kind: "nameplate" | "tracing" | "chapter"；scale: preferences.text_size_scale（0.5/1.0/1.5，EP01-S08 接入）
    def serif_font(kind, scale=1.0):
        if kind in ("tracing", "chapter") and scale < 0.75:
            return "fonts/SourceHanSerifSC-Regular.otf"   # 降级 Regular
        if kind in ("tracing", "chapter"):
            return "fonts/SourceHanSerifSC-Light.otf"
        return "fonts/SourceHanSerifSC-Regular.otf"        # nameplate 恒 Regular

## ---- 可访问性：色盲模式开关（ADR-006 §3.2 / EP-02 · S02）----
## 默认关闭。开启时在 4 类交互点（选择按钮 / 证据分类页签 / 结局标记 / F.7 记号）
## 叠加图形符号，符号库见 data/colorblind_symbols.rpy。
## 关闭时所有符号消失，UI 与默认零差异；用户在设置面板切换，跨会话保留。
default preferences.colorblind = False

## 普通对话文本的大小。
define gui.text_size = 33

## 角色名称的大小。
define gui.name_text_size = 36

## 游戏用户界面中文本的大小。
define gui.interface_text_size = 33

## 游戏用户界面中标签的大小。
define gui.label_text_size = 36

## 通知屏幕上文本的大小。
define gui.notify_text_size = 24

## 游戏标题的大小。
define gui.title_text_size = 75


## 标题和游戏菜单 #####################################################################

## 标题菜单和游戏菜单使用的图像。
define gui.main_menu_background = "images/ui/title_bg.jpg"          # 标题画面(美术提供, 2026-09-13)
define gui.game_menu_background = "images/ui/ui_title_bg.png"     # UI切图(程序化, 2026-09-12)


## 对话 ##########################################################################
##
## 这些变量控制对话如何在屏幕上逐行显示。

## 包含对话的文本框的高度。
## 2026-09-14 对话框改善：从 278 加高到 360，为追记浮层（900×120）预留空间。
## 对应设计规格 1920×360 底板。
## 2026-09-17 主人拍板：缩到 300（视觉偏大），同时降不透明度至 70%
##   （ui_dialog_box.png 主体 alpha 178 单独承载；dialog_bg 归零避免叠加变实）。
## 2026-11-19 主人续批：再缩到 240（占屏 22.2%）——原文「对话框太大了」；
##   同时正文列从 860 放宽到 1400（见下方 dialogue_width），长句改由横向承载。
##   ⚠ 三处几何的唯一真源仍是本文件：screens.rpy 的 _apply_saywindow_scale
##     自本日起改读 gui.*（此前硬编码 300/860/75，改本文件会被启动同步写回）。
define gui.textbox_height = 240

## 文本框在屏幕上的垂直位置。0.0 是顶部，0.5 是居中，1.0 是底部。
define gui.textbox_yalign = 1.0


## 叙述角色名字相对于文本框的位置。可以是从左侧或顶部起的整数像素，或设为 0.5 来
## 居中。
## 2026-11-19 专业排版对齐：360 → 300。名牌与正文同左缘（取消原 +42px 内缩）；
##   正文块 300..1700（中心 1000 ≈ 屏心 960），左右留白 300 / 220 趋于对称。
##   取自《山河旅探》等国产 AVG 的「名牌与正文共左缘」惯例（本作 UI 圣经 §1.1 同源规格）。
define gui.name_xpos = 300
define gui.name_ypos = -55   # 2026-09-14 T27：上移 33px 让底边描边脱离名牌框（名牌框底部 y=754，底边描边 y=773，脱离 19px）

## 角色名字的水平对齐方式。0.0 为左侧对齐，0.5 为居中显示，而 1.0 为右侧对齐。
define gui.name_xalign = 0.0

## 包含角色名字的方框的宽度、高度和边框尺寸，或设为 None 来自动确定其大小。
define gui.namebox_width = None
define gui.namebox_height = None

## 包含角色名字的方框的边界尺寸，以左、上、右、下顺序排列。
define gui.namebox_borders = Borders(10, 10, 10, 10)

## 若为 True，则名字框的背景将平铺；若为 False，则名字框的背景将缩放。
define gui.namebox_tile = False


## 对话相对于文本框的位置。可以是相对于文本框从左侧或顶部起的整数像素，或设为
## 0.5 来居中。
## 2026-11-19 专业排版对齐：402 → 300（与 name_xpos 同左缘，去掉原 42px 缩进）。
##   ⇒ 正文块 300..1700：左 300 / 右 220，视觉重心回到屏幕中线附近；
##   旧值 402..1802 右缘仅余 118px，正文整体右倾、贴屏边（真机帧 _shot_s100_long.png 实锤）。
define gui.dialogue_xpos = 300
## 2026-11-19：75 → 38。框高同步缩到 240 后，原 75 会把正文压到框底、
##   只剩约 2.4 行可见（快捷栏还占底部 ~60px）；收到 38 后 1.0 档有 3 行净空。
define gui.dialogue_ypos = 38

## 对话文本的最大宽度，以像素为单位。
## 2026-09-14 对话框改善3：从 1116 收窄到 860（每行 22-28 字，短行慢读）。
## 2026-11-19 主人续批（推翻上一条的字数口径）：原文「字体显示区域过窄，
##   需要能换行」——860 在 1920 宽屏上左右留白过大、长句被切成过多短行，
##   且 1.0 档仅 26 字/行时，60 字以上台词就要 3 行起。放宽到 1400：
##   1.0 档 ≈42 字/行（33px 字 × 42 ≈ 1386），右缘 300+1400=1700（余 220px）；
##   长句优先横向铺开，仍由引擎自动换行（say_dialogue 的 xsize 即换行宽）。
define gui.dialogue_width = 1400

## 对话文本的水平对齐方式。0.0 为左侧对齐，0.5 为居中显示，而 1.0 为右侧对齐。
define gui.dialogue_text_xalign = 0.0


## 按钮 ##########################################################################
##
## 这些变量以及 gui/button 中的图像文件控制着按钮显示方式。

## 按钮的宽度和高度像素数。如果为 None，则 Ren'Py 将计算大小。
define gui.button_width = None
define gui.button_height = None

## 按钮两侧的边框，按左、上、右、下的顺序排列。
define gui.button_borders = Borders(6, 6, 6, 6)

## 若为 True，则背景图像将平铺。若为 False，则背景图像将线性缩放。
define gui.button_tile = False

## 按钮使用的字体。
define gui.button_text_font = gui.interface_text_font

## 按钮所使用的文本大小。
define gui.button_text_size = gui.interface_text_size

## 按钮文本在各种状态下的颜色。
define gui.button_text_idle_color = gui.idle_color
define gui.button_text_hover_color = gui.hover_color
define gui.button_text_selected_color = gui.selected_color
define gui.button_text_insensitive_color = gui.insensitive_color

## 按钮文本的水平对齐方式。（0.0 为左侧对齐，0.5 为居中对齐，而 1.0 为右侧对
## 齐）。
define gui.button_text_xalign = 0.0


## 这些变量覆盖了不同类型按钮的设置。关于可用的按钮种类以及每种按钮的用途，请参
## 阅 gui 文档。
##
## 这些定制由默认界面使用：

define gui.radio_button_borders = Borders(27, 6, 6, 6)

define gui.check_button_borders = Borders(27, 6, 6, 6)

define gui.confirm_button_text_xalign = 0.5

define gui.page_button_borders = Borders(15, 6, 15, 6)

define gui.quick_button_borders = Borders(15, 6, 15, 0)
define gui.quick_button_text_size = 21
define gui.quick_button_text_idle_color = gui.idle_small_color
define gui.quick_button_text_selected_color = gui.accent_color

## 您还可以通过添加正确命名的变量来添加自己的定制。例如，您可以将以下几行取消注
## 释来设置导航按钮的宽度。

define gui.navigation_button_width = 320
## 2026-09-16 复原版：删除 define gui.navigation_button_text_size = 40（09-13 备份中无此行，
## 系后加）。40 号字使导航按钮行距达 77px（59.2 行高+12 padding+6 间距），原版实测 67.7px
## = 33 号（48.8+12+6）——删除后回落 gui.button_text_size=gui.interface_text_size=33，与原版一致。


## 选项按钮 ########################################################################
##
## 游戏内菜单使用的选项按钮。

## 2026-11-19 第十二刀（A 案·案卷切片）：形状从「药丸 1185」改为「直角 1400 窄条」，
##   与对话框同语言（直角 4px / 左缘 3px 金线 / 上下 1px 细线 / #655028 同色系）。
##   borders 同步收窄到 6/2（旧 150 会把左金线拉伸变形）；高度由 padding 控制 ≈60。
## 2026-11-20：hover 切片重绘（让「描边亮起」真的变亮，而非只提高不透明度）——
##   左金脊 #b8924a → #dcb87c，上下细线 #655028 α120 → #c9a45e α200，暗底 α188 → α214。
##   旧图备份：gui/button/choice_hover_background.png.bak_glow_20261120。
define gui.choice_button_width = 1400
define gui.choice_button_height = None
define gui.choice_button_tile = False
define gui.choice_button_borders = Borders(6, 2, 6, 2)
define gui.choice_button_text_font = "fonts/SourceHanSerifSC-Regular.otf"   # 2026-11-19 第十二刀：与名牌/追记同族 Serif
define gui.choice_button_text_size = gui.text_size
define gui.choice_button_text_xalign = 0.5
define gui.choice_button_text_idle_color = '#ece7dd'
define gui.choice_button_text_hover_color = '#f3e2bc'
define gui.choice_button_text_insensitive_color = gui.insensitive_color


## 存档按钮 ########################################################################
##
## 存档按钮是一种特殊的按钮。它包含一个缩略图和描述该存档内容的文本。存档使用
## gui/button 中的图像文件，就像其他类型的按钮一样。

## 存档位按钮。
define gui.slot_button_width = 414
define gui.slot_button_height = 270
define gui.slot_button_borders = Borders(15, 15, 15, 15)
define gui.slot_button_text_size = 21
define gui.slot_button_text_xalign = 0.5
define gui.slot_button_text_idle_color = gui.idle_small_color
define gui.slot_button_text_selected_idle_color = gui.selected_color
define gui.slot_button_text_selected_hover_color = gui.hover_color

## 存档所用缩略图的宽度和高度。
define config.thumbnail_width = 384
define config.thumbnail_height = 216

## 存档网格中的列数和行数。
define gui.file_slot_cols = 3
define gui.file_slot_rows = 2


## 定位和间距 #######################################################################
##
## 这些变量控制各种用户界面元素的位置和间距。

## 导航按钮左侧相对于屏幕左侧的位置。
define gui.navigation_xpos = 100

## 快进指示器的垂直位置。
define gui.skip_ypos = 15

## 通知界面的垂直位置。
define gui.notify_ypos = 68

## 菜单选项之间的间距。
define gui.choice_spacing = 14   # 2026-11-19 第十二刀：33 → 14（专业 AVG 选项组通常 8–20，33 显得松散）

## 标题菜单和游戏菜单的导航部分中的按钮。
define gui.navigation_spacing = 6

## 控制设置项目之间的间隔量。
define gui.pref_spacing = 15

## 控制设置按钮之间的间距。
define gui.pref_button_spacing = 0

## 存档页面按钮之间的间距。
define gui.page_spacing = 0

## 存档按钮之间的间距。
define gui.slot_spacing = 15

## 标题菜单文本的位置。
define gui.main_menu_text_xalign = 1.0


## 框架 ##########################################################################
##
## 这些变量控制在不存在覆盖层或窗口时可以包含用户界面组件的框架的外观。

## 通用框架。
define gui.frame_borders = Borders(6, 6, 6, 6)

## 用作确认界面部分的框架。
define gui.confirm_frame_borders = Borders(60, 60, 60, 60)

## 用作快进界面部分的框架。
define gui.skip_frame_borders = Borders(24, 8, 75, 8)

## 用作通知界面部分的框架。
define gui.notify_frame_borders = Borders(24, 8, 60, 8)

## 框架背景是否应平铺？
define gui.frame_tile = False


## 条，滚动条和滑块 ####################################################################
##
## 这些语句控制条，滚动条和滑块的外观和大小。
##
## 默认的 GUI 仅使用滑块和垂直滚动条。所有其他栏仅在创建者编写的屏幕中使用。

## 水平条，滚动条和滑块的高度。垂直条，滚动条和滑块的宽度。
define gui.bar_size = 38
define gui.scrollbar_size = 18
define gui.slider_size = 38

## 若为 True，则条的底图平铺。若为 False，则条的底图线性缩放。
define gui.bar_tile = False
define gui.scrollbar_tile = False
define gui.slider_tile = False

## 水平边框。
define gui.bar_borders = Borders(6, 6, 6, 6)
define gui.scrollbar_borders = Borders(6, 6, 6, 6)
define gui.slider_borders = Borders(6, 6, 6, 6)

## 垂直边框。
define gui.vbar_borders = Borders(6, 6, 6, 6)
define gui.vscrollbar_borders = Borders(6, 6, 6, 6)
define gui.vslider_borders = Borders(6, 6, 6, 6)

## What to do with unscrollable scrollbars in the game menu. "hide" hides them,
## while None shows them.
define gui.unscrollable = "hide"


## 历史 ##########################################################################
##
## 历史记录屏幕显示玩家已经阅读过的对话。

## Ren'Py 将保留的对话历史块数。
## 2026-09-15 待办16：250 → 500。全剧本约 9900 行，250 条中途即被顶掉；
##   推理玩家回看证词是刚需，内存代价可忽略（纯文本条目）。
define config.history_length = 500

## 历史屏幕条目的高度，或设置为 None 以使高度变量自适应。
define gui.history_height = 210

## 在历史记录屏幕条目之间添加额外的空间。
define gui.history_spacing = 0

## 所指定叙述角色的标签的坐标、宽度和对齐方式。
define gui.history_name_xpos = 233
define gui.history_name_ypos = 0
define gui.history_name_width = 233
define gui.history_name_xalign = 1.0

## 对话文本的坐标、宽度和对齐方式。
define gui.history_text_xpos = 255
define gui.history_text_ypos = 3
define gui.history_text_width = 1110
define gui.history_text_xalign = 0.0


## NVL 模式 ######################################################################
##
## NVL 模式屏幕显示 NVL 模式的角色所产生的对话。

## NVL 模式背景窗口的背景边框。
define gui.nvl_borders = Borders(0, 15, 0, 30)

## Ren'Py 所显示的 NVL 模式条目的最大数量。当要显示的条目多于此数量时，最旧的条
## 目将被删除。
define gui.nvl_list_length = 6

## NVL 模式条目的高度。将此设置为 None 可使条目动态调整高度。
define gui.nvl_height = 173

## 当 gui.nvl_height 为 None 时，NVL 模式条目之间的间距，以及 NVL 模式条目和 NVL
## 模式菜单之间的间距。
define gui.nvl_spacing = 15

## 所指定叙述角色的标签的坐标、宽度和对齐方式。
define gui.nvl_name_xpos = 645
define gui.nvl_name_ypos = 0
define gui.nvl_name_width = 225
define gui.nvl_name_xalign = 1.0

## 对话文本的坐标、宽度和对齐方式。
define gui.nvl_text_xpos = 675
define gui.nvl_text_ypos = 12
define gui.nvl_text_width = 885
define gui.nvl_text_xalign = 0.0

## nvl_thought 文本（由 nvl_narrator 字符表示的文本）的位置，宽度和对齐方式。
define gui.nvl_thought_xpos = 360
define gui.nvl_thought_ypos = 0
define gui.nvl_thought_width = 1170
define gui.nvl_thought_xalign = 0.0

## NVL menu_buttons 的位置。
define gui.nvl_button_xpos = 675
define gui.nvl_button_xalign = 0.0


## 本地化 #########################################################################

## 该变量控制允许在何时换行。默认值适用于大多数语言。可用的值请参见 https://
## www.renpy.org/doc/html/style_properties.html#style-property-language

define gui.language = "unicode"


# ------------------------------------------------------------------
# UI 音效接入（v10 · 2026-09-12 定义；2026-09-16 接线完毕）
# 4 个 UI 音效：audio_map.rpy 的 UI_SFX 表 + play_ui_sfx() helper（ui channel）
# 文件已就位（2026-09-14 下载）：sfx_click.wav / sfx_hover.wav /
# sfx_chapter_start.wav / sfx_ending_reveal.wav，位于 audio/sfx/。
#
# 接线约定（已用于 screens.rpy navigation / quick menu）：
#   · 点击音：action Compound 首项 → 原 action 前置 [Function(play_ui_sfx, "click"), ...]
#   · 悬停音：hovered Function(play_ui_sfx, "hover")（Button 类的 statement keyword）
#   · 章节提示音：play_bg() 入口按 CHAPTER_START_PASSES 集合触发
#   · 结局揭示音：play_bg() 入口按 CHAPTER_ENDING_PASSES 集合触发
#
# ⚠ Ren'Py 8.5.3 事实（本项目实测）：
#   · Button 类有 hovered/unhovered 作为 statement keyword（behavior.py:924-925），
#     hover 音效用 `hovered Function(...)` 设置；on "hovered" action X() 是错误语法
#     （on 只接受 style property，action 非 style property，会在 hover 时覆盖 button 的
#     action 导致点击行为异常）
#   · screen 副作用一律 Function(...) 直调，禁 $ 语句（会 restart_interaction 死循环）
#   · style.hover_sound 存在（00style.rpy:207）但 button 不读它；hover 音效走 hovered kw
# ------------------------------------------------------------------

################################################################################
## 存档信任确认（跨设备读档时的唯二提示 · 2026-10-25 task-2）
################################################################################
## 出处：renpy/common/00gui.rpy:459-460 的英文原文是开发者恐吓口吻
##   (“Maliciously constructed save files can harm your computer…”),
##   玩家面 ⛔ 不许出现「篡改／损坏／存档」这类开发者术语，
##   改成**剧情内说法**（昭和平屋怪谈调性：这间屋子里的手记会认人）。
## 生效点：renpy/savetoken.py:168/173 读档验签失败时 ask(gui.UNKNOWN_TOKEN) /
##   ask(gui.TRUST_TOKEN)（两次都是 yes/no 确认）。
## 顺序：本文件 init offset = -2 ⇒ 在 00gui.rpy 的 `init -1150 python in gui:`
##   之后执行 ⇒ 覆盖生效（不是被覆盖）。
define gui.UNKNOWN_TOKEN = "这本手记不是在这栋平屋里写成的——墨迹还认得别的屋子。\n\n执意翻开吗？"
define gui.TRUST_TOKEN = "往后若再遇上同一支笔留下的手记，也一并当作自己的吗？\n\n（这栋平屋里若一直只有你一人，才可以应下。）"
