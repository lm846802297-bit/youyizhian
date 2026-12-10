## ============================================================
## 双对抗演出数据（P1-2 · 试点）
## 2026-09-30 落地
## ============================================================
## 结构契约（引擎 systems/reasoning/dual_opposition_engine.rpy 消费）：
##   DUAL_OPPOSITIONS[pid] = {
##     "antagonist":  str,       # A 位（舞台左）· P1-2 §4.2
##     "protagonist": str,       # B 位（舞台右）
##     "detector":    str,       # 侦探（终审，画外）
##     "layer_position": str,    # 挂点位置（挂 L3 主演出之前）
##     "beats": [ ... 4 拍 ... ]  # 顺序固定，不可少
##     "player_rebuttal": {      # ⭐ 玩家反驳候选（2 选 1）
##         "options": [ {id,text,evidence} x2 ],
##         "correct_id": str,
##     },
##   }
##
## ⚠ 文案纪律（P1-2 §5，逐拍自检）
##   · 拍 1 A 陈词：≤150 字，明确立场 + 列三条伪证；⛔ 不指真凶
##   · 拍 2 B 驳斥：≤100 字，引用具体线索 + 给具体理由；⛔ 不指真凶
##   · 拍 3 A 再驳：≤120 字，部分让步 + 保留核心；⛔ 不完全推翻、不指真凶
##   · 拍 4 侦探终审：≤50 字，指向真解方向 + 落幕感；⛔ 不点破真凶
##
## ⚠ 五条红线（MEMORY §三）：作案时刻不写出 / 作案人不出现在解说道具中
##   / 手帐"已抹"仅 R18·R13 / 锦书「2点」只作时间读法 / 原作未给分钟不发明
##
## ⚠ duration_seconds 为**估算中值**（P1-2 §4.1 给出的是区间 30 / 20-30 /
##   20-30 / 15-20），非固定演出时长；实际以演出节奏调试后按需调整，
##   数据侧仅记录该链的相对比例（30-33% / 20-25% / 20-25% / 15-20%）。
##
## ⚠ duration_seconds / beat_type 为引擎不消费的**演出元信息**，
##   供 P1-4 演出 UI（批次2 第 4 项）取用；引擎仅读 beats[].text /
##   beats[].speaker / player_rebuttal.*。
## ============================================================


define DUAL_OPPOSITIONS = {

    # ============================================================
    # 试点：毒杯（挂在 L3 主演出之前，N2 与 N3 之间）
    # 真解方向：R22（毒与替身同一计划）—— 不点破真凶绢代
    # ============================================================
    "DO_PILOT_POISON_CUP": {
        "antagonist": "木更津悠也",
        "protagonist": "麦卡托鲇",
        "detector": "木更津悠也",
        "layer_position": "L3前",

        "beats": [
            # ---- 拍 1 · A 陈词（≤150 字，从容；明确立场 + 三条伪证）----
            {
                "speaker": "木更津悠也",
                "text": "畝傍就是凶手。第一，他当晚曾在地狱之门附近被看见；第二，他是唯一能接触食物分发的人；第三，砒霜是连续数月喂下的——能长期接近的人，只有他。",
                "beat_type": "claim",
                "duration_seconds": 30,
                "stage_position": "left",
                "lighting": "focus",
                "sfx": "theatre_normal",
            },

            # ---- 拍 2 · B 驳斥（≤100 字，冷峻；引 H32 + 给理由）----
            # 🔴 2026-10-03 修订：原引 R22（"下毒与替身同步进行"）——
            #   ⛔ R22 是 **L4** 才发放的 Flag、"替身"是 L4 内容，而本场挂在 **L3 前**，
            #   ⛔ 等于在 L3 前剧透 L4。改引现象层 H32（慢性的毒）即可支撑同一论点：
            #   "慢性投毒没有某一个时刻" 这句话，本就不需要 R22。
            #   此立场本身被玩家反驳击中：B 把"机会／时刻"当成了唯一变量。
            {
                "speaker": "麦卡托鲇",
                "text": "不对。毒是慢性的——你自己也承认了，是连续数月喂下的。你举的不在场证明，对一个没有时刻的犯罪，根本无效。",
                "beat_type": "counter",
                "duration_seconds": 25,
                "stage_position": "right",
                "lighting": "dim",
                "sfx": "silence_clock",
                "evidence_ref": ["H32"],
            },

            # ---- 拍 3 · A 再驳（≤120 字，让步但保留；从容中透露不安）----
            {
                "speaker": "木更津悠也",
                "text": "你说得对，我那些不在场证明站不住。可畝傍未必是凶手……但机会也不是全部。那杯毒，总得有人知道它从哪来。这个「知道」，比时间更靠近答案。",
                "beat_type": "counter_against",
                "duration_seconds": 25,
                "stage_position": "left",
                "lighting": "half",
                "sfx": "silence",
            },

            # ---- 拍 4 · 侦探终审（≤50 字，落幕感；指向「知道」不点破）----
            {
                "speaker": "木更津悠也",
                "text": "时间不是答案。真正的问题，是谁知道那杯毒从哪里来——以及，谁知道那具尸体会被放在哪里。",
                "beat_type": "detector_final",
                "duration_seconds": 18,
                "stage_position": "center",
                "lighting": "spot",
                "sfx": "theatre_curtain",
            },
        ],

        # ⭐ 玩家反驳：2 选 1，只有 1 条真正击中 B 的逻辑漏洞
        #   ⛔ 选错不指出错因（引擎 do_submit_rebuttal 静默拒绝 + 计数）
        #   ⛔ 两条都不得指向真凶绢代、不得提 P1_EX 指认
        # 🔴 2026-10-03 修订（方案 B）：原 correct_id 用 evidence "R22"，
        #   而 R22 唯一挂载点在 d8_l4_reveal（L4）→ 玩家在本挂点（L3 前）
        #   **永远不可能持有** → 一旦加持有过滤即死锁。两条现全为 H 类现象层。
        "player_rebuttal": {
            "options": [
                {
                    # 同意对方（故不是漏洞）——"没有时刻"这个说法本身无法被反驳
                    "id": "rb_poison_alibi",
                    "text": "慢性投毒确实没有某一个时刻——这一点你说得对。",
                    "evidence": "H32",
                },
                {
                    # ⭐ 击中漏洞：B 假设"没有时刻⇒在场无关"，
                    #   但 H38 表明有人不必在场也能进入——机会不是唯一变量。
                    "id": "rb_poison_opportunity",
                    "text": "没有时刻，不等于没人能靠近。储藏室不上锁——进得去的人，不需要在场。",
                    "evidence": "H38",
                },
            ],
            # 只有这条击中 B 的漏洞：B 把「机会／时刻」当成了唯一变量，
            # 而 H38（不上锁的储藏室）表明不需要在场也能进入。
            "correct_id": "rb_poison_opportunity",
        },
    },

    # ============================================================
    # 第二试点：地狱之门密室（挂在 d1b_ch3 鉴识段后，L3 前）
    #   正确材料 = H23「门扉内外把手新指纹仅伊都、有马」（可选线索，channel=可选）
    #   玩家可能没拿到 → 过滤可见 → M-5 完整机制验证点
    # ⭐ 用途：验证 M-5 举证材料约束在 H23 可选条件下的可见效果
    #   ⛔ 平行轨道：不影响 N3 表决 / 层门 / hs_results
    # ============================================================
    "DO_PILOT_HELL_GATE": {
        "antagonist": "麦卡托鲇",
        "protagonist": "木更津悠也",
        "detector": "麦卡托鲇",
        "layer_position": "L3前（d1s05 鉴识段后）",

        "beats": [
            # ---- 拍 1 · A 陈词（麦卡托：装置说不成立，密室需要人在内侧操作）----
            {
                "speaker": "麦卡托鲇",
                "text": "地狱之门的密室是个完全密室。第一，钥匙在有马手里，门从里面锁上；第二，任何定时装置或丝线机关——都必须有人在内侧先操作过门闩；第三，那扇门闩除了人谁也拨不动。所以，作案者一定曾进入过那个房间。这不是推测，是逻辑。",
                "beat_type": "claim",
                "duration_seconds": 30,
                "stage_position": "left",
                "lighting": "focus",
                "sfx": "theatre_normal",
            },

            # ---- 拍 2 · B 驳斥（木更津：有马自己锁门，不是凶手操作）----
            #   引 H23：门内把手只有二人新指纹——如果"有人操作过门闩"，指纹应当是三人以上。
            #   ⛔ 不指真凶，不点破雾绘；只说"有马自己锁门"这一可能性。
            {
                "speaker": "木更津悠也",
                "text": "不对。门内把手上的新指纹只有伊都与有马——没有第三个人的指纹。如果有人从外侧用了装置，门闩就必须被内侧某个人操作过；那样的话，指纹就不止两个。所以，密室不是装置造成的，是有马自己锁的门。",
                "beat_type": "counter",
                "duration_seconds": 28,
                "stage_position": "right",
                "lighting": "dim",
                "sfx": "silence_clock",
                "evidence_ref": ["H23"],
            },

            # ---- 拍 3 · A 再驳（麦卡托：让步但保留可能性）----
            {
                "speaker": "麦卡托鲇",
                "text": "你说得对，指纹确实是两人。可是——有马死的时候左手攥着钥匙，痉挛状态很难松手。万一他是在死前最后那一刻自己锁的门呢？这样的话，装置仍然可能从外侧起作用。",
                "beat_type": "counter_against",
                "duration_seconds": 26,
                "stage_position": "left",
                "lighting": "half",
                "sfx": "silence",
            },

            # ---- 拍 4 · 侦探终审（麦卡托：指向「有马自己锁门」方向）----
            {
                "speaker": "麦卡托鲇",
                "text": "真正的问题是：谁在那间房间里，让有马自己锁了门——以及，雾绘当时在哪里。",
                "beat_type": "detector_final",
                "duration_seconds": 18,
                "stage_position": "center",
                "lighting": "spot",
                "sfx": "theatre_curtain",
            },
        ],

        # 玩家反驳：2 选 1，只有 1 条真正击中 B 的逻辑漏洞
        #   ⛔ 两条都不得指向真凶雾绘、不得提 P1_EX 指认
        # 🔴 H23 是可选线索（channel=可选），玩家可能没拿到 → 正确选项不出现
        "player_rebuttal": {
            "options": [
                {
                    # 同意对方（无漏洞可击）——"装置仍可能工作"这个说法本身无法被反驳
                    "id": "rb_hellgate_device",
                    "text": "有马死前痉挛时自己锁门，装置仍然可能从外侧起作用。",
                    "evidence": "H22",
                },
                {
                    # ⭐ 击中漏洞：指纹仅二人 → 内侧必须有人操作 → 装置说不成立
                    "id": "rb_hellgate_fingerprint",
                    "text": "门内把手只有伊都和有马两个人的新指纹——如果装置从外侧操纵，内侧必须有人操作门闩，指纹应该是三人以上。没有第三人，装置说不成立。",
                    "evidence": "H23",
                },
            ],
            "correct_id": "rb_hellgate_fingerprint",
        },
    },

    # ============================================================
    # 【P3① 定案 · 2026-10-09】新增 3 场（丰富度优先）
    #   来源：`P3四项_定案_20261009.md` ①
    #   ⭐ 本批**保持 4 拍结构**（⛔ 零引擎改动——6 拍需改状态机，列为后续增强）
    #   ⛔ 宪法边界（逐场自检）：
    #      · 驳回走**现象层**（玩家举证＝证据，⛔ 非角色权威）
    #      · ⛔ 选错静默拒绝、⛔ 不泄漏答案
    #      · ⛔ 不点破真凶（C.3b）
    #      · L5 场次须守 **L5-Z 五纪律**（⛔ 香月不解释自己；"谁杀的"→"谁写的"）
    # ============================================================

    # ============================================================
    # 第 3 场：L2 第二层（乙型-5「第二层从未被正面反驳」）
    #   真解方向：不点破绢代；只让「L2 覆盖不到前史」这一结构事实显形
    #   ⭐ 这是七条乙型中**唯一可能改变凶手**的一条（总集 §18.5）
    # ============================================================
    "DO_L2_MAKKATO": {
        "antagonist": "麦卡托鲇",
        "protagonist": "木更津悠也",
        "detector": "麦卡托鲇",
        "layer_position": "L2揭示后（d7_church 讲坛段后）",

        "beats": [
            # ---- 拍 1 · A 陈词（麦卡托：第二层的三条支柱）----
            {
                "speaker": "麦卡托鲇",
                "text": "我的第二层从来没有被推翻过。第一，钥匙是在发现尸体时被塞进死者左手的——最早看到那只手的人，是你；第二，菅彦是你的共犯，他有动机，也有位置；第三，动机是梅德韦杰夫的血债。三条都在，你只是没有回答。",
                "beat_type": "claim",
                "duration_seconds": 30,
                "stage_position": "left",
                "lighting": "focus",
                "sfx": "theatre_normal",
            },

            # ---- 拍 2 · B 驳斥（木更津：引 S1 前史——砒霜早于一切）----
            #   ⛔ 不指真凶；只说"你的链条盖不到前史"这一结构事实
            {
                "speaker": "木更津悠也",
                "text": "不对。你的链条从第四案开始。可多侍摩的砒霜是连续数月喂下的——那早于你抵达苍鸦城，也早于菅彦可能参与的任何一个时刻。你覆盖的是后半程，不是全程。",
                "beat_type": "counter",
                "duration_seconds": 28,
                "stage_position": "right",
                "lighting": "dim",
                "sfx": "silence_clock",
                "evidence_ref": ["H32", "H43"],
            },

            # ---- 拍 3 · A 再驳（麦卡托：让步但保留）----
            {
                "speaker": "麦卡托鲇",
                "text": "前史确实在更早的地方。可是——如果投毒者与执行者从来不是同一个人呢？那样的话，我只需要解释执行的那一半，而那一半，我解释得很干净。",
                "beat_type": "counter_against",
                "duration_seconds": 26,
                "stage_position": "left",
                "lighting": "half",
                "sfx": "silence",
            },

            # ---- 拍 4 · 侦探终审（麦卡托：指向"分工"这个方向）----
            {
                "speaker": "麦卡托鲇",
                "text": "真正的问题不是「谁下的毒」，而是——谁从最开始就在安排这一切。那个人，比我更早。",
                "beat_type": "detector_final",
                "duration_seconds": 18,
                "stage_position": "center",
                "lighting": "spot",
                "sfx": "theatre_curtain",
            },
        ],

        # 玩家反驳：2 选 1
        #   ⛔ 两条都不得指向真凶绢代、不得提 L4/L5
        "player_rebuttal": {
            "options": [
                {
                    # 同意对方（这条无法被反驳：L2 确实只覆盖后半程）
                    "id": "rb_l2_halfway",
                    "text": "你说得对，你只解释了后半程。",
                    "evidence": "H32",
                },
                {
                    # ⭐ 击中漏洞：覆盖不到前史 ⇒ 不能取代覆盖全程的解
                    "id": "rb_l2_presession",
                    "text": "你的链条盖不到前史——砒霜早于你抵达苍鸦城。一个盖不住全程的解，取代不了盖得住全程的解。",
                    "evidence": "H32",
                },
            ],
            "correct_id": "rb_l2_presession",
        },
    },

    # ============================================================
    # 第 4 场：L4 第四层（香月 vs 麦卡托）
    #   真解方向：不点破；让「伪凶手是被制造的」这一事实显形
    # ============================================================
    "DO_L4_KAGAMI": {
        "antagonist": "麦卡托鲇",
        "protagonist": "香月",
        "detector": "木更津悠也",
        "layer_position": "L4揭示后（d8_l4_reveal 段后）",

        "beats": [
            # ---- 拍 1 · A 陈词（麦卡托：第四层的三条）----
            {
                "speaker": "麦卡托鲇",
                "text": "第四层说，凶手把一颗头从棺材里取出来、用在了别处。第一，那口棺在开棺之前没人动过；第二，白粉是后来涂上去的；第三，所有指向雾绘的证据，都太整齐了。整齐得像是有人摆好的。",
                "beat_type": "claim",
                "duration_seconds": 30,
                "stage_position": "left",
                "lighting": "focus",
                "sfx": "theatre_normal",
            },

            # ---- 拍 2 · B 驳斥（香月：引 H41 头身同处——错置本身有目的）----
            {
                "speaker": "香月",
                "text": "不对。第一案头身分离、第二案头身分置，到第三案却把头留在了身体旁边。错置不是失误，是手法。而第四层说的那颗头，恰好补上了第一案少掉的那一颗。",
                "beat_type": "counter",
                "duration_seconds": 28,
                "stage_position": "right",
                "lighting": "dim",
                "sfx": "silence_clock",
                "evidence_ref": ["H41", "H10"],
            },

            # ---- 拍 3 · A 再驳（麦卡托：让步但保留）----
            {
                "speaker": "麦卡托鲇",
                "text": "头确实对得上。可是——你说不出那把钥匙是怎么回到有马手里的。少了这一环，你的第四层就只是一半。",
                "beat_type": "counter_against",
                "duration_seconds": 26,
                "stage_position": "left",
                "lighting": "half",
                "sfx": "silence",
            },

            # ---- 拍 4 · 侦探终审（木更津：指向"被制造"这个方向）----
            {
                "speaker": "木更津悠也",
                "text": "你制造了一个伪凶手。而制造一个伪凶手，本身就是一种自白。",
                "beat_type": "detector_final",
                "duration_seconds": 18,
                "stage_position": "center",
                "lighting": "spot",
                "sfx": "theatre_curtain",
            },
        ],

        # 玩家反驳：2 选 1
        "player_rebuttal": {
            "options": [
                {
                    # 同意对方（钥匙缺口确实存在——⛔ 不补答，这是宪法）
                    "id": "rb_l4_key",
                    "text": "你说得对，钥匙那一环我说不清。",
                    "evidence": "H20",
                },
                {
                    # ⭐ 击中漏洞：错置有目的 ⇒ 指向是被人摆好的
                    "id": "rb_l4_staged",
                    "text": "错置有目的，而指向她的证据又太整齐——被摆好的证据，本身就是证据。",
                    "evidence": "H41",
                },
            ],
            "correct_id": "rb_l4_staged",
        },
    },

    # ============================================================
    # 第 5 场：L5 第五层（香月 vs 木更津）
    #   🔴 **L5-Z 五纪律**（逐条自检）：
    #      · ⛔ 不得表述为「香月策划了全部七案」（只支持「参透并利用」）
    #      · ⛔ 香月不解释自己（一开口解释动机，反陈词就退化成正典）
    #      · 玩家追问「谁杀的」→ 回应「**谁写的**」
    # ============================================================
    "DO_L5_KISARAZU": {
        "antagonist": "香月",
        "protagonist": "木更津悠也",
        "detector": "木更津悠也",
        "layer_position": "L5揭示后（epilogue 段）",

        "beats": [
            # ---- 拍 1 · A 陈词（香月：第五层的三条——⛔ 只陈述"参透"，不解释动机）----
            {
                "speaker": "香月",
                "text": "我知道这座宅子里在发生什么。第一，每一次斩首都对应着一部作品；第二，那些作品不是被选中的，是被凑齐的；第三，凑齐它们的人，从最开始就知道自己要凑的是什么。",
                "beat_type": "claim",
                "duration_seconds": 30,
                "stage_position": "left",
                "lighting": "focus",
                "sfx": "theatre_normal",
            },

            # ---- 拍 2 · B 驳斥（木更津：引 R06/R07——比拟需要环境）----
            #   ⛔ 不指真凶；只指出"知道"与"安排"是两件事
            {
                "speaker": "木更津悠也",
                "text": "不对。知道一个人在做什么，和替他把路铺好，是两件事。你说你参透了——可参透的人，为什么一直没有说？",
                "beat_type": "counter",
                "duration_seconds": 28,
                "stage_position": "right",
                "lighting": "dim",
                "sfx": "silence_clock",
                "evidence_ref": ["R06", "R07"],
            },

            # ---- 拍 3 · A 再驳（香月：⛔ **不解释自己**——只回"谁写的"）----
            {
                "speaker": "香月",
                "text": "你问错了问题。你一直在问「谁杀的」。可这栋宅子里，从头到尾只有一件事值得问——谁安排的。",
                "beat_type": "counter_against",
                "duration_seconds": 26,
                "stage_position": "left",
                "lighting": "half",
                "sfx": "silence",
            },

            # ---- 拍 4 · 侦探终审（木更津：落幕感，⛔ 不给结论）----
            {
                "speaker": "木更津悠也",
                "text": "……那我换个问法。这本书，是谁合上的？",
                "beat_type": "detector_final",
                "duration_seconds": 18,
                "stage_position": "center",
                "lighting": "spot",
                "sfx": "theatre_curtain",
            },
        ],

        # 玩家反驳：2 选 1
        #   ⛔ 两条都不得让香月解释动机（L5-Z）
        "player_rebuttal": {
            "options": [
                {
                    # 同意对方（参透≠安排，这条无法反驳）
                    "id": "rb_l5_knew",
                    "text": "你说得对，参透和安排是两回事。",
                    "evidence": "R06",
                },
                {
                    # ⭐ 击中漏洞：问题本身问错了方向
                    "id": "rb_l5_who_wrote",
                    "text": "问「谁杀的」永远问不出答案——该问的是「谁安排的」。",
                    "evidence": "R07",
                },
            ],
            "correct_id": "rb_l5_who_wrote",
        },
    },

}

## ============================================================
## 演出样式（P1-2 §4.2 舞台视觉规格 + §4.1 时长比例）
## ============================================================
## ⚠ 数据驱动样式：色值/字号/边距全部在此，UI 零硬编码。
##   美术风格化（AI 图生图或整体换色）只改本块即可，
##   UI 与探针都不用动。
##
## 色板对齐现有推理链 UI（reasoning_chain_ui.rpy，已验证的手帐基调）：
##   深黑底 #0a0806 / 面板 #1a140c / 正文 #e8e0d0 / 次文 #a09588
##   / 金 #b8924a / 绿（已立论）#6a8542 / 灰未选 #6a6258
## 角色分色（P0-3 §2.2 图例纪律：每图 ≤4 类，本台共 3 类）：
##   A 陈词＝主张，取金（与「已成立」呼应）
##   B 驳斥＝冷峻，取低饱和暗褐（压暗、冷）
##   侦探终审＝落幕，取金＋更暖的正文色（收束感）
##
## ⛔ 样式里不含答案信息（不写「哪条是正解」的颜色）——零剧透。
## ============================================================

define DUAL_OPPOSITION_STYLE = {
    # ---- 舞台底色与聚光（§4.2）----
    "stage_bg": "#0a0806",
    "stage_vignette": "#14100c",
    "frame_bg": "#14100c",
    "panel_bg": "#1a140c",

    # ---- 文本主色 ----
    "text_main": "#e8e0d0",
    "text_dim": "#a09588",
    "text_faint": "#6a6258",
    "accent_gold": "#b8924a",

    # ---- 角色分色（3 类）----
    "role_a": "#b8924a",           # A 陈词：主张
    "role_a_panel": "#1f1a0f",     # A 陈词面板底（暖金调）
    "role_b": "#8a7464",           # B 驳斥：冷峻
    "role_b_panel": "#171412",     # B 驳斥面板底（冷褐调）
    "role_detector": "#c9a25e",    # 侦探终审：落幕
    "role_detector_panel": "#241d10",

    # ---- 反驳候选（证据 chip）----
    "chip_bg": "#3a352c",
    "chip_hover": "#4a453c",
    "chip_done": "#3a5520",
    "chip_done_text": "#6a8542",
    "chip_text": "#e8e0d0",
    # ⭐ 2026-10-03 M-5 方案 C：「无足够证据」选项样式
    "chip_muted": "#2a2520",          # 未持有时降级显示（更低饱和度）
    "text_muted": "#8a7f72",          # 对应文字色

    # ---- 字号（§4.3 文本规格）----
    "size_title": 30,              # 标题
    "size_role": 17,               # 角色名
    "size_claim": 20,              # 陈词正文（最长的一拍）
    "size_counter": 19,            # 驳斥正文
    "size_rebuttal": 19,           # 玩家反驳正文
    "size_final": 21,              # 侦探终审（落幕需更醒目）
    "size_evidence": 16,           # 证据 chip
    "size_hint": 17,               # 提示语

    # ---- 布局（§4.2 舞台位置：A 左 / B 右 / 侦探中）----
    "w_stage": 1160,               # 舞台宽
    "h_stage": 700,                # 舞台高
    "beat_total": 4,               # 总拍数（末拍判定落幕）
    "beat_xpos_a": 0.55,           # A 位横向锚点（略偏左）
    "beat_xpos_b": 0.45,           # B 位横向锚点（略偏右）
    "beat_xpos_detector": 0.5,     # 侦探位（正中）
    "beat_opacity_enter": 0.0,     # 发言前静默（0.5s）淡入起点
    "beat_opacity_full": 1.0,
    "fade_seconds": 0.5,           # §4.2 每次发言前短暂静默 0.5s

    # ---- 交互 ----
    "rebuttal_prompt": "（此刻，由你回敬。）",
    "rebuttal_silent": "（他没有再看你一眼。）",   # 静默拒绝：不指出错因
}
