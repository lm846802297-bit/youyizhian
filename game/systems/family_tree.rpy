# ============================================================================
# systems/family_tree.rpy —— 今镜家 17 人关系网（重做版 2026-10-03）
# ----------------------------------------------------------------------------
# 手册 §5.3 规格：17 人节点图（固定坐标手摆）＋剪影揭名（随 H 线索）＋
#   关系标签按当前 truth_layer 渲染（双重读法）＋死者留图（灰像＋死因）＋
#   迷雾节点（香月真名缺失槽）。
# 数据源（单一事实源，禁止凭空编造）：
#   · 人物/身份/生死 ＝ 圣经 §11.0 人物总表
#   · 关系边 ＝ 圣经 §11.2 下三角关系事实矩阵（血/婚/养/雇/师/敌/误认）
#   · 名牌全名 ＝ data/characters.rpy（角色码唯一事实源）
#   · 揭名门控 ＝ has(H?)（flag 主库，随线索收集显影）
# ⛔ 纪律：只读屏（零 add_clue）；死者留图；香月始终缺真名槽；
#   关系标签随层变化（同一根线 L1 是雇佣、L4 可能是共谋）——线本身不变，标签变。
# 🔴 C-9（2026-11-02 主人裁定「主动指认」）：唯一 persistent 写入＝
#   persistent.ft_confirmed（玩家主动指认的节点 id 集），用于「持有线索后玩家
#   自己点击揭名」；其余仍零 persistent 写入。剪影格不占位、不提示（C-9 裁定）。
# ============================================================================
init offset = -3


# ============================================================================
# 数据：17 节点（圣经 §11.0 人物总表）
#   reveal_h = 揭名所需线索（None = 开局即显）
#   x/y = 固定坐标（1280×720 内手摆，17 人规模不值得自动布局）
# ============================================================================
define FAMILY_TREE_NODES = [
    # 核心圈（上排）
    {"id": "kozuki",   "name": "香月实朝",  "role": "叙述者／玩家", "alive": True,  "reveal_h": None,        "x": 140,  "y": 80,  "mystery": True},
    {"id": "kisarazu", "name": "木更津悠也", "role": "到场侦探",    "alive": True,  "reveal_h": None,        "x": 380,  "y": 80},
    {"id": "makkato",  "name": "麦卡托鲇",  "role": "侦探／香月孪生兄", "alive": False, "dead": "第7天", "reveal_h": None, "x": 620, "y": 80},
    {"id": "tashima",  "name": "今镜多侍摩", "role": "老主人（95岁）", "alive": False, "dead": "先死一月", "reveal_h": None, "x": 860, "y": 80},
    {"id": "ito",      "name": "今镜伊都",  "role": "现任家主",      "alive": False, "dead": "第1天", "reveal_h": "H01", "x": 1100, "y": 80},
    # 中排：死者群＋身份位
    {"id": "arima",    "name": "今镜有马",  "role": "伊都养子",      "alive": False, "dead": "第1天", "reveal_h": "H01", "x": 160, "y": 260},
    {"id": "unebi",    "name": "今镜畝傍",  "role": "多侍摩之子",     "alive": False, "dead": "□",    "reveal_h": None, "x": 380, "y": 260},
    {"id": "ogoso",    "name": "今镜御诸",  "role": "多侍摩次子·三年前死", "alive": False, "dead": "三年前", "reveal_h": None, "x": 620, "y": 260},
    {"id": "shizuma",  "name": "今镜静马",  "role": "御诸之子",       "alive": False, "dead": "□",    "reveal_h": None, "x": 860, "y": 260},
    {"id": "yugao",    "name": "今镜夕颜",  "role": "御诸养女（无今镜血脉）", "alive": True, "reveal_h": None, "x": 1100, "y": 260},
    # 下排：女性＋身份位
    {"id": "mitsue",   "name": "今镜雾绘",  "role": "菅彦私生女",     "alive": False, "dead": "第7天自刎", "reveal_h": "H30", "x": 140, "y": 440},
    {"id": "hiasa",    "name": "日纱",     "role": "帮佣·身份位",    "alive": True,  "reveal_h": None,        "x": 380,  "y": 440},
    {"id": "kinuyo",   "name": "绢代",     "role": "椎月生母",       "alive": False, "dead": "□",    "reveal_h": "R10", "x": 620, "y": 440},
    {"id": "shiizuki", "name": "今镜椎月",  "role": "香月／麦卡托生母", "alive": False, "dead": "第6天", "reveal_h": None, "x": 860, "y": 440},
    {"id": "sugihiko", "name": "今镜菅彦",  "role": "族人／仆役",     "alive": False, "dead": "第7天", "reveal_h": None, "x": 1100, "y": 440},
    # 最下排：仆役
    {"id": "kinuko",   "name": "中野欣子",  "role": "乳母",           "alive": True,  "reveal_h": None, "x": 300, "y": 620},
    {"id": "miyako",   "name": "宫古",     "role": "女佣（定时装置）", "alive": True,  "reveal_h": None, "x": 620, "y": 620},
]

# ============================================================================
# 数据：关系边（圣经 §11.2 下三角矩阵）
#   type = 血(blood) / 婚(marriage) / 养(adopt) / 雇(servant) / 师(mentor) / 敌(hostile) / 误认(misidentify)
#   reveal_h = 该关系揭名所需线索；layer 标签随层（双重读法：tag_by_layer）
# ============================================================================
define FAMILY_TREE_RELATIONS = [
    # —— 血缘核心 ——
    {"a": "kozuki",   "b": "makkato",  "type": "blood",     "tag_by_layer": {1: "血（异卵孪生）"},              "reveal_h": None},
    {"a": "kozuki",   "b": "tashima",  "type": "blood",     "tag_by_layer": {1: "血（外祖父）"},                "reveal_h": None},
    {"a": "kozuki",   "b": "shiizuki", "type": "blood",     "tag_by_layer": {1: "血（母子）"},                  "reveal_h": None},
    {"a": "makkato",  "b": "shiizuki", "type": "blood",     "tag_by_layer": {1: "血（母子）"},                  "reveal_h": None},
    {"a": "shiizuki", "b": "tashima",  "type": "blood",     "tag_by_layer": {1: "血（父女）"},                  "reveal_h": None},
    {"a": "shiizuki", "b": "kinuyo",   "type": "blood",     "tag_by_layer": {4: "血（母女）"},                  "reveal_h": "R10"},
    {"a": "shiizuki", "b": "sugihiko", "type": "blood",     "tag_by_layer": {1: "血（姑侄）"},                  "reveal_h": None},
    {"a": "sugihiko", "b": "mitsue",   "type": "blood",     "tag_by_layer": {2: "血（父女）"},                  "reveal_h": "H30"},
    {"a": "tashima",  "b": "unebi",    "type": "blood",     "tag_by_layer": {1: "血（父子）"},                  "reveal_h": None},
    {"a": "tashima",  "b": "ogoso",    "type": "blood",     "tag_by_layer": {4: "血（父子·次子）"},              "reveal_h": None},
    {"a": "ogoso",    "b": "shizuma",  "type": "blood",     "tag_by_layer": {4: "血（父子）"},                  "reveal_h": None},
    # —— 婚姻/收养 ——
    {"a": "kozuki",   "b": "yugao",    "type": "marriage",  "tag_by_layer": {1: "婚（近日将婚）"},              "reveal_h": None},
    {"a": "ogoso",    "b": "yugao",    "type": "adopt",     "tag_by_layer": {1: "养（养父女）"},                "reveal_h": None},
    {"a": "ito",      "b": "arima",    "type": "adopt",     "tag_by_layer": {1: "养（养父子）"},                "reveal_h": "H01"},
    # —— 雇佣 / 误认（双重读法核心）——
    {"a": "kozuki",   "b": "hiasa",    "type": "servant",   "tag_by_layer": {1: "雇（帮佣）", 4: "误认（身份位）"}, "reveal_h": None},
    {"a": "hiasa",    "b": "shiizuki", "type": "misidentify", "tag_by_layer": {1: "雇（帮佣）", 4: "误认（被认作尸体）"}, "reveal_h": "R10"},
    {"a": "kinuko",   "b": "shiizuki", "type": "servant",   "tag_by_layer": {1: "雇（乳母）"},                  "reveal_h": None},
    {"a": "kinuko",   "b": "kozuki",   "type": "servant",   "tag_by_layer": {1: "雇（乳母）"},                  "reveal_h": None},
    {"a": "miyako",   "b": "ito",      "type": "servant",   "tag_by_layer": {1: "雇（女佣）"},                  "reveal_h": None},
]


# ============================================================================
# 辅助函数：揭名判定 / 关系标签
# ============================================================================
init python:

    # C-9 主动指认：persistent.ft_confirmed 初始化（hasattr 范式，variables.rpy:169 同款）。
    # ⛔ 不能用 `default persistent.ft_confirmed`（default 只适用 store 变量）。
    if not hasattr(persistent, 'ft_confirmed') or persistent.ft_confirmed is None:
        persistent.ft_confirmed = set()

    def ft_revealed(node):
        """节点是否已揭名（reveal_h 为 None 或已持有该线索，或玩家已主动指认）。

        C-9 主动指认：持有 reveal_h 且玩家已点击揭名（加入 persistent.ft_confirmed）
        时也算揭名——这样「拿到线索后玩家自己指认」的行为被持久化，重开家谱仍显名。
        """
        rh = node.get("reveal_h")
        if rh is None:
            return True
        if has(rh):
            return True
        # C-9：玩家已主动指认（须已持有线索才能指认，见 _ft_try_identify）
        return node["id"] in (persistent.ft_confirmed or set())

    def ft_rel_revealed(rel):
        rh = rel.get("reveal_h")
        if rh is None:
            return True
        return has(rh)

    def ft_rel_tag(rel):
        """按当前层取关系标签（双重读法：线不变，标签随层）。"""
        tags = rel.get("tag_by_layer", {})
        if not tags:
            return "?"
        # 取 ≤ 当前层的最高标签；无匹配则取最低层
        cl = current_layer()
        best = None
        for lvl in sorted(tags):
            if lvl <= cl:
                best = tags[lvl]
        return best if best is not None else tags[min(tags)]

    def _ft_try_identify(node):
        """C-9 主动指认：玩家点击「？？？」格时调用。

        玩家只能指认已具备 reveal_h 线索的角色（C-9 裁定）；未持有 → 静默
        （C-7「允许裸指，让裸指自己演成难堪」）。指认成功 → 加入 persistent.ft_confirmed
        并选中该节点；失败 → 仅选中（无任何提示/揭名，静默失败）。
        """
        rh = node.get("reveal_h")
        if rh is not None and has(rh):
            # 已具备线索 → 主动指认成功（幂等：set 去重）
            persistent.ft_confirmed = set(persistent.ft_confirmed or set()) | {node["id"]}
        # 未持有线索 → 静默（不揭名、不提示）
        return node["id"]


# ============================================================================
# Screen：17 人关系网
# ============================================================================
screen family_tree_screen():
    modal True
    zorder 250

    # C-9 主动指认：玩家已主动指认的节点 id 集（持有 reveal_h 后点击揭名）。
    # ⛔ 唯一 persistent 写入；跨屏/跨存档持久（指认一次，此后家谱恒显名）。
    # ⛔ 不用 `default persistent.ft_confirmed`（语法错：default 不能用于 persistent）；
    #    初始化改在下方 init python 块用 hasattr 范式（variables.rpy:169 同款）。
    default ft_selected = None

    add Solid("#0a0a0a", xysize=(config.screen_width, config.screen_height))

    text "今镜家 · 关系网":
        xalign 0.5 yalign 0.03 size 24 color "#cdbfa0" bold True

    add "#b8924a" xalign 0.5 yalign 0.065 xsize 300 ysize 1

    text "点开一个人名，看他与身边人的关系。灰像＝已故；「？？？」＝尚未揭名。":
        xalign 0.5 yalign 0.095 size 13 color "#888"

    # 节点区（fixed 坐标 1280×720 内）
    frame:
        xalign 0.5 yalign 0.42 xsize 1160 ysize 520 background "#1c1814"
        fixed:
            xysize (1140, 500)
            for _n in FAMILY_TREE_NODES:
                $ _revealed = ft_revealed(_n)
                button:
                    xpos _n["x"] ypos _n["y"]
                    xsize 150 ysize 52
                    # C-9 主动指认：已揭名 → 选中；未揭名 → _ft_try_identify（持有线索
                    # 才揭名，未持有静默）。点击未揭名格也会选中（查看其已知关系）。
                    action SetScreenVariable("ft_selected", _ft_try_identify(_n))
                    background "#2a2520"
                    hover_background "#3a3530"

                    vbox:
                        spacing 2
                        xalign 0.5 yalign 0.5
                        if _revealed:
                            text _n["name"]:
                                xalign 0.5 size 14 color "#f3e2bc" bold True
                            text _n["role"]:
                                xalign 0.5 size 10 color "#8b7355"
                        else:
                            # C-9 剪影格：有 outline PNG → 剪影（不占位、不提示）；
                            #   无 outline（kinuyo）→ 维持「？？？」文字（仍不显示 id）。
                            # ⛔ 不显示 id（不占位）、不显示「未揭名」提示。
                            if _n["id"] in ("ito", "arima", "mitsue"):
                                add char_fit_silhouette(
                                    _n["id"], char_outline_path(_n["id"]), h=40
                                ):
                                    xalign 0.5 yalign 0.5
                            else:
                                text "？？？":
                                    xalign 0.5 yalign 0.5 size 14 color "#666" bold True
                        # 死者标记
                        if not _n["alive"] and _revealed:
                            text "† " + _n.get("dead", ""):
                                xalign 0.5 size 9 color "#b5466b"

    # 关系详情区（选中节点）
    frame:
        xalign 0.5 yalign 0.82 xsize 900 ysize 110 background "#2a2520" padding (12, 12, 12, 12)
        if ft_selected is not None:
            $ _sel = None
            for _nn in FAMILY_TREE_NODES:
                if _nn["id"] == ft_selected:
                    $ _sel = _nn
            if _sel is not None:
                $ _sel_revealed = ft_revealed(_sel)
                if _sel_revealed:
                    text "[_sel['name']] 的关系":
                        size 14 color "#cdbfa0" bold True
                else:
                    # C-9 剪影认人：未指认（未持线索或未点击揭名）→ 详情区不显示真实名，
                    # 只显示「？？？」（C1 不剧透；规格 C-9「剪影格不占位、不提示」）。
                    text "？？？ 的关系":
                        size 14 color "#cdbfa0" bold True
                null height 4
                if _sel_revealed:
                    $ _rels = [r for r in FAMILY_TREE_RELATIONS if r["a"] == ft_selected or r["b"] == ft_selected]
                    if _rels:
                        for _r in _rels:
                            $ _other_id = _r["b"] if _r["a"] == ft_selected else _r["a"]
                            $ _other = None
                            for _nn in FAMILY_TREE_NODES:
                                if _nn["id"] == _other_id:
                                    $ _other = _nn
                            if _other is not None and ft_revealed(_other) and ft_rel_revealed(_r):
                                text "· [_other['name']] — [ft_rel_tag(_r)]":
                                    size 12 color "#f3e2bc"
                    else:
                        text "（暂无已揭名的关系）" size 12 color "#888"
                else:
                    # C-9 剪影认人：未揭名 → 不显示任何关系（C1 不剧透——
                    # 关系连接会通过已揭名的另一端泄露本节点身份）。
                    text "（尚未揭名，无法查看关系）" size 12 color "#888"
        else:
            text "点选上面一个人名，查看他与其他人的关系。" size 12 color "#888"

    # 底部
    # 🔴 2026-10-11 修：family_tree_screen 由 Show() 叠加层打开（screens.rpy:757），
    #    Return() 不关屏。正解＝Hide()。
    textbutton "合上":
        action Hide("family_tree_screen")
        xalign 0.5 yalign 0.95 text_color "#888" text_size 14
