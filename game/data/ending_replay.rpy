# ============================================================================
# data/ending_replay.rpy —— 结局视角回放数据表（P2 真相回放 · 方案 B）
# ----------------------------------------------------------------------------
# ★ 目的：通关后解锁「证据回放」——读 clue_order 顺序逐条复盘，每条线索
#   下方追一行「结局视角批注」，承载麻耶崩坏系「翻回去重读发现伏笔全是
#   误导」的回顾性震撼。信息没变，读法变了。
# ★ 三条结局线（首期）：
#     layer=1  E1 演出说  ——线索从「证据」重读为「道具」
#     layer=3  E3 比拟杀人——线索从「证据」重读为「参照」
#     layer=7  E7 执笔者  ——线索从「证据」重读为「文本」
# ★ 纪律（C.3b 追记）：
#     · 只写「追问 / 重读动作」，不点破结论；
#     · 不破坏 U11 公平性区（不提前泄漏 E7 信息给 E1/E3 玩家）；
#     · 每条批注独立于 CLUE_ANNOTATIONS（后者是 max_layer_ever 阈值追记，
#       本表是结局线视角追记，两者互补不重叠）。
# ★ 结构：
#     ENDING_REPLAY_FILTERS     ——按 layer 定义过滤规则（mode/include/exclude）
#     ENDING_REPLAY_ANNOTATIONS ——按 (layer, cid) 定义批注文本
# ★ init offset = -8：紧跟 clues.rpy (-9) 之后。
# ============================================================================
init offset = -8


## ---- 过滤规则（按 layer）----
# mode: "all"  ——全部线索可见（默认）
#        "subset" ——仅 include_ids 可见
#        "none"   ——无回放（该结局线不开放回放入口）
# label: 结局线名称（UI 显示用）
define ENDING_REPLAY_FILTERS = {
    1: dict(mode="all", label="演出说"),
    3: dict(mode="all", label="比拟杀人"),
    7: dict(mode="all", label="主谋"),
}


## ---- 结局视角批注（按 (layer, cid)）----
# 每条批注是一句话，以「——」开头（与 CLUE_ANNOTATIONS 口径一致）。
# ⛔ C.3b：只写追问 / 重读动作，不点破结论。
# ⛔ 不破坏 U11 公平性区：E1/E3 批注不得提前泄漏 E7 信息。

define ENDING_REPLAY_ANNOTATIONS = {
    # ========================================================================
    # E1 演出说（layer=1）——线索从「证据」重读为「道具」
    # 玩家已知：凶手把现场当「戏」来演。那些看似随机的布置，其实是「摆」的。
    # ========================================================================
    (1, "H01"): "——原来那具无头尸，是被摆好的。",
    (1, "H02"): "——原来那颗头，是被放进门里的。",
    (1, "H05"): "——原来活体斩首，不是为了杀人，是为了让伤口不会愈合。",
    (1, "H10"): "——原来那具棺中的尸，是被放进去的道具。",
    (1, "R06"): "——原来那十部，是道具清单。",
    (1, "R07"): "——原来那座舞台，是提前搭好的。",

    # ========================================================================
    # E3 比拟杀人（layer=3）——线索从「证据」重读为「参照」
    # 玩家已知：每桩案子都是对「国名系列」的复刻。那些看似孤立的现场，
    # 其实是某本书、某张唱片、某个历史案件的「第二现场」。
    # ========================================================================
    (3, "H05"): "——原来活体斩首，是某本书里的写法。",
    (3, "H10"): "——原来那具棺中的尸，是某本书里的画面。",
    (3, "H12"): "——原来那颗摆在唱片上的头，是某张唱片里的画面。",
    (3, "H15"): "——原来雾绘的断头台，是国名系列的最后一页。",
    (3, "R06"): "——原来那十部，不是书，是十种死法。",
    (3, "R07"): "——原来那座舞台，是每一页的「第二现场」。",

    # ========================================================================
    # E7 执笔者（layer=7）——线索从「证据」重读为「文本」
    # 玩家已知：香月是执笔者。那些看似客观的证据，其实是「被写下来」的。
    # ⚠ 纪律：不直接点破「香月＝凶手」，只写「被写下」的动作。
    # ========================================================================
    (7, "R11"): "——「她」从来没有被验证过。那么，是谁写下这个「她」的？",
    (7, "R12"): "——我从一开始就知道。可「知道」这件事，是我想出来的，还是被写进去的？",
    (7, "R13"): "——最后那四个字，是谁写下的？还是说，那四个字一直在等被写下？",
    (7, "R15"): "——为什么偏偏是我读得懂这些书名？还是说，这些书名本来就是在等我读？",
    (7, "R16"): "——他死了。而我还在这里。那么，「还在」这件事，算不算一种活着？",
    (7, "H27"): "——那行被涂掉的字，已经读不出来了。可是，是谁涂的？",
}


## ---- 检查者模式：被「检查过」的线索集合（P3-E · 周目二印记）----
## 概念：一周目手帐＝「底稿」，通关后二周目＝「检查稿」。
##   有结局回放批注的线索＝被「重新审视」过的线索，二周目起在手帐标题旁
##   显示「◆」印记（暗金色），提示玩家「这条已经检查过了」。
## ⛔ 纪律：纯显示层标记，不含信息；不修改 clue_order/collected/timeline_marks。
##   印记仅在 check_week2_unlocked() 为 True 时显示（persistent 门控，跨存档）。
define CHECKER_MARKS = {
    # E1 演出说（线索重读为「道具」）
    "H01", "H02", "H05", "H10", "R06", "R07",
    # E3 比拟杀人（线索重读为「参照」）——H05/R06/R07 已去重
    "H12", "H15",
    # E7 执笔者（线索重读为「文本」）
    "R11", "R12", "R13", "R15", "R16", "H27",
}


## ---- 回放可用判定（供 UI 门控）----
init python:
    def replay_available(layer=None):
        """当前结局层有效，或已存在正式结局时，回放入口可用。"""
        return replay_layer(layer) is not None

    def checker_mark(cid):
        """P3-E 检查者模式：该线索是否在二周目+显示「◆」检查印记。

        条件（全部满足才返回 True）：
          · cid 在 CHECKER_MARKS 集合内
          · check_week2_unlocked() 为 True（persistent.week_ever_reached >= 2）
        ⛔ 纯判定，无副作用；不修改任何数据层。
        """
        if cid not in CHECKER_MARKS:
            return False
        try:
            return check_week2_unlocked()
        except Exception:
            return False

    def replay_layer_from(ending_history, layer=None):
        """从结局记录列表解析回放层；允许调用方传入运行态记录。"""
        if layer in range(1, 8):
            return layer
        # 旧版 EX 可能误写 0；跳过它，保留最近的正式结局。
        for _layer in reversed(ending_history or []):
            if _layer in range(1, 8):
                return _layer
        return None

    def replay_layer(layer=None):
        """返回指定回放结局层；未指定有效层时取最近达成的正式结局。"""
        return replay_layer_from(
            getattr(persistent, "achieved_endings", None) or [], layer)

    def replay_annotation(cid, layer=None):
        """取指定结局线（默认最近达成）下 cid 的批注文本。"""
        layer = replay_layer(layer)
        if layer is None:
            return None
        return ENDING_REPLAY_ANNOTATIONS.get((layer, cid))

    def replay_filter(layer):
        """取 layer 的过滤规则（无则返回 mode=all 默认）。"""
        return ENDING_REPLAY_FILTERS.get(layer, dict(mode="all", label="未知结局"))

    def replay_clue_ids(layer=None):
        """按过滤规则返回回放可见的 cid 列表（保持 clue_order 顺序）。"""
        if layer is None:
            layer = replay_layer()
        if layer is None:
            return []
        flt = replay_filter(layer)
        mode = flt.get("mode", "all")
        if mode == "none":
            return []
        if mode == "subset":
            include = set(flt.get("include_ids", []))
            return [cid for cid in store.clue_order if cid in include]
        # mode == "all"（默认）
        return list(store.clue_order)
