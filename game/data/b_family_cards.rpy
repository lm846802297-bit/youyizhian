# ============================================================================
# data/b_family_cards.rpy —— B 系 41 族 · 428 条（外部改编项目的陈述级穷举）
#                                          （P3④ 定案 · 2026-10-09 · 丰富度优先）
# ----------------------------------------------------------------------------
# ★ 定位：**档案页「解答」的只读索引层**。
#   ⛔ **不进卡牌提交流**——B 系是「陈述级说法」（怎么运／为何涂／选哪个房间…），
#      ⛔ 不是「归因层解答」（谁是真凶）。这是**分区呈现**，不是删减。
#
# ★ 为什么逐条做（P3④ 定案）：
#   红线 #8「B 系族级不逐条」的三条理由**全部针对「A 文档不该复制」**——
#     ① 三判据对"运头用什么容器"无意义（A 的否证判据不适用陈述层）
#     ② B 已在维护，A 复制必漂移（**文档双份维护**问题）
#     ③ A 会膨胀到 7000+ 行（**文档可读性**问题）
#   ⇒ ⛔ 没有一条说「游戏不该呈现」。故游戏侧逐条做。
#
# ★ 数据源：`脚本/真相圣经/有翼之暗_解答总集与合理性检验.md` §20.3
#   ⛔ 手改无效——改内容请改总集 §20.3，然后重跑
#     `python tools/gen_b_family_cards.py`
#
# ⛔ 宪法边界：
#   · **零分母**——⛔ 不显示"428 条中的 N 条"、无进度比；
#   · ⛔ **不给"正确答案"**（B 系是外部穷举的候选，⛔ 不是本作内容）；
#   · 只读（⛔ 无提交入口）。
# ============================================================================

init python:

    ## 族级索引：{族码: {"unit": 单元, "code": 族码, "name": 族名, "count": 条数}}
    B_FAMILIES = {
        "U1-M": {
                "unit": "U1",
                "code": "M",
                "name": "动机",
                "count": 26
        },
        "U1-W": {
                "unit": "U1",
                "code": "W",
                "name": "WHY（为何如此）",
                "count": 9
        },
        "U2-E": {
                "unit": "U2",
                "code": "E",
                "name": "事件与手法",
                "count": 18
        },
        "U2-F": {
                "unit": "U2",
                "code": "F",
                "name": "物证与比拟",
                "count": 12
        },
        "U2-G": {
                "unit": "U2",
                "code": "G",
                "name": "场景与时机",
                "count": 14
        },
        "U2-M": {
                "unit": "U2",
                "code": "M",
                "name": "动机",
                "count": 16
        },
        "U2-P": {
                "unit": "U2",
                "code": "P",
                "name": "现象",
                "count": 16
        },
        "U2-S": {
                "unit": "U2",
                "code": "S",
                "name": "人物",
                "count": 15
        },
        "U2-T": {
                "unit": "U2",
                "code": "T",
                "name": "结构类型",
                "count": 10
        },
        "U2-W": {
                "unit": "U2",
                "code": "W",
                "name": "WHY（为何如此）",
                "count": 9
        },
        "U3-E": {
                "unit": "U3",
                "code": "E",
                "name": "事件与手法",
                "count": 12
        },
        "U3-F": {
                "unit": "U3",
                "code": "F",
                "name": "物证与比拟",
                "count": 10
        },
        "U3-G": {
                "unit": "U3",
                "code": "G",
                "name": "场景与时机",
                "count": 14
        },
        "U3-M": {
                "unit": "U3",
                "code": "M",
                "name": "动机",
                "count": 12
        },
        "U3-P": {
                "unit": "U3",
                "code": "P",
                "name": "现象",
                "count": 17
        },
        "U3-S": {
                "unit": "U3",
                "code": "S",
                "name": "人物",
                "count": 10
        },
        "U3-W": {
                "unit": "U3",
                "code": "W",
                "name": "WHY（为何如此）",
                "count": 8
        },
        "U4-E": {
                "unit": "U4",
                "code": "E",
                "name": "事件与手法",
                "count": 12
        },
        "U4-F": {
                "unit": "U4",
                "code": "F",
                "name": "物证与比拟",
                "count": 3
        },
        "U4-M": {
                "unit": "U4",
                "code": "M",
                "name": "动机",
                "count": 10
        },
        "U4-P": {
                "unit": "U4",
                "code": "P",
                "name": "现象",
                "count": 15
        },
        "U4-S": {
                "unit": "U4",
                "code": "S",
                "name": "人物",
                "count": 8
        },
        "U4-W": {
                "unit": "U4",
                "code": "W",
                "name": "WHY（为何如此）",
                "count": 2
        },
        "U5-E": {
                "unit": "U5",
                "code": "E",
                "name": "事件与手法",
                "count": 12
        },
        "U5-F": {
                "unit": "U5",
                "code": "F",
                "name": "物证与比拟",
                "count": 10
        },
        "U5-M": {
                "unit": "U5",
                "code": "M",
                "name": "动机",
                "count": 10
        },
        "U5-P": {
                "unit": "U5",
                "code": "P",
                "name": "现象",
                "count": 13
        },
        "U5-S": {
                "unit": "U5",
                "code": "S",
                "name": "人物",
                "count": 8
        },
        "U5-W": {
                "unit": "U5",
                "code": "W",
                "name": "WHY（为何如此）",
                "count": 2
        },
        "U6-E": {
                "unit": "U6",
                "code": "E",
                "name": "事件与手法",
                "count": 11
        },
        "U6-F": {
                "unit": "U6",
                "code": "F",
                "name": "物证与比拟",
                "count": 10
        },
        "U6-M": {
                "unit": "U6",
                "code": "M",
                "name": "动机",
                "count": 10
        },
        "U6-P": {
                "unit": "U6",
                "code": "P",
                "name": "现象",
                "count": 8
        },
        "U6-S": {
                "unit": "U6",
                "code": "S",
                "name": "人物",
                "count": 6
        },
        "U6-W": {
                "unit": "U6",
                "code": "W",
                "name": "WHY（为何如此）",
                "count": 2
        },
        "U7-E": {
                "unit": "U7",
                "code": "E",
                "name": "事件与手法",
                "count": 11
        },
        "U7-F": {
                "unit": "U7",
                "code": "F",
                "name": "物证与比拟",
                "count": 6
        },
        "U7-M": {
                "unit": "U7",
                "code": "M",
                "name": "动机",
                "count": 10
        },
        "U7-P": {
                "unit": "U7",
                "code": "P",
                "name": "现象",
                "count": 12
        },
        "U7-S": {
                "unit": "U7",
                "code": "S",
                "name": "人物",
                "count": 6
        },
        "U7-W": {
                "unit": "U7",
                "code": "W",
                "name": "WHY（为何如此）",
                "count": 3
        }
}

    ## 条目全集：[{"id","name","unit","fam","fam_name","fam_label"}, ...]
    B_FAMILY_ITEMS = [
        {
                "id": "U1-M1",
                "name": "遗产／继承顺位",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M2",
                "name": "灭口",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M3",
                "name": "复仇",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M4",
                "name": "比拟／美学",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M5",
                "name": "无动机／疯狂",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M6",
                "name": "隐蔽身份",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M7",
                "name": "仪式／宗教 （系统版）",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M8",
                "name": "激情／冲动",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M9",
                "name": "受雇／被指使 🔴",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M10",
                "name": "保护某人",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M11",
                "name": "恐惧／自保",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M12",
                "name": "纯粹机会",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M13",
                "name": "顺位清理的必要性",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M14",
                "name": "有马才是目标",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M15",
                "name": "有马是附带",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M16",
                "name": "掩盖先下毒 ⭐",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M17",
                "name": "仪式／献祭",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M18",
                "name": "使身份不可辨",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M19",
                "name": "把头放在最显眼处",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M20",
                "name": "🆕 凶器藏起＝宣告后续杀人",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M21",
                "name": "状况构筑",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M22",
                "name": "为木更津定制诱饵",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M23",
                "name": "给自己登场理由",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M24",
                "name": "🆕 艺 （为完成一件作品）",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M25",
                "name": "🆕 言 （为了说出来／为了被读到）",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-M26",
                "name": "🆕 敬 （献给某人的镇魂曲 —— R18 《イマカガミ》）",
                "unit": "U1",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U1-M"
        },
        {
                "id": "U1-W1",
                "name": "WHY-密室：伪装自杀",
                "unit": "U1",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U1-W"
        },
        {
                "id": "U1-W2",
                "name": "WHY-密室：伪装意外／不可能犯罪",
                "unit": "U1",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U1-W"
        },
        {
                "id": "U1-W3",
                "name": "WHY-密室：妨碍立证（解不开就无法起诉）",
                "unit": "U1",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U1-W"
        },
        {
                "id": "U1-W4",
                "name": "WHY-密室：纯属偶然／碰巧",
                "unit": "U1",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U1-W"
        },
        {
                "id": "U1-W5",
                "name": "WHY-密室：毫无意义／虚荣（纯属游戏）",
                "unit": "U1",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U1-W"
        },
        {
                "id": "U1-W6",
                "name": "WHY-密室：职业精神（卡尔／小栗虫太郎式禀性）",
                "unit": "U1",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U1-W"
        },
        {
                "id": "U1-W7",
                "name": "WHY-密室：状况构筑（为结果而做）",
                "unit": "U1",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U1-W"
        },
        {
                "id": "U1-W8",
                "name": "WHY-密室：偶然＋事后利用（密室不是被制造的，是被\"发现\"的）",
                "unit": "U1",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U1-W"
        },
        {
                "id": "U1-W9",
                "name": "WHY-密室：为侦探量身定制的诱饵",
                "unit": "U1",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U1-W"
        },
        {
                "id": "U2-E1",
                "name": "静马的黑色旅行包 装头送上楼",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E2",
                "name": "凶手用 别的容器 （袋子／包袱／桶）",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E3",
                "name": "畝傍死在二楼房间，躯体被搬下一楼 ⭐",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E4",
                "name": "畝傍死在一楼储藏室，头送上二楼",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E5",
                "name": "头体都在 第三处 处理后再分送",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E6",
                "name": "头用 畝傍自己的箱子 运（箱子本在储藏室？）",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E7",
                "name": "凶手走楼梯 没被山部看见 （看漏）",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E8",
                "name": "走 别的楼梯／路径",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E9",
                "name": "山部自己 运的（无意识／被利用）",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E10",
                "name": "日纱 运的",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E11",
                "name": "先搬体后搬头 （凶手原计划：体在储藏室先被发现）",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E12",
                "name": "先搬头后搬体",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E13",
                "name": "分开放是为了 争取时间 （一次只搬一件）",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E14",
                "name": "分开放是为了 让死亡地点不明",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E15",
                "name": "头先被发现是意外 ——山部修完楼梯 提前 去了畝傍房间，打乱了计划",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E16",
                "name": "分开放是为了 两次惊吓 （演出效果）",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E17",
                "name": "凶手 故意 让头先被发现（箱子＋白粉＝戏剧性的一幕）",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-E18",
                "name": "头部 一直 在二楼（畝傍死在二楼，体是后来搬下去的）",
                "unit": "U2",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U2-E"
        },
        {
                "id": "U2-F1",
                "name": "比拟《莎乐美》 （约翰的头／银盆）",
                "unit": "U2",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U2-F"
        },
        {
                "id": "U2-F2",
                "name": "隐藏身份 （涂白后认不出是谁）",
                "unit": "U2",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U2-F"
        },
        {
                "id": "U2-F3",
                "name": "延缓辨认",
                "unit": "U2",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U2-F"
        },
        {
                "id": "U2-F4",
                "name": "舞台／演员 意象（Dohran＝舞台颜料）→ 呼应\" 演出 \"母题",
                "unit": "U2",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U2-F"
        },
        {
                "id": "U2-F5",
                "name": "嘲弄／侮辱 （土著民族的战利品）",
                "unit": "U2",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U2-F"
        },
        {
                "id": "U2-F6",
                "name": "掩盖面部的死因痕迹 （殴打伤）",
                "unit": "U2",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U2-F"
        },
        {
                "id": "U2-F7",
                "name": "美学——「 因为衰老是悲哀的 」",
                "unit": "U2",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U2-F"
        },
        {
                "id": "U2-F8",
                "name": "白粉是 比拟道具 之一（与铁靴／橘核同类）",
                "unit": "U2",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U2-F"
        },
        {
                "id": "U2-F9",
                "name": "白粉是 U-2 特有的道具 → 对应国名系列中的某一部",
                "unit": "U2",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U2-F"
        },
        {
                "id": "U2-F10",
                "name": "让头看起来 \"悬在半空\" （箱子与墙同色）",
                "unit": "U2",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U2-F"
        },
        {
                "id": "U2-F11",
                "name": "白粉与 H27 白色粉末 （U-1 信封）有关联",
                "unit": "U2",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U2-F"
        },
        {
                "id": "U2-F12",
                "name": "化妆＝ 凶手的签名／癖好",
                "unit": "U2",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U2-F"
        },
        {
                "id": "U2-G1",
                "name": "储藏室＝ 定时装置 ：宫古 一天去三次 且\" 和往常一样 \"→ 发现时间可预测",
                "unit": "U2",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U2-G"
        },
        {
                "id": "U2-G2",
                "name": "储藏室 不上锁 → 谁都能进（嫁祸／随机化）",
                "unit": "U2",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U2-G"
        },
        {
                "id": "U2-G3",
                "name": "选储藏室是因为 低温 → 干扰死亡时间推定",
                "unit": "U2",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U2-G"
        },
        {
                "id": "U2-G4",
                "name": "凶手 原计划让躯体先被发现 （U2-E11）",
                "unit": "U2",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U2-G"
        },
        {
                "id": "U2-G5",
                "name": "头先被发现是意外 （山部提前去了房间）",
                "unit": "U2",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U2-G"
        },
        {
                "id": "U2-G6",
                "name": "不隐藏尸体 （与 U-1 同气质：头放在最显眼处）",
                "unit": "U2",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U2-G"
        },
        {
                "id": "U2-G7",
                "name": "分开放使 发现次数翻倍 （两次演出）",
                "unit": "U2",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U2-G"
        },
        {
                "id": "U2-G8",
                "name": "储藏室＝ 食物 堆放处 → 血污染食物的 象征",
                "unit": "U2",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U2-G"
        },
        {
                "id": "U2-G9",
                "name": "选储藏室因为它是 唯一可预测的人类动线",
                "unit": "U2",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U2-G"
        },
        {
                "id": "U2-G10",
                "name": "宫古是被安排的 （M-17①-a）",
                "unit": "U2",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U2-G"
        },
        {
                "id": "U2-G11",
                "name": "死亡时间 10:00–10:30 被伪造",
                "unit": "U2",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U2-G"
        },
        {
                "id": "U2-G12",
                "name": "凶手利用 山部修楼梯 这一已知日程",
                "unit": "U2",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U2-G"
        },
        {
                "id": "U2-G13",
                "name": "头放在 畝傍最珍爱的箱子上 ＝针对性羞辱",
                "unit": "U2",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U2-G"
        },
        {
                "id": "U2-G14",
                "name": "全案 故意不做密室",
                "unit": "U2",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U2-G"
        },
        {
                "id": "U2-M1",
                "name": "他是会长，有人要他让位",
                "unit": "U2",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U2-M"
        },
        {
                "id": "U2-M2",
                "name": "灭口 （他察觉了什么）",
                "unit": "U2",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U2-M"
        },
        {
                "id": "U2-M3",
                "name": "顺位清理 （继承顺位重排）",
                "unit": "U2",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U2-M"
        },
        {
                "id": "U2-M4",
                "name": "纯粹的比拟推进 （凑国名系列第十部之一）",
                "unit": "U2",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U2-M"
        },
        {
                "id": "U2-M5",
                "name": "比拟《法国粉末之谜》 （白粉＝\"粉末\"）",
                "unit": "U2",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U2-M"
        },
        {
                "id": "U2-M6",
                "name": "🆕 双头计 ——先放多侍摩的头让山部看到，再趁乱换成畝傍的头",
                "unit": "U2",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U2-M"
        },
        {
                "id": "U2-M7",
                "name": "让脸不可辨 （白粉的功能）",
                "unit": "U2",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U2-M"
        },
        {
                "id": "U2-M8",
                "name": "储藏室＝定时装置",
                "unit": "U2",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U2-M"
        },
        {
                "id": "U2-M9",
                "name": "🆕 制造不在场证明 ——且是 全书唯一一次",
                "unit": "U2",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U2-M"
        },
        {
                "id": "U2-M10",
                "name": "栽赃雾绘 （\"伪凶手\"）",
                "unit": "U2",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U2-M"
        },
        {
                "id": "U2-M11",
                "name": "艺／言／敬（元层三动机）",
                "unit": "U2",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U2-M"
        },
        {
                "id": "U2-M12",
                "name": "化妆＝ 嘲弄／侮辱 （土著民族的战利品）",
                "unit": "U2",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U2-M"
        },
        {
                "id": "U2-M13",
                "name": "化妆＝ \"因为衰老是悲哀的\"",
                "unit": "U2",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U2-M"
        },
        {
                "id": "U2-M14",
                "name": "利用 山部是外人 （不记得畝傍的脸）",
                "unit": "U2",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U2-M"
        },
        {
                "id": "U2-M15",
                "name": "无动机／疯狂",
                "unit": "U2",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U2-M"
        },
        {
                "id": "U2-M16",
                "name": "受雇／被指使",
                "unit": "U2",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U2-M"
        },
        {
                "id": "U2-P01",
                "name": "畝傍头颅 涂满白粉 （Dohran＝舞台演员用白色颜料），置于 自己珍藏的箱子 上",
                "unit": "U2",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U2-P"
        },
        {
                "id": "U2-P02",
                "name": "该箱子畝傍 视若珍宝、不许用人打扫 ；如今被血玷污",
                "unit": "U2",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U2-P"
        },
        {
                "id": "U2-P03",
                "name": "箱子与墙色融为一体 → 头看起来 \"悬在半空\"",
                "unit": "U2",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U2-P"
        },
        {
                "id": "U2-P04",
                "name": "躯体在 一楼储藏室 ，呈\"大\"字形倒地；血在水泥地上 → 此处即斩首现场",
                "unit": "U2",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U2-P"
        },
        {
                "id": "U2-P05",
                "name": "储藏室＝ 堆放食物 ； 一天要去三次 ； 不上锁，谁都能进",
                "unit": "U2",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U2-P"
        },
        {
                "id": "U2-P07",
                "name": "死因＝殴打致死",
                "unit": "U2",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U2-P"
        },
        {
                "id": "U2-P08",
                "name": "死亡推定 10:00 后约 30 分钟内 ；储藏室低温 → 无法缩小",
                "unit": "U2",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U2-P"
        },
        {
                "id": "U2-P10",
                "name": "头（二楼）／体（一楼）分置 → 凶手 必须使用中央楼梯",
                "unit": "U2",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U2-P"
        },
        {
                "id": "U2-P11",
                "name": "楼梯证词：上楼＝ 静马 （肩扛 黑色旅行包 ）· 雾绘 ；香月下楼； 夕颜 下去后又上来",
                "unit": "U2",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U2-P"
        },
        {
                "id": "U2-P12",
                "name": "山部 alibi： 9:50 起 修楼梯扶手，木槌声 未停数分钟以上",
                "unit": "U2",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U2-P"
        },
        {
                "id": "U2-P13",
                "name": "9:50 日纱与畝傍在一起 ；畝傍说\"想去池子那边\"，沿中庭通道走了",
                "unit": "U2",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U2-P"
        },
        {
                "id": "U2-P14",
                "name": "日纱＋宫古自 10:10 起在厨房（互证，alibi 成立）",
                "unit": "U2",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U2-P"
        },
        {
                "id": "U2-P15",
                "name": "菅彦自早晨起在自己房间（ 与畝傍毗邻 ，称隔音）",
                "unit": "U2",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U2-P"
        },
        {
                "id": "U2-P16",
                "name": "雾绘在中庭长凳读书，称\" 没注意 \"畝傍（而畝傍确实经过中庭）",
                "unit": "U2",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U2-P"
        },
        {
                "id": "U2-P17",
                "name": "夕颜与香月在一起 → 唯一有 alibi 者",
                "unit": "U2",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U2-P"
        },
        {
                "id": "U2-P18",
                "name": "静马 只有自己的证言",
                "unit": "U2",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U2-P"
        },
        {
                "id": "U2-S1",
                "name": "静马",
                "unit": "U2",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U2-S"
        },
        {
                "id": "U2-S2",
                "name": "香月",
                "unit": "U2",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U2-S"
        },
        {
                "id": "U2-S3",
                "name": "木更津",
                "unit": "U2",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U2-S"
        },
        {
                "id": "U2-S4",
                "name": "日纱簇（绢代）",
                "unit": "U2",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U2-S"
        },
        {
                "id": "U2-S5",
                "name": "菅彦",
                "unit": "U2",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U2-S"
        },
        {
                "id": "U2-S6",
                "name": "雾绘",
                "unit": "U2",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U2-S"
        },
        {
                "id": "U2-S7",
                "name": "宫古",
                "unit": "U2",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U2-S"
        },
        {
                "id": "U2-S8",
                "name": "山部",
                "unit": "U2",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U2-S"
        },
        {
                "id": "U2-S9",
                "name": "畝傍自己 ⭐",
                "unit": "U2",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U2-S"
        },
        {
                "id": "U2-S10",
                "name": "夕颜",
                "unit": "U2",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U2-S"
        },
        {
                "id": "U2-S11",
                "name": "双胞胎",
                "unit": "U2",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U2-S"
        },
        {
                "id": "U2-S12",
                "name": "椎月",
                "unit": "U2",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U2-S"
        },
        {
                "id": "U2-S13",
                "name": "多侍摩",
                "unit": "U2",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U2-S"
        },
        {
                "id": "U2-S14",
                "name": "欣子",
                "unit": "U2",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U2-S"
        },
        {
                "id": "U2-S15",
                "name": "外来入侵者",
                "unit": "U2",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U2-S"
        },
        {
                "id": "U2-T1",
                "name": "香月 × 日纱位",
                "unit": "U2",
                "fam": "T",
                "fam_name": "结构类型",
                "fam_label": "U2-T"
        },
        {
                "id": "U2-T2",
                "name": "木更津 × 菅彦",
                "unit": "U2",
                "fam": "T",
                "fam_name": "结构类型",
                "fam_label": "U2-T"
        },
        {
                "id": "U2-T3",
                "name": "日纱位 × 宫古",
                "unit": "U2",
                "fam": "T",
                "fam_name": "结构类型",
                "fam_label": "U2-T"
        },
        {
                "id": "U2-T4",
                "name": "静马 × X",
                "unit": "U2",
                "fam": "T",
                "fam_name": "结构类型",
                "fam_label": "U2-T"
        },
        {
                "id": "U2-T5",
                "name": "菅彦 × 雾绘",
                "unit": "U2",
                "fam": "T",
                "fam_name": "结构类型",
                "fam_label": "U2-T"
        },
        {
                "id": "U2-T6",
                "name": "日纱位 × 雾绘",
                "unit": "U2",
                "fam": "T",
                "fam_name": "结构类型",
                "fam_label": "U2-T"
        },
        {
                "id": "U2-T7",
                "name": "多侍摩 × UG-B",
                "unit": "U2",
                "fam": "T",
                "fam_name": "结构类型",
                "fam_label": "U2-T"
        },
        {
                "id": "U2-T8",
                "name": "香月 × 木更津",
                "unit": "U2",
                "fam": "T",
                "fam_name": "结构类型",
                "fam_label": "U2-T"
        },
        {
                "id": "U2-T9",
                "name": "杀人者 ≠ 斩首者 ≠ 运输者 ≠ 布置者",
                "unit": "U2",
                "fam": "T",
                "fam_name": "结构类型",
                "fam_label": "U2-T"
        },
        {
                "id": "U2-T10",
                "name": "外来者 × 内部接应",
                "unit": "U2",
                "fam": "T",
                "fam_name": "结构类型",
                "fam_label": "U2-T"
        },
        {
                "id": "U2-W1",
                "name": "为什么 死后斩首 （U-1 是活体）？",
                "unit": "U2",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U2-W"
        },
        {
                "id": "U2-W2",
                "name": "为什么 殴打致死 ？",
                "unit": "U2",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U2-W"
        },
        {
                "id": "U2-W3",
                "name": "为什么 头体分离分置 ？",
                "unit": "U2",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U2-W"
        },
        {
                "id": "U2-W4",
                "name": "为什么 化妆 ？",
                "unit": "U2",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U2-W"
        },
        {
                "id": "U2-W5",
                "name": "为什么选 储藏室 ？",
                "unit": "U2",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U2-W"
        },
        {
                "id": "U2-W6",
                "name": "WHY：为什么这一案没有密室",
                "unit": "U2",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U2-W"
        },
        {
                "id": "U2-W7",
                "name": "为什么头放在 畝傍自己的箱子 上？",
                "unit": "U2",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U2-W"
        },
        {
                "id": "U2-W8",
                "name": "为什么 凶手会失算 （头先被发现）？",
                "unit": "U2",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U2-W"
        },
        {
                "id": "U2-W9",
                "name": "这一案在 比拟系统 里对应哪一部？",
                "unit": "U2",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U2-W"
        },
        {
                "id": "U3-E1",
                "name": "房门根本没锁 ——凶手离开时忘了／不必锁",
                "unit": "U3",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U3-E"
        },
        {
                "id": "U3-E2",
                "name": "凶手故意不锁 → 让尸体 更早被发现",
                "unit": "U3",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U3-E"
        },
        {
                "id": "U3-E3",
                "name": "不锁门是为了让夕颜能进去 （她是第一发现人）",
                "unit": "U3",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U3-E"
        },
        {
                "id": "U3-E4",
                "name": "静马 自己 没锁（在洗澡，放松警惕）",
                "unit": "U3",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U3-E"
        },
        {
                "id": "U3-E5",
                "name": "凶手 有钥匙 （内部人员）",
                "unit": "U3",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U3-E"
        },
        {
                "id": "U3-E6",
                "name": "凶手 被静马放入 （熟人，静马开门）",
                "unit": "U3",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U3-E"
        },
        {
                "id": "U3-E7",
                "name": "浴室是关键 ——裸身＝无防备，且 凶器可藏于浴室",
                "unit": "U3",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U3-E"
        },
        {
                "id": "U3-E8",
                "name": "水声是凶手开的 （掩盖动静）",
                "unit": "U3",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U3-E"
        },
        {
                "id": "U3-E9",
                "name": "冷水 是刻意的 → 加速冷却／干扰死亡时间",
                "unit": "U3",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U3-E"
        },
        {
                "id": "U3-E10",
                "name": "冷水是 随手 （凶手没注意冷热）",
                "unit": "U3",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U3-E"
        },
        {
                "id": "U3-E11",
                "name": "隔音设施 使作案不被人听见",
                "unit": "U3",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U3-E"
        },
        {
                "id": "U3-E12",
                "name": "凶手 从浴室窗户／通风口 出入",
                "unit": "U3",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U3-E"
        },
        {
                "id": "U3-F1",
                "name": "斩首只为\"证明自我\" ——除此之外无必然性",
                "unit": "U3",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U3-F"
        },
        {
                "id": "U3-F2",
                "name": "斩首＝ 国名系列的推进 （静马＝《西班牙披肩之谜》）",
                "unit": "U3",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U3-F"
        },
        {
                "id": "U3-F3",
                "name": "不拿走头 ＝无\"隐藏身份\"的需要",
                "unit": "U3",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U3-F"
        },
        {
                "id": "U3-F4",
                "name": "不拿走头 ＝凶手 已不需要 制造错置",
                "unit": "U3",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U3-F"
        },
        {
                "id": "U3-F5",
                "name": "赤裸 ＝比拟的一部分",
                "unit": "U3",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U3-F"
        },
        {
                "id": "U3-F6",
                "name": "赤裸 ＝削弱反抗／羞辱",
                "unit": "U3",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U3-F"
        },
        {
                "id": "U3-F7",
                "name": "赤裸 ＝凶手 在浴室行凶的必然结果 （洗澡时遇袭）",
                "unit": "U3",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U3-F"
        },
        {
                "id": "U3-F8",
                "name": "\"怠慢\" ＝凶手 已无余力 （计划推进过快／露出破绽）",
                "unit": "U3",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U3-F"
        },
        {
                "id": "U3-F9",
                "name": "\"怠慢\" ＝ 刻意 的降调（前文太华丽，此处做反差）",
                "unit": "U3",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U3-F"
        },
        {
                "id": "U3-F10",
                "name": "「 浴池中的新郎 」＝ 婚礼意象 （静马爱着夕颜 U3-P13）",
                "unit": "U3",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U3-F"
        },
        {
                "id": "U3-G1",
                "name": "畝傍没死 （他真的走向静马房间）",
                "unit": "U3",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U3-G"
        },
        {
                "id": "U3-G2",
                "name": "⭐ 凶手顶着多侍摩的头 （穿大一号的衣服）",
                "unit": "U3",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U3-G"
        },
        {
                "id": "U3-G3",
                "name": "雾绘 扮的（她个子矮 → 需要垫高）",
                "unit": "U3",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U3-G"
        },
        {
                "id": "U3-G4",
                "name": "那不是畝傍，是 别的活人 （身形相似者）",
                "unit": "U3",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U3-G"
        },
        {
                "id": "U3-G5",
                "name": "夕颜 看错了 （走廊很黑，只看到侧脸）",
                "unit": "U3",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U3-G"
        },
        {
                "id": "U3-G6",
                "name": "夕颜 撒谎 （她另有所图）",
                "unit": "U3",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U3-G"
        },
        {
                "id": "U3-G7",
                "name": "⭐ 凶手故意让夕颜看到 （制造\"畝傍幽灵\"的证词）",
                "unit": "U3",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U3-G"
        },
        {
                "id": "U3-G8",
                "name": "多侍摩的头被跨单元复用 （U-2 柜子 → U-3 头顶）",
                "unit": "U3",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U3-G"
        },
        {
                "id": "U3-G9",
                "name": "目击时间在 12 点过后 → 与死亡时间 0:00–1:00 吻合",
                "unit": "U3",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U3-G"
        },
        {
                "id": "U3-G10",
                "name": "静马 请侦探 ＝他察觉危险",
                "unit": "U3",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U3-G"
        },
        {
                "id": "U3-G11",
                "name": "静马 敌视侦探 ＝他害怕\"命运使者\"",
                "unit": "U3",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U3-G"
        },
        {
                "id": "U3-G12",
                "name": "静马爱夕颜 → 他死的 动机侧 支点",
                "unit": "U3",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U3-G"
        },
        {
                "id": "U3-G13",
                "name": "拉丁文古书 （教堂圣坛桌内）＝ ？",
                "unit": "U3",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U3-G"
        },
        {
                "id": "U3-G14",
                "name": "百合花纹瓷砖（U3-P06）↔ 便笺百合花（H28）",
                "unit": "U3",
                "fam": "G",
                "fam_name": "场景与时机",
                "fam_label": "U3-G"
        },
        {
                "id": "U3-M1",
                "name": "国名系列推进 （静马＝《西班牙披肩之谜》）",
                "unit": "U3",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U3-M"
        },
        {
                "id": "U3-M2",
                "name": "证明自我 （斩首只剩这个必然性）",
                "unit": "U3",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U3-M"
        },
        {
                "id": "U3-M3",
                "name": "灭口 （静马察觉／他请了侦探）",
                "unit": "U3",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U3-M"
        },
        {
                "id": "U3-M4",
                "name": "私怨 （他敌视侦探、与夕颜义兄妹）",
                "unit": "U3",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U3-M"
        },
        {
                "id": "U3-M5",
                "name": "静马爱着夕颜 → 情杀／嫉妒",
                "unit": "U3",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U3-M"
        },
        {
                "id": "U3-M6",
                "name": "制造假证言 （故意让夕颜看到\"畝傍幽灵\"）",
                "unit": "U3",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U3-M"
        },
        {
                "id": "U3-M7",
                "name": "降调／稳妥 （凶手已选\"稳妥方法\"）",
                "unit": "U3",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U3-M"
        },
        {
                "id": "U3-M8",
                "name": "羞辱 （赤裸）",
                "unit": "U3",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U3-M"
        },
        {
                "id": "U3-M9",
                "name": "\"浴池中的新郎\" （婚礼意象）",
                "unit": "U3",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U3-M"
        },
        {
                "id": "U3-M10",
                "name": "无动机／疯狂",
                "unit": "U3",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U3-M"
        },
        {
                "id": "U3-M11",
                "name": "受雇／被指使",
                "unit": "U3",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U3-M"
        },
        {
                "id": "U3-M12",
                "name": "元层（艺／言／敬）",
                "unit": "U3",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U3-M"
        },
        {
                "id": "U3-P01",
                "name": "静马 全身赤裸 死于 浴室 （各房间配有浴室）",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-P02",
                "name": "头身同处 浴室（⭕ 首次）",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-P03",
                "name": "后脑被击打、遗容安详",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-P04",
                "name": "死亡时间 0:00–1:00 （半夜）",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-P05",
                "name": "水龙头没关 ，水声如瀑布 → 掩盖动静 ； 流的是冷水 → 浴室寒冷彻骨、蒸汽散尽",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-P06",
                "name": "浴室 最近改造过 ，光泽犹存； 每四块浅茶色瓷砖中有一块印百合花纹",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-P07",
                "name": "房间没上锁 ——而夕颜明言「 平时房门总是锁着的 」",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-P08",
                "name": "第一发现人＝ 夕颜 （开门听到水声→跑向浴室→尖叫昏倒）；日纱闻声赶来，在浴室入口发现她",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-P10",
                "name": "各房间有 隔音设施 → 夕颜「连淋浴的声音都没听到」",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-P11",
                "name": "斩首\"很怠慢\"",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-P12",
                "name": "凶手没拿走头 ，把它留在现场",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-P13",
                "name": "静马 爱着夕颜",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-P14",
                "name": "静马 敌视侦探 （对香月纠缠、见木更津即失态）； 他在害怕 （眼窝深陷、憔悴）",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-P15",
                "name": "静马 请了侦探 （麦卡托；香月以为他会找\"河原町侦探\"）",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-P16",
                "name": "万里绘在 教堂圣坛的桌子里面 捡到一本 拉丁文古书 （三根细绳装订）→ 木更津 神色严肃",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-P17",
                "name": "木更津 当日离城 （入山苦修）",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-P18",
                "name": "「 浴池中的新郎 」（香月的联想）",
                "unit": "U3",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U3-P"
        },
        {
                "id": "U3-S1",
                "name": "雾绘",
                "unit": "U3",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U3-S"
        },
        {
                "id": "U3-S2",
                "name": "日纱簇（绢代）",
                "unit": "U3",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U3-S"
        },
        {
                "id": "U3-S3",
                "name": "香月",
                "unit": "U3",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U3-S"
        },
        {
                "id": "U3-S4",
                "name": "木更津",
                "unit": "U3",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U3-S"
        },
        {
                "id": "U3-S5",
                "name": "夕颜",
                "unit": "U3",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U3-S"
        },
        {
                "id": "U3-S6",
                "name": "菅彦",
                "unit": "U3",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U3-S"
        },
        {
                "id": "U3-S7",
                "name": "双胞胎",
                "unit": "U3",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U3-S"
        },
        {
                "id": "U3-S8",
                "name": "宫古",
                "unit": "U3",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U3-S"
        },
        {
                "id": "U3-S9",
                "name": "椎月",
                "unit": "U3",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U3-S"
        },
        {
                "id": "U3-S10",
                "name": "畝傍（未死）",
                "unit": "U3",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U3-S"
        },
        {
                "id": "U3-W1",
                "name": "为什么 头身同处 （与前两案相反）？",
                "unit": "U3",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U3-W"
        },
        {
                "id": "U3-W2",
                "name": "为什么 不拿走头 ？",
                "unit": "U3",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U3-W"
        },
        {
                "id": "U3-W3",
                "name": "为什么 赤裸 ？",
                "unit": "U3",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U3-W"
        },
        {
                "id": "U3-W4",
                "name": "为什么 不锁门 （平时总锁）？",
                "unit": "U3",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U3-W"
        },
        {
                "id": "U3-W5",
                "name": "为什么 开水龙头 ？",
                "unit": "U3",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U3-W"
        },
        {
                "id": "U3-W6",
                "name": "⭐ 为什么 让夕颜看到\"畝傍幽灵\" ？",
                "unit": "U3",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U3-W"
        },
        {
                "id": "U3-W7",
                "name": "为什么这一案 \"怠慢\" ？",
                "unit": "U3",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U3-W"
        },
        {
                "id": "U3-W8",
                "name": "这一案在 比拟系统 里对应哪一部？",
                "unit": "U3",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U3-W"
        },
        {
                "id": "U4-E1",
                "name": "头 在棺中被斩下 （棺内有切痕）",
                "unit": "U4",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U4-E"
        },
        {
                "id": "U4-E2",
                "name": "头 在棺外被斩下 再放回",
                "unit": "U4",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U4-E"
        },
        {
                "id": "U4-E3",
                "name": "斩首需要 开棺 → 需能进入地下置棺室者",
                "unit": "U4",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U4-E"
        },
        {
                "id": "U4-E4",
                "name": "置棺室 阶梯宽广 → 便于搬运棺椁／作业",
                "unit": "U4",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U4-E"
        },
        {
                "id": "U4-E5",
                "name": "冷冻 是为保存头的 可用性 （防腐）",
                "unit": "U4",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U4-E"
        },
        {
                "id": "U4-E6",
                "name": "冷冻 是为 干扰死亡时间",
                "unit": "U4",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U4-E"
        },
        {
                "id": "U4-E7",
                "name": "头被冷冻 → 警方 误判腐坏程度",
                "unit": "U4",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U4-E"
        },
        {
                "id": "U4-E8",
                "name": "无指纹 ＝凶手戴手套／擦拭",
                "unit": "U4",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U4-E"
        },
        {
                "id": "U4-E9",
                "name": "无指纹 ＝时间久远自然消失",
                "unit": "U4",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U4-E"
        },
        {
                "id": "U4-E10",
                "name": "白色装束 ＝入殓时的寿衣（正常）",
                "unit": "U4",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U4-E"
        },
        {
                "id": "U4-E11",
                "name": "白色装束 ＝凶手 刻意 换上",
                "unit": "U4",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U4-E"
        },
        {
                "id": "U4-E12",
                "name": "切下头后 放回棺内 （原作未明说放回时点）",
                "unit": "U4",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U4-E"
        },
        {
                "id": "U4-F1",
                "name": "头被冷冻是为了保存（等一个月后使用）",
                "unit": "U4",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U4-F"
        },
        {
                "id": "U4-F2",
                "name": "头被取出是在 U-2 之前——冷冻库／入殓所是关键场所",
                "unit": "U4",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U4-F"
        },
        {
                "id": "U4-F3",
                "name": "U-2／U-3 使用这颗头，与斩首者可以是同一人也可以是不同人",
                "unit": "U4",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U4-F"
        },
        {
                "id": "U4-M1",
                "name": "⭐ 为一个月后的计划挥下第一刀 （准备道具）",
                "unit": "U4",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U4-M"
        },
        {
                "id": "U4-M2",
                "name": "国名系列推进 （多侍摩＝《希腊棺材之谜》）",
                "unit": "U4",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U4-M"
        },
        {
                "id": "U4-M3",
                "name": "\"无人认领的所有格\" ——那句\"计划\"是谁的？由 L5 认领",
                "unit": "U4",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U4-M"
        },
        {
                "id": "U4-M4",
                "name": "海顿式的模仿 （死后头被取走）",
                "unit": "U4",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U4-M"
        },
        {
                "id": "U4-M5",
                "name": "侮辱／亵渎 尸体",
                "unit": "U4",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U4-M"
        },
        {
                "id": "U4-M6",
                "name": "隐藏真正的死因 （砒霜）",
                "unit": "U4",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U4-M"
        },
        {
                "id": "U4-M7",
                "name": "继承／遗嘱",
                "unit": "U4",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U4-M"
        },
        {
                "id": "U4-M8",
                "name": "冷冻＝保存道具 （供 U-2／U-3 使用）",
                "unit": "U4",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U4-M"
        },
        {
                "id": "U4-M9",
                "name": "无动机／疯狂",
                "unit": "U4",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U4-M"
        },
        {
                "id": "U4-M10",
                "name": "元层（艺／言／敬）",
                "unit": "U4",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U4-M"
        },
        {
                "id": "U4-P01",
                "name": "多侍摩 约死于三十天前 （一个月前），确认已死",
                "unit": "U4",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U4-P"
        },
        {
                "id": "U4-P02",
                "name": "需解释",
                "unit": "U4",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U4-P"
        },
        {
                "id": "U4-P03",
                "name": "需解释",
                "unit": "U4",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U4-P"
        },
        {
                "id": "U4-P04",
                "name": "头经冷冻库保存 → 只有头部腐烂特别迟缓",
                "unit": "U4",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U4-P"
        },
        {
                "id": "U4-P06",
                "name": "头 多半是在棺中被斩下 ； 棺木内侧留有状似切痕的遗迹",
                "unit": "U4",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U4-P"
        },
        {
                "id": "U4-P07",
                "name": "死因＝砒霜中毒 （慢性，连续数月）；对外称\"病故\"",
                "unit": "U4",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U4-P"
        },
        {
                "id": "U4-P08",
                "name": "警方 没能从棺内棺外检出指纹",
                "unit": "U4",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U4-P"
        },
        {
                "id": "U4-P09",
                "name": "棺盖刻有 \"TAJIMA·I\"",
                "unit": "U4",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U4-P"
        },
        {
                "id": "U4-P10",
                "name": "棺材在 地下置棺室 最右边；旁为绢代之棺； 阶梯造得宽广 （便于搬入）",
                "unit": "U4",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U4-P"
        },
        {
                "id": "U4-P11",
                "name": "侧旁 绢代夫人的棺材 也在（而绢代\"两年前因心脏病去世\"＝谎言，L2525）",
                "unit": "U4",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U4-P"
        },
        {
                "id": "U4-P12",
                "name": "遗嘱 按亲疏均分 ，未偏向特定人",
                "unit": "U4",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U4-P"
        },
        {
                "id": "U4-P13",
                "name": "木更津 开棺即崩溃 → 当傍晚 入山苦修 离城",
                "unit": "U4",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U4-P"
        },
        {
                "id": "U4-P14",
                "name": "「 为一个月后的计划挥下第一刀 」",
                "unit": "U4",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U4-P"
        },
        {
                "id": "U4-P15",
                "name": "入殓所／置棺室 比想象宽敞 ，有空地",
                "unit": "U4",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U4-P"
        },
        {
                "id": "U4-P16",
                "name": "菅彦 不愿参与开棺 ，向后退一步",
                "unit": "U4",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U4-P"
        },
        {
                "id": "U4-S1",
                "name": "日纱簇（绢代）",
                "unit": "U4",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U4-S"
        },
        {
                "id": "U4-S2",
                "name": "多侍摩本人 （P4 设计）",
                "unit": "U4",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U4-S"
        },
        {
                "id": "U4-S3",
                "name": "香月",
                "unit": "U4",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U4-S"
        },
        {
                "id": "U4-S4",
                "name": "菅彦",
                "unit": "U4",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U4-S"
        },
        {
                "id": "U4-S5",
                "name": "雾绘",
                "unit": "U4",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U4-S"
        },
        {
                "id": "U4-S6",
                "name": "宫古",
                "unit": "U4",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U4-S"
        },
        {
                "id": "U4-S7",
                "name": "夕颜",
                "unit": "U4",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U4-S"
        },
        {
                "id": "U4-S8",
                "name": "主治医生／律师下中西",
                "unit": "U4",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U4-S"
        },
        {
                "id": "U4-W1",
                "name": "WHY：为什么斩首发生在死后「三天后」",
                "unit": "U4",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U4-W"
        },
        {
                "id": "U4-W2",
                "name": "WHY：为什么要冷冻保存",
                "unit": "U4",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U4-W"
        },
        {
                "id": "U5-E1",
                "name": "凶手 在船上/岸边 斩首后让船漂走",
                "unit": "U5",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U5-E"
        },
        {
                "id": "U5-E2",
                "name": "凶手 划船到湖心 杀人后划回",
                "unit": "U5",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U5-E"
        },
        {
                "id": "U5-E3",
                "name": "船原本绑在码头上 （麦卡托明言）→ 是 麦卡托 让它漂走的",
                "unit": "U5",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U5-E"
        },
        {
                "id": "U5-E4",
                "name": "凶手 不会划船 ／无法让船返回 → 只能让它漂",
                "unit": "U5",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U5-E"
        },
        {
                "id": "U5-E5",
                "name": "凶手 故意让船漂走 （延迟发现）",
                "unit": "U5",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U5-E"
        },
        {
                "id": "U5-E6",
                "name": "⭐ 一号船有破洞 → 凶手可能原计划用一号船 （因破洞改用二号）",
                "unit": "U5",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U5-E"
        },
        {
                "id": "U5-E7",
                "name": "一号船破洞 是凶手弄的 （毁掉退路/制造选择）",
                "unit": "U5",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U5-E"
        },
        {
                "id": "U5-E8",
                "name": "五十米 距离 → 岸上看不清，需 划船确认",
                "unit": "U5",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U5-E"
        },
        {
                "id": "U5-E9",
                "name": "尸体 留在湖心 未搬回（麦卡托主张）",
                "unit": "U5",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U5-E"
        },
        {
                "id": "U5-E10",
                "name": "湖是\"密室\"的变体 （无水路进不去）",
                "unit": "U5",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U5-E"
        },
        {
                "id": "U5-E11",
                "name": "凶手 约的是 2 点 （便条明确）",
                "unit": "U5",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U5-E"
        },
        {
                "id": "U5-E12",
                "name": "便条用左手写 （字迹拙劣）→ 掩饰笔迹",
                "unit": "U5",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U5-E"
        },
        {
                "id": "U5-F1",
                "name": "便条是 凶手写的",
                "unit": "U5",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U5-F"
        },
        {
                "id": "U5-F2",
                "name": "便条是 双胞胎之一写的 （玩笑/秘密游戏）",
                "unit": "U5",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U5-F"
        },
        {
                "id": "U5-F3",
                "name": "\"秘密\"二字是给双胞胎看的 （利用其心智）",
                "unit": "U5",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U5-F"
        },
        {
                "id": "U5-F4",
                "name": "示意图很简略 ＝考虑到要让姐妹俩理解",
                "unit": "U5",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U5-F"
        },
        {
                "id": "U5-F5",
                "name": "便条 被放在袖兜里 → 凶手 没想藏 （或来不及）",
                "unit": "U5",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U5-F"
        },
        {
                "id": "U5-F6",
                "name": "便条 被留下 是凶手 故意 （作为签名/预告）",
                "unit": "U5",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U5-F"
        },
        {
                "id": "U5-F7",
                "name": "凶手 约了两个人 却只杀了两个 → 没有\"多杀一个\"的必要",
                "unit": "U5",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U5-F"
        },
        {
                "id": "U5-F8",
                "name": "双胞胎 一起赴约 （从不分开）→ 凶手 必须一次杀两个",
                "unit": "U5",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U5-F"
        },
        {
                "id": "U5-F9",
                "name": "凶手 本只想约一个 ，结果来了两个",
                "unit": "U5",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U5-F"
        },
        {
                "id": "U5-F10",
                "name": "凶手是 双胞胎信任的人",
                "unit": "U5",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U5-F"
        },
        {
                "id": "U5-M1",
                "name": "纯粹的模仿 ——模仿前案，凑成一对",
                "unit": "U5",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U5-M"
        },
        {
                "id": "U5-M2",
                "name": "国名系列推进 （双胞胎＝《暹罗连体人之谜》，二人共占一部）",
                "unit": "U5",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U5-M"
        },
        {
                "id": "U5-M3",
                "name": "🆕 因人设典 vs 因典杀人 （见 §二）",
                "unit": "U5",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U5-M"
        },
        {
                "id": "U5-M4",
                "name": "灭口 （她们看到了什么）",
                "unit": "U5",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U5-M"
        },
        {
                "id": "U5-M5",
                "name": "为了\"凑数\" （需要十部覆盖十人）",
                "unit": "U5",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U5-M"
        },
        {
                "id": "U5-M6",
                "name": "赤色春衫 ＝有意为之（意象/演出）",
                "unit": "U5",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U5-M"
        },
        {
                "id": "U5-M7",
                "name": "无动机／疯狂",
                "unit": "U5",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U5-M"
        },
        {
                "id": "U5-M8",
                "name": "铲除继承顺位 （有马之女）",
                "unit": "U5",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U5-M"
        },
        {
                "id": "U5-M9",
                "name": "\"天使\"的毁灭 （拉斐尔的天使是我们杀死的）",
                "unit": "U5",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U5-M"
        },
        {
                "id": "U5-M10",
                "name": "元层（艺／言／敬）",
                "unit": "U5",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U5-M"
        },
        {
                "id": "U5-P01",
                "name": "双胞胎 一同 被斩首，两具 完全相同 的胴体在小船中",
                "unit": "U5",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U5-P"
        },
        {
                "id": "U5-P02",
                "name": "二人皆穿赤色春衫",
                "unit": "U5",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U5-P"
        },
        {
                "id": "U5-P05",
                "name": "湖心距岸 约五十米 （看似很近，实则距离不短）",
                "unit": "U5",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U5-P"
        },
        {
                "id": "U5-P07",
                "name": "二人是 被约出来的 ——「那对双胞胎是很容易约出来的吧， 她们连怀疑都不懂 」（麦卡托）",
                "unit": "U5",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U5-P"
        },
        {
                "id": "U5-P08",
                "name": "「宛如 没有了头的日本人偶 」",
                "unit": "U5",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U5-P"
        },
        {
                "id": "U5-P09",
                "name": "「 蝶舞其上的牡丹花 被颈项流出的鲜血染红了」",
                "unit": "U5",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U5-P"
        },
        {
                "id": "U5-P10",
                "name": "⚠️ 头滚落声「 咕噜。咕噜。 」→「像 西瓜 滚来滚去」→「 然而，现在是冬天 」",
                "unit": "U5",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U5-P"
        },
        {
                "id": "U5-P11",
                "name": "麦卡托第一个可能的案子就是这起 （第5天登场，U-1～U-4 均不在场）",
                "unit": "U5",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U5-P"
        },
        {
                "id": "U5-P12",
                "name": "木更津不在 （第4天下午离城入山，第7天才归）",
                "unit": "U5",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U5-P"
        },
        {
                "id": "U5-P13",
                "name": "香月无 alibi （16.1 修正——\"咖啡馆 alibi\"覆盖的是第7天，不是第5天）",
                "unit": "U5",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U5-P"
        },
        {
                "id": "U5-P14",
                "name": "双胞胎 心智幼稚、不警戒陌生人 → 本单元 筛不掉人 （16.5）",
                "unit": "U5",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U5-P"
        },
        {
                "id": "U5-P15",
                "name": "尸体被 留在湖心 （没搬回岸上）",
                "unit": "U5",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U5-P"
        },
        {
                "id": "U5-P16",
                "name": "二人 共占一部 国名作品（《暹罗连体人之谜》）——十部覆盖十人",
                "unit": "U5",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U5-P"
        },
        {
                "id": "U5-S1",
                "name": "香月",
                "unit": "U5",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U5-S"
        },
        {
                "id": "U5-S2",
                "name": "麦卡托",
                "unit": "U5",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U5-S"
        },
        {
                "id": "U5-S3",
                "name": "日纱簇",
                "unit": "U5",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U5-S"
        },
        {
                "id": "U5-S4",
                "name": "雾绘",
                "unit": "U5",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U5-S"
        },
        {
                "id": "U5-S5",
                "name": "夕颜",
                "unit": "U5",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U5-S"
        },
        {
                "id": "U5-S6",
                "name": "菅彦",
                "unit": "U5",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U5-S"
        },
        {
                "id": "U5-S7",
                "name": "椎月",
                "unit": "U5",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U5-S"
        },
        {
                "id": "U5-S8",
                "name": "木更津",
                "unit": "U5",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U5-S"
        },
        {
                "id": "U5-W1",
                "name": "WHY：为什么偏偏是双胞胎（因人设典）",
                "unit": "U5",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U5-W"
        },
        {
                "id": "U5-W2",
                "name": "WHY：为什么偏偏是双胞胎（因典杀人）",
                "unit": "U5",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U5-W"
        },
        {
                "id": "U6-E1",
                "name": "头放唱片上＝ 比拟《美国枪之谜》 （\"日纱\"＝美国枪）",
                "unit": "U6",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U6-E"
        },
        {
                "id": "U6-E2",
                "name": "头放唱片上＝ 莎乐美／施洗约翰的完成 （圆盆）",
                "unit": "U6",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U6-E"
        },
        {
                "id": "U6-E3",
                "name": "唱片 是凶手放的 （从别处取来，本已\"遗失\"）",
                "unit": "U6",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U6-E"
        },
        {
                "id": "U6-E4",
                "name": "唱片 一直在日纱房里 （\"遗失\"是误认）",
                "unit": "U6",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U6-E"
        },
        {
                "id": "U6-E5",
                "name": "\"遗失\"是凶手制造的 （为的是后来\"找到\"时形成对照）",
                "unit": "U6",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U6-E"
        },
        {
                "id": "U6-E6",
                "name": "凶手 先用唱片 ，后放头",
                "unit": "U6",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U6-E"
        },
        {
                "id": "U6-E7",
                "name": "凌晨两点 动手 → 用人区无人走动",
                "unit": "U6",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U6-E"
        },
        {
                "id": "U6-E8",
                "name": "尸体 未被隐藏 （与全书气质一致）",
                "unit": "U6",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U6-E"
        },
        {
                "id": "U6-E9",
                "name": "尸身 穿便装、被随意丢弃 → 与头的\"郑重摆放\" 反差",
                "unit": "U6",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U6-E"
        },
        {
                "id": "U6-E10",
                "name": "现场的 八帖小房间 → 杀人后 无法长时间停留",
                "unit": "U6",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U6-E"
        },
        {
                "id": "U6-E11",
                "name": "唱片＝\"圆盆\" 是凶手 有意选的 （不是随手）",
                "unit": "U6",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U6-E"
        },
        {
                "id": "U6-F1",
                "name": "死者＝ 椎月 （顶着\"日纱\"之名）",
                "unit": "U6",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U6-F"
        },
        {
                "id": "U6-F2",
                "name": "\"日纱\"＝ 绢代 （L4）",
                "unit": "U6",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U6-F"
        },
        {
                "id": "U6-F3",
                "name": "⛔ \"日纱\"＝ 椎月 （L3）",
                "unit": "U6",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U6-F"
        },
        {
                "id": "U6-F4",
                "name": "多人轮演 （Q5）",
                "unit": "U6",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U6-F"
        },
        {
                "id": "U6-F5",
                "name": "戒指是 她自己的 （订婚戒指，戴了数十年）",
                "unit": "U6",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U6-F"
        },
        {
                "id": "U6-F6",
                "name": "戒指是 凶手放的 （栽赃/提示）",
                "unit": "U6",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U6-F"
        },
        {
                "id": "U6-F7",
                "name": "戒指＝身份的物证 （与 H28 便笺、H30 额发同族）",
                "unit": "U6",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U6-F"
        },
        {
                "id": "U6-F8",
                "name": "多侍摩 知道 日纱就是椎月，却强迫女儿扮用人",
                "unit": "U6",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U6-F"
        },
        {
                "id": "U6-F9",
                "name": "凶手 知道 「日纱＝椎月」这一 可被利用的误认 （🔴 D-20 ：这是陷阱表面，不是真身份）",
                "unit": "U6",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U6-F"
        },
        {
                "id": "U6-F10",
                "name": "🔴 \"日纱（椎月）不走运\" ——她 一生没过过一天好日子 ； 其实才五十出头，可日纱看着更老",
                "unit": "U6",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U6-F"
        },
        {
                "id": "U6-M1",
                "name": "灭口 （她知道凶手的身份）",
                "unit": "U6",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U6-M"
        },
        {
                "id": "U6-M2",
                "name": "⭐ 她本就在名单上 （香月：「 我也认为其中应该有它的必然性 」）",
                "unit": "U6",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U6-M"
        },
        {
                "id": "U6-M3",
                "name": "国名系列推进 （\"日纱\"＝《美国枪之谜》）",
                "unit": "U6",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U6-M"
        },
        {
                "id": "U6-M4",
                "name": "⭐ 她体内流着今镜家的血脉 （U6-F1）→ 她 本来就该在名单上",
                "unit": "U6",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U6-M"
        },
        {
                "id": "U6-M5",
                "name": "莎乐美母题的完成 （圆盆）",
                "unit": "U6",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U6-M"
        },
        {
                "id": "U6-M6",
                "name": "\"不走运\" ——她一生没过过一天好日子",
                "unit": "U6",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U6-M"
        },
        {
                "id": "U6-M7",
                "name": "偶然 （凶手临时起意）",
                "unit": "U6",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U6-M"
        },
        {
                "id": "U6-M8",
                "name": "无动机／疯狂",
                "unit": "U6",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U6-M"
        },
        {
                "id": "U6-M9",
                "name": "为了\"凑数\" （需要十部覆盖十人）",
                "unit": "U6",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U6-M"
        },
        {
                "id": "U6-M10",
                "name": "元层（艺／言／敬）",
                "unit": "U6",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U6-M"
        },
        {
                "id": "U6-P01",
                "name": "头颅摆在 LP 唱片《死神与少女》之上",
                "unit": "U6",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U6-P"
        },
        {
                "id": "U6-P08",
                "name": "右手无名指戴 银色指环 （订婚戒指风格），刻 \"SHIITSUKI\"",
                "unit": "U6",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U6-P"
        },
        {
                "id": "U6-P09",
                "name": "死者 顶着\"日纱\"的名字活了很久 （身份错置最露骨处）",
                "unit": "U6",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U6-P"
        },
        {
                "id": "U6-P10",
                "name": "辻村的困惑： 她只是用人，与今镜家血统无缘",
                "unit": "U6",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U6-P"
        },
        {
                "id": "U6-P11",
                "name": "香月的反驳：「 我也认为其中应该有它的必然性 」（⛔ 不接受\"偶然\")",
                "unit": "U6",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U6-P"
        },
        {
                "id": "U6-P12",
                "name": "木更津 不在 （第4天下午离城，第7天才归）",
                "unit": "U6",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U6-P"
        },
        {
                "id": "U6-P13",
                "name": "需解释",
                "unit": "U6",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U6-P"
        },
        {
                "id": "U6-P14",
                "name": "香月 alibi ：❌ 无记录（13.6 判定本单元 未挂科 ）",
                "unit": "U6",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U6-P"
        },
        {
                "id": "U6-S1",
                "name": "香月",
                "unit": "U6",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U6-S"
        },
        {
                "id": "U6-S2",
                "name": "麦卡托",
                "unit": "U6",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U6-S"
        },
        {
                "id": "U6-S3",
                "name": "日纱簇（绢代）",
                "unit": "U6",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U6-S"
        },
        {
                "id": "U6-S4",
                "name": "雾绘",
                "unit": "U6",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U6-S"
        },
        {
                "id": "U6-S5",
                "name": "夕颜",
                "unit": "U6",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U6-S"
        },
        {
                "id": "U6-S6",
                "name": "菅彦",
                "unit": "U6",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U6-S"
        },
        {
                "id": "U6-W1",
                "name": "WHY：死者只是个用人，为什么必须死",
                "unit": "U6",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U6-W"
        },
        {
                "id": "U6-W2",
                "name": "WHY：为什么头很郑重、身体很随便",
                "unit": "U6",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U6-W"
        },
        {
                "id": "U7-E1",
                "name": "麦卡托＝ 《罗马帽子之谜》 （大礼帽）",
                "unit": "U7",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U7-E"
        },
        {
                "id": "U7-E2",
                "name": "菅彦＝ 《埃及十字架之谜》 （十字架）",
                "unit": "U7",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U7-E"
        },
        {
                "id": "U7-E3",
                "name": "俄罗斯十字架 （而非普通十字架）→ 更精确的比拟",
                "unit": "U7",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U7-E"
        },
        {
                "id": "U7-E4",
                "name": "三米高处 → 需要 梯子/机械 ，且 凶手必须能作业",
                "unit": "U7",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U7-E"
        },
        {
                "id": "U7-E5",
                "name": "门没锁 → 凶手可自由进出",
                "unit": "U7",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U7-E"
        },
        {
                "id": "U7-E6",
                "name": "门没锁 ＝麦卡托 自己没锁 （他太自信）",
                "unit": "U7",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U7-E"
        },
        {
                "id": "U7-E7",
                "name": "门没锁 ＝凶手离开时故意（与\"展示\"同族）",
                "unit": "U7",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U7-E"
        },
        {
                "id": "U7-E8",
                "name": "头放 桌上 （非隐藏）",
                "unit": "U7",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U7-E"
        },
        {
                "id": "U7-E9",
                "name": "不到一小时前 死亡 → 凶手 就在宅内、就在附近",
                "unit": "U7",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U7-E"
        },
        {
                "id": "U7-E10",
                "name": "雾绘 自刎 （右手握砍刀）",
                "unit": "U7",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U7-E"
        },
        {
                "id": "U7-E11",
                "name": "雾绘 非自刎 （被伪装成自刎）",
                "unit": "U7",
                "fam": "E",
                "fam_name": "事件与手法",
                "fam_label": "U7-E"
        },
        {
                "id": "U7-F1",
                "name": "⭐ 齿轮",
                "unit": "U7",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U7-F"
        },
        {
                "id": "U7-F2",
                "name": "⭐ \"无尾晚礼服\"",
                "unit": "U7",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U7-F"
        },
        {
                "id": "U7-F3",
                "name": "⭐ \"还在说着玩笑话\"",
                "unit": "U7",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U7-F"
        },
        {
                "id": "U7-F4",
                "name": "⭐ 镇魂曲第三乐章",
                "unit": "U7",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U7-F"
        },
        {
                "id": "U7-F5",
                "name": "⭐ \"胜方雾绘\"",
                "unit": "U7",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U7-F"
        },
        {
                "id": "U7-F6",
                "name": "⭐ \"——闭幕。\"",
                "unit": "U7",
                "fam": "F",
                "fam_name": "物证与比拟",
                "fam_label": "U7-F"
        },
        {
                "id": "U7-M1",
                "name": "⭐ 麦卡托＝唯一有能力拆穿的人 （孪生兄＋同顺位竞争者）",
                "unit": "U7",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U7-M"
        },
        {
                "id": "U7-M2",
                "name": "他知道得太多 （他知道身世、他更早察觉真相）",
                "unit": "U7",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U7-M"
        },
        {
                "id": "U7-M3",
                "name": "国名系列推进 （罗马帽子／埃及十字架）",
                "unit": "U7",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U7-M"
        },
        {
                "id": "U7-M4",
                "name": "为了\"凑数\" （十部覆盖十人）",
                "unit": "U7",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U7-M"
        },
        {
                "id": "U7-M5",
                "name": "⭐ \"她要的是完成，不是逃脱\" ——雾绘 自刎 ＝作品的收尾",
                "unit": "U7",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U7-M"
        },
        {
                "id": "U7-M6",
                "name": "灭口",
                "unit": "U7",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U7-M"
        },
        {
                "id": "U7-M7",
                "name": "无动机／疯狂",
                "unit": "U7",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U7-M"
        },
        {
                "id": "U7-M8",
                "name": "菅彦是为《埃及十字架》而留的 （他本就该在名单上）",
                "unit": "U7",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U7-M"
        },
        {
                "id": "U7-M9",
                "name": "⭐ \"胜方\" ——这是 对局 （木更津语）",
                "unit": "U7",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U7-M"
        },
        {
                "id": "U7-M10",
                "name": "元层（艺／言／敬）",
                "unit": "U7",
                "fam": "M",
                "fam_name": "动机",
                "fam_label": "U7-M"
        },
        {
                "id": "U7-P01",
                "name": "麦卡托死于自己房间",
                "unit": "U7",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U7-P"
        },
        {
                "id": "U7-P06",
                "name": "麦卡托死于不到一小时前 （肌肤保有血色）",
                "unit": "U7",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U7-P"
        },
        {
                "id": "U7-P07",
                "name": "麦卡托知道自己的身世 （木更津：「 他恐怕知道自己的身世。正因为如此，我才认为他不会轻易被人杀掉 」）",
                "unit": "U7",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U7-P"
        },
        {
                "id": "U7-P08",
                "name": "木更津 明确否定\"麦卡托是凶手\" ——「 不是。这样的话不就跟麦卡托君的逻辑一样了吗？ 」",
                "unit": "U7",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U7-P"
        },
        {
                "id": "U7-P09",
                "name": "菅彦被缚礼拜堂十字架，头供圣坛 ； 三米高处 ；手脚呈 T 字 ； 俄罗斯十字架",
                "unit": "U7",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U7-P"
        },
        {
                "id": "U7-P10",
                "name": "木更津：「 《埃及十字架之谜》完成了。 」",
                "unit": "U7",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U7-P"
        },
        {
                "id": "U7-P11",
                "name": "雾绘自刎 （⚠️ L3 结论 ；现象＝ L8204「右手握砍刀」 ）",
                "unit": "U7",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U7-P"
        },
        {
                "id": "U7-P12",
                "name": "香月有 alibi （\"正好就在\"）→ ⛔ L5 挂科处②",
                "unit": "U7",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U7-P"
        },
        {
                "id": "U7-P13",
                "name": "木更津当日归来 （鞍马山）",
                "unit": "U7",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U7-P"
        },
        {
                "id": "U7-P14",
                "name": "⭐ 木更津：「 这是雾绘的美学。她已经到达了顶点。 」",
                "unit": "U7",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U7-P"
        },
        {
                "id": "U7-P15",
                "name": "木更津：「 如果胜方雾绘希望谜团被解开，那我也不得不担起福音传教士的义务吧。 」",
                "unit": "U7",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U7-P"
        },
        {
                "id": "U7-P16",
                "name": "全书末四字： 「——闭幕。」",
                "unit": "U7",
                "fam": "P",
                "fam_name": "现象",
                "fam_label": "U7-P"
        },
        {
                "id": "U7-S1",
                "name": "香月",
                "unit": "U7",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U7-S"
        },
        {
                "id": "U7-S2",
                "name": "木更津",
                "unit": "U7",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U7-S"
        },
        {
                "id": "U7-S3",
                "name": "日纱簇",
                "unit": "U7",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U7-S"
        },
        {
                "id": "U7-S4",
                "name": "雾绘",
                "unit": "U7",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U7-S"
        },
        {
                "id": "U7-S5",
                "name": "夕颜",
                "unit": "U7",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U7-S"
        },
        {
                "id": "U7-S6",
                "name": "麦卡托",
                "unit": "U7",
                "fam": "S",
                "fam_name": "人物",
                "fam_label": "U7-S"
        },
        {
                "id": "U7-W1",
                "name": "WHY：知道身世的人，为什么还是被杀了",
                "unit": "U7",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U7-W"
        },
        {
                "id": "U7-W2",
                "name": "WHY：为什么 U-7 必须死三个人",
                "unit": "U7",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U7-W"
        },
        {
                "id": "U7-W3",
                "name": "WHY：雾绘为什么自刎",
                "unit": "U7",
                "fam": "W",
                "fam_name": "WHY（为何如此）",
                "fam_label": "U7-W"
        }
]

    def b_family_list():
        """返回族列表（按单元 + 族码排序），供档案页族级区渲染。"""
        _out = []
        for _k in sorted(B_FAMILIES.keys(), key=lambda x: (B_FAMILIES[x]["unit"], x)):
            _f = B_FAMILIES[_k]
            _out.append((_k, _f["unit"], _f["code"], _f["name"], _f["count"]))
        return _out

    def b_items_of_family(fam_key):
        """返回某族的全部条目（供下钻）。"""
        return [_it for _it in B_FAMILY_ITEMS if _it["fam_label"] == fam_key]

    def b_search_items(query):
        """搜索条目（编号 + 名称，模糊匹配，任一关键词命中即算）。

        ⚠️ 与 archive_search 同型匹配规则（标题+正文）；此处仅编号+名称。
        ⛔ 返回列表不显示"命中 N 条"（零分母）。
        """
        _q = (query or "").strip()
        if not _q:
            return []
        _kws = [k for k in _q.split() if k]
        if not _kws:
            return []
        _out = []
        for _it in B_FAMILY_ITEMS:
            _hay = _it["id"] + " " + _it["name"]
            if any(_k in _hay for _k in _kws):
                _out.append(_it)
        return _out
