# ============================================================================
# systems/retro_rebuild.rpy —— 推翻重建系统
# ----------------------------------------------------------------------------
# 灵感：Staffer Retro 异能追忆（2026，Steam 95%好评）
# 核心玩法：先喂你一个逻辑自洽的"圆满假结局"，再逼你抓破绽推翻重建
# 这是整个螺旋六层结构的元推理骨架
# ============================================================================
init offset = -3


# ============================================================================
# ⚠️ 死屏组封版 · 2026-10-02
#   下方 RETRO_FALSIFIABLE 数据 + screen retro_rebuild_screen / falsify_dialog /
#   retro_reconstruct_screen + 函数 open_falsify_dialog/confirm_falsify/confirm_reconstruct
#   是早期原型（generic 样例、无三选一判定）。真·二周目证伪已由 data/retro_cases.rpy
#   的 RF1–RF4 + screen retro_falsify_screen + label retro_do_falsify 承担，
#   入口 retro_intro_cutscene 已接活流程 d1_arrival 二周目分支。
#   本组无人 ShowScreen（grep 确认），保留仅为存档参考，勿恢复、勿在其上加新证伪案。
# ----------------------------------------------------------------------------
# 🔴 2026-10-10 订正（上一句「本组无人 ShowScreen」当时为真，但已不再准确）：
#   经取证，`systems/toolbox_menu.rpy` 曾残留一个活入口
#   `ShowTransient("retro_rebuild_screen")`（按钮「推翻你的答案」，受 can_enter_retro() 门控）
#   —— 即**封版时未一并清理**。该入口已由本轮**撤下并注释保留**。
#   ⛔ 现状：本组**确已零可达**（见 `tools/find_unrendered_sources.py --who retro_rebuild_screen`）。
#   ⭐ 留此订正的理由：原句是「grep 确认」，而后来的残留入口说明
#      **一次 grep 不能永久担保零可达** —— 后人若再看到类似断言，应重新验证而非采信。
#   ⚠️ 另注：本组数据 `RETRO_FALSIFIABLE`（9 条 R02/R09/R03/R26/R05/R20/R17/R28/R24）
#      **内容并非 generic**（前提与反证均与真相圣经对得上），但**未被活流程使用**；
#      真系统只覆盖 4 条（RF1–RF4）。⛔ 若将来要扩充证伪案，须加进 `data/retro_cases.rpy`，
#      ⛔ 不可在此文件上做（本横幅原话）。
#   🔴 若将来**有人要恢复本组**，⛔ 必先修一处宪法 C3 违规：
#      `screen retro_rebuild_screen` 的 `:258`
#      「已推翻：x / N 条伪推论（P%）」——⛔ 2026-10-26 已按宪法 C2 移除该计数文案与进度条，见屏内注释
#      ＋ 其上方进度条 `:253`（`xsize 594 * count / total`）—— x/N 计数 ＋ 百分比，
#      命中《开发要求》§一·补2 b3.3 第①类。封版期间**零可达**故暂不修（保留存档原貌）。
# ============================================================================
# 数据：可被证伪的R钥匙（死原型，见上方封版横幅）
# ============================================================================
define RETRO_FALSIFIABLE = {
    "R02": {
        "title": "斩首只是为了藏尸",
        "original_premise": "斩首是为了把脸毁掉，让人认不出死者身份——普通的藏尸手法。",
        "new_evidence": "但每具尸体的头都被好好放在了显眼的位置——这不是藏，是展示。",
        "conclusion": "斩首的真正功能不是藏尸，是让身份可被替换。每一颗头下面，都可能是另一个人。",
        "reveal_layer": "L2",
        "unlock_day": 3,
    },
    "R09": {
        "title": "那层灰是自然落的",
        "original_premise": "尸体上的那层灰，是房间里日积月累落下来的——说明死了很久了。",
        "new_evidence": "但那灰覆得太匀了——连眼皮上、嘴唇缝里都有。自然落灰不会这么均匀。",
        "conclusion": "那层灰是人为撒上去的。有人故意伪造了死亡时间。这是伪证。",
        "reveal_layer": "L3",
        "unlock_day": 4,
    },
    "R03": {
        "title": "委托信是伊都写的",
        "original_premise": "伊都写了委托信，请侦探来查案——一切都是从这封信开始的。",
        "new_evidence": "但伊都死于前夜。死人怎么写信？这封信是冒名伪造的。",
        "conclusion": "委托信是假的。有人把侦探「请」进了这座馆——这是一场请君入瓮的局。",
        "reveal_layer": "L2",
        "unlock_day": 2,
    },
    "R26": {
        "title": "钥匙是偶然发现的",
        "original_premise": "房间钥匙是在有马尸体旁边偶然发现的——这是密室成立的关键证据。",
        "new_evidence": "但最早发现钥匙的是木更津。谁先接触尸体，谁才有机会把钥匙塞进去。",
        "conclusion": "密室是伪造的。有人把钥匙塞进了死者手里——而那个人，就是先到现场的人。",
        "reveal_layer": "L3",
        "unlock_day": 5,
    },
    "R05": {
        "title": "侦探是被请来的",
        "original_premise": "我们是被伊都的委托信请来的——我们是客人，是局外人。",
        "new_evidence": "但从一开始，我们就是被「安排」来的。凶手把自己（与侦探）「请」进了苍鸦城。",
        "conclusion": "你不是局外人。你从一开始就在局里——这场戏，你也是演员之一。",
        "reveal_layer": "L2",
        "unlock_day": 1,
    },
    "R20": {
        "title": "所有人都在说谎",
        "original_premise": "三个证人的证词对不上——有人在撒谎，时间线是混乱的。",
        "new_evidence": "但夕颜的不在场证明是完整的——她从遇见木更津开始就一直和「我」在一起。",
        "conclusion": "不是所有人都在说谎。只有夕颜有完美的不在场证明——她是唯一的清白者，也是最大的嫌疑人。",
        "reveal_layer": "L4",
        "unlock_day": 5,
    },
    "R17": {
        "title": "日纱只是悲痛的母亲",
        "original_premise": "日纱为双胞胎的死痛哭失态——她只是个可怜的、失去孩子的母亲。",
        "new_evidence": "但她哭得太过了——那不是丧子之痛，是表演。是做给别人看的。",
        "conclusion": "日纱在演戏。她的悲痛是假的——她知道真相，甚至，她就是真相的一部分。",
        "reveal_layer": "L4",
        "unlock_day": 6,
    },
    "R28": {
        "title": "叙述者是中立的",
        "original_premise": "「我」只是个旁观的侦探助手——叙述者是中立的，说的都是真话。",
        "new_evidence": "我知道的每件事，都来得不早不晚。这不是巧合——是有人在替我掐着点。",
        "conclusion": "叙述者不再可靠。「我」就是局中人——你看到的一切，都是经过筛选的。",
        "reveal_layer": "L5",
        "unlock_day": 7,
    },
    "R24": {
        "title": "你看到的就是全部",
        "original_premise": "你看到的一切都是真的——叙述者说的就是全部事实。",
        "new_evidence": "香月不再是叙述者，只是与你同行的人——叙述者的视角自此不再可靠。",
        "conclusion": "你看到的不是全部。有人在筛选你能看到的东西——真正的真相，藏在你看不到的地方。",
        "reveal_layer": "L5",
        "unlock_day": 7,
    },
}


# ============================================================================
# 状态
# ============================================================================
default persistent.retro_mode_unlocked = False  # 通关一次后解锁
default persistent.falsified_flags = []          # 已经被证伪的Flag列表
default persistent.retro_reconstructed = False   # 已经完成重建
default persistent.retro_progress_shown = False  # 已经提示过进度
# —— 二周目证伪案（data/retro_cases.rpy）的进度 ——
default persistent.ending_seen_e1 = False       # 一周目假结局是否已看完（RETRO 准入前提）
default persistent.retro_cleared = []           # 已通过的证伪案 id（RF1..RF4）


# ============================================================================
# 函数
# ============================================================================
init python:
    def is_flag_falsifiable(flag_id):
        """检查这条R钥匙是否可以被证伪。"""
        return flag_id in RETRO_FALSIFIABLE

    def is_flag_falsified(flag_id):
        """检查这条R钥匙是否已经被证伪。"""
        return flag_id in persistent.falsified_flags

    def falsify_flag(flag_id):
        """证伪一条R钥匙。"""
        if flag_id in RETRO_FALSIFIABLE and flag_id not in persistent.falsified_flags:
            persistent.falsified_flags.append(flag_id)
            return True
        return False

    def get_falsified_count():
        """获取已经被证伪的Flag数量。"""
        return len(persistent.falsified_flags)

    def get_total_falsifiable():
        """获取总共可证伪的Flag数量。"""
        return len(RETRO_FALSIFIABLE)

    def is_flag_unlocked(flag_id, current_day=7):
        """检查这条R钥匙在当前天数是否已解锁。"""
        if flag_id not in RETRO_FALSIFIABLE:
            return False
        return current_day >= RETRO_FALSIFIABLE[flag_id].get("unlock_day", 1)

    def get_unlocked_count(current_day=7):
        """获取当前已解锁的Flag数量。"""
        return sum(1 for k in RETRO_FALSIFIABLE.keys() if is_flag_unlocked(k, current_day))

    def get_falsified_percentage():
        """获取已证伪百分比。"""
        return int(get_falsified_count() / get_total_falsifiable() * 100)

    def all_falsified():
        """是否全部证伪了。"""
        return get_falsified_count() >= get_total_falsifiable()

    def unlock_retro_mode():
        """解锁推翻重建模式（一周目通关后调用）。"""
        persistent.retro_mode_unlocked = True

    def mark_reconstructed():
        """标记重建完成。"""
        persistent.retro_reconstructed = True

    def reset_retro_progress():
        """重置进度（新周目开始时调用）。"""
        persistent.falsified_flags = []
        persistent.retro_progress_shown = False
        persistent.retro_reconstructed = False

    def get_new_falsifiable_hint():
        """获取新解锁的可证伪提示（当玩家拿到新线索时调用）。"""
        new_ones = [k for k in RETRO_FALSIFIABLE.keys() if k not in persistent.falsified_flags]
        if new_ones:
            return new_ones[0]  # 返回第一个未证伪的

    # ---------- 二周目证伪案（data/retro_cases.rpy）准入与判定 ----------
    def can_enter_retro():
        """准入：没看完一周目假结局（E1），或不在二周目及以后，都进不了 RETRO。
        ⛔ 2026-10-02 修：原读 store.week_count（死代码 ch01_start 里的临时变量，活流程从不 set，
           永远=1 导致本函数恒 False、证伪屏进不去）。改读活流程真实周目 persistent.week_ever_reached
           （1=一周目 / 2=二周目 / >=3=三周目），与 d1_arrival 周目分流同口径。"""
        try:
            wk = getattr(persistent, "week_ever_reached", 0)
        except Exception:
            wk = 0
        return (wk >= 2) and bool(getattr(persistent, "ending_seen_e1", False))

    def judge_falsification(rf_id, chosen):
        """判定一条证伪案：chosen==answer → 'correct'，否则 'wrong'（wrong 不解释原因，
        由调用方跳 wrong_branch 走一小段错误剧情，再回到 RETRO）。"""
        case = get_retro_case(rf_id)
        if case is None:
            return "wrong"
        return "correct" if chosen == case["answer"] else "wrong"

    def mark_retro_cleared(rf_id):
        """证伪通过：记入进度、推进归因层、触发辉光管整数跳变。"""
        case = get_retro_case(rf_id)
        if case is None:
            return
        if rf_id in (persistent.retro_cleared or []):
            return  # 已推翻过，幂等——不重复爬层
        persistent.retro_cleared.append(rf_id)
        # ⛔ 2026-10-06 方案A：证伪不再逐条 +1。旧写法 4 条各 +1，在二周目开场（第一天剧情
        #   开始前的 retro_intro_cutscene）就把 truth_layer 从 1 刷到 5，重走主线再交 L1 文书
        #   又 +1 → 第一天即 L6「改稿 N 次」，双重计数爆表、提前点亮三周目终局形态。
        #   证伪只负责"推翻"，不负责"重建"：二周目基线 L2 由 retro_intro_cutscene 四条全塌后
        #   一次性 reach(2.0)；L3/L4/L5 靠重走主线、各层结案文书逐级 reach 归位（幂等不净增）。
        #   collapse_to_layer 字段仍用于屏上「→Lx」提示，不参与数值计算。

    def retro_case_ready(case):
        """该条证伪案是否已到"可复核"时机（J-11 · 2026-10-25）。

        判定口径＝同时持有该案的解锁线索和作为答案的反证。
        ⛔ 不显示"还差几条"、不计总数 —— 只决定这一条要不要出现在屏上。
        目的：去掉 ? 占位后仍给玩家一个**自然**的入口（他拿到新证据了，
        手帐里那条旧结论才变得可疑），而不是一张待办清单。
        """
        _rk = case.get("r_key")
        return (not _rk or has(_rk)) and bool(case.get("answer") and has(case["answer"]))

    def retro_ready_cases():
        """当前可复核的证伪案列表（含已推翻的，已推翻的要以删除线留在屏上）。"""
        _out = []
        for _c in RETRO_FALSIFICATIONS:
            _id = _c.get("id")
            if _id in (persistent.retro_cleared or []):
                _out.append(_c)          # 已推翻 → 永远显示（作为"归因坍缩"的痕迹）
            elif retro_case_ready(_c):
                _out.append(_c)          # 已就绪 → 显示，可点
        return _out

    def retro_has_pending_cases():
        if getattr(store, "week_count", 1) != 2 or not can_enter_retro():
            return False
        return any(c["id"] not in (persistent.retro_cleared or []) for c in retro_ready_cases())

    def all_retro_cleared():
        """4 条证伪案全部通过，才允许进二周目 L5 段。"""
        need = [c["id"] for c in RETRO_FALSIFICATIONS]
        return all(r in (persistent.retro_cleared or []) for r in need)


# ============================================================================
# Screen：推翻重建主界面
# ============================================================================
screen retro_rebuild_screen():
    modal True
    zorder 100

    add Solid("#0a0a0a", xysize=(1280, 720))

    # 标题
    text "↩️ 推翻你的答案":
        xalign 0.5
        yalign 0.04
        size 28
        color "#cdbfa0"
        bold True

    # 装饰线
    add "#b8924a" xalign 0.5 yalign 0.08 xsize 400 ysize 1

    # 说明
    text "你以为案子结束了？不——这些推论的前提，真的成立吗？":
        xalign 0.5
        yalign 0.11
        size 16
        color "#888"

    # ⛔ 2026-10-26（主人 m01806 裁定）：此处原有一条按 `get_falsified_count()/get_total_falsifiable()`
    #   计算宽度的进度条 ＋ 一行「已推翻：x / N 条伪推论（P%）」计数文案 ⇒ 两者都是
    #   宪法 C2「不暴露计数与缺口」的正面表达（分母＝总数、进度条＝进度，玩家面一律不许出现）。
    #   ⇒ 改为一句定性叙述：进度感由下面列表本身承担，⛔ 不再报任何数字。
    text "推翻的读法多了，你才会看见自己漏掉了什么。":
        xalign 0.5
        yalign 0.19
        size 14
        color "#8b7355"

    # 列表
    frame:
        xalign 0.5
        yalign 0.25
        xsize 900
        ysize 460
        background "#1a1a1a"
        padding (20, 20, 20, 20)

        vbox:
            spacing 10
            xalign 0

            for flag_id, flag_data in RETRO_FALSIFIABLE.items():
                $ falsified = is_flag_falsified(flag_id)
                $ unlocked = is_flag_unlocked(flag_id, 7)  # 二周目全部解锁

                # ⛔ 2026-10-26（主人 m01946 裁定）：原锁定行把「有些条目你看不到」写在了脸上
                #   （＝缺口/分母表达，违宪法 C2）⇒ 未解锁条目**整行不渲染**，只列当下可操作的推论。
                if unlocked:
                    button:
                        action Function(open_falsify_dialog, flag_id)
                        xfill True
                        background "#2a2520"
                        hover_background "#3a3530"
                        padding (10, 10, 10, 10)

                        hbox:
                            spacing 15
                            xalign 0

                            if falsified:
                                text "❌" size 20
                                vbox:
                                    spacing 2
                                    # 🔴 Bug#57 修正：原 `text "[flag_id] · [flag_data[title]]"`——
                                    #   Ren'Py 文本插值**不支持嵌套方括号**（`flag_data[title]` 里的
                                    #   title 被当变量名解析 → NameError）→ 工具箱
                                    #   ShowTransient("retro_rebuild_screen") 一开就崩
                                    #   （_screen_sweep_probe 实测命中）。改用 $ 预取 + 简单插值。
                                    $ _rr_title = flag_data.get("title", "")
                                    $ _rr_layer = flag_data.get("reveal_layer", "")
                                    text "[_rr_title]":
                                        size 15
                                        color "#666"
                                        strikethrough True
                                    text "已推翻 · 这条前提，已经站不住了":
                                        size 11
                                        color "#555"
                            else:
                                text "❓" size 20
                                vbox:
                                    spacing 2
                                    $ _rr_title2 = flag_data.get("title", "")
                                    text "[_rr_title2]":
                                        size 15
                                        color "#f3e2bc"
                                    text "点击检验这条推论":
                                        size 11
                                        color "#888"

    # 全部推翻后：重建按钮
    if all_falsified() and not persistent.retro_reconstructed:
        textbutton "✨ 所有伪推论都被推翻了——重建真正的真相":
            xalign 0.5
            yalign 0.86
            action ShowTransient("retro_reconstruct_screen")
            text_color "#b8924a"
            text_size 18

    # 重建完成提示
    if persistent.retro_reconstructed:
        text "✨ 真相已重建。你看到的，不再是假象。":
            xalign 0.5
            yalign 0.86
            size 18
            color "#cdbfa0"
            bold True

    # 底部按钮
    hbox:
        xalign 0.5
        yalign 0.94
        spacing 30

        textbutton "关闭":
            action Return()
            text_color "#888"
            text_size 16


# ============================================================================
# Screen：证伪检验对话框
# ============================================================================
screen falsify_dialog(flag_id):
    modal True
    zorder 110

    add Solid("#000000ee", xysize=(1280, 720))

    if flag_id in RETRO_FALSIFIABLE:
        $ flag_data = RETRO_FALSIFIABLE[flag_id]

        frame:
            xalign 0.5
            yalign 0.5
            xsize 850
            ysize 580
            background "#1a1a1a"
            padding (30, 30, 30, 30)

            # 2026-10-07 四不：⛔ 原写 "🔍 证伪检验 · [flag_id]" 会**直接显示开发 flag ID**
            #   （如 R02）——改为该前提的玩家可见标题；无标题则只留通用称。
            has vbox
            $ _fd_t = str(flag_data.get("title", "") or "").strip()
            if _fd_t:
                text ("证伪检验 · " + _fd_t):
                    xalign 0.5
                    size 24
                    color "#cdbfa0"
                    bold True
            else:
                text "证伪检验":
                    xalign 0.5
                    size 24
                    color "#cdbfa0"
                    bold True

            null height 15

            # 当初的前提
            frame:
                xfill True
                background "#2a2520"
                padding (15, 15, 15, 15)

                has vbox
                text "📜 当初你的推论是：":
                    size 16
                    color "#8b7355"
                    bold True

                null height 8

                text flag_data["original_premise"]:
                    size 18
                    color "#f3e2bc"
                    line_leading 1.6

            null height 15

            # 新发现的证据
            frame:
                xfill True
                background "#3a3530"
                padding (15, 15, 15, 15)

                has vbox
                text "🆕 但现在你发现了：":
                    size 16
                    color "#b8924a"
                    bold True

                null height 8

                text flag_data["new_evidence"]:
                    size 18
                    color "#f3e2bc"
                    line_leading 1.6

            null height 15

            # 结论
            frame:
                xfill True
                background "#2a2520"
                padding (15, 15, 15, 15)

                has vbox
                text "💡 所以——":
                    size 16
                    color "#8b7355"
                    bold True

                null height 8

                text flag_data["conclusion"]:
                    size 18
                    color "#cdbfa0"
                    line_leading 1.6

            null height 15

            # 🔴 Bug#57 同类：原 `text "（…[flag_data[reveal_layer]]…）"` 裸 key 嵌套插值
            #   （Ren'Py 把 reveal_layer 当变量 → NameError）→ 改 $ 预取 + 简单插值
            $ _rr_layer2 = flag_data.get("reveal_layer", "")
            text "（这条推论的破绽，后来被完全揭示）":
                xalign 0.5
                size 13
                color "#666"

            null height 15

            # 按钮
            hbox:
                xalign 0.5
                spacing 30

                textbutton "✅ 对！这条推论是错的":
                    action Function(confirm_falsify, flag_id)
                    text_color "#cdbfa0"
                    text_size 18

                textbutton "🤔 再想想":
                    action Return()
                    text_color "#888"
                    text_size 16


# ============================================================================
# Screen：重建真相界面
# ============================================================================
screen retro_reconstruct_screen():
    modal True
    zorder 120

    add Solid("#000000f0", xysize=(1280, 720))

    frame:
        xalign 0.5
        yalign 0.5
        xsize 900
        ysize 600
        background "#1a1a1a"
        padding (40, 40, 40, 40)

        has vbox
        text "✨ 真相重建":
            xalign 0.5
            size 32
            color "#cdbfa0"
            bold True

        add "#b8924a" xalign 0.5 yalign 0.12 xsize 300 ysize 1

        null height 30

        text "你推翻了所有伪推论。":
            xalign 0.5
            size 20
            color "#f3e2bc"

        null height 15

        text "现在，真正的真相浮出来了——":
            xalign 0.5
            size 20
            color "#f3e2bc"

        null height 30

        frame:
            xalign 0.5
            xsize 750
            background "#2a2520"
            padding (25, 25, 25, 25)

            vbox:
                spacing 15

                text "🕯️ 这座馆里，没有一个人是你以为的样子。":
                    size 18
                    color "#cdbfa0"

                null height 10

                text "斩首不是为了藏尸，是为了换脸。":
                    size 18
                    color "#f3e2bc"

                text "密室不是奇迹，是有人亲手布置的舞台。":
                    size 18
                    color "#f3e2bc"

                text "证词不是记忆，是经过筛选的剧本。":
                    size 18
                    color "#f3e2bc"

                null height 10

                text "而你——你不是旁观者。你从一开始，就在局里。":
                    size 20
                    color "#b8924a"
                    bold True

        null height 30

        text "继续走下去吧。更深处的真相，在等你。":
            xalign 0.5
            size 16
            color "#888"

        null height 25

        button:
            xalign 0.5
            action Function(confirm_reconstruct)
            background "#8b7355"
            hover_background "#a08565"
            padding (12, 12, 12, 12)

            text "明白了。继续前进。":
                size 18
                color "#fff"


# ============================================================================
# 函数
# ============================================================================
init python:
    def open_falsify_dialog(flag_id):
        if not is_flag_falsified(flag_id):
            renpy.show_screen("falsify_dialog", flag_id)

    def confirm_falsify(flag_id):
        falsify_flag(flag_id)
        renpy.hide_screen("falsify_dialog")
        renpy.notify("❌ 推论被推翻了！整个推理链条动摇了……")

        if all_falsified():
            renpy.notify("✨ 所有伪推论都被推翻了——真正的真相在等你重建！")

    def confirm_reconstruct():
        mark_reconstructed()
        renpy.hide_screen("retro_reconstruct_screen")
        renpy.notify("✨ 真相已重建。你看到的，不再是假象。")


# ============================================================================
# 回调：开场触发
# ============================================================================
label retro_intro_cutscene:
    # 准入门：没看完一周目假结局（ending_seen_e1）就不进 RETRO
    if not can_enter_retro():
        return
    scene black with dissolve
    pause 1.0
    "——你以为，案子真的结束了吗？"
    pause 2.0
    "你之前，亲手推导出了一个「圆满的答案」。"
    pause 1.5
    "但现在——那些推论的前提，真的成立吗？"
    pause 2.0
    "去推翻那些你以为的真相吧。"
    pause 2.0
    # ⛔ J-11（2026-10-25）：原为 `label retro_falsify_loop` + 未全清就
    #   "（还有前提站得住）" + jump 回跳 —— 那是**强制循环**，玩家想走也走不了（撞 D.7 防卡死），
    #   且那句台词点明了"还没推翻完"（C3／C13）。
    #   改：只开一次屏，玩家随时可离开；未全清 ⇒ **静默不抬层**（不报错、不解释）。
    call retro_review_cases(False)
    if all_retro_cleared():
        # 全部复核过后的收束：不给答案，只让玩家感到「上周那个圆满答案从根上歪了」
        "（那些前提，全塌了。）"
        pause 1.8
        "（你信过的那个圆满答案——原来从第一块砖起，就是歪着砌上去的。）"
        pause 2.5
        "（还是那座馆，还是那场雾。可你再走进去的那双眼睛，已经不是上一回的那双了。）"
        pause 2.5
    # 方案A（2026-10-06）：四条前提全推翻＝看穿第一层"演出说"，二周目以 L2（麦卡托状况层）
    #   为基线重入，只抬到 2.0，不抬到 5。RF1/RF4 虽触及 L3/L4 前提，但"碰过反证"≠"已重建
    #   结论"——真相要重走一遍，由 L3/L4/L5 结案文书逐级 reach 归位。这样二周目辉光管是
    #   2→3→4→5 的逐级重建，而非开场即 5、第一天爆表到 L6。
    # 🔴 J-11 补修（2026-10-25 走查抓出）：原 `reach_truth_layer(2.0)` **写在 if 之外**——
    #   玩家未全清就离开时照样被抬到 2.0，与「去分母、保门控」的裁定相反（等于"不论做没做完
    #   都放行"）。现移进 if 内：未全清 ⇒ 静默不抬层（基线停在 1，后续靠重走逐级 reach）。
    #   依据：`_j11_walk` 走查 [FAIL] B（before=1.00 after=2.00 lifted=True）。
    if all_retro_cleared():
        $ reach_truth_layer(2.0)
    return


# ============================================================================
# 可从搜查中枢或尾声重访；不重播开场独白，也不强制玩家做完。
label retro_review_cases(lift_after=True):
    $ renpy.dynamic(_retro_review_done=False)
    while not _retro_review_done:
        call screen retro_falsify_screen()
        if _return == "proceed":
            $ _retro_review_done = True
        else:
            call retro_do_falsify(_return)
    if lift_after and all_retro_cleared():
        $ reach_truth_layer(2.0)
    return


# 回调：剧情中自动提示（拿到新线索后调用）
label retro_clue_hint:
    # 二周目拿到新线索时提示：还有旧前提没推翻。
    # ⛔ 2026-10-02 对接新系统：原读旧 flag persistent.retro_mode_unlocked（新系统从不 set，空转）。
    #    现读活流程周目 persistent.week_ever_reached + 新证伪进度 persistent.retro_cleared。
    # ⛔ 2026-10-06 修门控剧透：week_ever_reached 新档/一周目初始值就是 1（见 variables.rpy、
    #    d1_arrival 注释「初始值 1 正是一周目」），原条件 >=1 在一周目第三天即为真，而此时玩家
    #    尚未看过一周目假结局、根本没有「之前那个结论」，会凭空弹出 meta 提示、提前泄了
    #    「二周目推翻」的底。改为 >=2（二周目重走才触发；进二周目必已看完假结局）。
    if getattr(persistent, "week_ever_reached", 1) >= 2 and not all_retro_cleared():
        "（之前那个结论，好像哪里不对。）"
        pause 2.0
        "（也许，该回去重新检查一下当初那些前提了。）"
        pause 2.5
    return


# ============================================================================
# 回调：关键节点进度检查
# ============================================================================
label retro_progress_check:
    # 二周目推翻到一定条数时给一句进度感。对接新系统 persistent.retro_cleared。
    # ⛔ 2026-10-06 门控统一为 week>=2（二周目）：与 retro_clue_hint 同口径。原 >=1 在
    #    一周目即为真，仅靠 retro_cleared>=3 兜底；RETRO 按钮加周目闸后一周目虽无法证伪，
    #    仍把周目判据写对，避免日后新增证伪入口时一周目误弹二周目进度台词。
    if getattr(persistent, "week_ever_reached", 0) >= 2 and not getattr(persistent, "retro_progress_shown", False):
        if len(persistent.retro_cleared or []) >= 3:
            "（你已经推翻了好几条前提了——这座馆的真相，比你以为的更深。）"
            pause 2.0
            $ persistent.retro_progress_shown = True
    return


# ============================================================================
# 二周目证伪案界面（data/retro_cases.rpy · RF1–RF4 动态渲染）
# 未证伪可点；已证伪显示"已推翻"；全过才许进二周目 L5。
# ============================================================================
screen retro_falsify_screen():
    modal True
    zorder 200
    add Solid("#0a0a0a") xysize (config.screen_width, config.screen_height)

    text "↩ 推翻你的答案":
        xalign 0.5
        yalign 0.05
        size 28
        color "#cdbfa0"
        bold True

    text "一周目你接受了这些结论——现在，指出哪条前提被污染了。":
        xalign 0.5
        yalign 0.11
        size 15
        color "#888"

    # ⛔ J-11（2026-10-25）：原句「推翻得越多，那个圆满答案就越站不住脚」含进度语（C3）。
    #   改为不含数量的氛围句。
    text "有些结论，你现在回头再看，会不太一样":
        xalign 0.5
        yalign 0.16
        size 14
        color "#8b7355"

    vbox:
        xalign 0.5
        yalign 0.24
        spacing 14
        xsize 900

        # ⛔ J-11（2026-10-25）三处修正：
        #   ① 未就绪的条目**整条不渲染**（原显示 "?" 占位＝C3「未达成不占位」违宪）
        #   ② 去掉 "✓" 打勾（逐项计数）；已推翻者只留删除线＝现象化痕迹
        #   ③ 删「（会被推翻）」——原句是系统预告结果，直接剧透（C1）
        $ _cases = retro_ready_cases()
        if not _cases:
            # 一条都还没到时机：只给氛围句，⛔ 不显示"0 条""还差几条"
            text "（今晚还没什么值得回头看的。）":
                xalign 0.5
                yalign 0.40
                size 15
                color "#8b7355"
        for case in _cases:
            $ _id = case["id"]
            $ _done = _id in (persistent.retro_cleared or [])
            $ _prem = "、".join(retro_case_text(p) for p in case["premise_flags"])
            $ _ne = retro_case_text(case["new_evidence"])
            hbox:
                xsize 880
                spacing 16
                if _done:
                    text "「[_prem]」已被「[_ne]」推翻 ——归因坍缩":
                        size 15 color "#8b5a5a" xsize 760
                        strikethrough True
                else:
                    textbutton "回头看看：「[_prem]」" action Return(_id):
                        xsize 620
                        text_size 15
                        text_color "#cdbfa0"

    # ⛔ J-11：「继续前进（全部推翻后可走）」＝告知总数＋门的存在（C3＋C13）。
    #   改为无条件可点的「离开这里」；未全清时由 cutscene 静默不抬层（不报错、不解释）。
    textbutton "离开这里" action Return("proceed"):
        xalign 0.5
        yalign 0.92
        text_size 16
        text_color "#cdbfa0"


# ============================================================================
# 证伪检验流程：摆出前提+反证，玩家三选一；错走 wrong_branch 静默返回
# ============================================================================
label retro_do_falsify(rf_id):
    $ case = get_retro_case(rf_id)
    if case is None or not retro_case_ready(case):
        return
    if rf_id in (persistent.retro_cleared or []):
        return  # 已推翻，不重复

    centered "—— 证伪检验 ——"
    pause 1.0
    "[case['falsify_question']]"
    pause 2.0
    $ _prem_text = "、".join(retro_case_text(p) for p in case["premise_flags"])
    "（当初你依赖的是：[_prem_text]）"
    pause 1.5

    menu:
        "哪一条，掀翻了这条推论？"
        "[retro_case_text(case['options'][0])]":
            $ _pick = case["options"][0]
        "[retro_case_text(case['options'][1])]":
            $ _pick = case["options"][1]
        "[retro_case_text(case['options'][2])]":
            $ _pick = case["options"][2]

    $ _res = judge_falsification(rf_id, _pick)
    if _res == "correct":
        "（……是「[retro_case_text(_pick)]」。原来如此——那条推论的根子，早就烂了。）"
        pause 2.0
        $ mark_retro_cleared(rf_id)
        "（归因，向更深一层坍缩。）"
        pause 1.5
    else:
        jump expression case["wrong_branch"]
    return


# —— 4 条错误分支：走错不解释，走一小段剧情后回到证伪屏 ——
label d2_retro_wrong_rf1:
    "（你盯着覆灰看了半天……可这只说明灰在那里，说明不了它为什么在那里。）"
    pause 2.0
    "（方向不对。再想想——灰是怎么上去的？）"
    pause 2.0
    return

label d2_retro_wrong_rf2:
    "（你说这是藏尸……可每颗头都被摆在显眼的地方。藏，不会这么摆。）"
    pause 2.0
    "（你选错了那条现象。再看现场记录——切面本身。）"
    pause 2.0
    return

label d2_retro_wrong_rf3:
    "（委托信署名是伊都……可这封信恰恰是问题，不是答案。）"
    pause 2.0
    "（想想两封信是怎么同时到的——谁事先知道伊都会写这封信？）"
    pause 2.0
    return

label d2_retro_wrong_rf4:
    "（额发、哭声……你把这些当成了一个可怜母亲。）"
    pause 2.0
    "（可垂额发，从来不是为了悲伤——是为了不让人看见脸。）"
    pause 2.0
    return
