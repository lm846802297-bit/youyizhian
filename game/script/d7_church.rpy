##############################################################################
# d7_church.rpy — 第7日：麦卡托推理秀·木更津归来·教堂解答（逐句级 v2 · 批次A）
# 覆盖原作：第七章 §6（L6557-6885）+ 第八章 §1-3（L6889-7681）+ 第九章 §1-2（L7685-8231）
# 密度裁定：③ 逐句级（2026-09-12 主人拍板）——原作 ~95% 句子有落点
# ⚠ ch3_* 段（第九章解答）保持 v2 代劳纪律结构（H.3.4b）：木更津不直接说破，
#   材料投放+警部说破，不因逐句级恢复原作独白
# 线索锚点：R05（状况构筑·请柬）H13（大礼帽）
##############################################################################

# ============================================================
# [PASSAGE] ch2_d7_return  （第7日章题 · 集会开场）
#   原作位置：第七章 §6（L6557-6580）集会开场（v2 改用途：会客厅集会过场）
#   交互层　：入口
#   演出层　：过场 ｜ 转场（章题 intro · 会客厅集会定场）
#   素材　　：bg_hall
#   产出　　：—
#   备注　　：★ 2026-09-16 补头（体检③清零）：label 名保留兼容 audio_map；原作时序＝第6日午后（判明椎月后半日）。
# ============================================================

#=============================================================================
# [SOURCE-REF] ch2_d7_return（v2 改用途：会客厅集会过场）
#   原作位置：第七章 §6（L6557-6580）集会开场
#   备注：label 名保留兼容 audio_map；原作时序=第6日午后（判明椎月后半日）
#=============================================================================
label ch2_d7_return:
    $ play_ui_sfx("chapter_start")
    call chapter_title_intro("第七日", "教会", "十二月八日", "苍鸦城")
    $ play_bg("ch2_d7_return")
    $ unlock_music("bgm_return")
    scene bg_hall with fade
    "判明日纱即椎月后过了半日。"
    "午后，一楼会客厅召开了一场由麦卡托主持的集会。"
    "出席者有菅彦、雾绘、夕颜、辻村警部、堀井刑警和我，共六人。全体相关人员算是到齐了。"
    # [批 7] ch2_d7_return 集会开场：tsujimura @right（警部不安窃语）＋sugihiko @left（家族长辈）
    show expression spr_fit_alpha("spr_tsujimura_01_ne") as spr_tsujimura at sprite_right
    show expression spr_fit_alpha("spr_sugihiko_01_ne") as spr_sugihiko at sprite_left
    tsujimura "他想干什么？"
    "警部在我耳边窃语。"
    kozuki "多半是揭露凶手吧。"
    tsujimura "原来如此。……麦卡托知道凶手是谁了？"
    kozuki "好像是的。"
    "（我也没什么自信。况且，我既不是麦卡托的监护人，也不是他的朋友。）"
    "（自做完笔录后，他就一直躲在自己的房间里。看来他为导出解答倾注了全部身心。）"
    tsujimura "看来他总算要干点本职工作了。"
    "警部对麦卡托全无期待，堀井刑警也显得不太情愿。"
    # ══════════════════════════════════════════════════════════════
    # [分支回响 · 2026-10-10] D6 清晨你选择去哪儿，辻村警部记得
    #   ⭐ 主人提出「分支之后的剧情」——此前 D6 分支是「选完就忘」
    #   ⭐ 由辻村回响（他是刑警，会注意「谁在什么时间出现在哪」）
    #   ⛔ 纪律：不判对错／不剧透／无数字（C3）／⛔ 不留假钩子（35dk）
    # ══════════════════════════════════════════════════════════════
    # [回响BEG]
    if getattr(store, "d6_branch_path", None) == "yard":
        tsujimura "对了，那天早上院子里站着个人哪。"
        tsujimura "雪地上就一行脚印——是你吧？"
        "（我没有否认。）"
    elif getattr(store, "d6_branch_path", None) == "hall":
        tsujimura "那天早上你在走廊上站了半天吧。"
        tsujimura "我瞅你一眼，你也不动——跟根柱子似的哪。"
    elif getattr(store, "d6_branch_path", None) == "stay":
        # [A2 · 2026-10-10] 第 2 层回响（判据 35do：⛔ 防「选完就忘」）
        if getattr(store, "d6_branch_stay2", None) == "wall":
            tsujimura "那天早上别人都往外跑，就你贴着墙站在那屋里啊。"
            tsujimura "胆子不小嘛——那屋里可是躺着人的。"
        else:
            tsujimura "那天早上别人都往外跑，就你赖在那屋里啊。"
            tsujimura "站在正当中，谁来都得绕着你走哪。"
    # [回响END]
    # [日中自由调查窗 A′ · 2026-10-10] d7 开窗点（集会开场段末→麦卡托讲义前）：
    #   窗最短——"d7 进会客厅（集会）即收束"（§2.1；2026-10-12 m05631③ 订正：集会底＝原作「一楼会客厅」L6584）。current_day 在 d7 各 label 未置位，此处显式置 7
    #   使 A′ 的 earliest_day 剧透锁（铁律 2/D2）生效：d7 窗仅显示 earliest_day≤7 的卡片
    #   （累积全量＝d1 三卡＋肖像廊 d2＋储藏室 d3＋入殓所 d4＋湖船 d5＋日纱自室 d6，重访全保留）。
    # [U11] 时间轴置位（第7日·自由调查窗 A′ 动态 day 参数依赖）
    $ set_story_day(7)
    # ══════════════════════════════════════════════════════════════════
    # [代价型真分支 · 2026-10-10 · 第 5 个分支点] 去听集会 / 再查一会儿
    #   ⭐ 类型：**代价型**——选「再查一会儿」⇒ 错过集会 ⇒ 拿不到 R05–R08
    #     ⇒ 主线断 ⇒ **走独立结局**（⛔ 不得停在半路·红线 1）
    #   ⛔ C13：结局⛔ 不写任何未达层内容
    #   ⛔ C7：主线事实完全不动；⛔ 只插本 call，既有两行原文未动
    # ══════════════════════════════════════════════════════════════════
    call d7_cost_point
    $ start_investigation_phase("d7")
    jump ch2_makkato_lecture


# ============================================================
# [PASSAGE] ch2_makkato_lecture
#   原作位置：第七章 §6（L6581-6885）麦卡托推理秀·第七种解答
#   演出层　：CG ｜ 系统陈述（I4）
#   素材　　：cg_makkato_lecture
#   产出　　：R05
#   备注　　：逐句级全量——六类密室讲义/状况构筑/木更津凶手说/菅彦共犯说/罗曼诺夫财产
label ch2_makkato_lecture:
    default pre_judge_makkato = "没头绪"
    # [行动系统 P3 · 2026-10-10] 行动①探索：去集会听麦卡托的推理
    #   ⛔ 文案第一人称叙事化（C4）；⛔ 无计数（C3）
    # [NPC 台词差分 · 2026-10-10；2026-10-12 m04485 改派辻村] 原木更津＝本场缺席（:33 六人名单／:610 才登场／:698 在山里）⇒ 场内矛盾（C4）
    #   ⛔ 差分内容（玩家风格回响）保留，讲话人改在场的辻村警部；⛔ 不判对错／不剧透／不改判定
    if style_active_level() == 1:
        tsujimura "这几天你一直在问东问西。"
        tsujimura "……不过，查案子嘛，敢开口总比闷着强。"
    elif style_active_level() == -1:
        tsujimura "这几天你话不多。"
        tsujimura "不过你一直在场啊——在场，有时候比开口更有用。"
    $ act_record("d7_attend_lecture", "explore", "d7", "ch2_makkato_lecture",
                 choice="attend",
                 text="（我去了会客厅。他们要开始讲了。）",
                 flag="L5_ACT_ATTEND_LECTURE")
    # [层1-B · 2026-10-10] 入场演出（零新素材：BG/立绘/BGM 均已核对存在）
    #   ⛔ 只做「到场」的感官确认，⛔ 不预告任何内容（C4 不剧透）
    "（屋里一排排都坐了人。他们大多没有说话。）"
    "（我在靠后的位置坐下。）"
    # ══════════════════════════════════════════════════════════════════
    # [真分支 · 2026-10-10] 演讲开始之前：这一会儿做什么
    #   ⭐ 三条路（坐着等／出去走走／看周围的人）都**汇回演讲**
    #   ⛔ C7：主线事实完全不动；演讲是主线，⛔ 不可跳过
    #   ⛔ 只插入本 call；既有 $ play_bg 原文未动
    # ══════════════════════════════════════════════════════════════════
    call d7_branch_point
    $ play_bg("ch2_makkato_lecture")
    $ unlock_music("paper")
    $ unlock_music("bgm_deduction")
    # [跨点咬合 · 2026-10-10] 去过湖心小船的人，在此处会对「湖」敏感
    #   ⭐ 这就是「每次行动影响进程」——去过哪里，改变你在这里看见什么
    #   ⛔ C4：⛔ 不点破、不预告结论；只让玩家自己把两处连起来
    if act_visits("d5_visit_lakeboat") > 0:
        "（……他说的湖，我去过。船还泊在原来那个位置。）"
    scene frame_cg_makkato_lecture with dissolve

    # [CG 孤儿→活] 麦卡托生前立绘（cg_makkato_dead）——⛔ 2026-10-12 m05631③ 已下屏（帧内为礼拜堂：十字架＋长椅）  # 🔁 2026-10-23 改名 cg_makkato_chapel（画面＝生前立绘·礼拜堂，原名 dead 误导）
    #   依据：孤儿清单·B 类（2026-09-20 主人裁定保留+修正）。
    #   策略：场景复用但锁定画廊（无 unlock_cg），保留玩家悬念。
    #   挂点：讲座开场后、正式推理前，定格"生前麦卡托"——与 ch2_makkato_dead 段
    #         的 cg_makkato_dead_scene（死亡现场）形成生死对照。
    # ⛔ 2026-10-12 m05631③ 下屏：scene cg_makkato_dead with dissolve —— 帧内为礼拜堂（十字架＋长椅），而集会底已按原作改回「一楼会客厅」（原作 L6584）⇒ 穿帮。素材⛔ 不删，登记美术债（待重画会客厅版或移挂礼拜堂段后复活）。  # 🔁 2026-10-23 改名 cg_makkato_chapel（画面＝生前立绘·礼拜堂，原名 dead 误导）
    # ✅ 2026-10-23 复活（路径 A）：横幅会客厅版回挂——底图与 bg_hall 一致（一楼会客厅），不再穿帮
    scene cg_makkato_hall with dissolve
    $ unlock_cg("cg_makkato_hall")
    pause 1.2

    $ unlock_cg("cg_makkato_lecture")
    $ renpy.music.play("audio/voice/makkato/makkato_067.ogg", channel="voice", loop=False)
    # [两轴深化 · D7 场中差分 · 2026-10-10] 麦卡托在开讲前点名你的走法（2026-10-12 m05631③：措辞「讲台」→「场中」）
    #   ⛔ 不判对错／不剧透（此段是他演讲开场，⛔ 不得暗示内容）
    if style_quadrant() == "interrogate":
        makkato "香月君，你今天没带问题来？"
        "（他笑了一下，转向众人。）"
    elif style_quadrant() == "company":
        makkato "香月君，坐近点。"
        makkato "有些话，坐远了我怕你听不清。"
    # [分支回响 · 2026-10-10] D7 开场前你做了什么，麦卡托点你一句
    #   ⭐ 主人提出「分支之后的剧情」——此前 D7 集成分支是「选完就忘」
    #   ⛔ 不判对错／不剧透／无数字（C3）／⛔ 不留假钩子（35dk）
    # [回响BEG]
    if getattr(store, "d7_branch_path", None) == "out":
        makkato "刚才溜出去的那位，是香月君吧？"
        "（他笑着看我。他什么都知道。）"
    elif getattr(store, "d7_branch_path", None) == "watch":
        makkato "香月君一直在看别人哪。"
        makkato "可看别人的人哪，常常忘了自己也正被看着。"
    # [回响END]
    makkato "多谢大家在此聚集。"
    "麦卡托环视着列坐的各位听众，态度恭敬有礼，与前几日判若两人。"
    "麦卡托一脸得意之色，正准备开始他的演讲。"
    "（这半日之间他究竟知道了些什么？难道木更津耗费四天也未能抵达的真相，麦卡托只花了一天半就抓住了吗？）"
    $ renpy.music.play("audio/voice/makkato/makkato_068.ogg", channel="voice", loop=False)
    makkato "且说这次的案子，通往解决的道路漫长而又艰险。"
    $ renpy.music.play("audio/voice/makkato/makkato_069.ogg", channel="voice", loop=False)
    makkato "不幸的是，我的前任被凶手骗得团团转，遭遇惨败，草草打了声招呼就跑了。"
    "麦卡托看着我的脸，咧嘴一笑。（今早的打击没在他身上留下丝毫后遗症。）"
    $ renpy.music.play("audio/voice/makkato/makkato_070.ogg", channel="voice", loop=False)
    # ===== 参与点①：开讲前·先断后看（不判分，留痕）=====
    "（他清了清嗓子，眼看就要开讲。）"
    pause 0.8
    menu:
        "在他开口之前——这剁脚、砍头、密室，你心里先有个数，图的是什么？"
        "「多半，是为了装成自杀。」":
            $ pre_judge_makkato = "自杀伪装"
        "「多半，是想把嫌疑推到某个人头上。」":
            $ pre_judge_makkato = "嫁祸他人"
        "「我完全没头绪。」":
            $ pre_judge_makkato = "没头绪"
    pause 0.6

    makkato "让我们进入正题吧。首先是伊都和有马的案子。"
    $ renpy.music.play("audio/voice/makkato/makkato_071.ogg", channel="voice", loop=False)
    makkato "为什么会发生这第一桩命案呢？凶手剁了脚，砍了头，甚至还仔细地进行了装点。啊，还有一条，现场处于密室状态。"
    $ renpy.music.play("audio/voice/makkato/makkato_072.ogg", channel="voice", loop=False)
    makkato "理由为何？如果存在目的，那到底是什么呢？"
    kozuki "是什么呢？"
    $ renpy.music.play("audio/voice/makkato/makkato_073.ogg", channel="voice", loop=False)
    makkato "别那么着急嘛。凶手是跑不掉的。"
    $ renpy.music.play("audio/voice/makkato/makkato_074.ogg", channel="voice", loop=False)
    makkato "再说密室杀人——这里重要的不是『HOW』，而是『WHY』。"
    $ renpy.music.play("audio/voice/makkato/makkato_075.ogg", channel="voice", loop=False)
    makkato "关键不在于密室是怎么做成的，而在于为什么要做成密室。"
    $ renpy.music.play("audio/voice/makkato/makkato_076.ogg", channel="voice", loop=False)
    makkato "小说里通常只关注方法论，而轻视必然性。纵观密室形成的动机，卡尔虽也有言及，但我按自己的方式进行了归纳整理。"
    kozuki "你总不至于现在还打算来一场密室讲义吧？"
    "麦卡托听到我的话，一瞬间脸上露出了不快的表情。"
    $ renpy.music.play("audio/voice/makkato/makkato_077.ogg", channel="voice", loop=False)
    makkato "时间还有的是嘛。再说了，为了揭露凶手，无论如何都需要这个讲义。"
    $ renpy.music.play("audio/voice/makkato/makkato_078.ogg", channel="voice", loop=False)
    makkato "你们听好了。制造密室的理由可分为六大类。我们且试着把这次的案情一个个地往里套。"
    $ renpy.music.play("audio/voice/makkato/makkato_079.ogg", channel="voice", loop=False)
    makkato "第一类，为了伪装成自杀。古典时期的作品中频繁出现，也是最合理的一种解释。"
    $ renpy.music.play("audio/voice/makkato/makkato_080.ogg", channel="voice", loop=False)
    makkato "但是，伊都的头和有马的身同处一个密室。凶手本人既已设定了这一局面，也就完全否定了自杀说。"
    $ renpy.music.play("audio/voice/makkato/makkato_081.ogg", channel="voice", loop=False)
    makkato "第二类，为了把嫌疑指向特定人物——唯一持有钥匙的人，或案发时与受害者同居一室的人，理所当然会被视为凶手。"
    $ renpy.music.play("audio/voice/makkato/makkato_082.ogg", channel="voice", loop=False)
    makkato "这个也与案情不符。日纱已被杀害，而且完全看不出凶手有将嫌疑指向家政妇的意图。"
    $ renpy.music.play("audio/voice/makkato/makkato_083.ogg", channel="voice", loop=False)
    makkato "第三类，为了妨碍罪行的立证。嫌疑再如何确凿，解不开密室之谜就无法起诉。"
    $ renpy.music.play("audio/voice/makkato/makkato_084.ogg", channel="voice", loop=False)
    makkato "但正如《孔雀羽谋杀案》里的 H.M. 所说，这是一种极其消极的战术。"
    $ renpy.music.play("audio/voice/makkato/makkato_085.ogg", channel="voice", loop=False)
    makkato "衡量一下密室之谜被解开时的风险，就可知这种尝试非常危险——因为密室限定了密室的制造者。"
    $ renpy.music.play("audio/voice/makkato/makkato_086.ogg", channel="voice", loop=False)
    makkato "最关键的是，光是杀害后来的畝傍及静马，就足以使杀人罪名成立。再制造密室毫无意义。"
    $ renpy.music.play("audio/voice/makkato/makkato_087.ogg", channel="voice", loop=False)
    makkato "第四类，纯属偶然——凶手并无制造密室的意图，碰巧变成了密室。"
    $ renpy.music.play("audio/voice/makkato/makkato_088.ogg", channel="voice", loop=False)
    makkato "回到这次的案子：碰巧锁孔里插着钥匙，碰巧这钥匙又被死者握在了左手中——这种事无论常识上还是理论上都绝无可能。排除。"
    $ renpy.music.play("audio/voice/makkato/makkato_089.ogg", channel="voice", loop=False)
    makkato "第五类，密室毫无意义、毫无必然性，只为满足凶手的虚荣心而制造——纯属游戏。"
    $ renpy.music.play("audio/voice/makkato/makkato_090.ogg", channel="voice", loop=False)
    makkato "这是那位木更津君采用的解决方案，是现阶段盖然性最高的解释。而能用来否定它的根据，当然也是不存在的。"
    $ renpy.music.play("audio/voice/makkato/makkato_091.ogg", channel="voice", loop=False)
    makkato "第六类，出于职业精神——凶手是迪克森·卡尔或小栗虫太郎一类的人物，受职业禀性的祸害，不由自主地制造了密室。"
    $ renpy.music.play("audio/voice/makkato/makkato_092.ogg", channel="voice", loop=False)
    makkato "然而本案中还没有发现这样的人。硬要说个人选出来的话，也就是我——麦卡托了吧。"
    "一番长篇大论后，麦卡托虚脱似的喘了口气。"
    pause 1.0


    # ===== 参与点②：玩家亲手跟一遍密室排除（不判对错，跟他思路走）=====
    "（他嘴里报着六类。我在心里，跟着他一类一类划掉。）"
    call open_locked_room_tree("U-1")
    pause 0.8

    tsujimura "那你的解答是什么？"
    "警部不耐烦似的质问道。"
    $ renpy.music.play("audio/voice/makkato/makkato_093.ogg", channel="voice", loop=False)
    makkato "我吗？回答很简单——结束六天创世的第七种神圣解答。"
    $ renpy.music.play("audio/voice/makkato/makkato_094.ogg", channel="voice", loop=False)
    makkato "确切地说，应该称之为与此地相符的一种『状况构筑』吧。"
    kozuki "状况构筑……这不和木更津一样吗？"
    $ renpy.music.play("audio/voice/makkato/makkato_095.ogg", channel="voice", loop=False)
    makkato "不一样啊。木更津君的解释属于第五类，是『气氛构筑』。我说的是『状况构筑』。"
    $ renpy.music.play("audio/voice/makkato/makkato_096.ogg", channel="voice", loop=False)
    makkato "本案的密室具有明确的必然性。不光是密室，砍头剁脚也都能通过这个解释轻易得到说明。"
    $ renpy.music.play("audio/voice/makkato/makkato_097.ogg", channel="voice", loop=False)
    makkato "但是，这与你们所考虑的完全不同——斩首和密室并非为目的而做，而是为结果而做。是的，为了一个结果。"
    "（我不太理解麦卡托的话，甚至觉得他是在故意兜圈子。而他似乎也乐在其中。）"
    sugihiko "到底是怎么回事？"
    "问话的是菅彦。看来在我们中间，就数他对麦卡托的话最感兴趣。"
    $ renpy.music.play("audio/voice/makkato/makkato_098.ogg", channel="voice", loop=False)
    makkato "想想结果是什么，马上就能明白。斩首的结果，导致了何事的发生？"
    $ renpy.music.play("audio/voice/makkato/makkato_099.ogg", channel="voice", loop=False)
    makkato "是的——酿成了一起不可思议的杀人案，于是木更津君便开始着手调查。"
    $ renpy.music.play("audio/voice/makkato/makkato_100.ogg", channel="voice", loop=False)
    makkato "作为猎奇杀人的专家，木更津自然会受托调查本案，并为人所期待……你们还不明白吗？"
    kozuki "这么说，凶手砍下头和脚，是为了把木更津邀进苍鸦城？"
    $ renpy.music.play("audio/voice/makkato/makkato_101.ogg", channel="voice", loop=False)
    makkato "愚蠢。"
    "麦卡托当即否定，接着发出「呵」的一声嗤笑。"
    $ renpy.music.play("audio/voice/makkato/makkato_102.ogg", channel="voice", loop=False)
    makkato "香月君，你都听了些什么啊。反啦。"
    $ renpy.music.play("audio/voice/makkato/makkato_103.ogg", channel="voice", loop=False)
    makkato "砍下头脚不是为了请木更津来这里，而是要让人感到——木更津调查今镜家的案子、在今镜家逗留，极为正常。"
    $ renpy.music.play("audio/voice/makkato/makkato_104.ogg", channel="voice", loop=False)
    makkato "伊都-有马命案正合木更津的口味，想来谁都会认为木更津君逗留今镜家是一件很自然的事。"
    kozuki "我无法理解你的想法。也就是说……"
    "（麦卡托所说的「反」，是指主体与客体的颠倒吧。可是，这又意味着什么呢？）"
    $ renpy.music.play("audio/voice/makkato/makkato_105.ogg", channel="voice", loop=False)
    makkato "还不明白吗，警部？很简单啊！排除既定观念即可。"
    $ renpy.music.play("audio/voice/makkato/makkato_106.ogg", channel="voice", loop=False)
    makkato "也就是说——木更津君为了让自己深入今镜家，实施了这些多余的『装饰』。"
    $ renpy.music.play("audio/voice/makkato/makkato_107.ogg", channel="voice", loop=False)
    makkato "为什么呢？"
    $ renpy.music.play("audio/voice/makkato/makkato_108.ogg", channel="voice", loop=False)
    makkato "因为木更津君才是本案的真凶！"
    "麦卡托以强有力的语气做出了断言。"
    kozuki "怎么可能？！"
    "室内一片哗然。我与堀井刑警面面相觑。就连之前貌似漠不关心、脸始终冲着下方的夕颜，也一瞬间抬起了头。"
    "众人的反应皆在麦卡托的预料之中，他心满意足地点着头。"
    $ renpy.music.play("audio/voice/makkato/makkato_109.ogg", channel="voice", loop=False)
    makkato "为凶手而做的环境设定——这就是第七种解答。"
    tsujimura "我想听你解释这么做的理由。"
    "辻村警部缓缓地说道。"
    $ renpy.music.play("audio/voice/makkato/makkato_110.ogg", channel="voice", loop=False)
    makkato "好啊。那我就把昨天我思考再三的推理告诉你们吧。"
    "「啪啪啪」鼓掌的只有麦卡托自己。"
    jump d7_lecture2



# ============================================================
# [PASSAGE] d7_lecture2（新增段）
#   原作位置：第七章 §6（L6700-6790）恐吓信伪造说+密室简易解
#   演出层　：AVG ｜ 背景复用
#   素材　　：cg_makkato_lecture
# ============================================================
label d7_lecture2:
    $ play_bg("d7_lecture2")
    scene frame_cg_makkato_lecture with dissolve


    $ unlock_cg("cg_makkato_lecture")
    # [批 4] 麦卡托讲义（恐吓信伪造说）：CG 已含讲者与听者，不叠同角色立绘（防遮挡听者）
    # 讲者与听者均已在 CG 内；重复叠同角色立绘只会遮住听者，故本段不挂 spr_makkato。
    $ renpy.music.play("audio/voice/makkato/makkato_111.ogg", channel="voice", loop=False)
    makkato "先说第一件命案。这桩双重谋杀案明显是熟知内部情况的人干的。"
    $ renpy.music.play("audio/voice/makkato/makkato_112.ogg", channel="voice", loop=False)
    makkato "也就是说，凶手不止木更津君一人。他有帮凶。当然，我还不知道谁是主犯。"
    "麦卡托瞧了我一眼。"
    $ renpy.music.play("audio/voice/makkato/makkato_113.ogg", channel="voice", loop=False)
    makkato "对了，香月君。据说信是在案发前一天送到木更津那边的，对吗？还有恐吓信？"
    kozuki "是又怎么样？"
    $ renpy.music.play("audio/voice/makkato/makkato_114.ogg", channel="voice", loop=False)
    makkato "但是，你并没有亲眼看到他拆开恐吓信。"
    "我点点头。"
    $ renpy.music.play("audio/voice/makkato/makkato_115.ogg", channel="voice", loop=False)
    makkato "既然如此，也可以这么想吧——恐吓信是他自己伪造的。"
    $ renpy.music.play("audio/voice/makkato/makkato_116.ogg", channel="voice", loop=False)
    makkato "证据就是，他只给香月君一个人看过信。信封也没拿过来，这当然是为了不让伪造信因邮戳等问题被揭穿。"
    $ renpy.music.play("audio/voice/makkato/makkato_117.ogg", channel="voice", loop=False)
    makkato "他在伊都的委托信寄到的同时，制作了恐吓信，拿给香月君看。然后又联络宅邸内的共犯，吩咐就在当天晚上动手。"
    tsujimura "也就是说，不存在什么恐吓信？那为什么又要特地去制作一封呢？"
    $ renpy.music.play("audio/voice/makkato/makkato_118.ogg", channel="voice", loop=False)
    makkato "正如我刚才说过的——有了恐吓信，赶赴今镜家一事就能得到旁人的理解。"
    $ renpy.music.play("audio/voice/makkato/makkato_119.ogg", channel="voice", loop=False)
    makkato "光凭一封连内容都没写的委托信，爱挑三拣四的他就行动起来，会让人觉得可疑。"
    "（原来如此，道理上倒也讲得通。不过总觉得他是在诡辩。）"
    $ renpy.music.play("audio/voice/makkato/makkato_120.ogg", channel="voice", loop=False)
    makkato "总之，他做给你们看的不是推理，他只是在描述自己的犯罪计划罢了。"
    $ renpy.music.play("audio/voice/makkato/makkato_121.ogg", channel="voice", loop=False)
    makkato "剁下脚、换上甲胄的铁靴也好，砍下头、搁在衣帽架上也好——都是为了创造一个木更津君的存在并无任何不可思议之处的空间。"
    $ renpy.music.play("audio/voice/makkato/makkato_122.ogg", channel="voice", loop=False)
    makkato "由此，他便能一直掌控整个案子的主导权。"
    "麦卡托说起来滔滔不绝。"
    $ renpy.music.play("audio/voice/makkato/makkato_123.ogg", channel="voice", loop=False)
    makkato "再来看那个密室。其实简单得不能再简单了。正因为太简单，所以谁都没有意识到。"
    $ renpy.music.play("audio/voice/makkato/makkato_124.ogg", channel="voice", loop=False)
    makkato "不，大家应该想到过。然而木更津君总是说『这个凶手很聪明，会用一些不同寻常的厉害手段』——"
    $ renpy.music.play("audio/voice/makkato/makkato_125.ogg", channel="voice", loop=False)
    makkato "于是你们便误入歧途，以为密室不会那么简单。"
    $ renpy.music.play("audio/voice/makkato/makkato_126.ogg", channel="voice", loop=False)
    makkato "但是，就和数学问题一样，答案很单纯。"
    $ renpy.music.play("audio/voice/makkato/makkato_127.ogg", channel="voice", loop=False)
    makkato "凶手——木更津君的同谋，用伊都的钥匙从『地狱之门』外侧锁上了门。"
    $ renpy.music.play("audio/voice/makkato/makkato_128.ogg", channel="voice", loop=False)
    makkato "然后，发现尸体时，木更津君迅速地把钥匙塞进了有马的手中。"
    $ renpy.music.play("audio/voice/makkato/makkato_129.ogg", channel="voice", loop=False)
    makkato "警部先生，最早发现房间钥匙的是谁？"
    tsujimura "……是木更津君。"
    "（我想起了当时的情形。确实是木更津在『地狱之门』最先接触了有马的尸体，随后在众人关注伊都的人头时，发现了左手里的钥匙。）"
    $ renpy.music.play("audio/voice/makkato/makkato_130.ogg", channel="voice", loop=False)
    makkato "惯用右手的有马为何左手握着钥匙？不妨看一下尸体的情况——有马的右手被压在身子下面。"
    $ renpy.music.play("audio/voice/makkato/makkato_131.ogg", channel="voice", loop=False)
    makkato "所以木更津君无法让右手握钥匙。情急之下他也无暇顾及左右，于是迅速将钥匙塞进了伸出体外的左手。"
    "我作声不得。（麦卡托的演说拥有奇妙的说服力。真假姑且不论，至少合乎逻辑。）"
    $ renpy.music.play("audio/voice/makkato/makkato_132.ogg", channel="voice", loop=False)
    makkato "由此，密室问题轻而易举地得到了解决。"
    jump d7_lecture3


# ============================================================
# [PASSAGE] d7_lecture3（新增段）
#   原作位置：第七章 §6（L6791-6885）畝傍案+菅彦共犯+动机+罗曼诺夫
#   演出层　：AVG ｜ 背景复用
#   素材　　：cg_makkato_lecture
# ============================================================
label d7_lecture3:
    $ play_bg("d7_lecture3")
    scene frame_cg_makkato_lecture with dissolve

    $ unlock_cg("cg_makkato_lecture")
    # [批 4] 讲义三（畝傍案/共犯排除）：CG 已含讲者与听者，不叠同角色立绘（防遮挡听者）
    # 同上：CG 双人构图已完整，立绘只作在场提示时不应盖住听者。
    $ renpy.music.play("audio/voice/makkato/makkato_133.ogg", channel="voice", loop=False)
    makkato "继续下一步。关于畝傍命案，这次实际动手杀人的是木更津君。"
    $ renpy.music.play("audio/voice/makkato/makkato_134.ogg", channel="voice", loop=False)
    makkato "作案期间，共犯在努力地制造不在场证明。"
    $ renpy.music.play("audio/voice/makkato/makkato_135.ogg", channel="voice", loop=False)
    makkato "木更津君说头和身体的发现顺序倒了——他是在说谎。从顺序上讲，先让头被发现才是正确的。"
    $ renpy.music.play("audio/voice/makkato/makkato_136.ogg", channel="voice", loop=False)
    makkato "由此，木更津君一直在下面，而共犯始终待在二楼，根本无须使用楼梯。"
    $ renpy.music.play("audio/voice/makkato/makkato_137.ogg", channel="voice", loop=False)
    makkato "杀害畝傍并砍下头的是木更津君，把化好妆的头摆在畝傍房间里的是共犯。"
    kozuki "头是怎么拿上二楼的？"
    $ renpy.music.play("audio/voice/makkato/makkato_138.ogg", channel="voice", loop=False)
    makkato "这个也很简单。这次的案子有一个共通点——本质都极其单纯，只是被木更津君故意往难处解释了。"
    $ renpy.music.play("audio/voice/makkato/makkato_139.ogg", channel="voice", loop=False)
    makkato "木更津君从一楼的庭院把人头抛进了二楼共犯的房间。当然，中庭有夕颜小姐在，所以是从宅邸外侧扔的。"
    # ===== 参与点③：拍案节点·亲手翻手账对证物 =====
    pause 0.6
    "（人头……从庭院，扔进二楼？）"
    call journal_forced(3, "（我翻到手账里畝傍那一条——那颗化了妆、摆在柜上的头。）")
    "（哦——原来他说的是这一颗。）"
    pause 0.6

    # ===== 混合式异议（C）· 逆转裁判法庭 UI =====
    # 攒够 R 才亮「异议！」；点了弹大字，仍被麦卡托压回来（一周目想不出真解）。
    $ _dispute_r = len([c for c in collected if c[0] == "R"])
    $ _obj = renpy.call_screen("testimony_church",
        line="木更津从一楼的庭院，把人头抛进了二楼房间。",
        allow_objection=(_dispute_r >= 3))
    if _obj == ("objection",):
        show screen objection_popup
        $ play_sfx("thud")  # 拍桌「异议！」——统一走 SFX 表 thud 键（现暂落章声，待专用 thud.ogg）
        pause 0.9
        makkato "哦？香月君有意见？"
        pause 0.4
        makkato "可除了从庭院抛上来，那颗头还能怎么进那间上锁的房？你倒是，给我另一个解释。"
        pause 0.8
        "（我张了张嘴。——是啊，我也想不出别的。他把唯一的那道缝，先一步堵上了。）"
        pause 1.0
        $ pb_record_stance("d7_church_obj", "makkato", 2, "object", "doubt")
    else:
        # 追问 / 灰着过：麦卡托多解释一句，不记账
        makkato "怎么？这种事听着离谱？"
        pause 0.4
        makkato "可除了从庭院抛上来，那颗头还能怎么进那间上锁的房？你倒是，给我另一个解释。"
        pause 0.8
        "（我想了想，确实也说不出别的。——先，继续听吧。）"
        pause 0.8
    pause 0.6
    $ renpy.music.play("audio/voice/makkato/makkato_140.ogg", channel="voice", loop=False)
    makkato "正好香月君也说过，在庭院散步的时候碰到了木更津君。"
    "（这么说，那时……怎么可能！）"
    kozuki "为什么要给人头化妆呢？"
    $ renpy.music.play("audio/voice/makkato/makkato_141.ogg", channel="voice", loop=False)
    makkato "恐怕是因为头是装在塑料袋之类的东西里扔上去的。从切口流出的血难免会沾上脸面，还会不自然地溅到头顶。"
    $ renpy.music.play("audio/voice/makkato/makkato_142.ogg", channel="voice", loop=False)
    makkato "洗一下的话多半能去掉血迹，但一旦被详查，暴露的可能性很大。"
    $ renpy.music.play("audio/voice/makkato/makkato_143.ogg", channel="voice", loop=False)
    makkato "在脸上涂满血作为掩饰是最好的办法，但光靠人头里流出的血是不够的。"
    $ renpy.music.play("audio/voice/makkato/makkato_144.ogg", channel="voice", loop=False)
    makkato "所以凶手不得不出此下策——洗好脸抹上白粉，企图蒙混过关。这是出于混淆的目的。"
    tsujimura "原来如此。"
    "（辻村点点头。不会吧……难道警部相信麦卡托的这套说辞？）"
    tsujimura "那这个共犯到底是谁啊？"
    $ renpy.music.play("audio/voice/makkato/makkato_145.ogg", channel="voice", loop=False)
    makkato "还不明白吗？这可是很简单的排除法啊——就是畝傍遇害时一直待在二楼的人。"
    $ renpy.music.play("audio/voice/makkato/makkato_146.ogg", channel="voice", loop=False)
    makkato "雾绘小姐用过楼梯。夕颜小姐和香月君在庭院散步。"
    # ===== 参与点④：亲手做排除法（不判对错，跟他走到结论）=====
    pause 0.6
    "（他在黑板上把名字一个个划掉。我也跟着划。）"
    menu:
        "雾绘下过楼，夕颜和我在庭院——划掉这两个。那案发时一直待在二楼的，是？"
        "「……菅彦。」":
            pass
        "「等等，会不会还有别人？」":
            makkato "没有了。你数错了——二楼那扇窗后，站着的只有他一个。"
            "（他一步不让。我低头再数一遍黑板，名字确实一个不剩了。）"
    pause 0.6
    sugihiko "是我吗？"
    "菅彦困惑地看着麦卡托，脸上露出难以置信的表情。"
    $ renpy.music.play("audio/voice/makkato/makkato_147.ogg", channel="voice", loop=False)
    makkato "没错，你就是共犯。"
    "麦卡托伸出拐杖。事出突然，使得菅彦身子一缩。"
    $ renpy.music.play("audio/voice/makkato/makkato_148.ogg", channel="voice", loop=False)
    makkato "你极为自然地把木更津君迎入这座宅子。案发后，最早委托他的人也是你。"
    $ renpy.music.play("audio/voice/makkato/makkato_149.ogg", channel="voice", loop=False)
    makkato "于是，你俩骗过善良的证人——香月君，建立了貌似正常的关系。"
    sugihiko "哪有这种事！"
    "菅彦激烈地否认。然而麦卡托概不理会。"
    $ renpy.music.play("audio/voice/makkato/makkato_150.ogg", channel="voice", loop=False)
    makkato "回头再来说静马的案子。杀害他的人是木更津君。"
    $ renpy.music.play("audio/voice/makkato/makkato_151.ogg", channel="voice", loop=False)
    makkato "如果凶手是今镜家的人，静马是不会轻易让对方进屋的。但是，木更津君的话，就能方便地杀掉静马——因为谁也没想到他是凶手。"
    $ renpy.music.play("audio/voice/makkato/makkato_152.ogg", channel="voice", loop=False)
    makkato "接下来的双胞胎命案和日纱命案，我没有什么可说的。杀害她们的是你吧，菅彦先生？"
    $ renpy.music.play("audio/voice/makkato/makkato_153.ogg", channel="voice", loop=False)
    makkato "木更津君把后续的事托付给你，以入山苦思为名离开了这里——这是为了避免介入过深。"
    tsujimura "那么，日纱被害时的那张唱片是什么意思？"
    "麦卡托脸色瞬间一沉，但很快又恢复到平常的状态。"
    $ renpy.music.play("audio/voice/makkato/makkato_154.ogg", channel="voice", loop=False)
    makkato "唱片本身没有什么意义。凶手将木更津君从有马房间拿来的唱片用作杀人小道具，只是想借此让木更津君的那些话有所指罢了。"
    $ renpy.music.play("audio/voice/makkato/makkato_155.ogg", channel="voice", loop=False)
    makkato "不过，他们漏算了一点——静马邀请了我。我不知道静马是怀疑木更津君，还是单纯的无法信赖，总之他大概直觉到了什么。"
    tsujimura "动机是什么？"
    $ renpy.music.play("audio/voice/makkato/makkato_156.ogg", channel="voice", loop=False)
    makkato "菅彦先生的动机很简单。你——"
    "麦卡托面向脸色苍白的菅彦。"
    $ renpy.music.play("audio/voice/makkato/makkato_157.ogg", channel="voice", loop=False)
    makkato "想把今镜家的实权收入自己手中，所以杀掉了挡路的伊都、有马，以及不认可你能力的畝傍。"
    $ renpy.music.play("audio/voice/makkato/makkato_158.ogg", channel="voice", loop=False)
    makkato "静马相当于你的堂兄弟，让他活着权益就会减半。椎月是你的姑母，所以更危险。"
    $ renpy.music.play("audio/voice/makkato/makkato_159.ogg", channel="voice", loop=False)
    makkato "而双胞胎不仅对你是一个束缚，从掩饰动机这一点出发，也是非杀不可的。"
    $ renpy.music.play("audio/voice/makkato/makkato_160.ogg", channel="voice", loop=False)
    makkato "如果我一直没看出真相，可能夕颜小姐也会被你杀掉吧。"
    sugihiko "怎么可能……"
    "菅彦的语声近乎呜咽。（看他的模样，唯有悲哀二字可表。）"
    $ renpy.music.play("audio/voice/makkato/makkato_161.ogg", channel="voice", loop=False)
    makkato "再说木更津君。今镜家留有名为《イマカガミ》的唱片，其作者梅德韦杰夫离奇死亡后，距今已有七十多年。"
    $ renpy.music.play("audio/voice/makkato/makkato_162.ogg", channel="voice", loop=False)
    makkato "而这个梅德韦杰夫与本案有莫大的关系。昨天我给了香月君一个提示，不过他好像连边也没摸着。"
    $ renpy.music.play("audio/voice/makkato/makkato_163.ogg", channel="voice", loop=False)
    makkato "梅德韦杰夫遇害的原因，直到过了将近四分之三个世纪的今天都余韵未消。这个所谓的原因……"
    tsujimura "你有头绪？"
    $ renpy.music.play("audio/voice/makkato/makkato_164.ogg", channel="voice", loop=False)
    makkato "就是罗曼诺夫家的隐秘财产！"
    "麦卡托颇具效果地停顿片刻。"
    $ renpy.music.play("audio/voice/makkato/makkato_165.ogg", channel="voice", loop=False)
    makkato "当时的沙皇尼古拉二世为提防革命，在英格兰及德意志等国开设了秘密账户，作为逃亡时的资金。"
    $ renpy.music.play("audio/voice/makkato/makkato_166.ogg", channel="voice", loop=False)
    makkato "与俄罗斯相交甚厚的日本，恐怕也保管了其中的几分之一。但由于当时日本的银行制度还未确立，所以必须托付给个人。"
    $ renpy.music.play("audio/voice/makkato/makkato_167.ogg", channel="voice", loop=False)
    makkato "假如受托者就是梅德韦杰夫，以及多侍摩的父亲今镜多野都的话……"
    tsujimura "你是说多野都和多侍摩侵吞了这笔资金？"
    $ renpy.music.play("audio/voice/makkato/makkato_168.ogg", channel="voice", loop=False)
    makkato "有这个可能。梅德韦杰夫逗留苍鸦城的一九一九年，沙皇一家被暗杀之事已广为报道。"
    $ renpy.music.play("audio/voice/makkato/makkato_169.ogg", channel="voice", loop=False)
    makkato "世界头号富豪罗曼诺夫家的巨额遗产不知所踪，知情的只有梅德韦杰夫一人。杀掉他，把遗产弄到手是很容易的事。"
    $ renpy.music.play("audio/voice/makkato/makkato_170.ogg", channel="voice", loop=False)
    makkato "而这个时间段，与今镜重工的高速发展期完全吻合。也颇耐人寻味。"
    tsujimura "可是，这跟木更津君又有什么关系呢？"
    $ renpy.music.play("audio/voice/makkato/makkato_171.ogg", channel="voice", loop=False)
    makkato "最终为自己写下安魂曲的梅德韦杰夫，究竟有没有后裔呢？"
    $ renpy.music.play("audio/voice/makkato/makkato_172.ogg", channel="voice", loop=False)
    makkato "根据我的调查，他在日本有一个相当于小妾的女人。梅德韦杰夫的尸体被发现时，这个女人已怀有身孕。"
    $ renpy.music.play("audio/voice/makkato/makkato_173.ogg", channel="voice", loop=False)
    makkato "从那以后她便音信皆无。腹中的孩子如今也该有七十岁了。换句话说——梅德韦杰夫到底有没有孙子、曾孙呢？"
    tsujimura "你想说木更津君就是？"
    $ renpy.music.play("audio/voice/makkato/makkato_174.ogg", channel="voice", loop=False)
    makkato "有可能。如果他坚信曾祖父是被今镜家的人所害，如果他化作魔鬼，在曾祖墓前发誓复仇，要把今镜家铲灭的话。"
    tsujimura "他真的是梅德韦杰夫的曾孙？"
    "辻村警部紧握双拳，探身问道。麦卡托一耸肩。"
    $ renpy.music.play("audio/voice/makkato/makkato_175.ogg", channel="voice", loop=False)
    makkato "这个就要请你们来调查了。我只是举个例子罢了。当然，这是最具可靠性的一种情况。"
    # 🔴 2026-09-18 修（第七起 · 由 _d7_church_flow_probe 抓出）：
    #   原行内嵌了**未转义的 ASCII 双引号** "举个例子"，Ren'Py 的 say 语句
    #   在第一个内嵌引号处提前闭合，把 举个例子 解析成说话人 ⇒
    #   "Say has image attributes ('举个例子',), but there's no image tag"，
    #   礼拜堂段**走到这里就崩**（在 theater_l2 之前，即 L2 麦卡托段）。
    #   ✅ 改用全角引号「」（本文件其余旁白一致），并保留原句语气。
    "（好一个「举个例子」。话是他说的，凶手的名字也是他先抛出来的——可真要去查证、去抓人，全成了警察的事。）"
    "（他把一颗钉子敲进木更津胸口，然后把锤子递到我们手里。）"
    "麦卡托把整个身子靠向椅背，仿佛在宣布一切都已经结束。"
    $ renpy.music.play("audio/voice/makkato/makkato_176.ogg", channel="voice", loop=False)
    makkato "以上就是我要说的全部。"
    "伴随着这句话，麦卡托长达三十分钟的演说，与充满悲剧性、传奇性的结尾一道落下了帷幕。"
    "谁也没再说一句话。"
    "（意外之极的结论令众人目瞪口呆。然而，也无人能提出有效的反驳。）"
    pause 1.0

    # ===== 【E2 分支】信麦卡托（L2 停层假结局）=====
    # 现象层不动：木更津仍会在门口出现鼓掌、麦卡托当夜仍死（U-7）。
    # 玩家默认偏向木更津（他是搭档）；但要敢说"哪里不对"，手里得真攒够了读法钥匙。
    # 门槛：持有 R 数 >= 3（这几天只要认真跟着走，就能攒到；纯快进才会被带走）
    "（他那番话落了地。我想起开讲前自己想的——我当时猜的是「[pre_judge_makkato]」。）"
    pause 1.0
    $ _my_r = len([c for c in collected if c[0] == "R"])
    if _my_r >= 3:
        menu:
            "麦卡托说的是木更津。可这几天，我们一直在一起——"
            "「……好像，全都对上了。」":
                $ pb_record_stance("d7_church", "makkato", 2, "agree", "agree")
                jump e_makkato_outro
            "「等等——有一处我亲眼见过，对不上。」":
                $ pb_record_stance("d7_church", "makkato", 2, "silence", "doubt")
                "（我把那个念头按下去。先别急——等他这套全演完，我再看哪里漏了缝。）"
                pause 0.8
    else:
        # 🔴 2026-09-18 修（第八起 · 由 _d7_church_flow_probe 抓出 · 逐句级）：
        #   原 else 分支记完立场就 `jump e_makkato_outro`，
        #   **把 theater_l2 与 open_step_quiz("L2") 整段跳过了** ——
        #   意味着持有 R 钥匙 < 3 的玩家（纯快进/漏搜的玩家）**永远看不到
        #   L2 推理剧场，也永远看不到麦卡托的三道阶梯提问**。
        #   ⛔ 该门槛的意图只是"手里没证据、反驳不了"，不是"跳过 L2 的内容"——
        #      讽刺之处：正因为没证据，才更需要看到那三道题。
        #   ✅ 修法：else 分支不再跳转，照常往下走 theater_l2 → open_step_quiz("L2")，
        #      只保留"你反驳不了"的心境描写。L2 内容对所有人一致可见。
        "（可这几天我光顾着听，手里一条能顶回去的证据也没攒下。）"
        pause 1.0
        "（麦卡托说的每一条，我都没法反驳。木更津他……他到底——）"
        pause 1.2
        $ pb_record_stance("d7_church", "makkato", 2, "silence", "agree")
        # ⛔ 不再 jump e_makkato_outro —— 让流程继续进入剧场与阶梯提问（见上）。

    # ===== 【接入】听觉推理片段系统（#06）=====
    # 进入推理剧场前，先通过听觉线索还原案发当晚
    "（闭上眼睛……你听到了什么？）"
    pause 0.8
    $ start_audio_reasoning("night_of_murder")
    "（……原来是这样。）"
    # ══════════════════════════════════════════════════════════════════
    # [逆向实装 · 2026-11-05 · 同一场景「声音版 vs 文字版」· 谱系总表 补 A]
    #   灵感：弟切草「音声小说」——同一段剧情，你读到的和听到的是两套信息。
    #   ⭐ 对照是剧本自己埋的：
    #      文字版＝cognitive_filter_intro.rpy:17「第一日凌晨三点。我写着：那时我睡了。」
    #      听觉版＝上面刚听完的 night_of_murder（脚步/对话/玻璃/钟声）
    #   ⛔ 不新增事实（两侧全取自现役数据）；⛔ 不给裁定（只陈述有没有）；
    #   ⛔ 不计数（C3）；⛔ 不投手帐、不挂 R 钥匙（K-7）。
    # ══════════════════════════════════════════════════════════════════
    "[avt_text_side('night_of_murder')]"
    pause 0.6
    "（那是我自己写的。）"
    "（我把它，和刚才听见的，放在一起。）"
    pause 0.8
    "[avt_gap_line('night_of_murder', 0)]"
    "[avt_gap_line('night_of_murder', 1)]"
    "[avt_gap_line('night_of_murder', 2)]"
    "[avt_gap_line('night_of_murder', 3)]"
    pause 0.6
    "[avt_close_line('night_of_murder')]"

    # 🔴 2026-09-14 接主链：推理剧场 L2（麦卡托·状况构筑）
    #   演说落幕 → 玩家看见「他说的那个版本」→ 再回掌声／木更津入场
    # [VFX P0-5] 剧场 L2 揭示：暗金闪（与 L1/L3 同色，三次揭示成母题）
    $ vfx_flash("#b8924a", hold=0.10, fade_in=0.25)
    call theater_l2
    # ★ L2 阶梯提问（2026-09-18 接线修正）：
    #   原接线写在 d0_detective.rpy:304 的 ch01_start —— 那是孤儿死代码
    #   （main.rpy:37 jump prologue → prologue_background:251 jump ch1_arrive，全程不经过它），
    #   导致 STEP_MONOLOGUES["L2"] 配好的三道麦卡托题（心理密室 / 凶手在不在馆里 /
    #   委托信署名伊都）+ 他傲慢天才的对白 + "麦卡托只搭了个框架"可信度旁白，玩家永远看不到。
    #   现接在本活路径（theater_l2 之后、木更津推门翻盘之前）：
    #   玩家先对"麦卡托的版本"表态（心理密室对不对 / 凶手在不在馆里），
    #   再听他被木更津当场驳倒——立场与翻盘并置，是 L2 最合适的落点。
    #   ⛔ 不判对错、不拦层门（层门只认 flags.rpy 的 R 钥匙组）。
    #   注：pb_record_stance 由 open_step_quiz 内部统一调用，
    #       故此段已在上方 menu 里记过的立场不重复记（0.5 层归属已唯一）。
    call open_step_quiz("L2")
    "在这寂静之中，响起了一阵鼓掌声。"
    "啪啪啪啪……"
    "是赞美的掌声吗？众人一齐回头。"
    "不知何时房门已大开，门外站着一个黑色的人影。因为逆光看不清脸——但拍手的正是这个人。"
    "不久，此人停止鼓掌，慢慢地现出了真身。"
    kisarazu "真是有趣的推理啊。"
    "木更津面露微笑。"
    jump ch2_l2_note


# ============================================================
# [PASSAGE] ch2_l2_note
#   原作位置：第七章 §6 末 + 第八章 §1（L6889-6940）木更津驳倒麦卡托
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_hall
#   产出　　：R05
#   备注　　：状况构筑收束（L2 陈词）＋ 「下次要轮到你当心了」
# ============================================================
label ch2_l2_note:
    $ play_bg("ch2_l2_note")
    $ unlock_music("paper")
    $ unlock_music("bgm_illusion")
    scene bg_hall with dissolve
    # [批 7] ch2_l2_note 补铺：木更津 @left（胜者从容）＋麦卡托 @center（败北呆立）
    show expression spr_fit_alpha("spr_kisarazu_01_ne") as spr_kisarazu at sprite_left
    show expression spr_fit_alpha("spr_makkato_01") as spr_makkato at sprite_center
    $ renpy.music.play("audio/voice/makkato/makkato_177.ogg", channel="voice", loop=False)
    makkato "哎呀呀，是木更津君啊。"
    "麦卡托面露意外的表情。不，他是真的吃了一惊——看来这一幕并非他演出的一部分。"
    # [表情差分] makkato su：旁白「面露意外／真的吃了一惊」→ su 惊讶（木更津突然现身拆穿）
    show expression spr_fit_alpha("spr_makkato_01_su") as spr_makkato at sprite_center
    kisarazu "你好。"
    "木更津悠然自得地进了房间。至少这态度不像是一个被指控为凶手的人。"
    "麦卡托故作镇静，将木更津请至身旁。然而，从拐杖前端的微微颤动，也能清楚地看出他内心的动摇。"
    "没有人打算发言。众人的视线死盯着木更津的一举一动。"
    kisarazu "我聆听了你的高论，很有说服力啊。"
    "木更津沉稳地说着，脸上现出了一贯的超脱笑容。"
    $ renpy.music.play("audio/voice/makkato/makkato_178.ogg", channel="voice", loop=False)
    makkato "谢谢。"
    kisarazu "只是——"
    $ renpy.music.play("audio/voice/makkato/makkato_179.ogg", channel="voice", loop=False)
    makkato "只是？"
    "麦卡托反问道。声音绵软无力。"
    kisarazu "我的身世是非常清楚的。虽谈不上出身名门，可也不是什么梅德韦杰夫的曾孙。"
    kisarazu "而且，据说梅德韦杰夫确有一个曾孙——但那是一位女性。"
    $ renpy.music.play("audio/voice/makkato/makkato_180.ogg", channel="voice", loop=False)
    makkato "可是……光是这些还不能成为否定的依据。说不定你有别的动机——比如，你可以拿到菅彦所获遗产中的若干成作为报酬。"
    "木更津嗤笑一声。（这就是所谓的胜者的从容吧。谁都明白，两人的立场已完全颠倒。）"
    "（我刚才按下去的那股别扭——原来不是错觉。麦卡托那套无懈可击的话里，确实裂开了一道缝。）"
    kisarazu "不管怎么说，我人就在这里，这本身不就能证明我的清白无辜吗？"
    $ renpy.music.play("audio/voice/makkato/makkato_181.ogg", channel="voice", loop=False)
    makkato "……你来这里正是为了这个目的。"
    "麦卡托尖锐地反驳。然而这不过是单纯的嘴硬——已经没有人再对麦卡托表示赞同了。"
    kisarazu "好了，到此为止吧。今天的集会就这么散了吧。"
    "以他的话为号令，听众们纷纷站起身来。夕颜先向门口走去，菅彦和雾绘也跟在后面。菅彦走到门边时露出安心的表情，向木更津行了一礼。"
    "（菅彦松了口气。我却想起刚才那块黑板——是我亲手把他的名字，圈进了「共犯」那一栏。差一点，我就跟着麦卡托，把这个低头行礼的人钉死了。）"
    pause 1.0
    tsujimura "这就算结束了是吧？"
    "警部就像看了一场无聊的单口相声，狠狠刺了麦卡托一句，颇有些幸灾乐祸的意思。"
    "麦卡托则呆然伫立，眼睁睁地看着自身价值体系的崩溃。没有人去留意他。"
    # [表情差分] makkato ti：旁白「呆然伫立／价值体系崩溃」→ ti 疲惫（败北呆立）
    show expression spr_fit_alpha("spr_makkato_01_ti") as spr_makkato at sprite_center
    # [批 7] tsujimura @right（幸灾乐祸刺麦卡托）
    show expression spr_fit_alpha("spr_tsujimura_01_ne") as spr_tsujimura at sprite_right
    $ renpy.music.play("audio/voice/makkato/makkato_182.ogg", channel="voice", loop=False)
    makkato "究竟是什么人、什么恶魔、什么神，让一切都变成了我的错呢……"
    "（如假包换的败北宣言。斜阳下，隐约浮现出一个侦探宅折戟沉沙的身影。）"
    kisarazu "对了，麦卡托君——下次要轮到你当心了。"
    "木更津离开之际，转身丢出了一句不明所以的话。"
    # [R05] 第七种解答＝状况构筑：为凶手而做的环境设定
    $ add_clue("R05", title="状况构筑", text="麦卡托的第七种解答：斩首与密室并非为目的而做，而是为结果而做——「让木更津逗留今镜家显得极为自然」的环境设定。写两封信的人，把自己（与侦探）「请」进了苍鸦城。", category="R")
    # [R26] 钥匙是谁发现的（原作 L6720–6726；⭐ L2 指认木更津的**唯一直接物证**；需已持有 R05 才读作证据——D-29 已裁定 R05 与本条同场、R05 在前）
    $ add_clue("R26", title="钥匙是谁发现的", text="「最早发现房间钥匙的是谁？」「……是木更津君。」——谁先接触尸体，谁才有机会把钥匙塞进有马的左手。", category="R")
    # [R27] 发现顺序是伪装（H37 木更津的说法 ＋ L6736 麦卡托拆穿；L2 动机侧佐证·可选，⛔ 不入必需门槛）
    $ add_clue("R27", title="发现顺序是伪装", text="木更津把「先发现头」说成偶然；麦卡托却拆穿：他是在说谎——那番说明，只是为了让人以为不在场证明是偶然的产物。", category="R")
    # This question uses evidence first recorded after the earlier d7 investigation.
    if not has("U131") and not renpy.is_skipping() and persons_with_evidence_to_offer("d7", ["sugihiko"]):
        menu:
            "（菅彦还站在门边。关于钥匙的事，要不要再问一句？）"
            "（趁他还没走远，把钥匙的事再问一句。）":
                call start_evidence_present("d7", ["sugihiko"]) from _return_d7_ask_key_after_lecture
            "（就这样离开。）":
                pass
    jump d7_reunion


# ============================================================
# [PASSAGE] d7_reunion（新增段）
#   原作位置：第八章 §1（L6941-7080）重逢+K大学医院
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_hall
# ============================================================
label d7_reunion:
    $ play_bg("d7_reunion")
    # [B2 接线 · 2026-11-08] 丁29 bg_kisarazu_return_hall：母单备注「木更津归来·借宿返回的大厅」，
    #   替代本段通用 bg_hall 作重逢节拍专属实景（逐字对应「一回来就发现」「庆祝两人的重逢」）。
    #   原判据 35qr 已核 bg_hall 空大厅不压任何人 ⇒ 本图为同空间实景，立绘照旧不压人。
    scene bg_kisarazu_return_hall with dissolve
    # 2026-11-19：`bg_kisarazu_return_hall` 是背景不是 CG ⇒ 撤 `unlock_cg`（画廊无此条目，调用必空转）。
    # [批 4] 木更津归（重逢段）：@left
    show expression spr_fit_alpha("spr_kisarazu_01_ne") as spr_kisarazu at sprite_left
    kisarazu "说实话，我吓了一跳。一回来就发现，不知何时我竟然被当成凶手了。"
    "我们庆祝了两人的重逢。虽然只有两天，但对我来说很漫长。"
    # [表情 ti] 2026-10-24：「终于如释重负似的叹了口气」——本段 695 ne 起立绘常驻、
    #   背景 bg_hall（大厅，非 CG，无人物），木更津坐进沙发长叹 ⇒ 接「疲惫」差分
    #   （眼皮略垂、眼神倦、嘴角松）。⛔ 挡人物已核：bg_hall 空大厅，立绘不压任何人（判据 35qr）。
    show expression spr_fit_alpha("spr_kisarazu_01_ti") as spr_kisarazu at sprite_left
    "木更津坐进黄色的沙发，终于如释重负似的叹了口气。"
    "（如今在我眼前的，不是两天前因打击过大离开宅邸的木更津，而是很久以前的那个健康、好耍贫嘴的木更津。）"
    kozuki "先不说这个，你究竟去哪儿了？我可是担了不少心啊。"
    kisarazu "多谢多谢。我在山里啊。到鞍马山修行去了，还受到了瀑布的洗礼呢。"
    "木更津胡子拉碴，身子似乎也比以前结实了。光看脸的话，倒和一个强壮的山里男人差不多。"
    kozuki "不负责任啊。在这期间又有三个人被杀了。"
    "我讲述了这两天发生的事——万里绘和加奈绘的遇害，以及日纱就是椎月的事。"
    "听到椎月的名字时，木更津似乎也吃了一惊。不过，他只是点头说了一句「是这样啊」。"
    kisarazu "我正在反省我的不负责任。但是，我只能这么做啊。如果就那样随波逐流的话，我就什么也看不出来了。"
    kozuki "这么说，你得到天启了？"
    "（木更津是否如查拉图斯特拉获取启示一般，也得到了某种命中注定的东西呢？）"
    kisarazu "嗯。修行是有成果的，虽然尚存几处瓶颈……"
    kisarazu "但是，通过这个案子我痛感到自己是如何的软弱无力。有人说我像神一样，但其实我连使徒都不是。"
    "那压抑着情感的语声，微微散放出寂寥之感。（说他脱胎换骨未免穿凿，但确实有了某种变化。）"
    kozuki "我看好你。"
    kisarazu "谢谢。"
    kozuki "不过，我差点儿就被麦卡托骗了。辻村警部好像也信了一半。"
    kisarazu "你别看他那样，其实是个很有才能的人。就说今天吧，我不觉得他说那些话是出于真心的。"
    "（木更津的话，像是在为麦卡托开脱。）"
    kozuki "但是我总觉得看不顺眼。而且他还老是找警部的碴儿。"
    kisarazu "我倒觉得你和这个麦卡托很像啊。"
    kozuki "少来。说得我头痛。"
    kozuki "对了，你最后对麦卡托说的那句话是什么意思？"
    kisarazu "啊，那个呀。因为他太聪明了，所以会有危险。总之，有了我刚才的警告，我想暂时不会发生任何事情。"
    kisarazu "接下来我要去几个地方，你也一起来吗？"
    kozuki "好啊。"
    "（事隔多日的出行令我喜出望外。）"
    scene bg_hall with dissolve
    "我们首先去的是国立 K 大学医院。医院好像正在增建楼房，北侧挂满了「安全第一」的横幅。"
    "木更津似乎做过预约，前台小姐打完内线电话后，立刻把详细地点告诉了我们。"
    kozuki "这是要去哪儿？"
    "静悄悄的走廊里回荡起我的声音。木更津竖起食指，「嘘」了一声。"
    kisarazu "你知道中道教授吗？"
    kozuki "嗯，只听说过名字。日本神经医学界的第一人对不对？"
    kisarazu "是世界第一人啦。"
    kozuki "可是，你找这位教授有什么事？"
    kisarazu "你迟早会明白的。"
    "（自入山修行以来，他好像变得更神秘了。）"
    "来到四楼中道教授的房间前，只见白色的门上悬着「在室」的挂牌。"
    # [U64] 中道教授密访（未解之物·元叙述留白·无声写入——木更津带香月去K大医院单独密访神经医学权威中道教授，全程不解释原因；所得结论全书未揭，属作者刻意留白）
    $ add_clue("U64", title="中道教授密访", text="木更津带香月去国立K大学医院，单独密访神经医学权威中道教授，让香月在门外等、自己进去，全程不解释原因。——木更津此行所得结论全书未揭，属作者刻意留白（非疏漏）。", category="U", silent=True)
    kisarazu "这个目前还需要保密，所以你先在这里等我。"
    "木更津毫不客气地说完后，把门关上了。"

    # ============================================================
    # [U-5 通道④ 投放 · 2026-10-09] 双胞胎案伪解独白（3 组 · 14 条）
    #   执行单：docs/02_系统设计/伪解答全投放实施设计_U-5档_20261009.md
    #   🔴 红线：⛔ 不得提书名／国名系列／比拟系统（那是第九章 L3）
    #      ⛔ 只写「现象层」的疑问，不点破任何作品对应
    #   🔴 U-2 验收标准：每组 ≤5 条，组间必须有场景叙述（MEMORY.md 23e）
    #   ⚠️ 挂点：插在关门之后、`scene cg_ev_queen_book` 之前
    #      ——⛔ 不能插在 CG 演出与文库本独白之间（会打断该演出）
    # ============================================================
    # ── 组 1：船与湖（U5-E2／E4／E5／E6／E10 · 5 条）
    "（船是绑在码头上的——是谁解开的？）"
    "（若是凶手解的，他得先划出去，再划回来。可那天的湖面，一直很静。）"

    "（凶手不会划船，只能任船漂走？）"
    "（不会划船的人，为什么要挑一个湖心当现场？）"

    "（让船漂走，是为了延迟被发现？）"
    "（——可那两具尸体，本来就没打算藏。）"

    "（一号船有破洞——凶手原本打算用那一艘？）"
    "（破洞是本来就有的，还是那天才有的？）"

    "（把湖面当成一间没有门的屋子？）"
    "（没有门，也没有路。除了船。）"

    # ── 组间场景叙述 ──
    "走廊尽头传来翻动纸张的声音。门里面，木更津和中道教授谈了三十分钟左右。"

    # ── 组 2：便条与约定（U5-F2／F5／F6／F9／M6 · 5 条）
    "（那张便条，是双胞胎里的谁写的？）"
    "（字迹是同一个人的。可她们本来就写得一样。）"

    "（便条被留在袖兜里——凶手没想藏？）"
    "（想藏的话，抽走一张纸，比留下它容易。）"

    "（留下便条，是凶手故意的——当作签名或预告？）"
    "（签名是给谁看的？）"

    "（凶手原本只约了一个，结果来了两个？）"
    "（若只约一个，另一个人为什么会跟来？）"

    "（让两个人穿一样的赤色春衫，是有意的？）"
    "（一模一样的衣服，会让远处的人分不清谁是谁。）"

    # ── 组间场景叙述 ──
    "我把手伸进口袋，摸到那本没读完的文库本。书脊已经有些松了。"

    # ── 组 3：动机（U5-M4／M7／M8／W1＋W2 并悬 · 4 条）
    #   ⚠️ U5-M3（因人设典 vs 因典杀人）为 ⏸ 待裁定——本组只呈现两读并悬，⛔ 不裁定
    "（是为了灭口——她们看见了什么？）"
    "（那两天她们一直在一起。看见的，两个人都会看见。）"

    "（是铲除继承顺位——有马之女？）"
    "（顺位这种东西，要写在纸上才算数。）"

    "（没有动机——他就是疯了？）"
    "（「疯了」不是答案，是放弃提问。）"

    "（还是说——先有了「双胞胎」这件事，才去找一个关于「双」的说法？）"
    "（又或者反过来：先定下了说法，再去找符合的人。）"
    "（这两条路，通向的不是同一个凶手。原作没有给出答案。）"

    # ── 补投（2026-10-10 · 通道 D 补投 · U-5）──
    #   U5-S6／S7（实施者候选）＋ U5-M9（"天使"的毁灭）——LCS 复核后确认的 3 张
    #   ⛔ 驳回走现象层：S6 只有机会无动机支点；S7 机会受限（D-23 地牢）
    #   ⛔ D-20 传导：椎月「执行」不是可选终点（L8368）
    #   ⚠️ M9 属叙述层事件（MOT-4），依 B-14 作独白，⛔ 不作可提交项
    "（菅彦——他有那个机会。）"
    "（有机会的人，这座宅子里不止一个。）"

    "（椎月——她做得到吗？）"
    "（她在地牢里。从那里走到湖边，要经过整座宅子。）"

    "（「也许拉斐尔的天使，其实是我们杀死的」——）"
    "（他说「我们」。他把自己，也算进去了。）"

    # [CG 挂点 · 2026-10-24 批 AY]「坐在走廊的长凳上等待…取出文库本」⇒ 05 方案A 横屏
    #   依据：05＝坐姿读书（场景化插图 1258×1400），本是 spr 立绘不可贴背景；
    #     批 AX 真机验证方案 A 成立、主人 2026-10-24 选定载体 A ⇒ 离线预烘焙为
    #     cg_kozuki_05_reading（images_cg_spr.rpy:1176 声明）。此处为**动作锚点**
    #     （「取出」），符合执行单铁律 11①（单发·非 POV 站位）；紧接既有
    #     cg_ev_queen_book 书封特写 ⇒ 中景→特写推进。
    "（没办法，我只好坐在走廊的长凳上等待。我取出带来的文库本——埃勒里·奎因的《荷兰鞋之谜》。）"
    scene cg_kozuki_05_reading with dissolve
    $ unlock_cg("cg_kozuki_05_reading")
    pause 1.5
    # [U03] 随身文库本（未解之物·无声写入——奎因签名权伏线，此处只记「带着」）
    $ add_clue("U03", title="随身文库本", text="香月随身带《荷兰鞋之谜》文库本。", category="U", silent=True)
    scene cg_ev_queen_book with dissolve
    $ unlock_cg("cg_ev_queen_book")
    pause 1.0
    scene bg_hall with dissolve
    "我可能在寂静的楼道里等了三十分钟左右吧，木更津终于出来了。他虽然绷着脸，但又透出一丝轻松。"
    kozuki "怎么样？"
    "我合上书问道。"
    kisarazu "很好。"
    "木更津一竖大拇指，但没做任何具体的说明。（我直觉他会保密到破案时为止。）"
    kisarazu "……你在看书吗？让你等了这么久，不好意思啊。"
    "木更津一瞬间露出了吃惊的表情，随后扑哧一笑。"
    kisarazu "啊，倒不如说是一次别有深意的偶合吧。"
    "（然而，关于这句话他也没有多做解释。）"
    kozuki "总觉得你是在故弄玄虚啊。好吧，接下来我们去哪儿？"
    kisarazu "回去啊。"
    kozuki "回去……那我干吗要跟着你出来啊。"
    kisarazu "这不是一次很好的散心嘛。在那种地方待上好几天的话，人都要疯了。偶尔也得换换空气嘛。"
    kisarazu "真拿你没办法啊。要不我们去祇园吧。"
    "木更津就像一个哄孩子的母亲。"
    kozuki "就等着你这句话呢！"
    "外面已是傍晚。街上亮起了一盏盏霓虹灯。"
    jump d7_night


# ============================================================
# [PASSAGE] d7_night（新增段）
#   原作位置：第八章 §1（L7081-7273）夜归·夕颜·菅彦醉话
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_hall
#   备注　　：「月色癫狂，宛如一把青刀」/ 夕颜=活祭说（今镜家没有「女性」）
# ============================================================
label d7_night:
    $ play_bg("d7_night")
    scene bg_hall with fade
    "回到苍鸦城是在九点过后。眺望夜晚的苍鸦城，这还是第一次。"
    "或许是灯光的作用，建筑整体发青发白。这庞然大物让人感到了一种阴森之气。"
    "（我似乎也能理解了，死神为何会栖息于此地。）"
    # ══════════════════════════════════════════════════════════════════
    # [真分支 · 2026-10-10 · 第 8 个分支点] 回屋之后的那一小段时间
    #   ⭐ 落点依据：既有旁白只一句带过「先回到自己的屋子」⇒ 留白
    #   ⭐ 三条路（想事／窗边／坐着）都**汇回**（⛔ 不改顺序：随后才去夕颜房）
    #   ⛔ 只插入本 call；既有「我先回到自己的屋子…」原文未动
    # ══════════════════════════════════════════════════════════════════
    call d7_night_point
    "我先回到自己的屋子，随后又造访了夕颜的房间。"
    # [批 7] d7_night 补铺：yugao @center（卧床憔悴服·「请进」应答）
    show expression spr_fit_alpha("spr_yugao_cl_bed") as spr_yugao at sprite_center
    # [回响BEG]（判据 35do：D7 夜归分支的下游回响）
    #   ⭐ 挂点：夕颜「请进」之前（她话少，但看得清）
    #   ⛔ 不判对错／不剧透／无数字（C3）／⛔ 不留假钩子（35dk）
    if getattr(store, "d7_night_path", None) == "sit":
        "（屋里比刚才更暗了。她大概一直没开灯。）"
    elif getattr(store, "d7_night_path", None) == "window":
        "（我身上还带着窗边那点寒气。）"
        # [A2 · 2026-10-10] 第 2 层回响（判据 35do）
        if getattr(store, "d7_night_window2", None) == "again":
            "（在外面多站了一会儿，手到现在还是凉的。）"
    elif getattr(store, "d7_night_path", None) == "think":
        "（屋里那盏灯我刚才忘了关。门一开，光就跟进来了。）"
    # [回响END]
    yugao "请进。"
    "我敲门后，从里面传出了纤弱的应答声。"
    kozuki "去湖边的准备做好了吗？"
    "我只把门打开一半。屋里很昏暗，大概是调低了灯的亮度吧。"
    yugao "没有。"
    kozuki "你打算服丧到几时，奥菲莉亚？还是说你必须在门外舞蹈？"
    "羽绒被微微一颤。"
    yugao "……到了明天，一切都会崩塌。"
    "这是夕颜的回答。这回答似乎竭尽了她的全力。"

    # [U93] 崩塌的预言（未解之物·无声写入——夕颜预告「明天崩塌」，内容与缘由她未说，不裁定预知还是哀语）
    $ add_clue("U93", title="崩塌的预言", text="服丧的夕颜对深夜来访的香月竭尽全力地说：「……到了明天，一切都会崩塌。」次日，麦卡托死亡。她为何能预先断言，此后再无人提起。", category="U", silent=True)

    kozuki "月色可是很美的。"
    $ play_sfx("door_close")
    "我合上门转身离去。"
    "（今晚月色癫狂，宛如一把青刀。）"
    scene cg_p2_atmo_01_moonlight_blade with dissolve
    $ unlock_cg("cg_p2_atmo_01_moonlight_blade")
    pause 0.8
    scene bg_hall with dissolve
    kozuki "啊，菅彦先生。"
    "来到楼梯前时，我和菅彦擦肩而过。只见他脚底晃晃悠悠，像是有点醉了。"
    # [批 7] d7_night 补铺：sugihiko @center（醉态·「脚底晃晃悠悠」）
    show expression spr_fit_alpha("spr_sugihiko_01_ne") as spr_sugihiko at sprite_center
    "（我以为菅彦从不饮酒，所以略有些意外。对了，在神经亢奋的时候他还会抽烟——饮酒也是同样的原理吧。）"
    sugihiko "香月先生。"
    "菅彦多少有些熟不拘礼地走到我身边。（看来此人属于借酒壮胆型。）"
    # [B2 接线 · 2026-11-08] 丁27 cg_sugihiko_drunk_truth：母单备注「菅彦醉态·借酒壮胆吐真言」，
    #   逐字对应上行「（看来此人属于借酒壮胆型。）」。⚠️ 本段 sugihiko @center 在屏，scene 清层
    #   ⇒ 演完回切 bg_hall＋菅彦重挂（表情仍 ne），与下方「乞求似的倾诉」接续。
    scene cg_sugihiko_drunk_truth with dissolve
    $ unlock_cg("cg_sugihiko_drunk_truth")
    pause 1.2
    scene bg_hall with dissolve
    show expression spr_fit_alpha("spr_sugihiko_01_ne") as spr_sugihiko at sprite_center
    sugihiko "雾绘就拜托你了。本来应该由我来保护她的，可是……"
    "菅彦乞求似的倾诉道。他语音还算清晰，情感之箍也似乎松弛下来。"
    kozuki "……是。我尽力而为。"
    "（虚无缥缈的声音从我嘴里漏出。只保住她的性命大概不难，但这应该不是菅彦希望我做到的事。）"
    sugihiko "最后，还不是得由你来保护她吗？"
    sugihiko "从否定玛利亚的那一刻起，我就已经完结了。"
    "（为了永生，人必须先去死——这是马勒的遗言。然而第一记木槌就已将菅彦击为尸骸，对他来说，久生只是虚幻之物。）"
    sugihiko "……木更津先生进展如何？"
    "他似乎在通过我观看木更津的影子。"
    kozuki "啊，他说他已经到了最后一步之前。我想明天他就能破案了。"
    sugihiko "是吗。"
    "菅彦一声叹息。不知从何时起他的身子靠在了墙上，好像站着也很累似的。"
    sugihiko "这么一来，那孩子也能得救了。她一定会得到祝福吧。"
    kozuki "如果是这样就好了……"
    sugihiko "我不希望再有任何人死去。"
    "（同感。）"
    "菅彦霍地从墙边直起身。"
    sugihiko "你喜欢夕颜小姐，对吗？"
    "他的嘴边绽放出笑容。突如其来的话语一瞬间令我措手不及。"
    kozuki "……是啊。"
    "我颔首道。（也许是的。不，应该是吧。总觉得菅彦的解释多半正中要害。）"
    "只见他的脸上多了几分阴沉。"
    sugihiko "夕颜小姐也很可怜啊。"
    kozuki "可怜？"
    sugihiko "那件事我们也是知道的，所以，尽管我们对她没有排外之心……"
    kozuki "是指养女这件事吗？"
    sugihiko "夕颜小姐其实就像一件活祭。"
    "（多半是酒精的关系，菅彦变得饶舌起来。放在平时他是绝对不会开口的吧。）"
    kozuki "这是怎么回事？愿闻其详。"
    sugihiko "御诸伯父明明有了静马这个儿子，还要收夕颜做养女，是有其深层原因的。"
    kozuki "不是单纯的养女吗？"
    sugihiko "不。香月先生，你看了今镜家的人员构成后有何感想？"
    kozuki "构成吗……我不太明白。"
    sugihiko "你没注意到吗？这里没有『女性』啊。"
    sugihiko "我的母亲也是如此——从外面嫁入今镜家的人都已早早谢世。"
    sugihiko "另外，血亲当中，不管是双胞胎，还是椎月姑母、雾绘，都绝无幸福可言。"
    kozuki "……这只是偶然吧。"
    "（然而，菅彦的话给了我沉重的压力。有马、伊都和畝傍的妻子都已经去世。而菅彦自己也在悲痛中失去了本该称之为妻子的女人。）"
    sugihiko "我也希望是这样，毕竟玛利亚的事是我的责任。可是，父亲和叔伯们好像相信这一点——因为他们都与各自的夫人死别了。"
    kozuki "但是，绢代夫人怎么说？她不是终享天年了吗？"
    sugihiko "最相信、最恐惧这一点的人，恰是我的这位祖母。"
    sugihiko "祖母得知过门的媳妇接连死去后，生怕下一个就是自己。而祖母亲自打破了这个迷信——只能说是一种讽刺了。"
    kozuki "收夕颜小姐做养女，是为了让她替代自己吗？"
    "（我说出了这个自己都不敢相信的想法。如今可是二十世纪也只剩下十年的现代了。）"
    sugihiko "可能是。因为力劝御诸伯父的就是祖母。"
    # [H58] 收养夕颜的推手
    $ add_clue("H58", title="收养夕颜的推手", text="御诸伯父肯收养夕颜，是祖母在旁力劝的。", category="H")
    "（这么说来，夕颜其实是替死鬼？她并非作为家庭的一员，而是作为绢代夫人的替身被招入了家门？就像对待一个人偶。）"
    kozuki "太过分了！"
    "充满感性的话情不自禁地脱口而出。"
    sugihiko "不过——我宁愿相信，她是作为迷信破除的象征被迎入家门的。"
    kozuki "这个解释未免太自以为是了。"
    sugihiko "我当然知道。可我只能这么想啊。"
    "菅彦自我辩解似的强调道，但只是平增了一分空洞。"
    kozuki "那么夕颜小姐知道这件事吗？"
    sugihiko "……不清楚。但是……"
    "他的话就此中断了。"
    "我撇下被家庭的重负压垮、垂首不语的菅彦，走上了楼梯。（我已经不想再说什么了。）"
    sugihiko "但是……如果……"
    "菅彦始终低着头，直到在我的视野中消失。"
    jump d7_date


# ============================================================
# [PASSAGE] d7_date（新增段）
#   原作位置：第八章 §2（L7275-7501）第7日·带夕颜上街
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_garden
#   备注　　：岚山/四条咖啡馆/「我们结婚吧」——尾声婚约的伏笔原点
# ============================================================
label d7_date:
    $ play_bg("d7_date")
    $ unlock_music("bgm_warm_waltz")
    # d7 岚山漫步视频（P2）
    $ i2v_cutscene("d7_arashiyama_walk", "movie/d7_arashiyama_walk.webm")
    scene bg_garden with dissolve
    # ⛔ 原此处 vfx_fog_on（P1-11）位置错误：挂在全屏视频段之前，scene/视频把粒子层清掉＝从未显示（2026-10-14 bug 复核撤除，1:1 注释保行号）
    # d7 教会漫步视频（P2）
    #   特效：淡雾（午后薄雾）
    # ⛔ 2026-10-15 vfx 接线清理：原 $ vfx_fog_on(alpha=0.12)——挂在全屏视频/movie 之前＝movie_cutscene 独立渲染、视频期间粒子不存在 ⇒ 从未显示；视频画面自带氛围。1:1 保行号零漂移（判据：看板 §五百三十九）
    $ i2v_cutscene("d7_church_walk", "movie/d7_church_walk.webm")
    # ⛔ 2026-10-15 vfx 接线清理：原 $ vfx_fog_off()——视频包裹死对收束，同上撤除
    $ vfx_fog_on(alpha=0.15)  # 特效 P1-11：冬日出街——枯木凄然，晨雾氤氲（🔴 2026-10-14 bug 修复：挪到实际渲染的对白段之前；原挂在 scene/视频前＝粒子被清从未显示。下行 `scene bg_cafe` 换场自动清层，无泄漏）
    # [批 6+] d7_date 开场：yugao_01_ne @center（穿黑礼服赴约基准）
    show expression spr_fit_alpha("spr_yugao_01_ne") as spr_yugao at sprite_center
    "（古人有云，早晨的第一遍鸡鸣能赶妖驱魔。然而，即便太阳升起、人已醒来，我的心中仍是一片暗淡。）"
    "（并非只是菅彦昨晚的那番话让我介怀。迄今为止发生的事、一切关联之物都令我心情沉重。）"
    "（不过，眼前已出现一缕曙光，虽然微弱朦胧。那是一种类似预感——近乎于确信的东西。）"
    "抬头看钟，已经过了十点。我整顿装束，来到了夕颜的房间。同时心里怀着一项决断。"
    "夕颜已经换好衣服，穿着与第二次见面时一样的黑色礼服。她看到我时，似乎有点吃惊。"
    yugao "香月先生，早上好。"
    "语声依旧无精打采。不过，在朝阳的掩映下，可以看出病怏怏的表情有了几分柔和。"
    # [态度回响] 只有 d2 你肯听完她那句"这宅子不太平"，她才用眼神认你。
    #   她冷古典，不道谢、不抱怨，只用一个眼神把当初那句话还回来。
    if getattr(store, "talked_to_yugao", False):
        "她抬眼看我，目光里有一点『我早说过吧』的意思——却半句责备也没有。"
    "我疾步走到床前，抓住夕颜的肩头。"
    kozuki "我再也不说去湖边了。我们上街逛逛吧。"
    "（这不容分说的态度或许强硬，但手段正当与否对现在的我来说并不重要。）"
    "夕颜似乎被我的气势所压倒，没怎么反抗就顺从了。"
    "我俩离开被终末的紧迫感所笼罩的苍鸦城，驾着 Piazza 车下山去了。"
    yugao "你还真是硬来啊。"
    "当周围稀稀落落有人家出现时，夕颜终于开口了。从她的话里感觉不到否定的意味。"
    kozuki "不这样的话，你就无法从壳中脱身了。"
    yugao "好老套的想法。"
    kozuki "请称之为古典的想法。"
    "夕颜面露卑屈的笑容，与平日的轻笑不同。我没有回应她，只是默默地打开了车上的立体声放音机。"
    "首先去的是岚山——曾经被誉为京都最美的地方。"
    "我俩下车后，沿岚峡的南岸步行。想是穿得单薄了，只觉冬风冷彻入骨。"
    "人流稀疏。引以自豪的红叶早已凋落，唯有枯木凄然峭立。存息于水墨画中的单色世界，正沿着河岸伸展开去。"
    "（如此时节，就连风光明媚的岚山，似乎也成了人生由秋入冬的象征。）"
    "我看着夕颜，但无法读懂她的反应。帽檐在她的眉目间落下了阴影。"
    "她只是凝望着桂川上掀起的一波波耀眼的涟漪，时而被鱼儿的跃声引得回头观看。"
    kozuki "你是第一次来岚山吗？"
    yugao "是的。……为什么带我来这里？"
    "我们已经持续行走了二十多分钟了。无论走到哪里，眼前都是一样的风景。"
    kozuki "你迟早会明白的。现在我们回车上去吧，越来越冷了。"
    "一阵风吹过了荒野。"
    scene bg_cafe_day_desat_3d with dissolve  # 3D资产A02：倒带演出·咖啡馆（单色版）
    # 咖啡馆倒带视频（P2）
    #   特效：淡雾 + 噪点（倒带的迷离感与记忆的褪色）
    # ⛔ 2026-10-15 vfx 接线清理：原 $ vfx_fog_on(alpha=0.18)——挂在全屏视频/movie 之前＝movie_cutscene 独立渲染、视频期间粒子不存在 ⇒ 从未显示；视频画面自带氛围。1:1 保行号零漂移（判据：看板 §五百三十九）
    # ⛔ 2026-10-15 vfx 接线清理：原 $ vfx_noise_on(alpha=0.08)——挂在全屏视频/movie 之前＝movie_cutscene 独立渲染、视频期间粒子不存在 ⇒ 从未显示；视频画面自带氛围。1:1 保行号零漂移（判据：看板 §五百三十九）
    $ renpy.movie_cutscene("movie/movie_cafe_dai.webm")  # 3D资产A02：咖啡馆倒带视频
    # ⛔ 2026-10-15 vfx 接线清理：原 $ vfx_noise_off()——视频包裹死对收束，同上撤除
    # ⛔ 2026-10-15 vfx 接线清理：原 $ vfx_fog_off()——视频包裹死对收束，同上撤除
    "两个小时后，我们走进了四条的咖啡馆。店面有两层，很宽敞，或许是周六的缘故，大多都是成双成对的年轻人。"
    "我点了两份摩卡咖啡。夕颜坐在我的对面。"
    kozuki "你还是很阴郁啊。心情无法好转吗？"
    yugao "仅靠眼睛感知的东西，不过是瞬间的虚幻罢了。"
    kozuki "沁入不了你的心灵吗？"
    yugao "因为是感情的问题。"
    "冷淡的回答。（莫非静马的死仍牢牢地占据着她的心灵？）"
    kozuki "你想留在那座宅子里吗？"
    yugao "我又没有其他可去的地方。"
    kozuki "可能被杀也不要紧吗？"
    "这时，侍者端来了热气腾腾的咖啡，打断了紧张的气氛。又一声叹息传来。"
    "（刚才的问题也许是令人痛苦的。然而，必须回那座宅邸，应该是程度更甚的拷问。）"
    "啜了一口眼前的咖啡，我目不转睛地注视起对面的女子。她外表看来十分坚毅——这大概要拜她身上的黑礼服所赐。"
    "不久，夕颜一边搅拌着咖啡，一边低声说道——"
    yugao "既然这是今镜家的宿命……"
    kozuki "你可没有今镜家的血统。"
    yugao "但是……"
    "（我自己都觉得这句话十分残酷。）"
    "夕颜脸朝下方。长长的黑发散落在桌面上。"
    yugao "我多半还是无法忘怀，所以……"
    kozuki "还真是巧言令色啊。不过，那件事是真的吗？"
    "始终停留在一圈圈奶油上的视线，再次移向了我。"
    yugao "你说什么？"
    kozuki "我曾以为你爱着静马先生。你们虽然是兄妹，但并没有血缘关系啊。恐怕你自己也相信是这样吧。"
    yugao "你说什么？"
    "夕颜反复问道。声音比刚才要响亮一些。"
    kozuki "夕颜小姐，你真的很悲伤吗？"
    "匙子的运动停止了。杯中发出了声响。"
    yugao "我……"
    kozuki "你真的爱静马先生吗？"
    "我连珠炮似的发问。（这是一场赌博。谎言与真实相隔一纸的一体化。）"
    kozuki "你的悲伤并非指向静马先生，而是指向面对静马先生之死的你自己，不是吗？"
    kozuki "这三天来你所做的不是对死者的吊唁，而是自我陶醉。静马先生的死只是一个符号。"
    "夕颜似乎感到了愤怒，但很快就克制住了自己。"
    yugao "你的话很过分啊。但是，我爱我的哥哥，比世上的任何人都爱。"
    # [批 6+] d7_date 情绪转折①：yugao_01_an 愤怒——「你的话很过分啊」
    show expression spr_fit_alpha("spr_yugao_01_an") as spr_yugao at sprite_center
    "（然而，表述得如此直接，反而暴露了她情绪上的混乱。）"
    kozuki "这是幻象！"
    yugao "你，想叫我崩溃吗？"
    "夕颜严厉地瞪视着我。这是她第一次表露出愤怒的情绪。"
    kozuki "这应该是你所希望的。这句话本身，不正是你一直在等待的吗？"
    kozuki "你把静马先生比作塞尔能。可是，塞尔能原本就是一个伪圣者啊。他领悟到的死，是幻想中才能抵达的真实。"
    yugao "不能因此……"
    kozuki "即使你自己没有认清这一点，但你的行动显示了你所有的心理——表明你的爱只是一场虚构的梦。"
    yugao "我为何一定要那样胡言乱语呢？"
    kozuki "因为你想通过这个梦，逃避逼迫而来的现实，不是吗？"
    "夕颜沉默了。（恐怕她已认清了真正的自己，但又不愿意承认吧。因为承认了，就如同亲手杀死了自己的哥哥。）"
    kozuki "静马先生反抗命运，雾绘小姐准备接受命运。而你是逃避命运——逃避以命运为名的现实。"
    yugao "我……"
    # [批 6+] d7_date 情绪转折②：yugao_01_sa 悲伤——崩溃边缘「我……」
    show expression spr_fit_alpha("spr_yugao_01_sa") as spr_yugao at sprite_center
    "夕颜的话含混不清。阴翳消失了，露出了底下的憔悴。"
    kozuki "你的一切行动的依据无非就是你自己。静马先生对你来说，反倒只是一个木偶。"
    yugao "不。"
    "夕颜在抗拒。"
    kozuki "是的。那是困扰着你的奇点方程式的唯一解。"
    yugao "所谓的解答，只能是自我破坏。"
    kozuki "不，是修复。"
    yugao "不。"
    "夕颜再次抗拒。她在竭尽全力地逃避。"
    kozuki "如果否定，你将万劫不复。"
    yugao "我……"
    kozuki "你应该也意识到了吧。"
    yugao "我……"
    kozuki "你的心里已经没有静马先生了！这不正是你刚才承认的事情吗？既然如此……"
    yugao "你想让我怎么办？"
    "夕颜进入了暂时性的歇斯底里。她的逻辑已然崩溃。"
    "嘭！"
    "我站起身的同时，用双手叩击桌面。"
    "店内的顾客纷纷向这边观望。尽管我俩被迫暴露在不期而至的目光中，但我的举动似乎有效地抑制了夕颜的情绪。"
    "见她已平静下来，我扶正眼镜，理了理衬衫的领口，随后说出了我的最终结论。"
    kozuki "我们结婚吧。"
    yugao "哈？"
    "也许是被我的气势所慑，也许是事出突然，夕颜面带茫然地看着我。"
    yugao "……这是什么意思？还是说……"
    kozuki "我是认真的。"
    "说完，我盯住了夕颜的眼睛。"
    yugao "为什么要这么做？"
    "她略有些结巴。我坐回椅中，进行了一番说明——这或许是一次决定性的、能左右今后命运的说明。"
    kozuki "这是唯一一个合乎逻辑的解决方法。我能够理解你，也只有我能够理解你。而且……我拥有你一直在追求的东西。"
    yugao "……这就是你的回答吗？"
    kozuki "是的。"
    "沉默向我们袭来。然而，我的视线绝没有离开过夕颜。她也是。"
    "我们就这样互相看着对方，大约有一分钟吧。"
    "当咖啡馆的背景音乐悠扬地在耳边响起时，夕颜将流散的长发撩向耳后。"
    yugao "……如果是这样的话。"
    # [批 6+] d7_date 情绪转折③：yugao_01_cl 平静——接受求婚「如果是这样的话」
    show expression spr_fit_alpha("spr_yugao_01_cl") as spr_yugao at sprite_center
    "她平静地点了点头。"
    # L853 已在咖啡馆倒带视频后关闭雾特效，此处不再需要重复关闭
    jump d7_report


# ============================================================
# [PASSAGE] d7_report（新增段）
#   原作位置：第八章 §3（L7503-7580）凯旋归·清原调查报告
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_room
# ============================================================
label d7_report:
    $ play_bg("d7_report")
    scene bg_room with dissolve
    "当我凯旋而归、回到房间时，就见木更津正躺在床上听唱片。"
    "是《イマカガミ》。那悲凄的旋律化为赋格，反复不断地涌现出来。"
    "（夕颜正在打点行李，准备离开这里。为了摆脱今镜家不祥的槛栏，她必须这么做——同时也是为了打破静马的虚像。）"
    kisarazu "辻村警部马上就要到了。"
    "冷淡的语气。连眼睛都还闭着。"
    kozuki "这是要结束了吗？"
    "我吃惊地问道。（等警部来了，一切是否都会得到解决呢？）"
    kisarazu "嗯。"
    "木更津点点头。这语声又好似神的审判，只是从中看不到一丝满足感。"
    kisarazu "真的要结束了。"
    "他反复确认似的说道。"
    kozuki "太好了。"
    kisarazu "对你来说是双重喜讯吧。"
    "木更津洞悉一切似的笑道。（对他来说，读出我的内心活动恐怕比小学算术还要简单。）"
    kozuki "希望是这样啦。"
    "我坦率地承认了。"
    "木更津忽地坐起身，举起了手边的资料袋。是一个茶色的事务用信封。"
    kisarazu "刚才清原君拿来了这个。"
    "（清原是木更津侦探社的社员，与我和木更津同年。）"
    kozuki "这是什么东西？"
    kisarazu "是我昨天托他们办的，有关麦卡托君的调查报告。"
    kozuki "麦卡托？他和这个案子有牵连？"
    "（麦卡托被列入嫌疑人名单了？这也是一个盲点，但同时我又觉得比较薄弱。）"
    kisarazu "从某种意义上说。"
    "木更津不再赘言。（直到最后的最后，还想藏一手吗？）"
    "（木更津即将完成的破解中究竟包含着怎样的波澜呢？面对不甚明朗的未来，我感到了隐隐的不安。）"
    kozuki "麦卡托是凶手？"
    kisarazu "不是。这样的话，不就跟麦卡托君的逻辑一样了吗？"
    "木更津大摇其头，那意思像是在说「别把我和麦卡托混为一谈」。"
    kisarazu "你迟早会知道的。现在我们去麦卡托君的房间吧。"
    # 特效 P1-6：丁达尔光束＝上浮光点，zorder 55 沉在光感底层不抢正文
    $ vfx_spark_on(count=60, speed=(-15, -40), drift=(-6, 6), zorder=55)
    "与不久前的那一天不同，外面没有下雪。从窗口倾泻而入的金色光辉，让人想到了天使降临的一幕。"
    "镇魂曲也已来到第三乐章，如弥撒曲一般光彩熠熠。与生命的凯歌相去甚远，却又充斥着无机质的安乐。"
    kisarazu "我最喜欢这一乐章。"
    "木更津大概听过了无数遍。他缓缓地站起身，拨起了唱片机的唱针。"
    $ vfx_spark_off()         # 特效 P1-6 收束
    jump ch2_makkato_dead


# ============================================================
# [PASSAGE] ch2_makkato_dead
#   原作位置：第八章 §3（L7581-7620）麦卡托之死
#   演出层　：CG ｜ 现场（死亡现场，I3 强制 CG）
#   素材　　：cg_makkato_dead_scene
#   产出　　：H13
#   备注　　：无头死尸+桌上人头 / 「他为什么会被杀！」
# ============================================================
label ch2_makkato_dead:
    $ play_bg("ch2_makkato_dead")
    $ unlock_music("blood_splash")
    $ unlock_music("bgm_death_quiet")
    scene bg_hall with dissolve
    "事有凑巧，我们在走廊上碰到了辻村警部。堀井刑警也跟在后面。"
    "木更津告知现在要去麦卡托的房间——其实就在隔壁，辻村也随同前往。"
    "（看来警部也预感到木更津即将破案。他的表情就像一个离峰顶咫尺之遥的登山家。）"
    "木更津敲了敲麦卡托房间的门。"
    "然而，没有回音。"
    "门没有锁……"
    "（似有轻微的齿轮龃龉之声从某处传来。木更津恐怕也已经意识到，自己的逻辑开始偏离了正轨。）"
    # [H51] 齿轮龃龉之声（U-7·C.1b）—— 现象（敲门无回音后）
    $ add_clue("H51", title="齿轮声", text="敲门无回音后，似有轻微的齿轮龃龉之声——齿轮联动，化作了庞大的传动装置。", category="H")
    "（咔嚓咔嚓……齿轮联动，化作了庞大的传动装置。）"
    # [U72] 传动装置（未解之物·无声写入——麦卡托房门外齿轮联动、化作了庞大的传动装置；它是什么、在何处、谁所造、此后如何，原作从不解释）
    $ add_clue("U72", title="传动装置", text="麦卡托房门外齿轮联动、化作了庞大的传动装置——它是什么、在何处、谁所造、此后如何，原作从不解释。", category="U", silent=True)
    "木更津迅速打开门。"
    scene cg_makkato_dead_scene with dissolve

    $ unlock_cg("cg_makkato_dead_scene")
    "铺陈于门后的世界——"
    "无头死尸，以及桌上的人头。"
    "那是麦卡托的头颅。"
    "（悲惨的结局已然启动，就连木更津也不可能防其于未然——正如谁也无法改变自己的命运一样。）"
    # [批 4] 麦卡托死现场：木更津惊怒 @left（麦卡托已死不铺）· B2 补接 2026-11-18：ne→an
    show expression spr_fit_alpha("spr_kisarazu_01_an") as spr_kisarazu at sprite_left
    kisarazu "他为什么会被杀！他应该知道自己有危险啊！"
    "木更津一脸愕然地喃喃自语。（胜利的预感急转直下，变成了悲剧的序章。）"
    "麦卡托的头上戴着印有商标的大礼帽，从低垂的帽檐下能看到那张因惊愕而扭曲的脸。"
    "圆睁的双目，仿佛在告诉我们，它们已经张开到了极限。"
    "加之躺倒在桌边的那具「无尾晚礼服」——我甚至有一种错觉，麦卡托如今还在说着玩笑话。"
    # [H50] 「无尾晚礼服」（U-7·C.1b）—— 现象（L6 入口：叙述者把人当物）
    $ add_clue("H50", title="无尾晚礼服", text="那具「无尾晚礼服」——我甚至有一种错觉，麦卡托如今还在说着玩笑话。", category="H")
    "肌肤还保有血色，看来遇害还不到一个小时。"
    # [伪解答投放 U7-E5] 门没锁＝凶手自由进出说 · 内心提出→现象自驳
    #   驳回＝现象（木更津同段已喊「他应该知道自己有危险」——明知危险的人不会夜夜不锁门）
    #   ⛔ 纪律：不用「身世」一词（身世揭露在下方 ch2_hat_testimony）；不触及 U7-E7 正向读法
    "（麦卡托的房门没有上锁。凶手就这么推门进来——）"
    "（……不对。连木更津方才都在喊，他应该知道自己的危险。明知有人要杀自己的人，会夜夜不锁房门吗？）"
    # 【接入】死亡现场回溯系统——麦卡托房间现场回顾
    "（站在这间房里，那阵齿轮声又响起来。）"
    pause 1.0
    call start_rewind_scene("makkato_dead")
    pause 1.0
    # [H13] 麦卡托死时戴着他的大礼帽（印有商标）——回溯后挂载（hidden_clue 由 finish_rewind 添加）
    $ add_clue("H13", title="大礼帽", text="麦卡托死在自己的房间：无头死尸倒于桌边，桌上的人头戴着他那顶印有商标的大礼帽。遇害不到一小时。", category="H")
    # [free_mode 勘验屏] 麦卡托房间现场自由查看（无物证、不集齐、点「离开」继续）

    # ============================================================
    # [U-7 通道④ 投放 · 2026-10-09] 麦卡托案／终局伪解独白（3 组 · 14 条）
    #   执行单：docs/02_系统设计/伪解答全投放实施设计_U-7档_20261009.md
    #   🔴 红线：⛔ 不得提书名／国名系列／比拟系统（第九章 L3）；⛔ 只写现象层
    #   🔴 U-2 验收标准：每组 ≤5 条，组间必须有场景叙述（MEMORY.md 23e）
    #   ⚠️ U7-F1~F6 为「叙述层」意象（齿轮／无尾晚礼服／镇魂曲／闭幕）
    #      ——依 B-14 作独白，⛔ 不作可提交项
    #   ⛔ 与既有 U7-E5 投放（上方 L1105-1109）不重复
    # ============================================================
    # ── 组 1：叙述层意象（U7-F1／F2／F3／F4 · 4 条）
    "（齿轮的声音是从哪里来的？）"
    "（我没有看见任何机器。可那声音，就在这间屋子里响着。）"

    "（桌上那具「无尾晚礼服」——）"
    "（我为什么要用衣服来称呼一个人？）"

    "（他好像还在说着玩笑话。）"
    "（死人不会开玩笑。是我在替他说话。）"

    "（镇魂曲已经到第三乐章了。）"
    "（是谁在放这首曲子？）"

    # ── 组间场景叙述 ──
    "窗外的天光很淡。房间里没有风，窗帘却轻轻晃了一下。"

    # ── 组 2：门与对局（U7-E6／F5／M1／M9 · 4 条）
    "（门没锁——是他自己没锁？）"
    "（一个知道自己有危险的人，会夜夜不锁房门吗？）"

    "（「胜方雾绘」——这是一场对局？）"
    "（若是对局，那就得有两个人在下。）"

    "（麦卡托是唯一有能力拆穿这一切的人。）"
    "（所以他也必须死。）"

    "（——「闭幕。」）"
    "（全书最后两个字。是谁说的？）"

    # ── 组间场景叙述 ──
    "我把手放在门框上。木头是凉的。"

    # ── 组 3：动机与 WHY（U7-M6／M7／W1／W2／W3 · 5 条）
    "（是为了灭口——他知道得太多了？）"
    "（知道得多的人，在这座宅子里活不长。）"

    "（没有动机——他就是疯了？）"
    "（这句话一出口，动机这一栏就空了。）"

    "（知道身世的人，为什么还是被杀了？）"
    "（——知道，不等于被允许说出来。）"

    "（为什么这一案必须死三个人？）"
    "（三个人，三张不同的脸。凶手要抹掉的，不只是命。）"

    "（雾绘为什么自刎？）"
    "（她握刀的手很稳。稳得像是在完成一件早就想好的事。）"

    # ── 补投（2026-10-10 · 通道 D 补投 · U-7）──
    #   U7-E11／S2／S5——LCS 复核后确认未投的 3 张
    #   ⛔ U7-E11 依 H15 同族纪律：⛔ **不得硬否**（"本层提不出解释"≠"被否掉"）
    #   ⛔ S2／S5 为「可行但无动机」的弱候选，⛔ 不升格为实施者
    #   ⛔ 不点破「雾绘＝他杀」（那是 P-D1 的开放项，⛔ 不得裁定）
    "（那一刀，真是她自己握的吗？）"
    "（……这一层说不出更多了。它只能停在这里。）"

    "（木更津那天回来了。他有那个机会。）"
    "（有机会的人，和动手的人，不是一回事。）"

    "（夕颜也有机会。）"
    "（有机会的人越多，这条线就越不像答案。）"

    call play_investigation("makkato_room")
    jump ch2_hat_testimony


# ============================================================
# [PASSAGE] ch2_hat_testimony
#   原作位置：第八章 §3（L7621-7681）椎月之子揭露
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_hall
#   备注　　：麦卡托=龙树赖家=椎月与龙树茂久之子 / 木更津追悔
# ============================================================
label ch2_hat_testimony:
    $ play_bg("ch2_hat_testimony")
    $ unlock_music("paper")
    $ unlock_music("bgm_testimony")
    scene bg_hall with dissolve
    tsujimura "这话是什么意思？"
    "警部问道。（相比麦卡托的死，他似乎对木更津的态度变化更感到吃惊。）"
    tsujimura "是问这个『为什么』的意思吗？"
    kisarazu "他应该清楚自己的命运。谁知……为什么会变成这样……"
    "木更津语速飞快，浑然忘我似的不断絮叨着。"
    tsujimura "『命运』吗？"
    kisarazu "他……这位麦卡托君，是椎月的儿子。"
    tsujimura "麦卡托？"
    "辻村叫起来。（看来警部颇为意外。）"
    tsujimura "到底是怎么回事？"
    # [B2 接线 · 2026-11-08] 丁25 cg_makkato_lineage_reveal：母单备注「麦卡托＝椎月之子·血统揭示」，
    #   对应下文木更津出示报告、揭示「麦卡托＝龙树赖家＝椎月与龙树茂久之子」。该真相已由 D7
    #   揭示层台词（本 label）讲明，CG 作揭示画面不属提前泄底（原作 L7621-7681 椎月之子揭露段）。
    #   ⚠️ scene 清层 ⇒ 演完回切 bg_hall，木更津/辻村立绘照原样接续。
    scene cg_makkato_lineage_reveal with dissolve
    $ unlock_cg("cg_makkato_lineage_reveal")
    pause 1.2
    scene bg_hall with dissolve
    kisarazu "龙树赖家……这是他的本名。『龙树』是父亲那边的姓。"
    "（我再次打量麦卡托的脸。莫非他也是深受今镜家血统束缚的人之一吗？）"
    "（我想起了麦卡托得知日纱是椎月时的激烈反应——之前他从未显露过那么有失气度的表情。）"
    "（如今我能够理解了。没有人不会为母亲的死哭泣。）"
    kisarazu "我调查了椎月的血亲，同时也调查了麦卡托君的来历。结果就在这些报告里。"
    "木更津把信封递给辻村，手势中透出焦燥之感。不过，他好像恢复了镇静。"
    kisarazu "然后，这两份报告的结论是一样的。"
    "警部「哗哗」翻过几页报告书，大致浏览了一遍。"
    tsujimura "龙树茂久——也就是椎月私奔的对象，四年前去世了。椎月生下孩子后也是下落不明。"
    tsujimura "而这位椎月和龙树茂久的孩子，就是麦卡托君。"
    kisarazu "没错。我等之外的一切，都归结于这个『今镜』。真的很可怕，不是吗？"
    # [批 4·B2 补接 2026-11-18] ch2_hat_testimony 此前无立绘（scene bg_hall 已清空）；
    # 原计划（2026-10-20）「出图后替换 d7_church 回退帧」漏了此处。fe＝恐惧/颤抖，对上「当真颤抖了起来」。
    show expression spr_fit_alpha("spr_kisarazu_01_fe") as spr_kisarazu at sprite_left
    "木更津当真颤抖了起来。"
    tsujimura "麦卡托……"
    "警部抬起头，将资料放回信封。"
    kisarazu "他恐怕知道自己的身世。正因为如此，我才认为他不会轻易被人杀掉。"
    kisarazu "然而，我设想得过于乐观了。明明我已经知晓了一切。"
    "木更津追悔莫及。（对他来说，这次的失态也许比多侍摩开棺一事更为严重。）"
    kisarazu "到头来，在这桩案子里，我好像直到最后都没能占据先手。"
    kisarazu "就连将死对方的一手，也不得不听从对奕者的解说。"
    "木更津垂头丧气。这是他败给自身极限时的姿态。"
    # 麦卡托房间的物证此时已入手，趁木更津仍在场可以出示。
    if not renpy.is_skipping() and persons_with_evidence_to_offer("d7", ["kisarazu"]):
        menu:
            "（把物证给木更津看。）":
                call start_evidence_present("d7", ["kisarazu"]) from _return_d7_present_to_kisarazu
            "（先听警部怎么说。）":
                pass
    tsujimura "那凶手是谁？"
    kisarazu "在悲剧已成为现实的如今——教堂应该给我们出示了答案。"
    "木更津沉静地答道。随后，他默默地迈开了步子。"
    jump node_n2


# ============================================================

# ============================================================
# [PASSAGE] node_n2
#   原作位置：第八章末 · N2 · 改编节点（Q2 待裁定）
#   交互层　：★ 选择点 N2（v2：四选一 · R05 门控 → 正确 n2_correct／其余 n2_wrong）
#   演出层　：AVG ｜ 背景复用（会客厅 bg_hall · 表决）
#   素材　　：bg_hall
#   产出　　：L2（选对）／L1·E1 演出说（选错 → 终局画面 → 回档）
#   备注　　：★ 状态机闸门接线；autosave n2 独立槽位。Q2 采纳对质 UI 时替换为 confrontation_panel。
# ============================================================

#=============================================================================
# [SOURCE-REF] node_n2
#=============================================================================
# ============================================================
label node_n2:
    $ node_autosave("n2")  # 选择点前自动存档（真相圣经 L770 独立槽位）
    $ play_bg("node_n2")
    $ unlock_music("heartbeat")
    $ unlock_music("bgm_confront")
    scene bg_hall with dissolve
    "吊灯在头顶上晃了一下。"
    "（麦卡托先生留下的那第七种解答，还在我耳朵里。）"
    # 🔴 Week 3 主线联动：作答前强制翻开手账「推理钥匙」页，回顾 R05 第七种解答
    #   纯演出层——不改 menu 判定；ESC 关闭后继续追问
    call journal_forced(8, "（我翻开手账，把麦卡托留下的第七种解答又看了一遍。）")
    kisarazu "香月君。"
    kisarazu "写那两封信的人——他到底想做什么？"
    # v2：保持四选一（Q2 待裁定）
    # 待 Q2 裁定采纳完整版对质 UI 时，替换为：
    # call screen confrontation_panel(
    #     left_character="木更津",
    #     right_character="麦卡托（已死）",
    #     evidence_slots=["R05", "H25", "H26"],
    #     on_correct="n2_correct",
    #     on_wrong="n2_wrong"
    # )
    menu:
        "「……想让侦探看见这一切。」" if has("R05"):
            jump n2_correct
        "「想让侦探别来。」":
            jump n2_wrong
        "「想嫁祸给伊都。」":
            jump n2_wrong
        "「我不知道。」":
            jump n2_wrong


# ============================================================
# [PASSAGE] n2_correct
#   原作位置：（改编）
#   交互层　：结算
#   演出层　：过场 ｜ 转场
#   素材　　：—
#   产出　　：L2
#   备注　　：选对升层 → 第二层（状况构筑）
# ============================================================

#=============================================================================
# [SOURCE-REF] n2_correct
#=============================================================================
# ============================================================
label n2_correct:
    $ play_bg("n2_correct")
    $ unlock_music("bird")
    $ unlock_music("bgm_journey")
    kazuki "「……想让侦探看见这一切。」"
    kisarazu "嗯。"
    kisarazu "不是命案引来了侦探。"
    kisarazu "是侦探被请来了，才有的这一连串命案。"
    "（我答对了。）"
    "（可是这一次，我没有觉得高兴。）"
    # [P0-3 成组静默锁定] L2 确认组校验：R05 集齐才允许升层
    if not check_layer_lock(2):
        jump node_n2
    # [L2] 第二层：状况是被构筑的
    $ set_layer(2)
    jump ch2_show_genealogy


# ============================================================
# [PASSAGE] n2_wrong
#   原作位置：（改编）
#   交互层　：结算（选错即终局 → 回档）
#   演出层　：过场 ｜ 黑场
#   素材　　：—
#   产出　　：L1
#   备注　　：终局画面：黑屏 2 秒 → 一句话 → 两个按钮
# ============================================================

#=============================================================================
# [SOURCE-REF] n2_wrong
#=============================================================================
# ============================================================
label n2_wrong:
    $ play_bg("n2_wrong")
    $ unlock_music("heartbeat")
    $ play_sfx("heartbeat")
    kisarazu "……不对。"
    kisarazu "再想想。"
    "（他不再说话。门厅里只剩下吊灯轻轻晃动的声音。）"
    $ set_layer(1)
    call show_ending(layer=1)
    scene black with dissolve
    pause 2.0
    # 2026-09-15 G-05：终局画面统一走 ending_screen（文案/A.5 必须句/按钮集中渲染）
    $ _ending_ret = renpy.call_screen("ending_screen", layer=1)
    if _ending_ret == "retry":
        jump node_n2
    else:
        # [结局剧情区] 停层收束后、谱系图前——主人后续填写（空壳零副作用；e1_outro 定义在 d4_sizuma.rpy）
        call e1_outro
        jump ch2_accept_ending


# ============================================================
# [PASSAGE] e1_outro —— 定义见 d4_sizuma.rpy（2026-09-15 统一命名：
#   n1_after_curtain ＋ n2_after_curtain 合并，E1 演出说停层收束剧情区双入口单区）
# ============================================================


# ============================================================
# [PASSAGE] ch2_accept_ending
#   原作位置：（系统）
#   交互层　：就此结束
#   演出层　：过场 ｜ 转场（→ 谱系图）
#   素材　　：—
#   产出　　：—
#   备注　　：★ 命名加 ch2_ 前缀，避免与 ch01 的 accept_ending 重名。
#            ｜ 2026-09-16 修正口径（落差表 ⚠️ 项）：原记「过场｜黑场」过度声明——本段为纯跳转，暗场转场由下游 ch2_show_genealogy 的 scene black 执行。
# ============================================================

#=============================================================================
# [SOURCE-REF] ch2_accept_ending
#=============================================================================
# ============================================================
label ch2_accept_ending:
    $ play_bg("ch2_accept_ending")
    scene black with dissolve
    call screen genealogy_screen
    jump n3_end_forever


# ============================================================
# [PASSAGE] ch2_show_genealogy
#   原作位置：（系统）
#   交互层　：谱系图
#   演出层　：过场 ｜ 谱系
#   素材　　：—
#   产出　　：—
#   备注　　：★ 命名加 ch2_ 前缀，避免与 ch01 的 show_genealogy 重名
# ============================================================

#=============================================================================
# [SOURCE-REF] ch2_show_genealogy
#=============================================================================
# ============================================================
label ch2_show_genealogy:
    $ play_bg("ch2_show_genealogy")
    $ unlock_music("bgm_void_mystery")
    scene black with dissolve
    call screen genealogy_screen
    jump ch03_start


##############################################################################
# 本切片素材缺口清单（复用原版）
# ---------------------------------------------------------------------------
# CG（5）：cg_makkato_arrive / cg_lake_boat / cg_hisae_record
#          cg_makkato_lecture（cg_makkato_dead 已于 2026-10-12 m05631③ 下屏，见 :136）  # 🔁 2026-10-23 改名 cg_makkato_chapel（画面＝生前立绘·礼拜堂，原名 dead 误导）
# bg（5）：bg_hall（复用 ch01）/ bg_garden / bg_lake / bg_room（复用）
#          bg_hisae_room
# 另：cg_dawn_wide
# UI（工程侧）：★ confrontation_panel（Q2 若裁定采纳完整版对质 → 需实现）
##############################################################################


# ============================================================
# [PASSAGE] ch03_start
#   原作位置：（系统 · 章节切换）
#   交互层　：—
#   演出层　：过场 ｜ 转场（第三日切章 → 教堂）
#   素材　　：—
#   产出　　：—
#   备注　　：★ 2026-09-16 补头（体检④清零）：纯跳转编排段，scene 在下游 ch3_church_arrive。
# ============================================================================

#=============================================================================
# [SOURCE-REF] ch03_start
#=============================================================================
# ============================================================
label ch03_start:
    $ play_bg("ch03_start")
    jump ch3_church_arrive


##############################################################################
# ============================================================
# [PASSAGE] ch3_church_arrive
#   原作位置：第九章 · 第1节（教堂）（L7681–8321 · 第九章）
#   交互层　：无（过场）
#   演出层　：CG ｜ 现场（教堂内景，最终现场）
#   素材　　：cg_church_final
#   产出　　：—
#   备注　　：★ v2 轻微改动：删"等待观众"（L63）；保留"准备好了"
#            依据：H.3.4b 判据② 抽象-应用转换留玩家
# ============================================================

#=============================================================================
# [SOURCE-REF] ch3_church_arrive
#=============================================================================
# ============================================================
label ch3_church_arrive:
    # ---- d7 教会最终抵达视频（P2）· 2026-10-08 接入 ----
    #   ⛔ 原代码错位写在 label 之前的注释块内（永不可达，视频从未播放）；
    #      规格（视频过场需求包_修复版）明写「在 ch3_church_arrive label 开头插入」→ 照做。
    #   特效：飘雪（雪夜教堂氛围）
    # ⛔ 2026-10-15 vfx 接线清理：原 $ vfx_snow_on(count=70, speed=(30, 75))——挂在全屏视频/movie 之前＝movie_cutscene 独立渲染、视频期间粒子不存在 ⇒ 从未显示；视频画面自带氛围。1:1 保行号零漂移（判据：看板 §五百三十九）
    $ i2v_cutscene("d7_church_arrival", "movie/d7_church_arrival.webm")
    # ⛔ 2026-10-15 vfx 接线清理：原 $ vfx_snow_off()——视频包裹死对收束，同上撤除
    $ play_bg("ch3_church_arrive")
    $ unlock_music("bell_big")
    $ unlock_music("bgm_church")
    scene cg_church_final with fade
    $ unlock_cg("cg_church_final")
    "我们紧紧跟着木更津。"
    "因麦卡托的死而鸣响的丧钟，终于将迎来由木更津导演的最后一幕。然而，他步履缓慢，仿佛不愿向教堂走去似的。"
    "并非不能理解。因为木更津具象化的败北恐怕正在那里等着他。"
    "我催促木更津，不料他却停下了脚步。"
    # v2 改动：原文"kisarazu '已经晚了。一切准备都已就绪。接下来的就只是等待观众了。'"
    #           删"等待观众"——这是暗示凶手意图的抽象-应用连接句
    kisarazu "……准备已经齐了。"
    "是凶手吗……"
    "我看着木更津。警部和堀井刑警也在追问。"
    kisarazu "是啊。"
    "木更津点头，随后迈入楼梯，发出了'嘎吱'的声响。"
    jump ch3_makkato_explanation


##############################################################################
# ============================================================
# [PASSAGE] ch3_makkato_explanation
#   原作位置：第九章 · 第1节（木更津推理）（L7681–8321 · 第九章）
#   交互层　：★ 发现式问答（v2 关键改动 · 材料投放）
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_chapel_day
#   产出　　：—（材料准备，不产出 R 类；R 类留给玩家自己拼）
#   备注　　：★★ P0 · 违反 H.3.4b 全部四条的原独白段
#            v2 改法：木更津只列现象元素（材料 A），不列十作名，不连线，不给结论
# ============================================================

#=============================================================================
# [SOURCE-REF] ch3_makkato_explanation
#=============================================================================
# ============================================================
label ch3_makkato_explanation:
    $ play_bg("ch3_makkato_explanation")
    $ unlock_music("paper")
    $ unlock_music("bgm_deduction")
    scene bg_chapel_candle_3d with dissolve  # 3D资产A06：礼拜堂烛光动态版
    # 礼拜堂烛光视频（P2）
    #   特效：光点（烛光摇曳的微尘）
    # ⛔ 2026-10-15 vfx 接线清理：原 $ vfx_spark_on(count=50, speed=(-10, -35))——挂在全屏视频/movie 之前＝movie_cutscene 独立渲染、视频期间粒子不存在 ⇒ 从未显示；视频画面自带氛围。1:1 保行号零漂移（判据：看板 §五百三十九）
    $ renpy.movie_cutscene("movie/movie_chapel_candle.webm")  # 3D资产A06：礼拜堂烛光动态视频
    # ⛔ 2026-10-15 vfx 接线清理：原 $ vfx_spark_off()——视频包裹死对收束，同上撤除
    scene bg_chapel_day with dissolve
    # [2026-10-20 启用素材] 011→cg_chapel_altar_candles：祭坛·十字架·成排烛台·圣像
    #   （原 cjk_cg_011，零引用落盘备用素材；=bg_chapel_day 的 CG 级增强，⛔ 纯空镜、无人物、无剧透）
    scene cg_chapel_altar_candles with dissolve
    $ unlock_cg("cg_chapel_altar_candles")
    pause 1.0
    # ---- 2026-10-23 复活美术债（m05631③ 路径 B：移挂礼拜堂段）----
    #   画面＝生前麦卡托立绘（高顶礼帽黑斗篷手杖）＋木十字架成排长椅 ⇒ 与本章教堂场景吻合；
    #   接在祭坛空镜之后：空镜（场）→ 生前麦卡托定格（人）→ 推理秀开场，
    #   并与 ch2_makkato_dead 段的死亡现场形成「生死对照」（原 2026-09-20 设计意图）。
    scene frame_cg_makkato_chapel with dissolve
    $ unlock_cg("cg_makkato_chapel")
    pause 1.2
    scene bg_chapel_day with dissolve
    $ vfx_snow_on(count=100, speed=(50, 120))  # 特效 P1-9：礼拜堂冬景——推理秀段，窗外飘雪（🔴 scene 后挂载——前面的 scene 会清 main layer；本段对白持续带雪直至跳 wall）
    # [批 6+] ch3_makkato_explanation 前置段：kisarazu_01_ne @center（木更津材料投放基准）
    show expression spr_fit_alpha("spr_kisarazu_01_ne") as spr_kisarazu at sprite_center
    "在这件案子里……"
    "他语气平和，就像刑侦剧中的旁白音。"
    "这件案子里有许多小道具，而且还是我们乍看没有必要、没有任何意义的道具。"
    "木更津中断了话语。"
    "他在大厅向右折，走入去往教堂的晦暗通道。周围回荡起了阴森而又颇具音效的脚步声。"
    # [2026-10-20 启用素材] 014→cg_cellar_arch_figure：地下石拱廊·壁烛·尽头的光与人影
    #   （原 cjk_cg_014，零引用落盘备用素材；⛔ 远景人影、无面部，与「晦暗通道」正文同频）
    scene cg_cellar_arch_figure with dissolve
    $ unlock_cg("cg_cellar_arch_figure")
    pause 1.5
    scene bg_chapel_day with dissolve
    "各桩命案里都有特征明显的装饰，这显然是凶手的布置。"
    "木更津一口气说了下去。这时已没有人再插嘴。"
    # v2 改动：木更津只列现象元素，不解释、不连线、不列十作名
    # 原文（L94-100）："首先伊都——被砍下脚，装上了甲胄的铁靴。是的。砍脚不是目的，
    #                  凶手砍脚是为了能穿上铁靴……接着是有马……"
    # v2：删除"凶手砍脚是为了能穿上铁靴"这类连接句
    kisarazu "伊都。脚，被砍了。甲胄的铁靴，套在断脚上。"
    kisarazu "有马。密室。橘核。"
    # [P1-D 零件回收补法 1 · 2026-10-03] 孔不是废道具——A4 丝线机关说被否时
    #   它没作废：L3 里这个孔真的被用了，穿过去的是橘核（L8046–8052／U1-A4）。
    #   ⛔ 只给「孔还存在」这一现象事实，⛔ 不连线、不指凶手、不新增 Flag（H18 本就存在）。
    #   ⛔ 守住 v2 改动纪律（见上方注释）：木更津只列现象，不解释、不连线。
    kisarazu "门扉上有个孔。"
    kisarazu "畝傍。脸，被白粉涂得雪白。裸体。"
    kisarazu "多侍摩。棺材。"
    kisarazu "加奈绘、万里绘。孪生。"
    kisarazu "日纱。唱片——《美国》。"
    kisarazu "麦卡托。帽子。"
    "（他看着我们。）"
    kisarazu "……这是些什么？"
    # v2 新增：玩家主动连关系（发现式问答）
    menu:
        "「……凶手的道具。」":
            jump ch3_wall_materials
        "「……凶手的记号。」":
            jump ch3_wall_materials
        "「……我不知道。」":
            jump ch3_wall_materials


##############################################################################
# ============================================================
# [PASSAGE] ch3_wall_materials
#   原作位置：第九章（L7730 木更津裸列举九要素；「砖/墙」比喻＝旧版游戏自创，2026-11-06 撤）
#   交互层　：无（粉笔浮现式旁白推进 · 2026-11-06 主人 m04890 裁定）
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_chapel_day
#   产出　　：—（材料准备，不产出 R 类）
#   备注　　：★ 物象词随旁白逐条淡入（show text），短语＝木更津刚念过的原句压缩；
#            ⛔ 无书名/人名对应（比拟留给 ch3_truth_reveal）、无假设卡、无菅彦块（H14 第九天才发生）、
#              无计数表达（零分母）；旧 wall_panel/wall_hints 已退役（git rm，历史可回溯）。
# ============================================================

#=============================================================================
# [SOURCE-REF] ch3_wall_materials
#=============================================================================
# ============================================================
label ch3_wall_materials:
    $ play_bg("ch3_wall_materials")
    $ unlock_music("paper")
    $ unlock_music("bgm_church")
    scene bg_chapel_day with dissolve
    $ vfx_snow_on(count=100, speed=(50, 120))  # 特效 P1-9（续）：场景切换清层后补回飘雪（雪贯穿推理秀至 ch3_makkato_conclusion 前）
    # 🔴 2026-11-06 主人 m04890 裁定：旧「十块砖」交互面板退役（wall_panel/wall_hints 已 git rm）——
    #   菅彦「十字架」块剧透第九天 H14（面板打开时菅彦还活着）、逐砖连线违反 v2 纪律（1685：只列现象，
    #   不解释、不连线、不列十作名）、砖喻为游戏自创（原作 L7730 只有裸列举）。改为「粉笔浮现式」：
    #   物象词随旁白逐条淡入；短语压缩自木更津原句（1689-1700），「地狱之门」沿用第三章既有事实；比拟留给 ch3_truth_reveal。
    #   2026-11-07 整段清 AI 腔：删「我在心里把他念过的东西摆出来」＝解释 UI 演出的元叙述，九词直接裸列举（原作 L7730）。
    show text "{size=42}靴子{/size}" as chalk1 at Position(xalign=0.5, yalign=chalk_yalign(1)) with dissolve
    "（甲胄的铁靴，套在伊都的断脚上。）"
    show text "{size=42}密室{/size}" as chalk2 at Position(xalign=0.5, yalign=chalk_yalign(2)) with dissolve
    "（地狱之门，从内侧反锁。）"
    show text "{size=42}橘核{/size}" as chalk3 at Position(xalign=0.5, yalign=chalk_yalign(3)) with dissolve
    "（散落在有马尸体周围的橘核。）"
    show text "{size=42}白粉{/size}" as chalk4 at Position(xalign=0.5, yalign=chalk_yalign(4)) with dissolve
    "（畝傍的脸，涂得雪白。）"
    show text "{size=42}裸体{/size}" as chalk5 at Position(xalign=0.5, yalign=chalk_yalign(5)) with dissolve
    "（浴池中的静马。）"
    show text "{size=42}棺材{/size}" as chalk6 at Position(xalign=0.5, yalign=chalk_yalign(6)) with dissolve
    "（棺中无头的多侍摩。）"
    show text "{size=42}孪生{/size}" as chalk7 at Position(xalign=0.5, yalign=chalk_yalign(7)) with dissolve
    "（湖上的加奈绘与万里绘。）"
    show text "{size=42}美国{/size}" as chalk8 at Position(xalign=0.5, yalign=chalk_yalign(8)) with dissolve
    "（日纱头旁的唱片。）"
    show text "{size=42}帽子{/size}" as chalk9 at Position(xalign=0.5, yalign=chalk_yalign(9)) with dissolve
    "（麦卡托至死戴着的大礼帽。）"
    "（谁都没有再开口。）"
    python:
        for _i in range(1, 10):
            renpy.hide("chalk%d" % _i)
    jump ch3_makkato_conclusion


##############################################################################
# ============================================================
# [PASSAGE] ch3_makkato_conclusion
#   原作位置：第九章 · 第2节（木更津结论）（L7681–8321 · 第九章）
#   交互层　：无（材料投放 · 段 A）→ 玩家连见 ch3_conclusion_desc（v2 落地 · 2026-10 B 类修复）
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_chapel_day
#   产出　　：—（材料层，不产出 R 类；R 类留给 ch3_truth_reveal）
#   备注　　：★★★ P0 · 原 88 行独白直接说破凶手/动机/手法
#            v2 拆两段：
#              · 段 A（L141-161）：材料投放——木更津只给事实（"她不懂日语"）
#              · 段 B（L162-180）：玩家主动连——反问驱动，木更津只答材料
#            关键改动：木更津**不说破"凶手是雾绘"**；只摆事实，让警部说出
# ============================================================

#=============================================================================
# [SOURCE-REF] ch3_makkato_conclusion
#=============================================================================
# ============================================================
label ch3_makkato_conclusion:
    # d7 教会真相揭示视频（P1，4段连续）
    #   特效：暗金闪（推理揭示转场）+ 飘雪（礼拜堂冬景）
    # ⛔ 2026-10-15 vfx 接线清理：原 $ vfx_snow_on(count=80, speed=(40, 90))——挂在全屏视频/movie 之前＝movie_cutscene 独立渲染、视频期间粒子不存在 ⇒ 从未显示；视频画面自带氛围。1:1 保行号零漂移（判据：看板 §五百三十九）
    $ i2v_cutscene("d7_church_truth_reveal_p1", "movie/d7_church_truth_reveal_p1.webm")
    $ i2v_cutscene("d7_church_truth_reveal_p2", "movie/d7_church_truth_reveal_p2.webm")
    $ i2v_cutscene("d7_church_truth_reveal_p3", "movie/d7_church_truth_reveal_p3.webm")
    $ i2v_cutscene("d7_church_truth_reveal_p4", "movie/d7_church_truth_reveal_p4.webm")
    $ vfx_flash("#b8924a", hold=0.12, fade_in=0.25)  # 暗金闪转场
    # ⛔ 2026-10-15 vfx 接线清理：原 $ vfx_snow_off()——视频包裹死对收束，同上撤除
    scene cg_p2_atmo_05_chapel_candle with dissolve
    $ unlock_cg("cg_p2_atmo_05_chapel_candle")
    pause 0.8
    scene bg_chapel_day with dissolve
    $ play_bg("ch3_makkato_conclusion")
    $ unlock_music("bgm_reveal")
    scene bg_chapel_day with dissolve
    "这是……"
    "木更津曾指出，凶手迄今为止的一切行为都只为这一目的而来。"
    "往昔，有可能存在被演绎得如此完美的艺术吗？"
    "菅彦的头颅被供奉在圣坛之上。"
    # [伪解答投放 M7] 仪式/宗教说 · 悬置形态（提出后不收敛——弱否伪解答，§5.2 可选）
    "（十字架、圣坛、地面上的古文字……若说这一切是一场仪式，倒也说得通。）"
    "（可仪式，是为谁而设？——没有答案的假设，先放在这里。）"
    # [时间轴 U11] 案⑥ 麦卡托＋菅彦（第7天）── F.5 未标时刻，教堂最终现场（麦卡托已死于
    #   「丧钟」段、菅彦头颅供奉圣坛），按夜推定空白；同日昼在场（麦卡托推理秀/教堂解答）。
    $ add_timeline_mark(7, 1, False)
    $ add_timeline_mark(7, 0, True)
    "[DARK_LINES['BLANK_20']]"
    $ unit2d_reveal_unit(7)  # 22.3 矩阵：U-7 共犯可行性解锁
    "'《埃及十字架之谜》完成了。'木更津平静地低语道。"
    "太初有言，言与神同在，言就是神。"
    "然而，语言并不存在。有的只是神与寂静。"
    "不久，有人以语言打破了寂静。"
    "是木更津。"
    # ---- 段 A：材料投放 ----
    # 原文（L141-161）："「这是雾绘的美学。」木更津喃喃自语……「凶手不是不识字，
    #                    而是不识日语。」……"（直接给结论）
    # v2：木更津只给事实层材料，不给"凶手是雾绘"
    "木更津在长凳上坐下。他语调淡然，甚至连略带自嘲的笑容也没有。"
    "说起来，我本应该更早地知道什么。线索十分充足。"
    "「线索？」我问道。"
    kisarazu "[[kana:伊都]]的抽屉。脚藏在里面。上面压着一封信——给河原町侦探的。"
    kisarazu "信封上没有开过的痕迹。凶手没有动这封信。"
    kisarazu "加奈绘和万里绘被害时留下的信。纸上用图标出了湖的位置，只写了'2点'。"
    kisarazu "纸上除了时间，只有'秘密'这两个字，而且是平假名。"
    kisarazu "……凶手为什么不拆信？为什么不写清楚？"
    "（他不给出结论。他只把材料摆在桌上。）"
    # ---- 段 A → 玩家主动连（Y3 发现式问答 · describe_panel · 静默失败弹回）----
    #   v2 落地（2026-10 · B 类假交互修复）：原段 A 朗读化「（我自己把材料连起来）」
    #   改为玩家用 describe_panel 描述推断；关键词匹配 KEYWORDS_CONCLUSION
    #   （不识字 / 不识日语 / 外语 / 外国）；不匹配 → 静默弹回重试（Y3 兜底）。
    #   依据：重写草案 §示例 2 · 03 GDD §3.4 · H.3.4b 判据③「提出-坐实由玩家完成」
    jump ch3_conclusion_desc


# ============================================================
# [PASSAGE] ch3_conclusion_desc
#   原作位置：（v2 新增 · Y3 落地）
#   交互层　：★ 发现式问答（描述框 · 玩家连出「不识日语」）
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_chapel_day
#   产出　　：—（成功 → ch3_conclusion_infer 段 B）
#   备注　　：木更津只摆材料，由玩家描述「凶手为什么不拆信 / 不写清楚」。
#            关键词匹配 KEYWORDS_CONCLUSION；静默失败弹回 ch3_conclusion_retry。
# ============================================================
label ch3_conclusion_desc:
    $ play_bg("ch3_makkato_conclusion")
    "（他没有给我选项。他只是看着我。等我开口。）"
    $ player_desc = renpy.input("（凶手为什么不拆信、不写清楚？——是因为……）", screen="describe_panel") or ""
    $ player_desc = player_desc.strip()
    $ _hit = n3_matches_language_gap(player_desc)
    if _hit:
        jump ch3_conclusion_infer
    else:
        jump ch3_conclusion_retry


# ============================================================
# [PASSAGE] ch3_conclusion_retry
#   原作位置：（v2 新增 · Y3）
#   交互层　：承接描述框失败（弹回）
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_chapel_day
#   产出　　：—
#   备注　　：★ 静默失败——木更津不评价、不提示；≥2 次提示可查手帐；≥3 次给方向（仍不点破）
# ============================================================
label ch3_conclusion_retry:
    $ play_bg("ch3_makkato_conclusion")
    $ conclusion_fail_count = conclusion_fail_count + 1 if conclusion_fail_count is not None else 1
    "（他不说话。他看着我。）"
    if conclusion_fail_count >= 2:
        "（他终于开口了。）"
        kisarazu "你可以回头看看手帐。"
        kisarazu "那些信——再读一遍。"
    if conclusion_fail_count >= 3:
        # 第三次未命中：木更津给方向（仍不点破「不识日语」，保留玩家拼出的体验）
        kisarazu "……信封。没拆过。"
        kisarazu "「秘密」。平假名。"
        "（他看了我一眼，不再多说。）"
    menu:
        "「……我再想想。」":
            jump ch3_conclusion_desc
        "「翻翻手帐。」" if conclusion_fail_count >= 2:
            jump ch3_conclusion_journal


# ============================================================
# [PASSAGE] ch3_conclusion_journal
#   原作位置：（v2 新增 · Y3）
#   交互层　：手帐查看（演出层 · ESC 返回）
#   演出层　：AVG ｜ 手帐
#   素材　　：—
#   产出　　：—
#   备注　　：失败后查手帐入口；call journal_forced 后回描述框重试。
# ============================================================
label ch3_conclusion_journal:
    call journal_forced(7, "我翻开手帐，重新看那些信。")
    jump ch3_conclusion_desc


# ============================================================
# [PASSAGE] ch3_conclusion_infer
#   原作位置：（v2 新增 · Y3 落地）
#   交互层　：承接（描述框成功 · 段 B 警部坐实）
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_chapel_day
#   产出　　：—（段 B 材料投放 + 警部坐实 雾绘）
#   备注　　：玩家已亲手连出推断；木更津补三样佐证材料，警部从「外国人」推出雾绘。
#            木更津**只给事实层**（国外唱片 / 拉丁英对照 / 平假名），
#            不说「凶手是外国人」——那一步由警部完成（H.3.4b 判据③）。
# ============================================================
label ch3_conclusion_infer:
    $ play_bg("ch3_makkato_conclusion")
    "（……这些信里，有一个共同点。）"
    "（凶手不识字？不识字的话，怎么会写恐吓信？……不对。）"
    "（凶手不识字的话……）"
    "（……不识字，还是……不识日语？）"
    "木更津在此处一顿。"
    kisarazu "还有一件事。"
    kisarazu "有马房间里那张唱片。B 面是《美国》。是国外制作的。"
    kisarazu "国内也有销售。更容易买到。"
    kisarazu "教堂里双胞胎发现的《勒克纳诺瓦书》。是拉丁语和英语对照版。"
    kisarazu "旁边就放着日语版。"
    kisarazu "她们读的，是拉丁语和英语版。"
    # [B2 接线 · 2026-11-08] 丁30 cg_conclusion_infer_makkato：母单备注「结论推断·伪解答内省」，
    #   画面＝侦探画板特写·单一决定性线索·手执笔悬停·结论在脑海中达成。逐字对应下句
    #   「（他把这三样东西摆在桌上。）」——木更津只摆材料、结论由香月/玩家在脑中连成。
    scene cg_conclusion_infer_makkato with dissolve
    $ unlock_cg("cg_conclusion_infer_makkato")
    "（他把这三样东西摆在桌上。）"
    "（他不说'凶手不懂日语'。）"
    "（他不说'凶手是外国人'。）"
    "（他不说'凶手是雾绘'。）"
    "（他自己也没有说话。）"
    "（——是我旁边的警部，先开口了。）"
    tsujimura "……雾绘。"
    tsujimura "只有她。母亲是外国人。五个月前还在美国生活。"
    "（木更津没有说'对'。他也没有说'不对'。）"
    "（他只是点了点头。）"
    "（他没有把'凶手是雾绘'这四个字说出口。）"
    "（——他让我自己承认这句话。）"
    $ vfx_snow_off()          # 特效 P1-9 收束：推理秀结束，雪停
    jump ch3_truth_reveal


##############################################################################
# ============================================================
# [PASSAGE] ch3_truth_reveal
#   原作位置：第九章 · 第2节（真相揭示）（L7681–8321 · 第九章——节内细分待回原作逐段核对）
#   交互层　：过场（保持）
#   演出层　：CG ｜ 现场（教堂内，真相揭示）
#   素材　　：cg_church_truth
#   产出　　：H14
#   备注　　：★ v2 改动：删除动机解说段（恋父情结）；木更津只念《日本樫鸟之谜》
#            原动机解说违反 H.3.4b 判据②（抽象-应用转换由玩家完成）
# ============================================================

#=============================================================================
# [SOURCE-REF] ch3_truth_reveal
#=============================================================================
# ============================================================
label ch3_truth_reveal:
    $ play_bg("ch3_truth_reveal")
    $ unlock_music("church_bell")
    $ unlock_music("bgm_truth_final")
    $ play_sfx("church_bell")
    scene cg_church_truth with dissolve
    $ unlock_cg("cg_church_truth")
    "礼拜堂被沉重的气息所笼罩。"
    "（我不再追问雾绘的动机。）"
    "（那不是我的问题。）"
    "（我只是想知道——她在哪里。）"
    "不久，警部问道：'那么，雾绘现在在哪儿？'"
    # [批 6+] ch3_truth_reveal：tsujimura_01_ne @left（警部追问+说破）
    show expression spr_fit_alpha("spr_tsujimura_01_ne") as spr_tsujimura at sprite_left
    kisarazu "'地狱之门。'"
    "看破红尘似的口吻。宛如失去了儿子的代达罗斯。"
    # v2 改动：原文（L244-249）木更津说破"《日本樫鸟之谜》是第十作"+"雾绘的自杀
    #           完成了奎因的叙事诗"+"动机是恋父情结"——违反 H.3.4b
    # v2：木更津只念书名；不解释"第十作"；不解释动机
    "'第十部是什么？'木更津问道。"
    tsujimura "'《日本樫鸟之谜》……'"
    "（——她看不懂日语。）"
    "（一个读不懂日文的人，不可能把《日本樫鸟之谜》编进那堵墙。）"
    # [H53] 不识日语：R08 九章合成的**现象层材料**（🔴 2026-10-03 立号 · 主人裁定）
    #   此前该材料无正式 H 号，被误标为 H15／H30+（C.1 的 H15 实为断头台横卧）。
    #   出处：L7868 叙述者／L8334 香月／L7856 木更津；获取章＝九。
    #   ⛔ 只写现象、不含解释；⛔ 必须早于下方 R08 合成（否则 R08 无材料）。
    $ add_clue("H53", title="不识日语", text="雾绘老在户外读的那些确实都是外文书——她看不懂日语。", category="H")
    # [R08] 译名破绽：不识日语者不可能据此构思 —— 读法钥匙（九章合成 · D-30 L3 加分态）
    #   ⛔ 「生死之门」（L8336）属 L4 态，不得在此出现（D-30）
    #   ⛔ 2026-09-13 九章接线补挂：原 d7 九章段未挂 R08——node_n3「反对」锁（sm_vote3）
    # ★ 2026-10-10 C1-② 路径 C（章内 menu）：R08 四条可错过来源之一。
    #   ⛔ 原为**无条件** add_clue("R08")（2026-09-13「接线补挂」）——
    #      它使 sm_vote3() 恒为 "oppose"，把「附和→E3」「皆无→L2」两条分支**杀成死代码**。
    #   ⭐ 圣经 D.2 L2842：「玩家**没找到** R08 → 他根本看不到『反对木更津』这个选项」
    #      ⇒ R08 必须**玩家主动取得**；四条路径任选（探证点／小游戏／本 menu／AI 对话）。
    #   🔴 2026-10-10 调查确认：此 text＝R08 的 **L3 态标准玩家面原文**，⛔ 非漂移。
    #       铁证＝`script/n3_vote.rpy:200-201` 注释「玩家看到的是 L3 态原文：
    #       『她看不懂日语——不识日语者，不可能利用国名系列构思比拟。』」；
    #       注册表 `clues.rpy:137` 的「各国译名有差异」是**简版**（标题对应语）。
    #       ⛔ 勿改回注册表简版——两条含 text 路径（menu／n3_vote 强推）都给出此标准文案，
    #       小游戏路径无 text（走注册表）不会覆盖 ⇒ 玩家面最终恒为 L3 态原文。
    menu:
        "（把这一条记进手帐。）":
            $ add_clue("R08", title="译名破绽", text="她看不懂日语——不识日语者，不可能利用国名系列构思比拟。", category="R")
        "（先不记。眼下还有更要紧的事。）":
            ## 2026-10-10 修复（39c5c7c 引入的启动阻断）：menu 选项缺块致
            ## 「choice menuitem expects a non-empty block」解析错误、整机启动失败。
            ## 补空块 pass＝「不记 R08，直接继续」的原设计意图，不改任何叙事。
            pass
    "（书中结局是什么？）"
    kisarazu "自杀……是这样吧？"
    "木更津平静地点了点头。"
    "（我也点了头。）"
    # ---- 让玩家亲手写下"我认同的结论"并存档 ----
    #   目的不是存疑，是让玩家自己站到木更津这边——亲手写下"凶手是雾绘"。
    #   这份亲笔记录会一直留着，到尾声被当面推翻：反转才狠。
    menu:
        "这些物象，对上了。一个读不懂日语的人，照着那十部小说，最后把自己也摆了进去。——在你的手帐上，写下你的结论。"
        "凶手是雾绘。她照着那十部小说杀人，最后连自己也算进了第十个。":
            $ pb_record_stance("d7_kisarazu_L3", "kisarazu", 3, "agree", "agree")
            "（我在手帐上写下了这句话。——那时我以为，案子到这儿，就结了。）"
            kozuki "……嗯。我懂了。"
            "（这句话，是我当着木更津的面，真说出口的。）"
        "我还想再从头对一遍——谁对应哪部书。":
            "（我又把那十个死者和十部书，重新一对一遍。荷兰鞋、中国橘子、法国粉末……一件都没错。）"
            "（那就只有这一个解释了。）"
            kozuki "……嗯。一件都没错。"
            "（这句话，是我当着木更津的面，真说出口的。）"
            pause 0.5
            "（可我在心里，把那句没说出口的「不过……」，轻轻压了下去。）"
            $ pb_record_stance("d7_kisarazu_L3", "kisarazu", 3, "agree", "doubt")
    pause 0.8
    "（他不说'所以这是第十作'。）"
    "（他不说'她用自己的死完成了叙事诗'。）"
    "（他只念书名。他只问结局。）"
    "（——我在心里数着。十作。九桩怪事在这堵墙上，一一在列，一桩不多。）"
    # ---- 2026-09-13 ch3_truth_reveal 补全：玩家连关系（R06 → R07）----
    #   依据：真相圣经 R06＝十部国名系列对应（H.0.4 步 14 产出）· R07＝比拟需特定环境
    #         十部清单＝原作 L7738/L7784/L8180-8182（伊都＝荷兰鞋…雾绘＝日本樫鸟）
    "（我把物象，一件件对上去。）"
    "（靴子——荷兰鞋。橘子——中国橘子。白粉——法国粉末。披肩——西班牙。棺材——希腊。）"
    "（孪生——暹罗。枪——美国。帽子——罗马。十字架——埃及。）"
    "（九桩物象，对应九部国名系列。可木更津念的，是第十部——《日本樫鸟之谜》。）"
    "（那第十件物象，不在这堵墙上。）"
    # [R06] 十部奎因国名系列与死者的系统对应 —— 读法钥匙（玩家自己拼）
    $ add_clue("R06", title="十部国名系列", text="九桩现场物象对应九部国名系列：每部书对应一位死者。第十部《日本樫鸟之谜》不在现场——那是雾绘的自杀之书。", category="R")
    "（而这样照着小说杀人，需要一个什么样的舞台？）"
    "（十个人。十部书。斩首的工具。教堂的钟。还有观众——）"
    "（苍鸦城，一样不缺。）"
    # [R07] 比拟需要特定环境、人物、舞台设施；苍鸦城一应俱全 —— 读法钥匙（需 R06）
    $ add_clue("R07", title="一应俱全的舞台", text="比拟杀人需要特定的环境与设施——苍鸦城一样不缺。", category="R")
    # ---- 2026-10-03 L3 密室篇补完：降达摩段（H.0.4b 步骤 1-10）----
    #   依据：原作 L7938-7968（木更津 L3 陈词）· 真相圣经 H.0.4b 步骤 6-10
    #   补充内容：有马夜归 → 击昏 → 并坐地毯 → 水平一刀 → 「降达摩」→ 作用力反作用力
    "「先从伊都-有马被杀案说起吧。」"
    "木更津的语气变得平静。"
    "「受雾绘花言巧语的指使，有马当夜悄悄回到了自己的家。」"
    # ⚠️ 2026-11-06 错位修复·归位挂点：本图原唯一挂点在 d8_l4_reveal（指认绢代
    #   陈词段），但画面主体是**有马雪夜归途**（男性、与本案指认对象无关）⇒ 与
    #   「指认女性真凶」语义相反。图鉴登记本就写着「第七日」，d7 正是第七日、
    #   且此处台词就是「有马当夜悄悄回到了自己的家」——画面与台词同指一事。
    #   ⛔ 不新增事实：台词只复述原作 L7938-7968 已述的夜归；此处只补画面。
    scene frame_cg_arima_18_snow_night_return with dissolve
    $ unlock_cg("cg_arima_18_snow_night_return")
    "「时间是半夜三点多。一无所知的有马在雾绘的引导下正要回房间——这时，雾绘从背后用钝器击打了有马。」"
    "「虽然只有一击，但劲道十足。有马像是死了。至少雾绘是这么以为的。」"
    pause 0.8
    "「事实上，他只是昏了过去，还没到断气的地步。这一点很重要，请牢记在心。」"
    pause 1.0
    "「雾绘把晕倒的有马搬进伊都的房间。屋内另有雾绘以为杀死的伊都的尸体——其实伊都也只是昏了过去。」"
    "「雾绘打算遵照《勒克纳诺瓦书》，按菅彦屋里的那幅画对两人进行处决。」"
    pause 0.8
    "「雾绘让两人并列坐倒在地毯上，一刀同时斩下了两人的头颅。」"
    pause 1.2
    "（水平一刀——）"
    "（我想起了那个姿势。地毯上的血迹。）"
    pause 0.8
    "「你们知道'降达摩'游戏的要领吗？」"
    "木更津忽然问道。"
    "「用木槌水平击打，让最下面或中间的木轮顺利地横飞出去。」"
    "「但是，如果失败了——因重力和摩擦力的关系，上面的木轮也会跟着一起飞出去。积木当然也会彻底倒塌，使游戏失败。」"
    pause 1.0
    "「雾绘也犯下了同样的错误。」"
    "「雾绘挥下了砍刀——不，是水平砍出去的。然后……」"
    pause 0.8
    "「可怕的是，刀通过伊都的颈项时，伊都被切下的头颅留在了刀面上。」"
    pause 1.2
    "「事情发生在短短的零点零一秒之内，所以雾绘不可能发现这个异变。」"
    "「载着伊都头颅的刀直逼就在近旁的有马的颈项，砍下了有马的头。」"
    pause 0.8
    "「就是这个时候——」"
    "「有马的头颅被由刀面带来的伊都的头横次里撞开。」"
    "「同时，在物理学的作用力与反作用力法则下，伊都的头也受到了一个相反的力，被反向推出刀面。」"
    pause 1.0
    "「距刀刃仅数毫米之遥的下方，就是有马躯体上的切面——」"
    "「而伊都的头垂直下落，不偏不倚正好安在了切面上。」"
    pause 1.5
    "（……）"
    "（这——）"
    pause 0.8
    "「刚才我说了这么长一段话，其实一切都只发生在快刀一闪的短短一刻间。连百分之一秒都不到吧。」"
    "「但是，因为这过于短暂的一瞬间，奇迹发生了。」"
    pause 1.2
    "「头颅被斩下的时间实在是太短了，所以伊都的脑细胞没有死亡。」"
    "「准确地说，是脑细胞和感觉神经，以及如网眼一般构成传导中枢的神经纤维还活着。」"
    pause 1.0
    "「而这神经纤维的细网，竟与有马躯体中的神经纤维结合在了一起。」"
    pause 1.5
    "「不可能！」警部叫道。"
    "看来一时间他还无法理解。"
    pause 0.8
    "的确是奇迹。如果这是事实的话……神想必是存在的。"
    pause 1.0
    "而斩下自己的头只有一个方法。这个方法存在于'地狱之门'。"
    "「断头台吗？！」警部叫道，语声却绵软无力。"
    "我们走进了'地狱之门'。"
    "黑暗中飘浮着血的芬芳。"
    "堀井刑警举起灯，于是最后的黑暗也被驱散了。"
    "断头台被拖至屋子中央。断台头的美女横卧其上，右手握着夺走了十人性命的砍刀。"
    scene cg_ev_cleaver_weapon with dissolve
    $ unlock_cg("cg_ev_cleaver_weapon")
    pause 1.0
    # 🆕 A08 · 2026-10-13：3D 旋转观察（玩家主动 · 非分支：两选项同路继续）
    menu:
        "（凑近，细看这把砍刀）":
            call evidence_rotate("cg_ev_cleaver_weapon")
        "（继续）":
            pass
    # 2026-09-15 案发现场 CG 批 1（A7）：真现场版替换——v2 横卧台面+死相
    #   旧孤儿 CG `frame_cg_kirihe_17_gallows_stand` 保留在 images/cg/ 与 CG 回廊，不再挂此位
    #   2026-09-18 主人裁定：CG 不做闪回——R25「神经再生」启示段在断头台现场 CG 上
    #   推进，玩家可一直细看；启示完成后才切回 cg_church_truth。
    scene cg_kirie_gallows_scene with dissolve
    $ unlock_cg("cg_kirie_gallows_scene")
    # ---- 2026-09-13 ch3_truth_reveal 补全：R25（最后一块拼图 · 半步判据）----
    #   依据：真相圣经 R25＝中道教授背书（L7988-7990 几十亿分之一／神经再生）· H.0.4b 步 11
    #   ⛔ 半步判据：给了它，下一句必须由玩家自己说（信息投放表 §八之七-C 切割点 12/13）
    "（中道教授说过——神经纤维是突触，切断之后，只要核心不受破坏，就能再生。）"
    "（几十亿分之一。）"
    # [R25] 中道教授背书：神经再生式复活 —— 读法钥匙（最后一块拼图）
    $ add_clue("R25", title="几十亿分之一", text="神经被切断，只要核心不受破坏就能再生——中道教授说，那是几十亿分之一的概率。", category="R")
    # ---- 2026-10-03 L3 密室篇补完：借身复活 + 神之圣手段（H.0.4b 步骤 12-19）----
    #   依据：原作 L7992-8026（木更津 L3 陈词结论）· 真相圣经 H.0.4b 步骤 12-19
    #   补充内容：肌肉修复 → 借有马身体复活 → 左撇子锁门 → "神之圣手"结论
    pause 1.0
    "「再来说肌肉。现代医学表明肌肉可以修复——刚切断不久、还未氧化的肌肉一旦连接起来，虽然无法做大幅运动，但凭借相互的黏性暂时还不会分离。」"
    pause 0.8
    "「严格地说，伊都还没有死。我不清楚人的死亡基准是如何设定的，但在短短的零点零一秒之内，就连脑死都不可能发生。」"
    "「是的，被切割的头和身子还活着。」"
    pause 1.0
    "「这一异变制造了拥有有马身体的伊都——弗兰肯施泰因博士的怪物。」"
    "「这个人造人只需生存那么一小会儿就行了。」"
    pause 1.2
    "「因为伊都只需要短短几分钟。」"
    pause 0.8
    "「总之，伊都得到有马这个新身体，并因为这一番冲击再次睁开了眼睛。」"
    "「当然，最吃惊的人是雾绘吧。以为已杀死的人——而且还换了一副身子——突然睁开眼，站了起来。」"
    pause 1.0
    "（这是恐怖片。）"
    "（我无论如何都不敢相信。）"
    pause 0.8
    "「且说，因神之手而得以苏醒的伊都看到了什么？是的，映入他眼帘的是手握砍刀呆立半晌的雾绘。」"
    "「于是伊都想起来了——自己在临死时的记忆，以及现在眼看就要被杀掉的自己。」"
    pause 1.0
    "「由于极度的恐惧，伊都冲出房间，一心想逃入'地狱之门'。」"
    "「他一把抓起就放在身旁的钥匙。」"
    pause 0.8
    "「是的，我们以为是有马逃进了地狱之门，所以才觉得不自然。」"
    "「如果想成是伊都为了逃跑进了地狱之门，就极为合理了。」"
    "「不管怎么说，有马的身体是被伊都的意识所支配着。」"
    pause 1.2
    "「当然，伊都多半想出声呼救。但是，这就跟咽喉被割断的人一样，只能'嘶嘶'地憋出那种难听的破空声。」"
    "「当时，伊都的神志清醒到何种程度已无从知晓——总之他凭借本能，只顾往'地狱之门'逃去。」"
    pause 1.0
    "「然后，逃抵'地狱之门'的伊都自然是在内侧落了锁。」"
    pause 1.2
    "「他的肉体属于有马，但头部——精神属于伊都。」"
    "「伊都是左撇子，所以像往常一样用左手锁了门。」"
    pause 0.8
    "「所以，右撇子的有马的左手，才会因为尚不习惯的急剧拧转运动发生了痉挛。」"
    pause 1.0
    "「这就是有马左手握着钥匙的原因。」"
    pause 1.2
    "「但是，到了这一步，伊都已然油尽灯枯。」"
    "「尽管神经纤维互相结合了，但肌肉和血管被切断的人不可能活得长久。」"
    pause 0.8
    "「伊都一锁完门，人就顺势向前倒了下去，左手握着钥匙。」"
    pause 1.0
    "「倒地时的震动使头脱离了有马的身体，化为单纯的头颅和尸身。」"
    "「随着生命的停止，鲜血也流淌出来，造成了'地狱之门'才是凶杀现场的假象。」"
    pause 1.5
    "木更津深吸一口气。"
    pause 0.8
    "「以上就是密室的解答。」"
    pause 1.2
    "「'地狱之门'是一个完全密室。」"
    pause 1.0
    "「至于上锁者，我也无意隐晦——」"
    pause 1.5
    "「正是神之圣手。」"
    pause 2.0
    "（……）"
    "（神之圣手。）"
    pause 1.0
    # ---- 2026-10-03 定量推理链 · 死亡窗口（M-2 升级为"填空式推理链"方向）----
    #   触发条件：H06（死亡推定）+ H34（死后三十分钟）同时持有
    #   填对 → 产出 A_QUANT_WINDOW + 批注；填错/跳过 → 仅显示批注
    #   ⛔ 不阻塞主线，不影响 N3 表决
    # N3 表决前仍可处于 L2：这里按两条证据准入，不提前抬升层级。
    # 填空与手帐组合共用配置及奖励，但各自保留完成记录。
    $ _quant_puzzle_id = fb_available_quant_window()
    if _quant_puzzle_id:
        $ start_fill_blank_puzzle(_quant_puzzle_id)
    # ---- 嘴上/内心双轨：木更津是前辈、有教授背书，香月嘴上不好驳；
    #       但"几十亿分之一"这种神迹，玩家可在手帐里偷偷犯嘀咕。
    #       嘴上沉默（silence）+ 心里存疑（doubt），记进态度史，尾声回响。 ----
    menu:
        "几十亿分之一。木更津说得平静，可这话，我听得后脖子有点发凉。"
        "（我嘴上没作声。这是中道教授背书的，我不好当面驳。）":
            pass
        "（手帐上偷偷写一笔：几十亿分之一——这种事，真能拿来当证据吗？）":
            $ pb_record_stance("d7_miracle_doubt", "kisarazu", 3, "silence", "doubt")
            $ play_sfx("page_turn")
            "（笔尖顿了顿。嘴上没说的，手帐替我记着。）"
            pause 0.8
            "（——可同一本手帐的前一页，我明明亲手写着：凶手是雾绘。）"
            pause 0.6
            "（怎么才隔几行，我就写下了两句不一样的话？）"
    pause 0.8
    "（……那么，断头台上的她——）"
    "（我知道答案了。）"
    "被斩下的头颅放射着冷光。"
    "然而，雾绘的表情充满了安宁祥和。"
    "胜过这七日间的所有亡者。"
    # 2026-09-18 增订：断头台现场 CG 覆盖至「安宁祥和」收束（玩家可一直细看），
    #   最终现场总结（H14/H15）前切回 cg_church_truth。
    scene cg_sugihiko_cross with dissolve
    $ unlock_cg("cg_sugihiko_cross")
    scene cg_church_truth with dissolve
    # [H14] 菅彦被绑在十字架上，头颅供奉在圣坛上 —— 最终现场
    $ add_clue("H14", title="十字架上的菅彦", text="菅彦被绑在俄罗斯十字架上，头颅被供奉在圣坛上。", category="H")
    # [H15] 雾绘横卧断头台，右手握砍刀 —— 最终现场
    $ add_clue("H15", title="断头台上的雾绘", text="雾绘横卧断头台，右手握着砍刀，头颅被斩下，表情充满安宁祥和。", category="H")
    # [R32] 握刀的手
    $ add_clue("R32", title="握刀的手", text="断头台被拖到了屋子正中。她横卧其上，右手还攥着那把砍刀。", category="R")
    # [P0-7] d7 章末闪前钩子（三件套 · 零 Flag 纯演出）
    call ff_d7
    # 🔴 2026-09-30 P1-5 假高潮反转（批次2 余项）
    #   挂在 L3 之前：假解 → 自破 → 真解引入
    #   设计规格：docs/02_系统设计/P1-5_推理剧场假高潮反转_设计规格_20260929.md
    #   ⚠️ 与 P1_EX 过早指认严格区分：假高潮由侦探主动触发，不改变剧情走向
    call theater_fake_climax
    # 🔴 2026-09-14 接主链：推理剧场 L3（木更津·比拟杀人／雾绘）
    #   真相揭示收束 → 玩家看见「他说的那个版本」→ 再进 N3 表决
    # [VFX P0-6] 剧场 L3 揭示：暗金闪（三次揭示收束，同色母题）
    $ vfx_flash("#b8924a", hold=0.10, fade_in=0.25)
    call theater_l3
    # 🔴 2026-10-06 L3 结案文书归位：玩家已听完木更津完整 L3 陈词、亲笔写下"凶手是雾绘"，
    #   趁进 N3 表决前，把"我此刻信到哪一步"落成第三层文书 + 阶梯提问（不判对错、只留痕，
    #   供 L5 批注总览摊开追问）。⛔ 不得提前到第三天——L3 全部内容第九章才成立（圣经 §1.3）。
    call layer3_closure
    # 🔴 2026-09-13 九章接线：⛔ 原直接 jump ch3_epilogue（跳过了 N3 表决）——
    #   node_n3（表决）在九章收束后、第十章前；三态由 sm_vote3() 决定
    #   （反对需 R08＝L4 上升／附和需 R06+R07+R25＝E3／皆无＝自然停层 E2）
    jump node_n3


# ============================================================
# [PASSAGE] e_makkato_outro  （停层假结局 · 信麦卡托）
#   位置：麦卡托礼拜堂演说落幕 → 玩家选「好像全对上了」
#   现象层：木更津仍在门口鼓掌出现、麦卡托当夜仍死（U-7），均不改
#   开放层：玩家信麦卡托＝当场把搭档木更津钉成「复仇凶手」
#   演出：麻耶干冷笔法；不揭真凶、不暗示家政妇
# ============================================================
label e_makkato_outro:
    # 注：立场记账已在礼拜堂 choice（d7_church）统一记过（agree/silence），此处不再重复。
    #     玩家此时未走 ch2_l2_note，手中无 R27，不挂 linked_card。
    # 收束：信麦卡托＝L2 停层假结局，挂进 E2（状况构筑）槽，与 n3_stuck 共用 layer=2。
    $ renpy.block_rollback()
    $ set_layer(2)
    $ play_bg("e_makkato_outro")

    "（木更津是凶手。）"
    pause 1.0
    "（麦卡托的话，一句一句，全都对上了。）"
    pause 1.5

    # 木更津推门鼓掌（现象保留）——但这个房间的气氛已经不对了
    scene frame_cg_makkato_lecture with dissolve
    pause 1.0
    $ play_sfx("door_open")
    "门开了。木更津站在逆光里，慢慢拍着手。"
    kisarazu "真是有趣的推理啊。"
    pause 1.2
    "可是，谁也没有笑。"
    "辻村的手按在了腰上。我盯着他——这个我跟了一路的人。"
    pause 1.5
    "木更津脸上的笑，停了一瞬。"
    # ⛔ [下屏 m08254] 原句：「他大概明白了，这间屋子里的空气，和他预期的不一样。」
    pause 2.0

    # ===== 之后几天：所有人开始躲他，包括我 =====
    scene bg_hall with dissolve
    pause 1.0
    "那天晚上，辻村把木更津叫去了会议室。"
    "门关着，我在走廊里站了很久。"
    pause 1.2
    "今镜家的人再看木更津的眼神，已经不一样了。"
    "端茶的家政妇把托盘放下就走，连头都不敢抬。"
    pause 1.5
    "饭桌上没有人再跟他说话。他自己倒像是没察觉，照常吃饭、照常喝咖啡。"
    pause 1.2
    "可我察觉了——自从那番话之后，我一直不敢正眼看他。"
    pause 1.5

    # 香月与木更津的关系裂开
    "我是他叫来的助手。这一路，是他带着我进的这座城。"
    pause 1.0
    "可麦卡托说的每一条，我都没法替他反驳。"
    pause 1.2
    "第二天早上，他在楼梯口撞见我，像往常那样想拍我的肩。"
    "我下意识地退了半步。"
    pause 1.5
    "他的手停在半空。"
    "什么也没说，收了回去，整了整袖口，下楼去了。"
    pause 2.0

    # 后日谈：没有铁证，他还是走了
    scene black with dissolve
    pause 1.0
    "辻村问了他一整天。"
    pause 1.0
    "可麦卡托那套终究只是推论，没有一样能落到物证上。"
    "问不出结果，只能把人放了。"
    pause 1.5

    "他被放出来后，大概还想接着查。"
    pause 1.0
    "可今镜家已经下了逐客令，辻村也不再跟他说话。"
    pause 1.2
    "他在走廊里拦住我，像是还想说什么。"
    "最后只是摇了摇头，回房间收拾行李去了。"
    pause 2.0

    "木更津收拾行李的那天，我去送他。"
    "他在门口停了一下，回头看了我一眼。"
    pause 1.2
    "那眼神里没有怒，也没有辩解。只是有一点——我读不懂的东西。"
    "他什么也没说，转身走了。"
    pause 2.0

    "辻村那边，没有物证，立不了案。"
    pause 1.0
    "今镜家只想把宅子封起来，再不让外人踏进来。"
    "警察撤了，记者也散了。"
    pause 1.2
    "没有人再查这个案子。"
    pause 1.5

    "报告书的「凶手」那一栏，最后写的是——"
    "「木更津悠也，嫌疑」。后头跟着一个问号。"
    pause 1.2
    "案子就这么挂了起来。"
    pause 1.5
    "直到今天，我也不知道那天在礼拜堂，麦卡托说的到底是不是真的。"
    "我只记得，我退开的那半步——他是看见了的。"
    pause 1.5
    scene black with dissolve
    pause 2.0
    # 独立子结局标记：E2 主槽不变，下挂专属子变体「礼拜堂·那半步」，与自然停层 n3_stuck 区分。
    python:
        persistent.ending_variant_seen = getattr(persistent, "ending_variant_seen", None) or {}
        _mk = persistent.ending_variant_seen.setdefault(2, {})
        if "mk" not in _mk:
            _mk["mk"] = int(getattr(store, "week_count", 1) or 1)
    # 登记 E2（layer=2）→ 弹结局画面。不提供 retry：这不是卡关，是信错了人；看完即回标题。
    call show_ending(layer=2)
    $ _ending_ret = renpy.call_screen("ending_screen", layer=2, allow_retry=False)
    jump n3_end_forever


##############################################################################
# ============================================================
# [PASSAGE] ch3_epilogue
#   原作位置：第十章 · 尾声
#   交互层　：★ 双线视角顺序切换（v2.1 · Round 3 重构）
#   演出层　：AVG ｜ 背景复用
#   素材　　：bg_hall
#   产出　　：R18（迁移到 ch3_dual_memory_scene_3_dark）；R19（剧本团队后续）
#   备注　　：★★★ v2.1 · 原 235 行香月自白式独白 → 双线回忆系统（Q-E=方案 C）
#            分两段：
#              · 段 A（ch3_epilogue 本体）：暗道发现（原 L294-322 保留）
#              · 段 B（ch3_dual_memory）：进入双线回忆系统（Q-J=顺序切换）
#            依据：GDD 07 尾声双线回忆系统 · H.3.4b · 约束 #8 L5 无揭谜者
# ============================================================
