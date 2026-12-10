# ============================================================================
# data/timeline_annotations.rpy —— 叠加注记 overlay_annotation（P0-2 · 6.0-pre D1）
# ----------------------------------------------------------------------------
# ★ 定位：P0-3 §5.1「共用交互 · 叠加注记框」数据结构的**代码落点**。
#   P0-3 先立规格并**冻结**，P0-2 本文件落地复用——字段名与语义**不得修改**
#   （P0-3 §6.4 明文：P0-2 落文档时不得修改本文件的字段名与语义）。
# ★ 规格源：docs/02_系统设计/P0-3_图解作为推理道具_设计规格_20260929.md §5.1
#   docs/02_系统设计/P0-2_时间表底表与叠加注记_设计规格_20260929.md §2.2
# ★ 消费载体（target_type 四档 · 定位键因载体而异）：
#     plan_view   平面图（P0-3 类型 A）   → x/y 相对坐标 0-1
#     timeline    时间表底表（P0-2 视图 B）→ time_anchor（HH:MM）⛔ 不用 x/y
#     seat_map    坐席图（P0-3 类型 C）   → x/y 相对坐标 0-1
#     diagram     手法三态图（P0-3 类型 B）→ x/y 相对坐标 0-1（6.0 主阶段启用）
# ★ 揭示纪律（P0-3 §5.2）：注记**不自动显示**——只有 revealed_by 的线索已
#   add_clue 后才亮起（朱红细描边 #8B2635，与图例 S3 同色）；⛔ 未亮起的注记
#   **完全不显示**（不是灰显），避免玩家通过「此处有暗色」反推答案。
# ★ 状态：结构+校验器 6.0-pre D1 落成；内容 day1-day8 **全填**（29 注记（2026-10-06
#   d3 增 P1-4 DLC 二周目重审注记「重审：躯体在取食时被发现」+1，28→29；密度同步见下方
#   §二首行括注），6.0 主阶段，
#   逐日分布见 L60）；消费方 screens/notebook_timeline_view_b.rpy（6.0-pre D2/D3/D4
#   已建且验收）＋ P0-3 图解 UI 组件（待 6.0 主阶段接入）。
# ============================================================================
init -1 python:

    # ────────────────────────────────────────────────────────────────────────────
    # 一、结构常量
    # ────────────────────────────────────────────────────────────────────────────

    # 挂载载体类型（P0-3 §5.1 原三档 ＋ diagram 为类型 B 预留）
    OVERLAY_TARGET_TYPES = ("plan_view", "timeline", "seat_map", "diagram")

    # 定位键：timeline 用时间锚点，其余载体用 0-1 相对坐标
    OVERLAY_POS_KEYS = {
        "plan_view": ("x", "y"),
        "timeline":  ("time_anchor",),
        "seat_map":  ("x", "y"),
        "diagram":   ("x", "y"),
    }

    # level 来源类型分档（P0-3 §5.1 场景档 / P0-2 §2.2 时间档）
    #   场景载体 → 现象层来源（P1 手法 / P3 身份 / H 现象 / U 未解）
    #   timeline → 推理层标签（L1-L5 剧场层 ＋ H 现象 ＋ U 未解）
    OVERLAY_LEVELS_SCENE = ("P1", "P3", "H", "U")
    OVERLAY_LEVELS_TIMELINE = ("L1", "L2", "L3", "L4", "L5", "H", "U")
    OVERLAY_LEVELS = {
        "plan_view": OVERLAY_LEVELS_SCENE,
        "timeline":  OVERLAY_LEVELS_TIMELINE,
        "seat_map":  OVERLAY_LEVELS_SCENE,
        "diagram":   OVERLAY_LEVELS_SCENE,
    }

    # reveal_layer 允许的推理层（P0-3 §5.1）
    OVERLAY_REVEAL_LAYERS = ("L2", "L3", "L4")

    # ⛔ 暗线档：任何载体的 level 都不得为 dark（暗线只走倒带系统，不进注记）
    OVERLAY_FORBIDDEN_LEVEL = "dark"

    # text 长度上限（P0-2 §2.2 与 P0-3 §5.1 均为 ≤30 字）
    OVERLAY_TEXT_MAX = 30

    # ────────────────────────────────────────────────────────────────────────────
    # 二、注记表（6.0 主阶段填充；2026-09-30 day1–day8 全部填满，共 29 条（2026-10-06 d3 +1 条
    #   P1-4 DLC 二周目重审注记，见 day3_timeline 内 revealed_by=C_重审时序 / reveal_layer=L4 那条；
    #   ⛔ 不是重复挂载：L4 重审层与 L2 week-1 层可同刻并存）；密度对齐 spec §3.1：d1 最密 13 ／
    #   d2 2 ／ d3 3 ／ d4 2 ／ d5-d6 疏 3·1 ／ d7 1 ／ d8 密 4。旧注「仅 day1-day4 共 19 条」为 §2.4
    #   步后未随 §2.6 d5-d8 补齐更新，2026-10-01 核验校正）
    # ────────────────────────────────────────────────────────────────────────────

    # 键 = target_id（如 "day1_timeline" / "mansion_1f" / "dinner_d1" /
    #      "diag_guillotine"），值 = {"target_type":..., "target_id":...,
    #      "annotations":[...]}
    # ⏱ 时刻口径同 timeline_events.rpy（明示时刻引原作，其余为叙事顺序推定）。
    # ⛔ 注记不剧透真相层：只写**现象与已公布的鉴识结论**；作案手法/真凶一律不写。
    #    （例：H21 只写"覆均匀薄灰"，不写"灰系撒上＝伪证"——后者属真相层。）
    DAY_ANNOTATIONS = {
        "day1_timeline": {
            "target_type": "timeline",
            "target_id": "day1_timeline",
            "annotations": [
                {"time_anchor": "10:20", "level": "H",
                 "text": "装饰甲胄鞋小到人穿不进，铁靴如何穿上？",
                 "revealed_by": "H17", "reveal_layer": "L2"},
                {"time_anchor": "10:30", "level": "H",
                 "text": "日纱垂额发；身手与年龄不相称",
                 "revealed_by": "H30", "reveal_layer": "L2"},
                {"time_anchor": "10:40", "level": "U",
                 "text": "肖像画微歪，其后似藏暗门",
                 "revealed_by": "U07", "reveal_layer": "L3"},
                {"time_anchor": "11:00", "level": "H",
                 "text": "无头、双脚自踝切断、脚套铁靴",
                 "revealed_by": "H01", "reveal_layer": "L2"},
                {"time_anchor": "11:40", "level": "H",
                 "text": "头挂衣帽架、躯体在地狱之门密室",
                 "revealed_by": "H03", "reveal_layer": "L2"},
                {"time_anchor": "13:20", "level": "H",
                 "text": "门扉上部贯穿小孔，赤豆大",
                 "revealed_by": "H18", "reveal_layer": "L2"},
                {"time_anchor": "13:40", "level": "H",
                 "text": "伊都的头出现在地狱之门内",
                 "revealed_by": "H02", "reveal_layer": "L2"},
                {"time_anchor": "13:50", "level": "H",
                 "text": "惯用右手却左手握钥匙——密室起点",
                 "revealed_by": "H20", "reveal_layer": "L2"},
                {"time_anchor": "14:00", "level": "H",
                 "text": "双脚藏于书桌最下抽屉",
                 "revealed_by": "H07", "reveal_layer": "L2"},
                {"time_anchor": "15:00", "level": "H",
                 "text": "备用钥匙存于保险柜，表面覆均匀薄灰",
                 "revealed_by": "H21", "reveal_layer": "L2"},
                {"time_anchor": "17:00", "level": "L3",
                 "text": "死亡推定深夜三点到三点三十分",
                 "revealed_by": "H06", "reveal_layer": "L3"},
                {"time_anchor": "17:20", "level": "L3",
                 "text": "二人皆活体斩首，切面有活体反应",
                 "revealed_by": "H05", "reveal_layer": "L3"},
                {"time_anchor": "18:00", "level": "L3",
                 "text": "恐吓信与委托信同源",
                 "revealed_by": "R04", "reveal_layer": "L3"},
            ],
        },
        "day2_timeline": {
            "target_type": "timeline",
            "target_id": "day2_timeline",
            "annotations": [
                {"time_anchor": "15:30", "level": "H",
                 "text": "箭眼仅数厘米；警方确认无暗道",
                 "revealed_by": "H19", "reveal_layer": "L2"},
                {"time_anchor": "17:00", "level": "H",
                 "text": "致河原町祗圆的委托信未拆封",
                 "revealed_by": "H29", "reveal_layer": "L2"},
            ],
        },
        "day3_timeline": {
            "target_type": "timeline",
            "target_id": "day3_timeline",
            "annotations": [
                {"time_anchor": "10:40", "level": "H",
                 "text": "首级涂白粉；死后斩首",
                 "revealed_by": "H08", "reveal_layer": "L2"},
                {"time_anchor": "12:10", "level": "H",
                 "text": "躯体在储藏室，室温常年四五度",
                 "revealed_by": "H08", "reveal_layer": "L2"},
                # P1-4 DLC 重审注记（二周目叠加层）：revealed_by=重审奖励线索，
                #   经 systems/retrial.rpy rt_record() 二周目发放（非 week-1 取得模型）。
                #   现象层（⛔ 禁归因），锚定 T-Table §四（L3553 宫古 12:10 取食发现躯体）。
                {"time_anchor": "12:10", "level": "L5",
                 "text": "重审：躯体在取食时被发现",
                 "revealed_by": "C_重审时序", "reveal_layer": "L4"},
            ],
        },
        "day4_timeline": {
            "target_type": "timeline",
            "target_id": "day4_timeline",
            "annotations": [
                {"time_anchor": "07:00", "level": "H",
                 "text": "全裸死于浴室，头身首次同处一室",
                 "revealed_by": "H09", "reveal_layer": "L2"},
                {"time_anchor": "13:30", "level": "H",
                 "text": "多侍摩棺中被斩首，似经冷冻保存",
                 "revealed_by": "H10", "reveal_layer": "L2"},
            ],
        },
        "day5_timeline": {
            "target_type": "timeline",
            "target_id": "day5_timeline",
            "annotations": [
                {"time_anchor": "14:30", "level": "L3",
                 "text": "第七种解答：为凶手而做的环境设定",
                 "revealed_by": "R05", "reveal_layer": "L3"},
                {"time_anchor": "18:00", "level": "H",
                 "text": "双胞胎在湖心小船上被一同斩首",
                 "revealed_by": "H11", "reveal_layer": "L2"},
                {"time_anchor": "18:20", "level": "H",
                 "text": "二人皆穿赤色春衫，牡丹被血染红",
                 "revealed_by": "H45", "reveal_layer": "L2"},
                {"time_anchor": "19:00", "level": "H",
                 "text": "锦书：湖示意图＋码头箭头＋「2点」＋「秘密」",
                 "revealed_by": "H52", "reveal_layer": "L2"},
                # ⛔「2点」＝时间读法（09-17 已撤回「身份签名」误读），不写身份签名
            ],
        },
        "day6_timeline": {
            "target_type": "timeline",
            "target_id": "day6_timeline",
            "annotations": [
                {"time_anchor": "07:20", "level": "H",
                 "text": "头颅被摆在 LP 唱片之上",
                 "revealed_by": "H12", "reveal_layer": "L2"},
            ],
        },
        "day8_timeline": {
            "target_type": "timeline",
            "target_id": "day8_timeline",
            "annotations": [
                {"time_anchor": "09:30", "level": "L4",
                 "text": "额发后的脸（指认绢代）",
                 "revealed_by": "R10", "reveal_layer": "L4"},
                {"time_anchor": "10:00", "level": "H",
                 "text": "唯一诡计＝畝傍案",
                 "revealed_by": "H40", "reveal_layer": "L4"},
                {"time_anchor": "10:30", "level": "L3",
                 "text": "备用钥匙的覆灰是伪证",
                 "revealed_by": "R09", "reveal_layer": "L4"},
                {"time_anchor": "11:00", "level": "H",
                 "text": "砒霜两年，一切始于两年前",
                 "revealed_by": "Q11", "reveal_layer": "L4"},
                # ⚠️ Q11 是 Q 类（无注册表，add_clue 自带 title/text 落账 d8:243），设计内
            ],
        },
        
        # ────────────────────────────────────────────────────────────────────────
        # 平面图注记（P0-3 类型 A）
        # ────────────────────────────────────────────────────────────────────────
        "mansion_1f": {
            "target_type": "plan_view",
            "target_id": "mansion_1f",
            "annotations": [
                # 地狱之门（中央偏右，密室核心）
                {"x": 0.62, "y": 0.45, "level": "H",
                 "text": "地狱之门密室",
                 "revealed_by": "H03", "reveal_layer": "L2"},
                # 玄关衣帽架（左上，伊都首级发现地）
                {"x": 0.22, "y": 0.28, "level": "H",
                 "text": "衣帽架——伊都首级悬挂处",
                 "revealed_by": "H03", "reveal_layer": "L2"},
                # 餐厅（左侧中部）
                {"x": 0.25, "y": 0.55, "level": "H",
                 "text": "晚餐现场",
                 "revealed_by": "H01", "reveal_layer": "L2"},
                # 肖像画/暗门（右上）
                {"x": 0.75, "y": 0.32, "level": "U",
                 "text": "肖像画微歪，疑有暗门",
                 "revealed_by": "U07", "reveal_layer": "L3"},
            ],
        },
        
        "mansion_2f": {
            "target_type": "plan_view",
            "target_id": "mansion_2f",
            "annotations": [
                # 书房（中央，双脚发现地）
                {"x": 0.50, "y": 0.45, "level": "H",
                 "text": "书房——双脚藏于书桌抽屉",
                 "revealed_by": "H07", "reveal_layer": "L2"},
                # 保险柜位置（右侧）
                {"x": 0.72, "y": 0.50, "level": "H",
                 "text": "保险柜——备用钥匙覆灰",
                 "revealed_by": "H21", "reveal_layer": "L2"},
                # 储藏室（左下，第三案躯体）
                {"x": 0.28, "y": 0.68, "level": "H",
                 "text": "储藏室——常年四五度",
                 "revealed_by": "H08", "reveal_layer": "L2"},
                # 浴室（右下，第四案现场）
                {"x": 0.70, "y": 0.72, "level": "H",
                 "text": "浴室——全裸斩首现场",
                 "revealed_by": "H09", "reveal_layer": "L2"},
            ],
        },
        
        # ────────────────────────────────────────────────────────────────────────
        # 坐席图注记（P0-3 类型 C）
        # ────────────────────────────────────────────────────────────────────────
        "dinner_d1": {
            "target_type": "seat_map",
            "target_id": "dinner_d1",
            "annotations": [
                # 装饰甲胄位置（假定在餐桌右侧墙边）
                {"x": 0.82, "y": 0.45, "level": "H",
                 "text": "装饰甲胄——鞋小到穿不进",
                 "revealed_by": "H17", "reveal_layer": "L2"},
                # 伊都座位（假定上座位置）
                {"x": 0.50, "y": 0.25, "level": "H",
                 "text": "伊都座位",
                 "revealed_by": "H01", "reveal_layer": "L2"},
                # 发现躯体位置（餐桌下方/附近）
                {"x": 0.50, "y": 0.55, "level": "H",
                 "text": "无头躯体发现位置",
                 "revealed_by": "H01", "reveal_layer": "L2"},
            ],
        },
    }


    # ────────────────────────────────────────────────────────────────────────────
    # 三、结构自检（纯函数 · UI 与探针共用 · 不读全局）
    # ────────────────────────────────────────────────────────────────────────────

    def tl_validate_annotation(spec, target_type):
        """校验单条注记 → (ok, [错误串])。

        ⚠️ 只校验**结构**，不校验语义正确性（location 命名一致性属交叉校验，
        由 tl_crosscheck_locations 承担）。
        """
        if not isinstance(spec, dict):
            return (False, ["注记必须是 dict，实际 %s" % type(spec).__name__])
        errs = []

        # ── 定位键 ──
        pos_keys = OVERLAY_POS_KEYS.get(target_type, ("x", "y"))
        for k in pos_keys:
            if k not in spec:
                errs.append("缺定位键 %s（target_type=%s）" % (k, target_type))
            elif k == "time_anchor":
                v = spec[k]
                if not isinstance(v, str) or len(v) != 5 or v[2] != ":":
                    errs.append("time_anchor 需 HH:MM，实际 %r" % (v,))
                elif not (v[0].isdigit() and v[1].isdigit() and v[3].isdigit() and v[4].isdigit()):
                    errs.append("time_anchor 需全数字 HH:MM，实际 %r" % (v,))
            else:
                v = spec[k]
                if not isinstance(v, (int, float)):
                    errs.append("%s 需数值，实际 %r" % (k, v))
                elif not (0.0 <= float(v) <= 1.0):
                    errs.append("%s 需 0-1 相对坐标，实际 %r" % (k, v))

        # ── level ──
        if "level" not in spec:
            errs.append("缺 level")
        elif spec["level"] == OVERLAY_FORBIDDEN_LEVEL:
            errs.append("level=dark 禁入注记（暗线只走倒带）")
        else:
            allowed = OVERLAY_LEVELS.get(target_type, ())
            if allowed and spec["level"] not in allowed:
                errs.append("level=%r 不在 %s 允许集 %s" % (spec["level"], target_type, list(allowed)))

        # ── text ──
        txt = spec.get("text")
        if not isinstance(txt, str) or not txt.strip():
            errs.append("text 需非空字符串")
        elif len(txt) > OVERLAY_TEXT_MAX:
            errs.append("text 超 %d 字（实际 %d）" % (OVERLAY_TEXT_MAX, len(txt)))

        # ── revealed_by ──
        if not spec.get("revealed_by"):
            errs.append("缺 revealed_by（无触发线索的注记等于永远不亮）")

        return (not errs, errs)


    def tl_validate_group(spec):
        """校验整组 overlay_annotation → (ok, [错误串])。"""
        if not isinstance(spec, dict):
            return (False, ["组必须是 dict，实际 %s" % type(spec).__name__])
        tt = spec.get("target_type")
        if tt not in OVERLAY_TARGET_TYPES:
            return (False, ["target_type=%r 不在 %s" % (tt, list(OVERLAY_TARGET_TYPES))])
        errs = []
        tid = spec.get("target_id")
        if not isinstance(tid, str) or not tid.strip():
            errs.append("target_id 需非空字符串")
        anns = spec.get("annotations")
        if not isinstance(anns, list):
            errs.append("annotations 需 list")
        else:
            for i, a in enumerate(anns):
                for e in tl_validate_annotation(a, tt)[1]:
                    errs.append("[%s][%d] %s" % (tid, i, e))
        return (not errs, errs)


    # ────────────────────────────────────────────────────────────────────────────
    # 四、运行时读取（供 UI 组件调用）
    # ────────────────────────────────────────────────────────────────────────────

    def tl_get_group(target_id):
        """取某载体的整组注记（未注册返回空结构，不抛异常）。"""
        g = DAY_ANNOTATIONS.get(target_id)
        if isinstance(g, dict):
            return g
        return {"target_type": None, "target_id": target_id, "annotations": []}


    def tl_revealed_notes(target_id, collected):
        """取某载体上**已亮起**的注记列表（revealed_by 的线索 ∈ collected）。

        ⛔ 未亮起的注记不返回（不是灰显）——P0-3 §5.2 揭示纪律。
        """
        g = tl_get_group(target_id)
        have = set(collected or ())
        return [a for a in g.get("annotations", []) if a.get("revealed_by") in have]


    def tl_annotation_count(target_id):
        """某载体的注记总数（含未亮起）——供 UI 显示「待解锁」计数用。"""
        return len(tl_get_group(target_id).get("annotations", []))
