# ============================================================================
# data/w_series.rpy —— 文件 22.5 W 系列（跨单元组合：不同案不同凶手）
# ----------------------------------------------------------------------------
# ★ 定位：真相圣经 §6.3 文件 22 · 22.5「W 系列」的游戏内运行时数据层。
#   按 §6.9.2.4 契约落地：
#     · 稀疏化：W1 连锁清算＝有序链 [(unit, day, killer, evidence, label), ...]
#     · 揭示节奏：P7-b 门控（L5 达成 + ≥3 单元已揭示 + 链上任一环未被证伪）
#     · 证据 token：与文件 25 同格式（行号/Flag/解编号）；22.5 未给行号的环不编造
# ★ 独立一等矩阵化见文件 26「连锁清算矩阵（W 系列 · 方向链 7×12）」——
#   本文件是其运行时数据层；矩阵定义见 脚本/真相圣经/有翼之暗_连锁清算矩阵_文件26_20260930.md
#     · 接入位置：数据层 + AI 注入（优先，元层觉醒提示）；
#       玩家 UI → 远期（DLC 立项时启动），本文件不建屏
#     · 验收锚点：gen_w_series.py --check + "证伪链上任一环 → 整个 P7-b 倒掉"断言
# ★ W1 与 P7 的关系（22.5 原文）：W1 是 P7 的"有方向版本"＝P7 的可证伪升级版；
#   只要证伪链上任一环，此解即倒。判定：✅ 入库为 P7-b（仍作反解，不进谱系图）。
# ★ 数据源纪律：常量由 tools/gen_w_series.py 从 22.5 摘录维护（勿手改常量区）。
# ============================================================================
default w_series_falsified_rings = []   # 运行时被证伪的环（0-based 索引；非持久化）

init -1 python:

    # ── 生成常量区（gen_w_series.py --write-rpy 维护，勿手改）──────────
    W1_CHAIN = [   {   'day': 1,
            'evidence': ['L1617'],
            'killer': '畝傍',
            'label': '畝傍杀伊都·有马（行凶于前夜 3:00–4:00）',
            'unit': 'U-1'},
        {   'day': 3,
            'evidence': ['L3693'],
            'killer': '静马',
            'label': '静马杀畝傍（山部目击上楼·黑色旅行包）',
            'unit': 'U-2'},
        {   'day': 4,
            'evidence': [],
            'killer': 'X（待指认·须死于更晚的案）',
            'label': 'X 杀静马（浴室·死后斩首）',
            'unit': 'U-3'},
        {   'day': 4,
            'evidence': ['R22'],
            'killer': 'X（待指认·须死于更晚的案）',
            'label': 'X 杀多侍摩（开棺单元·一月前毒毙·斩首现于本单元）',
            'unit': 'U-4'},
        {'day': 5, 'evidence': [], 'killer': 'X（待指认·须死于更晚的案）', 'label': 'X 杀双子（湖心小船）', 'unit': 'U-5'},
        {   'day': 6,
            'evidence': ['L6430'],
            'killer': 'X（待指认·须死于更晚的案）',
            'label': 'X 杀「日纱」（头置 LP 唱片）',
            'unit': 'U-6'},
        {   'day': 7,
            'evidence': [],
            'killer': '链条终点·最后一人',
            'label': '终点：最后一人被杀或自刎（W1 骨架原文）',
            'unit': 'U-7'}]
    W2_SEGMENTS = [   {   'covers': ['U-1', 'U-2', 'U-3', 'U-4', 'U-5'],
            'evidence': ['R22'],
            'note': 'R-1 接力规则：死者生前布置，执行者不必在场（Q3/P4 成立的技术原因）',
            'segment': '设计',
            'who': '多侍摩'},
        {   'covers': ['U-2', 'U-3', 'U-4', 'U-5', 'U-6'],
            'evidence': ['Q3'],
            'note': '21.5 推荐主线中段；对应 Q3 分段接力（已有 Q3／T2，此处量化）',
            'segment': '执行',
            'who': '香月'},
        {   'covers': ['U-7'],
            'evidence': [],
            'note': 'U-7 补位待核＝已核设计开放（2026-11-08，文件26 §26.6.2/3）；P10 不作为运行时证据',
            'segment': '补终（待核）',
            'who': '待定（装置／共犯假说不实装）'}]
    W3_PROFILE = {   'evidence': ['M-23'],
        'name': '双核并新型',
        'note': '两个独立动机源并行作案，互不知情（如日纱位为『藏』、香月为『继承』）——与 M-23『三人三心型』同源，但此处是**并行**而非轮演',
        'status': 'warn',
        'verdict': '⚠️ 支线（假设数高）'}
    W4_CONVERGENCE = {   'evidence': ['21.3', '22.8.2', '16.8'],
        'first_last': {   'U1∩U7(ok)': ['日纱位'],
                          'U1∩U7(ok_warn)': ['日纱位', '夕颜'],
                          'all7(ok)': [],
                          'all7(ok_warn)': ['夕颜', '日纱位', '宫古']},
        'inferences': [   '唯一首尾自洽的单人解＝日纱位（L4 官方答案 36% 覆盖率的结构性原因）',
                          '没有任何单一活人能 ✅ 覆盖全部七单元 → 量化确认 21.3『没有全能解』',
                          '夕颜是唯一『全七单元可用且首尾皆通』的非日纱位角色 → Q9 结构上比此前估计更强'],
        'name': '终局收敛律',
        'no_omnipotent_solver': True,
        'single_ok_by_unit': {'U-1': 4, 'U-2': 7, 'U-3': 5, 'U-4': 7, 'U-5': 7, 'U-6': 6, 'U-7': 3},
        'status': 'structural'}
    # ── 生成常量区结束 ─────────────────────────────────────────────────

    def w_series_chain():
        """返回 W1 连锁清算链的副本（7 环，U-1→U-7 有序）。"""
        return [dict(r) for r in W1_CHAIN]

    def w_series_p7b_gate():
        """P7-b 门控（22.5 判定 + §6.9.2.4 揭示节奏）：
        L5 达成 + 至少 3 个单元已揭示（timeline_marks 埋点日数）
        + 链上任一环未被证伪。三者缺一即 False。"""
        try:
            if current_layer() < 5:
                return False
        except Exception:
            return False
        marks = getattr(store, "timeline_marks", {}) or {}
        if len(marks) < 3:
            return False
        if getattr(store, "w_series_falsified_rings", None):
            return False
        return True

    def w_series_falsify_ring(index):
        """证伪链上第 index 环（0-based）；返回 P7-b 门控是否仍成立。
        ⛔ 证伪任一环 → 整个 P7-b 倒（22.5「可证伪升级版」的核心断言）。"""
        try:
            idx = int(index)
        except (TypeError, ValueError):
            return w_series_p7b_gate()
        lst = getattr(store, "w_series_falsified_rings", None)
        if lst is None:
            store.w_series_falsified_rings = []
            lst = store.w_series_falsified_rings
        if idx not in lst:
            lst.append(idx)
        return w_series_p7b_gate()

    def w_series_reset():
        """清空证伪台账（新周目/调试用）。"""
        store.w_series_falsified_rings = []

    def w_series_kg_context(player_text):
        """AI 知识查询（元层觉醒提示风格，§6.9.2.4）：玩家问"连环清算/每起凶手"时注入。
        揭示节奏：P7-b 门控未达 → 中性提示，不泄露任何环的 killer/结构；
        门控达成 → 注入链条骨架 + "任一环倒，全链即倒"的可证伪声明。"""
        if not player_text or not any(k in player_text for k in
                                      ("连锁清算", "连环清算", "每起凶手",
                                       "凶手不一样", "模仿前案")):
            return ""
        if not w_series_p7b_gate():
            return "【连环·结构知识】你还没有走到能看清这条链的那一步。"
        rows = ["%s：%s" % (r.get("unit", "?"), r.get("killer", "?")) for r in W1_CHAIN]
        # 清算矩阵回指——以叙事体呈现，⛔ 不露坐标/方向码术语
        # （File 26 §26.3.1 逐格说明 L134-150 · 17 格）
        chain_narrative = (
            "菅彦杀了畝傍；"
            "之后，静马杀了畝傍——但静马随后也被清算；"
            "夕颜、菅彦先后接过链条；"
            "麦卡托中途护住了两环；"
            "终点三人：麦卡托、雾绘、菅彦，全部倒在第七天。"
        )
        return ("【连环清算·觉醒提示】若每一桩命案的凶手都死在下一桩里——"
                + "；".join(rows)
                + "。链条可证伪：任一环倒，全链即倒。"
                + "【依据】清算链骨架：「" + chain_narrative + "」")
