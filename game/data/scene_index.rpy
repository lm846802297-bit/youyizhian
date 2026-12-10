# -*- coding: utf-8 -*-
# ============================================================================
# data/scene_index.rpy —— 场景重看索引（推理逆向 #1 · 三重编码索引 · P1）
# ----------------------------------------------------------------------------
# 规格权威：docs/02_系统设计/报告_推理游戏逆向拆解_精选六款_20261025.md
#   §1.5 落地规格（L100-133）：新建本文件（SCENE_INDEX）；三条硬纪律；
#   风险建议先做 d1/d7 试点。主人裁定：d1/d7 试点 · 完整场景文本回放。
#   C-4 裁定（L524）：组合失败弹「此组合无内容」＝C3 越线 ⇒ **静默**。
#   C-9 裁定（L529）：剪影认人复用 ft_revealed 的 reveal_h 门槛（本轮不做）。
#
# 核心玩法（照抄 Type Help 骨架，砍掉它的病）：
#   玩家在手帐里主动指定「哪一天 × 哪间房 × 谁在场」三重编码，
#   命中 → 回放「当时的现场重述」；未命中 → **静默**（不报错、不提示）。
#
# 🔴🔴 三条硬纪律（§1.5，逐条自检）：
#   ① ⛔ 绝不显示「还剩 N 段未解锁」（C3 零分母）——不把「没读完」量化。
#   ② ⛔ 组合失败静默——与 `has()` 缺 R 钥匙不提示不计数同纪律（C-4）。
#   ③ ✅ 剪影→认人接 `family_tree.rpy:83 ft_revealed` 的 reveal_h 门槛，
#      ⛔ 本轮不做剪影认人（只做编码回放），留待后续按 C-9 升级。
#
# 🔴 现象层纪律：回放文本从原文**逐字摘录**（⛔ 不改写、⛔ 不判对错、
#   ⛔ 不下结论）；只含「现象层」可观察内容，⛔ 不含真凶断言／结局剧透。
#   d1_hall 安全段＝门厅描写＋木更津／辻村对话＋甲胄缺铁靴伏笔（无剧透）；
#   d7_lecture 按主人裁定只回放「到场＋开场白」现象层段
#   （⛔ 不包含 L284「木更津君才是本案的真凶」——C1 不剧透，永不可动）。
# ⚠️ 无 init offset——本文件含 label（用 cg_hall 等 image/transform），
#   init offset=-1 会使 lint 静态分析时 image 未注册而误报「not an image」；
#   数据 define 与 helper 同 init 0 优先级、按文件顺序即可（estate_cast.rpy
#   无 label 才用 init offset=-1；本文件⛔ 不用）。
# ============================================================================


# ============================================================================
# SCENE_INDEX —— 场景重看索引（增量数据，单一事实源）
#   key：scene_id（唯一）
#   day      ：第几天（1-7，与 estate_current_day() 对齐）
#   place    ：地点 id（必须 ∈ ESTATE_PLACES）
#   cast     ：在场角色 id 列表（与场景实际出场一致）
#   cast_display：旋钮显示名（⛔ 不上屏内部 id；仅 UI 展示）
#   replay   ：回放 label 名（独立 label，以 return 收束，⛔ 不 call 原主线 label）
#   unlock_by：需持有的线索（"证明你懂了"，用 has() 判定；None/空＝无需）
#   hint     ：现象层提示（⛔ 不上屏计数；仅作 UI 提示语）
# ----------------------------------------------------------------------------
# ⛔ 纪律：
#   · unlock_by 用 has()（systems/flags.rpy:36）——「缺钥匙不提示不计数」。
#   · replay 是**独立回放 label**（⛔ 不 call ch1_hall/ch2_makkato_lecture——
#     二者均以 `jump` 推进主线，直接 call 会推进主线而非返回手帐）。
#   · 回放文本只摘录现象层可观察内容，⛔ 不改写判定／不投线索／不剧透。
# ============================================================================
define SCENE_INDEX = {
    # ── d1 试点：第 1 日·门厅（ch1_hall）──
    #   场景文本：script/d1_arrival.rpy ch1_hall（L252-357）。
    #   出场：木更津（kisarazu）／辻村（tsujimura）。
    #   现象层核心：门厅描写＋甲胄缺铁靴伏笔（右座无铁靴、露出支撑管）。
    #   unlock_by=H01（伊都的无头尸·「脚套甲胄铁靴」）——与甲胄伏笔精确对应，
    #   「证明你懂了」：玩家持有该线索才可重看这段（C-4 静默纪律）。
    "d1_hall": {
        "day": 1,
        "place": "hall",
        "cast": ["kisarazu", "tsujimura"],
        "cast_display": ["木更津", "辻村"],
        "replay": "scene_replay_d1_hall",
        "unlock_by": ["H01"],
        "hint": "门厅 · 木更津与辻村的初场",
    },

    # ── d7 试点：第 7 日·会客厅（ch2_makkato_lecture 开场）──
    #   场景文本：script/d7_church.rpy ch2_makkato_lecture（L94-173）。
    #   出场：麦卡托（makkato）／辻村（tsujimura）／香月（kozuki）。
    #   ⚠️ 主人裁定（2026-11-02）：只回放「到场＋开场白」现象层段
    #     （L112-113 到场旁白 ＋ L163-173 麦卡托开场白）。
    #   ⛔ 不包含 L284「因为木更津君才是本案的真凶！」——C1 不剧透，永不可动。
    #   unlock_by=H08（畝傍的白粉·第 3 日案核心）——讲座开场「且说这次的案子」
    #   即指畝傍案（d7_church.rpy:401 journal_forced 畝傍条目佐证）。
    # D7 replay also requires R05, awarded after the original lecture opening.
    "d7_lecture": {
        "day": 7,
        "place": "hall",
        "cast": ["makkato", "tsujimura", "kozuki"],
        "cast_display": ["麦卡托", "辻村", "香月"],
        "replay": "scene_replay_d7_lecture",
        "unlock_by": ["H08", "R05"],
        "hint": "第七日 · 麦卡托的讲座开场",
    },

    # ── d2 扩展：第 2 日·楼梯平台肖像画（d2_portraits）──
    #   场景文本：script/d2_encounter.rpy d2_portraits（L289-329）。
    #   出场：夕颜（yugao）。
    #   现象层核心：肖像画描写＋夕颜初见＋绢代养女背景（黑玫瑰/白鸦隐喻伏笔）。
    #   unlock_by=H58（收养夕颜的推手——祖母在旁力劝）——与「夕颜是养女／
    #   绢代是祖母」精确对应，「证明你懂了」：玩家持有该线索才可重看这段。
    "d2_portraits": {
        "day": 2,
        "place": "portrait_hall",
        "cast": ["yugao"],
        "cast_display": ["夕颜"],
        "replay": "scene_replay_d2_portraits",
        "unlock_by": ["H58"],
        "hint": "第二日 · 楼梯平台的肖像画与夕颜",
    },

    # ── d3 扩展：第 3 日·畝傍房间前的尖叫与首级（d3_amine_case）──
    #   场景文本：script/d3_amine.rpy d3_amine_case（L413-450）。
    #   出场：山部（yamabe）／日纱（hisae）——该段实际在场者（木更津稍后才到）。
    #   现象层核心：尖叫→跑上楼→山部／日纱崩溃→首级发现→北欧箱。
    #   unlock_by=H08（畝傍的白粉·第 3 日案核心）——畝傍案现象层核心，
    #   「证明你懂了」：玩家持有该线索才可重看这段。
    "d3_amine_case": {
        "day": 3,
        "place": "corridor",
        "cast": ["yamabe", "hisae"],
        "cast_display": ["山部", "日纱"],
        "replay": "scene_replay_d3_amine_case",
        "unlock_by": ["H08"],
        "hint": "第三日 · 畝傍房间前的尖叫与首级",
    },

    # ── d6 扩展：第 6 日·日纱自室现场（d6_branch_stay）──
    #   场景文本：script/d6_branch_morning.rpy d6_branch_stay（L122-135）。
    #   出场：辻村（tsujimura）——d6 日纱自室现场确定的警部问话者；
    #   「房间里还站着好几个人」为笼统在场者，可枚举确认者仅辻村。
    #   现象层核心：「唱片在矮桌上。头也在矮桌上」——日纱案现象层（H12）。
    #   unlock_by=H12（唱片上的头颅·第 6 日案核心）——「证明你懂了」：
    #   玩家持有该线索才可重看这段。
    "d6_hisae_room": {
        "day": 6,
        "place": "hisae_room",
        "cast": ["tsujimura"],
        "cast_display": ["辻村"],
        "replay": "scene_replay_d6_hisae_room",
        "unlock_by": ["H12"],
        "hint": "第六日 · 日纱自室的矮桌与唱片",
    },

    # ── d4 扩展：第 4 日·门厅（d4_morning 早晨段）──
    #   场景文本：script/d4_sizuma.rpy d4_morning（L22-70，跳 U56 写入行）。
    #   出场：木更津（kisarazu）——第 4 日早晨门厅的恐吓信分析。
    #   现象层核心：木更津分析恐吓信投递范围与不在场证明（「凶手就是
    #   静马和菅彦中的某一个」为二选一推理，⛔ 非真凶断言——现象层安全）。
    #   unlock_by=H26（两封信同时送到）——木更津分析的核心时间关系
    #   「凶手寄信得在伊都之后」，「证明你懂了」：玩家持有该线索才可重看。
    "d4_morning": {
        "day": 4,
        "place": "hall",
        "cast": ["kisarazu"],
        "cast_display": ["木更津"],
        "replay": "scene_replay_d4_morning",
        "unlock_by": ["H26"],
        "hint": "第四日 · 木更津在门厅分析恐吓信",
    },

    # ── d5 扩展：第 5 日·门前/玄关（ch2_d5_arrive）──
    #   场景文本：script/d5_makkato.rpy ch2_d5_arrive（L39-125，跳 menu/副作用/语音）。
    #   出场：麦卡托（makkato）／香月（kozuki）。
    #   现象层核心：麦卡托到场→初见对话→名片→得知静马死亡→上楼。
    #   ⛔ 不含 L110-115 menu（玩家交互——回放是「重看」非「重选」）。
    #   unlock_by=H09（静马之死）——麦卡托因静马被杀而来，
    #   「证明你懂了」：玩家持有该线索才可重看这段。
    "d5_arrive": {
        "day": 5,
        "place": "hall",
        "cast": ["makkato", "kozuki"],
        "cast_display": ["麦卡托", "香月"],
        "replay": "scene_replay_d5_arrive",
        "unlock_by": ["H09"],
        "hint": "第五日 · 麦卡托到场与初见",
    },
}
# ============================================================================
# Helper（init python）
#   · scene_index_unlocked(entry)：unlock_by 是否全部持有（has()，缺钥匙不提示）
#   · scene_index_match(day, place, cast)：三重编码命中 → 返回 entry / None（静默）
#   · scene_index_cast_names(cast_ids)：角色 id → 显示名（⛔ 不上屏 id）
#   · scene_index_trigger(entry)：回放入口（call replay label，return 收束）
# ============================================================================
init python:

    def scene_index_unlocked(entry):
        """unlock_by 是否全部持有。空/None ⇒ 恒真（无门禁）。
        ⛔ 用 has()（systems/flags.rpy:36）——「缺钥匙不提示不计数」（C-4 纪律）。
        """
        ubs = entry.get("unlock_by") or []
        for ub in ubs:
            if not has(ub):
                return False
        return True

    def scene_index_match(day, place, cast):
        """三重编码命中 → 返回 entry / None（⛔ 未命中静默，不弹「此组合无内容」）。
        命中条件：day 相等 且 place 相等 且 **指定者 ∈ 在场者列表**（cast 单选）。
        ⛔ 「谁在场」是**单人选**（指认一个人），命中＝该人确实在场；
           规格 §1.5 的 cast 数据侧是在场者**列表**，旋钮侧选**一人**。
        ⛔ 只匹配已解锁条目（unlock_by 未持有则不命中——「没钥匙不提示」）。
        """
        if cast is None:
            return None
        for eid, entry in SCENE_INDEX.items():
            if entry.get("day") != day:
                continue
            if entry.get("place") != place:
                continue
            # 指定者 ∈ 在场者列表（单选命中）
            if cast not in (entry.get("cast") or []):
                continue
            if not scene_index_unlocked(entry):
                return None
            return entry
        return None

    def scene_index_cast_names(cast_ids):
        """角色 id → 显示名（按 characters.rpy 的角色名；⛔ 不上屏内部 id）。
        ⛔ 只用于 UI 展示；命中判定用 id 集合（scene_index_match）。
        """
        names = []
        for cid in (cast_ids or []):
            # 从 characters.rpy 的角色映射取显示名（若无则回退 id）
            names.append({
                "kisarazu": "木更津",
                "tsujimura": "辻村",
                "makkato": "麦卡托",
                "kozuki": "香月",
                "yugao": "夕颜",
                "yamabe": "山部",
                "hisae": "日纱",
            }.get(cid, cid))
        return names

    def scene_index_all_days():
        """可选项：全部出现的 day（去重排序）。"""
        days = sorted({e.get("day") for e in SCENE_INDEX.values() if e.get("day")})
        return days

    def scene_index_all_places():
        """可选项：全部出现的 place id（去重）。"""
        return sorted({e.get("place") for e in SCENE_INDEX.values() if e.get("place")})

    def scene_index_all_casts():
        """可选项：全部出现的 cast id（去重排序，按 characters 顺序）。"""
        seen = set()
        ordered = []
        for e in SCENE_INDEX.values():
            for cid in (e.get("cast") or []):
                if cid not in seen:
                    seen.add(cid)
                    ordered.append(cid)
        return ordered

    def scene_index_has_place(place):
        """该 place 是否有 SCENE_INDEX 条目（地图入口显隐判定）。
        ⛔ 只判存在性，不判解锁（地图上不显示「已解锁 N 处」——C3 零分母）。
        """
        if not place:
            return False
        return any(e.get("place") == place for e in SCENE_INDEX.values())

    def scene_index_trigger(entry):
        """回放入口：call replay label（以 return 收束，回手帐）。
        ⛔ 不 call 原主线 label（ch1_hall/ch2_makkato_lecture 均 `jump` 推进主线）。
        ⛔ 只允许已解锁条目；未解锁静默（与 has() 纪律一致）。
        """
        if not scene_index_unlocked(entry):
            return
        rl = entry.get("replay")
        if not rl:
            return
        # 调用独立回放 label（renpy.call_in_new_context 隔离上下文，保证 return 回手帐）
        ambience_before = dict(store._ambience_current)
        space_before = store._audio_space_now
        try:
            renpy.call_in_new_context(rl)
        finally:
            # Ren'Py restores channel context; these store values are shared.
            store._ambience_current.clear()
            store._ambience_current.update(ambience_before)
            store._audio_space_now = space_before
# ============================================================================
# Screen：三重编码重看（三旋钮 UI）
#   三个旋钮：［哪一天］ × ［哪间房］ × ［谁在场］
#   玩家选定组合 → 若命中（scene_index_match）→ 回放「当时的现场重述」；
#                     → 未命中 → **静默**（不报错、不提示「此组合无内容」，C-4）。
#   ⛔ 三条硬纪律（§1.5）：
#     ① 绝不显示「还剩 N 段未解锁」（C3 零分母）——本屏无任何计数/分母。
#     ② 组合失败静默——未命中时按钮不反馈（与 has() 缺钥匙同纪律）。
#     ③ 剪影→认人本轮不做（只编码回放）。
#   ⛔ 零分母：不显「可重看 N 段」「已解锁 x/y」。
#   ⛔ 玩家面四不：不判对错、不剧透、不下结论、不代劳推理。
# ============================================================================
# ⛔ store 级变量（screen `default` 是 screen 作用域，`Function` 回调读不到；
#   必须 store 级，`SetVariable` 写 store，回调读 store.scene_replay_*）。
default scene_replay_day = 0     # 0=未选；否则=day（1-7）
default scene_replay_place = ""  # ""=未选；否则=place id
default scene_replay_cast = ""   # ""=未选；否则=cast id（单选·指认一人）

screen scene_replay_screen():
    modal True
    zorder 260  # 高于 notebook_3d_screen(200) / family_tree(250)
    key "K_ESCAPE" action Hide("scene_replay_screen")

    add Solid("#0a0a0a", xysize=(config.screen_width, config.screen_height))

    # 标题
    text "场景重看":
        xalign 0.5 yalign 0.06 size 26 color "#cdbfa0" bold True
    text "指定那一天的场景，重新看一看当时的光景。":
        xalign 0.5 yalign 0.11 size 14 color "#888"

    # 三旋钮区
    frame:
        xalign 0.5 yalign 0.32 xsize 900 ysize 360 background "#1c1814" padding (24, 24, 24, 24)
        vbox:
            spacing 20
            # 旋钮①：哪一天
            hbox:
                spacing 12
                text "哪一天：" size 16 color "#cdbfa0" xalign 0.0 yalign 0.5
                for _d in scene_index_all_days():
                    textbutton ("第%d天" % _d):
                        text_color ("#f3e2bc" if scene_replay_day == _d else "#888")
                        text_size 16
                        action SetVariable("scene_replay_day", _d)
            # 旋钮②：哪间房
            hbox:
                spacing 12
                text "哪间房：" size 16 color "#cdbfa0" xalign 0.0 yalign 0.5
                for _p in scene_index_all_places():
                    $ _pn = ESTATE_PLACES.get(_p, {}).get("name", _p)
                    textbutton _pn:
                        text_color ("#f3e2bc" if scene_replay_place == _p else "#888")
                        text_size 16
                        action SetVariable("scene_replay_place", _p)
            # 旋钮③：谁在场（单选·指认一人；命中＝该人在场）
            hbox:
                spacing 12
                text "谁在场：" size 16 color "#cdbfa0" xalign 0.0 yalign 0.5
                for _c in scene_index_all_casts():
                    $ _cn = scene_index_cast_names([_c])[0]
                    textbutton _cn:
                        text_color ("#f3e2bc" if scene_replay_cast == _c else "#888")
                        text_size 16
                        action SetVariable("scene_replay_cast", _c)

    # 命中 → 回放；未命中 → 静默（⛔ 无「此组合无内容」提示）
    hbox:
        xalign 0.5 yalign 0.80 spacing 20
        textbutton "回看":
            text_color "#cdbfa0"
            text_size 18
            # ⛔ 未命中静默：命中才触发（scene_index_match 返回 None 时不动作）
            action Function(_scene_replay_try)
        textbutton "合上":
            action Hide("scene_replay_screen")
            text_color "#888"
            text_size 16
init python:
    def _scene_replay_try():
        """回看按钮：命中 → 关 UI＋回放；未命中 → 静默（⛔ 不提示「无内容」）。
        ⛔ 未命中时完全不反馈（与 has() 缺钥匙不提示同纪律，C-4）。
        ⛔ 命中后：先 Hide 本屏（回放是独立上下文），再 call replay label。
        ⛔ 用 renpy.call_in_new_context 隔离上下文——replay label 以 return
           收束后回到手帐上下文（⛔ 不推进主线）。
        """
        entry = scene_index_match(
            store.scene_replay_day,
            store.scene_replay_place,
            store.scene_replay_cast,
        )
        if entry is None:
            # ⛔ 静默：未命中不弹任何提示（C-4 纪律）。
            return None
        # 命中：关本屏，回放
        try:
            renpy.hide_screen("scene_replay_screen", immediately=True)
        except Exception:
            pass
        scene_index_trigger(entry)
        return None

    def _scene_replay_from_map(place):
        """地图入口：预选 place，打开三重编码重看屏。
        ⛔ 只预选 place（玩家仍须选 day/cast——三重编码语义不变）。
        ⛔ 该 place 无 SCENE_INDEX 条目时不显示入口（由 scene_index_has_place 判定）。
        """
        store.scene_replay_place = place or ""
        renpy.show_screen("scene_replay_screen")
