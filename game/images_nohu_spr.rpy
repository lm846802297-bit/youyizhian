# -*- coding: utf-8 -*-
# ============================================================================
# images_nohu_spr.rpy —— 《鸦》DLC（野户村篇）立绘声明
# ----------------------------------------------------------------------------
# ⭐ 为什么需要本文件（2026-10-14 批 1 接线时新建）：
#   29 张 `spr_nohu_*` 立绘（`images/spr/` 13 张 ＋ `images/spr/expr/` 16 张）
#   ⇒ **2026-10-22 起 57 张（实测现算：`spr/` 26 ＋ `expr/` 31）**：新增少年组 4＋冬日 1＋配角 6
#     ＋松虫终局态/和服版 2＋表情差分 15；补登记后 `show expression spr_fit_alpha("spr_nohu_kikka_01")` 才可用。
#   此前**零 image 声明** ⇒ 剧本 `show expression spr_fit_alpha("spr_nohu_toi_01")`
#   在运行时会 image not found。⛔ lint 查不出来（`show expression` 内是字符串）。
#
# ⚠️ 为什么不直接写进 `images_spr_png.rpy`：那个文件是**生成物**
#   （头注「由 tools/spr_png_import.py 生成，勿手改」）⇒ 手改会被下次生成覆盖。
#   ⛔ 也不走 `images.rpy` 的 `declare_image()`：它只搜
#   ("", "cg/", "bg/", "spr/", "ui/")，**不含 `spr/expr/`** ⇒ 表情差分找不到真图、
#   会退回 Solid 占位（静默变纯色块）。
#
# ⚠️ 为什么 `init offset = 1`：`_SPR_SIZE` 由 `images_spr_png.rpy`（offset 0）
#   以 `_SPR_SIZE = {}` 初始化 ⇒ 本文件必须**晚于**它执行才能补键而不被清空。
#   （Ren'Py 的 init 顺序：先按 offset 升序，同 offset 再按文件名序。）
#
# ⛔ `spr_fit_alpha` 的 `expression` 关键字不可省（见 images_spr_png.rpy 头注）：
#   正确写法 `show expression spr_fit_alpha("spr_nohu_toi_01") as spr_toi at sprite_center`
# ============================================================================
init offset = 1

init python:

    # (image 名, 所在子目录, 原始尺寸)   —— ⚠️ 子目录必须与磁盘实际位置一致：
    #   `spr` → images/spr/<名>.png ｜ `expr` → images/spr/expr/<名>.png
    #   （`spr_nohu_semiko_01_ne` 虽名为「主图」，实际落在 expr/ —— 2026-10-14 主人指派
    #    去水印后放进的目录就是 expr/，实测 29 张里 spr 13 ＋ expr 16。）
    _NOHU_SPR = [
        # ---- images/spr/ （主图 13 张）----
        ("spr_nohu_toi_01",              "spr", (1047, 1400)),   # 千本头仪
        ("spr_nohu_semiko_01",           "spr", (1047, 1400)),   # 千本蝉子 · 常服
        ("spr_nohu_matsumushi_doll",     "spr", (1047, 1400)),   # 松虫 · 人偶态（青竹色坐姿）
        ("spr_nohu_matsumushi_live",     "spr", (1047, 1400)),   # 松虫 · 生者态（白衣站姿）
        ("spr_nohu_semiko_02",           "spr", (1047, 1400)),   # 千本蝉子 · 暖色和服差分（原误名为 matsumushi_live_sit，2026-10-18 主人裁定 A：实际为蝉子另一件服装的调色版）
        # ✅ 终局态（C）`spr_nohu_matsumushi_final`（白和服 · 抱白兔帝加）2026-10-22 出图落位
        #    （i2i 锚定 live，内容框对齐 1311/底边 1363；需求见主包 §1.3.6）
        ("spr_nohu_matsumushi_final",    "spr", (1047, 1400)),   # 松虫 · 终局态（抱白兔帝加）
        # ✅ 生者态·和服版（D）2026-10-22 出图落位（主包 §1.3.7，青竹色＋红白梅花、活人）
        ("spr_nohu_matsumushi_live_kimono", "spr", (1047, 1400)),
        ("spr_nohu_jitokuin_01",         "spr", (1047, 1400)),   # 持统院
        ("spr_nohu_naganase_01",         "spr", (1047, 1400)),   # 野长濑
        ("spr_nohu_naganase_01_bust",    "spr", (1047, 1400)),   # 野长濑 · 半身
        ("spr_nohu_naganase_01_hidden",  "spr", (1047, 1400)),   # 野长濑 · 隐藏态
        # ✅ #1 头发顶部 alpha 缺口已修复（2026-11-10，cv2.inpaint 从周围头发渐变填充，
        #    非缺口区逐像素保真；详见 `docs/06_美术需求/鸦DLC_外发口径订正与返修记录_20261018.md` 条目二）。
        # 📌 #1／#3 md5 相同＝照表冗余（原表 §1.1.5 #8：常态本就是红夹克，#3 可不单独出图）。
        #    #2（_ne 平静）已 2026-11-10 从同图副本区别化为独立表情态（文件在 spr/expr/）。
        ("spr_nohu_kozuki_01",           "spr", (1004, 1400)),   # 香月实朝 · 本 DLC 主角外形（✅ 头发缺口已修 2026-11-10）
        ("spr_nohu_kozuki_01_ne",        "spr", (1004, 1400)),   # 香月 · 平静/中性（2026-11-10 程序化局部形变，文件在 spr/expr/；仅眉眼微松弛，与 #1 几乎相同，用于对话切换）
        ("spr_nohu_kozuki_red_coat",     "spr", (1004, 1400)),   # 香月 · 红夹克（＝#1 同图，照表冗余）
        ("spr_nohu_kozuki_red_coat_torn", "spr", (1004, 1400)),  # 香月 · 红夹克（破损）
        # ---- 2026-10-22 新增 11 张（少年组 4 ＋ 冬日 1 ＋ 配角 6）----
        # 少年组 4 位为外发主包 §1.8（CH-07~CH-10）；冬日为 CH-11；
        # 配角 6 位为 2026-10-22 主人裁定「没有立绘的角色先出立绘」后补出（外形要点见
        # docs/06_美术需求/… 外发包 §1.8 口径之外的自拟规格，待主人审）。
        ("spr_nohu_asahagi_01",          "spr", (1047, 1400)),  # 朝萩 · 少年（手拿竹钓竿）
        ("spr_nohu_kikka_01",            "spr", (1047, 1400)),  # 橘花 · 少年（袖口旧污渍）
        ("spr_nohu_akuta_01",            "spr", (1047, 1400)),  # 阿啄 · 少年（背空鱼篓）
        ("spr_nohu_tatsuto_01",          "spr", (1047, 1400)),  # 辰人 · 少年（体格最壮）
        ("spr_nohu_fuyuko_01",           "spr", (1047, 1400)),  # 冬日 · 头仪之妻（牙齿染黑）
        ("spr_nohu_takuro_01",           "spr", (1047, 1400)),  # 笃郎 · 高大怒容（CG-69/70）
        ("spr_nohu_minookiya_01",        "spr", (1047, 1400)),  # 蓑绪屋 · 矮小驼背友善（CG-74/75）
        ("spr_nohu_ebisu_01",            "spr", (1047, 1400)),  # 乙骨 · 低头制偶者（CG-68）
        ("spr_nohu_haha_01",             "spr", (1047, 1400)),  # 母亲（CG-82）
        ("spr_nohu_kayoko_01",           "spr", (1047, 1400)),  # 茅子 · 书店闪回（CG-90）
        ("spr_nohu_seirei_01",           "spr", (1047, 1400)),  # 襾铃 · 少年版（CG-87）
        # ---- 2026-10-23 批 CN2：远臣立绘（近 200 次提及、18 章覆盖，核心死者；脸为美术原创——
        #   原作仅「体格高大、臂力强、青年、穿武士礼服」，面部与年龄零描写）
        ("spr_nohu_endo_01",             "spr", (1047, 1400)),  # 远臣 · 常态（血迹自 CG-69 锚定 i2i）
        ("spr_nohu_endo_01_an",          "expr", (1047, 1400)), # 远臣 · 怒容（闯门质问）
        ("spr_nohu_endo_cl_samurai",     "spr", (1047, 1400)),  # 远臣 · 薪能祭典白色武士服＋黑乌帽（服装差分·卡①）
        # ---- 2026-10-31 补登记：11 张「有文件、无声明」的孤儿立绘 ----
        # 🔴 现象：这些图 2026-10-29 就已落盘（1047×1400 RGBA，规格一致），
        #    但它们既不在 `_NOHU_SPR` 表里、剧本也零 `show` ⇒ 玩家永远看不到。
        #    `check_asset_orphans` 报「盘上有图、无任何声明/引用认领」共 11 条，本批全部归位。
        # ⚠️ 角色都在剧本里有台词（seraki 113 句／sakura 38／yui 37／ge 27／tadara 22／
        #    kuyuki 21／torizo 7／servant 3）⇒ 本就该有立绘，只是当初漏了这一步。
        ("spr_nohu_seraki_01",           "spr", (1047, 1400)),  # 芹槻 · 常态
        ("spr_nohu_seraki_02",           "spr", (1047, 1400)),  # 芹槻 · 差分二
        ("spr_nohu_seraki_03",           "spr", (1047, 1400)),  # 芹槻 · 差分三
        ("spr_nohu_sakura_01",           "spr", (1047, 1400)),  # 樱花 · 兄长（原作称「哥哥」，男性）
        ("spr_nohu_kuyuki_01",           "spr", (1047, 1400)),  # 筐雪
        ("spr_nohu_tadara_01",           "spr", (1047, 1400)),  # 多多良
        ("spr_nohu_torizo_01",           "spr", (1047, 1400)),  # 鸟藏
        ("spr_nohu_yui_01",              "spr", (1047, 1400)),  # 佑尉
        ("spr_nohu_ge_01",               "spr", (1047, 1400)),  # 葛
        ("spr_nohu_servant_01",          "spr", (1047, 1400)),  # 女佣
        ("spr_nohu_naganase_01_bw",      "spr", (1047, 1400)),  # 野长濑 · 黑白闪回态
        # ---- images/spr/expr/ （表情差分 16 张）----
        ("spr_nohu_semiko_01_ne",        "expr", (1047, 1400)),  # 蝉子 · 抱兔默认（2026-10-14 主人指派新件，落在 expr/）
        ("spr_nohu_semiko_01_co",        "expr", (1047, 1400)),
        ("spr_nohu_semiko_01_fe",        "expr", (1047, 1400)),  # 惊恐（抱兔）
        ("spr_nohu_semiko_01_pa",        "expr", (1047, 1400)),
        ("spr_nohu_semiko_01_sm",        "expr", (1047, 1400)),
        ("spr_nohu_matsumushi_live_co",  "expr", (1047, 1400)),
        ("spr_nohu_matsumushi_live_fe",  "expr", (1047, 1400)),
        ("spr_nohu_matsumushi_live_sm",  "expr", (1047, 1400)),
        ("spr_nohu_toi_01_co",           "expr", (1047, 1400)),
        ("spr_nohu_toi_01_si",           "expr", (1047, 1400)),
        ("spr_nohu_toi_01_ti",           "expr", (1047, 1400)),
        # 香月表情差分 5 件：均为合格表情差分（服装漂移 0.4-0.7%、真空洞仅下摆边缘 ≤11 块，
        #   已逐件实测排除「整图重绘待局部化」的先前误判）。
        # _an 2026-11-10 升级为程序化局部位移 v2.1（眉下压+内端皱+眼睑下沉；纯几何无明暗，
        #   持烟/服装/脸型零漂移；v1 坐标错位到头发、v2 明暗版有矩形暗块，均已弃用）。
        ("spr_nohu_kozuki_01_an",        "expr", (1004, 1400)),  # 香月 · 愤怒/压抑（2026-11-10 局部位移 v2.1：眉下压5px+内端皱3px+眼睑下沉3px）
        ("spr_nohu_kozuki_01_co",        "expr", (1004, 1400)),  # 困惑（合格差分：服装漂移0.4%、真空洞仅下摆边缘≤11块）
        ("spr_nohu_kozuki_01_fe",        "expr", (1004, 1400)),  # 恐惧（合格差分：服装漂移0.7%、真空洞仅下摆边缘≤9块）
        ("spr_nohu_kozuki_01_su",        "expr", (1004, 1400)),  # 惊讶（合格差分：服装漂移0.5%、真空洞仅下摆边缘≤10块）
        ("spr_nohu_kozuki_01_ti",        "expr", (1004, 1400)),  # 疲惫（合格差分：服装漂移0.5%、真空洞仅下摆边缘≤10块）
        # ---- 2026-10-22 新增：新出立绘的表情/服装差分（逐张串行生成，i2i 锚定本体）----
        # 对齐口径：yyza_diff_fit.py —— 与基准本体同内容高、同底边 y、同画布尺寸 ⇒ 可直接热换。
        ("spr_nohu_kikka_01_an",         "expr", (1047, 1400)),  # 橘花 · 怒喊
        ("spr_nohu_kikka_01_ti",         "expr", (1047, 1400)),  # 橘花 · 疲惫沮丧
        ("spr_nohu_kikka_01_sm",         "expr", (1047, 1400)),  # 橘花 · 淡笑
        ("spr_nohu_asahagi_01_an",       "expr", (1047, 1400)),  # 朝萩 · 压抑怒意
        ("spr_nohu_asahagi_01_ti",       "expr", (1047, 1400)),  # 朝萩 · 疲惫悲戚
        ("spr_nohu_asahagi_01_sm",       "expr", (1047, 1400)),  # 朝萩 · 克制淡笑
        ("spr_nohu_asahagi_01_su",       "expr", (1047, 1400)),  # 朝萩 · 惊讶（2026-10-23 批 CN · 主人点名补惊讶档）
        ("spr_nohu_kikka_01_su",         "expr", (1047, 1400)),  # 橘花 · 惊讶（2026-10-23 批 CN）
        ("spr_nohu_akuta_01_an",         "expr", (1047, 1400)),  # 阿啄 · 赌气
        ("spr_nohu_akuta_01_ti",         "expr", (1047, 1400)),  # 阿啄 · 难过低头
        ("spr_nohu_akuta_01_su",         "expr", (1047, 1400)),  # 阿啄 · 惊讶
        ("spr_nohu_tatsuto_01_an",       "expr", (1047, 1400)),  # 辰人 · 暴怒挥拳
        ("spr_nohu_tatsuto_01_su",       "expr", (1047, 1400)),  # 辰人 · 错愕
        ("spr_nohu_fuyuko_01_sm",        "expr", (1047, 1400)),  # 冬日 · 黑齿微笑（お歯黒）
        ("spr_nohu_fuyuko_01_ti",        "expr", (1047, 1400)),  # 冬日 · 葬礼后憔悴
        ("spr_nohu_takuro_01_co",        "expr", (1047, 1400)),  # 笃郎 · 平静藏杀机（CG-70 卡面）
        ("spr_nohu_minookiya_01_ti",     "expr", (1047, 1400)),  # 蓑绪屋 · 寂寞摇头（CG-75 卡面）
    ]

    _nohu_spr_ok, _nohu_spr_missing = [], []
    for _n, _d, _sz in _NOHU_SPR:
        _SPR_SIZE[_n] = _sz
        _rel = "images/spr/%s.png" % _n if _d == "spr" else "images/spr/expr/%s.png" % _n
        if renpy.loadable(_rel):
            renpy.image(_n, _rel)
            _nohu_spr_ok.append(_n)
        else:
            # 缺图 ⇒ Solid 占位（可辨识、⛔ 不崩；真图同名落盘后自动接管）
            declare_image(_n)
            _nohu_spr_missing.append(_n)
