# ============================================================================
# data/nohu_clues.rpy —— 《鸦》DLC（野户村）· N 系列线索表
# ----------------------------------------------------------------------------
# 出处：docs/02_系统设计/鸦DLC_野户村篇_探索玩法设计方案_20261012.md §五·5.3
# 底本：脚本/原作/鸦_麻耶雄嵩.md（下列行号均已回原文核；底稿系 OCR，讹字不照抄）
#
# 🔴 **独立编号空间**：N01–N99（两位补零），⛔ 不属主线的 H/R/U/W 任何一族。
#    理由（check_id_collision.py 头注）：主线 H 已两套并存（H01–H60 现象层 /
#    H1–H20 外部假说），再塞进来必撞名；且 DLC 的线索袋是独立的，
#    ⛔ 不混进 `store.collected`（主线线索袋）。
#
# 🔴 文案纪律（同主线 clues.rpy）：
#    ① 只写**现象**，⛔ 不含解释、⛔ 不点破含义（开发要求 e1.3）
#    ② 获得时 ⛔ 不暗示「这条有用」
#    ③ 玩家面 ⛔ 无「层／路线／结局／选项／机制」等出戏词（check_my_text_style MODERN）
#    ④ 照原作揭示顺序：该点破的幕次才点破，⛔ 不提前
# ============================================================================
init offset = -1


init python:
    # id → {title, text, src}
    #   title 手帐条目标题（现象名，≤7 字）
    #   text  记下来的那一句（第一人称、书面）
    #   src   原作出处行号（取证用，⛔ 不上屏）
    NOHU_CLUES = {

        # ================= 第一幕 · 抵达 =================
        "N01": dict(
            title="鸦",
            text="成百上千只乌鸦遮住了那片云。它们朝我落下来。",
            src="L87-93",
            image="cg_nohu_crows",
        ),
        "N02": dict(
            title="村子的名字",
            text="「不过，这里以前似乎被称作野户。」",
            src="L279",
        ),
        "N03": dict(
            title="地图上没有",
            text="地图上该有这座村子的地方，只有等高线，和涂成褐色的山。",
            src="L287",
            image="cg_nohu_no_path",
        ),
        "N04": dict(
            title="池畔的人",
            text="他倒在池边。后脑遭人重击，脖子上留着一圈绳索的痕迹。",
            src="L2495",
            image="cg_nohu_yuki_body_at_pond",
        ),
        "N05": dict(
            title="没有对外的路",
            text="坡上长满灌木，连一条小径都没有。我认不出自己是打哪儿下来的。",
            src="L4733-4737",
            image="cg_nohu_no_path",
        ),

        # ================= 第二幕 · 仓库与人偶 =================
        "N06": dict(
            title="仓库的门",
            text="仓库的门。我一点一点推开它，它还是响了一声。",
            src="L2387",
            image="cg_nohu_storehouse_door",
        ),
        "N07": dict(
            title="端坐的人",
            text="她坐在箱子中间。肩膀是冷的，身体硬得不自然。",
            src="L2437",
            image="cg_nohu_attic_doll",
        ),
        "N08": dict(
            title="出嫁的替身",
            text="村里嫁出去的女儿，会把自己的塑像留在家里。算是替她留下。",
            src="L4011",
            image="cg_nohu_doll_bridal",
        ),

        # ================= 第三幕 · 废屋与井 =================
        "N09": dict(
            title="小孩的脚印",
            text="地板上几个赤脚的足迹。大小像是小孩的。",
            src="L5453",
            image="cg_nohu_footprints",
        ),
        "N10": dict(
            title="缺了一指的手印",
            text="地板上的血痕是一只右手印。食指、中指、小指之间，空着一块。",
            src="L5497",
            image="cg_nohu_fourfinger_hand",
        ),
        "N11": dict(
            title="压着木盖的井",
            text="屋檐下头有一口井，上头加了木盖。",
            src="L5507",
            image="cg_nohu_jar_well",
        ),

        # ================= 第四幕 · 终局 =================
        "N12": dict(
            title="红与绿",
            text="我问他我这件外套是什么颜色。他说，是绿的。",
            src="L8641-8645",
            image="cg_nohu_red_green",
        ),
        "N13": dict(
            title="井底的人",
            text="井底站着一个穿白和服的人。她抬起头，先开口的是她。",
            src="L8483-8491",
            image="cg_nohu_well_woman",
        ),
        "N14": dict(
            title="七个月",
            text="她在那底下待了七个月。那是没有声音、又暗又窄的地方。",
            src="L8511",
        ),
    }

    # §五 线索发放时点门控（鸦DLC 信息投放表 §五 L182-194）
    # 未列入 = 无门控（任何章可发）。
    # 🔴 值＝剧本章号（非下标），与 _bird_chapter / BIRD_CARD_VISIBLE 同源（判据 35el）。
    NOHU_CLUE_MIN_CHAPTER = {
        "N04": 8,   # 池畔的人 — 远臣之死与野长濑有关，ch08 起
        "N08": 14,  # 出嫁的替身 — 乙骨与命案关联，ch14 起
        "N10": 9,   # 缺了一指的手印 — 野长濑非自杀疑点，ch09 起
    }

    def _nohu_clue_chapter():
        """鸦DLC 当前剧本章号（从 NOHU_CHAPTERS[下标].key 解析）。
        与 hypothesis_system._bird_chapter 同模式（判据 35el/35em）：
        store.nohu_chapter 是 NOHU_CHAPTERS 的**下标**，⛔ 非章号。
        """
        import re
        _i = int(getattr(store, "nohu_chapter", 0) or 0)
        try:
            _t = globals().get("NOHU_CHAPTERS") or []
            # After the final chapter closes, the pointer equals the table length.
            # Exploration continues, so retain the last chapter's unlocks.
            if _t and _i == len(_t):
                _i -= 1
            _key = _t[_i].get("key", "") if 0 <= _i < len(_t) else ""
            _m = re.match(r"ch(\d+)(?:-(\d+))?", str(_key))
            if _m:
                return int(_m.group(1))
        except Exception:
            pass
        return 0

    def nohu_clue_available(cid):
        """该 N 线索在当前章是否可发放（§五 时点门控）。
        未列入 NOHU_CLUE_MIN_CHAPTER 的 = 无门控（True）。
        """
        _min = NOHU_CLUE_MIN_CHAPTER.get(cid)
        if _min is None:
            return True
        return _nohu_clue_chapter() >= int(_min)

    def nohu_clue(cid):
        return NOHU_CLUES.get(cid)

    def nohu_has(cid):
        """DLC 自己的线索袋（⛔ 不读主线的 store.collected）。"""
        return cid in (getattr(store, "nohu_clues", None) or [])

    def nohu_gain(cid):
        """记下一条 N 线索。幂等；⛔ 不改主线任何键、⛔ 不经 add_clue。
        §五 门控：未到最小发放章 → 不发（返回 False）。
        """
        if not nohu_clue_available(cid):
            return False
        _lst = getattr(store, "nohu_clues", None)
        if _lst is None:
            _lst = []
            store.nohu_clues = _lst
        if cid in _lst:
            return False
        _lst.append(cid)
        return True

    def nohu_clues_count():
        return len(getattr(store, "nohu_clues", None) or [])
