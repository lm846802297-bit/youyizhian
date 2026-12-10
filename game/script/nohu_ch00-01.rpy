# ============================================================================
# script/nohu_ch00-01.rpy —— 《鸦》DLC（野户村篇）· 正文 批 1（序 ＋ 第一章）
# ----------------------------------------------------------------------------
# 底本：脚本/原作/鸦_麻耶雄嵩.md（⛔ 外部只读）
#   序   ＝ L81–L120（15 拍）
#   第一章＝ L121–L452（41 拍）
# 施工图：docs/02_系统设计/鸦DLC_全篇施工图_20261014.md §三（批 1）／§四（文本转换六规则）
#   逐拍明细：docs/02_系统设计/鸦DLC_全篇施工图_分章草稿/ch00-03.md
#
# 🔴 改编口径＝乙案（施工图 §十，主人 m38478／m38487 裁定）：
#   主角＝香月实朝（玩家）。他带着一段「自己在村里长大」的记忆进村，⛔ 不标注、
#   ⛔ 不提示那是记忆（§10.3 纪律 ①）；村中客观事实一字不动（纪律 ⑤）。
#   ⇒ 原作叙述者「珂允」的**指称**改指香月；事实（谁死/何时/何地/物证/规则）⛔ 不动。
#   ⚠️ 纪律 ①的连带约束：⛔ 不能写「我记得」——那是旁白 Q-I 禁词（判据见
#      `tools/check_my_text_style.py`）⇒ 一律用现象与动作承载（「这条路，我走过。」）。
#
# 文本纪律（本 DLC 头注同款）：⛔ 出戏词／⛔ 计数／⛔ 情绪结论（给现象，不给结论）／
#   ⛔ 代玩家推理；说话人必须在场（判据 35ey）。
# 改动留痕：凡与原作措辞不同处，行尾或上方标 `# [改编 2026-10-14]`。
#
# 文件名的选择：`nohu_` 前缀使其落在两个主线门禁的豁免面内
#   （`tools/check_mainline_invented_dialogue.py` 的 EXCL_FILE
#    ／`tools/check_mainline_narration_facts.py` 的 EXCL）
#   —— 本 DLC 是**独立内容**（同密室庄），判据 m01429：独立内容允许自造台词。
#
# 图位（本批实际使用）：
#   bg   bg_gatekeeper_booth_night_snow_86b／bg_nohu_mountain_path／bg_nohu_senbon_room
#        ／bg_nohu_senbon_veranda／bg_nohu_senbon
#   cg   cg_nohu_crows（L87）／cg_nohu_room_jacket（L167）／cg_nohu_courtyard_view（L327）
#        ／cg_nohu_semiko_rabbit（L341）
#   立绘 spr_nohu_toi_01（头仪）／spr_nohu_semiko_01_ne（蝉子·抱兔默认）
#   ✅ 2026-10-24 BG⑦ 接线：冬日登场（L179）房间已挂 `bg_nohu_senbon_room_winter`（冬日差分）；
#      冬日立绘已接线（2026-10-22）。帝加粉红立耳（L449 · CG-67）本批未涉，游戏面维持旁白承担。
# ============================================================================

# ===========================================================================
# 序（原作 L81–L120）—— 抵达与被袭
# ===========================================================================
label nohu_ch00_prologue:

    # ---- 门后（接 d4_branch_snow.rpy 的小屋支路）----
    scene bg_gatekeeper_booth_night_snow_86b with dissolve
    pause 1.2
    "（门后头不是那间小屋。）"
    pause 1.2
    "（门外是一条山路。天是亮的。）"
    pause 1.5

    # ---- 夕阳与乡道（照原作 L87／L95）----
    scene bg_nohu_mountain_path with fade
    $ play_bg("nohu_ch0001_mountain_path")
    pause 1.2
    "（夕阳正在往山那边落下去。云被染成一片放射状的红。）"
    pause 1.5
    "（路边没有铺过柏油。田和山丘都埋进傍晚的阴影里。）"
    pause 1.5
    "（夏天快过完了。稻子正等着收。）"
    pause 1.5
    "（刚才我还觉得，这样的地方能让人静下来。）"
    pause 1.5

    # ---- 鸦群（照原作 L83–L91）----
    $ play_bg("nohu_crows")
    "（天忽然暗了一层。）"
    pause 1.2
    scene cg_nohu_crows with dissolve
    $ unlock_cg("cg_nohu_crows")  # [2026-10-23 补解锁] 首屏点补 unlock（此前有上屏零解锁）
    pause 1.5
    "（不是云。是鸟。）"
    pause 1.2
    "（成百上千只，把整片天压了下来。）"
    pause 1.5
    "（翅膀的声音像下暴雨。叫声在耳朵里撞。）"
    pause 1.5
    "（它们的眼睛是青色的。那里面没有一样东西是我认识的。）"
    pause 1.5

    # ---- 被袭（照原作 L93／L101／L103）----
    "（它们朝我落下来。）"
    pause 1.2
    "（我用胳膊护住脸。）"
    pause 1.2
    "（鸟嘴是凶器。胳膊上的皮裂开了，血顺着流下来。）"
    pause 1.5
    "（脖子、后背，一处一处地被啄。）"
    pause 1.2
    "（我只能往前跑。）"
    pause 1.5
    "（脚被地上的坑绊住了。）"
    # [2026-10-23 P1 补接线] CG-61 土路上的坑洞
    scene cg_nohu_road_pothole with dissolve
    $ unlock_cg("cg_nohu_road_pothole")
    pause 1.2
    "（是谁在这种地方挖的。）"
    pause 1.2
    "（脖子后面一阵剧痛。）"
    pause 1.2
    "（爪子抓到了东西。）"
    pause 1.5
    "（它们要的是血。）"
    pause 1.5

    # ---- 失去知觉（照原作 L107–L119）----
    "（为什么。）"
    pause 1.5
    "（那些事，我确实做过。）"
    pause 1.5
    "（这样一来，好像也不算没有道理。）"
    pause 2.0
    "（眼皮沉下去了。）"
    pause 1.5
    "（疼。）"
    pause 1.5
    scene black with dissolve
    pause 2.0
    "（那就顺着它吧。）"
    pause 2.0

    jump nohu_ch01_arrival


# ===========================================================================
# 第一章（原作 L121–L452）—— 千本家
# ===========================================================================
label nohu_ch01_arrival:

    # ---- 醒来（照原作 L123–L141）----
    scene bg_nohu_senbon_room with fade
    $ play_bg("nohu_village")
    pause 1.2
    "（天花板是木头的。木纹因为湿气泛着黑。）"
    pause 1.2
    "（撑着它的是几根很细的横木。它们并在一起，像是已经这样并了很多年。）"
    pause 1.5
    "（可是这间屋子里，好像还少了一样东西。）"
    pause 1.5
    "（我睡在褥子上，身上盖着棉被。）"
    pause 1.2
    "（两条胳膊缠着白布，脖子上也缠着。）"
    pause 1.5
    "（有人替我包过。）"
    pause 1.2
    "（喉咙很干。）"
    pause 1.5

    "（得救了吗……）"
    pause 2.0
    "（我以为自己已经不行了。）"
    pause 1.5
    "（事到临头，还是会觉得可惜。）"
    pause 1.5

    # ---- 久违的早晨（照原作 L137–L151；乙案：都市那一半是记忆）----
    "（阳光从白色的纸门缝里透进来。）"
    pause 1.2
    "（光很软。看角度，是早晨。）"
    pause 1.5
    "（看样子我睡了一整夜。）"
    pause 1.5
    "（我笨拙地转过脖子，看了看表。）"
    pause 1.2
    "（八点。）"
    pause 1.5
    "（一个月以前，这个时候我正挤在通勤的电车上。）"
    pause 1.5
    "（那样过了很多年。挤在汗味和香水之间，从来没有早起来过。）"
    pause 1.5
    "（这一个月，我每天睡到中午。）"
    pause 1.5
    "（闹钟、换衣服、早饭。还有——）"
    pause 2.0
    "（……）"
    pause 2.0
    "（这样安静的一个早晨，我好像很久没有过了。）"
    pause 1.5

    # ---- 静默也是声音（照原作 L157–L161）----
    "（没有声音，也是一种声音。）"
    pause 1.5
    "（就像有人坐在钢琴前面，一个音也没有弹。）"
    pause 1.5
    "（空气绷着，等着什么东西发生。）"
    pause 2.0
    "（鸟。）"
    pause 1.2
    "（……昨天傍晚那些乌鸦，到底是怎么回事。）"
    pause 1.5

    # ---- 鲜红夹克（照原作 L165–L169）----
    "（它们不是乱飞的鸟。）"
    pause 1.2
    "（它们飞下来的时候，是有杀意的。）"
    pause 1.5
    "（墙上挂着一件夹克。红的。）"
    pause 1.2
    scene cg_nohu_room_jacket with dissolve
    $ unlock_cg("cg_nohu_room_jacket")  # [2026-10-23 补解锁] 首屏点补 unlock（此前有上屏零解锁）
    pause 1.5
    # [批 B · 2026-10-18 主人裁定] 主角 POV 插画式闪现（照 epilogue.rpy:870-874 惯例：单发即收）
    show expression spr_fit_alpha("spr_nohu_kozuki_red_coat_torn") as spr_kozuki at sprite_center with dissolve
    pause 1.4
    "（那上面有很多道口子。和我身上的一样。）"
    hide spr_kozuki with dissolve
    pause 1.5
    "（它们的猎物，到底是什么。）"
    pause 1.5
    "（是我吗。）"
    pause 2.0

    # ---- 少了日光灯（照原作 L173–L177）----
    scene bg_nohu_senbon_room with dissolve
    $ play_bg("nohu_ch0001_senbon_room")
    pause 1.2
    "（我望着天花板，忽然知道了刚才少的是什么。）"
    pause 1.5
    "（这间屋子的天花板上，没有挂日光灯。）"
    pause 2.0

    # ---- 冬日登场（照原作 L179–L199；✅ 2026-10-24 BG⑦ 冬日差分接线）----
    scene bg_nohu_senbon_room_winter with dissolve
    $ play_bg("nohu_ch0001_senbon_room_winter")
    pause 1.5
    "（门外有脚步声。很慢。停在门口。）"
    pause 1.2
    "（纸门被拉开了。灰尘在光里浮起来。）"
    $ play_sfx("shoji_slide")   # 演出：《鸦》纸门的滑动（≠西洋门）
    pause 1.5
    show expression spr_fit_alpha("spr_nohu_fuyuko_01_sm") as spr_fuyuko at sprite_left with dissolve  # [图位 2026-10-22 接线·冬日]  # [2026-10-23 热换·黑齿微笑]
    nohu_fuyuko "你醒了吗？"
    pause 1.2
    "（是个大约四十岁的女人。和服，瓜子脸，头发绾在头上。）"
    pause 1.5
    "（她把手平放在膝上，在我枕边跪坐下来。）"
    pause 1.2
    "（她说话的音调，我从来没有听过。）"
    pause 1.2
    "（露出来的牙齿是黑的。）"
    pause 1.5
    kazuki "嗯……"
    pause 1.2
    "（我想抬头，脖子上刺了一下。）"
    pause 1.5
    nohu_fuyuko "请不要勉强。"
    pause 1.2
    nohu_fuyuko "你受到那群飞鸟攻击，如果我先生晚一步发现，那就真的很危险了。"
    pause 1.5
    nohu_fuyuko "不过请放心，医生也说没有大碍。"
    pause 1.5
    kazuki "这么说，是你先生救了我？"
    pause 1.5
    "（她弯了一下白皙的脖子，点头。）"
    pause 1.5
    kazuki "村子里常常发生这种事吗？"
    pause 1.5
    nohu_fuyuko "这半年以来，乌鸦几乎每十天就会在傍晚来袭一次。"
    pause 1.5
    nohu_fuyuko "在这之前从没有这种情况发生。所以现在村子里的人每到傍晚时分就很少外出……"
    pause 1.5
    nohu_fuyuko "真不知道是怎么回事。"
    pause 2.0
    "（她望着房间的角落，像是把最后一句话留在了空气里。）"
    pause 1.5
    "（我想问她很多事。）"
    pause 1.2
    "（毕竟这是我在这个村子里碰到的第一个人。）"
    pause 1.5
    nohu_fuyuko "啊。"
    pause 1.2
    nohu_fuyuko "不好意思，我先生正在叫我。"
    pause 1.2
    "（她站起来，匆匆走了出去。）"
    pause 1.5
    "（走廊的地板吱吱地响。声音很快就没有了。）"
    pause 2.0

    # ---- 头仪登场（照原作 L209–L219）----
    "（过了一会儿，又有一阵脚步声。和刚才不一样。）"
    pause 1.5
    show expression spr_fit_alpha("spr_nohu_toi_01") as spr_toi at sprite_center with dissolve
    pause 1.2
    "（进来的是个中年男人。肩很宽，脸像一片瓦屋顶。）"
    pause 1.5
    "（眉毛和眼睛都很浓。像是做惯了力气活的人。）"
    pause 1.5
    # ⚠️ 2026-10-14 批 1：原为一句「我是千本头仪。刚才那位是我的妻子，冬日。」（22 字）
    #   被 `check_my_text_style.py` ①「NPC 长句须带语气词（≥15 字）」判红——头仪的口吻
    #   是低沉平静、不带语气词（照原作 L209「以低沉而平静的声音」），⛔ 不为过门禁加语气词
    #   改人物口吻。正解＝拆成两句短句（各 <15 字），既过他这一关也照他的人设。
    nohu_toi "我是千本头仪。"
    pause 1.2
    nohu_toi "刚才那位，是我的妻子冬日。"
    pause 1.5
    kazuki "我叫香月实朝。"
    pause 1.5
    "（他对我这个名字没有任何反应。）"
    pause 1.2
    nohu_toi "香月实朝。"
    pause 1.5
    nohu_toi "这座村子里没有这样的名字。"
    pause 2.0
    "（这是很普通的反应。）"
    pause 1.2
    "（……我在期待什么呢。）"
    pause 1.5

    # ---- 道谢与伤（照原作 L221–L231）----
    kazuki "非常感谢你救了我一命。"
    pause 1.5
    nohu_toi "不，没有什么大不了的。"
    pause 1.2
    "（他一边说，一边揉了一下右胳膊。）"
    pause 1.5
    "（那条胳膊上有几道浅伤。）"
    pause 1.2
    "（大概是救我的时候留下的。）"
    pause 1.5
    nohu_toi "别提了。你的身体好一点了吗？"
    pause 1.2
    kazuki "嗯，只是还感觉到有些疼痛。"
    pause 1.5
    nohu_toi "因为你身上有许多道伤口。不过哲人也说过，你已经度过危险期了。"
    pause 1.5
    "（哲人大概是医生的名字。）"
    pause 1.5

    # ---- 留客（照原作 L235–L243）----
    nohu_toi "在庚复之前，你就暂时住在这里好了。"
    pause 1.5
    kazuki "这样不会太打扰你们吗？"
    pause 1.2
    nohu_toi "你不用在意。还是你有其他地方可以去？"
    pause 1.2
    kazuki "不，我打算找一间旅馆。"
    pause 1.2
    nohu_toi "这里没有旅馆，村子里不会有外人来访。"
    pause 2.0
    "（他说得很干脆。）"
    pause 1.2

    # ---- 试探（照原作 L245–L253）----
    "（他稍微凑近了一点。）"
    pause 1.2
    nohu_toi "对了……你来到这座村庄，有什么目的吗？"
    pause 2.0
    "（声音和表情都没有变。）"
    pause 1.2
    "（只是眼睛比刚才亮了一些。）"
    pause 1.5
    kazuki "我正在四处旅行，随处乱逛。只是我昨天在山里迷路了。"
    pause 1.5
    "（这个回答我早就准备好了。）"
    pause 1.2
    "（他信不信？）"
    pause 1.5
    nohu_toi "结果你就来到了这里？"
    pause 1.5

    # ---- 乌鸦（照原作 L259–L265）----
    kazuki "来到村庄之前，我就受到乌鸦的攻击。"
    pause 1.2
    nohu_toi "每天到了那段时间……"
    pause 1.2
    nohu_toi "如果没有那些乌鸦，这里就是很平静的地方了。"
    pause 2.0
    kazuki "……我想也是。"
    pause 1.5
    "（纸门开着一道缝。外面的草地像水墨画。）"
    pause 1.5

    # ---- 旅行（照原作 L267–L271）----
    nohu_toi "旅行啊……旅行快乐吗？"
    pause 1.5
    kazuki "有时候很快乐，但是也有不快乐、甚至悲伤的时刻。总而言之，我只是独自一人在旅行。"
    pause 2.0
    nohu_toi "是吗。"
    pause 1.5

    # ---- 村名（照原作 L273–L289）----
    kazuki "这座村庄叫什么名字？"
    pause 1.5
    nohu_toi "名字？这座村庄没有名字。"
    pause 2.0
    "（他摇了摇头。）"
    pause 1.2
    "（隔了一会儿，他又补了一句。）"
    pause 1.5
    nohu_toi "不过，这里以前似乎被称作野户。"
    pause 2.5
    "（野户。）"
    pause 2.0
    "（这两个字写在弟弟留下的那张纸条上。）"
    pause 2.0
    "（我找了三个礼拜。）"
    pause 2.0
    nohu_toi "现在已经没有人这样称呼了。"
    pause 1.5
    "（名字是为了和别的东西分开才取的。）"
    pause 1.2
    "（而这座村子，和外面没有来往。）"
    pause 2.0
    "（地图上没有野户。）"
    pause 1.5
    "（只有纠缠在一起的等高线，和涂成褐色的山。）"
    pause 1.5
    "（我也曾经怀疑，这种地方怎么会有村子。）"
    pause 2.0
    "（现在我站在这里了。）"
    pause 2.0

    # ---- 眼神（照原作 L291–L317）----
    nohu_toi "早餐已经准备好了。你起得来吗？"
    pause 1.5
    "（我带着歉意摇了摇头。）"
    pause 1.2
    "（我还有很多事想问。）"
    pause 1.2
    "（可是我不能让人起疑。）"
    pause 1.5
    "（何况，我早就知道这座村子存在。）"
    pause 2.0
    nohu_toi "那么我就叫冬日替你送过来吧。"
    pause 1.5
    "（他站起来，走到走廊上。）"
    pause 1.2
    nohu_toi "香月，你是从什么时候开始拥有像这样的眼神？"
    pause 2.0
    kazuki "眼神……？我不了解……我的眼神怎么了？"
    pause 1.5
    nohu_toi "不。我只是觉得你的眼神很不错。"
    pause 2.0
    "（他微微笑了一下，把纸门关上了。）"
    pause 1.5
    "（——眼神很不错？）"
    pause 2.0
    "（我竖着耳朵听着。）"
    pause 1.5
    "（有一阵琴声。平和的。）"
    pause 1.5
    "（突然断了。）"
    pause 2.5

    # ---- 午后 · 缘侧（照原作 L321–L337）----
    scene bg_nohu_senbon_veranda with fade
    $ play_bg("nohu_ch0001_senbon_veranda")
    pause 1.2
    "（过了中午，身上的痛松了不少。）"
    pause 1.2
    "（榻榻米上的影子在往外招手。）"
    pause 1.5
    "（我披上那件红衬衫，爬起来，拉开了纸门。）"
    pause 1.5
    "（风迎面吹过来。）"
    pause 1.5
    scene cg_nohu_courtyard_view with dissolve
    $ play_bg("nohu_ch0001_courtyard_view")
    $ unlock_cg("cg_nohu_courtyard_view")  # [2026-10-23 补解锁] 首屏点补 unlock（此前有上屏零解锁）
    pause 1.5
    "（这栋房子建在高的地方。）"
    pause 1.2
    "（隔着草地，是农家的稻草屋顶和田。）"
    pause 1.2
    "（一条小河从旁边过去。对岸是水田。）"
    pause 1.5
    "（夏末的太阳把这些东西照得很清楚。）"
    pause 2.0
    "（这里没有柏油路。）"
    pause 1.2
    "（没有汽车。没有一排一排的楼房。）"
    pause 1.5
    "（我站在那儿看了一会儿。）"
    pause 2.0
    "（弟弟在这里住过半年。）"
    pause 1.5
    "（他大概也是被这里留住的。）"
    pause 2.0
    "（那他为什么还要回家？）"
    pause 2.5

    # ---- 蝉子登场（照原作 L341–L359）----
    scene bg_nohu_senbon_veranda with dissolve
    pause 1.2
    "（有个人横穿过院子。）"
    pause 1.2
    show expression spr_fit_alpha("spr_nohu_semiko_01_ne") as spr_semiko at sprite_center with dissolve
    pause 1.2
    "（是个十七八岁的女孩。脸很白，牙齿很白。）"
    pause 1.2
    "（穿着一件淡红和青竹色渐层的和服。木屐是暗红的。）"
    pause 1.5
    scene cg_nohu_semiko_rabbit with dissolve
    $ unlock_cg("cg_nohu_semiko_rabbit")  # [2026-10-23 补解锁] 首屏点补 unlock（此前有上屏零解锁）
    pause 1.5
    "（她怀里抱着一只小白兔。）"
    pause 1.2
    "（兔子的耳朵是粉的。）"
    pause 1.5
    show expression spr_fit_alpha("spr_nohu_semiko_01_ne") as spr_semiko at sprite_center with dissolve
    pause 1.2
    nohu_semiko "你就是爸爸说的外人吧。"
    pause 1.5
    "（她说自己叫蝉子。）"
    pause 1.5
    nohu_semiko "你叫什么名字？"
    pause 1.2
    kazuki "香月实朝。"
    pause 1.2
    nohu_semiko "你叫香月实朝？"
    pause 1.5
    "（她觉得这个名字很有趣，抱着兔子笑了起来。）"
    pause 1.5

    # ---- 古琴（照原作 L361–L391）----
    kazuki "呃，蝉子，你是这家人的女儿吗？"
    pause 1.2
    nohu_semiko "对呀。"
    pause 1.2
    kazuki "刚刚弹古琴的也是你吗？"
    pause 1.2
    nohu_semiko "嗯。"
    pause 1.2
    kazuki "你弹得很好。"
    pause 1.2
    nohu_semiko "谢谢。不过其实我弹得不怎么好。妈妈常因此骂我。"
    pause 1.5
    nohu_semiko "而且我不太喜欢那种神经质的东西……"
    pause 1.5
    kazuki "我觉得古琴很适合你呀。"
    pause 1.5
    nohu_semiko "是吗？"
    pause 1.2
    "（她皱着细细的眉毛。）"
    pause 1.2
    nohu_semiko "爸爸老是说，都已经十八岁了，怎么可以连古琴都弹不好。所以我才勉强练习的。"
    pause 2.0
    "（这个家在这种地方有这么大的宅子。）"
    pause 1.2
    "（看样子是有地位的人家。）"
    pause 1.5
    "（从这儿往下看，果然是一排排小一些的民房。）"
    pause 1.5
    nohu_semiko "与其做这种事，我倒宁愿和大家在一起玩，一定会快乐上好几十倍。"
    pause 1.5
    kazuki "每个人都会这么想，但事情往往不能如愿。"
    pause 2.0
    nohu_semiko "这种事我也知道。所以我才在练习呀。你怎么跟爸爸说同样的话。"
    pause 2.0
    "（她赌气地踢开脚边的一块石头。）"
    pause 1.2
    "（小石头滚到草地边上。）"
    pause 1.5
    kazuki "看来你真的很讨厌练琴。"
    pause 2.0
    "（我小时候被逼着上过珠算课。）"
    pause 1.2
    "（一周五天，放学之后也不能玩。）"
    pause 1.2
    "（乘、除、心算，一直拨算盘的珠子。）"
    pause 1.5
    "（别的同学都在外面跑。）"
    pause 1.2
    "（我只能骑着车去上课。）"
    pause 1.5
    "（那时候我也想过，学这个到底有什么用。）"
    pause 1.5
    "（所以我多少明白她的心情。）"
    pause 2.0
    nohu_semiko "那当然了。我真不懂妈妈怎么会喜欢那种东西。"
    pause 1.5
    nohu_semiko "对了，香月先生。"
    pause 1.2
    kazuki "嗯？"
    pause 1.2
    nohu_semiko "你一直都在旅行？那不是很快乐吗？都不用上课。"
    pause 1.5
    kazuki "你也想当旅人？"
    pause 1.2
    nohu_semiko "也不是。我只是觉得那会很快乐。"
    pause 1.2
    kazuki "没这回事。"
    pause 1.2
    nohu_semiko "为什么？"
    pause 2.0
    "（我正在想该怎么回答。）"
    pause 1.2
    "（怀里那只白兔等不住了，一下跳到地上。）"
    pause 1.5
    nohu_semiko "啊，帝加！"
    pause 1.5
    "（她弯下腰去追。）"
    pause 1.2

    # ---- 冬日把她叫回去（照原作 L423–L437）----
    show expression spr_fit_alpha("spr_nohu_fuyuko_01") as spr_fuyuko at sprite_left with dissolve  # [图位 2026-10-22 接线·冬日]
    nohu_fuyuko "蝉子！"
    pause 1.5
    "（隔壁第二间屋子里，冬日探出脸来。）"
    pause 1.2
    show expression spr_fit_alpha("spr_nohu_semiko_01") as spr_semiko at sprite_center
    pause 1.2
    nohu_fuyuko "我听到琴声停下来就过来看，结果你果然跑出来了。"
    pause 1.5
    nohu_fuyuko "你这孩子只要没有人管，就会想要偷懒。今天你得一直练到傍晚才行，不是吗？"
    pause 2.0
    nohu_semiko "我知道。我只是想休息一下嘛。"
    pause 1.5
    nohu_fuyuko "你应该已经休息够了吧？快进来吧。这女孩就是没有耐心！"
    pause 1.5
    "（她看了我一眼，不好意思地点了点头，就消失在纸门后面。）"
    pause 1.5
    nohu_semiko "我知道啦。"
    pause 1.2
    "（她对着纸门大声回答。）"
    pause 1.2
    nohu_semiko "对了，香月先生，可不可以麻烦你帮我找帝加？"
    pause 1.5
    kazuki "好好好。"
    pause 1.5
    "（她走了。）"
    pause 1.2
    "（这位大小姐，一点也不体谅病人。）"
    pause 2.0

    # ---- 帝加（照原作 L445–L451）----
    hide spr_semiko with dissolve
    pause 1.0
    nohu_semiko "喂～～帝加！"
    pause 2.0
    "（她走之后，我朝着院子喊了一声。）"
    pause 1.5
    # [2026-10-23 批CG39 接线] CG-67
    scene cg_nohu_toi_pink_ears with dissolve
    $ unlock_cg("cg_nohu_toi_pink_ears")
    "（草丛动了一下。）"
    pause 1.2
    "（一对粉色的耳朵竖起来。）"
    pause 1.5
    "（它就蹲在她刚才踢开的那块石头旁边。）"
    pause 2.5
    "（古琴的声音又传了过来。）"
    pause 2.5

    # ---- 交回探索循环 ----
    $ nohu_gain("N02")
    $ nohu_gain("N03")
    $ nohu_gain("N01")
    $ renpy.notify("（记在手帐上。）")
    pause 1.5
    "（我暂时留了下来。他们给了我一间空屋。）"
    pause 1.5
    "（趁着白天，我该四处走走。）"
    pause 2.0

    # 🔴 施工图 §4.2：本章段收束 ⇒ 交回探索循环。下一章（第二章）⛔ 不再由本章
    #   `jump` 进入，而是**玩家在地图上走过一个时段之后**，由
    #   `nohu_advance_time()` 按「日到」触发（表＝`data/nohu_chapters.rpy`）。
    #   本行同时把 `wake`（第 1 日早 · day_exact）登记为已播，⛔ 防重播。
    $ nohu_chapter_close("ch00-01")
    jump nohu_loop


# ===========================================================================
# 角色定义（《鸦》DLC 专属；⛔ 不改 characters.rpy 的主线 21 人表）
# ---------------------------------------------------------------------------
# ⚠️ `nohu_toi` 定义在 script/nohu_ending_main.rpy 文件尾（本 DLC 既有）。
#    本文件只补本批新登场的两人；配色沿用既有色卡档，⛔ 不新建色卡条目。
# ===========================================================================
## 冬日：千本头仪的妻子。说话慢、音调特别、牙齿染黑（原作 L179–L183）。
define nohu_fuyuko = Character("冬日", who_color="#B8A890", namebox_style="namebox_shiizuki", what_slow_cps=20)
## 蝉子：千本家的女儿，十七八岁，怀里抱着白兔帝加（原作 L341–L351）。
define nohu_semiko = Character("蝉子", who_color="#E8B8C0", namebox_style="namebox_marie")
