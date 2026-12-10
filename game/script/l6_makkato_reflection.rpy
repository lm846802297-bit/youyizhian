##############################################################################
# l6_makkato_reflection.rpy — L6 反思对话（密室庄封尸后 · 点破玩家矛盾历程）
# 触发条件：ch3_secret_manor_end 封尸演出之后、ch3_no_answer 终局之前
# 功能：麦卡托以密室庄正文刚讲的两案（两答案/零答案）为引，
#       点破玩家自己的矛盾历程（三个答案）——推理的不完备性。
# 三条分支：不断修正假说 / 真相有多种读法 / 不知道。
# 参考文献：
#   - 麻耶雄嵩《密室庄》
#   - 麻耶雄嵩《没有答案的绘本》
#   - 法眼青山《后期奎因问题的三个层次》
# 设计原则 + 呈现规格（2026-10-03 调查定案 · 对齐 manor.rpy v4.x + 改编方案 v2 + 美术规格 v3.5.1）：
#   - 麦卡托：有立绘 spr_makkato_01 基准态（主线同款；改编方案 §二.1 允许，
#     "无头像"仅约束真香月画外音）——神游/崩坏段遵守 P0-4 静态人偶纪律
#   - 玩家：无名叙述（"（我……）"内心独白）＋kagetsu_vo 画外音——第四面墙：
#     玩家≠香月=读者（改编方案 §二.1 硬约束）
#   - 避免开发者术语（不说 layer/verified/hs_results）
#   - 避免剧透（不直接说具体凶手名字；用"［某人］［另一人］［第三人］"）
#   - 崩坏孤岛美术语义（不用原作"春日阳光/白桦林"）
#   - 语音：✅ **已补配音**（2026-10-10 复核更正）——本段用 **makkato_509–575**（共 67 个），
#     文件**全部在库**（`audio/voice/makkato/`，实测缺 0）。
#     ⛔ **原文「语音文件仅 1–508，本段无可用语音」已过时**——那是 2026-10-03 立稿时的状态，
#     配音已于此后补齐（清单：docs/02_系统设计/L6配音需求清单_20261003.md）。
##############################################################################

# ============================================================
# [PASSAGE] l6_makkato_study_intro
#   触发条件：密室庄封尸后、终局前
#   场景：密室庄客厅（暗调哥特 · 崩坏孤岛）
#   功能：承接封尸场景，麦卡托拿起手帐，转入反思
# ============================================================
label l6_makkato_study_intro:
    $ play_bg("ch3_secret_manor")
    scene bg_manor_living_day with fade

    "封好的地下室，在脚下沉默。"
    "麦卡托洗了手，坐回冷壁炉旁。"
    "他摸出一本笔记——"
    "那是我的手帐。"
    # ---- 2026-10-24 接入 cg_makkato_03（壁炉旁坐姿）----
    #   落点依据：正文「坐回冷壁炉旁」与画面逐字对应；本 label 被三大结局分支共享
    #   （manor.rpy 3052/3154/3261 三处 call）⇒ 三条路都可见并解锁。
    #   🔴 2026-10-24 重出为**横版 1920×1080 全屏**（旧图 933×1400 竖幅）：
    #      旧方案 `fit_cg_makkato_03`（模糊补底）已无必要——横图本身铺满舞台，
    #      再套 fit 只会留一圈无意义的模糊底板。⇒ 改裸 scene 直显。
    #      旧图备份 `cg_makkato_03.jpg.bak_hz_regen_20261024`。
    scene cg_makkato_03 with dissolve
    # ⛔ 不埋 unlock_cg：cg_makkato_03 匹配 ^cg_([a-z]+)_(\d{2})$，已自动并入
    #   「角色特写」页签，且 is_cg_unlocked 对 PORTRAIT_ROLE 恒 True（全开语义）
    #   ⇒ 埋点无效且会造成「剧情解锁 vs 全开」两种语义并存。
    pause 1.5   # CG 停留（原 pause 0.5 合并至此，避免连等 2s）
    # 🔴 必须 scene 切回背景再 show 立绘：CG 留在 master 层时直接 show 会与立绘叠加
    #   （2026-10-24 主人截图抓到「两个麦卡托重合」）。判据 21：换段前 scene 切回。
    scene bg_manor_living_day with dissolve
    # 麦卡托基准态立绘（主线同款 spr_makkato_01 · 对话场景不受 P0-4 恐怖段约束）
    show expression spr_fit_alpha("spr_makkato_01") as spr_makkato at sprite_center

    $ renpy.music.play("audio/voice/makkato/makkato_509.ogg", channel="voice", loop=False)
    makkato "香月。"
    "（我没有应声。因为我不知道，他是在叫我，还是在叫那个名字。）"

    $ renpy.music.play("audio/voice/makkato/makkato_510.ogg", channel="voice", loop=False)
    makkato "这本手帐，我一直想看。"
    "（他翻开了它。动作很轻，像是翻一本旧书。）"

    $ renpy.music.play("audio/voice/makkato/makkato_511.ogg", channel="voice", loop=False)
    makkato "你记了很多东西。"
    "（他停在一页。）"

    jump l6_makkato_contradiction


# ============================================================
# [PASSAGE] l6_makkato_contradiction
#   功能：麦卡托指出玩家的矛盾历程
#   策略：用抽象表达避免剧透
# ============================================================
label l6_makkato_contradiction:
    $ renpy.music.play("audio/voice/makkato/makkato_512.ogg", channel="voice", loop=False)
    makkato "你在调查的初期，曾经确信某个人是真凶。"
    "（我当时的推理，证据充分，逻辑严密。）"

    pause 0.8

    $ renpy.music.play("audio/voice/makkato/makkato_513.ogg", channel="voice", loop=False)
    makkato "但后来……你推翻了那个结论。"
    "（我指认了另一个人。）"

    pause 0.8

    $ renpy.music.play("audio/voice/makkato/makkato_514.ogg", channel="voice", loop=False)
    makkato "再后来……你又改变了想法。"
    "（我给出了第三个答案。）"

    pause 1.0

    $ renpy.music.play("audio/voice/makkato/makkato_515.ogg", channel="voice", loop=False)
    makkato "这三个答案，互相矛盾。"
    "（……他说的是事实。）"

    jump l6_makkato_question


# ============================================================
# [PASSAGE] l6_makkato_question
#   功能：麦卡托提出核心问题
#   策略：对比玩家的主观确信与客观矛盾
# ============================================================
label l6_makkato_question:
    $ renpy.music.play("audio/voice/makkato/makkato_516.ogg", channel="voice", loop=False)
    makkato "你每一次，都深信不疑。"
    "（每一次，我都觉得——这次终于找到真相了。）"

    $ renpy.music.play("audio/voice/makkato/makkato_517.ogg", channel="voice", loop=False)
    makkato "但你的三个答案互相排斥。它们不可能同时为真。"
    "（麦卡托看着我，等我回答。）"

    pause 1.2

    menu l6_reflect_choice_1:
        "「那是因为我在不断推翻错误的假说。」":
            jump l6_path_correction
        "「也许真相本来就有多种读法。」":
            jump l6_path_multi_truth
        "「我……不知道。」":
            jump l6_path_uncertainty


# ============================================================
# [BRANCH A] l6_path_correction
#   玩家选择：不断修正假说
#   策略：以密室庄正文刚讲的两案为引，点破玩家矛盾
# ============================================================
label l6_path_correction:
    "（那是因为我在不断推翻错误的假说。）"
    "（随着调查深入，我获得新的线索，自然会改变结论。）"

    $ renpy.music.play("audio/voice/makkato/makkato_518.ogg", channel="voice", loop=False)
    makkato "推翻假说，是侦探的权利。"

    pause 0.8

    $ renpy.music.play("audio/voice/makkato/makkato_519.ogg", channel="voice", loop=False)
    makkato "但你想过没有——"
    # [表情差分] makkato co：推理追问段「你想过没有／真相真的存在吗」→ co 困惑（设问）
    show expression spr_fit_alpha("spr_makkato_01_co") as spr_makkato at sprite_center
    $ renpy.music.play("audio/voice/makkato/makkato_520.ogg", channel="voice", loop=False)
    makkato "如果你的每个结论，都可能被下一个推翻……"
    $ renpy.music.play("audio/voice/makkato/makkato_521.ogg", channel="voice", loop=False)
    makkato "那所谓的'真相'，真的存在吗？"

    "（我没有马上答。）"

    jump l6_two_cases


# ============================================================
# [BRANCH B] l6_path_multi_truth
#   玩家选择：真相有多种读法
#   策略：麦卡托质疑推理的唯一性
# ============================================================
label l6_path_multi_truth:
    "（也许真相，本来就有多种读法。）"

    $ renpy.music.play("audio/voice/makkato/makkato_522.ogg", channel="voice", loop=False)
    makkato "……有趣的说法。"
    # [表情差分] makkato mk：旁白接「你是说…都在不同层面成立」→ mk 傲慢（饶有兴味的评判）
    show expression spr_fit_alpha("spr_makkato_01_mk") as spr_makkato at sprite_center
    "（他似笑非笑。）"

    $ renpy.music.play("audio/voice/makkato/makkato_523.ogg", channel="voice", loop=False)
    makkato "你是说，你的三个答案都是'真相'？"
    $ renpy.music.play("audio/voice/makkato/makkato_524.ogg", channel="voice", loop=False)
    makkato "它们在……不同的层面上，都成立？"
    "（我点头。）"

    $ renpy.music.play("audio/voice/makkato/makkato_525.ogg", channel="voice", loop=False)
    makkato "那你就是在说——推理，不存在唯一解答。"
    "（麦卡托没有马上接话。）"

    $ renpy.music.play("audio/voice/makkato/makkato_526.ogg", channel="voice", loop=False)
    makkato "这很危险，香月。"
    $ renpy.music.play("audio/voice/makkato/makkato_527.ogg", channel="voice", loop=False)
    makkato "如果推理没有唯一解答……那推理本身，还有意义吗？"

    pause 1.0

    menu l6_reflect_choice_2:
        "（麦卡托的眼神，像在看一个叛教者。）"
        "「推理的意义在于接近真相，而非找到唯一答案。」":
            jump l6_path_open_ending
        "「也许推理本身就是一种游戏。」":
            jump l6_path_meta_ending


# ============================================================
# [BRANCH C] l6_path_uncertainty
#   玩家选择：不知道
#   策略：麦卡托直接讲述哥德尔不完备定理
# ============================================================
label l6_path_uncertainty:
    "（我……不知道。）"

    $ renpy.music.play("audio/voice/makkato/makkato_528.ogg", channel="voice", loop=False)
    makkato "诚实的回答。"

    pause 0.6

    $ renpy.music.play("audio/voice/makkato/makkato_529.ogg", channel="voice", loop=False)
    makkato "你不知道哪个答案是正确的。"
    $ renpy.music.play("audio/voice/makkato/makkato_530.ogg", channel="voice", loop=False)
    makkato "你不知道真相是否唯一。"
    $ renpy.music.play("audio/voice/makkato/makkato_531.ogg", channel="voice", loop=False)
    makkato "你甚至不知道——真相，是否存在。"
    "（我沉默。）"

    $ renpy.music.play("audio/voice/makkato/makkato_532.ogg", channel="voice", loop=False)
    makkato "这就是推理的极限。"

    jump l6_godel_theorem


# ============================================================
# [CORE SECTION] l6_two_cases
#   核心段落：麦卡托以密室庄正文刚讲的两案，点破玩家的矛盾
#   ⛔ 不重复复述两案细节（正文 queen 段已完整演绎）——只借其结论：
#     密室庄＝两个答案都无法证明；绘本＝零个答案明明有尸体
# ============================================================
label l6_two_cases:
    pause 1.0

    $ renpy.music.play("audio/voice/makkato/makkato_533.ogg", channel="voice", loop=False)
    makkato "刚才，我给你讲了两个案子。"
    "（……嗯。）"

    $ renpy.music.play("audio/voice/makkato/makkato_534.ogg", channel="voice", loop=False)
    makkato "一个，凶手必然是两个人中的一个——"
    $ renpy.music.play("audio/voice/makkato/makkato_535.ogg", channel="voice", loop=False)
    makkato "可我们俩，谁都证明不了自己的清白。"
    $ renpy.music.play("audio/voice/makkato/makkato_536.ogg", channel="voice", loop=False)
    makkato "另一个，凶手必然在二十个学生里——"
    $ renpy.music.play("audio/voice/makkato/makkato_537.ogg", channel="voice", loop=False)
    makkato "可我用排除法，把二十个，全部排除了。"

    pause 1.0

    $ renpy.music.play("audio/voice/makkato/makkato_538.ogg", channel="voice", loop=False)
    makkato "一个，有两个答案，都无法证明。"
    $ renpy.music.play("audio/voice/makkato/makkato_539.ogg", channel="voice", loop=False)
    makkato "一个，有零个答案，明明尸体就在那里。"

    pause 1.2

    $ renpy.music.play("audio/voice/makkato/makkato_540.ogg", channel="voice", loop=False)
    makkato "而你的手帐里——有三个答案。"
    $ renpy.music.play("audio/voice/makkato/makkato_541.ogg", channel="voice", loop=False)
    makkato "而且，每一个，都有证据支持。"

    pause 1.2

    $ renpy.music.play("audio/voice/makkato/makkato_542.ogg", channel="voice", loop=False)
    makkato "零个、两个、三个……"
    $ renpy.music.play("audio/voice/makkato/makkato_543.ogg", channel="voice", loop=False)
    makkato "都是推理系统的不完备性。"

    jump l6_philosophical_core


# ============================================================
# [CORE SECTION] l6_philosophical_core
#   哲学升华：推理的不完备性
# ============================================================
label l6_philosophical_core:
    "（推理系统的……不完备性？）"

    $ renpy.music.play("audio/voice/makkato/makkato_544.ogg", channel="voice", loop=False)
    makkato "对。"

    pause 0.8

    $ renpy.music.play("audio/voice/makkato/makkato_545.ogg", channel="voice", loop=False)
    makkato "任何推理系统，都无法保证唯一解。"
    $ renpy.music.play("audio/voice/makkato/makkato_546.ogg", channel="voice", loop=False)
    makkato "线索的完备性，无法验证。"
    $ renpy.music.play("audio/voice/makkato/makkato_547.ogg", channel="voice", loop=False)
    makkato "逻辑推理本身，可能得出矛盾。"

    pause 1.0

    $ renpy.music.play("audio/voice/makkato/makkato_548.ogg", channel="voice", loop=False)
    makkato "你的三个答案，都有严密的推理。"
    $ renpy.music.play("audio/voice/makkato/makkato_549.ogg", channel="voice", loop=False)
    makkato "但它们互相矛盾。"
    $ renpy.music.play("audio/voice/makkato/makkato_550.ogg", channel="voice", loop=False)
    makkato "这不是你的错。"
    $ renpy.music.play("audio/voice/makkato/makkato_551.ogg", channel="voice", loop=False)
    makkato "这是推理本身的限制。"

    pause 1.5

    "（那……我该怎么办？）"

    "（麦卡托沉默了一会儿。）"

    $ renpy.music.play("audio/voice/makkato/makkato_552.ogg", channel="voice", loop=False)
    makkato "你可以像我一样，用水泥封住它。"
    $ renpy.music.play("audio/voice/makkato/makkato_553.ogg", channel="voice", loop=False)
    makkato "或者……接受推理的不完备性。"
    $ renpy.music.play("audio/voice/makkato/makkato_554.ogg", channel="voice", loop=False)
    makkato "承认你的三个答案，都可能是'真相的某个侧面'。"

    pause 1.0

    $ renpy.music.play("audio/voice/makkato/makkato_555.ogg", channel="voice", loop=False)
    makkato "即使无法达到绝对真理——"
    $ renpy.music.play("audio/voice/makkato/makkato_556.ogg", channel="voice", loop=False)
    makkato "接近真相的过程，本身就有价值。"

    jump l6_ending_fadeout


# ============================================================
# [ENDING A] l6_path_open_ending
#   结局A：接受不完备性
# ============================================================
label l6_path_open_ending:
    "（推理的意义，在于接近真相，而非找到唯一答案。）"

    pause 1.0

    $ renpy.music.play("audio/voice/makkato/makkato_557.ogg", channel="voice", loop=False)
    makkato "……"
    $ renpy.music.play("audio/voice/makkato/makkato_558.ogg", channel="voice", loop=False)
    makkato "这是你——作为主谋的答案吗？"
    "（……也许吧。）"

    $ renpy.music.play("audio/voice/makkato/makkato_559.ogg", channel="voice", loop=False)
    makkato "你选择了一条艰难的路。"
    $ renpy.music.play("audio/voice/makkato/makkato_560.ogg", channel="voice", loop=False)
    makkato "接受推理的不完备性——这需要勇气。"
    $ renpy.music.play("audio/voice/makkato/makkato_561.ogg", channel="voice", loop=False)
    makkato "不过，这也许是最诚实的态度。"

    jump l6_ending_fadeout


# ============================================================
# [ENDING B] l6_path_meta_ending
#   结局B：元叙事觉醒
# ============================================================
label l6_path_meta_ending:
    "（也许推理，本身就是一种游戏。）"

    $ renpy.music.play("audio/voice/makkato/makkato_562.ogg", channel="voice", loop=False)
    makkato "游戏……吗。"
    "（他垂下眼。）"

    $ renpy.music.play("audio/voice/makkato/makkato_563.ogg", channel="voice", loop=False)
    makkato "那你有没有想过——谁是执棋者？"
    "（……）"

    $ renpy.music.play("audio/voice/makkato/makkato_564.ogg", channel="voice", loop=False)
    makkato "是你？"
    $ renpy.music.play("audio/voice/makkato/makkato_565.ogg", channel="voice", loop=False)
    makkato "还是……写下这一切的人？"

    pause 1.2

    "（他的视线越过我，落在窗上。）"
    "（不——这只是错觉。）"

    $ renpy.music.play("audio/voice/makkato/makkato_566.ogg", channel="voice", loop=False)
    makkato "回去吧。答案不在这里。"

    jump l6_ending_fadeout


# ============================================================
# [SECTION] l6_godel_theorem
#   哥德尔不完备定理的游戏化解释
# ============================================================
label l6_godel_theorem:
    $ renpy.music.play("audio/voice/makkato/makkato_567.ogg", channel="voice", loop=False)
    makkato "1931年，数学家哥德尔证明了——"
    $ renpy.music.play("audio/voice/makkato/makkato_568.ogg", channel="voice", loop=False)
    makkato "任何足够强的形式系统，都存在真但不可证的命题。"
    "（……什么意思？）"

    $ renpy.music.play("audio/voice/makkato/makkato_569.ogg", channel="voice", loop=False)
    makkato "简单来说——你的推理系统，就是一个形式系统。"
    $ renpy.music.play("audio/voice/makkato/makkato_570.ogg", channel="voice", loop=False)
    makkato "你无法在系统内部，证明'我的推理没有矛盾'。"

    pause 1.0

    $ renpy.music.play("audio/voice/makkato/makkato_571.ogg", channel="voice", loop=False)
    makkato "这不是你的错。"
    $ renpy.music.play("audio/voice/makkato/makkato_572.ogg", channel="voice", loop=False)
    makkato "这是推理本身的限制。"

    pause 1.5

    $ renpy.music.play("audio/voice/makkato/makkato_573.ogg", channel="voice", loop=False)
    makkato "不过——这不代表推理没有意义。"
    $ renpy.music.play("audio/voice/makkato/makkato_574.ogg", channel="voice", loop=False)
    makkato "即使无法达到绝对真理——"
    $ renpy.music.play("audio/voice/makkato/makkato_575.ogg", channel="voice", loop=False)
    makkato "接近真相的过程，本身就有价值。"

    jump l6_ending_fadeout


# ============================================================
# [ENDING] l6_ending_fadeout
#   统一的结局淡出（崩坏语义）
# ============================================================
label l6_ending_fadeout:
    pause 1.5

    "麦卡托的身影，停在烛火与油灯的明暗之间。"
    "窗外，碎裂的地平线没有恢复。"
    "那些漂浮的稿纸，也不再打转了。"

    pause 1.0

    scene black with fade
    pause 1.0

    "我回到了现实。"
    "手帐中的记录，依然矛盾。"
    "但我不再为此困扰。"

    pause 1.5

    # 返回主线（密室庄正文继续 → ch3_no_answer）
    return
