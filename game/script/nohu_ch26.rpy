# ============================================================================
# 《鸦》DLC · 第二十六章（批 7 末章 · 全篇终局）
# ----------------------------------------------------------------------------
# 底本：`脚本/原作/鸦_麻耶雄嵩.md:8728-9060`（原作第二十六章 · 8,533 中文字 · 20 拍）
# 草稿：`docs/02_系统设计/鸦DLC_全篇施工图_分章草稿/ch24-26.md:86-121`
# 施工图：`docs/02_系统设计/鸦DLC_全篇施工图_20261014.md:190`（章表行）
# 排期表：`docs/02_系统设计/鸦DLC_全篇施工图_排期表_20261014.md:81`
#     「四·终局｜24｜26｜终局（宫殿深处）｜章段＋终局演出｜批 7」
#
# 本章＝**主线单视角第一人称**（香月＝原作「珂允」，照乙案口径），全章无村侧段。
# 旁白走 `"（…）"` 内省腔；主角台词走 `"（「…」）"`；NPC 台词走 `nohu_xxx "…"`。
#
# 十条结构（照原作 L 号）：
#   A 宝座上的麦卡托（L8732–L8748）：鼓掌赞推理／「你就是大镜！」／持统院质问／自报姓名
#   B 无脸人偶（L8750–L8768）：「在这里。」／白衣红腰带四指人偶／持统院跪下
#   C 点火（L8770–L8788）：点燃帘幕／宫殿火海／筐雪与禁卫呆立／「最符合大镜的祭典」
#   D 河岸（L8790–L8800）：沿河下山／杂木林河岸／「替你的旅程划下旬点」
#   E 大镜已死（L8802–L8832）：半年前雪夜／野长濑＝大镜／庚的名字／神明的真实面貌
#   F 转变的契机（L8834–L8846）：断指／制造黄金／何时成为野长濑／双重生活
#   G 两个知情者（L8848–L8876）：庚被选为禁卫／保全系统／自杀／自制假象／雪停脚印／洗手
#   H 人偶替身与乌鸦（L8878–L8896）：乙骨作人偶／薪能祭典／远臣被约至宫殿前
#   I 殉教者与追问（L8898–L8958）：斑纹／殉教者／乙骨被灭口／藤之宫／雨／是谁杀死庚／微笑
#   J 独角戏与河（L8960–L9060）：自我满足的理论／另一个人格／十五年前／破伤风／托付／河床
#
# 玩家节拍（3 个，施工图 §4.4 要求 ≥1；⛔ 三条均不改客观事实、共汇同一后续、
#   ⛔ 无「动手」选项——本章是终局自陈，守宪法 C1「玩家不亲手杀人」）：
#   ① `menu nohu_ch26_fire`（C 段）：望着那面帘幕／看向筐雪他们／看向自己的右手
#   ② `menu nohu_ch26_smile`（I 段）：想问庚那时在想什么／想问他为什么知道／什么也问不出口
#   ③ `menu nohu_ch26_river`（J 段）：试着撑起身体／把脸埋进沙里／只听着水声
#
# 说话人（⛔ 零新增 define，全为既有）：
#   `nohu_makkato`（麦卡托，`nohu_ch04.rpy:56`）／`nohu_teitoin`（持统院，`nohu_ch07.rpy:61`）／
#   `kozuki`（香月直接台词，`data/characters.rpy:50`，ch25:332 已有先例）。
#   筐雪与禁卫本章只呆立看火、无台词；持统院此后再无台词 ⇒ 走旁白与既有 define。
#
# 图位（⛔ 零新增登记，全部既有 `YYZA/game/images.rpy`）：
#   `bg_nohu_palace_naiden`（帘幕与宝座）／`cg_nohu_faceless`（被弃置角落的无脸人偶；
#     ⚠️ 「右手只有四根指头」由**下一镜** cg_nohu_fourfinger_hand 单独承担，⛔ 不在本图）／
#   `cg_nohu_fourfinger_hand`（四指右手）／`cg_nohu_fire`（点燃的帘幕）／
#   `bg_nohu_palace_corridor`（神殿回廊）／`bg_nohu_palace`（宫殿前的火）／
#   `bg_nohu_palace_dusk`（雨中远望）／`bg_nohu_river`（河岸沙地·D 段雨前）／
#   `bg_nohu_river_rain`（雨中河边·J 段，2026-10-18 主人裁定接入）／
#   `cg_nohu_gate_crest`（中央菱形倒反的四格菱纹）／`cg_nohu_bloody_handprint`（地板的血手印）／
#   `cg_nohu_threecolor`（炼金的三色瓶与器具·回忆）／`cg_nohu_noh_stage`＋`cg_nohu_doll_daylight`（薪能祭典隔帘示人）／
#   `cg_nohu_mercator`（宝座上的麦卡托）／`cg_nohu_riverbed`（无水的河床）／`cg_nohu_jar_well`（井底）。
#   ⚠️ 草稿第八条建议画面四处「缺图」（宫殿火海远景 L8777／断指与炼金器具 L8831／
#     十五年前河边 L8983／终局苍白河底 L9049）⇒ 一律以既有 bg／CG ＋ 旁白承担（施工图 §七）。
#
# OCR 用字订正（写台词时照此，保 ≥12 字逐字窗，⛔ 不带 OCR 错字进正文）：
#   脑箭→脑海／臂臂啪啪→噼噼啪啪／直实→真实／打采→打消／考验栽→考验我／
#   交百→交替／昔金→黄金／「抱持。憧憬」→「抱持憧憬」／「而言.」→「而言，」／
#   一一→——／藉此→借此（同一用字，⛔ 不混用）。
#
# 章段表：`YYZA/game/data/nohu_chapters.rpy` 追加
#   `{"key": "ch26", "label": "nohu_ch26_walk", "day": 20, "time": None,
#    "performed": []}`
#   —— day 取 **20**＝与前一章（第二十五章）同档：ch25 已在第 20 日吞掉骨架事件
#     `palace_open`（宫殿山门），本章紧接其后的宫殿深处终局 ⇒ 同档即「紧接演出」，
#     故事自然日（第 24 日）会超出章段表的日上界（1–22），⛔ 不改门禁上界。
#   `performed` 留空：本章不吞任何骨架事件（终局演出由探索面宫殿热点承担结局屏）。
#   ⛔ 不钉 `time`：本章从宫殿五坪房间→神殿回廊→河岸沙地→雨中溪流，跨多时段。
#   ⛔ 本章零新增说话人 define；筐雪与禁卫无台词、持统院此后沉默 ⇒ 走旁白。
# ----------------------------------------------------------------------------
# 终局路由（施工图 §4.2 与探索面分工，⛔ 不得混）：
#   本章＝**章段**，把二十拍完整演出后以 `nohu_chapter_close("ch26")` ＋ `jump nohu_loop`
#   交回探索循环；⛔ 章段内不登记结局、⛔ 不调结局屏、⛔ 不 full_restart——
#   结局屏与「结局达成」由探索面 `nohu_ending_main.rpy` 的宫殿热点承担，
#   两处⛔ 不重复实现（否则玩家会在章段里被提前送走、绕过自己走到宫殿的那一步）。
# ============================================================================

default nohu_ch26_fire = None
default nohu_ch26_smile = None
default nohu_ch26_river = None

label nohu_ch26_walk:

# ---- A 宝座上的麦卡托（原作 L8732–L8748）----------------------------------
    scene bg_nohu_palace_naiden with fade
    $ play_bg("nohu_ch26_palace_naiden")
    pause 2.0
    "（帘幕后面没有别人。坐在四色宝座上的，是身穿晚礼服、头戴大礼帽的麦卡托。）"
    pause 3.0
    "（他盘腿坐在那里，面带微笑，替我鼓起掌来。）"
    pause 2.8
    "（干燥的拍手声在宫殿的天花板下空空洞洞地散开。）"
    pause 2.8
    nohu_makkato "你的推理相当不错。"
    pause 2.6
    kozuki "你就是大镜！"
    pause 2.6
    "（龙树一家因为出现鬼子而被排挤，甚至灭门。他不也是大镜的牺牲者吗。）"
    pause 3.0
    nohu_makkato "我一直在等你拉开帘幕。像这样端端正正坐在这里，还挺累人的。"
    pause 2.8
    nohu_teitoin "你是谁！"
    # [批 B · 2026-10-18 主人裁定] 持统院立绘（本章无服装描写 ⇒ 可露；ch07 有「白色公卿服饰」故不接）
    show expression spr_fit_alpha("spr_nohu_jitokuin_01") as spr_teitoin at sprite_center with dissolve
    pause 1.4
    "（持统院在我背后高声质问。那道声音像音域狭窄的扩音器，高音扭曲、颤抖。）"
    pause 2.8
    "（勉强维持到现在的自制力，终于垮了。）"
    pause 2.6
    nohu_makkato "我叫做麦卡托。"
    pause 2.6
    "（他把手放在帽缘上，像准备交换名片的董事长那样，缓缓站起。）"
    pause 2.8
    "（这个房间里，只有他一个人还保持着冷静。）"
    pause 3.0

# ---- B 无脸人偶（原作 L8750–L8768）----------------------------------------
    kozuki "你不是大镜吗？"
    pause 2.6
    "（我又问了一次。麦卡托摇头。）"
    pause 2.6
    nohu_makkato "很遗憾，我并不是大镜，也不想成为那种东西。"
    pause 3.0
    kozuki "那么真正的大镜……"
    pause 2.4
    "（我探头检视帘幕后方。这个过分清净的场所里，没有别人。）"
    pause 2.8
    nohu_makkato "在这里。"
    pause 2.4
    "（他轻松地用拐杖指向右角。）"
    pause 2.6
    scene cg_nohu_faceless with dissolve
    pause 2.4
    "（一件白衣、系着红腰带的人偶，犹如巨大的垃圾般被弃置在那里。）"
    pause 3.0
    "（它没有脸孔。）"
    pause 2.8
    scene cg_nohu_fourfinger_hand with dissolve
    pause 2.4
    "（右手只有四根指头。）"
    pause 3.0
    "（我以为自己已经掌握了所有事实，此刻却仿佛再度被黑暗吞没。）"
    pause 3.0
    nohu_makkato "没错吧？"
    pause 2.6
    "（他用毫不留情的眼神看向持统院。持统院的怒容消失了。）"
    pause 2.8
    scene bg_nohu_palace_naiden with fade
    pause 2.4
    "（脸色变得苍白，跪了下去，双手无力地伸向前方，像要止住散落的沙。）"
    pause 3.0

# ---- C 点火（原作 L8770–L8788）--------------------------------------------
    kozuki "……这到底是怎么回事？"
    pause 2.6
    "（我交替看着胜利者与失败者的脸孔。只有我不明白这场胜负的理由。）"
    pause 2.8
    "（相当焦躁。）"
    pause 2.4
    scene cg_nohu_fire with dissolve
    $ unlock_cg("cg_nohu_fire")  # [2026-10-23 补解锁] 首屏点补 unlock（此前有上屏零解锁）
    pause 2.4
    "（麦卡托掏出打火机，点燃了帘幕。）"
    pause 2.8
    "（干燥的帘幕立刻烧了起来，白烟扩大。木头发出噼噼啪啪的声音。）"
    pause 3.0
    "（持统院呆呆看着火把一切化为灰烬，空虚的双眼失去了光彩。）"
    pause 3.0

    # ---- 玩家节拍①（C 段）：三条都只是换个方向看，共汇同一后续 ---------------
    menu nohu_ch26_fire:
        "望着那面卷起来的帘幕。":
            $ nohu_ch26_fire = "curtain"
            pause 1.4
            "（神明最后的姿态，被火吃掉了。）"
        "看向呆立在那里的筐雪他们。":
            $ nohu_ch26_fire = "guard"
            pause 1.4
            "（没有一个人想到要动手灭火。）"
        "看向自己包着绷带的右手。":
            $ nohu_ch26_fire = "bandage"
            pause 1.4
            "（乌鸦啄过的地方还在发烫。）"

    nohu_makkato "我们没必要继续留在这里，到外面去吧。"
    pause 2.6
    "（他牵着我的手。白烟在后头追赶。）"
    pause 3.0

# ---- C' 神殿回廊与火海（原作 L8780–L8788）----------------------------------
    scene bg_nohu_palace_corridor with fade
    $ play_bg("nohu_ch26_palace_corridor")
    pause 2.4
    "（沿着回廊走到神殿境内。我回过头。）"
    pause 2.6
    scene bg_nohu_palace with dissolve
    $ play_bg("nohu_ch26_palace")
    pause 2.4
    # [2026-10-23 批CG39 接线] CG-57
    scene cg_nohu_palace_fire with dissolve
    $ play_bg("nohu_ch26_palace_fire")
    $ unlock_cg("cg_nohu_palace_fire")
    "（宫殿冒着白烟熊熊燃烧。才刚下过雨，火势却旺盛得彷彿连续好几天都是晴天。）"
    pause 3.0
    "（大火像是要燃烧整座宫殿——不，整座山。）"
    pause 3.0
    "（神社境内，筐雪在内的一群禁卫呆呆站在宫殿前方，无计可施，只能抬头仰望。）"
    pause 3.0
    "（平时受神力保护的他们，此刻认清了无力。）"
    pause 2.8
    "（……大镜已经死了。）"
    pause 3.0
    nohu_makkato "这才是最符合大镜的祭典。"
    pause 2.8
    "（麦卡托心满意足，仿佛终于消除了心中的宿怨，骄傲地挺直背脊。）"
    pause 2.8
    "（我的仇恨消解了一些。可是我已经不在乎宫殿烧成灰烬。）"
    pause 2.8
    "（我在乎的是麦卡托，还有大镜。）"
    pause 2.6
    "（「你为什么会在那里？」——话一出口，我发现自己的声音不自然地拉高。）"
    pause 2.8
    "（身体又热了起来，脑部彷彿张了一层膜般模糊，人很疲倦。）"
    pause 3.0

# ---- D 河岸（原作 L8790–L8800）--------------------------------------------
    nohu_makkato "我们先离开吧，我待会再跟你解释。"
    pause 2.6
    "（在他的催促下，我下了山。为避开众人的耳目，我们沿着河边走。）"
    pause 2.8
    scene bg_nohu_river with fade
    $ play_bg("nohu_ch26_river")
    pause 2.4
    "（来到杂木林包围的河岸。村民似乎终于发现火灾，远处可以听到众人的叫唤。）"
    pause 2.8
    "（河岸仍很安静，只有潺潺的水声支配着这里。那道寂静像一堵墙。）"
    pause 2.8
    "（麦卡托像观光客一样沉默地凝视着镜川，稍稍整理衣领。）"
    pause 2.6
    nohu_makkato "我是为了要让你明白一切，替你的旅程划下旬点。"
    pause 3.0
    kozuki "这么说，你知道事情的来龙去脉啰？"
    pause 2.6
    nohu_makkato "这种事只要动动脑海就可以知道了。即使是你也一样。"
    pause 2.6
    "（他以高傲的态度呵呵笑了出来。）"
    pause 2.8
    "（我当然也动过脑筋，而且自认找到了答案——直到他出现之前。）"
    pause 3.0

    # ---- 🆕 2026-11-13 玩家节拍：河岸·真相决策缝 ----
    #   前两档照旧共汇 E 段追问；第三档＝唯一截断式出口⇒独立结局 nohu_ch26_leave_truth。
    menu nohu_ch26_ask:
        "（问他大镜到底怎么了。）":
            $ nohu_ch26_ask = "ask"
            pause 1.2
        "（先不问，看他会怎么做。）":
            $ nohu_ch26_ask = "wait"
            pause 1.2
            "（我没有开口。麦卡托的视线在我脸上停了一会儿。）"
            pause 2.2
            "（他等着。我看得出来他在等。）"
            pause 2.2
        "（不问了。转身走。）":
            pause 0.8
            "（我没有开口。麦卡托也没有再说什么。）"
            pause 1.8
            jump nohu_ch26_leave_truth
    kozuki "请你告诉我，大镜到底怎么了？"
    pause 2.6
    nohu_makkato "大镜吗？"
    pause 2.4
    "（他的表情带着轻蔑。或许那是针对大镜的。）"
    pause 2.6
    nohu_makkato "大镜已经死了。"
    pause 2.8
    kozuki "死了？"
    pause 2.4
    "（若是三十分钟前听到，我大概会意外。我一直以为大镜才是真凶。）"
    pause 2.8
    "（看到那个人偶之后，我察觉了其中的含意。）"
    pause 2.8
    nohu_makkato "大镜是在半年前一个下雪的夜晚死的。你看到那个人偶，应该也已经发觉到真相了吧？"
    pause 3.0
    kozuki "难道……野长濑就是大镜？"
    pause 2.8
    nohu_makkato "大镜赐给你弟弟的名字——庚——是天干当中的「金之兄」。你认为这会是偶然吗？"
    pause 3.0
    kozuki "可是野长濑不是反叛大镜吗？而且这一来，到底是谁杀死了野长濑——也就是大镜呢？"
    pause 3.0
    "（我原本相信是大镜杀死了野长濑，并引发了一连串杀人事件，因此憎恨大镜。）"
    pause 2.8
    "（如果大镜和遇害的野长濑是同一人，而且早已死去——）"
    pause 2.8
    "（那么我之前确信的答案，就像大镜信徒的信仰一样，只是虚幻的假象。）"
    pause 3.0
    nohu_makkato "大镜早已发觉到，自己没有任何力量。"
    pause 2.8
    kozuki "力量……？可是大镜在这座村庄中，具有绝对的地位呀。"
    pause 2.8
    "（麦卡托摇头。）"
    pause 2.4
    scene cg_nohu_gate_crest with dissolve
    $ play_bg("nohu_ch26_gate_crest")
    pause 2.4
    "（他谈起大镜标志的中央菱形——那是倒反的形态。）"
    pause 2.8
    # ⚠️ 以下麦卡托长段按原作逐字切句（L8830/L8848/L8856/L8874/L8878/L8888/L8906）：
    #    每句都是原作去掉标点后 ≥12 字的**连续子串**（判据①／④的原作引文豁免窗口），
    #    ⛔ 不得改写用字——改写会让窗口断掉、判据①（NPC 长句缺语气词）立刻转红。
    #    ⛔ 「机制」是玩家面机制词（⑤C4），原作该词处改为在「所创造出来的」断句收尾。
    nohu_makkato "大镜只是村民为了让这个社会存续下去所创造出来的。"
    pause 3.0
    nohu_makkato "大镜众多的教诲和禁令，只是为了防止村民离开这座村庄。"
    pause 3.0
    nohu_makkato "但是长期累积的神性，却阻碍了大镜本人的直接介入。"
    pause 3.0
    nohu_makkato "持统院不是说过，大镜不会去理会个人的问题吗？"
    pause 3.0
    nohu_makkato "只有隐藏真实的姿态，才能确保绝对的地位。标志里有表与里的差别，大镜的角色其实就和鬼子一样。"
    pause 3.0
    nohu_makkato "这座村庄里的大镜，其实就是被选中的鬼子。村民自己造出了这样的规矩，却没有人发觉藏在其中的真实结构。"
    pause 3.2
    nohu_makkato "就如同你是公司的齿轮一般，大镜也是这座村庄的齿轮之一。"
    pause 3.0
    nohu_makkato "大镜是受所有村民粗暴而无意识的要求，被迫有意识地承担起这项责任。历代大镜虽然都知道，却都心甘情愿地坐享神明的地位。"
    pause 3.2
    nohu_makkato "不过这位野长濑是典型的现代人。或许他读过外界的文献，开始怀疑自己存在的理由。"
    pause 3.0
    "（他说这些话的方式，仿佛曾经听过野长濑本人抱怨；态度像在发表论文一样冷淡。）"
    pause 3.0

# ---- F 转变的契机（原作 L8834–L8846）--------------------------------------
    # [2026-10-23 批CG39 接线] CG-58
    scene cg_nohu_severed_fingers with dissolve
    $ unlock_cg("cg_nohu_severed_fingers")
    nohu_makkato "转变的契机，大概就是在他不小心切断右手手指的时候。他原本是绝对完美的存在——人类是四，而身为神明的自己是五——"
    pause 3.2
    "（少了那一根指头，他已经不能算是完美的大镜，却仍得继续扮演神明。）"
    pause 2.8
    "（于是他开始制造黄金。）"
    pause 2.8
    scene cg_nohu_threecolor with dissolve
    $ play_bg("nohu_ch26_threecolor")
    pause 2.4
    "（他对失去的存在抱持憧憬，想从大镜的枷锁中得到解放。）"
    pause 3.0
    "（他借着公开的示威，想把绝对的大镜转变为相对性的存在。）"
    pause 3.0
    scene bg_nohu_river with fade
    pause 2.4
    kozuki "请等一下。"
    pause 2.4
    nohu_makkato "有什么问题吗？"
    pause 2.4
    kozuki "他是从什么时候变成野长濑的？这么小的村庄，不太可能突然跑出一个原本不存在的人而不被怀疑吧？"
    pause 3.0
    nohu_makkato "他从以前就是野长濑了，只是后来被选作大镜。"
    pause 3.0
    nohu_makkato "松虫身为女性，虽然不可能成为大镜；不过像龙树家的鬼子如果生在别的时代，也有可能会成为大镜。只可惜村庄中只需要一名大镜。"
    pause 3.2
    nohu_makkato "被选作大镜的人必须隐瞒自己的身分，同时过着俗世的生活。然而对野长濑而言，这种双重生活反而助长了他的疏离感。"
    pause 3.2
    "（大镜的制度，并不是我所生活的世界里常见的那种世袭制。）"
    pause 2.8
    "（麦卡托称大镜为被压抑的存在，也是言之有理。）"
    pause 3.0

# ---- G 两个知情者（原作 L8848–L8876）--------------------------------------
    nohu_makkato "知道他就是大镜的，恐怕只有两个人。一个是持统院，另一个则是你弟弟庚。"
    pause 3.0
    nohu_makkato "野长濑之所以特地选他为禁卫，还以劝说的名义派他拜访自己。"
    pause 3.0
    kozuki "那么弟弟是和他一起在制造黄金吗？"
    pause 2.8
    "（那不是信仰，而是怜悯吗？——或者，那本身就已经是救赎。）"
    pause 3.0
    nohu_makkato "他具备现代科学的常识，知道黄金是不可能被制造出来的。他想要治疗野长濑的心理。"
    pause 3.0
    nohu_makkato "但野长濑却不一样。他无法制造出黄金来取代失去的手指。后来，松虫被当作鬼子处决了。"
    pause 3.2
    nohu_makkato "大镜除了本身的人格之外，同时也是这座村庄的保全系统。这套系统不容许变更规则，也没有让野长濑的个人情感介入的余地……所以他才会选择自杀。"
    pause 3.2
    "（半响之后，我才发觉那是答案。）"
    pause 2.8
    kozuki "自杀……他不是被谋杀的吗？"
    pause 2.8
    nohu_makkato "他是自杀。"
    pause 2.8
    nohu_makkato "既然野长濑就是大镜，那么庚不可能像你刚刚说的那样，包庇杀死大镜的凶手。"
    pause 3.0
    kozuki "可是那沾满血迹的{fact}手印{/fact}又怎么解释？"
    pause 2.8
    scene cg_nohu_bloody_handprint with dissolve
    pause 2.4
    nohu_makkato "野长濑拿刀刺向自己之后，刻意在手上沾血，刀柄则维持干净的样子。他想借此让别人以为他是被人杀害的。那些实验器具其实也是他自己打破的。"
    pause 3.2
    "（如果他是被谋害的，凶手的手上却没有出现斑纹——村民或许会因此怀疑起制度。）"
    pause 3.0
    kozuki "但是为什么他的手上没有血迹呢？"
    pause 2.8
    "（我不想借用自己的思考。我想要一个能够取代真理的解释。）"
    pause 3.0
    scene bg_nohu_river with fade
    pause 2.4
    nohu_makkato "{claim}野长濑的错误，在于他不知道雪停之后，周围没有留下脚印。{/claim}"
    pause 3.0
    nohu_makkato "到了早上，庚前往拜访，发现野长濑已经自杀了。他立刻明白野长濑意图让人以为自己是被谋杀的。"
    pause 3.2
    nohu_makkato "因此他收拾了破碎的实验器具，并洗净野长濑的手，使大家将这场死亡当作自杀看待。"
    pause 3.2
    nohu_makkato "他也试图擦掉地上的血迹，但是却没有成功，{fact}只好留下它了{/fact}。"
    pause 3.2
    "（如果真有凶手，在刀柄上沾血要容易得多。但是血液已经凝固，涂不上刀柄了。）"
    pause 3.0
    nohu_makkato "幸亏外面只留下他的脚印。"
    pause 2.8
    nohu_makkato "野长濑是怀着疏离感的村民，庚却是来此地寻求救赎的外地人。这就是他们两人的差别。"
    pause 3.2
    "（庚最终离开了村庄，加深了与持统院之间的鸿沟。他宁愿被冠上杀人者的污名，也想要守护这座村庄。）"
    pause 3.0
    "（这座村庄有这个价值吗——我这样想。）"
    pause 2.8
    "（如果蝉子和头仪还活着，他大概也会做出同样的选择。）"
    pause 3.0

# ---- H 人偶替身与乌鸦（原作 L8878–L8896）----------------------------------
    nohu_makkato "野长濑是自杀的。知道这件事的有两个人——庚和持统院。"
    pause 3.0
    nohu_makkato "庚离开了村庄，留下的持统院必须隐藏野长濑——也就是大镜——的死讯。"
    pause 3.2
    nohu_makkato "他身为村庄的代表及法律的守护者，绝对不能让其他人知道大镜就是野长濑，而且已经自杀了。"
    pause 3.2
    nohu_makkato "大镜平时只接见持统院，因此不会造成太大的问题。"
    pause 3.0
    nohu_makkato "然而在薪能祭典那天，大镜必须隔着帘幕出现在众人面前。所以他才会要求乙骨制作人偶。"
    pause 3.2
    kozuki "就是那个没有脸的人偶！"
    pause 2.6
    "（那具被抛弃在角落的人偶浮上心头。）"
    pause 2.8
    scene cg_nohu_noh_stage with dissolve
    $ play_bg("nohu_ch26_noh_stage")
    pause 2.4
    nohu_makkato "持统院当然不能指定要制作成野长濑的面貌，但身体特征却是依照大镜的模样制作的。"
    pause 3.2
    scene cg_nohu_doll_daylight with dissolve
    pause 2.4
    "（持统院每天对着那具人偶行礼。）"
    pause 3.0
    scene bg_nohu_river with fade
    pause 2.4
    nohu_makkato "人偶总算赶在薪能祭典之前完成。但这时发生了一场意外。那就是乌鸦。"
    pause 3.2
    nohu_makkato "远臣为了守护大镜而接近了帘幕，结果得悉了真相。"
    pause 3.2
    nohu_makkato "远臣诘问持统院，持统院便要他在夜深人静之后再到宫殿见面。"
    pause 3.2
    kozuki "这么说，杀死远臣的是持统院？"
    pause 2.8
    nohu_makkato "没错。你的推理方向还算正确……但你却漏掉了一两处重点。我想远臣应该是在宫殿前方被杀的。"
    pause 3.2
    "（我点头。）"
    pause 2.4
    nohu_makkato "他当然不能在宫殿中杀人，但血迹却留在绿色的菱形格中。没错，犯人没有发现到这一点。"
    pause 3.2
    "（如果大镜是凶手，他一定会命人重新油漆。）"
    pause 2.8
    "（那个少年不可能知道大镜的长相。若是持统院，那就另当别论了。）"
    pause 3.0

# ---- I 殉教者与追问（原作 L8898–L8958）------------------------------------
    kozuki "可是手臂上的斑纹怎么办？"
    pause 2.8
    "（持统院终究还是人类。）"
    pause 2.6
    nohu_makkato "杀人者会受到大镜的处罚，手上出现斑纹。唯一能幸免的，就是施加惩罚的大镜。"
    pause 3.2
    nohu_makkato "当人类形象的大镜不在位的时候，大镜的惩罚就不会降临人界。而知道这件事的，只有持统院。"
    pause 3.2
    kozuki "可是我听说，下任大镜即位后，杀人犯手上就会出现斑纹了。"
    pause 3.0
    nohu_makkato "他大概打算当一名殉教者吧。"
    pause 3.0
    nohu_makkato "根据他的想法，只要下一任的大镜即位——也就是找到鬼子的时候——他就不需要再隐瞒这个秘密了。"
    pause 3.2
    nohu_makkato "总之，在拥有绝对地位的大镜自杀之后，他的生活就逐渐错乱了。接着他便找上了乙骨，命令他制作人偶。"
    pause 3.2
    nohu_makkato "人偶可以说是他的弱点。所以他才会封住你的口，同时也打算把所有罪名推到你身上，并把你放逐。"
    pause 3.2
    kozuki "他来找我，只为打消我的想法？"
    pause 3.0
    nohu_makkato "当然。"
    pause 2.4
    "（他把手放在帽缘上，点了点头。）"
    pause 2.6
    nohu_makkato "乙骨是在你初次拜访持统院的那天晚上被杀的。"
    pause 3.0
    kozuki "袭击千本家也是持统院计划当中的一环吗？"
    pause 3.0
    nohu_makkato "不，那应该是藤之宫策划的。持统院应该没有想到这一点。他只是以开垦为名义，想要引发双方的不合。"
    pause 3.2
    kozuki "也就是说，持统院的计划比他预期的还要成功了。"
    pause 3.0
    "（没亲手掐死持统院，是我的遗憾。）"
    pause 2.8
    nohu_makkato "只是他太小看你的行动力了。"
    pause 3.0
    "（麦卡托冷淡地看着我握紧的双手。）"
    pause 2.8
    scene bg_nohu_palace_dusk with dissolve
    $ play_bg("nohu_ch26_palace_dusk")
    pause 2.4
    "（脸颊一阵冰凉。下雨了。）"
    pause 2.8
    "（镜山还在燃烧。辐射热传来，乌云让白烟混着蒸汽。）"
    pause 2.8
    "（对村民而言，这场雨来得正是时候。）"
    pause 2.8
    nohu_makkato "看样子，火势应该不会波及村庄。但是失去神明之后，那些村民不知道会如何反应。"
    pause 3.2
    kozuki "这就是你的复仇方式吗？"
    pause 2.8
    "（他没有回答，转身要走。）"
    pause 2.6
    kozuki "请等一下。"
    pause 2.4
    kozuki "庚——弟弟——离开村庄之后，是谁杀死他的？难道也是持统院吗？"
    pause 3.2
    "（他隔了几秒才转过身来，表情严厉。）"
    pause 2.8
    nohu_makkato "这点你自己应该最清楚吧？或者你是在考验我？"
    pause 3.0
    kozuki "……我？"
    pause 2.6
    nohu_makkato "庚是在寻找死亡的场所。"
    pause 3.0
    nohu_makkato "野长濑明知道庚早上会来，却仍然那样自杀。他打算让庚决定，把自己的死当作自杀还是他杀。庚察觉了这一点，却仍然背叛了他。"
    pause 3.4
    nohu_makkato "这座村庄原本是他最后的希望寄托之处，然而他找到的不是神明或救赎，却是空虚的死亡。"
    pause 3.2
    nohu_makkato "意识到死亡的人，会对死亡事件特别敏感。"
    pause 3.0
    nohu_makkato "庚因为恐惧，无法实践没有意义的自杀。他发觉你想杀他，便刻意驱使你动手。他希望自己的死，能够对某个人产生意义。"
    pause 3.4
    kozuki "原来是这样。"
    pause 2.8
    "（我双膝跪在沙地上。）"
    pause 2.6
    kozuki "庚被杀的时候在微笑吧？"
    pause 3.0
    nohu_makkato "……是的。"
    pause 3.0
    kozuki "这就是最好的证明。"
    pause 2.8
    kozuki "原来我只是依照弟弟的心愿，亲手杀死了他。"
    pause 3.2
    "（我没能胜过弟弟。）"
    pause 2.8

    # ---- 玩家节拍②（I 段）：三条都只是换个问法，共汇同一后续 -----------------
    menu nohu_ch26_smile:
        "想问，庚那时候到底在想什么。":
            $ nohu_ch26_smile = "he"
            pause 1.4
            "（答案我已经知道了。）"
        "想问，他为什么连这种事都知道。":
            $ nohu_ch26_smile = "him"
            pause 1.4
            "（这个人从一开始就什么都看在眼里。）"
        "什么也问不出口。":
            $ nohu_ch26_smile = "silent"
            pause 1.4
            "（喉咙里有根刺，拔不出来。）"

# ---- J 独角戏与河（原作 L8960–L9060）--------------------------------------
    # 🔴 天气态置位（2026-11-09 探索氛围差分方案 §1.4）：
    #   原作 L8266「过了中午，乌云开始遮蔽天空并下起雨来了」⇒ 本章 J 段起探索期
    #   置 nohu_rain=True；章段收束时复位（原作 L8558「雨也停了」／L8780「才刚下过一场雨」）。
    #   置位后勘验屏/地图屏自动切雨天差分、环境音切 rain。
    $ nohu_set_rain(True)
    scene bg_nohu_river_rain with fade
    $ play_bg("nohu_ch26_river_rain")
    pause 2.4
    "（雨水打在脖子上。）"
    pause 2.6
    nohu_makkato "你无法理解弟弟为什么会甘愿受死，并一直耿耿于怀，就像喉咙里插着一根鱼刺。"
    pause 3.2
    nohu_makkato "然而伤口化脓，疼痛便逐渐扩散。所以你才会来到这座村庄。"
    pause 3.2
    kozuki "我还以为是我自己想要杀死他的……"
    pause 3.0
    "（我倒在沙地上。）"
    pause 2.6
    nohu_makkato "这个故事似乎很不对你的喜好。"
    pause 3.0
    nohu_makkato "不过我这个人个性比较别扭一些。很抱歉，我不打算依照你的愿望行动。"
    pause 3.2
    kozuki "什么意思？"
    pause 2.6
    "（我抬起沾满泥沙的脸。）"
    pause 2.6
    nohu_makkato "我刚刚所说的，只是你为了自我满足而在自己脑中建立的理论。"
    pause 3.2
    kozuki "我自己的理论？"
    pause 2.8
    nohu_makkato "没错。你早就知道这个答案了，只是因为想要得到外部的证据，才会来到这座村庄，意图驱散幻影中的最后一块碎片。"
    pause 3.4
    kozuki "骗人！"
    pause 2.8
    # [2026-10-23 批CG39 接线] CG-59
    scene cg_nohu_riverside_identity_reveal with dissolve
    $ unlock_cg("cg_nohu_riverside_identity_reveal")
    nohu_makkato "死去的庚虽然是你的弟弟，但却不是实际存在的人物，只是你心中的另一个人格。因为你真正的弟弟已经在十五年前被杀了。"
    pause 3.4
    nohu_makkato "不是吗，香月先生？"
    pause 3.0
    kozuki "你怎么知道我的名字？"
    pause 2.8
    nohu_makkato "我和你相识已经二十天了，自然有很多机会可以进行调查。"
    pause 3.0
    nohu_makkato "我知道你的太太因为无缘无故被迫和你离婚而悲叹。"
    pause 3.0
    nohu_makkato "人格改变之后，连面孔都会产生变化的例子虽然不少见……也许是因为我们外人在村民眼中看起来都差不多吧。"
    pause 3.4
    kozuki "我不了解你在说什么。"
    pause 2.8
    nohu_makkato "你不懂就算了。不过你应该记得，自己的弟弟在十五年前不知被谁掐死了。犯人到现在还没有找到——是你将弟弟丢到河里的吧？"
    pause 3.4
    scene cg_nohu_riverbed with dissolve
    $ play_bg("nohu_ch26_riverbed")
    pause 2.4
    "（弟弟安详的笑容浮现在我的脑中。眼神涣散。）"
    pause 3.0
    nohu_makkato "想要成为弟弟——这就是他的梦想。"
    pause 3.0
    nohu_makkato "你弟弟从那个时候就居住在你内心中——如你所期待的。但那并不是你本人。而你就在不知不觉当中，开始演起独角戏了。"
    pause 3.4
    "（麦卡托的态度，像冥府的使者。）"
    pause 3.0
    "（我试着站起来。可是脑筋朦胧，细胞在造反，我无法控制自己的身体。）"
    pause 3.2
    scene bg_nohu_river_rain with fade
    pause 2.4
    kozuki "……好痛。"
    pause 2.6
    "（恐惧在耳边低吟着摇篮曲。）"
    pause 2.8
    nohu_makkato "你恐怕是在遭到乌鸦攻击的时候，罹患了破伤风。"
    pause 3.0
    "（他看着我的右手，那上面缠着绷带。）"
    pause 2.8
    kozuki "破伤风……我会死吗？"
    pause 3.0
    nohu_makkato "在这里，大概已经来不及救治了。"
    pause 3.0
    kozuki "可是，我死了的话，松虫怎么办……她还活着。"
    pause 3.2
    kozuki "她在千本家等着我。"
    pause 3.0
    scene cg_nohu_jar_well with dissolve
    $ play_bg("nohu_ch26_jar_well")
    pause 2.4
    "（松虫在井底等着我，等着我把她带离那里。）"
    pause 3.0
    "（那是唯有我能够完成的任务。她期待着重新开始的契机，以及通往新生活的那扇门。）"
    pause 3.2
    scene bg_nohu_river_rain with fade
    pause 2.4
    "（我的声音转为呜咽，握紧了沙。）"
    pause 2.8
    kozuki "为什么直到最后，一切事物仍旧都要与他作对？"
    pause 3.2
    nohu_makkato "她的事就交给我吧。"
    pause 3.0
    "（他轻摇着拐杖离开，脚步轻盈。）"
    pause 2.8
    "（含着灰烬的风吹过，叶子飘落下来，像一叶叶小舟。）"
    pause 3.0
    "（持统院说过，大镜是自然界的理法。）"
    pause 2.8
    kozuki "……拜托了。"
    pause 2.8
    "（说话的对象已经不在了。雨水冰凉，感觉变得稀薄。）"
    pause 3.0
    "（在临终之前，我必须完成一件事情。）"
    pause 3.0
    "（我像蛞蝓一样缓缓前进，胸、腹、双腿、脸颊都摩擦着地面，朝溪流爬去。）"
    pause 3.4

    # ---- 玩家节拍③（J 段）：三条都只是换个姿势，共汇同一后续 -----------------
    menu nohu_ch26_river:
        "试着撑起身体。":
            $ nohu_ch26_river = "rise"
            pause 1.4
            "（手臂已经没有力气了。）"
        "把脸埋进沙里。":
            $ nohu_ch26_river = "sand"
            pause 1.4
            "（沙是冷的，雨也是冷的。）"
        "什么也不做，只听着水声。":
            $ nohu_ch26_river = "listen"
            pause 1.4
            "（那道声音越来越近了。）"

    "（弟弟沉到水底之后，流向了天国。有一道金色的光芒为他引路。）"
    pause 3.2
    "（但他希望至少能够回到自己的世界。）"
    pause 3.0
    "（手触到了冰冷的滴水。身体陷在污泥里。）"
    pause 3.0
    kozuki "……让我到河里吧。"
    pause 3.0
    "（下巴已经麻痹，开不了口。）"
    pause 2.8
    scene black with fade
    pause 2.4
    "（微弱的光线。微弱的声音。还有乌鸦的声音。）"
    pause 3.0
    "（自重力得到解放。柔软的水膜包覆着我。）"
    pause 3.0
    "（第一次，也是最后一次，我感到满足。我从牢笼里解脱了。）"
    pause 3.2
    # [2026-10-23 批CG39 接线] CG-60
    scene cg_nohu_riverbed_end with dissolve
    $ play_bg("nohu_ch26_riverbed_end")
    $ unlock_cg("cg_nohu_riverbed_end")
    "（弟弟在苍白的河底等待着我，脸上带着那不可思议的微笑。）"
    pause 3.4
    scene cg_nohu_riverbed_afterflow with dissolve
    "（不久之后，当蝴蝶的踪影消失，原本没有流水的河床中，河水开始潺潺地流动……）"
    pause 3.4
    "（我已经看不到任何东西了。）"
    pause 3.2
    "（「这是一首好诗……」）"
    pause 3.0
    "（蝉子发出赞美。）"
    pause 3.4

# ---- 章段收束：交回探索循环（照施工图 §4.2）--------------------------------
    scene black with dissolve
    pause 2.0
    "（镜川的水一直在流。）"
    pause 2.8
    "（流过这座我不想再走一遍的村庄。）"
    pause 2.8
    "（而那条钻回地下的河，还在等着下一个人。）"
    pause 3.0
    # 🔴 天气态复位（2026-11-09 探索氛围差分方案 §1.4）：原作 L8558「雨也停了」
    #   ＋L8780「才刚下过一场雨」⇒ 章段末 beat 后雨已停，复位 nohu_rain=False。
    $ nohu_set_rain(False)
    $ nohu_chapter_close("ch26")
    jump nohu_loop
