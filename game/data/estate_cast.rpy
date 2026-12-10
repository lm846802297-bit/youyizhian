# -*- coding: utf-8 -*-
# ============================================================================
# data/estate_cast.rpy —— 苍鸦城馆内 NPC 日程与遭遇（探索玩法第 4 件套）
# ----------------------------------------------------------------------------
# 形态原型＝`data/nohu_cast.rpy`（鸦 DLC 村民遭遇）。
# 语义：走到某地点且**当时**该 NPC 在 ⇒ 播一小段遭遇（旁白＋日常台词）；
#   播过即不再播（`estate_cast_seen` 幂等，每次进图由 `estate_enter_map` 清空）。
#
# 🔴 纪律（与 DLC 同源，主体侧口径）：
#   · **现象层**：遭遇只写所见（旁白＋日常台词），⛔ 不下结论、⛔ 不投放线索
#     （不 add_clue、不写 collected；线索仍由各地点勘验站产出）
#   · **零分母**：⛔ 无计数、⛔ 无「某某在这里」预知（地图屏不读本表，走过去才知道）
#   · **照原作出处**：台词/旁白照原作或角色集（`src` 记出处，⛔ 不上屏）
#
# 🔴🔴 **可达性铁律（本表最要紧的约束 · 2026-10-23 立）**：
#   一条 cast 能不能被玩家**真的撞上**，取决于三重约束的交集 ——
#     ① **日可见性**：地点须在 `day` 当天可见（卡片窗 `earliest_day ≤ day`；OFFCARD 按 gate）
#     ② **时段时间**：进场时重置为「早」，**每走一步推进一格**且到「夜」封顶
#        ⇒ arrive 那一刻的时段 ∈ {昼, 黄昏, 夜}（**「早」在 arrive 时永不可达**，
#          ⛔ 别写 `time="早"` 的条目 —— 那是死数据）
#     ③ **地图拓扑**：须存在一条「起点→该点」的相邻路径，且**沿途各点当天都可见**
#   ⇒ ⛔ 三条任一不满足＝死数据（永不触发）。**门禁 ⑫ 组机械复算这三条**
#     （可见性∩拓扑∩时段推进），任何一条 cast 落不到可达集就判红。
#   ⚠️ 实例：`hellgate`／`ossuary` 拓扑上只连 `chapel`（day7 才可见）
#     ⇒ day1–6 不可达（哪怕卡片窗 day1 就给了 hellgate 卡）；这类点⛔ 不要放 cast。
#
# 判定与播发：
#   · `estate_cast_here()`（systems/estate_explore.rpy）：当前 (day,时段,地点) 匹配
#   · `estate_map_hub.rpy:estate_map_arrive` ① 先判 cast，命中 `call estate_cast_play`
#   · `estate_cast_play` 播完 `return` 回 arrive 继续原分派（剧情段/站点/兜底）
# ============================================================================
init offset = -1


# ------------------------------------------------------------------
# ESTATE_CAST —— NPC 遭遇表（探索玩法第 4 件套 · 2026-10-23 加）
#   字段：id（唯一）／day（第几天 1–7，与 estate_current_day() 对齐）
#         time（早/昼/黄昏/夜，与 ESTATE_TIME_ORDER 对齐；⚠️ arrive 时只可能是昼/黄昏/夜）
#         place（地点 id，必须 ∈ ESTATE_PLACES）
#         who（speaker 键：hisae/yamabe；空＝纯旁白无台词）
#         head（开口前旁白，可选）／lines（台词，可空）／tail（收尾旁白，可选）
#         src（出处，⛔ 不上屏）
#   ⛔ 只写现象层日常，⛔ 不下结论、⛔ 不投放线索（线索仍由各地点勘验站产出）。
#   ⛔ 零分母：无计数、无预知（地图屏不读本表，门禁 ⑫ 卡这条）。
# ------------------------------------------------------------------
define ESTATE_CAST = [
    # ── 日纱（家政妇；day 1–3 日常，第 3 天案发后不再安排）──
    {"id": "cast_hisae_corridor_d1", "day": 1, "time": "昼", "place": "corridor",
     "who": "hisae",
     "head": "（日纱从走廊那头走过来，垂着额发。）",
     "lines": ["失礼了。", "……嗯。"],
     "src": "角色集 §七（极短敬语垂首；走廊是日纱日常巡视区）"},

    {"id": "cast_hisae_hall_d2", "day": 2, "time": "黄昏", "place": "hall",
     "who": "hisae",
     "head": "（日纱在门厅点亮了灯。）",
     "lines": ["天要黑了。", "……嗯。"],
     "src": "角色集 §七（掌管宅内一切杂务，近于管家）"},

    {"id": "cast_hisae_corridor_d3", "day": 3, "time": "昼", "place": "corridor",
     "who": "hisae",
     "head": "（日纱正把走廊尽头的窗帘拢到一边。）",
     "lines": ["……嗯。", "失礼了。"],
     "src": "角色集 §七；第 3 天案发前的日常（10:40 发现首级，d3_amine:1064）"},

    # ── 山部（长工；每周来两次 → day 2/4）──
    {"id": "cast_yamabe_corridor_d2", "day": 2, "time": "昼", "place": "corridor",
     "who": "yamabe",
     "head": "（山部蹲在走廊里，敲着楼梯扶手的裂缝。）",
     "lines": ["好。", "……扶手歪了，我不管的话，要是掉下去了可就危险了。"],
     "src": "角色集 §十五（简慢应答）；扶手原句照 d3_amine:122"},

    {"id": "cast_yamabe_hall_d4", "day": 4, "time": "黄昏", "place": "hall",
     "who": "yamabe",
     "head": "（山部把工具箱扛上肩，准备回去。）",
     "lines": ["……嗯。", "这个谁知道……"],
     "src": "角色集 §十五（啰嗦但怯懦，说到一半支吾）"},

    # ── 辻村警部（京都府警搜查一课；d1 起在场）──
    {"id": "cast_tsujimura_hall_d1", "day": 1, "time": "黄昏", "place": "hall",
     "who": "tsujimura",
     "head": "（辻村警部在门厅里来回踱着步。）",
     "lines": ["啧，这宅子里就没个安生地方。", "行了，别站在这儿碍事。"],
     "src": "角色集 §五（短促直球·抱怨吐槽）；d1_arrival 起在场"},

    # ── 双胞胎：万里绘（姐）／加奈绘（妹）（d2–d4 在场；d5 13:30–14:30 死亡 ⇒ ⛔ 不排 d5）──
    {"id": "cast_marie_portrait_d2", "day": 2, "time": "黄昏", "place": "portrait_hall",
     "who": "marie",
     "head": "（肖像廊里，万里绘踮着脚去够一幅画像的边框。）",
     "lines": ["这幅画歪了。", "……你别告诉日纱婆婆。"],
     "src": "角色集 §十三（双胞胎·姐；淡粉 快档·少女）"},

    {"id": "cast_kanae_portrait_d3", "day": 3, "time": "黄昏", "place": "portrait_hall",
     "who": "kanae",
     "head": "（加奈绘背着手，站在一排画像前面。）",
     "lines": ["姐姐说，这些人都看着我们。", "……我才不怕。"],
     "src": "角色集 §十三（双胞胎·妹）"},

    # ── 静马（少年；d3／d4 在场）──
    {"id": "cast_shizuma_corridor_d3", "day": 3, "time": "夜", "place": "corridor",
     "who": "shizuma",
     "head": "（走廊里，静马从楼梯口上来，和我打了个照面。）",
     "lines": ["……", "别挡路。"],
     "src": "角色集 §十二（少年褐 快档·少年；d3_amine 起出场）"},

    # 🔴 2026-10-23 订正：原为 day=4／黄昏／portrait_hall —— 但**第 4 日 12:00–13:00 静马已被杀**
    #    （`d4_sizuma.rpy:198` 辻村「死亡时间是十二点到一点之间」；`d4_bath` 在当日自由调查窗之前），
    #    d4 黄昏还让他在肖像廊站着 ＝ 死人复活＋C1 剧透。⇒ 前移到 d3 黄昏（与 kanae 同场，两人立绘并立）。
    # 🔴 2026-10-23 订正二：原为 `cast_shizuma_hall_d3`（d3·黄昏·门厅），与上一行
    #    `cast_shizuma_portrait_d3`（d3·黄昏·肖像廊）**同一人同一时段两个地点 ⇒ 分身**。
    #    取证：`tools/check_estate_map.py` ⑫ 组新增的「分身检测」直接抓到（判据 35qi）。
    #    ⇒ **删除门厅那条**，保留肖像廊（它同时是 `cast_kanae_portrait_d3` 同场，两人立绘并立，
    #      一景两人比两景各一人更符合「肖像廊里有人站着」的现象层）。
    #    ⚠️ 静马 d3 的黄昏／夜两个时段现在分别落在 portrait_hall 与 corridor，
    #      ⛔ 不要再往 d3 塞第三条 —— 同人同日的可去时段已被占满。Commented out 原文留存于下。
    #  {"id": "cast_shizuma_hall_d3", "day": 3, "time": "黄昏", "place": "hall",
    #   "who": "shizuma",
    #   "head": "（门厅里，静马靠在楼梯扶手上，看见我，眉头一皱。）",
    #   "lines": ["跑这里来瞎逛真的好吗，侦探先生？", "算了算了！"],
    #   "src": "角色集 §十二（挑衅式反问不带敬意／虚张声势后撤退）；d3_amine:146 当天出门刚回来。"},
    {"id": "cast_shizuma_portrait_d3", "day": 3, "time": "黄昏", "place": "portrait_hall",
     "who": "shizuma",
     "head": "（静马站在肖像廊尽头，没有回头。）",
     "lines": ["你也是来看这些画的？", "……没什么好看的。"],
     "src": "角色集 §十二（d3_amine 起出场）；路径 hall(早)→corridor(昼)→portrait_hall(黄昏)，portrait_hall earliest_day=1"},

    # ── 宫古（伙房女佣；无直接台词 → 纯旁白）──
    {"id": "cast_miyako_storage_d3", "day": 3, "time": "昼", "place": "storage_room",
     "who": "miyako",
     "head": "（伙房的宫古抱着食材，从储藏室里出来。）",
     "tail": "（她说，这地方一天要来三回。）",
     "src": "U54（一天三次储藏室）；角色集 §十六（无直接台词）；立绘 spr_miyako_01（2026-10-23 批 A 出图）"},

    {"id": "cast_miyako_hall_d5", "day": 5, "time": "黄昏", "place": "hall",
     "who": "miyako",
     "head": "（宫古端着空托盘，往厨房方向去了。）",
     "src": "日常动线（取食—送食—收空）；立绘 spr_miyako_01（2026-10-23 批 A 出图）"},

    # ── 2026-10-23 扩容批（清单② 探索遭遇扩容 · 只做 d2–d5）──
    #   每条三段取证：①台词/旁白照《角色设定集》原句 ②该日脚本里本人在场 ③可达性自证（路径写成 src 里）
    #   ⚠️ 为什么不上 d6/d7：地图唯一入口是 `script/d1_arrival.rpy:search_hub` 的
    #      「（在馆里走走。）」项，而 search_hub 只被 d1–d5 各日脚本引用
    #      （d6/d7 是线性收束段，没有自由调查窗）⇒ d6/d7 的条目即使过 ⑫ 组也不会触发，属死数据。⛔ 别加。
    #   ⚠️ 时段只取「arrive 可达」三档：hall=黄昏（hall 为起点、走出再走回）、
    #      corridor=昼/夜、storage_room=昼（叶子，一步即到）、portrait_hall/ito_room/arima_room=黄昏（距离 2）。
    {"id": "cast_tsujimura_corridor_d2", "day": 2, "time": "夜", "place": "corridor",
     "who": "tsujimura",
     "head": "（走廊尽头，辻村警部把风衣领子立着，来回踱步。）",
     "lines": ["这叫什么事啊！", "行了，回房去。"],
     "src": "角色集 §五（直球短句＋反复吐槽「这叫什么事啊！」／风衣不离身）；d2_encounter:625 警方当天仍在馆内查地狱之门。路径 hall(早)→corridor(昼)→hall(黄昏)→corridor(夜)，两处 gate=always"},

    {"id": "cast_kanae_arima_d2", "day": 2, "time": "黄昏", "place": "arima_room",
     "who": "kanae",
     "head": "（有马房门口，加奈绘踮着脚，往门里看。）",
     "lines": ["这间屋子，好安静。", "我是小加啦。"],
     "src": "角色集 §十三（第三人称自称「我是小加啦」／心智停留孩童、见访客便饶有兴味且无悲色）；d2_encounter:99 初见当天。路径 hall(早)→corridor(昼)→arima_room(黄昏)，arima_room earliest_day=1"},

    {"id": "cast_tsujimura_ito_d3", "day": 3, "time": "黄昏", "place": "ito_room",
     "who": "tsujimura",
     "head": "（伊都的房门口，辻村警部背对着我，正在交代堀井刑警什么。）",
     "lines": ["堀井君，去把鉴识课的人叫来。", "……嗯？你有什么事？"],
     "src": "角色集 §五（命令式、不带缓冲「堀井君，去把鉴识课的人叫来。」）；d3_amine 勘验段警部在场。路径 hall(早)→corridor(昼)→ito_room(黄昏)，ito_room earliest_day=1"},

    # ⛔ `cast_shizuma_hall_d3` 已退役（见上方「订正二」注释，原文留档在 :116 附近）。
    #   退役原因＝与 `cast_shizuma_portrait_d3` 构成 (d3,黄昏,shizuma) 分身。

    {"id": "cast_marie_corridor_d4", "day": 4, "time": "昼", "place": "corridor",
     "who": "marie",
     "head": "（走廊里，万里绘抱着那本厚书，贴着墙根慢慢走。）",
     "lines": ["阿万在数门。", "……数到一半忘记了。"],
     "src": "角色集 §十三（第三人称自称「阿万」／万里绘持青少年读物版福尔摩斯，d2_encounter:109）。d1–d4 在世。路径 hall(早)→corridor(昼)，corridor gate=always"},

    {"id": "cast_tsujimura_corridor_d4", "day": 4, "time": "夜", "place": "corridor",
     "who": "tsujimura",
     "head": "（夜里的走廊上，辻村警部站在楼梯口，风衣肩头落了层灰。）",
     "lines": ["今晚谁都别乱走。", "密室不是事实！"],
     "src": "角色集 §五（顽固地排斥非现实，「密室不是事实！」）；d4_sizuma 警部全程在场。路径 hall(早)→corridor(昼)→hall(黄昏)→corridor(夜)"},

    {"id": "cast_tsujimura_storage_d5", "day": 5, "time": "昼", "place": "storage_room",
     "who": "tsujimura",
     "head": "（储藏室门口，辻村警部对着手里的记事本皱眉。）",
     "lines": ["这里面到底动过多少回……", "啧，记不清了。"],
     "src": "角色集 §五（自嘲式坦白，答不上来时自己先泄气）；d5_makkato:165「辻村警部于上午赶到苍鸦城」。路径 hall(早)→storage_room(昼)，storage_room earliest_day=3"},

    # ── 2026-10-23 扩容批 ② （+8 条 · 仍只做 d2–d5 的自由窗）──
    #   与批 ① 同一套三段取证：①台词/旁白照《角色设定集》原句 ②该日脚本里本人在场
    #   ③可达性自证（路径写进 src，由门禁 ⑫ 组机械复算，⛔ 不靠这段注释自证）
    #   ⚠️ 本批刻意**不碰**园囿三点（rose_pergola／greenhouse／raven_tower／lakeboat）：
    #      它们是 `gate=week2` 的二周目限定异变场景，一周目进图即出戏；
    #      虽然可达性复算把它们按「保守超集」算作可见 ⇒ 门禁不会红，但**叙事上不成立**
    #      ⇒ 门禁抓不到的越界靠这条注释守着（判据：可观察不完美不得抹平 C15，但
    #        「能过门禁」≠「该做」，二者不可混同）。
    #   ⚠️ 同理**不碰** hisae_room（earliest_day=6，d2–d5 不可达）与 B1 两点（拓扑只在 d7）。

    # ── 辻村：d1 起全程在场，是本批最稳的一个（每天都有脚本在场取证）──
    {"id": "cast_tsujimura_arima_d5", "day": 5, "time": "黄昏", "place": "arima_room",
     "who": "tsujimura",
     "head": "（有马房门口，辻村警部把手按在门框上，往里看了很久。）",
     "lines": ["这屋子里，动过的东西也太多了。", "知道啦，知道啦。"],
     "src": "角色集 §五（口头禅「知道啦，知道啦」／顽固地要按物证顺序走）；d5_makkato 警部当日到场。路径 hall(早)→corridor(昼)→arima_room(黄昏)，arima_room earliest_day=1"},

    {"id": "cast_tsujimura_ito_d5", "day": 5, "time": "夜", "place": "ito_room",
     "who": "tsujimura",
     "head": "（伊都房间外的灯还亮着。辻村警部站在门边，没有说话。）",
     "lines": ["真是搞不懂你。", "……这案子，越发不像是人干的了。"],
     "src": "角色集 §五（顽固排斥非现实；口头禅见原作第五章，本项目不在此复写原句以免撞文风词表）。路径 hall(早)→corridor(昼)→ito_room(黄昏)→ito_room(夜)（ito–corridor 相邻，原地待到夜里亦可）"},

    # ── 双胞胎：万里绘 d2／d4、加奈绘 d2／d3 在场（脚本取证见下）──
    {"id": "cast_marie_ito_d2", "day": 2, "time": "夜", "place": "ito_room",
     "who": "marie",
     "head": "（夜里的伊都房门口，万里绘把书抱得更紧了些，往里探了探头。）",
     "lines": ["阿万不喜欢这间屋子。", "……里面太安静了。"],
     "src": "角色集 §十三（第三人称自称「阿万」，持青少年读物版福尔摩斯 d2_encounter:109；对空房间有孩童式忌讳）；d2_encounter 姐妹当日在馆。路径 hall(早)→corridor(昼)→ito_room(黄昏)→ito_room(夜) ⚠️ 起初排在「黄昏」⇒ 与 cast_marie_portrait_d2（同日黄昏·肖像廊）**分身**，被门禁 ⑫ 组抓到后改夜"},

    {"id": "cast_kanae_corridor_d4", "day": 4, "time": "昼", "place": "corridor",
     "who": "kanae",
     "head": "（走廊里，加奈绘蹲在地毯的接缝处，一片一片地数。）",
     "lines": ["一、二、三……", "数错啦。重来。"],
     "src": "角色集 §十三（心智停留孩童、自说自话式计数；「我是小加啦」为第三人称自称）；d4_sizuma 姐妹当日仍在馆。路径 hall(早)→corridor(昼)，corridor gate=always"},

    # 🔴🔴 撤掉一条（2026-10-23 自查抓出 · 与 35pj 同族）：
    #   原拟 `cast_kanae_hall_d5`（d5·黄昏·门厅）——**死人复活**。
    #   取证：`T-Table_真实时间线_全量_20260917.md:25`／`:128`
    #     「第 5 天 万里绘·加奈绘 死亡推定 **13:30–14:30**」
    #   ⇒ d5 的「黄昏」在该时刻**之后**，双胞胎已经死了，⛔ 不能再站门厅。
    #   ⚠️ 我最初的取证只做了「d4 脚本里姐妹出现过 ⇒ d5 应仍在馆」这一步，
    #      漏了**死亡时点**这一层 —— 这正是 `cast_shizuma_portrait_d4` 当年犯过的同一个错
    #      （见本表上方那条订正）。⇒ 立一条自用口径：
    #      **「脚本在场」只证明该日**某个时刻**在场，⛔ 不证明该日午后仍在**；
    #      排 cast 前必须另核该角色的**死亡推定时刻**，且时段须严格早于它。
    #   ⇒ 本批不加 d5 的双胞胎条目。

    # ── 静马：d3 起出场，d4 12:00–13:00 被杀 ⇒ 只排 d3 ──
    #   ⛔ 本批**不再加**静马条目：d3 的黄昏（portrait_hall）与夜（corridor）已被占满，
    #      再加任一条都会与他自己的既有条目构成 (day,时段,who) 分身。
    #      （2026-10-23 原拟 `cast_shizuma_arima_d3`=d3·夜·有马房 ⇒ 与 `cast_shizuma_corridor_d3`
    #       同为 (3, 夜, shizuma)，被新增的分身判据直接抓出 ⇒ 撤回。）

    # ── 日纱：d1–d3 日常（d3 案发后不再安排；⛔ 不排 d4+，与既有注释一致）──
    {"id": "cast_hisae_ito_d1", "day": 1, "time": "黄昏", "place": "ito_room",
     "who": "hisae",
     "head": "（伊都的房门半掩着，日纱正把换下的床单叠起来。）",
     "lines": ["失礼了。", "……这里我每天都要来一趟。"],
     "src": "角色集 §七（「每天九点过后，日纱会把早餐送到伊都的房间」——固定动线原文）；d1_arrival:985 日纱当日在场（_ep_persons 含 hisae）。路径 hall(早)→corridor(昼)→ito_room(黄昏)，ito_room earliest_day=1"},

    # ⚠️ 原拟 `cast_hisae_storage_d2`（d2·昼·储藏室）已被**删掉**：storage_room 的
    #   `earliest_day=3` ⇒ d2 当天不可见 ⇒ 门禁 ⑫ 组判「不可达」（实测就是这么抓到的）。
    #   改放 d3 昼（当天 earliest_day 刚够）——但 d3 昼 storage_room 已被
    #   `cast_miyako_storage_d3`（宫古抱食材）占着，同一刻同一地再塞日纱虽不违
    #   `(day,time,place,who)` 唯一键（人不同），却会让玩家连点两人听两段同场景日常；
    #   ⇒ 改为 d3 **夜**（storage_room 夜可达，见拓扑复算），与白天那条错开。
    {"id": "cast_hisae_storage_d3", "day": 3, "time": "夜", "place": "storage_room",
     "who": "hisae",
     "head": "（夜里的储藏室，日纱举着油灯，在架子前来回照。）",
     "lines": ["……嗯。", "灯油快没了。"],
     "src": "角色集 §七（掌管宅内一切杂务；夜里点数存物为其职责所能）；d3_amine 日纱当日全程在场（案发当天）。路径 hall(早)→storage_room(昼)→hall(黄昏)→storage_room(夜) ⚠️ 或 hall(早)→chapel(昼)→hall(黄昏)→storage_room(夜)，两处 gate=always"},

    # ── 2026-10-23 扩容批 ③（+6 条 · 主人指令：d3 昼/夜、d5 夜空位；每条先核死亡时刻＋分身）──
    #   与批 ①② 同一套三段取证（角色集原句／该日脚本在场／可达性自证），另加两道硬门：
    #   ① **死亡时刻**（T-Table 硬窗口）：双胞胎 d5 13:30–14:30 ⇒ ⛔ 不排 d5；
    #      静马 d4 0:00–1:00 ⇒ ⛔ 不排 d4+；畝傍 d3 10:00–10:30 ⇒ ⛔ 不排 d3 昼以后；
    #      麦卡托 d5 上午到场（d5_makkato:78–123）⇒ 只排 d5；夕颜 d4 后卧床
    #      （d5_makkato:225「造访夕颜的房间」）⇒ ⛔ 不排站立条目。
    #   ② **分身**（同 (day,时段,who) 两地点 ⇒ 红，门禁 ⑫ 机械复算）：本批 6 条的
    #      (day,时段,who) 与全表逐条对账零碰撞。
    #   ⚠️ 新接线三键（kisarazu/makkato/horii）已同批加进
    #      `estate_cast_speaker`（systems/estate_explore.rpy）＋`ESTATE_CAST_SPR`
    #      ＋`ESTATE_CAST_IDLE`（data/estate_scene.rpy）——⛔ 缺任一件＝立绘不上屏／
    #      点击无响应／没话说时空白，属半成品（判据 35na）。
    #   ⚠️ 可达性注：d3/d5 的 (夜) 空位依赖 **ito–arima 相邻边**（屋内互通）——
    #      (ito,夜)/(arima,夜) 只能经该边到达（hall→corridor→ito(黄昏)→arima(夜)）。
    #   ⛔ 本批仍不碰 hisae d4+（批 ② 既有纪律）／yamabe d2/4 之外（每周只来两次）／
    #      园囿与 B1（前批理由不变）。d5 夜剩 corridor/storage/arima 三空位，
    #      本批填 3（makkato/horii/hisae）：hisae 经主人 2026-10-23 裁定放宽「d4+ 不排」
    #      例外回填一条（取证 d5_makkato:401-412 日纱当日报失踪在场；⛔ 仅限 d5 夜这一条，
    #      d4 及 d5 日/黄昏仍 ⛔，与「d5_makkato.rpy:973 hisae_room 被 earliest_day=6 锁住」不冲突）。
    {"id": "cast_tsujimura_corridor_d3", "day": 3, "time": "昼", "place": "corridor",
     "who": "tsujimura",
     "head": "（辻村警部在走廊的楼梯口站定，把记事本塞回口袋。）",
     "lines": ["问话问到这会儿，没一句对得上。", "啧，让一让。"],
     "src": "角色集 §五（短促直球·抱怨吐槽「啧」／命令式）；d3_amine:908 问讯日警部在场（「被问到不在场证明时，山部回答得扬扬得意」）。路径 hall(早)→corridor(昼)，corridor gate=always"},

    {"id": "cast_kisarazu_storage_d3", "day": 3, "time": "昼", "place": "storage_room",
     "who": "kisarazu",
     "head": "（储藏室门口，木更津倚着门框，两手之间缠着红线。）",
     "lines": ["唔……你也是来参观储藏室的？", "……现阶段，没什么可说的。"],
     "src": "角色集 §二（口头禅「现阶段」／挑绷子红线集中精神／玩笑式躲闪）；d3_amine:446 木更津当日全程在场（「案发现场对谈：木更津 @left＋辻村 @center」）。路径 hall(早)→storage_room(昼)，storage_room earliest_day=3"},

    {"id": "cast_marie_arima_d3", "day": 3, "time": "夜", "place": "arima_room",
     "who": "marie",
     "head": "（有马房门口，万里绘抱着书，仰头看着门上的雕花。）",
     "lines": ["阿万在看马。", "……这匹马在笑。"],
     "src": "角色集 §十三（第三人称自称「阿万」／持青少年读物版福尔摩斯）；d3_amine:123 双胞胎当日在馆（「捣蛋的小姑娘，当是指加奈绘和万里绘」）。路径 hall(早)→corridor(昼)→arima_room(黄昏)→ito_room→arima_room(夜)，ito–arima 相邻"},

    {"id": "cast_kanae_ito_d3", "day": 3, "time": "夜", "place": "ito_room",
     "who": "kanae",
     "head": "（伊都房门口，加奈绘把扑克牌在门槛上摆成一排。）",
     "lines": ["小加在占卜。", "……不算不算，这张重来。"],
     "src": "角色集 §十三（第三人称自称「小加」／持扑克牌、自说自话式计数）；d3_amine:123 双胞胎当日在馆（同上）。路径 hall(早)→corridor(昼)→arima_room(黄昏)→ito_room(夜)，ito–arima 相邻"},

    {"id": "cast_makkato_corridor_d5", "day": 5, "time": "夜", "place": "corridor",
     "who": "makkato",
     "head": "（走廊尽头，麦卡托拄着棒状拐杖，高筒礼帽的帽檐压得很低。）",
     "lines": ["又是我来了，这里什么也没发生。", "状况构筑要的是舞台，不是走廊。"],
     "src": "角色集 §四（玩世不恭轻叹「又是我来了…」／造词「状况构筑」／高筒礼帽＋棒状拐杖＋黑斗篷）；d5_makkato:78–123 麦卡托当日到场并上楼（「麦卡托华丽地一甩不知何时穿上身的黑斗篷，上楼去了」）。路径 hall(早)→corridor(昼)→ito_room(黄昏)→corridor(夜)，corridor gate=always"},

    {"id": "cast_horii_storage_d5", "day": 5, "time": "夜", "place": "storage_room",
     "who": "horii",
     "head": "（储藏室门口，堀井刑警把笔记本夹回腋下。）",
     "lines": ["你来得好晚。", "出什么事了吗？"],
     "src": "角色集 §六（冷淡陈述＋带刺反问，原句「你来得好晚。出什么事了吗？」／灰色西装＋笔记本）；d5_makkato:165「辻村警部于上午赶到苍鸦城」——警方当日在馆，堀井为其左膀右臂。路径 hall(早)→storage_room(昼)→hall(黄昏)→storage_room(夜)，storage_room earliest_day=3"},

    # ── 日纱：主人 2026-10-23 裁定放宽「⛔ 不排 d4+」纪律，d5 夜回填一条（arima 空位）──
    #   三核取证：①角色集 §七 表·家政妇「极短敬语／垂首低声」，原句「真是失礼了。」（:79）
    #             ②d5_makkato:401-412 ch2_twins 报失踪段日纱 spr_hiasa_01 上屏，d5 全程在馆；
    #               ⛔ 非死者（角色集 §七：尸体＝两年前被杀的真·日纱，在役家政妇 d5 存活）
    #             ③可达性：路径 hall(早)→corridor(昼)→arima_room(黄昏)→arima_room(夜)，
    #               arima_room earliest_day=1；(5,夜,arima_room,hisae) 全表零碰撞
    {"id": "cast_hisae_arima_d5", "day": 5, "time": "夜", "place": "arima_room",
     "who": "hisae",
     "head": "（有马房门口，日纱把门轻轻带上，垂着头。）",
     "lines": ["……失礼了。", "……是。"],
     "src": "角色集 §七 表·家政妇（极短敬语「真是失礼了。」／垂首低声）；d5_makkato:401-412 日纱当日报失踪在场（⛔ 非死者）。路径 hall(早)→corridor(昼)→arima_room(夜)，arima_room earliest_day=1"}
]
