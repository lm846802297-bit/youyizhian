# ============================================================================
# data/nohu_sites.rpy —— 《鸦》DLC（野户村）· 地点勘验热点表
# ----------------------------------------------------------------------------
# 出处：docs/02_系统设计/鸦DLC_野户村篇_探索玩法设计方案_20261012.md §五·5.2
#
# 🔴 数据契约（沿用主线 investigation_sites.rpy:8-13 的教训）：
#    type="N"   【必带】clue_id / title / text —— 代码按**硬索引**读（fail-fast）
#               （⛔ 不可改成 .get 兜底：那会静默掩盖数据错误，lint 也查不出）
#    type="ambient"  必带 id/x/y；narration 为玩家面一次旁白
#    type="act"      必带 id/x/y/label —— 点了进一段演出（返回后回本屏）
#
# ⛔ 文案纪律：只写**现象**，⛔ 不含解释、⛔ 不点破含义（《开发要求》e1.3 H 类同款）。
# ⛔ 玩家面避 MODERN 词（结局／路线／选项／机制／DLC…）——判据 check_my_text_style.py。
# ⛔ 未收集的热点在屏上**不占位**（零分母：没有灰格子、没有 x/N）。
# ============================================================================
init offset = -1


init python:
    NOHU_SITES = {

        # ---------------- 第一幕 · 抵达 ----------------
        "road_end": {
            "bg": "bg_nohu_road_end",
            "hotspots": [
                {"id": "n_way_back", "x": 0.24, "y": 0.52, "type": "N",
                 "clue_id": "N05", "title": "没有对外的路",
                 "text": "坡上长满灌木，连一条小径都没有。我认不出自己是打哪儿下来的。",
                 "closeup": {"image": "cg_nohu_no_path"}},
                {"id": "amb_slope", "x": 0.62, "y": 0.40, "type": "ambient",
                 "narration": "（回头也是一样的坡。树挨着树，看不出缝隙。）"},
            ],
        },
        "village_in": {
            "bg": "bg_nohu_village_in",
            "hotspots": [
                {"id": "amb_roofs", "x": 0.34, "y": 0.44, "type": "ambient",
                 "narration": "（稻草屋顶挨着稻草屋顶。田里的水亮得刺眼。）"},
                {"id": "amb_road_north", "x": 0.66, "y": 0.34, "type": "ambient",
                 "narration": "（往北是一条直路。尽头那一段升上山去。）"},
                {"id": "amb_haystack", "x": 0.20, "y": 0.66, "type": "ambient",
                 "narration": "（路边堆着稻草垛，表面给雨打出一道一道的塌痕。）"},
                {"id": "act_villagein_stone", "x": 0.82, "y": 0.60, "type": "act",
                 "label": "nohu_villagein_stone"},
            ],
        },
        "heron_pond": {
            "bg": "bg_nohu_heron_pond",
            "bg_variants": {
                "黄昏": "bg_nohu_heron_pond_dusk",
                "雨天": "bg_nohu_heron_pond_rain",
                "雨后": "bg_nohu_heron_pond_after_rain",   # ch10 雨刚停当日（nohu_rain_after=True）2026-11-09
            },
            "hotspots": [
                {"id": "n_body", "x": 0.50, "y": 0.62, "type": "N",
                 "clue_id": "N04", "title": "池畔的人",
                 "text": "他倒在池边。后脑遭人重击，脖子上留着一圈绳索的痕迹。",
                 "closeup": {"image": "cg_nohu_yuki_body_at_pond"}},
                {"id": "amb_pond", "x": 0.26, "y": 0.40, "type": "ambient",
                 "narration": "（水很静。岸边的草被踩倒过一片。）"},
            ],
        },
        "river": {
            "bg": "bg_nohu_river",
            "bg_variants": {
                "黄昏": "bg_nohu_river_dusk",
                "雨天": "bg_nohu_river_rain",
            },
            "hotspots": [
                {"id": "amb_shallow", "x": 0.44, "y": 0.58, "type": "ambient",
                 "narration": "（水浅，河底的石头被磨得发白。）"},
                {"id": "amb_upstream", "x": 0.72, "y": 0.32, "type": "ambient",
                 "narration": "（上游那边是湿地，长着细长的芒草。）"},
                {"id": "amb_downstream", "x": 0.18, "y": 0.68, "type": "ambient",
                 "narration": "（下游水面上漂着几片叶子，慢慢地打着转。）"},
                {"id": "amb_bridge", "x": 0.50, "y": 0.28, "type": "ambient",
                 "narration": "（河上搭着一座木桥，桥板被踩得发白，缝里嵌着泥。）"},
                {"id": "amb_watergrass", "x": 0.14, "y": 0.44, "type": "ambient",
                 "narration": "（岸边长着一丛水草，叶尖都朝着下游倒。）"},
                {"id": "act_river_washstone", "x": 0.60, "y": 0.55, "type": "act",
                 "label": "nohu_river_washstone"},
                {"id": "act_river_stones", "x": 0.30, "y": 0.48, "type": "act",
                 "label": "nohu_river_stones"},
                {"id": "act_river_stake", "x": 0.84, "y": 0.66, "type": "act",
                 "label": "nohu_river_stake"},
            ],
        },

        # ---------------- 第二幕 · 千本家 ----------------
        "senbon": {
            "bg": "bg_nohu_senbon",
            "bg_variants": {
                "雨天": "bg_nohu_senbon_rain",
            },
            "hotspots": [
                {"id": "amb_threshold", "x": 0.40, "y": 0.56, "type": "ambient",
                 "narration": "（瓦片屋顶。门面比别家气派。门开着，屋里没有人应声。）"},
                {"id": "amb_eaves", "x": 0.16, "y": 0.38, "type": "ambient",
                 "narration": "（屋檐底下挂着干草，垂得很低，像还没来得及收。）"},
                {"id": "amb_wellrope", "x": 0.24, "y": 0.58, "type": "ambient",
                 "narration": "（墙角立着一根辘轳，绳子垂下来，末端湿着。）"},
                {"id": "amb_stonepath", "x": 0.80, "y": 0.52, "type": "ambient",
                 "narration": "（门前铺着几块石板，中间那块比别处磨得光滑。）"},
                {"id": "amb_bamboo", "x": 0.10, "y": 0.70, "type": "ambient",
                 "narration": "（院角种着几竿竹子，叶尖碰着屋檐。）"},
                {"id": "act_senbon_courtyard", "x": 0.66, "y": 0.62, "type": "act",
                 "label": "nohu_senbon_courtyard"},
                {"id": "act_senbon_nameplate", "x": 0.55, "y": 0.40, "type": "act",
                 "label": "nohu_senbon_nameplate"},
                {"id": "act_senbon_shed", "x": 0.36, "y": 0.74, "type": "act",
                 "label": "nohu_senbon_shed"},
            ],
        },
        "backyard": {
            "bg": "bg_nohu_backyard",
            "bg_variants": {
                "夜": "bg_nohu_backyard_night",
            },
            "hotspots": [
                {"id": "amb_persimmon", "x": 0.44, "y": 0.38, "type": "ambient",
                 "narration": "（柿子树。树后斜对面就是仓库。）"},
                {"id": "amb_oldwell_here", "x": 0.70, "y": 0.62, "type": "ambient",
                 "narration": "（树后有一口古井，上头盖着厚木板。）",
                 "closeup": {"image": "cg_nohu_jar_well"}},
            ],
        },
        "storehouse": {
            "bg": "bg_nohu_storehouse",
            "hotspots": [
                {"id": "n_door", "x": 0.44, "y": 0.54, "type": "N",
                 "clue_id": "N06", "title": "仓库的门",
                 "text": "仓库的门。我一点一点推开它，它还是响了一声。",
                 "closeup": {"image": "cg_nohu_storehouse_door"}},
                {"id": "amb_crack", "x": 0.70, "y": 0.36, "type": "ambient",
                 "narration": "（土墙上的裂缝从墙根一直裂到屋檐。）",
                 "closeup": {"image": "cg_nohu_ruin_exterior"}},
                {"id": "act_stairs", "x": 0.52, "y": 0.72, "type": "act",
                 "label": "nohu_storehouse_stairs"},
            ],
        },
        "attic": {
            "bg": "bg_nohu_attic",
            "hotspots": [
                {"id": "n_sitting", "x": 0.48, "y": 0.46, "type": "N",
                 "clue_id": "N07", "title": "端坐的人",
                 "text": "她坐在箱子中间。肩膀是冷的，身体硬得不自然。",
                 "closeup": {"image": "cg_nohu_attic_doll"}},
                {"id": "n_doll_custom", "x": 0.30, "y": 0.56, "type": "N",
                 "clue_id": "N08", "title": "出嫁的替身",
                 "text": "嫁出去的女儿，要把自己做的人偶留在家里，替她待着。",
                 "closeup": {"image": "cg_nohu_doll_bridal"}},
                {"id": "amb_window", "x": 0.76, "y": 0.24, "type": "ambient",
                 "narration": "（三公尺高的地方有一扇窗，钉死了。光从板缝里漏进来。）",
                 "closeup": {"image": "cg_nohu_attic_cell"}},
                {"id": "amb_dust", "x": 0.28, "y": 0.66, "type": "ambient",
                 "narration": "（楼梯上蒙着灰。灰面上没有脚印。）"},
                {"id": "act_trapdoor", "x": 0.62, "y": 0.74, "type": "act",
                 "label": "nohu_attic_trapdoor"},
            ],
        },
        "old_well": {
            "bg": "bg_nohu_old_well",
            "hotspots": [
                {"id": "amb_lid", "x": 0.48, "y": 0.56, "type": "ambient",
                 "narration": "（木板很厚，边角被手磨得发亮。）",
                 "closeup": {"image": "cg_nohu_jar_well"}},
                {"id": "amb_moss", "x": 0.26, "y": 0.40, "type": "ambient",
                 "narration": "（井栏上长着一层青苔。靠水那一侧的石头颜色深些。）"},
                {"id": "act_oldwell_shaft", "x": 0.70, "y": 0.68, "type": "act",
                 "label": "nohu_oldwell_shaft"},
            ],
        },

        # ---------------- 第三幕 · 废屋与井 ----------------
        "ruin": {
            "bg": "bg_nohu_ruin",
            "bg_variants": {
                "黄昏": "bg_nohu_ruin_dusk",
            },
            "hotspots": [
                {"id": "n_child_feet", "x": 0.34, "y": 0.68, "type": "N",
                 "clue_id": "N09", "title": "小孩的脚印",
                 "text": "地板上几个赤脚的足迹。大小像是小孩的。",
                 "closeup": {"image": "cg_nohu_footprints"}},
                {"id": "n_handprint", "x": 0.62, "y": 0.58, "type": "N",
                 "clue_id": "N10", "title": "缺了一指的手印",
                 "text": "地板上的血痕是一只右手印。食指、中指、小指之间，空着一块。",
                 "closeup": {"image": "cg_nohu_fourfinger_hand"}},
                {"id": "amb_three_colors", "x": 0.30, "y": 0.30, "type": "ambient",
                 "narration": "（天花板是红的，墙是蓝的，地板是绿的。）",
                 "closeup": {"image": "cg_nohu_threecolor"}},
                {"id": "act_jar", "x": 0.74, "y": 0.40, "type": "act",
                 "label": "nohu_ruin_jar"},
            ],
        },
        "ruin_well": {
            "bg": "bg_nohu_ruin_well",
            "hotspots": [
                {"id": "n_lidded_well", "x": 0.48, "y": 0.54, "type": "N",
                 "clue_id": "N11", "title": "压着木盖的井",
                 "text": "屋檐下头有一口井，上头加了木盖。",
                 "closeup": {"image": "cg_nohu_jar_well"}},
                {"id": "amb_windows", "x": 0.70, "y": 0.30, "type": "ambient",
                 "narration": "（格子窗上积着灰。从这里能望见屋檐。）"},
            ],
        },

        # ---------------- 第四幕 · 终局 ----------------
        "palace": {
            "bg": "bg_nohu_palace",
            "hotspots": [
                {"id": "amb_rhombus", "x": 0.48, "y": 0.34, "type": "ambient",
                 "narration": "（门上刻着巨大的四格菱纹。最上头那一格涂成绿色。）",
                 "closeup": {"image": "cg_nohu_gate_crest"}},
                {"id": "act_dark_room", "x": 0.56, "y": 0.60, "type": "act",
                 "label": "nohu_palace_hall"},
            ],
        },
    }

    def nohu_site(pid):
        return NOHU_SITES.get(pid)

    def nohu_find_hotspot(pid, hid):
        """按 id 取热点（找不到返回 None）。"""
        for _h in ((NOHU_SITES.get(pid) or {}).get("hotspots") or []):
            if _h.get("id") == hid:
                return _h
        return None

    def nohu_sorted_hotspots(pid):
        """环境旁白先画（在下层），可收集的与交互的后画（在上层）。

        理由同主线 screens.rpy:2872-2874：反过来会让 ambient 抢走中心点击区。
        """
        _s = NOHU_SITES.get(pid) or {}
        _hs = list(_s.get("hotspots") or [])
        _amb = [h for h in _hs if str(h.get("type", "N")).lower() == "ambient"]
        _rest = [h for h in _hs if str(h.get("type", "N")).lower() != "ambient"]
        return _amb + _rest
