# ============================================================================
# data/nohu_side.rpy —— 《鸦》DLC（野户村篇）· 村侧独立子地图（橘花视角）
# ----------------------------------------------------------------------------
# 出处：docs/02_系统设计/鸦DLC_全篇施工图_排期表_20261014.md §六「丙」
#   ＝ 橘花视角做成**可操作潜入段**（玩家点相邻节点、拿独立 NC 线索）；
#     樱花视角一律**不可干预演出**（守宪法 C1「玩家不亲手杀人」）。
#
# 🔴 排期表 §一 硬规则（本文件全部遵守）：
#   ① 村侧段＝线性插曲的一部分，⛔ 不调 nohu_advance_time／nohu_move_to／nohu_look
#      ⇒ 村侧移动**不占时段格**，玩家走多少步，香月那一日的时段一格不动。
#   ② 节点必须是探索面**已有**的地点 id（⛔ 不为村侧单开只走一次的节点）：
#      本表只引用 nohu_places.rpy 的 village_in／river／ruin。
#   ③ NC 线索是**独立线索袋**：⛔ 不写 nohu_clues（那是香月的 N 线索袋）、
#      ⛔ 不经 add_clue／store.collected、⛔ 不占 N 编号空间。
#
# 🔴 文体：第三人称（原作村侧章即第三人称）⇒ 文案不用「我」，⛔ 不用 "（…）" 内省腔。
# 🔴 文案纪律：只写现象；⛔ 不计数（零分母）；⛔ 不给结论（丙型永不裁定）。
#
# ────────────────────────────────────────────────────────────────────────────
# 🔴🔴 v2（2026-10-15 · 本轮只做**内核**）：NC 线索改为**按章 ctx 分组**
# ────────────────────────────────────────────────────────────────────────────
# v1 的局限：NC01–NC03 全绑 ch03、一个节点恒一条 ⇒ 后面的章（ch05/ch18/ch20/ch23…）
#   直接 call 进来只会得到「（这里没有新的东西可看了。）」——子地图等于空转。
# v2 形状（⚫ 只加一层索引，⛔ 不动节点表/道路表/三个既有函数名）：
#     store.nohu_side_ctx  章 key（"ch03"／"ch05"…），进入村侧段前由调用点置位
#     NOHU_SIDE_CHAPTERS   ctx → {节点 id: [clue_id, …]}   该章该点可拿的线索（有序）
#     NOHU_SIDE_CLUES      clue_id → dict(title/text/src)  正文（编号空间不变）
#   ⇒ 同一节点在不同章可给不同线索；同章同节点可挂多条（`look` 一次取一条）。
#   ⇒ NC 编号仍**全局唯一**：袋 store.nohu_side_got ⛔ 不按章清空（周目内只发一次）。
#
# 🔴 为什么 ctx 走 store 变量而不带参：`label nohu_side_run` 签名⛔ 不改
#   （DLC 内无一「带参 call」先例，改了要动 5 个既有调用点＋门禁取证面）。
#   ⇒ **契约**：每个调用点必须在 `call nohu_side_run` 的**紧邻上一行**置 ctx：
#         $ nohu_side_set_ctx("ch05")
#         call nohu_side_run
#     ⚠️ 忘了置 ⇒ 沿用上一章的 ctx（串章发线索）⇒ 置位函数对未登记章返回 False。
#   ⚠️ 旧存档没有 nohu_side_ctx 键 ⇒ `default` 自动补 "ch03" ⇒ v1 行为逐字不变。
# ============================================================================
init offset = -1

default nohu_side_at = "ruin"      # 橘花当前站在哪个村侧节点（章段入口＝废屋）
default nohu_side_got = []          # 村侧独立线索袋（NC 编号，只存 id）
# v2：章 key（"ch03"／"ch05"…）。⛔ 不是玩家面文本，只是 ctx 串（判据 35ch 同类）。
default nohu_side_ctx = "ch03"


init python:
    # 村侧节点：只引用探索面已有的地点 id（见 nohu_places.rpy）
    # ⭐ v2：原 clue 键已**停止读取**（发放口径移到 NOHU_SIDE_CHAPTERS）⇒ 为避免双事实源
    #   漂移（v1 的 NC01/02/03 与新表两处各写一遍、改一处漏一处），这里**删除 clue 键**；
    #   ch03 的对应关系原样登记在 NOHU_SIDE_CHAPTERS["ch03"]（⛔ 不改内容，只迁位置）。
    #   ⚠️ 门禁无 `NOHU_SIDE_*` 专项校验（节点 id 合法性／边子集／NC 唯一）⇒ 靠自律。
    NOHU_SIDE_NODES = {
        "village_in": {"name": "村口", "bg": "bg_nohu_village_in",
                       "x": 0.30, "y": 0.58},
        "river": {"name": "镜川", "bg": "bg_nohu_river",
                  "x": 0.52, "y": 0.74},
        "ruin": {"name": "废屋", "bg": "bg_nohu_ruin",
                 "x": 0.64, "y": 0.22},
    }

    # 村侧道路：只用探索面已有的边（nohu_places.rpy 的 NOHU_EDGES 子集）
    NOHU_SIDE_EDGES = [
        ("village_in", "river"),
        ("river", "ruin"),
    ]

    NOHU_SIDE_START = "ruin"

    # NC 线索（独立编号空间 NC01–NC99；⛔ 不属 N／H／R／U／W）
    #   text 为第三人称手帐记述（村侧章口径）；src 为原作取证行号（不上屏）
    # ⭐ v2 变更：本表**只管正文**；「哪一章、哪个节点能拿哪条」由 NOHU_SIDE_CHAPTERS 管。
    #   ⚠️ NC01–NC03 三条**保持 v1 逐字不变**（ch03 仍在跑，旧存档/新周目行为不得漂移）。
    NOHU_SIDE_CLUES = {
        "NC01": dict(
            title="唯部谷的田",
            text="妈妈和隔壁的和原阿姨低声说着话。昨天乌鸦又来了，这次落在唯部谷的田里。妈妈瞪了他一眼，说这不是给小孩听的。",
            src="L995-L997",
        ),
        "NC02": dict(
            title="河堤上的钓竿",
            text="朝萩单手拿着钓竿，站在河堤上。朝萩和其他人一样，不怎么喜欢野长濑叔叔，却总是耐心地听橘花说话。",
            src="L1113-L1125",
        ),
        "NC03": dict(
            title="少了几样",
            text="柜上的器具少了几样。橘花认定：村里人把它们当成不祥之物，不会有人拿走。一定是杀死叔叔的人在争斗中打破了器具，又怕被发现，才带回去的。",
            src="L1099-L1101",
        ),
        # ── 以下为 v2 后续批追加（ch05/ch18/ch20/ch23 四章）──
        "NC04": dict(
            title="辰人见到了",
            text="阿啄懊恼地说，辰人见到了那位外人。那个外人刚好晃过他们家门口。阿啄是在那之后才到他们家玩的，如果他早一步抵达，就可以看到外人了。他的口吻就像是不小心让自己养的山雀逃跑了一样。",
            src="L1822-L1828",
        ),
        "NC05": dict(
            title="不熟西村地理",
            text="橘花摇摇头。他不太熟悉西村的地理环境。除非像菅平家那么大，他才认得出来。阿啄也说不知道。阿啄的父亲一年前带他去过一次千本家，不过那时候是傍晚，所以他也不太记得了。",
            src="L1860-L1864",
        ),
        "NC06": dict(
            title="空街与野长濑家",
            text="连接南北桥的街道已经看不到人影。路上的人家院子里也只有牛、鸡等牲畜，不像是有人在家的样子。冷风穿过房舍之间，飕飕声使橘花联想起野长濑叔叔家特有的凄冷与寂静。",
            src="L6786",
        ),
        "NC07": dict(
            title="宿舍只住得下五六人",
            text="翼赞会的宿舍是一栋只有土间和一间房间的小屋。这栋建筑比家境不佳的橘花家还要小，根本不适合每天居住。根据阿啄的说法，一晚大概也只能住个五六人。在乌鸦骚动之后，大家与其挤在如此狭小的地方，都宁愿回家早点休息。",
            src="L6796",
        ),
        "NC08": dict(
            title="醉汉被打成重伤",
            text="橘花和朝萩溜进翼赞会宿舍的室内。寂静的室内只听得到自己心脏跳动的声音。之前有个人喝醉酒和翼赞会的人起了争端，结果被打成重伤躺了一个月之久。这个消息是阿啄告诉他们的。",
            src="L6804",
        ),
        "NC09": dict(
            title="昨夜来过",
            text="妈妈把脸贴近到几乎碰到橘花的鼻子，对他说：昨天晚上你上床之后，啄雅的哥哥来过我们这里，不过我没把你叫醒。他说啄雅到晚上都还没回家，担心会不会是遭到乌鸦攻击了。",
            src="L7344",
        ),
        "NC10": dict(
            title="大群乌鸦",
            text="昨天傍晚大群乌鸦在空中飞翔。自薪能祭典以来，这还是头一次看到它们的身影。橘花躲在家里，把窗户打开一条缝，战战兢兢地窥视着在远方发出疯狂叫声的乌鸦。",
            src="L7346",
        ),
        "NC11": dict(
            title="草丛里发抖",
            text="橘花蹲在河堤的草丛里，全身发抖。他的眼睛开始湿润。他在流泪。为什么呢？他并不感到悲哀呀。他心中感到不解，随手拔了两三根草。",
            src="L8046",
        ),
        "NC12": dict(
            title="阿啄的梦想",
            text="阿啄的梦想是什么呢？橘花最终还是无法得知。朝萩说过，犯人就快找到了。他们对着阿啄的遗体发誓，从明天起要努力寻找犯人。",
            src="L8064-L8066",
        ),
        # ── 以下为四章村侧补挂（ch08/ch10/ch14/ch16）──
        # ⭐ 取证方法（2026-10-16 · 判据 35ks）：⛔ 不可用宽松 grep presence 判「已演」
        #   （会漏判／误判）⇒ 走「原作句归一化 → 8 字滑窗 → 该章剧本全文子串命中」；
        #   抗原作 OCR 错字（例「自一阵子」⇒ 剧本订正为「前一阵子」）。
        "NC13": dict(
            title="岔开话题",
            text="今天阿啄并没有露出不耐的表情，只是点了点头。后来橘花为了缓和局面，试着把话题岔开。",
            src="L2576／L2620",
        ),
        "NC14": dict(
            title="竹笼要怎么编",
            text="编竹笼是需要技巧的。得把竹条交互重叠、绑紧，编成有深度的笼子——哥哥和橘花都还做不到。",
            src="L3410",
        ),
        "NC15": dict(
            title="调查的计划",
            text="朝萩难得来访，说今天要和阿啄见面，一同讨论调查的计划。",
            src="L3412",
        ),
        "NC16": dict(
            title="带钓竿来的理由",
            text="朝萩今天一见面就皱着眉头，解释自己为什么带着钓竿来。他说，去年十岁庆祝会的时候，三个人穿着礼服到宫殿，回家之后也是立刻被大人命令脱下来。",
            src="L4790／L4800",
        ),
        "NC17": dict(
            title="进不去的宿舍",
            text="阿啄想到翼赞会的宿舍里头看看。可是翼赞会的人晚上都聚在那里，就算跑去跟他们说想到里头看看，他们也不可能大方开门让三个小孩进去。",
            src="L4922",
        ),
        "NC18": dict(
            title="想不透",
            text="朝萩虽然那样说，橘花却也想不透——那究竟会是什么样的情报。",
            src="L5738",
        ),
    }

    # ⭐ v2·章 → 节点 → 线索 id 列表（该章走村侧时可拿的 NC，顺序即发放顺序）
    #   ⚠️ 只登记**真有内容**的章；未登记的章（ctx 无此键）⇒ 就地空表（子地图只可移动）。
    NOHU_SIDE_CHAPTERS = {
        # 第三章 C6（v1 原样照搬：一节点一条 ⇒ 列表长度 1）
        "ch03": {
            "village_in": ["NC01"],
            "river": ["NC02"],
            "ruin": ["NC03"],
        },
        # 第五章 C6（插点＝D 段末 E 段头注前，原作 L1822/L1860 底本）
        #   ⚠️ 逐字底本对应：NC04 见 nohu_ch05.rpy:125/:150（斑纹/绿衣已逐字演，不可再用）；
        #      L1830/L1834 亦已在 :237/:240 演 ⇒ 本条只取辰人见到外人＋不熟西村地理。
        "ch05": {
            "village_in": ["NC04"],
            "river": ["NC05"],
        },
        # 第十八章（插点＝B 段头注前，原作 L6786/L6796/L6804 底本）
        #   ⚠️ L6862/L6866 已在 nohu_ch18.rpy:200/:196 逐字演 ⇒ 不可再用。
        "ch18": {
            "village_in": ["NC06"],
            "ruin": ["NC07", "NC08"],
        },
        # 第二十章（插点＝出门前 :304 之后，原作 L7344/L7346 底本）
        #   ⚠️ L7394/L7434/L7478-7488 已在 nohu_ch20.rpy:308-345 逐字演 ⇒ 不可再用。
        "ch20": {
            "village_in": ["NC09"],
            "river": ["NC10"],
        },
        # 第二十三章（插点＝中州默祷后 :116 之后，原作 L8046/L8064 底本）
        #   ⚠️ L8048/L8060 已在 nohu_ch23.rpy:91-116 演 ⇒ 不可再用。
        "ch23": {
            "river": ["NC11"],
            "ruin": ["NC12"],
        },
        # ── 以下四章为「补挂批」（2026-10-16）──
        # ⭐ 形态：每章＝【专属 NC（在前，优先发）】＋【ch03 补拿项 NC01/02/03（在后）】。
        #   ⇒ 补拿项的作用＝杜绝「空袋子」：v1 时代 NC01-03 可在任意章补拿，v2 按章分组后
        #     该补拿路径断掉 ⇒ 这里**显式带上**，玩家在 ch03 没拿全的仍可在后续章补拿
        #     （袋 store.nohu_side_got 全局只发一次 ⇒ ⛔ 无重复发放风险）。
        #   ⇒ 列表顺序即发放顺序：`nohu_side_look()` 取第一条未拿的 ⇒ 专属 NC 先到手。
        "ch08": {
            "village_in": ["NC13", "NC01"],
            "river": ["NC02"],
            "ruin": ["NC03"],
        },
        "ch10": {
            "village_in": ["NC14", "NC15", "NC01"],
            "river": ["NC02"],
            "ruin": ["NC03"],
        },
        "ch14": {
            "village_in": ["NC17", "NC01"],
            "river": ["NC16", "NC02"],
            "ruin": ["NC03"],
        },
        "ch16": {
            "village_in": ["NC18", "NC01"],
            "river": ["NC02"],
            "ruin": ["NC03"],
        },
    }

    def nohu_side_ctx_clues(pid=None):
        """当前 ctx 下、给定节点（默认当前站位）可拿的线索 id 列表（有序）。"""
        _tbl = NOHU_SIDE_CHAPTERS.get(store.nohu_side_ctx, {})
        if pid is None:
            pid = store.nohu_side_at
        return list(_tbl.get(pid, []))

    def nohu_side_set_ctx(ctx):
        """置章 ctx。返回 False ⇒ 该章未登记（调用点应立即发现，别静默串章）。"""
        if ctx not in NOHU_SIDE_CHAPTERS:
            return False
        store.nohu_side_ctx = ctx
        return True

    def nohu_side_neighbors(pid):
        """村侧可去的相邻节点（只看村侧道路表，⛔ 不看探索面的幕门控）。"""
        out = []
        for _a, _b in NOHU_SIDE_EDGES:
            if _a == pid and _b not in out:
                out.append(_b)
            elif _b == pid and _a not in out:
                out.append(_a)
        return out

    def nohu_side_move(pid):
        """村侧走一步：⛔ 不消耗时段，只改村侧站位。返回是否成功。"""
        if pid not in nohu_side_neighbors(store.nohu_side_at):
            return False
        store.nohu_side_at = pid
        return True

    def nohu_side_look():
        """村侧看看这里：拿当前节点在**当前 ctx** 下的下一条 NC 线索。
        返回线索正文；无新线索返回 None。
        ⛔ 写的是村侧独立袋 store.nohu_side_got，不碰 store.nohu_clues／collected。
        ⭐ v2：一次只发一条 ⇒ 同节点挂多条时，玩家要再点一次「看看这里」。
           （⛔ 屏上不显示还剩几条——零分母）"""
        for _c in nohu_side_ctx_clues():
            if _c not in store.nohu_side_got:
                _lst = list(store.nohu_side_got)
                _lst.append(_c)
                store.nohu_side_got = _lst
                return NOHU_SIDE_CLUES[_c]["text"]
        return None

    def nohu_side_clue_taken_here():
        """当前 ctx 下、当前节点的 NC 是否已全部拿完（⇒ 屏上隐藏「看看这里」）。"""
        _cs = nohu_side_ctx_clues()
        if not _cs:
            return True
        return all(_c in store.nohu_side_got for _c in _cs)
