# ============================================================================
# images.rpy —— 图像声明表（ch01 最小集 + 占位兜底）
# ----------------------------------------------------------------------------
# 归属：engineering-lead。命名遵循 design/art-bible/资产规格与命名规范.md §4-§5。
#
# ★ 现状：YYZA/game/images/ 为空（美术生产暂缓）。本表对**缺失资产自动占位**，
#   使 ch01 能先跑通"文本流"；真实资产落盘后**无需改此表**（同名文件自动接管）。
# ★ 命名约定：
#     cg_{char}_{NN}.jpg   CG（1057×1400 / JPEG / 无 alpha）
#     bg_{地点}_{时段}_{天候}.jpg   bg（1920×1080 / JPEG）
#     spr_{char}_{层}_{状态}.png    立绘（1200×1600 / PNG-24 / 带 alpha）
#     ui_{模块}_{元素}_{状态}.png   UI
# ★ 本表只声明 ch01 用到的图；全量 380 张的声明表待 tools/gen_images.py 生成后并入。
# init offset = -4（在 data/ 之后、systems/ 之前）
# ============================================================================
init offset = -4

init python:

    _ASSET_EXTS = (".png", ".jpg", ".jpeg", ".webp")
    # ⛔ 2026-09-19 修：原实现只查顶层 images/<name>.<ext>，而美术实际全部落在
    #   images/cg/ 等子目录 → 12 个真图被漏检、退回 Solid 纯色块（其中 8 个被
    #   `scene` 直接引用：cg_hall / cg_gate / cg_arrival_wide / cg_arima_scene /
    #   cg_ossuary_open / cg_dawn_wide / cg_church_final / cg_church_truth
    #   → 玩家看到的是纯色屏）。真机实证：loadable("images/cg_hall.jpg")=False，
    #   而 loadable("images/cg/cg_hall.jpg")=True（见 tools/_ph_probe.log）。
    #   本表头部「真实资产落盘后无需改此表（同名文件自动接管）」的约定，只有把
    #   子目录纳入搜索才成立。
    _ASSET_DIRS = ("", "cg/", "bg/", "spr/", "ui/")

    # 占位底色（暗色调，贴近 art-bible 画风锚点；仅用于"缺资产"时的可辨识底）
    _PH_COLOR = {
        "cg_hall":          "#241216",
        "cg_ito_room":      "#171a1e",
        "cg_arima_scene":   "#191519",
        "cg_gate":          "#12151a",
        "cg_ossuary_open":  "#101317",
        "cg_arrival_wide":  "#141821",
        "cg_kisarazu_01":   "#1d1a20",
        # 2026-09-19 删 3 条：cg_kisarazu_lecture / cg_letters / cg_arima_room（同批死占位）
    }
    _PH_DEFAULT = "#202027"

    _image_report = {"asset": [], "placeholder": []}

    def declare_image(name, fallback=None):
        """真资产优先（顶层 images/<name> 或 images/{cg,bg,spr,ui}/<name>），否则 Solid 占位。幂等。"""
        for _d in _ASSET_DIRS:
            for ext in _ASSET_EXTS:
                rel = "images/%s%s%s" % (_d, name, ext)
                if renpy.loadable(rel):
                    renpy.image(name, rel)
                    _image_report["asset"].append(name)
                    return name
        renpy.image(name, Solid(fallback or _PH_COLOR.get(name, _PH_DEFAULT)))
        _image_report["placeholder"].append(name)
        return name


## ---- 纯色（黑场 / 空白时间）----
init python:
    declare_image("black", "#000000")
    declare_image("bg_black", "#000000")

## ---- ch01 最小集（来源：script/ch01.rpy 文末《素材缺口清单》）----
init python:
    for _name in (
        # CG
        "cg_kisarazu_01", "cg_arrival_wide", "cg_hall", "cg_ito_room",
        "cg_arima_scene", "cg_gate", "cg_ossuary_open",
        #   ⛔ 2026-09-19 已删 3 个死占位：cg_kisarazu_lecture / cg_letters / cg_arima_room
        #      —— 全项目零引用（无 scene/show、无 [PASSAGE] 头、无 images_*/stage 注册）。
        #      真图落盘时同名仍可经 declare_image 自动接管，需要时可随时加回。
        # bg
        "bg_office", "bg_hall", "bg_ito_room", "bg_arima_room", "bg_room",
        # ch02/ch03（第七章＋第八章）— 美术暂缓，Solid 占位，真实资产落盘后同名自动接管
        "cg_makkato_arrive", "cg_lake_boat", "cg_lake_boat_scene", "cg_hisae_record",
        "cg_makkato_lecture", "cg_makkato_chapel", "cg_dawn_wide",
        "bg_garden", "bg_lake", "bg_hisae_room",
        # ch04（第九章＋第十章）— 同上；礼拜堂底图用真实资产 bg_chapel_day（见 images_bg.rpy）
        "cg_church_final", "cg_church_truth",
    ):
        declare_image(_name)


## ---- 《鸦》DLC（野户村篇）底图占位（2026-10-13 新增）----
##   ⭐ 来历：主人 m13274／m13389 指派做《鸦》改编探索玩法的 DLC；
##     设计文档 docs/02_系统设计/鸦DLC_野户村篇_探索玩法设计方案_20261012.md §七
##     定「先脚本、后出美术」⇒ 美术全部未出，先在此落 Solid 占位。
##   ⭐ 机制：`declare_image()` 先逐目录×扩展试真图，命中就接管（同名即插即用）
##     ⇒ 将来美术把 `images/bg/bg_nohu_*.jpg` 放进去，**本行不用改**。
##   ⛔ 为什么不直接造假图：`tools/check_displayable_refs.py` 维度① 只验
##     `add "…png|jpg"` 的**字面路径**是否存在；屏内用变量名（`add _bg`）或
##     走 declare_image 的名字**天然免检** ⇒ 占位名单是正规做法，不属绕过门禁。
init python:
    for _name in (
        # 地图与道路
        "bg_nohu_village", "bg_nohu_road_end", "bg_nohu_village_in",
        # 第一幕
        "bg_nohu_heron_pond", "bg_nohu_river",
        # 第二幕 · 千本家
        "bg_nohu_senbon", "bg_nohu_backyard", "bg_nohu_storehouse",
        "bg_nohu_attic", "bg_nohu_old_well",
        # 第三幕 · 废屋
        "bg_nohu_ruin", "bg_nohu_ruin_well",
        # 第四幕 · 山腰那座屋子
        "bg_nohu_palace",
    ):
        declare_image(_name)

## ---- 《鸦》DLC 底图：时段／天气差分 ＋ 场景扩展 ＋ 村民剪影（2026-10-14 登记）----
##   ⭐ 来历：主人 m38131「①批 42 件纯落位 都做」⇒ 30 张 bg 已复制进 `images/bg/`
##     （另有 12 张地图图标落 `images/ui/`，图标用字面路径 `add "…png"`，⛔ 不需登记）。
##   ⚠️ 为什么必须在这里登记：本项目的图名走 `declare_image()` 显式登记，**不依赖目录自动图**
##     （自动图的名字是 `bg bg_nohu_x`，而剧本写的是 `scene bg_nohu_x`）⇒ 不登记的名字
##     `scene` 会 image not found。
##   ⛔ 只登记「真图已落位」的名字；未落位的不登记（P2-2 时段色罩 4 张仍未交付）。
init python:
    for _name in (
        # B 组 · 时段／天气差分（10）
        "bg_nohu_backyard_night", "bg_nohu_heron_pond_after_rain",
        "bg_nohu_heron_pond_dusk", "bg_nohu_heron_pond_rain",
        "bg_nohu_palace_dusk", "bg_nohu_river_dusk", "bg_nohu_river_rain",
        "bg_nohu_ruin_dusk", "bg_nohu_senbon_rain", "bg_nohu_village_night",
        # C 组 · 场景扩展（18）
        #   🔄 2026-10-29 bg_nohu_palace_courtyard 换图（主人「按你建议」）：
        #      nohu_ch04.rpy:765 一句同时要求「前方宫殿**威严地矗立**」＋「**回头一望**俯瞰盆地村庄」。
        #      原图把山谷/梯田/溪流放在**正前方中央开口** ⇒ ① 前方没有宫殿主体；② 村庄朝前＝
        #      与「回头一望」方向相反。新版＝正面居中木构神殿（层叠檐线、云隙斜光照立面）
        #      ＋村庄退到**左侧边缘**作侧望远景（手掌大小、像精巧模型）。⛔ 未改台词/挂点。
        #      ⚠️ 已知：两侧附属建筑衔接略含糊（轻度 AI 痕迹，可接受）。
        "bg_nohu_gate_wrongroom", "bg_nohu_himatsuri", "bg_nohu_kamiyashiro_stage",
        "bg_nohu_kasumi", "bg_nohu_kouyou_road", "bg_nohu_mountain_path",
        "bg_nohu_palace_corridor", "bg_nohu_palace_courtyard", "bg_nohu_palace_naiden",
        "bg_nohu_palace_stairs", "bg_nohu_ruin_kitchen", "bg_nohu_ruin_lab",
        "bg_nohu_sakura_riverbank", "bg_nohu_senbon_kitchen", "bg_nohu_senbon_living_ruin",
        "bg_nohu_senbon_room", "bg_nohu_senbon_veranda", "bg_nohu_well_bottom",
        # P2-3 · 村民群像剪影（3）
        "bg_nohu_villagers_gather", "bg_nohu_villagers_lane", "bg_nohu_villagers_paddy",
    ):
        declare_image(_name)

## ---- 《鸦》DLC 千本家 · 雨夜差分 3 张（2026-10-21 · AI 图生图 · 厚涂重制版）----
##   ⭐ 来历：主人 2026-10-21 批准「新增 bg 资产并挂进」。原拟挂 ch02（第六日·日纱宅邸线），
##     但 ch02 正文全程**雪天**（`vfx_snow_on`/`vfx_fog_on`）而素材是**雨夜** ⇒ 经主人二次确认
##     改挂《鸦》DLC 千本家雨天段（`nohu_ch09.rpy`「三天 · 雨中的葬礼」，正文连续降雨）。
##   ⭐ 素材：元宝图生图 2240×1248 → 居中裁 16:9 → LANCZOS 缩 **1920×1080**（JPEG q92）；
##   ⚠️ 二次修订（主人 m01349「确保与游戏本身的其他图片风格一致」）：首版 4 张为 text2img
##     写实渲染风，与千本家既有厚涂概念画（`bg_nohu_senbon`／`bg_nohu_senbon_rain`／
##     `bg_nohu_senbon_veranda`）画风不符 ⇒ 改走 i2i，以 `bg_nohu_senbon_rain.jpg`／
##     `bg_nohu_senbon_veranda.jpg` 为参考图重绘厚涂版（同名覆盖）；石灯笼特写两次重绘仍偏
##     写实 ⇒ 弃用并删档，雨段改 4 处切景（原 5 处）。
##     出处与评审结论登记在 `design/art-bible/AI出图产物登记.csv`。
##   ⚠️ 仍须在此**显式登记**：本项目图名走 declare_image()，⛔ 不依赖目录自动图
##     （自动图名是 `bg bg_nohu_x`，剧本写的是 `scene bg_nohu_x`）。
init python:
    for _name in (
        "bg_nohu_senbon_gate_rain",       # 宅邸门前全景（纸门半开见室内、悬吊灯笼、苔阶前景）
        "bg_nohu_senbon_courtyard_rain",  # 庭院纵深全景（石阶＋石灯笼偏右、纸窗暖光）
        "bg_nohu_senbon_veranda_rain",    # 缘侧全景（廊下木地板＋纸扇＋吊灯）
    ):
        declare_image(_name)

init python:
    # 帘幕点火 CG（2026-10-14 真图已落 `images/cg/cg_nohu_fire.jpg`；
    #   剧本 `nohu_ending_main.rpy` 点火拍子 `scene cg_nohu_fire with dissolve` 需要这个 image 名。
    #   其余 cg_nohu_* 未被剧本引用 ⇒ 不登记，待接线时逐个加。）
    declare_image("cg_nohu_fire")

init python:
    # 辨红绿 CG（2026-10-14 主人重出四指版后接入；真图 `images/cg/cg_nohu_red_green.jpg`）。
    #   剧本 `nohu_ending_main.rpy` 辨红绿拍子 `scene cg_nohu_red_green with dissolve` 需要这个 image 名。
    #   ⭐ 为什么这张必须接线：它＝全作最大谜底画面（红夹克／绿地板／四指血手印，照原作 L8635/L8641）。
    declare_image("cg_nohu_red_green")

init python:
    # 《鸦》DLC 全篇施工 · 批 1（序＋第一章）用到的 CG（2026-10-14 登记）。
    #   ⚠️ 为什么必须登记：见上方 :114 的说明——本项目走 `declare_image()` 显式登记，
    #     ⛔ 不依赖目录自动图（自动图名是 `cg cg_nohu_x`）⇒ 不登记的名字 `scene` 会 image not found。
    #   ⛔ 只登记「本批剧本真正用到」的名字；后续批次写到哪一拍、再补哪一拍的图
    #     （施工图 §九 下游注意事项：每张新用 CG/bg 必须 `declare_image("…")`）。
    for _name in (
        "cg_nohu_crows",           # 序 · 鸦群袭来的暗红放射状云层（原作 L87）
        "cg_nohu_room_jacket",     # 第一章 · 墙上那件同样伤痕累累的鲜红色夹克（原作 L167）
        "cg_nohu_courtyard_view",  # 第一章 · 缘侧俯瞰村落（原作 L327）
        "cg_nohu_semiko_rabbit",   # 第一章 · 蝉子抱着白兔帝加（原作 L341/L349）
        # ⭐ 批 2（第二章）用到：土路上那个脸盆大的坑（原作 L623）。
        #   ⚠️ 原拟的 L907「蝉子心虚」用立绘差分 spr_nohu_semiko_01_pa 代替，
        #     故 cg_nohu_semiko_pale 本批⛔ 不登记（只登记真正用到的名字）。
        "cg_nohu_footprints",
        # ⭐ 2026-10-23 P1 补接线：序章 `nohu_ch00-01.rpy:89` 的
        #   `scene cg_nohu_road_pothole`（CG-61「土路上的坑洞」）。
        #   ⚠️ 该 CG 新增接线时**漏登记** declare_image ⇒ 真机到序章 89 行
        #   `scene` 会 image not found 崩屏（check_image_defined REVIEW 候选坐实）。
        #   资产 `YYZA/game/images/cg/cg_nohu_road_pothole.jpg` 已在位，⛔ 不自造图名。
        "cg_nohu_road_pothole",
    ):
        declare_image(_name)

    # 《鸦》DLC 全篇施工 · 批 3（第三章 · 村侧）用到的 CG（2026-10-14 登记）。
    #   ⚠️ 同样只登记「本批剧本真正用到」的名字。
    for _name in (
        "cg_nohu_ruin_kitchen_cg",  # 第三章 · 废屋地板上的器具与药品（原作 L1067）
        # ⚠️ 2026-10-30 订正：原注写「第三章·回想：雪晨倒在家中的叔叔（L1085）」——**错的**。
        #    该图画面是「水边泥岸上俯卧的躯体」（＝远臣倒在鹭之池畔），原注把它当成了叔叔之死，
        #    后续 ch03/ch14/ch24 三章据此挂错四处（详见 images_cg.rpy 2026-10-29 归位批注释）。
        #    ✅ 现挂点：nohu_ch08:147／nohu_ending_main:322（远臣·鹭之池畔）。
        #    叔叔之死改用 cg_nohu_uncle_death_indoor（2026-10-29 新出）。
        "cg_nohu_yuki_body_at_pond",             # 远臣 · 鹭之池畔的尸体（原作 L2495 起）
    ):
        declare_image(_name)

    # 《鸦》DLC 全篇施工 · 批 2（第五章 · 村侧）用到的 CG（2026-10-14 登记）。
    for _name in (
        "cg_nohu_toi_entry",        # 第五章 · 外人传闻的意象（原作 L1827）
    ):
        declare_image(_name)

    # 《鸦》DLC 全篇施工 · 批 2（第七章 · 薪能祭典与阁楼）用到的 CG（2026-10-14 登记）。
    #   ⚠️ 同样只登记「本批剧本真正用到」的名字。
    #   `cg_nohu_crows` 已在上方批 1 区块登记（序 · 鸦群）⇒ 本章复用，⛔ 不重复登记。
    for _name in (
        "cg_nohu_gate_crest",       # 第七章 · 能舞台屋檐下的四菱标志（原作 L2153）
        "cg_nohu_naiden_cg",        # 第七章 · 本殿中的持统院（原作 L2235）
        "cg_nohu_noh_stage",        # 第七章 · 「翁」取出白色尉面具（原作 L2267）
        "cg_nohu_massacre",         # 第七章 · 村民在神社境内被鸦群追逐（原作 L2303）
        "cg_nohu_attic_doll",       # 第七章 · 阁楼上静坐的「女人」（原作 L2405）
        "cg_nohu_doll_daylight",    # 第七章 · 触到冰冷僵硬的肩膀（原作 L2437）
    ):
        declare_image(_name)

    # 《鸦》DLC 全篇施工 · 批 4（第十四章 · 村侧潜入与乙骨之死）用到的 CG（2026-10-15 登记）。
    #   ⚠️ 三张均已存在于磁盘 `YYZA/game/images/cg/`，本次只是把脚本真正用到的名字登记进来，
    #      ⛔ 不自造图名。
    #      ⚠️ 2026-10-31 订正：原注写「复用 cg_nohu_body 承担乙骨的尸体」——**已不成立**。
    #         该图（现名 `cg_nohu_yuki_body_at_pond`）画面是「池畔俯卧的远臣」，
    #         与乙骨「靠在隔间门上、脖子后仰」不符 ⇒ ch14 已改用专属图
    #         `cg_nohu_ebisu_door_scene`（2026-10-29 新出），⛔ 不再复用本图。
    for _name in (
        "cg_nohu_riverbed",          # 第十四章 · 镜川中州三人垂钓（原作 L4779）
        "cg_nohu_backyard_cg",       # 第十四章 · 月照下的后院与半开的工作室门（原作 L5087）
        "cg_nohu_village_night_cg",  # 第十四章 · 月夜的村庄（原作 L5169）
    ):
        declare_image(_name)

    # 《鸦》DLC 全篇施工 · 批 4 末章（第十五章 · 芹槻和室与野长濑废屋）用到的 CG（2026-10-15 登记）。
    #   ⚠️ 七张均已存在于磁盘 `YYZA/game/images/cg/`，本次只是把脚本真正用到的名字登记进来，
    #      ⛔ 不自造图名。`cg_nohu_ruin_kitchen_cg` 已在上方批 3 区块登记（第三章 · 废屋地板）
    #      ⇒ 本章复用（野长濑厨房的并排两窑），⛔ 不重复登记。
    for _name in (
        "cg_nohu_matsumushi_moon",   # 第十五章 · 月光下坐在冰冷地板上的布面人偶（原作 L5201）
        "cg_nohu_threecolor",        # 第十五章 · 天花红·壁蓝·地绿的炼金术房间（原作 L5457）
        "cg_nohu_ruin_exterior",     # 第十五章 · 随时会倾倒的野长濑废屋外观（原作 L5457）
        "cg_nohu_bloody_handprint",  # 第十五章 · 地板上那道手掌滑过的干涸血痕（原作 L5495）
        "cg_nohu_fourfinger_hand",   # 第十五章 · 缺了无名指的右手血痕（原作 L5497）
        "cg_nohu_jar_well",          # 第十五章 · 窑边的腐臭巨水瓶与檐下加盖的井（原作 L5507）
    ):
        declare_image(_name)

    # 《鸦》DLC 全篇施工 · 批 5 首章（第十六章 · 蓑绪屋后院的无脸人偶与龙树家废屋）用到的 CG
    #   （2026-10-15 登记）。两张均已存在于磁盘 `YYZA/game/images/cg/`，⛔ 不自造图名。
    for _name in (
        "cg_nohu_faceless",   # 第十六章 · 没有脸、只余空白一颗头的人偶（原作 L5843）
        "cg_nohu_mercator",   # 第十六章 · 晚礼服大礼帽的麦卡托立于昏暗废屋中（原作 L6275；"夕阳"零依据，2026-10-25 订正）
    ):
        declare_image(_name)

    # 《鸦》DLC 全篇施工 · 批 5 第二章（第十七章 · 仓库的松虫人偶与「鬼子」）用到的 CG
    #   （2026-10-15 登记）。四张均已存在于磁盘 `YYZA/game/images/cg/`，⛔ 不自造图名。
    #   `cg_nohu_attic_doll`／`cg_nohu_matsumushi_moon` 已在上方区块登记 ⇒ 本章复用，⛔ 不重复登记。
    for _name in (
        "cg_nohu_kiss",             # 第十七章 · 松虫吻上珂允的十秒钟（原作 L6413）※代用：磁盘既有同名图（香月＝珂允）
        # ⚠️ 2026-10-31 订正：原注写「第十七章·仓库遗物人偶（L6455）」——**过时**。
        #    2026-10-21 目检订正：该图画面＝「不稳定烛光下人偶面孔每一秒都在变」（原作 L2947），
        #    已迁至 nohu_ch09:305 上屏；ch17 那一拍改由 cg_nohu_storehouse_door 承担。
        "cg_nohu_doll_candle",      # 第九章 · 烛光下不断变换的人偶面孔（原作 L2947）
        "cg_nohu_storehouse_door",  # 第十七章 · 隔晨仓库门上多出的那道坚固的锁（原作 L6473）※代用：图上无锁
        "cg_nohu_doll_bridal",      # 第十七章 · 成为「鬼子」证据的那具出嫁纪念人偶（原作 L6615）
    ):
        declare_image(_name)

    # 《鸦》DLC 全篇施工 · 批 5 末章（第十九章 · 宫殿里的使唤铃与山巅升起的那一点）用到的 CG
    #   （2026-10-15 登记）。已存在于磁盘 `YYZA/game/images/cg/`，⛔ 不自造图名。
    #   `cg_nohu_naiden_cg`／`cg_nohu_crows` 已在上方区块登记 ⇒ 本章复用，⛔ 不重复登记。
    for _name in (
        "cg_nohu_bell",             # 第十九章 · 持统院伸手拉下墙上那道使唤铃的绳（原作 L7161）
    ):
        declare_image(_name)

    # 《鸦》DLC 全篇施工 · 批 7 首章（第二十四章 · 千本家灭门与井底的松虫）用到的 CG
    #   （2026-10-15 登记）。四张均已存在于磁盘 `YYZA/game/images/cg/`，⛔ 不自造图名。
    #   ⚠️ 2026-10-31 订正：原注写「复用 cg_nohu_body 承担冬日的遗体」——**已不成立**。
    #      冬日是「背靠墙蹲坐、额头流血」的姿态，与池畔俯卧的远臣完全不同 ⇒ ch24 已改用
    #      专属图 `cg_nohu_fuyu_corner_death`（2026-10-30 新出），⛔ 不再复用本图。
    #   ⚠️ 草稿 §六 曾在 L8311 建议 `cg_nohu_massacre` ⇒ ⛔ 本章不用：那张图第七章已
    #   登记为「村民在神社境内被鸦群追逐」（原作 L2303），与千本家室内惨案不符；
    #   惨案现场一律以 `bg_nohu_senbon_living_ruin` ＋ 旁白承担。
    for _name in (
        "cg_nohu_maple_road",       # 第二十四章 · 从山麓斜斜连到初到村庄之处的红叶道路（原作 L8243）
        "cg_nohu_doll_broken",      # 第二十四章 · 阁楼上被斧头劈得不成原形的松虫人偶（原作 L8451）
        "cg_nohu_hidden_door",      # 第二十四章 · 行李底下那枚钥匙孔与浮起的地板（原作 L8467）
        "cg_nohu_well_woman",       # 第二十四章 · 古井底部光中抱着帝加的白衣女子（原作 L8483）
    ):
        declare_image(_name)

    # 《鸦》DLC 全篇施工 · 批 C（未接素材补线 · 2026-10-18）：九张磁盘既有 CG 首次登记。
    #   ⛔ 不自造图名；均已在磁盘 `YYZA/game/images/cg/`。
    for _name in (
        "cg_nohu_attic_cell",     # 第九章 · 仿佛用来幽禁结核病人的小阁楼房间（原作 L2937）
        # ⭐ 批 C 补接（2026-10-20 主人 m02021 裁定「全部 7 张补接」）：
        #   以下 6 张与 `cg_nohu_doll_candle`（已登记于 :231）同为磁盘既有、
        #   但脚本原先以旁白承担的 CG ⇒ 推翻原旁白方案，改回 CG 上屏。
        #   ⛔ 不自造图名；均已在磁盘 `YYZA/game/images/cg/`。
        "cg_nohu_corridor_sun",   # 第十二章 · 宫殿中央沿坡而上的长廊，阳光自绿叶间透入（原作 L4255）
        # ⚠️ 2026-10-31 订正：原注写「第十三章（L4461）」——**过时**。
        #    2026-10-21 目检订正：该图画面＝「人偶与蝉子并置对照」（原作 L2711），
        #    已迁至 nohu_ch08:676 上屏；ch13 那一拍改回 bg_nohu_senbon_room＋旁白。
        "cg_nohu_doll_vs_semiko", # 第八章 · 人偶与蝉子并置对照（原作 L2711）
        # ⚠️ 2026-10-31 订正：原注写「第十三章（L4451）」——**过时**。
        #    2026-10-21 目检订正：该图画面＝「青竹色底布·整只长袖绘满红白梅花」（原作 L2717），
        #    已迁至 nohu_ch08:655 上屏；ch13 那一拍改回 bg_nohu_senbon_room＋旁白。
        "cg_nohu_kimono_sleeve",  # 第八章 · 青竹底布·红白梅花的和服长袖（原作 L2717）
        "cg_nohu_no_path",        # 第十三章 · 道路尽头：长满灌木与树林、连一条小径都没有的山坡（原作 L4751）
        "cg_nohu_model_room",     # 第二十五章 · 大镜宫殿内部宛如模型屋的长廊与空室（原作 L8577）
        "cg_nohu_semiko_pale",    # 第二章／第六章 · 蝉子神色转暗的一拍（原作 L907／L1983）
        "cg_nohu_stairs_top",     # 第四章 · 石阶尽头「类似鸟居却没有横木」的两根支柱（原作 L1567）
        "cg_nohu_kasumi_cg",      # 第十三章 · 千原之丘俯瞰茶田与镜川（原作 L4539）
        "cg_nohu_ruin_clean",     # 第十五章 · 废屋推门所见一尘不染的屋内（原作 L5451）
        "cg_nohu_burial_well",    # 第十七章 · 「鬼子服药之后就会被埋葬」的习俗（原作 L6633）
        "cg_nohu_firefestival",   # 第十八章 · 菅平主导的火祭（原作 L6753）
        "cg_nohu_shaft",          # 第二十四章 · 地板底下的竖穴与绳梯（原作 L8469）
        "cg_nohu_tunnel",         # 第二十四章 · 仅容一人通过的横穴（原作 L8477）
        "cg_nohu_marsh",          # 第二十五章 · 雨停后镜川岸边的泥泞湿地（原作 L8555）
    ):
        declare_image(_name)
