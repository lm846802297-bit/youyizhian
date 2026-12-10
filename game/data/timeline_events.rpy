# ============================================================================
# data/timeline_events.rpy —— 时间表底表 day_events（P0-2 · 6.0-pre D1）
# ----------------------------------------------------------------------------
# ★ 定位：P0-2 时间表底表（手帐时间轴页**视图 B**）的数据源。与视图 A（现状
#   单页概要）并存——A 页签保留，B 是**视图内部子视图**，⛔ 不是新页签
#   （手帐当前已是四页签 H/R/U/timeline，见 systems/notebook.rpy:196）。
# ★ 规格源：docs/02_系统设计/P0-2_时间表底表与叠加注记_设计规格_20260929.md
#   §2.1（day_events）／§2.3（数据文件挂载点）。
# ★ 叠加注记不在本文件：走 data/timeline_annotations.rpy 的 overlay_annotation
#   （同一底表叠加「女仆出入」注记框模式，P0-3 §5.1 冻结结构）。
# ★ 字段纪律（§2.1）：
#     text        ≤30 字（避免挤占 UI 空间）
#     location    必须与 P0-3 §2.3 主宅邸平面图关键房间**一致命名**
#     clue_ref    可空（不是每条事件都挂线索）
#     layer_tag   phenomenon | U 两选一；⛔ dark 禁入底表（仅倒带系统用）
# ★ 本轮状态（6.0 主阶段 · 2026-09-30）：**d1–d8 全部填满**（共 **95 条事件**）。
#   · 房名契约 `MAP_ROOM_NAMES` **22 间**（1F 8 / 2F 11 / 宅外 3）已**先冻结再填**
#     （P0-2 §7.3 依赖铁律：底表 location 依赖平面图房间命名）。
#   · 时刻口径：明示时刻引原作（L447 九点过后／L785 上午十点／L1691 死亡推定
#     3:00–3:30／L2211 过 11 点／L3551 10:40／L3553-3561 12:10／L3673 9:50 等）；
#     其余按叙事顺序推定整点/半点，⛔ 仅用于排序定位，**不代表原作明示事实**。
#   · ⛔ 零剧透：底表＝**现象层**（玩家在场所见），不写凶手作案；
#     作案时刻只作为**注记**，由鉴识线索（H06）揭示后才亮起。
#   · ⏱ d7 时刻特殊：原作**未给任何分钟**，唯一锚点＝L8438「今天早上」；
#     按 T-Table §十二裁定2 建议①「维持相对表述、不发明分钟」精神，仅填
#     "早晨/午后"代表性刻度供排序，⛔ 不代表原作明示时刻。
#   · d8＝L4 陈词（原作第十章，改编段；时刻为改编推定）。
#   · ✅ 推理剧场 L1-L5 流联动审计已过（tools/_probe_p02_theater_linkage.py：
#       reveal_layer 全合法 + 27 线索全可取得 + 时序全自洽 28/28）——
#       原「剩余 1 天」收口（2026-10-01 复核）。
# ★ 消费方（已建）：screens/notebook_timeline_view_b.rpy（视图 B 组件，6.0-pre D2/D3/D4 验收）
# ============================================================================
init -1 python:

    # ────────────────────────────────────────────────────────────────────────────
    # 一、结构常量
    # ────────────────────────────────────────────────────────────────────────────

    DAY_RANGE = (1, 8)                 # 第 1-8 天

    # layer_tag 两档；dark 单独常量化以便报错文案可读
    EVENT_LAYER_TAGS = ("phenomenon", "U")
    EVENT_FORBIDDEN_LAYER = "dark"

    EVENT_TEXT_MAX = 30                # text 长度上限（§2.1）

    # ────────────────────────────────────────────────────────────────────────────
    # 一b、P0-3 §2.3 主宅邸平面图「房间命名契约」（6.0 主阶段 · 批次1 冻结）
    # ────────────────────────────────────────────────────────────────────────────
    # 🔴 依赖铁律（P0-2 §7.3）：底表内容填充**须**排在 P0-3 房名冻结之后——
    #    因为 `location` 字段依赖平面图房间命名。本常量＝该契约的代码化。
    # ⛔ 底表 location 只引用本集合内的名字；新房间**先冻结再填**（校验器强制）。
    # 值＝楼层（1/2）；来源 P0-3 §2.3 房间清单，角色身份以 characters.rpy 为准。
    # 🔴 查证注记（2026-09-30 冻结时实测；详见
    #    docs/03_质检与审计/P0-3房间清单与角色权威源冲突调查_20260930.md）：
    #    P0-3 §2.3 写「各女佣室（伊都/夕颜/香月/宫古）」——**4 个名字只有 1 个是女佣**。
    #    ·「伊都」＝ 今镜伊都＝**多侍摩长子（男·小个子老人）**＋**第一案死者**
    #      （第一日即被斩首、砍脚、套铁靴）⛔ 非女佣，甚至非女性（角色设定集 §521）。
    #    ·「夕颜」＝ 今镜夕颜＝**御诸的养女、静马之妹（非亲妹）**，二十岁出头，
    #      终与香月结婚 ⛔ 非女佣（角色设定集 §324 专门章节）。
    #    ·「香月」＝ kozuki 香月实朝＝**主人公/叙述者「我」** ⛔ 非女佣
    #      （角色设定集 §114；characters.rpy:45）。
    #    ·「宫古」＝ ✅ **唯一真正的女佣**（伙房女佣）──原作 L3561 明示「发现身体的是
    #      一个名叫宫古的伙房女佣」；畝傍躯体第一发现人（角色设定集 §527）。
    #      ⛔ 无 Character 对象：仅动作描写（尖叫）无台词，故未建 Character；
    #      但她是真实且关键角色（clues U54／solution_cards U2 多卡「一天三次」）。
    # ⇒ 佣人真实构成：日纱＝家政妇（近管家）+ 宫古＝女佣（原作 L3825「两人」印证）；
    #   山部民生＝长工（每周来两次，不住宅内）。故严格讲**女佣室只有宫古一人**。
    # ⇒ 「女佣室」这个分类对伊都/夕颜/香月均不成立。
    # **2026-09-30 主人裁定（按调查建议执行）**：
    #    ① 房名统一为「XX房间」——贴合原作"伊都的房间／有马的房间"叫法，与既有
    #       「有马房间／静马房间」一致（伊都室→伊都房间、夕颜室→夕颜房间、
    #       香月室→香月房间、宫古室→宫古房间）；
    #    ② 「地狱之门」**单列**为一间冻结房间（原作 L633＝独立屋子，自门厅左折可达故归 1F），
    #       并从「有马房间」注释中移除（它其实是**伊都**每晚去之处，非有马）；
    #    ③ 「伊都房间」d1 起即案发现场（伊都首日被斩首）——**仍可作 location**
    #       （d2-d8 搜查/调查进出会用到），但注释已标注"案发现场"性质供填表时注意；
    #    ④ P0-3 §2.3 规格文档本身的「女佣室」误分类与地狱之门归属，已同步回改（见该文档）。
    MAP_ROOM_NAMES = {
        # ── 1F（一楼）──
        "门厅":      1,   # 大厅/门厅；楼梯两侧甲胄——右侧甲胄无铁靴（L213/L217/L225）
        "楼梯平台":   1,   # 多侍摩与绢代肖像；多侍摩幅微妙歪斜，其后藏暗门（L8258/L8262-8266）
        "暗门入口":   1,   # 通往地下通道；⛔ 默认 S1，玩家已发现后才可标 S6
        "餐室":      1,   # 家族聚餐场景；供类型 C 坐席图配套
        "地狱之门":   1,   # ✅ 独立屋子（⛔ 非有马房间附属）——L633「左折通道尽头·'山'字左端」；
                           #   自**门厅**左折可达故归 1F；L627 畝傍：「说是'门'，其实是房间的名字」；
                           #   大理石门＋地狱受难图浮雕（罗丹风，实为 18 世纪俄罗斯雕刻家）；
                           #   **伊都**每晚来此「拜神」（§521，被畝傍讥）
        "中庭":      1,   # "コ"字形三边包围的庭院（L281）；从二楼走廊看不见（两侧均有房屋）；
                           #   雾绘读书的长凳所在（L2607）；归 1F 层面（露天庭院）
        "储藏室":    1,   # ✅ 明示一楼——L3549「在下面。一楼的储藏室里」／L3555「一楼食堂
                           #   对侧的房舍」；室温常年四五度、无窗、不上锁（L3557/L3563/L3565）；
                           #   d3 畝傍躯体现场（斩首于此）
        "走廊(1F)":  1,
        # ── 2F（二楼）──
        "会客室":    2,   # d1s04 起
        "有马房间":   2,   # 密室（L1431「上着锁」）；与伊都房间相邻（L1437，各二十帖以上）
        "日纱房":    2,   # 备用钥匙保管处（L8398 揭示）；日纱＝家政妇（近管家）
        "静马房间":   2,   # 畝傍叔父所居（L4883-4899）
        "伊都房间":   2,   # 今镜伊都＝多侍摩长子（**男**·小个子老人）＋**第一案死者**
                           #   （d1 即被斩首/砍脚/套铁靴）⛔ 非女佣，甚至非女性（§521）；
                           #   ⚠️ 自 d1 起为**案发现场**——d2-d8 仍可作 location（搜查/调查进出），
                           #   但填表时须注意其"封存/案发现场"性质（裁定③）
        "夕颜房间":   2,   # 今镜夕颜＝御诸的养女、静马之妹（非亲妹），终与香月结婚；
                           #   ⛔ 非女佣（§324 专门章节）
        "香月房间":   2,   # 主人公 kozuki 香月实朝＝叙述者「我」的客房；⛔ 非女佣（§114）
        "宫古房间":   2,   # ✅ 唯一真女佣（伙房女佣）——原作 L3561 明示；畝傍躯体第一发现人；
                           #   ⛔ 无 Character 对象（仅动作描写·尖叫，无台词，故未建）
        "畝傍房间":   2,   # 今镜畝傍的房间——L3479「位于走廊尽头」；⚠️ 楼层原作**未明示**，
                           #   按家族卧室层归 2F（推定；取得精确出处后按出处修订）
        "走廊(2F)":  2,
        # ── 宅外 / 非主宅邸平面图房间（值 0＝不在 1F/2F 平面图内）──
        "入殓所":    0,   # ⛔ **不在主宅邸内**——L5359「从苍鸦城的玄关到庭院边缘的入殓所，
                           #   不足一公里」；L5367「置棺室似乎是在地下」；
                           #   d4 开棺处（多侍摩石棺，头部亦被斩下）。值 0＝宅外·地下
        "湖":        0,   # 宅外湖——L5852「水面上漂浮着一艘小船」（船头写蓝色"2号"）；
                           #   d5 双胞胎死于**湖心小船**，船内残留血量＝当场斩首（L5978）
        "礼拜堂":     0,   # 宅外·塔后建筑——L4317「塔只是入口。塔后另有建筑…有一个礼拜堂」；
                           #   L7740「木更津站在礼拜堂的门前」；d7 菅彦被缚于俄罗斯十字架
        "麦卡托房间":  2,   # 麦卡托自室，**邻香月房间**——L5738「我的房间好像就在你隔壁」；
                           #   ⚠️ 楼层同香月房间口径：原作 L1889 客房实为三楼，
                           #   但 P0-3 平面图只规划 1F/2F，故挂 2F（待 3F 图时修订）
    }

    def _tl_room_known(name):
        """房间名是否已冻结（∈ MAP_ROOM_NAMES）。"""
        return isinstance(name, str) and name in MAP_ROOM_NAMES

    # ────────────────────────────────────────────────────────────────────────────
    # 二、空表（6.0 主阶段填充 d1-d8）
    # ────────────────────────────────────────────────────────────────────────────

    # {day:int → [event, ...]}；event 字段见 §2.1：
    #   {"time":"08:32", "text":"…", "location":"门厅",
    #    "characters":["伊都"], "clue_ref":"H_17", "layer_tag":"phenomenon"}
    # ⏱ 时刻口径（务必遵守，防止把推定伪装成原作事实）：
    #    · **明示时刻**＝原作正文直接给出的时刻，可直接引用：
    #        - 「每天**九点过后**，日纱会把早餐送到伊都的房间」→ 09:xx（L447）
    #        - 委托信「十二月二日**上午十点**来我住处」→ 10:00（L785）
    #        - 死亡推定「深夜**三点到三点三十分**」→ 03:00–03:30（L1691/L1831）
    #    · **推定时刻**＝原作只给叙事顺序（如"问讯→鉴识报告→晚餐"）而未给钟点，
    #      为填满 HH:MM 刻度按叙事顺序排在整点/半点。**仅用于底表排序与定位，
    #      ⛔ 不得视为原作明示事实**；后续若取得更精确出处，按出处修订。
    #    · 底表＝**现象层**（玩家在场所见所闻）。⛔ 不写入"凶手作案"等真相层内容
    #      （零剧透）；作案时刻只作为**注记**，由鉴识线索（H06）揭示后才亮起。
    DAY_EVENTS = {
        1: [
            # ── 上午：抵达与门厅 ──
            {"time": "10:00", "text": "香月与木更津抵达苍鸦城", "location": "门厅",
             "characters": ["香月实朝", "木更津悠也"], "layer_tag": "phenomenon"},
            # 明示：L785 委托信「十二月二日上午十点」
            {"time": "10:20", "text": "门厅两侧甲胄，右侧一座缺铁靴", "location": "门厅",
             "characters": ["香月实朝", "木更津悠也"], "clue_ref": "H17",
             "layer_tag": "phenomenon"},
            {"time": "10:30", "text": "家政妇日纱登场，垂额发遮眼", "location": "门厅",
             "characters": ["久保日纱"], "clue_ref": "H30", "layer_tag": "phenomenon"},
            {"time": "10:40", "text": "楼梯平台肖像画水平微歪", "location": "楼梯平台",
             "characters": ["香月实朝"], "clue_ref": "U07", "layer_tag": "U"},
            # ── 上午：伊都房间（第一现场）──
            {"time": "11:00", "text": "伊都房间：无头尸，双脚自踝切断套铁靴",
             "location": "伊都房间", "characters": ["今镜伊都", "香月实朝"],
             "clue_ref": "H01", "layer_tag": "phenomenon", "motif": "荷兰鞋之谜", "actor": "斩首＋铁靴（比拟第一环）"},
            {"time": "11:20", "text": "日纱称九点过后送早餐时发现尸体",
             "location": "伊都房间", "characters": ["久保日纱"], "layer_tag": "phenomenon"},
            # 明示：L447「每天九点过后，日纱会把早餐送到伊都的房间」
            {"time": "11:40", "text": "有马头颅挂于门厅衣帽架", "location": "门厅",
             "characters": ["今镜有马", "香月实朝"], "clue_ref": "H03",
             "layer_tag": "phenomenon"},
            # ── 中午：畝傍交锋与地狱之门 ──
            {"time": "12:00", "text": "畝傍登场，与木更津交锋", "location": "门厅",
             "characters": ["今镜畝傍", "木更津悠也"], "layer_tag": "phenomenon"},
            {"time": "12:30", "text": "菅彦带路，穿过通道前往地狱之门",
             "location": "走廊(1F)", "characters": ["今镜菅彦", "香月实朝"],
             "layer_tag": "phenomenon"},
            {"time": "13:00", "text": "地狱之门：大理石门与地狱受难图浮雕",
             "location": "地狱之门", "characters": ["香月实朝", "今镜菅彦"],
             "layer_tag": "phenomenon"},
            {"time": "13:20", "text": "地狱之门门扉上部有赤豆大贯穿小孔",
             "location": "地狱之门", "characters": ["香月实朝"], "clue_ref": "H18",
             "layer_tag": "phenomenon"},
            {"time": "13:40", "text": "密室内发现伊都的头", "location": "地狱之门",
             "characters": ["今镜伊都"], "clue_ref": "H02", "layer_tag": "phenomenon", "motif": "中国橘子之谜", "actor": "密室布置＋橘核路标"},
            {"time": "13:50", "text": "有马无头躯体，左手攥钥匙（惯用右手）",
             "location": "地狱之门", "characters": ["今镜有马"], "clue_ref": "H20",
             "layer_tag": "phenomenon"},
            # ── 下午：会客室 · 有马房间 · 日纱房 ──
            {"time": "14:00", "text": "会客室：警部报告伊都双脚在书桌抽屉",
             "location": "会客室", "characters": ["辻村警部"], "clue_ref": "H07",
             "layer_tag": "phenomenon"},
            {"time": "14:20", "text": "有马房间上锁；红饰钥匙取自尸体西装内袋",
             "location": "有马房间", "characters": ["今镜有马", "辻村警部"],
             "layer_tag": "phenomenon"},
            {"time": "15:00", "text": "日纱房保险柜：备用钥匙覆均匀薄灰",
             "location": "日纱房", "characters": ["久保日纱"], "clue_ref": "H21",
             "layer_tag": "phenomenon"},
            {"time": "15:30", "text": "三小时问讯开始，全员否认", "location": "会客室",
             "characters": ["辻村警部", "今镜畝傍"], "layer_tag": "phenomenon"},
            {"time": "17:00", "text": "鉴识报告：死亡推定深夜三点到三点半",
             "location": "会客室", "characters": ["辻村警部"], "clue_ref": "H06",
             "layer_tag": "phenomenon"},
            {"time": "17:20", "text": "切面检出活体反应，二人皆活体斩首",
             "location": "会客室", "characters": ["辻村警部"], "clue_ref": "H05",
             "layer_tag": "phenomenon"},
            # ── 傍晚：推理段与晚餐 ──
            {"time": "18:00", "text": "推理段：恐吓信与委托信同源", "location": "会客室",
             "characters": ["木更津悠也", "香月实朝"], "clue_ref": "R04",
             "layer_tag": "phenomenon"},
            {"time": "18:30", "text": "傍晚首次全家晚餐，七人出席，双胞胎缺席",
             "location": "餐室", "characters": ["久保日纱", "今镜夕颜"],
             "layer_tag": "phenomenon"},
        ],
        # ── d2＝无命案锚点日（T-Table §三）──
        2: [
            {"time": "11:00", "text": "香月醒来，已过十一点", "location": "香月房间",
             "characters": ["香月实朝"], "layer_tag": "phenomenon"},
            # 明示：L2211「醒来已过 11:00」
            {"time": "11:30", "text": "日纱送早饭；木更津一早返京", "location": "香月房间",
             "characters": ["久保日纱", "香月实朝"], "layer_tag": "phenomenon"},
            {"time": "12:00", "text": "楼梯平台：多侍摩与绢代肖像画", "location": "楼梯平台",
             "characters": ["香月实朝"], "layer_tag": "phenomenon"},
            {"time": "12:30", "text": "夕颜登场，黑丧服与眼镜", "location": "楼梯平台",
             "characters": ["今镜夕颜", "香月实朝"], "layer_tag": "phenomenon"},
            {"time": "13:00", "text": "结识双胞胎万里绘与加奈绘", "location": "走廊(2F)",
             "characters": ["今镜万里绘", "今镜加奈绘", "香月实朝"],
             "layer_tag": "phenomenon"},
            {"time": "14:00", "text": "雾绘坐在中庭长凳上读书", "location": "中庭",
             "characters": ["今镜雾绘"], "layer_tag": "phenomenon"},
            {"time": "14:30", "text": "与雾绘交谈：总觉得有什么东西很可怕",
             "location": "中庭", "characters": ["今镜雾绘", "香月实朝"],
             "layer_tag": "phenomenon"},
            {"time": "15:30", "text": "警方再搜地狱之门，确认无暗道", "location": "地狱之门",
             "characters": ["辻村警部", "香月实朝"], "clue_ref": "H19",
             "layer_tag": "phenomenon"},
            {"time": "16:00", "text": "因为这里是苍鸦城", "location": "地狱之门",
             "characters": ["今镜夕颜", "香月实朝"], "layer_tag": "phenomenon"},
            {"time": "17:00", "text": "伊都房间再搜：致河原町的未拆信封",
             "location": "伊都房间", "characters": ["香月实朝"], "clue_ref": "H29",
             "layer_tag": "phenomenon"},
            {"time": "18:00", "text": "晚餐通知，第2日收束", "location": "餐室",
             "characters": ["久保日纱"], "layer_tag": "phenomenon"},
        ],
        # ── d3＝畝傍命案（T-Table §四；死亡推定 10:00–10:30 L3649）──
        3: [
            {"time": "09:50", "text": "山部开始修理楼梯扶手", "location": "楼梯平台",
             "characters": ["山部民生"], "layer_tag": "phenomenon"},
            # 明示：L3673 日纱证词「9:50 左右开始」
            {"time": "10:40", "text": "日纱尖叫，畝傍房间发现首级", "location": "畝傍房间",
             "characters": ["久保日纱", "今镜畝傍"], "clue_ref": "H08",
             "layer_tag": "phenomenon", "motif": "法国粉末之谜", "actor": "换头＋涂白粉＋时间谎报"},
            # 明示：L3551「10:40 左右日纱尖叫、发现首级」
            {"time": "11:00", "text": "首级涂白粉，判明为畝傍", "location": "畝傍房间",
             "characters": ["今镜畝傍", "辻村警部"], "layer_tag": "phenomenon"},
            {"time": "12:00", "text": "警部一行人赶到", "location": "门厅",
             "characters": ["辻村警部"], "layer_tag": "phenomenon"},
            {"time": "12:10", "text": "宫古在储藏室发现无头躯体", "location": "储藏室",
             "characters": ["宫古"], "clue_ref": "H08", "layer_tag": "phenomenon"},
            # 明示：L3553/L3561「12:10 宫古发现躯体」
            {"time": "12:20", "text": "储藏室：室温四五度、无窗、地上血迹",
             "location": "储藏室", "characters": ["香月实朝", "辻村警部"],
             "layer_tag": "phenomenon"},
            {"time": "12:30", "text": "木更津：凶手知女佣十二点来取食",
             "location": "储藏室", "characters": ["木更津悠也"], "layer_tag": "phenomenon"},
            {"time": "13:00", "text": "问讯山部：修楼梯未离开，木槌声不断",
             "location": "会客室", "characters": ["山部民生", "辻村警部"],
             "layer_tag": "phenomenon"},
            {"time": "13:30", "text": "问讯日纱与宫古：十点十分起一起干活",
             "location": "会客室", "characters": ["久保日纱", "宫古"],
             "layer_tag": "phenomenon"},
            {"time": "14:00", "text": "遗属问讯陷入僵局", "location": "会客室",
             "characters": ["辻村警部", "今镜菅彦"], "layer_tag": "phenomenon"},
            {"time": "15:00", "text": "菅彦访谈：今镜家变迁史", "location": "会客室",
             "characters": ["今镜菅彦", "香月实朝"], "layer_tag": "phenomenon"},
            {"time": "16:00", "text": "菅彦提及梅德韦杰夫与遗产五百亿",
             "location": "会客室", "characters": ["今镜菅彦"], "layer_tag": "phenomenon"},
        ],
        # ── d4＝静马命案 + 开棺（T-Table §五；死亡推定 0:00–1:00 L4723）──
        4: [
            {"time": "07:00", "text": "夕颜闻水声入浴室，发现静马尖叫晕倒",
             "location": "静马房间", "characters": ["今镜夕颜", "今镜静马"],
             "clue_ref": "H09", "layer_tag": "phenomenon"},
            {"time": "07:10", "text": "日纱闻尖叫赶来", "location": "静马房间",
             "characters": ["久保日纱"], "layer_tag": "phenomenon"},
            {"time": "07:30", "text": "现场：水龙头未关、冷水、血迹被冲净",
             "location": "静马房间", "characters": ["辻村警部"], "layer_tag": "phenomenon"},
            {"time": "08:00", "text": "静马全裸死于浴室，头身分离", "location": "静马房间",
             "characters": ["今镜静马"], "layer_tag": "phenomenon", "motif": "西班牙披肩之谜", "actor": "浴室布置（冲净血迹）"},
            {"time": "09:00", "text": "恐吓信分析", "location": "会客室",
             "characters": ["香月实朝", "辻村警部"], "layer_tag": "phenomenon"},
            {"time": "10:00", "text": "夕颜证词：目击畝傍的幽灵", "location": "会客室",
             "characters": ["今镜夕颜"], "layer_tag": "phenomenon"},
            {"time": "11:00", "text": "万里绘献《勒克纳诺瓦书》", "location": "会客室",
             "characters": ["今镜万里绘"], "layer_tag": "phenomenon"},
            {"time": "12:00", "text": "木更津推理：藏木于林，开棺动机",
             "location": "会客室", "characters": ["木更津悠也"], "layer_tag": "phenomenon"},
            {"time": "13:00", "text": "前往入殓所（玄关至庭院边缘）", "location": "入殓所",
             "characters": ["香月实朝", "木更津悠也", "今镜菅彦"],
             "layer_tag": "phenomenon"},
            {"time": "13:30", "text": "开棺：多侍摩确已死，头部亦被斩下",
             "location": "入殓所", "characters": ["今镜多侍摩"], "clue_ref": "H10",
             "layer_tag": "phenomenon", "motif": "希腊棺材之谜", "actor": "诱使开棺（藏木于林）"},
            {"time": "14:00", "text": "木更津推理化为泡影", "location": "入殓所",
             "characters": ["木更津悠也"], "layer_tag": "phenomenon"},
            {"time": "17:00", "text": "木更津入山苦修离开", "location": "门厅",
             "characters": ["木更津悠也"], "layer_tag": "phenomenon"},
        ],
        # ── d5＝双子（麦卡托登场日，T-Table §六；死亡推定 13:30–14:30 L5974）──
        5: [
            {"time": "09:00", "text": "麦卡托抵达苍鸦城，玄关登场", "location": "门厅",
             "characters": ["麦卡托鲇"], "layer_tag": "phenomenon"},
            {"time": "09:30", "text": "辻村到馆；多侍摩尸检报告", "location": "会客室",
             "characters": ["辻村警部", "麦卡托鲇"], "layer_tag": "phenomenon"},
            {"time": "10:00", "text": "夕颜房间访问", "location": "夕颜房间",
             "characters": ["今镜夕颜", "香月实朝"], "layer_tag": "phenomenon"},
            {"time": "10:30", "text": "麦卡托走廊遭遇", "location": "走廊(2F)",
             "characters": ["麦卡托鲇", "香月实朝"], "layer_tag": "phenomenon"},
            {"time": "11:00", "text": "麦卡托称房间就在香月隔壁", "location": "走廊(2F)",
             "characters": ["麦卡托鲇"], "layer_tag": "phenomenon"},
            # ★ 2026-10-10 修正（审计 A1）：本节原误放 **d7 14:00–16:00**——
            #   而 d7 08:30 已「发现麦卡托尸体」⇒ 尸体在讲课（逻辑矛盾）。
            #   ✅ 依据圣经 §7.7.4 L8853：「他死于**第七天**…与提出解答（**day 5**）相隔约两天」
            #      ＋ L1688「麦卡托｜**七章**｜"第七种解答"」⇒ **第七种解答 ＝ day 5**（即本日）。
            #   ⚠️「驳倒」原记 16:00 与本日 16:00「日纱吵嚷报告双胞胎失踪」撞时刻 ⇒ 调为 15:30。
            {"time": "14:00", "text": "午后会客厅集会开场", "location": "会客室",
             "characters": ["麦卡托鲇"], "layer_tag": "phenomenon"},
            {"time": "14:30", "text": "麦卡托推理秀：第七种解答", "location": "会客室",
             "characters": ["麦卡托鲇"], "clue_ref": "R05", "layer_tag": "phenomenon"},
            {"time": "15:30", "text": "木更津驳倒麦卡托", "location": "会客室",
             "characters": ["木更津悠也", "麦卡托鲇"], "clue_ref": "R05",
             "layer_tag": "phenomenon"},
            {"time": "16:00", "text": "日纱吵嚷报告双胞胎失踪", "location": "门厅",
             "characters": ["久保日纱"], "layer_tag": "phenomenon"},
            # 明示：L5756「16:00 过后日纱吵嚷报告双子失踪」
            {"time": "16:30", "text": "众人搜寻双胞胎", "location": "门厅",
             "characters": ["今镜菅彦", "久保日纱"], "layer_tag": "phenomenon"},
            {"time": "17:30", "text": "数小时后警部赶到湖畔", "location": "湖",
             "characters": ["辻村警部"], "layer_tag": "phenomenon"},
            {"time": "18:00", "text": "湖心小船中发现双子尸体", "location": "湖",
             "characters": ["今镜万里绘", "今镜加奈绘"], "clue_ref": "H11",
             "layer_tag": "phenomenon", "motif": "暹罗连体人之谜", "actor": "湖心小船（当场斩首）"},
            {"time": "18:20", "text": "二人皆穿赤色春衫，牡丹被血染红", "location": "湖",
             "characters": ["今镜万里绘", "今镜加奈绘"], "clue_ref": "H45",
             "layer_tag": "phenomenon"},
            {"time": "18:30", "text": "堀井检视：死亡窗口下午一点半至二点半",
             "location": "湖", "characters": ["堀井刑警"], "layer_tag": "phenomenon"},
            {"time": "19:00", "text": "袖兜内发现锦书：湖图与「2点」「秘密」",
             "location": "湖", "characters": ["辻村警部"], "clue_ref": "H52",
             "layer_tag": "phenomenon"},
            # ⛔ 锦书「2点」＝**时间读法**（09-17 已撤回「身份签名」误读），text 不写身份签名
            {"time": "20:00", "text": "香月遇雾绘，点破「弃念是逃避」", "location": "走廊(2F)",
             "characters": ["香月实朝", "今镜雾绘"], "layer_tag": "phenomenon"},
        ],
        # ── d6＝「日纱」＝椎月（T-Table §七；死亡推定凌晨 2:00 左右 L6430）──
        6: [
            {"time": "07:00", "text": "清晨发现日纱（后查明＝椎月）尸体", "location": "日纱房",
             "characters": ["久保日纱"], "layer_tag": "phenomenon"},
            # 明示：L6384「翌日清晨发现尸体」
            {"time": "07:20", "text": "头颅被摆在 LP 唱片之上", "location": "日纱房",
             "characters": ["香月实朝", "辻村警部"], "clue_ref": "H12",
             "layer_tag": "phenomenon", "motif": "美国枪之谜", "actor": "身份替换＋戒指标记"},
            {"time": "07:40", "text": "唱片＝《死神与少女》，昨晚失踪的那张",
             "location": "日纱房", "characters": ["香月实朝"], "layer_tag": "phenomenon"},
            {"time": "08:00", "text": "右手无名指戒指刻「SHIITSUKI」", "location": "日纱房",
             "characters": ["辻村警部"], "layer_tag": "phenomenon"},
            {"time": "08:30", "text": "查明死者乃下落多年的今镜椎月", "location": "日纱房",
             "characters": ["今镜椎月"], "layer_tag": "phenomenon"},
            {"time": "09:30", "text": "椎月的一生与肖像画之谜", "location": "楼梯平台",
             "characters": ["香月实朝", "木更津悠也"], "layer_tag": "phenomenon"},
            {"time": "13:00", "text": "午后一楼会客厅，麦卡托主持集会", "location": "会客室",
             "characters": ["麦卡托鲇"], "layer_tag": "phenomenon"},
            # 明示：L6580「午后一楼会客厅麦卡托主持集会」
        ],
        # ── d7＝麦卡托·菅彦·雾绘（T-Table §八）──
        # ⏱ **时刻为改编推定**：原作**未给任何分钟**，唯一锚点＝L8438 香月
        #   「今天早上，正好就在…被杀害的时段内」→ 三人死亡时段＝**第7天早晨**。
        #   按 T-Table §十二裁定2 建议①「维持相对表述、不发明分钟」精神，
        #   此处仅填"早晨/午后"的代表性刻度供排序，⛔ 不代表原作明示时刻。
        7: [
            {"time": "08:00", "text": "木更津自鞍马山归来", "location": "门厅",
             "characters": ["木更津悠也"], "layer_tag": "phenomenon"},
            {"time": "08:30", "text": "木更津敲麦卡托门无应，开门发现尸体",
             "location": "麦卡托房间", "characters": ["木更津悠也", "麦卡托鲇"],
             "layer_tag": "phenomenon"},
            {"time": "08:40", "text": "麦卡托自室：无头尸与桌上戴礼帽的人头",
             "location": "麦卡托房间", "characters": ["麦卡托鲇"], "layer_tag": "phenomenon", "motif": "罗马帽子之谜", "actor": "灭口＋大礼帽"},
            {"time": "09:00", "text": "肌肤尚有血色，遇害不到一小时", "location": "麦卡托房间",
             "characters": ["堀井刑警"], "layer_tag": "phenomenon"},
            {"time": "09:30", "text": "菅彦被缚于礼拜堂十字架，头供圣坛", "location": "礼拜堂",
             "characters": ["今镜菅彦"], "layer_tag": "phenomenon", "motif": "埃及十字架之谜", "actor": "缚十字架＋头供圣坛"},
            {"time": "10:00", "text": "雾绘死于地狱之门，右手握砍刀", "location": "地狱之门",
             "characters": ["今镜雾绘"], "layer_tag": "phenomenon", "motif": "日本樫鸟之谜", "actor": "断头台布置"},
            # ⛔ 现场现象＝右手握砍刀（L8204）；「自刎」是 L3 结论（L8186/8188），非现象不写
            {"time": "10:30", "text": "香月带夕颜前往商业街咖啡馆", "location": "门厅",
             "characters": ["香月实朝", "今镜夕颜"], "layer_tag": "phenomenon"},
            # 明示锚点：L8438「今天早上…我把夕颜带到了商业街的咖啡馆」
        ],
        # ── d8＝L4 陈词（原作第十章 L8322–8492；⏱ 原作未给分钟 → 改编推定刻度）──
        8: [
            {"time": "09:00", "text": "L4 陈词开始，香月开口", "location": "会客室",
             "characters": ["香月实朝"], "layer_tag": "phenomenon"},
            {"time": "09:30", "text": "奎因国名系列指认「今镜绢代」", "location": "会客室",
             "characters": ["香月实朝", "今镜绢代"], "clue_ref": "R10",
             "layer_tag": "phenomenon"},
            {"time": "10:00", "text": "内幕单纯：唯一诡计＝畝傍案", "location": "会客室",
             "characters": ["香月实朝"], "clue_ref": "H40", "layer_tag": "phenomenon"},
            {"time": "10:30", "text": "密室备用钥匙与覆灰伪证", "location": "会客室",
             "characters": ["香月实朝"], "clue_ref": "R09", "layer_tag": "phenomenon"},
            {"time": "11:00", "text": "砒霜两年：一切始于两年前", "location": "会客室",
             "characters": ["香月实朝"], "clue_ref": "Q11", "layer_tag": "phenomenon"},
            # ⚠️ Q11 是 **Q 类**：无注册表（clues.rpy 无 CLUES_Q），靠 add_clue
            #    自带 title/text/category 落账（d8_l4_reveal.rpy:243）——设计内，非悬空
            {"time": "11:30", "text": "畝傍案详解", "location": "会客室",
             "characters": ["香月实朝"], "layer_tag": "phenomenon"},
            {"time": "12:00", "text": "伪凶手与「神」", "location": "会客室",
             "characters": ["香月实朝", "木更津悠也"], "layer_tag": "phenomenon"},
            {"time": "14:00", "text": "等待与对方开口：Queen", "location": "会客室",
             "characters": ["香月实朝"], "layer_tag": "phenomenon"},
            {"time": "15:00", "text": "安娜斯塔西亚公主", "location": "会客室",
             "characters": ["今镜绢代", "香月实朝"], "layer_tag": "phenomenon"},
        ],
    }

    # ────────────────────────────────────────────────────────────────────────────
    # 三、结构自检（纯函数 · UI 与探针共用 · 不读全局）
    # ────────────────────────────────────────────────────────────────────────────

    def _tl_is_hhmm(v):
        """严格 HH:MM（两位数字 + 冒号 + 两位数字）。

        ⚠️ 不能写 `all(c.isdigit() for c in v)`——冒号本身不是数字，会把
        合法值 '08:32' 也判 False。逐位检查 0/1/3/4 四个下标。
        """
        if not isinstance(v, str) or len(v) != 5 or v[2] != ":":
            return False
        return (v[0].isdigit() and v[1].isdigit()
                and v[3].isdigit() and v[4].isdigit())


    def tl_validate_event(spec):
        """校验单条底表事件 → [错误串]（空列表＝通过）。"""
        if not isinstance(spec, dict):
            return ["事件必须是 dict，实际 %s" % type(spec).__name__]
        errs = []

        t = spec.get("time")
        if not _tl_is_hhmm(t):
            errs.append("time 需 HH:MM，实际 %r" % (t,))

        txt = spec.get("text")
        if not isinstance(txt, str) or not txt.strip():
            errs.append("text 需非空字符串")
        elif len(txt) > EVENT_TEXT_MAX:
            errs.append("text 超 %d 字（实际 %d）" % (EVENT_TEXT_MAX, len(txt)))

        loc = spec.get("location")
        if not isinstance(loc, str) or not loc.strip():
            errs.append("缺 location（须与 P0-3 §2.3 平面图房间命名一致）")
        elif not _tl_room_known(loc):
            # 6.0 批次1 起强制：房名须先冻结进 MAP_ROOM_NAMES 才能填（P0-2 §7.3）
            errs.append("location=%r 非已冻结房名（须先冻结进 MAP_ROOM_NAMES 再填）"
                        % (loc,))

        chs = spec.get("characters")
        if chs is not None:
            if not (isinstance(chs, list) and all(isinstance(c, str) for c in chs)):
                errs.append("characters 需字符串列表，实际 %r" % (chs,))

        tag = spec.get("layer_tag")
        if tag == EVENT_FORBIDDEN_LAYER:
            errs.append("layer_tag=dark 禁入底表（暗线只走倒带系统）")
        elif tag not in EVENT_LAYER_TAGS:
            errs.append("layer_tag=%r 不在 %s" % (tag, list(EVENT_LAYER_TAGS)))

        cr = spec.get("clue_ref")
        if cr is not None and not isinstance(cr, str):
            errs.append("clue_ref 需字符串或省略，实际 %r" % (cr,))

        # ── 2026-10-09 Part D（视图 C）新增的两个**可选**字段 ──
        #   motif  比拟作品名（奎因国名系列）｜ actor 凶手行动（真相层）
        # ⛔ 两者都是"追加的可选键"（既有行零迁移），缺失或 None 合法；
        #    类型错才报错。视图 C 据此渲染，视图 A/B 完全不受影响。
        motif = spec.get("motif")
        if motif is not None and not isinstance(motif, str):
            errs.append("motif 需字符串或省略/None，实际 %r" % (motif,))

        actor = spec.get("actor")
        if actor is not None and not isinstance(actor, str):
            errs.append("actor 需字符串或省略/None，实际 %r" % (actor,))

        return errs


    def tl_validate_day(day):
        """校验某一天 → [错误串]。含**时间升序**检查（视图 B 按时间流渲染）。"""
        rows = DAY_EVENTS.get(day)
        if rows is None:
            return []                      # 空天不算错（6.0-pre 只落骨架）
        if not isinstance(rows, list):
            return ["DAY_EVENTS[%s] 需 list，实际 %s" % (day, type(rows).__name__)]
        errs = []
        times = []
        for i, ev in enumerate(rows):
            for e in tl_validate_event(ev):
                errs.append("[%d] %s" % (i, e))
            if isinstance(ev, dict) and _tl_is_hhmm(ev.get("time")):
                times.append((i, ev["time"]))
        for (i1, t1), (i2, t2) in zip(times, times[1:]):
            if t1 > t2:
                errs.append("时间未升序：第 %d 条 %s > 第 %d 条 %s"
                            % (i1, t1, i2, t2))
        return errs


    def tl_validate_all():
        """全表自检 → {day: [错误串]}，仅含有错的天。空表返回 {}。"""
        out = {}
        for day in range(DAY_RANGE[0], DAY_RANGE[1] + 1):
            errs = tl_validate_day(day)
            if errs:
                out[day] = errs
        return out


    # ────────────────────────────────────────────────────────────────────────────
    # 四、运行时读取（供视图 B 组件调用）
    # ────────────────────────────────────────────────────────────────────────────

    def tl_day_events(day):
        """取某天的事件列表（未注册返回空列表，不抛异常）。"""
        rows = DAY_EVENTS.get(day)
        return rows if isinstance(rows, list) else []


    def tl_day_stats(day):
        """某天的渲染辅助统计 → dict（视图 B 页头显示用）。"""
        rows = tl_day_events(day)
        locs = set()
        chars = set()
        clue_refs = []
        for ev in rows:
            if not isinstance(ev, dict):
                continue
            if isinstance(ev.get("location"), str):
                locs.add(ev["location"])
            for c in ev.get("characters") or []:
                if isinstance(c, str):
                    chars.add(c)
            if isinstance(ev.get("clue_ref"), str):
                clue_refs.append(ev["clue_ref"])
        return {
            "count": len(rows),
            "locations": sorted(locs),
            "characters": sorted(chars),
            "clue_refs": clue_refs,
            "clue_ref_count": len(clue_refs),
        }


    def tl_all_clue_refs():
        """全表 clue_ref 去重汇总（供交叉校验：底表挂的线索是否都已注册）。"""
        refs = set()
        for day in range(DAY_RANGE[0], DAY_RANGE[1] + 1):
            for ev in tl_day_events(day):
                cr = ev.get("clue_ref") if isinstance(ev, dict) else None
                if isinstance(cr, str) and cr.strip():
                    refs.add(cr)
        return sorted(refs)
