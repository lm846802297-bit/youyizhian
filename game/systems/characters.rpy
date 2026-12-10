# -*- coding: utf-8 -*-
# ============================================================================
# systems/characters.rpy —— 人物图鉴（手帐第 5 页签「人物」）
# ----------------------------------------------------------------------------
# 归属：engineering-lead（UI 逻辑层）
# 依据：design/系统UX规格_人物图鉴_20260915.md v1.1（已定稿）
# 主人裁定：2026-09-15 06:36 方案 B（动态出现 · 严格正脸解锁）+ 06:44 R-4（tashima 死后揭示）
#
# ★ 铁律（延用 v3.6 §9 与非目标裁定）：
#   P-A：图鉴只显示**已出现**过的角色；未出现者 slot 不占位
#   P-B：正脸清晰镜头才算解锁（远景/背影/侧脸/剪影 CG 都不算）
#   P-C：剪影态 → 立绘态，无动画切换（不产生"解锁仪式感"违反 §9.3）
# ★ 零吸引：无红点、无角标、无音效、不自动展开、不写"未解锁"
# ★ 特殊角色处理：
#   hiasa / kinuyo → 双立绘共卡（kinuyo 无 PNG，改用极轻追加文字暗示）
#   makkato / 龙树赖家 → 单立绘，不切
#   kanae / marie → 双胞胎合并 1 张卡（默认展示 kanae）
#   tashima → 已死亡角色"死后揭示"，跳过剪影态直接立绘
#   nakamori → 2026-09-19 立绘资源补齐接入（spr_nakamori_01＋outline），图鉴正常收录
# ============================================================================
init offset = -1

init python:

    # ---- 跨存档持久化字段：首次访问自动创建 ----
    # 与 systems/gallery.rpy 同款模式（避免 data/persistent.rpy 不存在的问题）
    if not isinstance(persistent.unlocked_chars, dict):
        persistent.unlocked_chars = {}

    # ---- 角色目录：code → (显示名, 定位语, 主立绘 id, outline 文件名, 特殊标记, 简介) ----
    # 主立绘 id 用于 spr_fit_alpha("<id>") 或 Image("images/spr/<id>.png")
    # outline 文件名 = "images/spr/outline/<name>"
    # 简介（第 6 字段）：图鉴卡片显示于定位语下方；约束＝**≤2 行**
    #   （右栏文本区宽 740 / 字号 22 ≈ 每行 33 全角字符；2026-09-17 随
    #    viewport 收窄 1080→1004、行 frame 1040→976 由 804 同步更新）。
    #   2026-09-16 15:3x 主人拍板：kisarazu 简介扩写为两行版（含引语），成为
    #   首个超一行条目——纵排版右栏宽度足够，布局零改动（已真机复验两行不溢出）。
    #   素材口径＝《角色一览_20260916.md》§二（世界观集 §五公开身份 ＋ 角色集性格，
    #   已剔除全部剧透：死亡方式/凶手/真实血缘/日纱＝绢代/比拟对照/密室构成）。
    # ⚠ 2026-09-16 修正 5 处元数据与原作不符（原为开发期笔误）：
    #   mitsue「今镜实朝/今镜家女」→「今镜雾绘/菅彦之女」（剧本 d3_amine.rpy L1015
    #     `mitsue "爸爸！"`，data/characters.rpy L52 对话框名即「今镜雾绘」）
    #   kawaramachi「佣人」→「私家侦探」；shizuma「今镜家仆」→「今镜御诸之子」；
    #   sugihiko「秘书」→「畝傍之子」；unebi「今镜家子」→「现任会长」
    # 🛡 勿改 code 名（2026-09-16 13:2x 核实）：`mitsue` 是「雾绘」（霧絵 Mitsue）的正确
    #   罗马字，code 名从头到尾正确。旧值里的「实朝」是**香月实朝**（叙述者，code=kozuki）
    #   的字——两个不同角色，旧图鉴只是把「实朝」错安到 mitsue 的显示名上，code 没错。
    #   code 名权威源＝data/characters.rpy 的 Character("显示名") 定义，核 code↔角色
    #   必须先查它，不要凭旧值里的汉字推论同源。
    CHARACTER_CATALOG = {
        "kisarazu":     ("木更津",         "名侦探",          "spr_kisarazu_01",     "spr_kisarazu_01_outline.png",     None,          "从容、自恋、好卖弄，对猎奇与混沌有近乎审美的渴望，只接自己感兴趣的案子"),
        "kozuki":       ("香月",           "推理小说家",      "spr_kozuki_01",       "spr_kozuki_01_outline.png",       None,          "初出茅庐的推理小说家，木更津大学时代的同好，本作的叙述者「我」"),
        "makkato":      ("麦卡托",         "铭侦探",          "spr_makkato_01",      "spr_makkato_01_outline.png",      None,          "戴高筒礼帽的私家侦探，目中无人、玩世不恭，铭侦探——即具有纪念意义的，里程碑式的侦探"),
        "mitsue":       ("今镜雾绘",       "菅彦之女",        "spr_mitsue_01",       "spr_mitsue_01_outline.png",       None,          "菅彦之女，五个月前自美国来日，娴静病弱"),
        "yugao":        ("夕颜",           "今镜家养女",      "spr_yugao_01",        "spr_yugao_01_outline.png",        None,          "御诸的养女、静马之妹，知性冷静"),
        "kanae_marie":  ("万里绘 · 加奈绘", "双胞胎",          "spr_kanae_01",        "spr_kanae_01_outline.png",        "twin",        "有马的双胞胎女儿，淡粉色调的统一装束，容貌完全相同，心智停留在孩童阶段"),
        "ito":          ("今镜伊都",       "委托人",          "spr_ito_01",          "spr_ito_01_outline.png",          None,          "多侍摩长子，终日闭居，自有其信仰生活"),
        "shizuma":      ("静马",           "今镜御诸之子",    "spr_shizuma_01",      "spr_shizuma_01_outline.png",      None,          "御诸之子、夕颜的义兄，对木更津与香月抱有莫名的强烈敌意"),
        "arima":        ("今镜有马",       "今镜家子",        "spr_arima_01",        "spr_arima_01_outline.png",        None,          "伊都之子，爱马，常外出写生"),
        "tashima":      ("今镜多侍摩",     "今镜家长 · 已故", "spr_tashima_01",      "spr_tashima_01_outline.png",      "dead_only",   "今镜集团第二代社长兼会长，享年 95 岁"),
        "sugihiko":     ("菅彦",           "畝傍之子",        "spr_sugihiko_01",     "spr_sugihiko_01_outline.png",     None,          "文弱戴银框眼镜，消极缺乏自信"),
        "unebi":        ("今镜畝傍",       "现任会长",        "spr_unebi_01",        "spr_unebi_01_outline.png",        None,          "光头八字胡、灰眼珠，自称「老朽」"),
        "shiizuki":     ("今镜椎月",       "今镜家子",        "spr_shiizuki_01",     "spr_shiizuki_01_outline.png",     None,          "多侍摩之女，三十年前私奔后下落不明"),
        "hiasa":        ("久保日纱",       "家政妇",          "spr_hiasa_01",        "spr_hiasa_01_outline.png",        "dual_portrait", "在苍鸦城帮佣约 25 年，双胞胎的代理母亲"),
        "tsujimura":    ("辻村",           "警部",            "spr_tsujimura_01",    "spr_tsujimura_01_outline.png",    None,          "京都府警搜查一课，现实主义者"),
        "horii":        ("堀井",           "刑警",            "spr_horii_01",        "spr_horii_01_outline.png",        None,          "搜查一课王牌，辻村的左膀右臂"),
        "yamabe":       ("山部",           "长工",            "spr_yamabe_01",       "spr_yamabe_01_outline.png",       None,          "约 60 岁长工，每周来宅两次"),
        "kawaramachi":  ("河原町",         "私家侦探",        "spr_kawaramachi_01",  "spr_kawaramachi_01_outline.png",  None,          "京都知名私家侦探，人称「京都奇男子」"),
        "nakamori":     ("中森",           "刑警",            "spr_nakamori_01",     "spr_nakamori_01_outline.png",     None,          "搜查一课刑警，辻村的部下，跑动上楼满脸通红"),
    }

    # ---- 排序：按首次出现日，同一天按目录定义顺序 ----
    # 用 tuple 保留原定义顺序（避免 index() 查找）
    CHARACTER_ORDER = list(CHARACTER_CATALOG.keys())

    # 双胞胎别名映射：任意一方触发 → 复合 key
    # ⚠ 剧本里 dialogue code 与 catalog code 可能不一致：
    #   - 家政妇 dialogue="hisae" → catalog="hiasa"（图片文件名用 hiasa）
    #   - 双胞胎 dialogue="kanae"/"marie" → catalog="kanae_marie"（合并卡）
    TWIN_ALIAS = {
        "kanae": "kanae_marie",
        "marie": "kanae_marie",
        "hisae": "hiasa",
    }

    # ---- 埋点函数：剧本在角色首次出现的剧本位置调用 ----
    def note_char_met(code, day, revelled=False):
        """记录角色出现/揭示（幂等）。

        参数：
            code      = 角色代码（如 "kisarazu"）；双胞胎可用 "kanae" 或 "marie"
            day       = 首次出现日（0..8）
            revelled  = True 时立绘解锁（跳过剪影态）；False 时只入剪影态
        """
        # 双胞胎别名归一到复合 key
        actual_code = TWIN_ALIAS.get(code, code)
        if actual_code not in CHARACTER_CATALOG:
            return  # 未知 code 静默跳过（防剧本错埋）

        if actual_code not in persistent.unlocked_chars:
            persistent.unlocked_chars[actual_code] = {
                "seen": False,
                "revelled": False,
                "day": day,
                "revelled_hiasa": False,   # 仅 hiasa 用
            }
        entry = persistent.unlocked_chars[actual_code]
        was_new = not entry["seen"]      # J 微反馈：捕获是否首次登场（幂等重入为 False）

        if not entry["seen"]:
            entry["seen"] = True
            entry["day"] = day

        if revelled:
            entry["revelled"] = True
            if actual_code == "hiasa":
                entry["revelled_hiasa"] = True

        # J 微反馈（2026-10 · 与 add_clue 同 pattern · 阅读隧道清单 §② J 类）：
        #   首次登场 → 0.8s「＋ 图鉴」角标（复用 acquired_toast screen · label="图鉴"）；
        #   幂等重入不重复触发（was_new 为 False）。不弹提示/不计数。
        if was_new:
            try:
                renpy.show_screen("acquired_toast", label="图鉴")
            except Exception:
                pass

    # ---- UI 查询 helper ----
    def sorted_met_chars():
        """按首次出现日排序返回已出现角色 code 列表。

        排序规则：先按 day，再按目录定义顺序（保持同一天内的稳定顺序）。
        """
        met = []
        for c in CHARACTER_ORDER:
            e = persistent.unlocked_chars.get(c)
            if e and e.get("seen"):
                met.append(c)
        met.sort(key=lambda c: (persistent.unlocked_chars[c]["day"],
                                CHARACTER_ORDER.index(c)))
        return met

    def char_is_revelled(code):
        """该角色是否已解锁正脸立绘。"""
        entry = persistent.unlocked_chars.get(code, {})
        if code == "hiasa":
            return bool(entry.get("revelled_hiasa"))
        return bool(entry.get("revelled", False))

    def char_portrait_id(code):
        """返回该角色的主立绘 id（供 spr_fit_alpha 或 Image 用）。"""
        return CHARACTER_CATALOG[code][2]

    def char_outline_path(code):
        """返回该角色的剪影 PNG 相对路径。"""
        return "images/spr/outline/" + CHARACTER_CATALOG[code][3]

    def char_meta(code):
        """返回该角色的 (显示名, 定位语) 元组。"""
        return CHARACTER_CATALOG[code][0], CHARACTER_CATALOG[code][1]

    def char_blurb(code):
        """返回该角色的图鉴简介（≤2 行，定位语下方的小字；kisarazu 为两行版）。

        ⚠ 隐私层：文案取自《docs/01_剧本与改编/角色一览_20260916.md》§二，口径为世界观集
          §五「公开身份」，不含死亡方式／凶手／真实血缘／日纱＝绢代／
          比拟对照／密室构成等剧透内容。
        """
        return CHARACTER_CATALOG[code][5]

    # ---- 图鉴全名（2026-09-16 主人裁定：卡片主显示由短名改为**全名**）----
    # 唯一事实源＝data/characters.rpy 的 Character("...") 名牌名；本表只做
    # 「名牌名 → 图鉴全名」的补齐映射，不新增任何事实。
    # 三条特例（均可在 data/characters.rpy 行内注释回溯）：
    #   · hiasa      名牌「日纱」→ 图鉴「久保日纱」（补家名；见 docs/01_剧本与改编/角色一览_20260916.md §一）
    #   · tsujimura  名牌「辻村警部」→ 图鉴「辻村」（无 given name；「警部」是头衔，定位语栏已承担，不重复）
    #   · horii      名牌「堀井刑警」→ 图鉴「堀井」（同上）
    # ⛔ 不改 CHARACTER_CATALOG 第 0 字段（短显示名）：char_meta() 语义与
    #    design/系统UX规格_人物图鉴 §4.3 定位语表口径保持不变，向后兼容。
    CHARACTER_FULLNAMES = {
        "kisarazu":      "木更津悠也",
        "kozuki":        "香月实朝",
        "makkato":       "麦卡托鲇",
        "mitsue":        "今镜雾绘",
        "yugao":         "今镜夕颜",
        "kanae_marie":   "今镜万里绘 · 今镜加奈绘",
        "ito":           "今镜伊都",
        "shizuma":       "今镜静马",
        "arima":         "今镜有马",
        "tashima":       "今镜多侍摩",
        "sugihiko":      "今镜菅彦",
        "unebi":         "今镜畝傍",
        "shiizuki":      "今镜椎月",
        "hiasa":         "久保日纱",
        "tsujimura":     "辻村",
        "horii":         "堀井",
        "yamabe":        "山部民生",
        "kawaramachi":   "河原町祗圆",
    }

    def char_full_name(code):
        """返回图鉴卡片主显示的**全名**；映射缺项时回退到短显示名。

        回退而非抛错：与 note_char_met() 的「未知 code 静默跳过」同款防御，
        剧本错埋时不崩卡（图鉴是回顾工具，不因一行错埋让整个手帐页白屏）。
        """
        return CHARACTER_FULLNAMES.get(code, CHARACTER_CATALOG[code][0])

    # ---- 图鉴卡片图区渲染（等比适配，防拉伸变形）----
    # 🔴 2026-09-16 真机根因：Ren'Py 8.5.3 Image() 只按**文件路径**解析——
    #   im.py Image.load() 调 renpy.loader.load(filename, directory="images")，
    #   而 loader.get_prefixes() 的前缀依次是 config.search_prefixes（默认 [""]）
    #   与 "images/"，即只试 game/spr_xxx.png 与 game/images/spr_xxx.png，
    #   **完全不走 image 声明名**。故 `Image(_pid + ".png")` 必 FileNotFoundError。
    #   反例：Transform(child) 走 renpy.easy.displayable_or_none(child)
    #   （transform.py:746）→ ImageReference → 按 image 名解析，故可复用
    #   images_spr_png.rpy 的 spr_fit_alpha。lint 查不出此雷（Image 在
    #   screen 内是运行时求值），必须真机探针验证。
    def char_fit_portrait(pid, h=170):
        """立绘态：透明底立绘等比适配（复用全局 spr_fit_alpha 查 _SPR_SIZE 表）。"""
        return spr_fit_alpha(pid, h)

    def char_fit_silhouette(pid, outline_path, h=170):
        """剪影态：outline 无 image 声明，只能走完整文件路径 + 等比适配。

        outline 与同名立绘同高 1400（实测 spr_arima 647 / hiasa 1053 /
        horii 1065 / ito 1328 / kawaramachi 1205 × 1400），故宽度直接取
        _SPR_SIZE[pid]，不另建 outline 尺寸表（避免两份表漂移）。
        """
        from renpy.display.transform import Transform
        w, hh = _SPR_SIZE.get(pid, (1057, 1400))
        return Transform(Image(outline_path), size=(int(round(h * w / hh)), h))



## ===========================================================================
## 人物图鉴屏（手帐第 5 页签「人物」；use 块形式，嵌入手帐 frame）
## ===========================================================================
##   · 布局（2026-09-16 主人裁定 · 纵排版）：**单列滚动列表**，每行 =
##     立绘（左）＋ 全名／定位语／简介（右）；下一个人物排在本人物**正下方**。
##     原 4 列网格（240×320 卡）已废弃——纵排便于逐人细读简介。
##   · 卡片主显示＝**全名**（char_full_name()；事实源＝data/characters.rpy 名牌名）
##   · 字体分级：全名 28 / 定位语 20 / 简介 22 / 追加暗示 18
##   · 未出现的角色完全不显示（无空剪影占位）
##   · 剪影态：outline PNG；立绘态：立绘 PNG（hover 提亮 + 1.05× 放大）
##   · 简介 ≤32 字，文案见 char_blurb() / docs/01_剧本与改编/角色一览_20260916.md（无剧透口径）
##   · 无动画切换（延用 P-C 铁律：剪影态 → 立绘态无动画）
##   · 已死亡角色 tashima 跳过剪影态，直接立绘态
##   · 无音效、无红点、无角标、无自动展开
## ===========================================================================
##   · 布局：4 列 × N 行滚动网格；卡片 240 × 300
##   · 未出现的角色完全不显示（无空剪影占位）
##   · 剪影态：outline PNG + 名字 + 定位语 + 简介（灰）
##   · 立绘态：立绘 PNG + 名字 + 定位语 + 简介；hover 时提亮 + 1.05× 放大 + 名字变暗金
##   · 简介 ≤32 字、≤2 行（size 13），文案见 char_blurb() / docs/01_剧本与改编/角色一览_20260916.md
##   · 无动画切换（延用 P-C 铁律：剪影态 → 立绘态无动画）
##   · 已死亡角色 tashima 跳过剪影态，直接立绘态
##   · 无音效、无红点、无角标、无自动展开
## ===========================================================================
screen characters_screen():

    # ⛔ 2026-09-16 探针抓雷：mousehover 全库无定义（4 处引用 0 处赋值）——
    #    _rev=True 时 `if _rev and mousehover` 求值 mousehover → NameError，
    #    玩家揭示角色后打开图鉴必崩。原意是 hover 提亮（注释「可 hover 容器」）
    #    但从未接线 hovered 动作；此处 default False＝恒走 idle 分支，
    #    与现网既有视觉一致（hover 提亮待主人拍板后再接线）。
    default mousehover = False

    # 已出现的角色（按首次出现日排序）
    $ _met = sorted_met_chars()

    # 空态：无角色，只显示一行极轻引导语（不写"暂无"、不写"未解锁"）
    if len(_met) == 0:
        vbox:
            xalign 0.5
            yalign 0.5
            spacing 20
            text "（翻开手帐，慢慢回忆。）" color "#6b6152" size 22

    else:
        # 纵排滚动区（2026-09-16：4 列网格 → 单列列表；行间距 14）
        # ⛔ 2026-09-17：viewport 由 1080×600 收窄至 1004×416——手帐 vbox
        #    已缩为 1044×584（角花修复），旧尺寸横向超 36px、纵向压角花，
        #    人物卡片曾溢出外框。
        viewport:
            xsize 1004
            ysize 416
            scrollbars "vertical"
            mousewheel True

            vbox:
                xalign 0.5
                yalign 0.0
                spacing 14

                for _c in _met:
                    $ _name, _role = char_meta(_c)      # 短名保留（char_meta 契约不变）
                    $ _full = char_full_name(_c)         # 卡片主显示＝全名
                    $ _rev = char_is_revelled(_c)
                    $ _pid = char_portrait_id(_c)
                    $ _op =  char_outline_path(_c)
                    $ _blurb = char_blurb(_c)

                    # ---- 单行条目：左立绘 + 右介绍（行高＝立绘框 168 + padding 24＝192）----
                    frame:
                        xsize 976
                        background "#121009e8"
                        padding (16, 12)
                        xalign 0.5

                        hbox:
                            spacing 24

                            # 左：立绘／剪影框（等比适配，防拉伸变形）
                            # 最大图宽 1328/1400×158＝147.7 → 180 框宽留 32 余量
                            frame:
                                xsize 180
                                ysize 168
                                background "#0a0908"
                                xalign 0.5
                                yalign 0.5

                                if _rev and mousehover:
                                    # 立绘 hover 态：提亮 + 1.05× 缩放
                                    # 外层 Transform 套内层等比适配（不可写 Image(_pid + ".png")，见 helper 注释）
                                    add Transform(char_fit_portrait(_pid, 158)):
                                        xalign 0.5
                                        yalign 0.5
                                        matrixcolor "brightness 1.15"
                                        xzoom 1.05

                                elif _rev:
                                    # 立绘 idle 态
                                    add char_fit_portrait(_pid, 158):
                                        xalign 0.5
                                        yalign 0.5

                                else:
                                    # 剪影态（idle/hover 均不变）
                                    add char_fit_silhouette(_pid, _op, 158):
                                        xalign 0.5
                                        yalign 0.5

                            # 右：全名 + 定位语 + 简介（左对齐，整块垂直居中）
                            vbox:
                                xfill True
                                yalign 0.5
                                spacing 8

                                # 全名（hover 时立绘行提亮为暗金；剪影态不变）
                                text "[_full]":
                                    xalign 0.0
                                    size 28
                                    color ("#e8cf9a" if (_rev and mousehover) else "#cdbfa0")
                                    font serif_font("normal", preferences.text_size_scale)

                                # 定位语（hover 时略提亮）
                                text "[_role]":
                                    xalign 0.0
                                    size 20
                                    color ("#a89a80" if (_rev and mousehover) else "#8a8075")

                                # 图鉴简介（≤32 字；剪影态同样显示——口径同为公开身份）
                                # ⛔ 8.5.3 语法坑：text 语句不认 maxwidth/lineheight keyword；
                                #    换行宽度由父容器决定（此处＝hbox 剩余宽 740，32 字单行容得下；
                                #    2026-09-17 随行 frame 1040→976 由 804 同步更新）。
                                text "[_blurb]":
                                    xalign 0.0
                                    xfill True
                                    size 22
                                    color ("#8a8075" if (_rev and mousehover) else "#6b6152")
