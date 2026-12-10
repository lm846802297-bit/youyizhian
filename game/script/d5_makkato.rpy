##############################################################################
# d5_makkato.rpy — 第5日：麦卡托登场·湖心双胞胎（全量叙事 v2）
# 覆盖原作：第七章 §1-4（L5485-6381）
#   §1 麦卡托玄关登场 + 辻村携多侍摩尸检报告到馆
#   §2 夕颜房间访问 / 麦卡托走廊警告「注意双胞胎」/ 日纱报失踪
#   §3 湖心 2 号船·双胞胎无头尸 / 锦书「2点」「秘密」
#   §4 雾绘「你是神明吗」/ 问讯室·三人范围 / 菅彦夜访委托
# 线索锚点：H11（湖心小船）、R17（日纱无法辨认双胞胎）
# 旧 label 名全部保留（audio_map 按名引用），新增段以 d5_ 前缀补位。
##############################################################################

# ============================================================
# [PASSAGE] ch02_start  （第5日章题 · 入口）
#   原作位置：（系统 · 章题 intro）
#   交互层　：入口
#   演出层　：过场 ｜ 转场（章题 intro → 玄关登场）
#   素材　　：—
#   产出　　：—
#   备注　　：★ 2026-09-16 补头（体检③清零）：call chapter_title_intro 后直跳 ch2_d5_arrive。
# ============================================================

#=============================================================================
# [SOURCE-REF] ch02_start
#=============================================================================
label ch02_start:
    $ play_bg("ch02_start")
    call chapter_title_intro("第五日", "麦卡托", "十二月六日", "苍鸦城")
    # [U96] 第二部的引诗（未解之物·无声写入——双引诗的选择缘由原作未置一词，不坐实替身宣言读法）
    $ add_clue("U96", title="第二部的引诗", text="第二部篇首引欧里庇得斯《海伦》：「我听见了那预言的女孩儿的话……墨涅拉俄斯并未到冥间的黑暗里。」第一部篇首引的则是瓦格纳《神界的黄昏》。两部引诗的选择缘由，原作未置一词。", category="U", silent=True)
    jump ch2_d5_arrive


# ============================================================
# [PASSAGE] ch2_d5_arrive
#   原作位置：第七章 §1（L5485-5540）麦卡托玄关登场
#   演出层　：CG ｜ 人物（麦卡托首次登场）
#   素材　　：cg_makkato_arrive_01/02/03（走近序列·视频后远→中→近）
# ============================================================
label ch2_d5_arrive:
    # [自由调查窗 A′ · 2026-10-10] current_day=5 置位（与其它各日一致：d2_morning/d3_start/d4_morning 首行）
    $ set_story_day(5)
    # ★ 2026-09-17 麦卡托登场过场视频：走近苍鸦城（30s，VP9/Opus WebM 游戏版）
    #   无配音无字幕，播完（或点击跳过）后落到玄关初见。视频自带音轨，
    #   movie_cutscene 默认 stop_music，播完再拉回章节 BGM。
    # ★ 2026-09-19 主人指示：视频后接入三张 CG 走近序列（远→近）——
    #   麦卡托从外面到来的空间过程（远景黑点 → 中景绅士 → 近景门前驻足），
    #   每张挂既有台词点击推进（⛔ 非闪回·不点击可一直看，09-18 裁定），
    #   序列结束后落「门前双立绘初见」。
    scene black with fade
    # d5 麦卡托登场视频（已接入，无需额外VFX）
    #   注：门前已有 vfx_snow_on，视频内为雪地场景
    $ renpy.movie_cutscene("movie/d5_makkato_arrive.webm")
    $ play_bg("ch2_d5_arrive")
    $ unlock_music("bgm_return")
    # ── 走近序列：远 → 中 → 近（A 类全屏 CG，1920×1080）──
    scene cg_makkato_arrive_01 with dissolve          # 远景·雪后今镜家门前山道尽头的黑点
    $ unlock_cg("cg_makkato_arrive_01")
    "第五天上午，木更津入山的翌日，一个男人站在荒凉的今镜家门前。"
    scene cg_makkato_arrive_02 with dissolve          # 中景·雾中走近（手杖/轮廓于雾中显形）
    $ unlock_cg("cg_makkato_arrive_02")
    "他身穿无尾晚礼服，打着时髦的蝴蝶领结，手执棒状拐杖，头戴高筒礼帽。"
    "（个子很高，没留小胡子，可那气质总让人想起那位著名的喜剧大师。）"
    scene cg_makkato_arrive_03 with dissolve          # 近景·门前特写（黑燕尾礼服·白手套·帽檐阴影）
    $ unlock_cg("cg_makkato_arrive_03")
    "他本人恐怕也有所意识——只见他抡了一圈拐杖，用中指一顶礼帽，从帽檐下露出锐利的双目。"
    # ── 入场延展（04~10 · 2026-11-08 主人裁定 makkato_extend）：承接 01~03 走近序列，逐格推近到顶帽锐目 ──
    #   露脸纪律（母单）：04/05/07 不露脸 · 06 只露双眼 · 08 只露下半脸 · 09 露眼 · 10 全脸。
    #   落点＝丙03「露出锐利的双目」旁白之后、切双立绘（bg_gate_noon_11d）之前；
    #   与 L72 注释「开场四句已移至上溯 CG 序列承担」一致，⛔ 不在此重复台词。
    scene cg_makkato_arrive_04 with dissolve          # 罩着阴影的完整轮廓（不露脸）
    $ unlock_cg("cg_makkato_arrive_04")
    scene cg_makkato_arrive_05 with dissolve          # 雪雾中显形·手杖一点（不露脸）
    $ unlock_cg("cg_makkato_arrive_05")
    scene cg_makkato_arrive_06 with dissolve          # 帽檐阴影里只露双眼
    $ unlock_cg("cg_makkato_arrive_06")
    scene cg_makkato_arrive_07 with dissolve          # 白手套扶帽（不露脸）
    $ unlock_cg("cg_makkato_arrive_07")
    scene cg_makkato_arrive_08 with dissolve          # 只露下半脸（蝴蝶领结·嘴角）
    $ unlock_cg("cg_makkato_arrive_08")
    scene cg_makkato_arrive_09 with dissolve          # 露眼（锐利双目）
    $ unlock_cg("cg_makkato_arrive_09")
    scene cg_makkato_arrive_10 with dissolve          # 全脸·顶帽致意
    $ unlock_cg("cg_makkato_arrive_10")
    # ── 门前初见：双立绘（09-17 主人要求落点）──
    scene bg_gate_noon_11d with fade
    $ vfx_snow_on(count=80, speed=(40, 90))  # 特效 P1-8：麦卡托到苍鸦城门前雪景（🔴 scene 后挂载——scene 清 main layer，粒子先挂会被抹掉）
    show expression spr_fit_alpha("spr_makkato_01") as spr_makkato at sprite_right
    show expression spr_fit_alpha("spr_kozuki_04") as spr_kozuki at sprite_left
    # ⛔ 不再解锁冷对峙 CG（画面已不上屏，图鉴不得出现剧情未展示画面）
    # ★ 2026-09-19：开场四句描写（门前/服饰/气质/顶帽锐目）已移至上溯 CG 序列承担，
    #   ⛔ 勿在此重复（重复会导致台词连播两遍）；本段直接进麦卡托开口。
    # mm_cast: 首次登场 → 封面点亮
    $ mark_mm_unlocked('makkato')
    $ note_char_met('makkato', 5, revelled=True)
    $ renpy.music.play("audio/voice/makkato/makkato_001.ogg", channel="voice", loop=False)
    makkato "让你久等了。我是[[pinyin:麦卡托]]鲇。"
    "男人莞尔一笑，随即居高临下地打量我。"
    $ renpy.music.play("audio/voice/makkato/makkato_002.ogg", channel="voice", loop=False)
    makkato "你是木更津君吗？"
    kozuki "不是。"
    "（我可不想跟这种人扯上关系。他错认我是木更津，看来两人并不相识。）"
    "麦卡托露出大失所望的表情，摘下了大礼帽。"
    $ renpy.music.play("audio/voice/makkato/makkato_003.ogg", channel="voice", loop=False)
    makkato "那真是失礼了。这么说——你是今镜静马先生？"
    "（静马的名字令我再次一惊。此人究竟是何方神圣？）"
    kozuki "不，不是。"
    $ renpy.music.play("audio/voice/makkato/makkato_004.ogg", channel="voice", loop=False)
    makkato "真是令人悲伤啊。那么，你知道今镜静马先生在哪儿吗？"
    kozuki "这个……静马先生昨天去世了。"
    # [批 6] _su 惊讶差分：得知死亡的瞬间反应
    show expression spr_fit_alpha("spr_makkato_01_su") as spr_makkato at sprite_right
    $ renpy.music.play("audio/voice/makkato/makkato_005.ogg", channel="voice", loop=False)
    makkato "去世了？……是被杀害的吗？"
    "他的话中瞬间增添了几分热度。笑容犹在，目光却逐渐锐利起来。"
    "我悄无声息地点头——我终于明白了，这个名曰麦卡托的男人是谁。"
    "（他和木更津一样。恐怕……是静马先生请来的侦探。）"
    $ renpy.music.play("audio/voice/makkato/makkato_006.ogg", channel="voice", loop=False)
    makkato "又是我来了、人已经死了。"
    "他毫无责任感地轻叹一声，递上名片。名片上印的也只有「麦卡托鲇」，头衔是私家侦探。"
    $ renpy.music.play("audio/voice/makkato/makkato_007.ogg", channel="voice", loop=False)
    makkato "你是？"
    kozuki "我叫香月。木更津的朋友。"
    $ renpy.music.play("audio/voice/makkato/makkato_008.ogg", channel="voice", loop=False)
    makkato "华生吗？原来如此！"
    "他目不转睛地看我。（我本想回一句「我是黑斯廷斯」，但这也一样无聊，于是保持沉默。）"
    # [观察型互动] 你怎么看这个突然冒出来、满嘴俏皮话的侦探：
    #   留个心眼（轻佻得反常，却一点不慌）vs 只当他是个不靠谱的怪人。无后果，练眼力。
    menu:
        "（我留了个心——他一个外人，初来乍到，倒像是在自己家一样自在。）":
            $ store.suspected_makkato = True
            "（这人轻佻得没个正形，可那双眼睛扫过来的时候，一点不飘。）"
        "（只当他是个不靠谱的怪人，没多想。）":
            pass
    # [批 6] _cl 平静差分：「目不转睛」沉静注视
    show expression spr_fit_alpha("spr_makkato_01_cl") as spr_makkato at sprite_right
    $ renpy.music.play("audio/voice/makkato/makkato_009.ogg", channel="voice", loop=False)
    makkato "既然如此，先让我休息一会儿吧。这么大的宅子，总该有一两个空房间。等会儿我会来问候大家的。"
    # 2026-09-19 接入：麦卡托客房CG（1990s风格，非案发现场）
    scene cg_makkato_guest_room with dissolve
    $ unlock_cg("cg_makkato_guest_room")
    "麦卡托华丽地一甩不知何时穿上身的黑斗篷，上楼去了。"
    "（我心头一松后，仿佛还听到黄金骷髅侠发出的「哈哈哈」的大笑声。）"
    "（这就是静马先生选中的侦探吗……相当存疑。但我决定选择相信。）"

    # ★ 二周目专属：跨线互证互否——麦卡托发现管家证词是假的
    if persistent.week_ever_reached >= 2:
        call week2_cross_line_contradiction
        # ★ 二周目专属：双版本事件重现对比——香月视角 vs 麦卡托视角
        call dual_version_compare
    # [CG 孤儿→活] 雪夜黑伞（cg_yugao_10_snow_black_umbrella）
    #   依据：孤儿清单 B 类·yugao 系列；主人 09-20 裁定「夕颜这两张 CG 都很好看」。
    #   挂点：麦卡托甩斗篷上楼后，香月独自站在雪夜门前——今镜家剪影。
    #   策略：场景复用但锁定画廊（无 unlock_cg），保留玩家悬念。
    scene frame_cg_yugao_10_snow_black_umbrella with dissolve
    $ unlock_cg("cg_yugao_10_snow_black_umbrella")
    pause 1.5
    # [批 6] makkato_02 玄关挑帽檐：段末退场——「甩开斗篷上楼」的潇洒退场
    #   🔀 2026-10-27（主人 m02507 批准精修）：站位 sprite_right → **sprite_frame_right**（xalign 0.978）。
    #     原先 sprite_right 会让左袖边缘压住中央槽约 108px（当时按判据 35qt 记了 `# frame-ok` 豁免）；
    #     ⚠️ 只改到 sprite_frame_right 还不够：0.978 对**宽画布**立绘不够，makkato_02 画布 w=577
    #     ⇒ x=1313 仍压槽 52px（实测 bounds，检查器会报）。故改用 `sprite_frame_right_flush`
    #     （`xpos 1365` 贴槽界）：⚠️ 该立绘**没有**可用的透明边距——引擎对它有 bbox 数据，
    #     会先裁到人物包围盒再缩放（显示画布＝人物本体，见 `images_spr_bbox.rpy:894-911`），
    #     故 `sprite_frame_right_flush` 带 `zoom 0.9615`（577.2×0.9615=555.0），右缘 1365+555=1920
    #     恰好齐屏、零裁人、零压槽（`tools/check_flush_margin.py` 实测通过、overlap 检查器无候选）。
    show expression spr_fit_alpha("spr_makkato_12") as spr_makkato at sprite_frame_right_flush_mk12
    pause 0.5
    hide spr_makkato
    hide spr_kozuki
    # ★ 三周目元叙事节拍（2026-11-12 · 主人「再铺主线分支」调研裁定 C）
    #   判据：week_ever_reached >= 3（正贴 epilogue:49 三周目口径）
    #   ⛔ 不点破真相（C17）：香月只说「又听到他的声音」，不说「我怀疑他」
    #   ⛔ 不出戏词（C4）：纯第一人称现象层，无机制词
    #   ⛔ 不暴露计数（C3 零分母）：只说「又」，不说「第三次」
    if getattr(persistent, "week_ever_reached", 1) >= 3:
        "（又是这间房间。又是这张桌子。）"
        "（他刚才说话的语气，和上次一模一样。）"
        "（——为什么我记这么清楚。）"
        pause 1.0
    # ══════════════════════════════════════════════════════════════════
    # [真分支 · 2026-10-10] 麦卡托上楼后的半天：这半天做什么
    #   ⭐ 三条路（跟上楼／去湖边／留在原地）都**汇回 ch2_makkato_talk**
    #   ⛔ C7：主线事实完全不动；⛔ 只插入本 call，既有 jump 原文未动
    # ══════════════════════════════════════════════════════════════════
    call d5_branch_point
    # [回响BEG]（2026-11-13 go_on 前进档：走廊里站过之后走下楼）
    if getattr(store, "d5_makkato_go", False):
        "（我在走廊尽头站了一会儿，才顺着楼梯往下走。）"
    # [回响END]
    jump ch2_makkato_talk


# ============================================================
# [PASSAGE] ch2_makkato_talk
#   原作位置：第七章 §1（L5541-5615）辻村到馆·多侍摩尸检报告
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_hall
#   备注　　：砒霜毒杀/死后三天斩首/冷冻库/遗嘱均分——木更津理论彻底崩塌
# ============================================================
label ch2_makkato_talk:
    $ play_bg("ch2_makkato_talk")
    $ unlock_music("heartbeat")
    $ unlock_music("bgm_confront")
    scene bg_hall with dissolve
    "辻村警部于上午赶到苍鸦城，兼为报告多侍摩的解剖结果。"
    # [服装差分·2026-10-24] 多侍摩病榻服——「连续下了数月毒」的活体病中形态视觉化（H32 现象层既有事实，⛔ 不新增事实）；
    #   单发闪现＋pause 0.5（闪现族·意图可见，对齐 d2_encounter:357 军装先例）。挂点在解剖报告段 bg_hall 空屏处，
    #   辻村立绘尚未上屏，零冲突。
    show expression spr_fit_alpha("spr_tashima_cl_sickbed") as spr_tashima at sprite_center
    pause 0.5
    hide spr_tashima
    "我把今早麦卡托的事一说，他兴致勃勃地点了点头。"
    # [批 3] 解剖报告段：辻村 @center（单对话对象）
    show expression spr_fit_alpha("spr_tsujimura_01_ne") as spr_tsujimura at sprite_center
    tsujimura "麦卡托鲇……这个名字我听说过。在大阪很出名的私家侦探，去年岁末的北千里纵火杀人案好像就是他破的。"
    tsujimura "此人能力出众，不过也有传言说他是个怪人。听说他对案子的挑剔程度比木更津更甚。"
    kozuki "这件案子，可能有某些东西引起了他的兴趣吧。"
    tsujimura "对我来说，没有比这更麻烦的事了。"
    "警部照例像吃了黄连似的绷着脸。"
    tsujimura "不过，我一直以为静马要找也会找河原町侦探——没想到请的是大阪的。"
    tsujimura "……也行吧，他来得可能正是时候。"
    "（他指的是木更津的离去吗。入山修行的木更津，何时才会下山？）"
    "（更让人震恐的是——凶手的智商竟还在木更津之上。）"
    tsujimura "木更津君那边要是联系你了，你就代我转达。"
    "开场白过后，辻村报告了多侍摩的尸检结果。"
    tsujimura "多侍摩大约死于三十天前——一个月前他确实去世了。不过，并非病故，而是毒杀。"
    kozuki "毒杀？！"
    tsujimura "死因是砒霜中毒。从症状显慢性来看，无疑是被连续下了数月的毒。肠子已经发黑，近乎寸断。"
    # [H32] 多侍摩被长期喂食砒霜、对外死于心脏病（U-4·C.1b 强制；Q11 主线前史①）
    $ add_clue("H32", title="慢性的毒", text="多侍摩被连续数月喂食砒霜，对外宣称死于心脏病。", category="H")
    tsujimura "既是砒霜，难怪主治医生会判断失误。虽说给病弱的多侍摩送三餐的是日纱，但任何一个家人都能往里面掺毒。"
    tsujimura "奇妙的是，头被切下并非最近的事，而是在多侍摩死去的三天后。"
    # [H43] 多侍摩的头死后三天才被切下（U-4·C.1b 强制；跨单元时间锚）
    $ add_clue("H43", title="三天后的斩首", text="多侍摩的头被切下，是在他死去的三天后——不是最近。", category="H")
    "警部严肃地压低了声音。"
    tsujimura "虽然我不想承认，但凶手确是在一个月前制订了周密的计划。"
    tsujimura "设计蓝图是在开始给多侍摩下毒……不，把今镜家一族唤来苍鸦城的那一刻，这个计划也许就已经成形了。"
    "（这么说，木更津开棺验尸也好，因逻辑崩溃受重创遁入山中也好——都是一个月前就计划好的事吗？）"
    tsujimura "多侍摩的头颅似乎在冷冻库内保存过，只有这个部分腐烂得特别迟缓。"
    tsujimura "夕颜小姐看到的幽灵，恐怕是把多侍摩的头颅顶在自己头上的凶手。这就是所谓的狐假虎威。"
    tsujimura "头多半是在棺中被斩下的，棺木内侧留有状似切痕的遗迹。多侍摩踏上了与乐圣海顿一样的命运。"
    # [H44] 海顿命运（U-4·C.1b 可选；棺中斩首的解读框架）
    $ add_clue("H44", title="海顿的命运", text="多侍摩踏上了与乐圣海顿一样的命运——死后头被取走。", category="H")
    "（晦暗的入殓所里，手持锯刀、蜷身屈体准备割去棺中死者头颅的凶手——光是想象，便让人不寒而栗。）"
    # [伪解答投放 U4-E2] 棺外斩首再放回说 · 内心提出→现象自驳
    #   驳回＝同段已见现象（辻村刚报告：棺木内侧留有切痕——下刀时棺盖是合着的）
    "（……还是说，头是在棺外被斩下，事后再放回棺中去的？）"
    "（不。棺木内侧留着切痕——下刀的那一刻，棺盖是合着的。）"
    tsujimura "理所当然，警方没能从棺内棺外检出指纹。"
    tsujimura "另外据律师下中西所言，多侍摩的遗嘱并未偏向任何特定的人，只是按亲疏关系均等分配。"
    "（这「锦上添花」的最后一笔，把木更津的理论击了个粉碎。）"
    tsujimura "……我想见见这个麦卡托。"
    "警部站起身来。他的话中似乎含着一半期待，与一半不安。"
    # [批 6] tsujimura _se 严厉差分：「我想见见这个麦卡托」
    show expression spr_fit_alpha("spr_tsujimura_01_se") as spr_tsujimura at sprite_center
    hide spr_tsujimura
    jump d5_yugao_room



# ============================================================
# [PASSAGE] d5_yugao_room（新增段）
#   原作位置：第七章 §2（L5617-5670）夕颜房间访问
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_room_yugao
#   备注　　：「你是不是喜欢静马先生」/「等到太阳落山为止」
# ============================================================
label d5_yugao_room:
    $ play_bg("d5_yugao_room")
    scene bg_room_yugao with dissolve
    "我造访了夕颜的房间。这是第二次。"
    "（两次的间隔期内，沉闷的氛围并无丝毫改观。从窗外射入的生命之光，对这间屋子也不起任何功效。）"
    "夕颜裹着毛毯，游移不定的眸子望着墙壁。"
    # [批 3] 夕颜房间：yugao_cl_bed 卧床憔悴服 @center（「裹着毛毯」憔悴态吻合服装差分语义）
    show expression spr_fit_alpha("spr_yugao_cl_bed") as spr_yugao at sprite_center
    # [表情差分·2026-10-24] 城崎 _sm 微笑：探病寒暄「你好些了吗？」
    show expression spr_fit_alpha("spr_kozuki_01_sm") as spr_kozuki at sprite_left
    kozuki "你好些了吗？"
    "（无聊空洞的问话。明明我的眼睛已确认了相反的事实。）"
    yugao "没有。"
    "她的语声虽无神采，但毕竟与只是摇头不同——从中能窥见她的意志。"
    "（她为自己蒙上了另一种孤高的面纱。我已意识到夕颜对静马抱有比兄长更进一步的情感，但其本质我却一无所知。）"
    kozuki "请不要灰心丧气。"
    "（结果我只能说出这种毫无创意的话。）"
    yugao "……已经是过去的事了。"
    kozuki "你是不是喜欢静马先生？"
    yugao "是的。"
    "她立刻回答道。只是视线并未对着我，而是朝向挂着弗拉芒克画像的墙壁。"
    kozuki "是当作哥哥一样的喜欢吗？"
    "（残酷的话语，不知不觉地从我嘴里涌出。）"
    yugao "这个么……"
    "夕颜吞吞吐吐起来，显然有些不知所措。我凝视着她的侧脸，直到她再次开口。"
    yugao "……或许是吧。"
    "（听了她的话，不知为何我悲伤起来。）"
    kozuki "……我们去湖那边吧。"
    yugao "好的……不过，请你再等一下。等到太阳落山为止。"
    kozuki "我会等的。然后……如果我等累了，我会来叫你。"
    "（直到走出房间，我仍不明白自己的冲动言行目的何在。）"
    # ══════════════════════════════════════════════════════════════════
    # [真分支 · 2026-10-10] 夕颜说「等到太阳落山」⇒ 这个下午做什么
    #   ⭐ B 类（走廊等／房间等）⇒ 汇回主线
    #   ⭐ A 类（不等了，自己去湖那边）⇒ 独立支线片段（后续汇回）
    #   ⛔ C7：主线事实完全不动；⛔ 只插入本 call，既有 jump 原文未动
    # ══════════════════════════════════════════════════════════════════
    call d5_sunset_point
    "（那是一整个下午的事。）"
    jump d5_corridor_warning


# ============================================================
# [PASSAGE] d5_corridor_warning（新增段）
#   原作位置：第七章 §2（L5671-5760）麦卡托走廊遭遇
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_hall
#   备注　　：「日本第一号侦探」/「你最好注意一下双胞胎」
# ============================================================
label d5_corridor_warning:
    $ play_bg("d5_corridor_warning")
    scene bg_hall with dissolve
    "我正要回三楼自己的房间——不走运，竟和麦卡托擦肩而过。"
    # [批 3] 走廊遭遇：makkato_01 基准对话姿势 @left
    #   ⚠️ 登场「走近序列 CG」外发生成中——此处走廊对谈用 01 基准，CG 落位后再议重复取舍
    show expression spr_fit_alpha("spr_makkato_01") as spr_makkato at sprite_left
    $ renpy.music.play("audio/voice/makkato/makkato_010.ogg", channel="voice", loop=False)
    makkato "哟，是香月君啊。"
    "（早在错身前离得还远的时候，他就该认出我了。他的表情告诉我，一切尽在他的掌握之中。）"
    show expression spr_fit_alpha("spr_makkato_01_mk") as spr_makkato at sprite_left
    $ renpy.music.play("audio/voice/makkato/makkato_011.ogg", channel="voice", loop=False)
    makkato "听说木更津君已经跑了。临阵脱逃可不太光彩啊。"
    "我无视他的话，刚要迈步，他就以挑衅的口吻说道——"
    $ renpy.music.play("audio/voice/makkato/makkato_012.ogg", channel="voice", loop=False)
    makkato "到头来，他也只能是日本的第二号侦探了。"
    kozuki "第一号是谁？"
    "我不由自主地问。麦卡托吹了一声口哨，用拇指指了指自己。"
    kozuki "挺有自信的嘛。"
    $ renpy.music.play("audio/voice/makkato/makkato_013.ogg", channel="voice", loop=False)
    makkato "也是。木更津君被人折腾得那么惨，当不了头号也是理所当然的吧。"
    kozuki "对了，麦卡托先生，你是怎么回事？你的委托人好像已经不存在了。"
    "我竭尽全力挖苦他，哪知他似乎根本没意识到话中的微妙语义。"
    # [批 6] _co 困惑差分：「没意识到微妙语义」
    show expression spr_fit_alpha("spr_makkato_01_co") as spr_makkato at sprite_left
    $ renpy.music.play("audio/voice/makkato/makkato_014.ogg", channel="voice", loop=False)
    makkato "对你们来说不也一样？不劳你操心，我已经和菅彦先生沟通好了。"
    kozuki "菅彦先生吗……"
    "（那个菅彦竟然……不过，弃委托人于不顾、背信弃义躲进山里的毕竟是木更津。菅彦现在怕是有根稻草就想抓。）"
    $ renpy.music.play("audio/voice/makkato/makkato_015.ogg", channel="voice", loop=False)
    makkato "香月君，接下来你有何打算？你总不至于一直在这里等木更津君回来吧。"
    "（被他说中了。但这并非我留下的唯一理由——我必须履行和菅彦的约定，还得跟夕颜一起去湖边。）"
    $ renpy.music.play("audio/voice/makkato/makkato_016.ogg", channel="voice", loop=False)
    makkato "你这个人很古板啊。我倒是和你有些共鸣。"
    kozuki "很遗憾，我对你却没有任何感觉。"
    # 2026-09-15 逐句级补写（原作 L5734-5738）：主角尾随问句 → 麦卡托答 "用不着这么上火"
    kozuki "你还有什么事……"
    $ renpy.music.play("audio/voice/makkato/makkato_017.ogg", channel="voice", loop=False)
    makkato "用不着这么上火吧。我的房间好像就在你隔壁——所以我们不如友好相处吧。常言说得好，「大树底下好乘凉」嘛。"
    "伴随着一阵大笑，麦卡托消逝在邻屋的门内。不料，很快他又伸出头。"
    $ renpy.music.play("audio/voice/makkato/makkato_018.ogg", channel="voice", loop=False)
    makkato "我只提醒你一点。你最好注意一下双胞胎。"
    # [R29] 双胞胎的提醒
    $ add_clue("R29", title="双胞胎的提醒", text="麦卡托说过，让我们注意那对双胞胎。", category="R")
    "话音过后，便是关门的声音。"
    # [表情差分·2026-10-24] 城崎 _su 惊讶：「双胞……胎？」（277 bg_hall 场景重置后补挂）
    show expression spr_fit_alpha("spr_kozuki_01_su") as spr_kozuki at sprite_left
    kozuki "双胞……胎？"
    "（是指加奈绘和万里绘吗？她俩究竟有着什么样的意义呢？）"
    "（诚然，孪生子的存在迄今为止都是一个盲点。但我无从判断是否该按字面理解。）"
    # [观察型回响] 只有初登场你就留了心，这句警告才会印证你的眼力。
    #   你的怀疑不是多疑，是侦探的直觉——这外人果然知道得太多。
    if getattr(store, "suspected_makkato", False):
        "（我第一天见他就觉得——这人不像个普通的外人。）"
        "（果然。嘴上调儿郎当，可说出来的话，倒总像踩在点子上。）"
        # [行动系统 P1 · 2026-10-10] 初登场留心眼＝行动②找人（观察型互动）
        #   ⛔ 文案第一人称叙事化，无层名/机制词（C4）；⛔ 不提示通向哪个结局
        $ act_record("d5_watch_makkato", "talk", "d5", "d5_corridor_warning",
                     choice="suspected_makkato",
                     text="（我第一天见他就留了心——这人不像个普通的外人。）",
                     flag="L5_ACT_WATCH_MAKKATO")
    # ══════════════════════════════════════════════════════════════
    # [层2 累积剧情 A · 2026-10-10] 探索行动 ≥3 → 木更津注意到你一直在跑现场
    #   范式照抄本文件 L307 suspected_makkato（getattr(store,...) 风格，零新机制）
    #   ⛔ 四不：文案第一人称/无层名/无机制词；⛔ C17：不提示「你还漏了什么」
    # ══════════════════════════════════════════════════════════════
    if act_count() >= 3:
        # 🔴 2026-10-10 风格修正：「我想起」违 Q-I 香月独白白名单（§5.3-1 反思类）
        #    ⇒ 改现象层陈述（无主语状态，符合 §5.2 白名单）
        "（走回房间的路上。这几天去过的地方，一处处都还在眼皮底下。）"
        "（门厅、肖像廊、储藏室、湖心……一处处都还留在眼皮底下。）"
    # ══════════════════════════════════════════════════════════════
    # [分支回响 · 2026-10-10] 你在 D4 雪夜／D5 那半天的选择，麦卡托记着
    #   ⭐ 主人提出「分支之后的剧情」——此前这 3 个分支是「选完就忘」
    #   ⭐ 麦卡托是「什么都知道的人」⇒ 由他回响最自然（⛔ 不是所有人都记得）
    #   ⛔ 纪律：不判对错（无褒贬）／不剧透／无数字（C3）／⛔ 不留假钩子（35dk）
    # ══════════════════════════════════════════════════════════════
    # [回响BEG]
    if getattr(store, "d4_snow_path", None) == "follow":
        makkato "昨晚那场雪，你追出去了吧。"
        "（我没有回答。）"
        makkato "雪夜走山路，可不是什么聪明事啊。"
        makkato "不过你要是真走丢了，我倒少了个说话的人哪。"
    elif getattr(store, "d4_snow_path", None) == "stay":
        makkato "木更津君走的那晚，你留在城里了吧。"
        "（我还是没有回答。）"
        makkato "挺稳当的嘛。可惜稳当的人，往往看不到热闹。"
    if getattr(store, "d5_branch_path", None) == "lake":
        makkato "听说你去湖边了。"
        makkato "湖心那条船，你盯了半天，看出什么名堂没有啊？"
    elif getattr(store, "d5_branch_path", None) == "tail":
        makkato "我上楼那会儿，你跟在我后头吧。"
        makkato "可惜啊，我走得快了一点。"
    elif getattr(store, "d5_branch_path", None) == "wait":
        makkato "你在玄关站了很久吧。"
        makkato "什么也不做，就那么等着——这种事，得有点闲工夫才做得出来啊。"
    if getattr(store, "d5_sunset_path", None) == "lake":
        "（他往窗外瞟了一眼。）"
        makkato "夕颜小姐让你等太阳落山，你没等住吧。"
        makkato "……等不住的人哪，多半不是没耐心，是心里没底。"
    elif getattr(store, "d5_sunset_path", None) in ("corridor", "room"):
        makkato "等了一下午？真有闲工夫啊。"
        makkato "你这人，还真是老实得没救了啊。"
    # [回响END]
    # ══════════════════════════════════════════════════════════════
    # [NPC 台词差分 · 2026-10-10] 麦卡托评论你的**调查方式**
    #   ⭐ 这是「调查风格两轴」的可见后果——玩家感到「我的玩法被记住了」
    #   ⛔ 纪律：不判对错（无褒贬）／不剧透／不改判定链／⛔ 无数字（C3）
    # ══════════════════════════════════════════════════════════════
    if style_active_level() == 1:
        makkato "你问得太多了，香月君。"
        makkato "问得多的人哪，最后往往要自己回答。"
    elif style_active_level() == -1:
        makkato "你几乎不问。"
        makkato "……有意思。听得多的人嘛，通常比问得多的人更早明白。"
    if style_warm_level() == 1:
        # 🔴 2026-10-10 主人基调修正：麦卡托不该「夸」——他的这句要带刺
        makkato "还有——你把他们都当人看。"
        makkato "……在这种地方啊，这算不上优点。"
    elif style_warm_level() == -1:
        makkato "你把他们都当线索看。"
        makkato "省事啊。不过省事的人，常常也会漏掉点东西。"
    # [U97] 麦卡托的警告（未解之物·无声写入——警告动机零回收，不坐实共犯/知情/演戏）
    $ add_clue("U97", title="麦卡托的警告", text="麦卡托提醒香月：「你最好注意一下双胞胎。」事后得知，他说这话时早已撞见湖心的无头尸，却未报警。被追问为何警告，他只答「因为我麦卡托是天才嘛」。警告的依据，原作再未交代。", category="U", silent=True)
    jump ch2_twins


# ============================================================
# [PASSAGE] ch2_twins
#   原作位置：第七章 §2（L5761-5831）日纱报双胞胎失踪
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_room
#   备注　　：德墨忒尔之喻 / 麦卡托「想看的话，去看一眼也行」
# ============================================================
label ch2_twins:
    $ play_bg("ch2_twins")
    $ unlock_music("wind")
    $ unlock_music("bgm_twins_creepy")
    scene bg_room with dissolve
    "日纱吵嚷着说加奈绘和万里绘不见了，是这一天傍晚四点过后的事。"
    "当时我正在欣赏从菅彦那儿借来的 CD——梅德韦杰夫的《イマカガミ》。日纱突然面无人色地闯了进来。"
    # [批 3] 双胞胎失踪段（失踪者不在场不铺）：日纱 @right 慌乱
    show expression spr_fit_alpha("spr_hiasa_01") as spr_hiasa at sprite_right
    # [批 6] hiasa _su 惊讶差分：「您、您见到她们了吗」——慌乱失态
    show expression spr_fit_alpha("spr_hiasa_01_su") as spr_hiasa at sprite_right
    hisae "万里绘小姐和加奈绘小姐……您、您见到她们了吗？！"
    # [态度回响·刀] 只有 d2 你对她们挥过手，这一下才会在她们失踪时回来咬你。
    #   你对她们好过，所以那一下摆手才成了刀；你若当时转身就走，便没有这一下。
    if getattr(store, "waved_at_twins", False):
        "（前天，我朝那两个孩子挥了挥手。她们也怯生生地朝我摆了摆手。）"
        "（……那一下摆手。）"
    show expression spr_fit_alpha("spr_sugihiko_01_ne") as spr_sugihiko at sprite_left
    sugihiko "日纱婆婆，你跟香月君说也没用。我们得先把人找到再说。"
    "如今已是族中最年长的菅彦，摆出威严的架子劝导日纱。他的身边站着一脸不安的雾绘。"
    # [批 6] hiasa _sa 悲伤差分：「我好恨啊……而且可能已经……」
    show expression spr_fit_alpha("spr_hiasa_01_sa") as spr_hiasa at sprite_right
    hisae "可是，我好恨啊……而且可能已经……"
    "（语至末尾已不成句。日纱的模样，让人觉得她就像女儿被掳走的德墨忒尔。）"
    sugihiko "现在不是说这种话的时候！——香月先生，能否也一起来帮忙寻找？"
    kozuki "当然。不过，你的那位麦卡托君呢？"
    "听到麦卡托的名字，菅彦反倒苦起了一张脸。"
    sugihiko "他不在他的房间里。"
    kozuki "不在？三十分钟前我还看到他进了屋。"
    # [批 3] 麦卡托现身 @center（三槽：菅彦/麦卡托/日纱）
    show expression spr_fit_alpha("spr_makkato_01") as spr_makkato at sprite_center
    $ renpy.music.play("audio/voice/makkato/makkato_019.ogg", channel="voice", loop=False)
    makkato "是说我吗？我就在这里啊。"
    "麦卡托来得真是时候。（他多半是在门外偷听，寻找现身的最佳时机吧。）"
    # 2026-09-15 孤儿 CG 接回：雾绘×麦卡托会面（cg_kirihe_makkato_19_meeting，方案 B crimson）
    #   麦卡托现身、将雾绘收进视野的对质时刻——mitsue 在现场
    #   2026-09-18 主人裁定：角色 CG 不做闪回——麦卡托现身应答段在 CG 上推进，
    #   玩家可一直细看；环视众人后才切回 bg_room 重上立绘。
    scene frame_cg_kirihe_makkato_19_meeting with dissolve
    $ unlock_cg("cg_kirihe_makkato_19_meeting")
    sugihiko "啊啊，麦卡托先生！你到底……"
    $ renpy.music.play("audio/voice/makkato/makkato_020.ogg", channel="voice", loop=False)
    makkato "香月君的话我过后再听吧。我非常清楚现在的情况，而且也已经对这个问题备好了答案。"
    kozuki "你知道？"
    "麦卡托没有明确回答。他感受着众人的视线，环视一圈后只说了一句话——"
    $ renpy.music.play("audio/voice/makkato/makkato_021.ogg", channel="voice", loop=False)
    makkato "菅彦先生和香月君请随我来。"
    hisae "我呢？为什么不叫上我……"
    "（日纱应当明白麦卡托话中的意思。然而，正因为如此，她反而必须抗争到底。）"
    # 2026-09-18 增订：会面 CG 覆盖至日纱抗议收束，切回 bg_room 重上三立绘后
    #   恢复差分立绘演出。
    scene bg_room with dissolve
    # [批 3 · 纪律 #9] CG 插播 scene 清立绘——回切重上屏（菅彦/麦卡托/日纱）
    show expression spr_fit_alpha("spr_sugihiko_01_ne") as spr_sugihiko at sprite_left
    show expression spr_fit_alpha("spr_makkato_01") as spr_makkato at sprite_center
    show expression spr_fit_alpha("spr_hiasa_01") as spr_hiasa at sprite_right
    # [批 6] _de 坚定差分：「想看的话，去看一眼也无妨」
    show expression spr_fit_alpha("spr_makkato_01_de") as spr_makkato at sprite_center
    $ renpy.music.play("audio/voice/makkato/makkato_022.ogg", channel="voice", loop=False)
    makkato "想看的话，去看一眼也行。"
    # [表情差分] hiasa _fe 恐惧：被「去看一眼也行」击垮，瞳孔圆睁、摇摇欲坠
    show expression spr_fit_alpha("spr_hiasa_01_fe") as spr_hiasa at sprite_right
    "这致命的一击使日纱宛如患了贫血症，晃晃悠悠地向后坐倒下来。"
    "（木更津绝不会说出这种冷酷的话。这还不如直接拒绝来得体贴。）"
    # [表情差分·2026-10-24] 城崎 _an 愤怒：「你怎么能说这样的话！」
    show expression spr_fit_alpha("spr_kozuki_01_an") as spr_kozuki at sprite_left
    kozuki "你怎么能说这样的话！"
    "然而麦卡托满不在乎地用手指摩挲帽檐。对他来说，日纱的情感与尘土无异吧。"
    # 2026-09-20 孤儿 CG 接回：白衣女子（cg_kirihe_17_gallows_stand）
    #   画面实为雾绘独自在房间内，非绞刑架——标题已更正为"白衣女子"
    #   挂点：麦卡托冷酷段落后，众人默然之际，雾绘的孤影
    #   2026-09-20 主人裁定：补写 unlock_cg，画廊正常解锁
    scene frame_cg_kirihe_17_gallows_stand with dissolve
    $ unlock_cg("cg_kirihe_17_gallows_stand")
    # 2026-09-15 CG 挂点 · 批 3-G8：麦卡托冷酷情绪高点（frame_cg_makkato_02_at_ash，方案 B ash）
    #   挂点依据：日纱被贬后麦卡托「满不在乎地摩挲帽檐」——冷酷标志动作；ash 色调呼应灰暗走廊。
    #   恢复背景 bg_room（L244 前置 scene）。
    #   2026-09-18 主人裁定：角色 CG 不做闪回——日纱呜咽与麦卡托出发段在 CG 上
    #   推进，玩家可一直细看；增订：覆盖至交代日纱段（麦卡托离开动作句收束），
    #   直接 jump 下一场景（ch2_lake_invite 自带 scene）。
    scene frame_cg_makkato_02_at_ash with dissolve
    $ unlock_cg("cg_makkato_02")
    hisae "呜……呜……"
    "伴随着从喉咙深处挤出的呜咽声，日纱颓然地低下头，任由额发遮住了她的脸。"
    $ renpy.music.play("audio/voice/makkato/makkato_023.ogg", channel="voice", loop=False)
    makkato "我们这就出发吧。"
    "麦卡托无情地发号施令，一抖披风，迈步沿走廊行去。"
    kozuki "雾绘小姐，日纱婆婆就交给你了。"
    "我和菅彦紧紧跟随在麦卡托身后。"
    jump ch2_lake_invite


# ============================================================
# [PASSAGE] ch2_lake_invite
#   原作位置：第七章 §3（L5833-5870）穿庭赴湖·2号船映入眼帘
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_lake
# ============================================================
label ch2_lake_invite:
    $ play_bg("ch2_lake_invite")
    $ unlock_music("wind")
    $ unlock_music("bgm_lake")
    scene bg_garden with dissolve
    "麦卡托经中庭来到了外庭。他也不告知具体地点，只顾踏着落叶不断向前走去。"
    "不久，四周已不再全是盆栽，开始有野生的乔木稀稀落落地夹杂进来。"
    "（不会被麦卡托抓去吃掉吧……我心里有点不安。）"
    scene bg_lake_panorama_dawn_fog_3d with dissolve  # 3D资产A07：湖畔晨雾·全景纵深版
    # d5 湖心雾霭视频（P1）
    #   特效：浓雾（湖面弥漫感）
    # ⛔ 2026-10-15 vfx 接线清理：原 $ vfx_fog_on(alpha=0.28)——挂在全屏视频/movie 之前＝movie_cutscene 独立渲染、视频期间粒子不存在 ⇒ 从未显示；视频画面自带氛围。1:1 保行号零漂移（判据：看板 §五百三十九）
    $ i2v_cutscene("d5_lake_mist", "movie/d5_lake_mist.webm")
    # ⛔ 2026-10-15 vfx 接线清理：原 $ vfx_fog_off()——视频包裹死对收束，同上撤除
    scene bg_lake with dissolve
    # 🔴 2026-10-20 插入 015 后 vfx 挂点必须后移：本段原为「scene bg_lake → vfx_fog_on」，
    #   插入 015 的 scene/unlock/pause 后再落原 vfx 会被紧随的 scene 清层（＝从未显示）。
    #   ⇒ 直接把 VFX 挂到 015 归还 bg_lake 之后（挂点唯一、语义不变：湖心水面薄雾）。
    #   （check_vfx_wiring 实证：on@510 紧邻 scene ⇒ REAL 违规；本修法消除该违规。）
    # [2026-10-20 启用素材] 015→cg_lake_fog_boat：雾锁湖面·远山倒影·湖心一叶点灯小舟
    #   （原 cjk_cg_015，零引用落盘备用素材；=bg_lake 的 CG 级增强，⛔ 无人物、无剧透）
    scene cg_lake_fog_boat with dissolve
    $ unlock_cg("cg_lake_fog_boat")
    pause 1.0
    scene bg_lake with dissolve
    $ vfx_fog_on(alpha=0.18)  # 特效 P1-12：湖心水面雾——风停了，薄雾浮于水面
    "在前头带路的麦卡托突然停下脚步。小径在此处豁然开朗，眼前现出了一个大湖。"
    "微波不澜、如镜子一般的水面，倒映着周围山峦的影子。风停了。"
    scene cg_p2_atmo_08_lake_mirror with dissolve
    $ unlock_cg("cg_p2_atmo_08_lake_mirror")
    $ vfx_fog_on(alpha=0.18)  # 🔴 2026-10-14 bug 修复：P1-12 雾被 512 `scene` 清层，此处补挂（lake mirror 定格段保留薄雾）
    pause 0.8
    scene bg_lake with dissolve
    $ vfx_fog_on(alpha=0.18)  # 🔴 同上：514 换场清层后补挂（雾延续至 536 收束）
    kozuki "在湖里？"
    "麦卡托一指湖的中央。"
    $ renpy.music.play("audio/voice/makkato/makkato_024.ogg", channel="voice", loop=False)
    makkato "那个。"
    "水面上漂浮着一艘小船。木制的船身被涂成了白色，船头上写着蓝色的「2号」。"
    sugihiko "里面是……"
    "菅彦茫然地望向那边。（那小船中盛放着尸体？难道是要在这静谧的山岭中施行水葬？）"
    "小船犹如死亡一般纹丝不动。"
    $ renpy.music.play("audio/voice/makkato/makkato_025.ogg", channel="voice", loop=False)
    makkato "是的。"
    kozuki "你为什么会知道……"
    $ renpy.music.play("audio/voice/makkato/makkato_026.ogg", channel="voice", loop=False)
    makkato "因为刚才我来看过。"
    "这回答合理之极，同时也残忍无比——他竟任由尸体在船中，回了宅邸。"
    kozuki "为什么没去管它？"
    "我严厉地瞪视他。然而麦卡托的表情就像看到了一个傻瓜似的。"
    $ renpy.music.play("audio/voice/makkato/makkato_027.ogg", channel="voice", loop=False)
    makkato "在警察来之前，不是必须要保持好现场的吗？"
    "我无言以对。"
    kozuki "……总之，先看看船里的情况吧。菅彦先生，拜托你去联系警部。"
    "菅彦呆呆地凝望着小船，仿佛在看一场电影。被我再叫一声，他才回过神来，从来时的路回去了。"
    $ vfx_fog_off()         # 特效 P1-12 收束：湖心段结束，雾散
    jump ch2_lake_scene


# ============================================================
# [PASSAGE] ch2_lake_scene
#   原作位置：第七章 §3（L5871-5960）湖心近看·双胞胎无头尸
#   演出层　：CG ｜ 现场（死亡现场）
#   素材　　：cg_lake_boat_scene（2026-09-19 换横向全屏新图；旧 `cg_lake_boat` 窄图保留给 CG 回廊）
#   产出　　：H11
#   备注　　：西瓜滚动声 / 赤色春衫 / 「是我让船漂到那里去的」
# ============================================================
label ch2_lake_scene:
    # [时间轴 U11] 案④ 双胞胎（第5天 · 13:30-14:30 昼）── F.5 明线「与夕颜在咖啡馆」＝
    #   不在场证明为真（他确实在咖啡馆，提前布置好）；案发时段香月动线空白，当夜在馆（归来）。
    $ add_timeline_mark(5, 0, False)
    $ add_timeline_mark(5, 1, True)
    "[DARK_LINES['BLANK_10']]"
    $ unit2d_reveal_unit(5)  # 22.3 矩阵：U-5 共犯可行性解锁
    # [U18] 湖上的沉默（未解之物·无声写入——双胞胎遇害窗口，香月动线无第二证人，与 U11-U17 同构）
    $ add_clue("U18", title="湖上的沉默", text="双胞胎遇害的那一小时里，香月的动线没有任何第二位证人。", category="U", silent=True)
    $ play_bg("ch2_lake_scene")
    $ unlock_music("water")
    $ unlock_music("bgm_death_quiet")
    scene cg_lake_boat_scene with dissolve

    $ unlock_cg("cg_lake_boat_scene")
    # 2026-09-15 逐句级补写（原作 L5896-5904）：上船前对话——双胞胎确认 + 麦卡托自嘲
    kozuki "船里的真是那对双胞胎吗？"
    "此时麦卡托已在向码头走去。"
    $ renpy.music.play("audio/voice/makkato/makkato_028.ogg", channel="voice", loop=False)
    makkato "我这个人看起来是不是很靠不住啊。当然是啦。"
    # [御神乐借鉴 #1 · c3 版 · 2026-10-10] fake 句也插 menu（候选≠重点，扣错静默＋消耗段预算）
    #   "我这个人看起来是不是很靠不住啊"＝麦卡托自嘲（真·无关）——玩家扣它=静默（#9 试错即推理）。
    #   🔴 Bug#43 修正：fake 在缆绳命中**之前**——玩家扣错（预算 1/1 用尽）→ 错过缆绳 U135。
    menu:
        "（『靠不住』……这句。）" if trigger_available("d5_lake"):
            $ _tr_s = use_trigger_on_line("d5_lake", "t_selfdep")
            if not _tr_s[0]:
                pass  # fake 静默——零提示零指责
        "（继续听。）":
            pass
    "这个「当然」颇令人怀疑……"
    "我们坐进了系在码头上的三号船。麦卡托径直去了船头，于是我自然而然地拿起了桨。"
    # [H46] 三艘船（U-5·C.1b 可选；新解来源）—— 现象
    $ add_clue("H46", title="三艘船", text="船有三艘：一号船有破洞无法使用，尸体在二号船；香月与麦卡托乘三号船。", category="H")
    "到湖中心看似很近，实则距离不短，粗略估计有五十米。"
    # [伪解答投放 U5-E2] 划船往返说（湖心）· 玩家提交→现象层驳回
    #   驳回＝现象（船此刻仍在湖心漂着——凶手若是划来的，又是不着痕迹地怎么回去的）
    #   ⛔ 时序：置于麦卡托「是我让船漂到那里去的」之前——玩家此刻尚不知放船者是侦探
    menu:
        "（凶手把船划到湖心，行凶之后再划回去——）"
        "（多半是这样？）":
            "（……不对。这艘船到现在还漂在湖心。）"
            "（若是凶手划来的，他又是不着痕迹地怎么回去的？）"
        "（先放一边。）":
            "（……想不出。先看看船里吧。）"
    kozuki "你是坐小船去确认的？"
    "麦卡托摇头。"
    $ renpy.music.play("audio/voice/makkato/makkato_029.ogg", channel="voice", loop=False)
    makkato "不是。是我让船漂到那里去的。"
    kozuki "你为什么要这么做？"
    $ renpy.music.play("audio/voice/makkato/makkato_030.ogg", channel="voice", loop=False)
    # [P1-3 对话框文字层异变 · 首挂] 二周目重访湖船场景：麦卡托这句"不让凶手改变主意"
    #   在玩家已知其身份后反讽极强——涂黑 2.0 秒后恢复原文，一周目幂等跳过
    $ start_text_glitch("████████████████████████", 2.0)
    makkato "为了不让凶手改变主意啊。最初船是绑在码头上的。"
    # 快进或提前点过此句时，say 屏计时器可能没执行；不要把涂黑带到下一句。
    $ end_text_glitch()
    # [H47] 麦卡托让船漂到湖心（U-5·C.1b 可选；否掉「凶手延迟发现」解）
    $ add_clue("H47", title="漂走的船", text="船最初绑在码头上——是麦卡托让它漂到湖心，为了不让凶手改变主意。", category="H")
    # [御神乐借鉴 #1 · 2026-10-10] 对话即时扣扳机（d5 湖心段）："最初船是绑在码头上的"句
    #   命中深挖（缆绳被先解松·现象层 U135）/ 未中静默。⛔ 归因（谁先解松）留玩家。
    menu:
        "（『最初船是绑在码头上的』……这句。）" if trigger_available("d5_lake"):
            $ _tr5 = use_trigger_on_line("d5_lake", "t_blood")
            if not _tr5[0]:
                pass
        "（继续听。）":
            pass
    "（天才是常人无法理解的。狂人亦然。麦卡托是天才还是狂人尚无法判断——感情上我认为是后者。）"
    "划到二号船近旁后，我看见里面似乎躺着什么。渐渐地，宛如雾霭慢慢散去一般，看得越来越真切了。"
    "一股想就此返回的冲动攫住了我。"
    kozuki "果然……头还是被斩下来了吗？"
    $ renpy.music.play("audio/voice/makkato/makkato_031.ogg", channel="voice", loop=False)
    makkato "看了不就知道了吗？"
    "「铿……」木与木相碰发出一声轻响。这边的船头撞上了二号小船。"
    "二号船顺势左右摇晃起来。"
    "咕噜。咕噜。"
    "（像西瓜滚来滚去的声音。然而现在是冬天，并非西瓜上市的季节。这么说……）"
    "（我不愿再想下去了。）"
    "小船中滚落着身穿赤色春衫的胴体。白皙纤细的手臂从袖口伸出，仿佛没有了头的日本人偶。"
    "蝶舞其上的牡丹花，被颈项流出的鲜血染红了。"
    $ play_sfx("blood_splash")
    # [H45] 双胞胎赤色春衫·日本人偶（U-5·C.1b）—— 现象（U-5 现象层此前几乎为空）
    $ add_clue("H45", title="赤色春衫", text="双胞胎二人皆穿赤色春衫，仿佛没有了头的日本人偶；牡丹花被颈项流出的鲜血染红。", category="H")
    "有两具……完全相同的两具。"
    kozuki "……太惨了。"
    "我刚想触摸尸体，被麦卡托拦住。"
    $ renpy.music.play("audio/voice/makkato/makkato_032.ogg", channel="voice", loop=False)
    makkato "我们回去吧。"
    "无论何等地冷酷，我感到麦卡托的话毕竟是正确的。"
    kozuki "你说她们究竟做了什么？为什么会变成这样呢？"
    $ renpy.music.play("audio/voice/makkato/makkato_033.ogg", channel="voice", loop=False)
    makkato "因为她们什么也没做啊。"
    "（满不在乎地大放厥词的麦卡托令人厌恶。同时，我还憎恨什么也做不了的自己。）"
    # [H11] 双胞胎在湖心小船上被一同斩首
    $ add_clue("H11", title="湖心的小船", text="万里绘与加奈绘在湖心的 2 号小船上，被一同斩首。身穿赤色春衫的两具胴体完全相同。", category="H")
    # [free_mode 勘验屏] 二号船现场自由查看（无物证、不集齐、点「离开」继续）
    # [层1 · 2026-10-10] 「第 2 次起」（⛔ 不重复 L672 既有旁白）
    if act_note_visit("d5_visit_lakeboat") >= 2:
        "（船还在原处。风把水面推得比上次碎。）"
    call play_investigation("lake_boat")
    jump ch2_lake_boat


# ============================================================
# [PASSAGE] ch2_lake_boat
#   原作位置：第七章 §3（L5961-6037）警部到场·日纱无法辨认·锦书
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_lake
#   产出　　：R17
#   备注　　：1:30-2:30 / 锦书「2点」「秘密」（左手拙劣字迹）
# ============================================================
label ch2_lake_boat:
    $ play_bg("ch2_lake_boat")
    $ unlock_music("wind")
    $ unlock_music("bgm_lake")
    scene bg_lake_boat_number2_3d with dissolve  # 3D资产A07：湖畔晨雾·船景版
    $ play_sfx("water")
    "几小时后，警部等人赶到了。尸体，以及蜂拥至尸体旁的鉴识人员。"
    "（不知已见过多少次的场景，又在这湖畔重演了。）"
    # [批 6] ch2_lake_boat 补铺：horii @left（现场报告）、tsujimura @right、hiasa @center
    show expression spr_fit_alpha("spr_horii_01_ne") as spr_horii at sprite_left
    show expression spr_fit_alpha("spr_tsujimura_01_ne") as spr_tsujimura at sprite_right
    show expression spr_fit_alpha("spr_hiasa_01_ne") as spr_hiasa at sprite_center
    horii "时间是下午一点半至二点半之间。"
    "检视过尸体的堀井刑警报告说。尚未判明哪具是加奈绘，哪具是万里绘。"
    horii "从船里残留的血量来看，两人应该都是在这里被斩首的。"
    tsujimura "日纱婆婆，你能分清万里绘小姐和加奈绘小姐吗？"
    "家政妇摇头。"
    "（死人的脸看起来总与生前大相径庭，更何况是辨认双胞胎。就连抚养者日纱，也只能做出含糊不清的回答。）"
    "（这一点深深地伤害了日纱。）"
    tsujimura "两人没有什么外表上的差异吗？"
    hisae "……是的。"
    "说完，家政妇便掩面而泣。呜咽声在山间久久回荡。"
    # [表情差分] hiasa _sa 悲伤：连抚养者都分不清双胞胎，掩面而泣
    show expression spr_fit_alpha("spr_hiasa_01_sa") as spr_hiasa at sprite_center
    # [U01] 痛哭过度（未解之物·无声写入——与 R17 同场景：R 挂「过当」、U 挂「未解」，双重读法）
    $ add_clue("U01", title="痛哭过度", text="日纱为双胞胎痛哭过度。", category="U", silent=True)
    # [R17] 日纱为双胞胎痛哭过度 + 连她也分不清二人
    $ add_clue("R17", title="过当的哭", text="日纱为那对双胞胎哭得失了态。而且连身为抚养者的她，也无法分清哪具是万里绘、哪具是加奈绘。", category="R")
    tsujimura "真是可怜啊。"
    "辻村望着日纱颓然的背影，小声嘀咕。（警部两年前失去了孩子。他对日纱的心情，可以说是感同身受吧。）"
    # [批 6] makkato_01_co 困惑差分：湖心现场——「哪个是加奈绘之类的，没什么意义吧」
    show expression spr_fit_alpha("spr_makkato_01_co") as spr_makkato at sprite_center
    $ renpy.music.play("audio/voice/makkato/makkato_034.ogg", channel="voice", loop=False)
    makkato "不过，哪个是加奈绘之类的，没有什么意义吧。她俩都是在同一时间、同一地点，被同一个凶手用同样的手法杀害的。说起来，她俩的身份也是同一性的。"
    # 2026-09-15 逐句级补写（原作 L6002）：心理句——麦卡托的话触怒警部
    "麦卡托的话似乎触怒了警部。"
    "警部瞪了对方一眼。"
    tsujimura "但这件事对日纱婆婆来说很重要。"
    horii "警部！袖兜里发现了这个！"
    "堀井递给辻村一张纸片——被放在其中一件春衫的袖口里。"
    horii "是锦书吧。"
    "纸上画着湖的简略示意图，码头附近有一个箭头，下方写着「2点」。右端写有「秘密」二字。字迹拙劣，多半是用左手写的。"
    # [H52] 锦书（物证·第 5 天双子现场；现象层口径见 D-34 裁定：湖图＋「2点」平假名 2じ＋「秘密」＋左手拙字）
    $ add_clue("H52", category="H")
    scene cg_ev_brocade_note with dissolve
    $ unlock_cg("cg_ev_brocade_note")
    pause 1.0
    # 🆕 A08 · 2026-10-13：3D 旋转观察（玩家主动 · 非分支：两选项同路继续）
    menu:
        "（凑近，细看这张锦书）":
            call evidence_rotate("cg_ev_brocade_note")
        "（继续）":
            pass
    # [伪解答投放 U5-F2] 便条＝双胞胎游戏说（「秘密」诱饵）· 内心提出→现象自驳
    #   驳回＝现象（示意图箭头直指码头＝案发地——指向死地的图不像玩笑）；「秘密」疑点保留不坐实
    "（「秘密」……字迹拙劣成这样，该不会是双胞胎之间的恶作剧吧？）"
    "（……不。图上的箭头直指码头——直指她们死去的地方。没有人会拿这种地方开玩笑。）"
    tsujimura "看起来是凶手写的。"
    $ renpy.music.play("audio/voice/makkato/makkato_035.ogg", channel="voice", loop=False)
    makkato "那对双胞胎是很容易约出来的吧。她们连怀疑都不懂。"
    tsujimura "也就是说，万里绘和加奈绘两点时被约到湖边来了。……太过分了，竟然利用双胞胎纯真的心灵作案。"
    "（看来辻村感到了从未有的愤怒。）"
    $ renpy.music.play("audio/voice/makkato/makkato_036.ogg", channel="voice", loop=False)
    makkato "凶手一边沉浸在这雄伟的风景中，一边斩下了两人的头吧。"
    "麦卡托环顾四周。太阳已向西落下一半，水面荡起了金色的波涛，宛如去往冥府的篝火。"
    # [自由调查窗 A′ · 2026-10-10] 出窗分叉（d5 湖心段尾）：
    #   窗内流（search_hub→search_lakeboat→jump ch2_lake_scene）：段尾跳回 search_hub，
    #     玩家在 hub 按 current_day=5 再选卡或「结束搜查」（静默滑回·D4）。
    #   主线流（ch2_d5_arrive 之后 jump ch2_lake_scene）：段尾走 jump ch2_lake_shore（d5 主线继续，零回归）。
    if in_investigation_window():
        jump search_hub
    jump ch2_lake_shore

# ============================================================
# [PASSAGE] search_lakeboat（自由调查窗 · d5 卡「湖船二号」重访入口 · 2026-10-10）
#   挂点：data/investigation_map.rpy d5/d6/d7 卡 "lakeboat" 的 jump_label
#   机制：jump 进 ch2_lake_scene 段（重读 d5 湖心近看双胞胎无头尸——H11/H46/U18），
#         段尾按 in_investigation_window() 分叉：窗内流→jump search_hub（再选或结束）；主线流→jump ch2_lake_shore。
#   ⛔ 零新投放：本 label 不 add_clue、不移动任何 Flag——纯"重看已读湖心现场"入口。
#   A′ 模型：earliest_day=5（d5 发现湖船后该地点首次可合理感知日）；d1-d4 窗内不可见（铁律 2/D2）。
#   ⚠️ 重访副作用：再放湖心 CG＋H11/H46/U18 再投（add_clue 幂等，collect 集合已含则不重入）；
#     无 U18 时间轴再标（add_timeline_mark 幂等）。
# ============================================================
label search_lakeboat:
    # [行动系统 P4 · 2026-10-10] 行动①探索：去湖船二号
    #   ⭐ 信任联动示例：反复去现场的人，木更津会记得（信任度 +3，⛔ 不显示数值 C3）
    #   ⚠️ 2026-10-14 口径订正：上面这行注释**与实现不符**。`trust_choice()`
    #      （systems/flags.rpy:271）**只认 `trust_kazuki`**（对叙述者香月的信任度），
    #      dict 的 key 不参与「信任谁」的路由 ⇒ 本行实际效果＝`trust_kazuki +5`。
    #      ⚠️ 「木更津记得玩家」这件事**裁定不做**（2026-10-14 主人裁定）：无状态无消费点；
    #      将来若要做＝单点后果另立规格，⛔ 非按角色信任轴（语义错位，见规格 §七·二）。
    #      数值侧：`trust` 参数是**符号杠杆**（±5 固定），+3 的 3 本身不被使用。
    $ act_record("d5_visit_lakeboat", "explore", "d5", "search_lakeboat",
                 choice="visit_lakeboat",
                 text="（我又去看了那条船。）",
                 flag="L5_ACT_VISIT_LAKEBOAT",
                 trust={"kisarazu": 3})
    $ play_bg("search_hub")   # 2026-10-07 修：原语义名无定义→静默无声；改 search_hub(=bgm_hub_ambient)
    $ unlock_music("bgm_hub_ambient")
    scene cg_lake_boat_scene with dissolve
    # 🔴 Bug#25 修复：原 jump ch2_lake_scene（完整主线段：湖心发现斩首 CG＋H11/H46/U18 台词＋
    #   麦卡托对话）——跨日重访会整段重放"发现双胞胎斩首"的首发演出，出戏。
    #   改为：简短过渡＋直接进勘验屏（湖船 free_mode 热点可点，B-1b 重读旁白 lb_mark/lb_blood），
    #   不重放发现演出。
    "（湖心的小船。船板上的血已经干涸发黑——它一直这么漂在湖心，没人动过。）"
    call play_investigation("lake_boat")
    # [探索A阶段 2026-10-23] 回汇分流：从地图走进来的回地图，否则照旧（原路径零变化）
    if estate_from_map:
        $ estate_from_map = False
        jump estate_map_loop
    if in_investigation_window():
        jump search_hub
    jump ch2_lake_shore


# ============================================================
# [PASSAGE] ch2_lake_shore
#   原作位置：第七章 §4（L6039-6105）回宅路上遇雾绘
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_hall
#   备注　　：「你是神明吗？」——雾绘的悲呼
# ============================================================
label ch2_lake_shore:
    $ play_bg("ch2_lake_shore")
    $ unlock_music("wind")
    $ unlock_music("bgm_journey")
    scene bg_hall with dissolve
    "回房间的路上，我遇见了雾绘。"
    "看她的表情像是要问些什么。她似乎还未被告知详情——想必是出于菅彦的顾虑，她被置身于事外了。"
    "我摇了摇头。"
    mitsue "……是这样啊。"
    "她平静地低语着，稍稍垂下头。"
    # [态度回响] 只有 d3 你在琴房说过"别累着"，她才认得出你。
    #   你曾是唯一一个问过她累不累的人——在她最孤的时候，这份记得会回来找你。
    if getattr(store, "cared_for_mitsue", False):
        "她抬眼看了我一下，像是认出了我——那个在琴房里叫她别累着的人。"
        # [C 档补景 c02] 三楼琴房·夜——回响闪回镜，⛔ 不新增事实
        scene bg_piano_room_night_c02 with dissolve
        "（三楼的琴房。谱架上摊着写得密密麻麻的乐稿，烛火只剩豆大一点。）"
        # [C 档剪影 R02] 同场景人影（⛔ 不入画廊，只正文上屏）
        scene cg_silhouette_piano_night_r02 with Dissolve(1.0)
        "（钢琴前坐着个人。手悬在琴键上，一直没有落下来。）"
        scene bg_hall with dissolve
        mitsue "……这宅子里，只有你问过我累不累。"
    mitsue "那姐妹俩就如天使一般，竟也……到底是谁……"
    "（我也同觉悲伤。不知为何，我确实有一种安心感，以为那对双胞胎不会出事。也许拉斐尔的天使，其实是我们杀死的。）"
    kozuki "对不起。我什么忙也没帮上。"
    mitsue "不，这也是命中注定的吧。"
    "（雾绘一瞬间显出不愿承认的模样——恐怕是她的感情跟不上理性的步伐。）"
    # [表情差分] mitsue _cg 咳嗽：说到「活得比寿命短」时气力不继——病弱档
    show expression spr_fit_alpha("spr_mitsue_01_cg") as spr_mitsue at sprite_center
    mitsue "把觉悟者留到最后，真是太残酷了。人可以活得比寿命短，所以才幸福，可是……"
    kozuki "是啊。……你真的已经认命了？"
    mitsue "欸？"
    "雾绘的身子猛地一震。"
    # [U98] 雾绘的觉悟（未解之物·无声写入——觉悟内容三读并存，不裁定）
    $ add_clue("U98", title="雾绘的觉悟", text="双胞胎死后，雾绘说：「不，这也是命中注定的吧。」又说「人可以活得比寿命短，所以才幸福」。可她自己面露不愿承认的神色，被问「你真的已经认命了？」时猛然一震。她究竟觉悟了什么，原作从未明示。", category="U", silent=True)
    kozuki "你的弃念，难道不是一种对恐惧的逃避吗？所谓的寻求神明，不过是在等待某人的出现吧。"
    mitsue "怎么会……"
    "雾绘端丽的面容化作了惊愕的表情。"
    kozuki "即使向彼岸寻求救助，结果也只会撞上现实这座墙，不是吗？"
    "雾绘凝视着我的脸。"
    mitsue "[[reverse]]你是神明吗？"
    "（这是发自内心的悲呼。）"
    "（现在的我，不具备足以回应的力量。我没有否认，但也无法表达肯定之意。）"
    # [表情差分] mitsue _cl 平静：认命后的静
    show expression spr_fit_alpha("spr_mitsue_01_cl") as spr_mitsue at sprite_center
    mitsue "……是这样啊。"
    "雾绘无力地垂下头。（结果我还是无法拯救她吗？也许我只是徒劳无益地打开了潘多拉的魔盒。）"
    kozuki "你要做什么？"
    mitsue "去教堂……"
    "（又要去弹奏巴赫的曲子吗。）"
    # [批 6] _04 楼梯平台抱肩：「露出了略显凄凉的神情，下楼」（替代原 ti 疲惫差分占位）
    show expression spr_fit_alpha("spr_mitsue_04") as spr_mitsue at sprite_center
    "雾绘露出了略显凄凉的神情，最终还是下楼去了。"
    jump ch2_hisae_grief


# ============================================================
# [PASSAGE] ch2_hisae_grief（v2 改用途：问讯室）
#   原作位置：第七章 §4（L6106-6260）问讯室·麦卡托主导
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_hall
#   备注　　：三人范围=菅彦/雾绘/夕颜；畝傍案上过二楼的只有雾绘
#             （label 名保留以兼容 audio_map；R17 已移至 ch2_lake_boat）
# ============================================================
label ch2_hisae_grief:
    $ play_bg("ch2_hisae_grief")
    $ unlock_music("bgm_suspense_piano")
    scene bg_hall with dissolve
    "我进屋时笔录已经结束。堀井刑警和往常一样在整理资料，辻村抱着脑袋——这是问讯没有收获时警部的惯常动作。"
    # [批 6] tsujimura_01_ne 基准：问讯室开场——警部抱头的「问讯无收获」惯常姿态
    show expression spr_fit_alpha("spr_tsujimura_01_ne") as spr_tsujimura at sprite_center
    "唯一不同的是，麦卡托把两腿跷在桌上，仰靠在本属于木更津的座位上。"
    $ renpy.music.play("audio/voice/makkato/makkato_037.ogg", channel="voice", loop=False)
    makkato "嗨，香月君。你来得好晚啊。"
    "（警部用饱含愤怒的眼睛看着麦卡托。这两位果然不太投缘。）"
    kozuki "好了，情况如何？"
    $ renpy.music.play("audio/voice/makkato/makkato_038.ogg", channel="voice", loop=False)
    makkato "自日纱把午饭端去以后，就没人见过她俩的去向。"
    kozuki "这么说，中午过后就已经……"
    $ renpy.music.play("audio/voice/makkato/makkato_039.ogg", channel="voice", loop=False)
    makkato "谁知道呢。"
    kozuki "可是，为什么要杀万里绘和加奈绘？如果以遗产为目的，杀死双胞胎是毫无意义的。"
    $ renpy.music.play("audio/voice/makkato/makkato_040.ogg", channel="voice", loop=False)
    makkato "她们很碍手碍脚吧。而且，木更津君不也说过吗，有别的动机。"
    "麦卡托无视警部的存在，只顾自己往下说。他已彻底成为这个房间的主导者。"
    kozuki "对了，你怎么会知道船里有尸体？还有，你为什么说要注意双胞胎？"
    $ renpy.music.play("audio/voice/makkato/makkato_041.ogg", channel="voice", loop=False)
    makkato "哈哈，很简单啊。因为我麦卡托是天才嘛。"
    tsujimura "怎么回事？你总不会是预言家吧。"
    "从警部的喉咙深处憋出了一声低吼。"
    $ renpy.music.play("audio/voice/makkato/makkato_042.ogg", channel="voice", loop=False)
    makkato "下午来这里之前我去湖边散过步，碰巧在那里撞见了那对可爱的无头尸。"
    # [H56] 迟了两个钟头
    $ add_clue("H56", title="迟了两个钟头", text="麦卡托说，来之前他去湖边散过步。那对无头的双胞胎，他两点过后就看见了。", category="H")
    tsujimura "原来你早就知道啊！是什么时候？"
    $ renpy.music.play("audio/voice/makkato/makkato_043.ogg", channel="voice", loop=False)
    makkato "两点过后啦。我是觉得先来问候你们一声比较好嘛。反正早一点晚一点结果都是一样的。"
    "（这么说，他任由双胞胎的尸体在湖面上漂了两个小时之久？！）"
    "眼见警部就快压不住火，我连忙转换了话题。"
    kozuki "那么，天才的你已经有眉目了吗？"
    $ renpy.music.play("audio/voice/makkato/makkato_044.ogg", channel="voice", loop=False)
    makkato "是说凶手吗？别管什么眉目了，反正范围都已经限死了。剩下的就三个人——菅彦、雾绘和夕颜。"
    "（没错。凶手就是这三人中的某一个。）"
    $ renpy.music.play("audio/voice/makkato/makkato_045.ogg", channel="voice", loop=False)
    makkato "进而，畝傍被害时上过二楼的人，只有雾绘。"
    "我哑口无言。的确，按照排除法就只剩下雾绘了。"
    $ renpy.music.play("audio/voice/makkato/makkato_046.ogg", channel="voice", loop=False)
    makkato "这种解答估计连不顶事的破案组也想得出来。你们那位木更津君不也曾曰过吗，「这样是抓不到凶手的」。"
    # 2026-09-15 逐句级补写（原作 L6200-6202）：麦卡托轻佻口吻 + 转杖细节
    "麦卡托恢复了先前的轻佻口吻，也不看看这是什么场合，只顾转动手中的拐杖，发出一阵阵「霍霍」的破空声。"
    # [批 6] makkato_01_sm 微笑差分：轻佻口吻段收尾——「霍霍」转杖的从容讥诮
    show expression spr_fit_alpha("spr_makkato_01_sm") as spr_makkato at sprite_center
    tsujimura "是吗。那就请你早日抓到真凶吧。"
    "（我知道警部正在强压怒火。倘若我们几个不在场，恐怕警部早就一拳抡过去了。）"
    # [批 6] makkato_01_ti 疲惫差分：「不必慌乱」段末——冷眼旁观的淡然
    show expression spr_fit_alpha("spr_makkato_01_ti") as spr_makkato at sprite_center
    $ renpy.music.play("audio/voice/makkato/makkato_047.ogg", channel="voice", loop=False)
    makkato "不必慌乱。我来了以后才死了两个人对吧。木更津君从这里逃跑的时候都死了四个人了。轮到我这里，你们倒性急起来了。"
    "辻村默默地朝桌子砸了一拳。"
    jump d5_hint


# ============================================================
# [PASSAGE] d5_hint（新增段）
#   原作位置：第七章 §4（L6261-6330）走廊·麦卡托的提示
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_hall
#   备注　　：「你的视野要更开阔一点」/「只要有爱就去战斗吧」
# ============================================================
label d5_hint:
    $ play_bg("d5_hint")
    scene bg_hall with dissolve
    "我从后追上麦卡托。因为我想知道他的真实意图。"
    kozuki "你也太能挑衅了吧。"
    $ renpy.music.play("audio/voice/makkato/makkato_048.ogg", channel="voice", loop=False)
    makkato "很简单啊，因为我觉得很有趣。"
    kozuki "可能是我多管闲事——最后你会被揍的。"
    $ renpy.music.play("audio/voice/makkato/makkato_049.ogg", channel="voice", loop=False)
    makkato "被那个警部吗？凡人总是这样，很快就会让情感流露在外。"
    kozuki "警部生气是正常的。"
    $ renpy.music.play("audio/voice/makkato/makkato_050.ogg", channel="voice", loop=False)
    makkato "这跟我有什么关系？那些家伙啊，只要案子一破态度立马就变了。而且，木更津君不也一样吗？"
    kozuki "木更津和辻村警部一直是互相尊重的。"
    $ renpy.music.play("audio/voice/makkato/makkato_051.ogg", channel="voice", loop=False)
    makkato "沆瀣一气吗？挺不错的嘛。"
    "（他似乎老是故意提木更津的名字，欣赏我的反应。）"
    kozuki "你真的要来破这个案子？"
    $ renpy.music.play("audio/voice/makkato/makkato_052.ogg", channel="voice", loop=False)
    makkato "那是当然。木更津君办不成、而我麦卡托能办成的事多了去了。对了，你有没有下定决心当我的华生啊？"
    kozuki "没有。"
    "麦卡托装出惊讶的模样，然后用不带丝毫感情的声音低语道——"
    $ renpy.music.play("audio/voice/makkato/makkato_053.ogg", channel="voice", loop=False)
    makkato "这可真叫人吃惊。……原来如此。我越来越喜欢你了。作为奖赏，我就给你一个提示吧。"
    kozuki "提示？"
    $ renpy.music.play("audio/voice/makkato/makkato_054.ogg", channel="voice", loop=False)
    makkato "嗯。你的视野要更开阔一点。这个就是提示。"
    "（该不该把他的话当真呢？刚才警部信了他的话，结果被摆了一道。）"
    $ renpy.music.play("audio/voice/makkato/makkato_055.ogg", channel="voice", loop=False)
    makkato "信不信是你的自由。"
    kozuki "你要去哪儿？"
    "回过神来，我才发现麦卡托没回自己的房间，而是沿着二楼走廊反向而行。"
    $ renpy.music.play("audio/voice/makkato/makkato_056.ogg", channel="voice", loop=False)
    makkato "我有必要一一向你汇报吗？"
    kozuki "是的。因为你这个人很危险。"
    $ renpy.music.play("audio/voice/makkato/makkato_057.ogg", channel="voice", loop=False)
    makkato "原来是这样啊。——我要去雾绘的房间。"
    kozuki "……你不会是想去侵犯人家吧！"
    "麦卡托头也不回，只是垂直地举了举他的拐杖。"
    $ renpy.music.play("audio/voice/makkato/makkato_058.ogg", channel="voice", loop=False)
    makkato "放心吧。我可是理性动物。"
    "（因为麦卡托早已把「感情」遗忘在了遥远的彼方。）"
    $ renpy.music.play("audio/voice/makkato/makkato_059.ogg", channel="voice", loop=False)
    makkato "只要有爱就去战斗吧，直到将生命燃尽。"
    "麦卡托嘴里嘟嘟囔囔，从我的视野里消失了。（这家伙平时到底在想什么啊？）"

    # [日中自由调查窗 A′ · 2026-10-10] d5 开窗点（ch2_d5_evening→ch2_blank_lv2 之间）：
    #   current_day=5 已在 ch2_d5_arrive 首行置位；A′ 累积＝d1 三卡＋肖像廊（d2）＋储藏室（d3）
    #   ＋入殓所（d4）＋湖船二号（d5，earliest_day=5、unlock=has('H11')——湖心段已投 H11，满足）；
    #   d6 日纱自室被 earliest_day=6 锁住（铁律 2/D2，d5 窗内不可见）。
    $ start_investigation_phase("d5")
    jump d5_investigation_departure

label d5_investigation_departure:
    # Let players present evidence without having to revisit an unrelated map location.
    $ _ep_persons = persons_with_evidence_to_offer("d5", ["makkato", "tsujimura", "horii"])
    if _ep_persons and not renpy.is_skipping():
        menu:
            "（再向在场的人出示物证。）":
                call start_evidence_present("d5", _ep_persons) from _return_d5_present_after_map
            "（先不问了。）":
                pass
    # 推翻重建系统进度提示
    call retro_progress_check

    jump ch2_d5_evening


# ============================================================
# [PASSAGE] ch2_d5_evening
#   原作位置：第七章 §4（L6331-6381）菅彦夜访
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_room
#   备注　　：「我恳请你保护雾绘」/「我恐怕已经来日无多了」/ 唱片失踪伏笔
# ============================================================
label ch2_d5_evening:
    $ play_bg("ch2_d5_evening")
    $ unlock_music("wind")
    $ unlock_music("bgm_journey")
    scene bg_room with dissolve
    "菅彦大约是在晚上十点稍过时来我房间的。人进来了，却迟迟不表明来意。"
    # [批 6] sugihiko_02 沙发听钢琴曲：菅彦夜访——「神经亢奋时抽一点」的紧张姿态
    show expression spr_fit_alpha("spr_sugihiko_02") as spr_sugihiko at sprite_center
    kozuki "日纱婆婆情况如何？"
    sugihiko "她终于平静下来了，现在已经在房里歇着了。"
    sugihiko "失去万里绘小姐和加奈绘小姐，最伤心的人就是日纱婆婆了。日纱疼爱她们，就像疼爱自己的孩子一样。"
    sugihiko "失去孩子的母亲莫不如此吧。也说不清是幸还是不幸——我的母亲在我童年时就去世了。"
    kozuki "那就是另一种遗憾了吧。"
    sugihiko "是啊。当时我还年幼，基本没有关于母亲的记忆。如今回想起来的，只有父亲严厉的面孔。"
    "菅彦好像回过神来了，显得有点害臊。"
    sugihiko "……我又说了一堆孩子气的话。"
    "他给自己点了一支烟。"
    sugihiko "平时不抽，神经亢奋的时候抽一点。"
    kozuki "要不要听唱片？"
    "我站起身来——前不久木更津从有马房间拿来的《死神与少女》应该在这里。"
    "然而，唱片遍寻不获。昨天还有的，可现在那里只剩下梅德韦杰夫的那张。"
    sugihiko "怎么了？"
    kozuki "啊，是唱片找不到了。"
    sugihiko "没关系的。"
    "菅彦似乎有话要说，顾不上唱片的事。"
    kozuki "你是要说木更津的事吗？事实上我还没能跟他联系上。"
    sugihiko "啊，不是这个事。——是关于雾绘。"
    "（那苦涩的一幕又复苏了。就在前不久，我刚拒绝做她的救世主。）"
    "菅彦执起我的手。"
    # [态度回响] 只有 d3 你被他隔窗望女儿打动过，此刻才懂他这双手的分量。
    #   呼应"他能做的就只是隔着一扇窗看着女儿长大"——如今他把女儿交到你手里。
    if getattr(store, "softened_for_sugihiko", False):
        "（他隔着一扇窗，望了女儿整整五个月。现在他这样握住我的手。）"
    sugihiko "我恳请你保护雾绘。"
    kozuki "我……"
    "（我想说这担子太重我无法承受，能拯救她的唯有经受得住苦难的真正的基督，我只是俗人萨拉斯妥……）"
    "然而，菅彦真挚的目光使我犹豫起来。"
    sugihiko "我恐怕已经来日无多了。"
    "菅彦彻悟似的轻声说道。与雾绘不同，他好像真的大彻大悟了，在他身上完全看不到对生的执着。"
    sugihiko "那件事一直将我的罪孽拖曳了二十年之久，而现在我终于要找到安息之地了。我不想破坏它。"
    "（他在哭泣。）"
    sugihiko "我只希望那个孩子得到拯救。"
    "菅彦向我低下头。（这是他能够给予女儿的最后一份补偿吧。）"
    "窗外又下起雪来。"
    scene cg_p2_atmo_06_snow_night_window with dissolve
    $ unlock_cg("cg_p2_atmo_06_snow_night_window")
    $ vfx_snow_on(count=80, speed=(50, 100))   # 特效 P1-3：过渡句轻量飘雪（🔴 挪至 scene 后——bg_room 是室内不该见雪，粒子改盖在雪夜窗 CG 上）
    pause 0.8
    scene bg_room with dissolve
    $ vfx_snow_off()          # 特效 P1-3 收束
    $ vfx_snow_off()          # 特效 P1-8 收束：麦卡托登场段结束
    # [AI 对话入口] 第 5 日夜 · 与麦卡托聊假设（KG_makkato_001-005 落点；复用 d1 ai_select_character 模式）
    $ ai_set_available_chars(["makkato"])
    call ai_select_character
    if ai_selected_char == "makkato":
        call ai_chat("makkato")
    # ⛔ 2026-10 清理：删除 :803 jump 后遗留的湖心段孤儿文本（原「麦卡托一指湖的中央」→「jump ch2_lake_scene」，
    #    lint 判不可达）——湖心近看真源＝下方 ch2_lake_scene 段。
    # [神宫寺借鉴 P3 · 2026-10-10] d5 每章末轻量推理确认点——
    $ chapter_reflect("d5")
    jump ch2_blank_lv2

