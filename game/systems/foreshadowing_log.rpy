# ============================================================================
# systems/foreshadowing_log.rpy —— 伏笔回收日志（⛔ 2026-11-07 已退役，文件保留备查）
#
# 🔴 退役原因（不是删档，是撤入口）：
#   本屏按「玩家抵达的最高层」门控（bright_at=L4/L5），而「抵达某层」≠「该步玩家已推完」。
#   按真相圣经《约束 #9 详解》②判定刀——「系统做完这一步之后，玩家还需要做那个判断吗」：
#     · fs2（L4「日纱就是绢代」）＝ L4 陈词段香月当场已说 ⇒ 已发生剧情，可算 recap ✅
#     · fs1（L4「密室根本不存在」）＝ L4 内玩家自己会推，但一进 L4 就亮 ⇒ 抢在前面 ⚠️
#     · fs3（L5「他才是主谋」）／fs4（L5「因为主谋即神」）＝ L5 整层就是推主谋，
#       一进门就写出答案 ⇒ 玩家已无需做那个判断 ⇒ ⛔ 代劳
#   新屏 systems/thought_cabinet.rpy 接管：数据源 data/foreshadowing_points.rpy 的
#   FORESHADOWING_POINTS（6 条、第一人称、按周目 reveal_week 门控、只给违和感不给判词）。
#
# 入口现况：底栏「伏笔」（screens.rpy）与工具箱（toolbox_menu.rpy）均已改指新屏，
#   本文件已无任何 Show 入口。⛔ 不要再把本屏挂回入口。
#
# 历史：
#   灵感：Ever17 视点不可靠叙诡
#   列出所有你觉得"不对劲"的地方，三周目后揭示真相
#   2026-11-07：整屏文案收敛（去 R 编号 / 去「作者留的口子」/ 去「升了层」机制语），
#               修 Solid 写死 1280×720 与副标题被 frame 顶边切的布局硬伤。
# ============================================================================
init offset = -3

# 本作真实伏笔（对照圣经 L187"钥匙在第N层隐形，站到N+1层回头看才亮"）。
# bright_at：玩家抵达该层后这条才亮；H27 圣经明令"维持悬置、永不回收"，用 None。
define FORESHADOWING = [
    {"id": "fs1", "text": "保险柜覆灰均匀，像没人动过", "truth": "灰是撒上去的。密室根本不存在——备用钥匙本就在她手里。", "bright_at": "L4"},
    {"id": "fs2", "text": "日纱额发遮住了半边脸", "truth": "额发后是肖像画里的脸。日纱就是绢代，也是安娜斯塔西亚公主。", "bright_at": "L4"},
    {"id": "fs3", "text": "香月随身带的那本奎因文库本", "truth": "签名权归香月。他才是主谋，不只是助手。", "bright_at": "L5"},
    {"id": "fs4", "text": "每起命案，香月的动线都只有他自己说得清", "truth": "没有第二位证人。因为主谋即神。", "bright_at": "L5"},
    {"id": "fs5", "text": "现场出现过一小撮白色粉末", "truth": None, "bright_at": None},
]

screen foreshadowing_log_screen():
    modal True
    zorder 100
    # 2026-11-07 修：原 `Solid("#1a1a1a", xysize=(1280,720))` 是按 1280×720 写死的，
    # 真机 1920×1080 下只铺左上四分之一，右侧/下方露纯黑 ⇒ 去掉尺寸，铺满整屏。
    add Solid("#1a1a1a")

    text "伏笔日志 · 当时只觉得平常":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 350 ysize 1
    text "当时不觉得有什么。后来才明白，那不是偶然。":
        xalign 0.5 yalign 0.10 size 14 color "#888"

    # 玩家已抵达的最高层——直接读工程主 persistent.max_layer_ever（整数，flags.rpy 统一维护）。
    # ⚠️ 不要另造 pb_max_layer：曾两套"最高层"数据源，会和手帐追记/谱系图不一致。
    $ _max_n = getattr(persistent, "max_layer_ever", 0) or 0

    # 伏笔列表（5条；ysize 别拉到出屏底，否则压住下方"关闭"）
    frame:
        xalign 0.5 yalign 0.25 xsize 850 ysize 520 background "#2a2520" padding (25, 25, 25, 25)
        vbox spacing 15:
            for item in FORESHADOWING:
                if item["bright_at"] is None:
                    # H27：圣经明令维持悬置，永不回收
                    $ revealed = False
                    $ suspended = True
                else:
                    $ revealed = int(item["bright_at"][1:]) <= _max_n
                    $ suspended = False
                frame:
                    xfill True background "#3a3530" padding (15, 15, 15, 15)
                    vbox spacing 8:
                        text "· " + item["text"]:
                            size 16 color "#f3e2bc"
                        if revealed:
                            text "—— " + item["truth"]:
                                size 14 color "#b8924a"
                        elif suspended:
                            text "（这撮粉末，之后再没出现过。也许本来就不重要。）":
                                size 13 color "#8b7355" italic True
                        else:
                            text "（这条现在还看不懂……以后也许会明白。）":
                                size 13 color "#888"

    # 🔴 2026-10-11 修：foreshadowing_log_screen 由 Show() 叠加层打开（screens.rpy:744 快捷栏，
    #    非 ShowTransient）——Return() 无调用方接收、点了不关屏，modal True 吞 ESC 卡死。正解 Hide()。
    #    （工具箱 toolbox_menu 那条是 ShowTransient，走 replace_transient 自动清除、不受此影响；
    #     两入口不对称，故须以非 transient 的快捷栏入口为准统一改 Hide。）
    textbutton "关闭":
        action Hide("foreshadowing_log_screen") xalign 0.5 yalign 0.94 text_color "#888" text_size 14
