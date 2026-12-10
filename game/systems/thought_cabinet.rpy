# ============================================================================
# systems/thought_cabinet.rpy —— 思维内阁
# ----------------------------------------------------------------------------
# 灵感：极乐迪斯科 Disco Elysium
# 让推理从"收集答案"变成"**换个时候重读**"
#
# ⭐ 2026-10-10 **复活成功**（历经「复活 → 复审推翻 → 换数据源再复活」三次结论）
# ----------------------------------------------------------------------------
# 【为什么前两次失败】——两次都是**数据源问题**，⛔ 不是机制问题：
#   ① 初版：封版理由说 effect 全是 generic 空话 ⇒ 判"内容不对、机制可用" ⇒ 改接
#      `CLUE_ANNOTATIONS`。**复审推翻**——该数据**已被三处渲染**
#      （`notebook.rpy:858-875` 手帐详情／`archive_library.rpy:312-320` 档案库／
#        `notebook_3d.rpy:472-488` 手帐 3D 聚合追记页）
#      ⇒ 本屏再读 ＝ **第 4 处重复**，违总方针⑦。
#   ② 转而普查「本作还有没有**尚未被渲染**的数据源」——用工具
#      `tools/find_unrendered_sources.py`（281 个 .rpy 真递归）⇒ 找到本屏现用数据。
#
# ⭐ **现行数据源 ＝ `data/foreshadowing_points.rpy` 的 `FORESHADOWING_POINTS`**
#   该表此前**全库零引用**（已证伪）⇒ 本屏是它**第一次上屏**，⛔ 不是重复。
#   且它**天然就是思维内阁的原语义**——该文件 `:3` 原文：
#     「**一周目**所有『违和感』的内心独白，都是**二周目**的伏笔。」
#   ⇒ `surface_text` ＝ 一周目的违和感（当时就注意到了什么）；
#      `hidden_truth` ＝ 二周目回看才懂的（换个时候重读，读出了别的什么）。
#   ＝ **「换个时候重读」这句话的天然承载**，远胜自造文案。
#
# 🔑 分层门控 ＝ 数据**自带的** `reveal_week`（＝2），⛔ 不是本屏自定：
#     周目 <  2 ⇒ 只给 `now`（当时那句违和感）
#     周目 >= 2 ⇒ 补上 `later`（如今回头看才懂）
#   ⚠️ 这不是剧透：`reveal_week` 是**数据自己声明的门**；且二周目玩家本就已知真相——
#      `script/epilogue.rpy:1185`「（不。香月不是接手者——**他就是主谋**。）」
#      的门控即 `week_count >= 2`。（🔴 2026-10-10 主人裁定：原写 3 属过度保守，
#      已把 6 条 reveal_week 统一改为 2，与 `hidden_contradictions.rpy:74` /
#      `investigation_sites.rpy:264` 的 `week_lock: 2` 惯例一致。）
#
# ⛔ 三条宪法边界（实现时逐条对照）：
#   · C3 零分母 —— 屏内 ⛔ 无 x/N、无「共 N 条」、无「还剩」；无内容时只写
#     「……此刻，什么都想不起来。」（承认，⛔ 不暗示缺口）
#   · C17 系统不得代劳推理 —— 本屏**只把"你注意到的"摆回来**，
#     ⛔ 不给"这意味着什么"（屏内明写「现在还不必回答」）
#   · 四不 —— ⛔ 不显示字段名/ID；⛔ 不取 `chapter` 字段（含日次，属进度暗示）
#
# 🔧 承载：留痕复用既有 `store.attempt_log` ＋ 现成屏
#   `systems/notebook.rpy:1270 screen thought_log_screen()`（⛔ 不另造存储）
# ============================================================================
init offset = -3


# ============================================================================
# 数据：R钥匙的内化效果
# ============================================================================
# ⭐ 2026-10-10 改造：**不再写死 generic effect**，改为从
#   data/clues.rpy 的 **CLUE_ANNOTATIONS** 实读本作真实批注（手帐同一份数据源）。
#   语义：同一把推理钥匙，随你抵达的层数不同，会读出不同的「追问」。
#   ⛔ 这些批注本身只写追问、不给答案 —— 本屏不替玩家完成推理（圣经 C.3b）。
#   ⛔ 唯一真值＝CLUE_ANNOTATIONS 的层阈值（见 `_tc_reads()`）；本表只提供显示用中文名。
#   ⏳ 已知缺口：R01／R02／R03／R10 在 CLUE_ANNOTATIONS 内**尚无批注** ⇒ 会落到
#      "还读不出别的什么"。是否补写这 4 条属新增剧情文本，⛔ 本次未擅自添加，待主人拍板。
# ⛔ 已删除：`THOUGHT_SLOTS`（旧语义的 12 把钥匙表）。
#   删因＝新屏改用 `FORESHADOWING_POINTS`，本表全库零引用（已证伪）。
#   原文见 `.bak_c2` 备份。


# ============================================================================
# 状态：思维内阁
# ============================================================================
# ⛔ 已删除：`persistent.thought_cabinet`（旧「思考槽」存储结构）。新交互不落此结构。

# ============================================================================
# 读取：本作真实批注（复用 data/clues.rpy 的 CLUE_ANNOTATIONS）
# ============================================================================
init python:
    # ⛔ 已删除：`_tc_reads()` / `_tc_has_reads()`（读 CLUE_ANNOTATIONS 的旧实现）。
    #   删因＝① 新屏不再用；② 该数据源已被三处渲染，再用即第 4 处重复。
    #   原文见 `.bak_c2`。

    # ------------------------------------------------------------------
    # 【新交互 · 2026-10-10】「此刻最想知道什么」
    #   ⚠️ 2026-11-07：入口名已收窄为「伏笔日志」（底栏／工具箱／本屏标题三处同名），
    #      下面这行旧命名只作历史留痕，⛔ 不要再拿去做玩家可见文案。
    #   数据源＝data/foreshadowing_points.rpy 的 FORESHADOWING_POINTS
    #   （⭐ 全库零引用 ⇒ 本屏是它第一次上屏，⛔ 不是重复）
    # ------------------------------------------------------------------
    def tc_recall_items():
        """玩家此刻能回想起来的「违和感」，以及回头看懂的那一层。

        返回 [{"now": 当时的违和感, "later": 回看才懂的或 ""}, ...]

        🔑 分层＝数据自带的 `reveal_week`（2026-10-10 主人裁定由 3 改 2，
           数据源 `data/foreshadowing_points.rpy`）：
           周目 <  2 ⇒ 只给 `now`（当时那句违和感——一周目就该注意到的东西）
           周目 >= 2 ⇒ 补上 `later`（如今回头看才懂）＝ 思维内阁「重读」的本义

        ⛔ 硬纪律：
          ① 只取 `surface_text` / `hidden_truth` 两字段，⛔ 不取 `chapter`（含日次，
             属"什么时候发生"的提示，本屏不需要，避免暗示进度）。
          ② ⛔ 返回值**不含任何计数**（宪法 C3）。
          ③ ⛔ 未到 reveal_week 的条目**整条不出现**（不提示"还有几条没到"）。
        """
        out = []
        try:
            wk = int(getattr(store, "week_count", 1) or 1)
            for row in (getattr(store, "FORESHADOWING_POINTS", None) or []):
                now = (row.get("surface_text") or "").strip()
                if not now:
                    continue
                later = ""
                if wk >= int(row.get("reveal_week", 99) or 99):
                    later = (row.get("hidden_truth") or "").strip()
                out.append({"now": now, "later": later})
        except Exception:
            pass
        return out

    def tc_recall_has_items():
        """此刻是否至少能回想起一条。"""
        return len(tc_recall_items()) > 0

    def tc_recall_keep():
        """把此刻想起来的写进「我的推理」（复用既有 attempt_log 承载层）。

        ⛔ 不另造存储：`store.attempt_log` 已有现成屏
           `systems/notebook.rpy:1270 screen thought_log_screen()` 承载，且该屏
           `:1302` 按 `clue_meta[cid].title` 取标题 ⇒ 本处沿用其三元组形态。
        ⛔ 只留痕、不参与任何判定（与 attempt_combination 同纪律）。
        ⛔ 幂等：同一条已留过不重复写。
        """
        try:
            _log = store.attempt_log
            _had = {(r.get("c1"), r.get("c2")) for r in _log}
            _n = 0
            for _it in tc_recall_items():
                _key = ("__tc__", _it["now"][:24])
                if _key in _had:
                    continue
                _log.append({"c1": "__tc__", "c2": _it["now"][:24],
                             "tc_text": _it["now"]})
                _n += 1
            if _n:
                renpy.notify("（记下了。没人会评价它。）")
        except Exception:
            pass

# ⛔ 已删除（2026-10-10）：`put_thought_in_slot()` / `tick_thoughts()` /
#   `is_thought_internalized()`（旧「放入思考槽／按场景推进内化」三函数）。
#   删因＝新屏语义已变（不再有「槽」与「推进」），且三者全库零外部引用（已证伪）。
#   原文见同目录 `.bak_c2` 备份。
#   ⚠️ 原此处留了个只含注释的 `init python:` 块 ⇒ Ren'Py 报
#      「python block expects a non-empty block」⇒ 已改为纯注释。


# ============================================================================
# Screen：思维内阁界面
# ============================================================================
screen thought_cabinet_screen():
    modal True
    zorder 100

    # 🔴 2026-11-07 补 ESC 出口：modal 屏会截断 ESC（手帐/系统菜单都收不到），
    #   不给自己的键盘出口就只剩右键唤系统菜单一条路。语义与「关闭」按钮完全一致。
    key "K_ESCAPE" action Hide("thought_cabinet_screen")

    # 2026-11-07 修：与 foreshadowing_log 同款问题——按 1280×720 写死，
    # 真机 1920×1080 下只铺左上四分之一 ⇒ 去掉尺寸，铺满整屏。
    add Solid("#1a1a1a")

    # 2026-11-07 构图二轮（真机帧驱动）：原「框 yalign 0.40 固定 700 高」，周目 1 六条
    #   全单行时条目只占 272（实测），框内下方空约 260；周目 2 六条全双行占 446。
    #   ⇒ 框高改按条目现算，顶边锁 152（不压副标题 122），关闭跟着框底走。
    #   条目高实测（1920×1080 帧量，两轮校准）：
    #     第一轮估 37/66 ⇒ 周目 1 切掉第 6 条、周目 2 切掉第 6 条的「回看」行
    #     ⇒ 校正为 单行 42、双行 72（含 padding 9×2 与行高）、条间 gap 10。
    #   上限 560 = 原来的条目区高度，兜住将来条目增长（超过就滚动，不撑破屏）。
    $ _tc_items = tc_recall_items()
    $ _tc_n_lit = len([_x for _x in _tc_items if _x["later"]])
    $ _tc_n_now = len(_tc_items) - _tc_n_lit
    $ _tc_vp_raw = 42 * _tc_n_now + 72 * _tc_n_lit + 10 * max(0, len(_tc_items) - 1)
    $ _tc_vp_h = (min(560, _tc_vp_raw) if _tc_items else 24)
    $ _tc_frame_h = ((_tc_vp_h + 140) if _tc_items else 132)

    # 2026-11-07 与底栏按钮「伏笔」统一命名（原「思维内阁」是机制感名词，
    # 三处入口各叫一名会让玩家以为是两个功能）。
    text "伏笔日志":
        xalign 0.5
        yalign 0.055
        size 26
        color "#cdbfa0"
        bold True

    add "#b8924a" xalign 0.5 yalign 0.09 xsize 250 ysize 1

    # ⛔ 四不：无「共 N 条」「还剩几条」；⛔ 无内部字段名
    text "同一条线索，换个时候重读，会读出别的什么":
        xalign 0.5
        yalign 0.10
        size 14
        color "#888"

    frame:
        xalign 0.5
        # 2026-11-07 二轮：顶边锁 152（副标题底 122，间距 30），高度按条目现算。
        # 一轮是 yalign 0.40 + 固定 700 ⇒ 框底 852、关闭 972 空 120，但周目 1 框内空 260。
        ypos 152
        yanchor 0
        xsize 900
        ysize _tc_frame_h
        background "#2a2520"
        padding (28, 24, 28, 24)

        vbox:
            spacing 12
            xalign 0

            if _tc_items:
                viewport:
                    xsize 844
                    # 2026-11-07 二轮：条目区高改为按条目现算（见本屏顶部 $ 块），
                    # 周目 1 = 272、周目 2 = 446，两态都不留框内空白、也都不滚动。
                    ysize _tc_vp_h
                    # 2026-11-07 二轮：去掉 scrollbars "vertical" —— 条目区高已按内容算，
                    #   两态都不溢出，但滚动条仍会画一条满轨金线贴在列表右边，
                    #   看着像"下面还有东西没显示"。保留 mousewheel，将来条目增多仍可滚。
                    mousewheel True
                    vbox:
                        spacing 10
                        for _it in _tc_items:
                            frame:
                                xfill True
                                background "#3a3530"
                                padding (16, 9, 16, 9)
                                vbox:
                                    spacing 6
                                    # 「当时就注意到了」——现象层，无解释
                                    text "[_it['now']]":
                                        size 17
                                        color "#f3e2bc"
                                    # 「回看才懂」——仅当抵达该条自己声明的周目
                                    #   ⛔ 不是剧透：reveal_week 是数据自带的门
                                    if _it["later"]:
                                        text "[_it['later']]":
                                            size 15
                                            color "#b8924a"
            else:
                # ⛔ 零分母：承认想不起来，⛔ 不写"尚未解锁/还差 N 天"
                text "……此刻，什么都想不起来。":
                    size 16
                    color "#888"
                    xalign 0.5

            null height 4
            # ⛔ C17 不代劳推理：本屏只把"你注意到的"摆回来，⛔ 不给结论
            text "（这些你当时就注意到了。它们意味着什么，现在还不必回答。）":
                size 12
                color "#6b5d48"
                xalign 0.5

            if _tc_items:
                button:
                    action Function(tc_recall_keep)
                    xalign 0.5
                    background "#cdbfa0"
                    hover_background "#e0cba8"
                    padding (14, 6, 14, 6)
                    text "把此刻的这几句留下":
                        size 14
                        color "#2a2a2a"
                        bold True

    # 关闭按钮
    # 2026-11-07 二轮：原来 yalign 0.90（972）是死值，框高变了就脱节 ⇒ 跟着框底 + 40 走。
    # 🔴 2026-11-07 修（关闭失效）：本屏由快捷栏 `Show("thought_cabinet_screen")`
    #   （screens.rpy 非 transient 入口）打开，`Return()` **没有调用方接收** ——
    #   SDK `00action_control.rpy:56-62` 实证：无参 Return 在非主菜单只 `return True`，
    #   仅结束当前 interaction、**不隐藏屏**；`modal True` 又吞掉 ESC ⇒ 点了关不掉、
    #   退不出去（旧屏 foreshadowing_log.rpy 曾真机踩过同一条，注释留证）。
    #   ⇒ overlay 语义一律 `Hide`（与工具箱 ShowTransient 入口也兼容：transient 自动清除，
    #     Hide 只是提前摘屏，结果一致）。
    textbutton "关闭":
        action Hide("thought_cabinet_screen")
        xalign 0.5
        ypos (152 + _tc_frame_h + 40)
        yanchor 0
        text_color "#888"
        text_size 14
