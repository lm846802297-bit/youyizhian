# -*- coding: utf-8 -*-
# data/investigation_sites.rpy —— P1-1 案发现场勘验屏 · 现场与热点数据表（2026-09-20）
#   每个现场：全屏 CG + 若干热点（相对坐标 0-1）+ 点击投放的线索
#   热点坐标为相对值（x=0.5, y=0.5 = 画面中心），后续根据真机截图微调
#   required：必须收集的线索 ID 列表，收集齐后勘验屏自动关闭
#   关联：design/P1-1_案发现场勘验屏_设计方案_20260920.md
#
#   ⛔ 数据契约（2026-10-06 核实，勿改硬索引为 .get 兜底）：
#     · H 类型热点【必带】clue_id / title / text——screens.rpy:2841 与 flags.rpy:1186/640
#       按硬索引读取（fail-fast：缺字段开发期立即崩屏暴露，lint 查不出数据完整性）。
#       改 .get 兜底会静默掩盖数据错误，禁止。
#     · ambient 类型：id/x/y 必带；narration / clue_id / locked / unlock_text /
#       revisit_narration / revisit_gate / revisit_only / closeup 均可选（代码走 .get）。

init offset = -1

define INVESTIGATION_SITES = {
    # ---- 现场1：地狱之门（search_gate 再搜段） ----
    #   MVP 接线点：d1_arrival.rpy label search_gate
    #   投放线索：H16 断头台 / H18 门上小孔 / H19 无暗道
    "hellgate": {
        "cg": "cg_gate",  # search_gate 段用 cg_gate（非 cg_arima_hellgate）
        "ambient_anomaly": "（电扇在转。屋里没有别人。）",
        "hotspots": [
            {"id": "hs_h16", "x": 0.862, "y": 0.5, "clue_id": "H16", "type": "H",
             "title": "断头台", "text": "铡刀锋利，却没有任何使用过的痕迹。",
             "accepts_evidence": [
                 {"evidence_id": "H16",
                  "result_text": "（再次凝视断头台——铡刀的角度，似乎和第一次看到时不太一样。是光线的问题吗。）",
                  "result_clue": "U_GUILLOTINE_ANGLE",
                  "result_clue_title": "铡刀角度异常",
                  "result_clue_text": "断头台的铡刀角度与初次勘验时不同——有人在你之后动过断头台。",
                  "result_clue_category": "U",
                  "unlock_hotspots": []},
             ]},
            {"id": "hs_h18", "x": 0.575, "y": 0.375, "clue_id": "H18", "type": "H",
             "title": "门上的小孔", "text": "门扉上部有一个赤豆大小的孔，贯穿门板。",
             "revisit_narration": "（门扉上的孔，大多集中在上部——上次只数了那一个，这次看，不止一个。）",
             "revisit_gate": "H18",
             "accepts_evidence": [
                 {"evidence_id": "H18",
                  "result_text": "（再次透过小孔窥视——这次似乎看到了什么东西在门后移动了一下。是错觉吗。）",
                  "result_clue": None, "unlock_hotspots": []},
             ]},
            {"id": "hs_h19", "x": 0.220, "y": 0.260, "clue_id": "H19", "type": "H",
             "title": "无暗道", "text": "地狱之门无窗，七八米高处有箭眼（人无法通过）；警方确认无暗道。"},
            # P2-1 环境叙事物件：纯氛围，点击播放旁白，不投放线索，不影响判定
            # 🔁 2026-10-29 文案改写（partial 分诊 A 类·状态不符）：原句「油已经烧尽了」与画面相反
            #   —— `cg_gate.jpg` 门楣上方那盏灯**点着火光**（视觉核验 2026-10-29）。
            #   ⛔ 不改画面（灯是构图的一部分，且"有火光"不违任何设定）；只把文案改成贴合可见状态。
            #   ⛔ `id` 不变（`ambient_seen` 幂等集以 id 为键）。
            {"id": "amb_lamp", "x": 0.578, "y": 0.205, "type": "ambient",
             "narration": "（门口那盏旧油灯还亮着。火苗压得很低，灯身熏出一层厚厚的黑。）"},
            {"id": "amb_hyp_deathtime", "x": 0.505, "y": 0.83, "type": "ambient",
             "narration": "（睨着室内俯卧的无头躯体，你忽然想——法医给的死亡时间，是真的吗。也许，被人动过手脚。）"},
            # ========== 纸嫁衣借鉴 B-★1「道具作钥匙」（2026-10-03） ==========
            # 语义：unlock_only=True 的 hotspot 在被正确物证开启前**不渲染按钮**，
            #   开启后只播 unlock_text，⛔ 不投放任何线索（道具是"钥匙"不是"信息载体"）。
            #   ⛔ 零分母：不显示任何"需要钥匙/缺少道具"提示，找不到就静默。
            #   设计来源：纸嫁衣3第三章「除冰铲揭门框贴纸→贴符→填空→驱鬼→通行」
            #   （docs/02_系统设计/纸嫁衣玩法研究报告_20261003.md §1.5）
            {"id": "amb_gate_peephole", "x": 0.600, "y": 0.735, "type": "ambient",
             "narration": "（门扉上那个赤豆大小的孔，黑洞洞的，看不见另一侧。）",
             "locked": True,                  # 🆕 默认隐藏按钮，需正确物证开启
             "locked_narration": None,         # ⛔ 故意为 None：不给"锁着"的提示
             "unlock_text": "（凑近门缝——一线极窄的光从底下漏进来。门的那一侧，不是空的。）"},
            # 开启小孔视角的钥匙点：H18（门上的小孔）本身就是"钥匙"
            # 🔧 2026-10-29 门内信标三点重排（主人 m04019 授权）：
            #   原三点 (0.505,0.455)／(0.545,0.575)／(0.505,0.695) 捆在同一条竖线上、两两只隔 10px，
            #   而且**没有一个落在实物上**——`cg_gate` 中央真正的穿孔（发白光的椭圆孔，全画面唯一
            #   贯穿门板的孔）实测在 **(0.575,0.375)**，而 H18 的 120px 框原本压在左侧守门人的脸/手臂。
            #   现布局（三点各归其位，两两 ≥120px 判据全过，本现场最小间距 38.8px）：
            #     · hs_h18            (0.575,0.375) = 门上那个穿孔本身
            #     · amb_gate_lock     (0.578,0.588) = 门板中缝、把手/锁具高度
            #       （实测门底在 y≈0.653；门高按 H19「七八米」折算 ⇒ 0.588 约合离地 1m）
            #     · amb_gate_peephole (0.600,0.735) = 门槛下的光带（"门缝下透出一线光"的落点）
            #   ✅ **2026-10-29 已消解「画面上无锁具」的残余**（主人 m04020 选 B1：新出独立特写）：
            #   本热点加 `closeup` ⇒ 点击先弹 `cg_gate_lock_closeup`（1920×1080 专属门锁特写：
            #   铁质门闩＋青铜锁面板＋古式长条锁孔，嵌在风化石门上），then 才播 narration。
            #   ⇒ 底图 `cg_gate` 仍不画锁（⛔ 不重绘，按 B1 口径），但玩家点得到「锁本身」的画面；
            #     热点落点仍为「物理上该在的位置」，这一点作为**设计口径保留**（不是缺陷）。
            #   「门锁」在本作是硬骨架（H23 把手新指纹 / 两条 `accepts_evidence` 后果文本 /
            #   L4「备用钥匙说」的门确实锁了），⛔ 不改「门锁存在」这件事。
            #   连带订正两处「距离/落点」断言（原本都建立在"孔紧贴锁"的假设上）：
            #     · H18 后果文本「两者相距不到一掌」→「两者在同一条竖线上」——
            #       几何上不可能成立：120px 命中区不相交 ⇔ 间距 ≥120px（≥一掌）；7m 门实测约 4m。
            #     · peephole unlock_text「凑近小孔——门缝下透出…」→「凑近门缝——…从底下漏进来」。
            #   三处 id 一律不变（ambient_seen 幂等集以 id 为键，改名会让已看过的玩家重播）。
            {"id": "amb_gate_lock", "x": 0.578, "y": 0.588, "type": "ambient",
             # 放大特写 lightbox（2026-10-29 · 主人 m04020 选 B1）：专属门锁特写，
             #   取代原先「底图没有锁具、只能靠旁白补」的残余。caption 只写现象，⛔ 不下结论。
             "closeup": {"image": "cg_gate_lock_closeup",
                         "caption": "（门后横着一根铁闩，锁面板上的铜绿厚得像一层皮。锁孔是古式的长条口，边缘被磨得发亮。）"},
             "narration": "（地狱之门的门锁，古老而沉重。）",
             "accepts_evidence": [
                 {
                     "evidence_id": "H18",
                     "result_text": "（把小孔与下方的门锁比对——两者在同一条竖线上。门外的人要开门，必须先侧身俯身，透过它看进屋里。）",
                     "result_clue": None,
                     "unlock_hotspots": ["amb_gate_peephole"],   # 🆕 B-★1：开路，不给线索
                 },
                 {
                     "evidence_id": "H20",
                     "result_text": "（钥匙插进锁孔，转动了一下——但门没有开。这把钥匙不是开这扇门的。）",
                     "result_clue": None,
                     "unlock_hotspots": [],
                 },
                 {
                     "evidence_id": "H19",
                     "result_text": "（再次确认门锁——除了这扇门，石室没有第二个出入口。门一旦从内部锁死，便是一间完整的密室。）",
                     "result_clue": None,
                     "unlock_hotspots": [],
                 },
             ]},
        ],
        "required": ["H16", "H18", "H19"],
    },
    # ---- 现场2：伊都房间（search_ito 段） ----
    #   接线点：d2_encounter.rpy label search_ito
    #   投放线索：H29 未拆的信（search_ito 段实际投放）
    "ito_room": {
        "cg": "bg_ito_room",
        "ambient_anomaly": "（挂历掉了下来。没有人碰过它。）",
        "hotspots": [
            {"id": "hs_h29", "x": 0.48, "y": 0.82, "clue_id": "H29", "type": "H",
             "title": "未拆的信", "text": "抽屉里有一只寄给河原町祗圆的信封，未拆。"},
            {"id": "amb_desk", "x": 0.410, "y": 0.735, "type": "ambient",
             "narration": "（书桌最下面一格抽屉，没有锁。信封上似乎沾着一点白色粉末。）",
             "clue_id": "U02",
             "accepts_evidence": [
                 {
                     "evidence_id": "H29",
                     "result_text": "（把未拆的信放回抽屉最下面一格——抽屉底部似乎有一层薄薄的白色粉末，和信封上的一模一样。）",
                     "result_clue": None,
                     "unlock_hotspots": [],
                 },
                 {
                     "evidence_id": "H04",
                     "result_text": "（把橘核放回书桌抽屉——数了数，少了一颗。有人在你之后动过这个抽屉。）",
                     "result_clue": None,
                     "unlock_hotspots": [],
                 },
             ]},
            # 🔁 2026-10-29 文案改写（partial 分诊 A 类·状态不符）：原句「摆得一丝不乱」与画面相反
            #   —— `bg_room_ito_study.jpg` 右侧**书堆明显倾斜凌乱**（视觉核验 2026-10-29）。
            #   改为「同一套款式」＋「书堆歪着」，既保住「这家人讲究」的叙述意图，又不与画面打架。
            {"id": "amb_furniture", "x": 0.80, "y": 0.35, "type": "ambient",
             "narration": "（家具都是同一套款式，木料也一样。只有那几摞书歪着，"
             "像是被人翻到一半就搁下了。）"},
            {"id": "amb_hyp_samehand", "x": 0.3, "y": 0.48, "type": "ambient",
             "narration": "（两封信，几乎同时送到。若是出自同一人之手——那『委托』与『恐吓』，就是同一只手写下的。）"},
        ],
        "required": ["H29"],
    },
    # ---- 现场3：日纱自室（d6_kagamigi.rpy 日纱之死现场） ----
    #   MVP 接线点：d6_kagamigi.rpy 日纱之死现场段（H12/H30/H48/H49）
    #   CG: cg_hiasa_death（A5 案发现场 CG，已外发；images_cg.rpy:145 定义，d6_kagamigi.rpy:93 已使用）
    #   热点坐标基于 cg_hiasa_death.jpg 实际画面标定（2026-09-20）
    "hisae_room": {
        "cg": "cg_hiasa_death",
        "ambient_anomaly": "（矮桌的抽屉开着一道缝。你记得它是关着的。）",
        "hotspots": [
            {"id": "hs_h12", "x": 0.52, "y": 0.62, "clue_id": "H12", "type": "H",
             "title": "唱片上的头", "text": "「日纱」的头被摆在矮桌的 LP 唱片上；唱片 A 面《死神与少女》、B 面德沃夏克《美国》。死亡时间约为凌晨两点。"},
            {"id": "hs_h30", "x": 0.60, "y": 0.35, "clue_id": "H30", "type": "H",
             "title": "垂着额发的用人", "text": "额发遮住眉眼；步履与年龄不相称。（七章·日纱之死现场）"},
            {"id": "hs_h48", "x": 0.42, "y": 0.65, "clue_id": "H48", "type": "H",
             # 保留原专属素材，但本案不展示破损版特写：不能再播放不是由物理破损造成。
             "title": "遗失的唱片", "text": "LP 唱片《死神与少女》——本以为已经遗失，与尸体同时被找到；它已不能再播放。"},
            {"id": "hs_h49", "x": 0.28, "y": 0.78, "clue_id": "H49", "type": "H",
             "title": "凌晨两点", "text": "死亡时间＝凌晨两点左右；头被郑重摆在矮桌上（作品），身体被随意丢弃（垃圾）。"},
            # P2-1 环境叙事物件
            # 🔴 2026-10-29 主人 m03884 授权（原 0.550,0.735）：
            #   目视复核发现 120 框落在**矮桌桌沿下方阴影**里，而文案说的是「矮桌上的唱片」；
            #   且与 hs_h12(0.520,0.620) 只隔 4px = 全库最紧（线索点贴旁白点）。
            #   新位置落在唱片右缘＋桌面右端，且与 hs_h12 在 x 轴分开 221px（余量 101px）。
            {"id": "amb_lowtable", "x": 0.635, "y": 0.645, "type": "ambient",
             "narration": "（矮桌上的唱片，已经不能再播放了。听说日纱生前曾在这里为双胞胎的事痛哭过。）",
             "revisit_narration": "（唱片还搁在矮桌上，不能再播放了。……它昨晚还挂在我房间的唱机上——是谁把它带到这里、放在她头下的？）",
             "revisit_gate": "H48",
             "clue_id": "U01",
             "accepts_evidence": [
                 {
                     "evidence_id": "H48",
                     "result_text": "（这张唱片昨晚还在我房里，现在却垫在日纱的头颅下。我看着它，一点也不想再把它放上唱机。）",
                     "result_clue": None,
                     "unlock_hotspots": [],
                 },
                 {
                     "evidence_id": "H12",
                     "result_text": "（把「唱片上的头」和矮桌对照——头被摆在A面《死神与少女》的正上方，这个位置不是随意的。凶手在布置一个「作品」。）",
                     "result_clue": None,
                     "unlock_hotspots": [],
                 },
                 {
                     "evidence_id": "H49",
                     "result_text": "（日纱约在凌晨两点遇害。但发现唱片摆在这里，并不能告诉我它在那一刻是否播放过。）",
                     "result_clue": None,
                     "unlock_hotspots": [],
                 },
             ]},
            # 用人角落（H30同场景使用点；原设在d1伊都房间跨天不可达，2026-09-20修正）
            # 🔁 2026-10-29 文案改写（partial 分诊 A 类·画面无此物）：
            #   画面 `(0.85,0.40)` 实为**拉门门板＋圆形内凹门把手**，无衣架、无挂着的围裙。
            #   原作 L6402 只写「围裙上也溅到了一点血迹」，**从未说围裙挂在衣架上**
            #   （「衣架」是本项目加的道具）⇒ 改文案**不损失保真度**：「围裙＋血迹」保留，只去「衣架」。
            #   ⛔ `accepts_evidence`（H30/H12 使用点）结构不动——那是玩法挂点。
            {"id": "amb_servant_corner", "x": 0.85, "y": 0.40, "type": "ambient",
             "narration": "（拉门边搭着那件用人的围裙——是她自己随手放的，还是谁搁下的。）",
             "revisit_narration": "（那件围裙还搭在拉门边，裙摆溅着一星血迹。是她的血，还是别的什么人的？）",
             "revisit_gate": "H30",
             "accepts_evidence": [
                 {"evidence_id": "H30",
                  "result_text": "（我想起那个垂着额发、步履与年龄不相称的用人。案发前后，她有没有经过这道门？）",
                  "result_clue": None, "unlock_hotspots": []},
                 {"evidence_id": "H12",
                  "result_text": "（拉门边的围裙溅着一点血。再看矮桌，那张唱片仍端端正正地垫在头颅下。）",
                  "result_clue": None, "unlock_hotspots": []},
             ]},
            {"id": "amb_hyp_record", "x": 0.505, "y": 0.4, "type": "ambient",
             "narration": "（那张唱片——所有人说它『遗失』了。可是现在，它就摆在这里。遗失，真的是遗失吗。）"},
        ],
        "required": ["H12", "H30", "H48", "H49"],
    },
    # ---- 现场4：有马房间（search_arima 段；原文本/对白段升级为勘验屏）----
    #   接线点：d2_encounter.rpy label search_arima ｜ 产出：—（free_mode 环境回访）
    #   坐标按 bg_room_arima 实图标定（2026-09-20）：
    #     · 红墙满挂装裱的「马」画＝赛马照片扩印框画（原作 L1461；⛔ 非摹本/画架）
    #     · 右侧唱机组合柜（唱盘 + 黑胶摞 + 音箱）
    #   🔴 2026-10-11 主人 m03196：原 hs_h04「橘核」热点系**错房**（橘核在有马尸体旁＝
    #      地狱之门密室）⇒ 已撤，本屏改 free_mode；特写 CG cg_arima_seed_closeup 暂为孤儿素材。🔴 2026-10-12 核订（A-3 遗留收口）：该孤儿 ⛔ 不改挂本屏——在用的 cg_ev_orange_pips（石板地＋挂灯，与 cg_gate 石室场景一致）已在 d1b_ch3 d1s03_gate 初勘投放并进 CG 图鉴；孤儿稿是木地板＋雨窗房（场景不符）⇒ 挂了会图文不符，处置＝登记留档、⛔ 不删图。
    "arima_room": {
        "cg": "bg_arima_room",
        "free_mode": True,
        "hotspots": [
            # 唱机：原剧情「翻面念出《美国》」转为玩家主动调查（右侧组合柜唱盘）
            {"id": "amb_phonograph", "x": 0.71, "y": 0.60, "type": "ambient",
             "narration": "（唱机上搁着一张唱片。把它翻过来——背面写着：《美国》。）"},
            # 照片墙：红墙上满是装裱的马照片框画（左墙；原作 L1461「很多照片被扩印、制成了框画」）
            {"id": "amb_horsewall", "x": 0.12, "y": 0.30, "type": "ambient",
             "narration": "（一整面墙的马，几十幅装裱好的照片——有牧场上的无鞍马，也有赛场上的赛马。）"},
            {"id": "amb_hyp_call", "x": 0.7, "y": 0.45, "type": "ambient",
             "narration": "（相框里的马，一匹也叫不出名字。那通打往城崎的电话呢？单凭一把声音，就能认出是谁吗？）"},
        ],
    },
    # ---- 现场5：入殓所·置棺室（search_ossuary 开棺剧情【之后】的自由调查）----
    #   接线点：d4_sizuma.rpy label search_ossuary，开棺揭示 H10 之后 call 本屏
    #   free_mode：H10 已由开棺剧情投放，不强制集齐、不自动收束，点「（离开）」继续。
    #   CG cg_ossuary_body 为 1057×1400 竖构图（fit=contain 按高1080缩放、宽815居中，
    #   屏幕可见 x≈0.288–0.712）；下列坐标已由竖图像素映射到 1920×1080 屏幕系。
    #   🔁 2026-09-21 换稿后**重新标定**：画面改为 cg_tashima_20_coffin_rest.jpg（v7 黑血版）——
    #     映射式 screen_x = 0.288 + (img_x/1057)*0.424；screen_y = img_y/1400。
    #     5 个热点的图像像素锚点：头(468,305)／白寿衣躯干(400,770)／交叠手(670,900)／棺沿铜扣(110,860)／右上烛台(830,220)。
    #   画面实有：遗体（头/白寿衣躯干/交叠手）、棺木铜沿铜扣、四周蜡烛；
    #   画面没有「棺盖/绢代棺/十字架」，相关剧情信息并入棺沿与蜡烛旁白，不设空热点。
    #   ✅ **口径冲突已裁定（主人 2026-09-21 终审，看板 §一百六十五）**：本稿头颈完整，obs_body 旁白仍按
    #     原作 L5457 写「被斩成身首两段」——**接受该冲突、保留本稿**（斩首稿太难做出来），旁白未改（原作基准）。
    "ossuary": {
        "cg": "cg_ossuary_body",
        "free_mode": True,
        "hotspots": [
            {"id": "obs_head", "x": 0.476, "y": 0.218, "type": "ambient",
             # 放大特写 lightbox（2026-09-21 主人指示「放大图以 v7 为准」）：图为 v7 头部裁剪
             #   cg_ossuary_head_closeup（Transform crop 源 cg_tashima_20_coffin_rest.jpg，不另画、换稿跟随）。
             #   ambient+closeup 走 flags.rpy 弹大图、caption 承载原旁白，不再走 play_ambient。
             "closeup": {"image": "cg_ossuary_head_closeup",
                         "caption": "（白发白须，面容安详得仿佛只是沉睡。死去已一个月，却腐烂得异常迟缓——他们加过防腐剂。）"},
             "narration": "（白发白须，面容安详得仿佛只是沉睡。死去已一个月，却腐烂得异常迟缓——他们加过防腐剂。）"},
            {"id": "obs_body", "x": 0.448, "y": 0.55, "type": "ambient",
             "narration": "（白色装束的尸体静静躺在棺中，被斩成身首两段。极度完美的不完整状态。）"},
            {"id": "obs_hands", "x": 0.557, "y": 0.643, "type": "ambient",
             # 放大特写 lightbox（2026-09-21）：v7 交叠双手裁剪 cg_ossuary_hands_closeup，caption 承载原旁白。
             "closeup": {"image": "cg_ossuary_hands_closeup",
                         "caption": "（双手被端正地交叠在腹前，一丝不乱。）"},
             "narration": "（双手被端正地交叠在腹前，一丝不乱。）"},
            # ⚠️ 已知图文偏差（主人 2026-09-21 裁定「先用着、不改」）：v7 画面是**木质棺**
            #   （铜把手／黑丝绒内衬／蜡烛环列），并无「水晶棺盖·TAJIMA·I 刻字·石棺」；
            #   该线索改由本热点旁白**文本承载**（画面演不出、文案补）。与 obs_body「身首两段」
            #   同属本稿画面上限，登记备忘、勿再当未修 bug。
            {"id": "obs_coffin", "x": 0.332, "y": 0.600, "type": "ambient",
             "narration": "（移到一旁的水晶棺盖，中央刻着大写的『TAJIMA·I』。入殓才一个月，石棺仍焕发着些许光泽。）"},
            {"id": "obs_candle", "x": 0.621, "y": 0.157, "type": "ambient",
             "narration": "（置棺室在地下，不通电，只靠烛火与提灯照明。土腥气里，混着死人的气息。）"},
            # ========== [P3-3 隐性矛盾] L4-M5：血迹分布矛盾（二周目专属）==========
            # 2026-09-21 实施：二周目玩家可发现血迹形态的深层矛盾
            # 🔴 2026-10-29 对账（本轮主人裁定 B「全面补齐」）：本条**已闭环，⛔ 不再是「接受冲突」**。
            #   先前一条并行会话的注释把本条登记为「柩内特写没有地面 ⇒ 接受冲突、旁白不改」——
            #   **该登记已被取代**：根因不是坐标、也不是「画面没地面」不可解，而是**时序倒置**——
            #   站点底图 `cg_ossuary_body` 是竖幅柩内特写（`fit="contain"`，可见 x≈0.288–0.712，
            #   画面确实无地面），但 `scene cg_ossuary_bloodstain` 原本被放在
            #   `script/d4_contradictions.rpy` 的 **menu 选项内部**（捕捉成功之后）⇒ 玩家**没看见就要推**。
            #   ⇒ 已把该 scene **上移到 menu 之前**（点热点即先上地面血迹特写，再进推理）。
            #   资产复用 `cg_ossuary_bloodstain.jpg`（1920×1080，`images_cg.rpy:608` 已注册，本 label 原本就在用）
            #   ＝铺石地面血泊＋喷溅＋向外拖拽条痕（实测血色占比 2.51%、质心 (0.525,0.420)），
            #   与旁白「地面的血迹……拖拽的痕迹」吻合 ⇒ **文案与画面已有据，旁白不改、不重绘 CG**。
            #   ⛔ 站点底图不改（换掉会让 obs_head／obs_hands 的 closeup 与站位全失效）。
            #   热点坐标（2026-10-29 微调 0.380,0.720 → 0.668,0.400）只是「落点」：
            #      底图是柩内特写、没有地面 ⇒ 画面证据由点击后的血迹特写承担，不是靠底图。
            #      原值落在左下那截蜡烛上（与「地面血迹」无关）且与 obs_coffin 只隔 9.6px；移到右上深色丝绒区后最近热点 142px。
            {"id": "obs_bloodstain", "x": 0.668, "y": 0.400, "type": "hidden_contradiction",
             "week_lock": 2,  # 二周目才出现
             "contradiction_id": "L4_bloodstain_pattern",
             "narration": "（你仔细观察地面的血迹……拖拽的痕迹与柩内的滴落状，形态截然不同。）",
             "on_click": "call l4_contradiction_bloodstain"},
            {"id": "amb_hyp_cold", "x": 0.500, "y": 0.880, "type": "ambient",
             "narration": "（棺中尸体的腐坏程度比预想轻。若是被冷冻过——那死亡时间，就不能按表面推断了。）"},
        ],
        "required": [],
    },
    # ---- 现场6/7/8：二周目异变场景（free_mode 自由调查，复用 label 的动态异变 BG）----
    #   接线点：d1_arrival.rpy search_raven_tower / search_greenhouse / search_rose_pergola
    #   仅二周目可进入（search_hub 文本 menu 以 check_week2_unlocked 门控），不在场景选择屏 MAP。
    #   no_bg=True：勘验屏不 add 背景，透明叠加在 label 已 scene 的
    #   get_week2_bg_progressive(...) 异变 BG 上；纯氛围、无产出、点「离开」继续。
    #   坐标按二周目异变 CG 实图标定（2026-09-20）。
    "raven_tower": {
        "cg": "bg_raven_tower",
        "free_mode": True,
        "no_bg": True,
        "hotspots": [
            {"id": "rt_empty", "x": 0.51, "y": 0.42, "type": "ambient",
             "narration": "（黑影穿过敞开的笼门。翅膀擦过铁栏，响了一声。）",
             "variant_narration": {"bg_raven_tower_63c": "（巨大的鸟笼空空荡荡，一只鸟也没有。）"}},
            {"id": "rt_gate", "x": 0.44, "y": 0.54, "type": "ambient",
             "narration": "（笼门朝外敞着，铁栏的影子斜落在地上。）",
             "variant_narration": {"bg_raven_tower_63c": "（铁栏间挂着几段断木，日光从空隙里漏进来。）"}},
            {"id": "rt_bones", "x": 0.50, "y": 0.82, "type": "ambient",
             "narration": "（笼底周围散着几根黑羽，里面夹着碎骨。）"},
            {"id": "rt_cells", "x": 0.84, "y": 0.46, "type": "ambient",
             "narration": "（墙上的鸽舍一格叠着一格，越往上越看不清。）"},
            {"id": "amb_hyp_self", "x": 0.370, "y": 0.500, "type": "ambient",
             "narration": "（你忽然想——若这一切从一开始，就不存在什么从外面来的入侵者呢。第一夜，也许就是自己演给自己看的。）"},
        ],
        "required": [],
    },
    "greenhouse": {
        "cg": "bg_greenhouse",
        "free_mode": True,
        "no_bg": True,
        "hotspots": [
            {"id": "gh_glass", "x": 0.42, "y": 0.82, "type": "ambient",
             "narration": "（地砖还湿着，踩近了才看见砖缝里的叶子。）",
             "variant_narration": {"bg_greenhouse_ruins": "（玻璃碎了一地，碎片边缘反着冷光。）"}},
            {"id": "gh_frame", "x": 0.17, "y": 0.60, "type": "ambient",
             "narration": "（花架上挤满了盆。叶尖探出架沿，垂在走道上。）",
             "variant_narration": {"bg_greenhouse_ruins": "（架子歪倒在走道边，横撑斜插在碎玻璃里。）"}},
            {"id": "gh_planter", "x": 0.53, "y": 0.63, "type": "ambient",
             "narration": "（石槽后面挤着一排花盆，叶片遮住了盆口。）",
             "variant_narration": {"bg_greenhouse_ruins": "（石槽里空了。上方只垂下黑褐色的藤。）"}},
            {"id": "gh_pots", "x": 0.80, "y": 0.80, "type": "ambient",
             "narration": "（大的花盆边上还搁着几只空盆，盆沿一层套着一层。）",
             "variant_narration": {"bg_greenhouse_ruins": "（花盆横倒在地，盆口朝着走道。）"}},
            {"id": "amb_hyp_lily", "x": 0.605, "y": 0.680, "type": "ambient",
             "narration": "（便笺上也印着一枝百合。这些花盆里，曾开过一样的花吗？）"},
        ],
        "required": [],
    },
    "rose_pergola": {
        "cg": "bg_rose_pergola",
        "free_mode": True,
        "no_bg": True,
        "hotspots": [
            {"id": "rp_vines", "x": 0.37, "y": 0.28, "type": "ambient",
             "narration": "（红蔷薇顺着铁柱往上爬，有几枝穿过了拱顶的花纹。）",
             "variant_narration": {"bg_rose_pergola_drought": "（蔷薇全枯死了，只剩黑褐色的枯藤缠着铁柱。）"}},
            {"id": "rp_fountain", "x": 0.57, "y": 0.61, "type": "ambient",
             "narration": "（水从石雕旁落下，石盆外沿湿了一圈。）",
             "variant_narration": {"bg_rose_pergola_drought": "（石盆的边沿还是湿的，却听不见落水的声音。）"}},
            {"id": "rp_angel", "x": 0.59, "y": 0.34, "type": "ambient",
             "narration": "（天使低着头。两片石翼从肩后伸出来。）"},
            {"id": "rp_path", "x": 0.24, "y": 0.80, "type": "ambient",
             "narration": "（石板路上落着红色的花瓣，有几片贴在湿处。）",
             "variant_narration": {"bg_rose_pergola_drought": "（石板上积着水。先前落花的地方，没见一片花瓣。）"}},
            {"id": "amb_hyp_plan", "x": 0.815, "y": 0.755, "type": "ambient",
             "narration": "（园子里没有人。那场『计划』，会不会也从来不属于这个家里的任何人？）"},
        ],
        "required": [],
    },
    # ---- 现场9：储藏室·畝傍无头尸（d3_amine.rpy d3_storage；标准集齐）----
    #   只把现场可见的「死后斩首/殴打致死」H36 改为主动勘验尸体收集；
    #   H37（身体先被发现＝凶手计划）是木更津推理、H38（不上锁的门）画面无门，
    #   二者保留在勘验后的旁白/对白里，不做热点。坐标按 cg_unebi_storage 实标。
    "storage": {
        "cg": "cg_unebi_storage",
        "hotspots": [
            {"id": "hs_h36", "x": 0.500, "y": 0.800, "clue_id": "H36", "type": "H",
             "title": "畝傍的尸体",
             "text": "脖颈切口没有生前出血的痕迹——头是死后才被斩下的；畝傍实为殴打致死，凶手或许本想先把人弄昏，谁知人就这么死了。"},
            {"id": "amb_pool", "x": 0.650, "y": 0.830, "type": "ambient",
             "narration": "（水泥地上鲜血横流——斩首，就发生在这里。）"},
            {"id": "amb_shelf", "x": 0.100, "y": 0.330, "type": "ambient",
             "narration": "（食物都码在齐肩高的货架上，血只淌在地面，一样也没沾到。）",
             "revisit_narration": "（食物还码在齐肩高的货架上，血只淌在地面，一样也没沾到。……畝傍的头，在二楼自室。身体，在一楼这里。）",
             "revisit_gate": "H08"},
            {"id": "amb_hooks", "x": 0.830, "y": 0.330, "type": "ambient",
             "narration": "（挂钩上还挂着腌肉。室温只有四五度，刚进来便起了一身鸡皮疙瘩。）"},
            {"id": "amb_hyp_stair", "x": 0.200, "y": 0.300, "type": "ambient",
             "narration": "（从储藏室门口望向上楼的楼梯——若那颗头是凶手搬来的，他是怎么躲过山部的目光的。）"},
            # 🆕 B-1b 物件异化·现象重读（2026-10-10）：储藏室白粉分置观察点
            #   首发不渲染（无 narration 即屏侧不显示按钮）；重读（前日查过＋has H08）才出现，
            #   浮出"白粉在二楼、身体在一楼"的现象层分置——引 §0.2 L1632（白粉涂白）。
            {"id": "amb_revisit_powder", "x": 0.500, "y": 0.500, "type": "ambient",
             "narration": "",
             "revisit_narration": "（畝傍脸上的白粉——那白粉在二楼他的房间。可这储藏室里，只有身体，没有白粉。）",
             "revisit_gate": "H08",
             "revisit_only": True},
        ],
        "required": ["H36"],
    },
    # ---- 现场10：湖心二号船·双胞胎（d5 ch2_lake_scene 揭示后自由调查）----
    #   no_bg 复用 label 的 cg_lake_boat_scene；H11/H45/H46/H47 已由剧情投放，
    #   热点只给「俯身细看」的补充，不重复剧情句。坐标按 cg_lake_boat_scene 实标。
    "lake_boat": {
        "cg": "cg_lake_boat_scene",
        "free_mode": True,
        "no_bg": True,
        "hotspots": [
            {"id": "lb_bodies", "x": 0.390, "y": 0.505, "type": "ambient",
             "narration": "（两具胴体并肩靠着，姿势、衣褶、身量几乎一模一样——分不出谁是万里绘，谁是加奈绘。）"},
            {"id": "lb_peony", "x": 0.239, "y": 0.406, "type": "ambient",
             "narration": "（殷红的血渗进牡丹花瓣的纹路里，和赤色的春衫几乎分不出来。）"},
            # 🔴 2026-10-29 对账（本轮主人裁定 B）：本条**仍未闭环，登记为「构图不支持」而非「接受冲突」**。
            #   事实修正：底图是 **`cg_lake_boat_scene`**（站点 `"cg"` 字段所指定，1920×1080），
            #     ⛔ 不是 `bg_lake_boat`（那条是 933×1400 竖幅，属 CG 回廊，不是本屏底图）。
            #   证伪记录（三次尝试全部失败，勿重复）：
            #     ① text2img 全新生成 ⇒ 构图/视角/姿态/色调全变（近景、无篷、缺「号」、冷粉灰 vs 暖金夕照），
            #        作同场景替换会破坏连续性；
            #     ② img2img「只补血」⇒ 构图还原度高，但把两具无头颈部糊成一团血红、丢掉原图苍白断面，
            #        「2号」字缘 AI 融化（判据 35wy：图像模型「只改 X」是软约束，须逐像素分区验收）；
            #     ③ 程序化叠加积血 ⇒ 两轮均被判「红色涂抹」而非「板缝积血」。
            #   决定性事实：`(0.73,0.67)` 实测 rgb(14,15,17)＝船内**暗部**；`0.60–0.84 × 0.54–0.80`
            #     窗内暗像素 74.7%；**船底底板本来就被两具尸体遮住** ⇒ 画面上不存在可积血的
            #     「露出的底板缝」。要支持该文案须**改镜头/移尸体＝重画**，不是补血（判据 35wx）。
            #   文案侧⛔ 不删：原作 L5982「从船里残留的血量来看……」＋`d5_makkato.rpy:708` 堀井台词、
            #     `:797`「船板上的血已经干涸发黑」都在用这条 ⇒ 删它会抽掉 H11 的推理基石。
            #   ⇒ 待办＝**改构图重画**（须露出船底底板缝）；⛔ 别再重复「生成一张带血图」这条路。
            {"id": "lb_blood", "x": 0.680, "y": 0.720, "type": "ambient",
             "narration": "（船板的缝隙里积着暗色的血，血量多得反常。）",
             "revisit_narration": "（船板缝隙里的血还积着——警部说，从残留的血量看，她们就是在这里被斩首的。……第一眼我只觉得血多，这次才读出：血是从颈项的位置，一路流下来的。）",
             "revisit_gate": "H11"},
            {"id": "lb_mark", "x": 0.312, "y": 0.876, "type": "ambient",
             "narration": "（船首漆着『2号』。码头那边一号船船底有破洞，三号船正载着我和麦卡托——载着她们的，唯独这一艘。）",
             "revisit_narration": "（『2号』——码头那边的一号船底有破洞，三号船是我和麦卡托划来的。……这艘船最初绑在码头上，是麦卡托解开缆绳，让它漂到湖心的。）",
             "revisit_gate": ["H46", "H47"]},
            {"id": "amb_hyp_drift", "x": 0.795, "y": 0.424, "type": "ambient",
             "narration": "（船是顺着水流漂走的。可它漂走的时间，是巧合，还是有人让它迟些被发现？）"},
        ],
        "required": [],
    },
    # ---- 现场11：麦卡托房间·大礼帽（d7 ch2_makkato_dead 揭示后自由调查）----
    #   no_bg 复用 label 的 cg_makkato_dead_scene；H13/H50/H51 已由剧情投放，热点补细看。
    "makkato_room": {
        "cg": "cg_makkato_dead_scene",
        "free_mode": True,
        "no_bg": True,
        "hotspots": [
            {"id": "mk_head", "x": 0.42, "y": 0.49, "type": "ambient",
             "narration": "（帽檐的商标带还很新。那张惊愕的脸、圆睁的眼，像是看到了什么绝不该出现的东西。）"},
            {"id": "mk_body", "x": 0.50, "y": 0.70, "type": "ambient",
             "narration": "（白手套、领结、锃亮的手杖——他被人摆得像一个谢幕的姿势。肌肤还留着血色。）"},
            {"id": "mk_gramo", "x": 0.71, "y": 0.62, "type": "ambient",
             "narration": "（床头的留声机敞开着，唱针搁在唱片边缘，没有合上。）"},
            {"id": "mk_door", "x": 0.15, "y": 0.50, "type": "ambient",
             "narration": "（门没有锁。推门时那阵齿轮咬合般的异声，仿佛还卡在门缝里。）"},
            # ★ 2026-10-10 C1-② 路径 A（探证点）：R08 的四条可错过来源之一
            # 🔁 2026-10-29 坐标重标（对标 CG 实画面）：原 (0.28,0.40) 落在**空白墙面**上，
            #   离书桌/床头都远。R08 是 C1-② 的可错过探证点 ⇒ 落在空白处等于**不可发现**。
            #   文案说「床头摊着日文杂志」，CG 右侧床头柜是画面里唯一平坦可置物面 ⇒ 移到柜面。
            {"id": "mk_jpbook", "x": 0.75, "y": 0.85, "clue_id": "R08", "type": "R",
             "title": "翻旧的日文书", "text": "（床头摊着一本日文杂志。书页被翻得很旧，"
             "字迹旁却没有任何批注——像是翻过很多次，却一直读不进去。）"},

            # 🔁 2026-10-29 坐标重标：原 (0.3,0.2) 在**天花板**上，而文案说的是「房门的锁扣」
            #   ⇒ 移到门扇下段（0.15,0.72），与 mk_door(0.15,0.50) 相距 236px > 120 命中区，不重叠。
            {"id": "amb_hyp_unlocked", "x": 0.15, "y": 0.72, "type": "ambient",
             "narration": "（房门的锁扣没有合上。若是凶手来过——他是故意不锁，好让尸体更早被人发现？）"},
        ],
        "required": [],
    },

    # ================================================================
    # 🔴 2026-10-23 新增：探索地图的**三个通路点**（门厅／二楼走廊／礼拜堂）
    #   主人令「给通路点加内容（现在只有一行所见）」。
    #
    # ⛔ 这三处是**纯氛围站点**，纪律比照既有 ambient（P2-1）：
    #   · 全部热点 `type: "ambient"` ＋ `required: []` ⇒ **零线索投放、零判定影响**
    #     （`collect_investigation_clue` 只对 H/R 型生效；ambient 无 clue_id）
    #   · ⛔ 不设 `locked`／`accepts_evidence`：通路点不该需要道具，也不该给"钥匙"语义
    #   · ⛔ 不写事件定性词（「案发／尸体／凶手」等）：玩家此刻只是"路过看看"
    #   · 旁白守**现象层**（主人面四不 C4）：只见物件与细节，⛔ 不给归因、⛔ 不点破
    #
    # 为什么值得做：原地图走到这三处只有一行 desc（"挑高的门厅……"）——探索玩法
    #   在通路点上没有任何**可查之物**，玩家走一圈会觉得"点了没反应"。这三站把
    #   "路过"变成"可以停下来看"，而**不增加任何推理负担**（不是线索、不是必查项）。
    #
    # ⚠️ `free_mode: True` ＝ 无 required ⇒ 勘验屏不出现"完成/收束"压力，
    #   与既有 `arima_room`／`ossuary` 的 free_mode 同型（那两个也是纯观察站）。
    # ================================================================

    # 🔁 2026-10-29 坐标全量重标（逐点对标 BG 实画面，120px 命中区零重叠）：
    #   ① 9 处坐标：chapel 的 organ/maria/cross/pews、corridor 的 hisae/door_plates/window、
    #      hall 的 door_back/umbrella —— 原值系目测估位，多数落在空墙/天花/别件物体上。
    #   ② 3 条文案改写：`amb_hall_clock`（门厅**没有落地钟**，该点是吊灯）／
    #      `amb_hall_umbrella`（**没有伞架**，该点是铠甲）／`amb_cor_window`（**没有窄窗**，
    #      该点是门环）—— 改为贴合画面可见之物。
    #   ⛔ 三条的 `id` 一律保持不变：`ambient_seen` 幂等集以 id 为键，改名会让已看玩家重播。
    #
    # ---- 门厅（map id: hall｜`bg_hall` = bg_hall_night.jpg）----
    #   叙事位置：进出必经、玩家每天都会经过 ⇒ 内容要"经得起反复看"，
    #   所以写的是**建筑本身的细节**，而不是会随剧情变化的东西。
    "estate_hall": {
        "cg": "bg_hall",
        "free_mode": True,
        "hotspots": [
            {"id": "amb_hall_stairs", "x": 0.30, "y": 0.42, "type": "ambient",
             "narration": "（楼梯的扶手是整根木料刨出来的，没有拼接的痕。上到一半，"
             "扶手上有一处被手磨得发亮——常年有人在同一个位置握它。）"},
            # 🔁 2026-10-29 文案改写（主人裁定 B-①）：原旁白「正面那扇门通向后院。门闩是从屋里
            #   这一侧搭上的……」——**画面无据**：`bg_hall_night.jpg` 全图没有任何装门扇的门，
            #   该坐标 (0.50,0.47) 是**中央大楼梯上方的开放尖拱门洞**（洞内是幽暗纵深，
            #   无门扇／无铰链／无门闩／无把手；左右侧廊也只是开放拱洞）。
            #   ⇒ 移坐标解决不了（整张图找不到一扇门），只能改文案贴合画面可见之物。
            #   ⛔ `id` 保持不变：`ambient_seen` 幂等集以 id 为键，改名会让已看玩家重播。
            #   ⛔ 仍守现象层（C7）：只写看见的拱门与光，⛔ 不给「谁刚从外面回来」这类归因。
            {"id": "amb_hall_door_back", "x": 0.50, "y": 0.47, "type": "ambient",
             "narration": "（楼梯尽头是一道敞开的尖拱门洞，没有装门扇。门洞里没有灯，"
             "只有从二楼漏下来的一点光，落在拱顶的旧灰泥上。）"},
            {"id": "amb_hall_clock", "x": 0.55, "y": 0.22, "type": "ambient",
             "narration": "（门厅上方那盏吊灯还点着。烛火烧得只剩一指长，"
             "底下的烛泪凝成了厚厚一层。）"},
            {"id": "amb_hall_umbrella", "x": 0.20, "y": 0.55, "type": "ambient",
             "narration": "（门边立着一副全套铠甲。甲片擦得极亮，"
             "只有护手内侧积了一层薄灰。）"},
        ],
        "required": [],
    },

    # ---- 二楼走廊（map id: corridor｜`bg_corridor` = bg_corridor2f_night.jpg）----
    #   叙事位置：通往各房间的必经之路 ⇒ 内容写"门与门之间"的东西（谁住哪、谁不在）。
    "estate_corridor": {
        "cg": "bg_corridor",
        "free_mode": True,
        "hotspots": [
            {"id": "amb_cor_door_plates", "x": 0.33, "y": 0.50, "type": "ambient",
             "narration": "（每扇门旁都有一块小小的铜牌。字被擦得很亮，"
             "亮到能照出人影——有人常擦它们。）"},
            {"id": "amb_cor_runner", "x": 0.50, "y": 0.80, "type": "ambient",
             "narration": "（长绒地毯一直铺到走廊尽头。脚下踩过的地方，绒面会留下浅浅的印，"
             "过一会儿又慢慢地立起来。）"},
            {"id": "amb_cor_window", "x": 0.82, "y": 0.20, "type": "ambient",
             "narration": "（右手边那扇门的门环是黄铜的，被人握得发亮。门缝里没有光。）"},
            {"id": "amb_cor_hisae", "x": 0.735, "y": 0.86, "type": "ambient",
             "narration": "（日纱婆婆房门底下透出一线灯光。屋里很静，静得听不出里面有没有人。）"},
        ],
        "required": [],
    },

    # ---- 礼拜堂（map id: chapel｜`bg_chapel_day` = bg_chapel_day.jpg）----
    #   叙事位置：**第七日收束点**（ESTATE_OFFCARD gate=day 7）⇒ 玩家能进来时已接近收束，
    #   内容写"空间本身的庄重与失修"，⛔ 不碰任何仪式/信仰定性（宪法级不裁定）。
    "estate_chapel": {
        "cg": "bg_chapel_day",
        "free_mode": True,
        "hotspots": [
            {"id": "amb_chap_cross", "x": 0.545, "y": 0.44, "type": "ambient",
             "narration": "（两米高的金色磔台十字架立在最里面。金箔有几处剥落了，"
             "剥落的地方露出下面暗色的木。）"},
            {"id": "amb_chap_maria", "x": 0.425, "y": 0.52, "type": "ambient",
             "narration": "（玛利亚像的面容很安静。像前的烛台上积着一层薄薄的蜡泪——"
             "新的盖着旧的，一层叠着一层。）"},
            {"id": "amb_chap_organ", "x": 0.642, "y": 0.35, "type": "ambient",
             "narration": "（一排管风琴的音管立在暗处，长短不一。礼拜堂里听不见琴声。）"},
            {"id": "amb_chap_pews", "x": 0.42, "y": 0.86, "type": "ambient",
             "narration": "（长椅排得整整齐齐。只有最靠后的一张，椅面上的灰被擦掉了一小块，"
             "像是常有人坐在那里。）"},
            {"id": "amb_chap_window", "x": 0.149, "y": 0.24, "type": "ambient",
             "narration": "（侧墙的彩窗透着红和蓝。斜下来的光扫过长椅，落在石地上。）"},
        ],
        "required": [],
    },
}
