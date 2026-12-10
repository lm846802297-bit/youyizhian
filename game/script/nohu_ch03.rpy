# ============================================================================
# script/nohu_ch03.rpy —— 《鸦》DLC（野户村篇）· 正文 第三章（村侧）
# ----------------------------------------------------------------------------
# 底本：脚本/原作/鸦_麻耶雄嵩.md（⛔ 外部只读）
#   第三章 ＝ L989–L1176（4,337 中文字／68 拍）
#     A 早晨与家门（L991–L1007）／B 外面的世界（L1009–L1041）
#     C 野长濑废屋（L1043–L1111）／D 朝萩（L1113–L1135）
#     E 樱花（L1137–L1175）
# 施工图：docs/02_系统设计/鸦DLC_全篇施工图_20261014.md §三（批 1）／§四（文本转换六规则）
#   逐拍明细：docs/02_系统设计/鸦DLC_全篇施工图_分章草稿/ch00-03.md:176-256
#
# 🔴 本章与第一、二章的文体差别（照原作，⛔ 不是改编）：
#   原作第一／二章＝第一人称「我」；村侧各章＝**第三人称**。
#   ⇒ 本章旁白一律第三人称裸引号，⛔ 不用 `"（…）"` 内省腔（那是香月的腔）。
#   ⇒ 橘花的判断一律**归到橘花身上**（「橘花认定…」），⛔ 不由叙述者下结论
#      （丙型永不裁定／C17 系统不得代劳推理；野长濑之死的实情另有所在）。
#
# 🔴 落点：本章＝**零时段开销的章段**（施工图 §4.2 章段调度；同第二章口径）
#   由探索循环按「日到」触发进入（表＝`data/nohu_chapters.rpy`：`ch03` day=1），
#   章末 `nohu_chapter_close("ch03")` 交回 `nohu_loop`；第四章要等玩家走过
#   一个时段之后才触发。⇒ 本文件 ⛔ 不调用 nohu_advance_time／
#   nohu_move_to／nohu_look（那三个都会推进时段）。
#
# ⭐ 本章的玩家操作节拍（施工图 §4.4：每章至少 1 个）：
#   废屋勘察＝`menu` 循环（玩家点看哪一处；看几处、几时走由玩家定）。
#   [改编 2026-10-14] 为什么用 menu 而不借探索面的热点屏：热点屏走 `nohu_look`
#   会推时段（同上段所述 ⇒ 断链）；且废屋在探索面属于第三幕的 `ruin`，
#   那些热点是香月后来才拿到的线索，⛔ 不能提前借给村侧章。
#   ⇒ 村侧独立子地图／独立 NC 线索（排期表 §六「丙」的完全体）另案，不阻塞本章。
#
# 文本纪律：⛔ 出戏词／⛔ 计数／⛔ 情绪结论（给现象，不给结论）／⛔ 代玩家推理；
#   说话人必须在场（判据 35ey）。凡与原作措辞不同处标 `# [改编 2026-10-14]`。
#
# 图位（本批实际使用）：
#   bg   bg_nohu_village／bg_nohu_villagers_paddy／bg_nohu_villagers_lane
#        ／bg_nohu_river／bg_nohu_ruin／bg_nohu_ruin_kitchen／bg_nohu_ruin_lab
#        ／bg_nohu_sakura_riverbank／bg_nohu_village_in
#   cg   cg_nohu_ruin_kitchen_cg（L1067 器具）／cg_nohu_uncle_death_indoor（L1085 现场回顾）
#        ⚠️ 2026-10-29 换图：原用 cg_nohu_yuki_body_at_pond，但它画的是「水边泥岸俯卧的躯体」
#        （＝远臣倒在鹭之池畔），与本处「倒在自己家中」「腹部被刺」不符
#        ⇒ 已归位到 ch08/ending_main 的鹭之池两处（见 images_cg.rpy 同批注释）
#   立绘 spr_nohu_naganase_01（野长濑 · 回忆）／spr_nohu_naganase_01_bust（炼金那一段）
#   ✅ 缺图已补齐（2026-10-22 批 CH）：橘花／朝萩／阿啄均有立绘 `spr_nohu_{kikka,asahagi,akuta}_01`；樱花＝珂允（见 nohu_ch03:604 注释「同一时刻的兄长侧」）按「珂允不具象」口径 ⛔ 不出立绘 ⇒ 仅樱花侧仍走旁白＋台词；原「施工图 §七」缺图记载作废。
#      「炼金图解」「指尖血迹／无血刀柄」两处亦无图 ⇒ 同样以旁白承担。
#   ⚠️ [改编 2026-10-14] 原作 L1085「屋外雪地上没有任何足迹」原拟配 cg_nohu_footprints，
#      但该图是土路上一个带脚印的坑（批 1 登记，原作 L623）⇒ 图文相冲，
#      本批改为只上死亡现场图，由一句旁白承担「没有足迹」。
#      （2026-10-29：该图已由 cg_nohu_yuki_body_at_pond 换为 cg_nohu_uncle_death_indoor）
# ============================================================================

# ---- 勘察进度（本章局部状态；⛔ 不进探索面的任何记账键）----
default nohu_ch03_looked = []


# ===========================================================================
# 第三章（原作 L989–L1176）
# ===========================================================================
label nohu_ch03_walk:

    # =======================================================================
    # A 早晨与家门（原作 L991–L1007）
    # -----------------------------------------------------------------------
    # §4.3 规则③：只写现象与动作，⛔ 不给情绪结论；
    #   规则⑥：长段回忆拆碎，段间用现实现象打断。
    # =======================================================================
    scene bg_nohu_village with fade
    $ play_bg("nohu_ch03_village")
    pause 1.5

    "橘花像平常一样迎接早晨的到来。"
    pause 1.2

    "他换了衣服，洗了脸。"
    pause 1.0

    "早饭是炒蛋，还有加了芋头的味噌汤。"
    pause 1.5

    scene bg_nohu_villagers_paddy with dissolve
    pause 1.2

    "土间那头，母亲正和隔壁的和原阿姨低声说着话。"
    pause 1.2

    "两个人的声音压得很低。橘花只听清了半句——昨天，乌鸦又出现了，被啄坏的田多半在唯部谷。"
    pause 1.8

    "他竖起耳朵。"
    pause 1.0

    "母亲回头瞪了他一眼。那意思是：这种话不是给小孩子听的。"
    pause 1.5

    "平常她总念他：都十一岁了，该帮哥哥的忙才行。到了这种时候，又当他是小孩子。"
    pause 1.5

    "真是任性。"
    pause 1.5

    "橘花吐了吐舌头，走出家门。"
    pause 1.2

    "哥哥几乎在天亮的同时就下了田。他今年十三岁，已经顶替过世的父亲，撑着这一家人。"
    pause 1.5

    "到了晚上，哥哥常抱怨：今年乌鸦闹得凶，收成不好。"
    pause 1.5

    show expression spr_fit_alpha("spr_nohu_haha_01") as spr_haha at sprite_left with dissolve  # [图位 2026-10-22 接线·母亲]
    nohu_haha "你要去哪里啊？"
    pause 1.0

    "母亲的声音从背后追上来。"
    pause 0.8

    show expression spr_fit_alpha("spr_nohu_kikka_01") as spr_kikka at sprite_right with dissolve  # [图位 2026-10-22 接线·橘花]
    nohu_kikka "去散步。"

    "橘花没有回头，只答了这三个字。"
    pause 1.2

    "照理说，他应该去帮哥哥的忙。可他讨厌种田。也许正如母亲所说，自己是个懒惰虫。"
    pause 1.5

    # =======================================================================
    # B 外面的世界（原作 L1009–L1041）
    # =======================================================================
    scene bg_nohu_villagers_lane with dissolve
    pause 1.2

    show expression spr_fit_alpha("spr_nohu_haha_01") as spr_haha at sprite_left with dissolve  # [图位 2026-10-22 接线·母亲]
    nohu_haha "我们家没有父亲，你们兄弟两人应该互相帮忙才行。"

    "母亲常常这样教训他。"
    pause 1.2

    "橘花不喜欢这个说法——互相帮忙，到头来都留在原地。"
    pause 1.5

    "他想去外面的世界。他想知道山的后方是什么，外面又是什么样子。"
    pause 1.5

    "他是在八岁的时候才知道，山的后方还有别的世界。在那以前，他一直以为山后头什么都没有。"
    pause 1.2

    "顶多，是另一座山。山后面又是山。山、山、山。山围起来的世界里，只有这一处大镜守着的村子。他原本一直这样相信。"
    pause 1.8

    "是阿啄否定了他的想法。"
    pause 1.2

    show expression spr_fit_alpha("spr_nohu_akuta_01") as spr_akuta at sprite_center with dissolve  # [图位 2026-10-22 接线·阿啄]
    nohu_akuta "你连这种事情都不知道？山的后方住的是外人。他们和我们一样是人类。"

    "阿啄是用嘲弄的口气说的。他又得意地补了一句：乙骨先生也是从山后方来的外人。"
    pause 1.2

    "那是阿啄听大他十岁的大哥讲的。"
    pause 1.5

    "不过阿啄对外面的世界，好像也没什么兴趣。"
    pause 1.2

    show expression spr_fit_alpha("spr_nohu_kikka_01") as spr_kikka at sprite_right with dissolve  # [图位 2026-10-22 接线·橘花]
    nohu_kikka "外面的世界是什么样子？"

    "橘花问他。他只答了一句：大概跟这里一样吧。"
    pause 1.5

    "不只是阿啄。身边的大人小孩，对外面的世界都没什么兴趣。"
    pause 1.5

    "他也问过母亲，换来一顿严厉的斥责。"
    pause 1.2

    nohu_haha "你不可以去想这种事情。大镜会生气的！"

    "打那以后，母亲像是担心他会一个人跑上山，时常告诫他：绝对不可以跑到山里。"
    pause 1.2

    "这一点他当然明白。除了山人，大镜不许任何人进山。"
    pause 1.5

    "不只是母亲。哥哥也一样。"
    pause 1.0

    nohu_sakura "去想这种事情绝对不会有什么好结果。大镜不是也说过了吗？你绝对不可以对其他人提起这件事。"

    "从此，他没法再和任何人谈这件事——除了叔叔。"
    pause 1.8

    "橘花想看看外面的世界。只有野长濑叔叔肯听他那个被禁止的梦。"
    pause 1.2

    scene bg_nohu_ruin_lab with dissolve
    show expression spr_fit_alpha("spr_nohu_naganase_01") as spr_naganase at sprite_center with dissolve
    pause 1.5

    nohu_naganase "梦想一定要好好珍惜才行。"

    "叔叔总是用粗糙的手拍拍他的肩膀，笑着这样说。"
    pause 1.2

    "然后，叔叔也会讲自己的梦。"
    pause 1.5

    # =======================================================================
    # C 野长濑废屋（原作 L1043–L1111）
    # =======================================================================
    scene bg_nohu_river with dissolve
    $ play_bg("nohu_ch03_river")
    pause 1.5

    "橘花往叔叔家走。从自家沿河往南，过了河堤，就能看见那栋房子孤零零地立在田地当中。"
    pause 1.5

    "房子很小，像一间小仓库，只有厨房和两间房，简陋得很。"
    pause 1.2

    "叔叔一直是一个人住在这里。这间破旧的房子里，塞满了叔叔的梦。"
    pause 1.5

    "叔叔很少和村里的人往来。大家都当他是怪人，他对大镜的信仰似乎也不怎么虔诚。"
    pause 1.2

    "他有时会不见踪影。没有人知道他去哪里，也没有人知道他靠什么维生。"
    pause 1.2

    "好事的人编出谣言，说他一定违反禁令进了山；也有人说他趁山人不注意，偷猎山猪、盗采果实。"
    pause 1.8

    "橘花不理会这些说法。"
    pause 1.0

    "就算他们说的都是真的，叔叔仍旧是唯一肯听他讲那个梦的人，也是唯一懂他的人。"
    pause 1.8

    scene bg_nohu_ruin with dissolve
    pause 1.5

    "他从河堤上滑下去，走到房子前面，拉开门往里看。"
    pause 1.2

    "也许是拉得太用力，屋里腾起一片灰。"
    pause 1.2

    "咳！"
    pause 1.5

    scene bg_nohu_ruin_kitchen with dissolve
    pause 1.5

    "里面没有人。这里早就成了一间废屋。"
    pause 1.2

    "他当然知道这一点。可他还是盼着叔叔哪天忽然回到家里。虽然那是不可能的事……"
    pause 2.0

    "野长濑叔叔在半年前过世了。"
    pause 1.8

    "屋子没人看管，任它荒着。老旧的实验器具七零八落地摆在柜子上。"
    pause 1.8

    # -----------------------------------------------------------------------
    # C3 ⭐ 本章的玩家操作节拍：废屋勘察（看哪一处、看几处、几时走，都由玩家定）
    #   [改编 2026-10-14] 原作此处是「他四处看了看」的叙述（§4.3 规则⑤）⇒ 交还玩家。
    #   ⛔ 不进任何计数（零分母）；⛔ 不代玩家推理（只出现象）。
    # -----------------------------------------------------------------------
label nohu_ch03_ruin_menu:

    menu:
        "凑到柜子前看看。" if "cabinet" not in nohu_ch03_looked:
            $ nohu_ch03_looked.append("cabinet")
            scene bg_nohu_ruin_lab with dissolve
            pause 1.2
            "柜上的器具立着的立着，倒着的倒着，全都覆了一层灰。"
            pause 1.2
            "哪一件在哪个位置，他都记得。"
            pause 1.5
            jump nohu_ch03_ruin_menu

        "看看地板上的东西。" if "floor" not in nohu_ch03_looked:
            $ nohu_ch03_looked.append("floor")
            scene bg_nohu_ruin_kitchen with dissolve
            pause 1.2
            "地板上滚着陶碗和捣棒，旁边是几只瓶子，还有一堆叫不出名字的药。"
            pause 1.2
            "木制的器具是拿去蒸发溶剂的。"
            pause 1.5
            jump nohu_ch03_ruin_menu

        "看看厨房旁的小炉灶。" if "stove" not in nohu_ch03_looked:
            $ nohu_ch03_looked.append("stove")
            pause 1.2
            "厨房旁边有个小炉灶，炉口一圈是烧过的痕迹。"
            pause 1.2
            "灶膛里冷着，灰也积了半指厚。"
            pause 1.5
            jump nohu_ch03_ruin_menu

        "看看墙脚和窗台。" if "wall" not in nohu_ch03_looked:
            $ nohu_ch03_looked.append("wall")
            pause 1.2
            "墙脚是一层细灰。窗框上也是。"
            pause 1.2
            "河岸方向吹进来的风里带着沙。"
            pause 1.5
            jump nohu_ch03_ruin_menu

        "把门带上，走出去。":
            pass

    # -----------------------------------------------------------------------
    # C4 叔叔的梦与死（原作 L1055–L1097）
    # -----------------------------------------------------------------------
    scene bg_nohu_ruin_lab with dissolve
    show expression spr_fit_alpha("spr_nohu_naganase_01_bust") as spr_naganase at sprite_center with dissolve
    pause 1.5

    nohu_naganase "我在制作金子。叔叔是一个炼金术师喔。"
    pause 1.2

    "叔叔瘦削的脸颊上堆起酒涡，满面笑容地这样告诉橘花。"
    pause 1.2

    "橘花很喜欢叔叔这样的笑容。"
    pause 1.2

    show expression spr_fit_alpha("spr_nohu_kikka_01") as spr_kikka at sprite_left with dissolve  # [图位 2026-10-22 接线·橘花]
    nohu_kikka "金子……有办法做出来吗？"

    nohu_naganase "当然。"

    nohu_naganase "一定做得出来——虽然现在还没有成功。我还在寻找最完善的方法。"

    "叔叔拍着胸口回答。"
    pause 1.5

    "叔叔的梦是造出金子。他从橘花出生以前就一直追着这个梦。"
    pause 1.2

    nohu_naganase "有一种石头叫丹砂。把丹砂和很多种药物混合在一起烧烤，就会变成金子。"

    nohu_naganase "燃烧丹砂会产生汞，如果继续燃烧汞，又会变回丹砂。"

    nohu_naganase "草木只要烧成灰，就没有办法恢复原状。但是丹砂即使产生变化，还是能够变回原型。"

    nohu_naganase "它可以持续永恒、反复变回原来的样子，是一种不灭之药。"
    $ unlock_diagram("nohu_cinnabar_cycle")  # [2026-10-24 丹砂图解·W-D08 实装]

    pause 1.5

    scene cg_nohu_ruin_kitchen_cg with dissolve
    $ unlock_cg("cg_nohu_ruin_kitchen_cg")  # [2026-10-23 补解锁] 首屏点补 unlock（此前有上屏零解锁）
    pause 1.5

    "滚落在地板上的陶碗和捣棒、汞和丹砂、名字千奇百怪的药品、用来蒸发溶剂的木制器具、厨房旁边的小炉灶——"
    pause 1.2

    "在别人眼里只是废物的这些道具，总有一天会实现叔叔的梦。"
    pause 1.5

    "在大镜的宫殿里，一万年才能采集一次金子。"
    pause 1.2

    "但是在不久的将来，金子会在这间小屋里源源不绝地生产出来。"
    pause 1.8

    scene bg_nohu_ruin_lab with dissolve
    $ play_bg("nohu_ch03_ruin_lab")
    show expression spr_fit_alpha("spr_nohu_naganase_01") as spr_naganase at sprite_center with dissolve
    pause 1.2

    nohu_naganase "金子不会受到任何东西的影响。它比其他任何物质都要优秀。金子散发永恒的光芒，不会受到玷污。你猜，如果把金子纳入体内会怎么样？"

    "叔叔这样问。他那双凹陷的眼睛直直盯着橘花。"
    pause 1.2

    "橘花摇摇头，说不知道。"
    pause 1.2

    nohu_naganase "身体受到金子的影响，就会变得强壮。金子遍布全身之后，金子的永恒性将转化为肉体的永恒性，使人长生不老。"

    "叔叔一脸郑重地回答。"
    pause 1.5

    "橘花的确也听说过，金子是神圣而纯洁的。有了金子，大镜的力量就会增加数万倍，让众人过着幸福的日子。"
    pause 1.2

    "如果吞下具有如此力量的金子，一定就像叔叔说的，可以长生不死吧。"
    pause 1.8

    show expression spr_fit_alpha("spr_nohu_kikka_01") as spr_kikka at sprite_left with dissolve  # [图位 2026-10-22 接线·橘花]
    nohu_kikka "可是，为什么要特地去制作金子呢？大镜的金子不能用吗？"

    nohu_naganase "嗯，没错。天然采集的金子效力太弱了。人造的金子是以丹砂和各种药物以完美比例混合而成的，效果不是自然界的金子可以比拟。"

    nohu_naganase "你看村子里仍旧存在着各种纠纷，就是最好的证明。而且现在大镜宫殿里的金子只有一点点，要采集到可以让所有人得到幸福的金子，还得等上八千八百三十三年。"

    nohu_naganase "那太久了。叔叔现在就想要让大家幸福。"

    pause 1.5

    hide spr_naganase with dissolve
    pause 1.2

    "但是叔叔还没有达成心愿就死了。"
    pause 2.0

    # [改编 2026-10-14] 原作此处叙述「他是被人杀死的。」——本章一律归为橘花的判断，
    #   ⛔ 不由叙述者裁定（丙型永不裁定；死因的实情在别处）。
    "橘花认定，叔叔是被人杀死的。"
    pause 1.8

    # ⭐ 2026-10-29 换图：原用 cg_nohu_yuki_body_at_pond（水边泥岸俯卧），与本处
    #   「倒在自己家中」「腹部被刺」不符 ⇒ 改用室内专用图（同批新出）。
    scene cg_nohu_uncle_death_indoor with dissolve
    $ unlock_cg("cg_nohu_uncle_death_indoor")
    pause 2.0

    "叔叔是在一个下雪的早上，被发现倒在自己家中的。"
    pause 1.2

    "腹部被刺了一刀，全身冰冷。"
    pause 1.5

    "屋子的四周，没有留下任何足迹。"
    pause 2.0

    scene bg_nohu_ruin_kitchen with dissolve
    $ play_bg("nohu_ch03_ruin_kitchen")
    pause 1.5

    "他是自杀的……大人们这么说。"
    pause 1.2

    "大镜禁止人们擅自结束自己的性命。叔叔不信大镜，心里才会滋长恶念，终至于走了这条路。母亲和哥哥这样对橘花解释。"
    pause 1.8

    "有些大人甚至得意地宣称：那家伙一定是受到了大镜的天谴。"
    pause 1.2

    "他们说，叔叔违背了自然常理，想在那间小小的房子里造出神圣的金子，等于违逆代表天神的大镜；他还对大镜的金子表示过轻蔑。"
    pause 1.5

    "为此，庚大人曾一再拜访叔叔家，试图说服他。其他的大人也常跑去他家提出抗议。"
    pause 1.8

    "如果说叔叔因此受到天罚，那也可以理解。"
    pause 1.2

    "但橘花心里清楚：这些都是谎言。"
    pause 1.5

    "即使没有留下足迹，也绝对不是自杀。"
    pause 1.2

    "阿啄曾经自作聪明地说，叔叔也许是迟迟造不出金子，失意之下才寻死。"
    pause 1.2

    "橘花不信。叔叔一直和他一起追着那个梦，不可能独自选择死亡。"
    pause 1.8

    "大人们或许因为相信天罚，都把这桩死当成自杀，完全没有打算找寻凶手。"
    pause 1.2

    "相反地，身为叛逆分子的叔叔死了，似乎反而让他们松了一口气。"
    pause 1.8

    "这一点让橘花相当反感。"
    pause 1.5

    # -----------------------------------------------------------------------
    # C5 三处疑点（原作 L1099–L1107）
    # -----------------------------------------------------------------------
    "也因此，事发之后，他数度造访这间屋子。"
    pause 1.2

    "他以为这里会留下凶手的线索——叔叔是在这间屋子里被杀的。大人们没有认真查，也许会漏掉某些重要的线索。"
    pause 1.2

    "而且，也许……野长濑叔叔其实没有被杀，说不定会突然回到家里。"
    pause 2.0

    "事发不久后，橘花来到这里，发现有几样实验器具不见了。"
    pause 1.5

    "村里人都把叔叔造金子的道具当不祥之物，不可能会有人拿走。"
    pause 1.2

    "一定是杀死叔叔的家伙在争斗中打破了器具，为了怕被人发现，才带回去的。"
    pause 1.8

    "此外，他还听阿啄说：野长濑叔叔右手指甲的缝隙之间，残留着些微的血迹。"
    pause 1.5

    "叔叔的手掌上没有任何污渍，却只有指尖留下血迹。"
    pause 1.2

    "橘花听了便猜想：一定是犯人在杀死叔叔之后，洗过了他的手。"
    pause 1.2

    "刺在叔叔肚子上的刀柄没有血迹。如果他手上沾满鲜血，看起来就不像自杀了。所以犯人才要把他的手洗净。"
    # [2026-10-23 P1 补接线] CG-51 指尖血迹与无血刀柄
    scene cg_nohu_knife_no_blood with dissolve
    $ unlock_cg("cg_nohu_knife_no_blood")
    pause 2.0

    "橘花相信自己的想法没有错。他跟哥哥讨论过这件事。"
    pause 1.2

    "哥哥露出不屑的表情。"
    pause 1.0

    nohu_sakura "你想太多了。你一开始就认定野长濑是被杀死的，所以即使是微不足道的琐事都会觉得具有特别的意义。没有人杀死野长濑。他是自杀死的。"

    "哥哥和其他大人一样，想用自杀来解释叔叔的死。"
    pause 1.8

    "橘花无法对大人抱持任何期待。他决定靠自己的力量，去找更确实的证据——必须找到没有人能够反驳的那一种。"
    pause 1.5

    "但是不论他来这里寻找多少回，都没有任何结果。心里越来越懊悔。"
    pause 1.8

    "今天也像往常一样。橘花只好无可奈何地把实验器具上的灰尘仔细擦干净。"
    pause 1.2

    "他每次来这里就会清理这些器具，但不久之后又会蒙上一层细细的尘埃。也许是风从河岸把沙土带来的吧。"
    pause 1.5

    "他也知道叔叔不会再回来了。没有人会再次使用这些道具。"
    pause 1.2

    "可这些是叔叔追寻梦想的道具。它们染上尘埃，他会觉得连自己的梦想都失去光泽。"
    pause 2.0

    # -----------------------------------------------------------------------
    # C6 ⭐ 村侧子地图（排期表 §六「丙」完全体）：橘花在村中自己走动、拿 NC 线索
    #   🔴 零时段：call 进 script/nohu_side.rpy 的 nohu_side_run，返回后不推时段。
    #   节点只用探索面已有的 village_in／river／ruin（⛔ 不新增节点）。
    # -----------------------------------------------------------------------
    call nohu_side_run
    pause 1.0

    # =======================================================================
    # D 朝萩（原作 L1113–L1135）
    # =======================================================================
    scene bg_nohu_ruin with dissolve
    $ play_bg("nohu_ch03_ruin")
    pause 1.5

    show expression spr_fit_alpha("spr_nohu_asahagi_01_sm") as spr_ohagi at sprite_center with dissolve  # [图位 2026-10-22 接线·朝萩]  # [2026-10-23 热换·克制淡笑]
    nohu_ohagi "嗨，橘花。"

    "他刚走出门就被人叫住。往河堤上望去，朝萩单手拿着钓竿站在那里。"
    pause 1.5

    nohu_ohagi "你又来这里呀？"

    "橘花点点头。朝萩知道橘花常到这里来。他是橘花的挚友。"
    pause 1.2

    "但橘花无法和他谈论梦想。"
    pause 1.2

    nohu_ohagi "好吧，随你便。"

    "朝萩以一副大人的口吻说完，走向橘花。"
    pause 1.5

    scene bg_nohu_sakura_riverbank with dissolve
    $ play_bg("nohu_ch03_sakura_riverbank")
    pause 1.5

    "朝萩住的地方与橘花家隔了两座田地。"
    pause 1.2

    "两人虽然同年，朝萩却显得稍微成熟一些。不单只是和橘花相比，即使在其他同年纪的小孩之间也是如此。"
    pause 1.2

    "而且他也相当聪明。他非常用功，希望将来能够被选为禁卫。"
    pause 1.5

    "他的家人还不知道这件事，但成为禁卫是朝萩的梦想。"
    pause 1.8

    "橘花知道，朝萩和其他人一样不怎么喜欢叔叔——以立志当禁卫的人而言，这也是很正常的。"
    pause 1.2

    "不过他总是耐心地倾听橘花的疑惑。"
    pause 1.2

    "失踪的器具和指尖的血迹，橘花曾经和他讨论过，也请他一起到家中搜索。橘花相信聪明的朝萩一定能够找到线索。"
    pause 1.2

    "但即使是朝萩，也没有得到任何结果。"
    pause 1.8

    show expression spr_fit_alpha("spr_nohu_asahagi_01") as spr_ohagi at sprite_left with dissolve  # [图位 2026-10-22 接线·朝萩]
    nohu_ohagi "你今天不用帮哥哥的忙吗？"

    "橘花点了点头，但他找不到任何借口。其实他应该要去帮忙才行。"
    pause 1.2

    "朝萩当然也知道这一点。"
    pause 1.0

    nohu_ohagi "那我们去钓鱼吧。我和辰人他们约好要在中州碰头。"

    show expression spr_fit_alpha("spr_nohu_kikka_01") as spr_kikka at sprite_right with dissolve  # [图位 2026-10-22 接线·橘花]
    nohu_kikka "好。"

    "橘花点点头，快步跑向朝萩。"
    pause 1.2

    "他不擅长应付动不动就喜欢挥舞拳头的辰人，但只要有朝萩在就不用怕了。"
    pause 2.5

    # =======================================================================
    # E 樱花（原作 L1137–L1175）
    # -----------------------------------------------------------------------
    # 视角切换：同一时刻的兄长长侧。原作此处换段不换文体，游戏亦不加任何标注。
    # =======================================================================
    scene bg_nohu_villagers_paddy with fade
    $ play_bg("nohu_ch03_villagers_paddy")
    pause 1.8

    "樱花过了中午才回到家里，知道只有母亲在家，不禁感到有些不满。"
    pause 1.5

    "弟弟今天大概又跑去玩了。"
    pause 1.0

    "母亲说他曾经回家一趟来拿钓竿，大概是和朋友到河边去钓鱼了。"
    pause 1.2

    "真是任性。弟弟总是这么悠闲。"
    pause 1.2

    "反观自己，一大早就为了家计到田里做活。"
    pause 1.8

    "母亲只是抱怨了一句「那孩子也真是的」，完全没有认真责备弟弟的意思。"
    pause 1.5

    "父亲去世后已经过了五年。"
    pause 1.0

    "母亲为了支撑这个家必须出外工作。她的工作是染布。每天傍晚，她回到家中时双手都变得相当粗糙。"
    pause 1.5

    "樱花希望至少在她不用上工的时候，能让她在家里好好休息。"
    pause 1.2

    "也因此，他才会承担起种田的工作。他不能任凭父亲留下来的田地荒废。"
    pause 1.2

    "在这样的情况下，一家人本应团结合力。但是……"
    pause 2.0

    "弟弟才十一岁。这个年纪的孩子贪玩，他可以了解。"
    pause 1.2

    "别家的小孩也都在外头玩耍。但是家里没有父亲，和别的家庭不同。"
    pause 1.5

    "弟弟看到母亲的双手，难道都不会有任何感触吗？"
    pause 2.0

    "吃完午饭，樱花又回到田里。他必须完成除草的工作才行。现在正是最重要的时期。"
    pause 1.8

    show expression spr_fit_alpha("spr_nohu_haha_01") as spr_haha at sprite_center with dissolve  # [图位 2026-10-22 接线·母亲]
    nohu_haha "你再休息一会儿吧。"

    "母亲体贴地看着樱花说。"
    pause 1.0

    nohu_sakura "不用了。不早点做完，天就要黑了。"

    nohu_haha "说的也是，真是辛苦你了。"

    "樱花并不是要怀疑母亲，但他仍不免自问：她真的感谢我吗？那么何不将感谢的心意转移到别的方向，督促弟弟到田里帮忙呢？"
    pause 1.8

    "他的心情有些沉重。"
    pause 2.0

    "樱花曾经数次严厉地督促弟弟。他并没有动手打他，只是想要硬拉他到田里帮忙。"
    pause 1.2

    "这时弟弟总是以母亲当挡箭牌。他会发出凄惨的叫声，仿佛受到了虐待一般，躲到母亲身后，以冷淡的眼神看着自己。"
    pause 1.8

    "宠爱弟弟的母亲总是替他辩护，说："
    pause 0.8

    nohu_haha "他还是个孩子。"

    "结果樱花每次都得独自扮黑脸。"
    pause 1.2

    "我也还是个孩子，不想工作，也想要玩……他每次都会有一股冲动想这样大叫。"
    pause 1.2

    "但是这种话如果说出来，母亲大概就会自己拿起锄头到田里工作吧。所以他绝对不能说出自己的心声。"
    pause 1.8

    "邻居都称赞他是认真勤劳的孩子。"
    pause 1.0

    "他们不负责任地对母亲夸奖，说有这么了不起的儿子，即使没有父亲也不用担心。"
    pause 1.5

    "也因此，樱花不论在任何人面前都得扮演认真勤劳的角色。"
    pause 1.2

    "只有他自己明白自己的虚伪。"
    pause 2.0

    scene bg_nohu_villagers_lane with dissolve
    $ play_bg("nohu_ch03_villagers_lane")
    pause 1.2

    nohu_sakura "我走了。"

    "樱花戴起粗织的草帽，拉低帽缘，走出了家门。"
    pause 2.5

    # =======================================================================
    # 章末 · 交回探索循环（施工图 §4.2 章段调度）
    # -----------------------------------------------------------------------
    # 🔴 `nohu_chapter_close("ch03")` ⇒ 交回 `nohu_loop`；第四章由玩家走一个
    #   时段之后按「日到」触发。⛔ 本文件仍不推时段（时钟只由玩家推进）。
    # =======================================================================
    scene bg_nohu_village_in with fade
    $ play_bg("nohu_ch03_village_in")
    pause 1.5

    "日头偏西，田里的活还没有完。"
    pause 1.2

    "废屋的门已经带上。柜上的灰，明天还会再落一层。"
    pause 1.5

    "村子上头的天，仍旧压着山。"
    pause 2.0

    $ nohu_chapter_close("ch03")
    jump nohu_loop


# ============================================================================
# 本批新增角色
# ----------------------------------------------------------------------------
# ⚠️ 说话人必须已定义（`tools/check_dialogue_speaker_defined.py`：未定义的 say
#   说话人会让游戏在该行直接崩，而 lint 不报）。
# ============================================================================
define nohu_kikka = Character("橘花", who_color="#C8B08C", namebox_style="namebox_sugihiko", what_slow_cps=20)
define nohu_sakura = Character("樱花", who_color="#9AA8B8", namebox_style="namebox_shiizuki", what_slow_cps=20)
define nohu_haha = Character("母亲", who_color="#B8A890", namebox_style="namebox_shiizuki", what_slow_cps=20)
define nohu_akuta = Character("阿啄", who_color="#A8A0A8", namebox_style="namebox_sugihiko", what_slow_cps=20)
define nohu_ohagi = Character("朝萩", who_color="#A8B8A0", namebox_style="namebox_sugihiko", what_slow_cps=20)
define nohu_naganase = Character("野长濑", who_color="#C0A48C", namebox_style="namebox_sugihiko", what_slow_cps=20)
