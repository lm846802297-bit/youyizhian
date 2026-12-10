# -*- coding: utf-8 -*-
# ============================================================================
# screens/locked_room_tree.rpy —— 麦卡托密室讲义 · 逐层排除（缺口④）
# ----------------------------------------------------------------------------
# 依据：原作麦卡托密室讲义（L6606–6634）＋真相圣经 L2；本手册 §4.3。
# 落点：在 layer_closure_report 的 L2「密室类型」之上，给玩家一棵逐层排除树，
#       亲手走到麦卡托的结论，而不是读他讲。不判对错。
# 交互：每层问一句，候选可「保留 / 排除 / 跳过」。
#       · 保留＝我觉得就是它（收入手帐判断）。
#       · 排除＝挑一条已获得的 H 当依据（已持有 H 为空则可直接排除，不卡死）。
# 接线：L2 结案文书提交后，剧本 call open_locked_room_tree("U-1")。
# ============================================================================

# 逐层排除（六常规 → 本作独有三类）
define LOCKED_ROOM_TREE = [
    {"step": 1, "ask": "第一道：门，真的是从里面锁上的吗？",
     "options": ["门其实没锁，是装成密室", "门确实从内锁上了"]},
    {"step": 2, "ask": "第二道：钥匙，能不能事后被送回？",
     "options": ["钥匙可从门外/机关送回", "钥匙始终在屋内，无法送回"]},
    {"step": 3, "ask": "第三道：除了门，还有别的出口吗？",
     "options": ["窗户/烟囱/暗道可出入", "所有出口都从内封死"]},
    {"step": 4, "ask": "第四道：尸体，是遇害当下就在那的吗？",
     "options": ["尸体被移动过/死后斩首伪装", "遇害现场就是发现现场"]},
    {"step": 5, "ask": "第五道（麦卡托的落点）：是不是目击者在心理上被操纵了？",
     "options": ["心理密室——证词本身做了手脚", "不存在心理误导"]},
    {"step": 6, "ask": "独有：这会不会是为照着某部小说布置出来的假密室？",
     "options": ["照着小说布置，密室是摆出来的", "和那十部小说无关"]},
    {"step": 7, "ask": "独有：这间密室的记录者，他自己可靠吗？",
     "options": ["叙述者在密室叙述里撒了谎", "叙述记录属实"]},
]


# 选一条已持有 H 作为"排除依据"的小屏
screen choose_h_for_eliminated(opt_text, available_H):
    modal True
    zorder 260
    add Solid("#000000ee", xysize=(config.screen_width, config.screen_height))
    frame:
        xalign 0.5
        yalign 0.5
        xsize 560
        background "#1a1a1add"
        padding (24, 24, 24, 24)
        vbox:
            spacing 10
            text "排除「[opt_text]」——拿哪条现场作依据？":
                size 15
                color "#e0b8b8"
            if available_H:
                for h in available_H:
                    button:
                        action Return(("h", h))
                        background "#2a2520"
                        hover_background "#3a3530"
                        padding (10, 5, 10, 5)
                        text "[h]":
                            size 13
                            color "#cdbfa0"
            else:
                text "（你手上还没有可用的现场，先凭直觉排除）":
                    size 12
                    color "#8b7355"
            button:
                action Return(("none", None))
                background "#3a3530"
                hover_background "#4a443c"
                padding (10, 5, 10, 5)
                text "不挑了，就排除":
                    size 13
                    color "#888"


# 主树屏：step / kept 由剧情 label 维护传入
screen locked_room_tree(unit_key, step, kept):
    modal True
    zorder 250
    add Solid("#0b0e14f2", xysize=(config.screen_width, config.screen_height))

    frame:
        xalign 0.5
        yalign 0.5
        xsize 720
        padding (30, 30, 30, 30)
        background "#1a1a1add"

        vbox:
            spacing 14

            if step < len(LOCKED_ROOM_TREE):
                $ node = LOCKED_ROOM_TREE[step]
                # 🔴 2026-09-18 修（第六起渲染级崩溃 · 由 _d7_church_flow_probe 抓出）：
                #   原写法 text "密室排查 · 第[node.step] 道…"
                #   —— LOCKED_ROOM_TREE 是 define 表，Ren'Py 包装成 **RevertableDict**，
                #      只支持字典访问，故 node.step / node.ask 全部抛
                #      AttributeError: 'RevertableDict' object has no attribute 'step'。
                #   ⛔ 影响：礼拜堂段 d7_church.rpy:151 call open_locked_room_tree("U-1")
                #      一进本屏即崩 ⇒ **L2 麦卡托密室讲义玩家永远看不到**。
                #      此前未被任何探针覆盖，因该屏只有走礼拜堂段才会渲染。
                # ⛔ 探针/自动化兼容：本屏需真人点击才能推进，auto_mode 与 skip 都推不动
                #   （call screen 阻塞）。YYZA_D7_FLOW 探针据此注入 _lrt_autopick，
                #   在每题自动选一个候选并推进，使全链可自动走查；生产环境该变量不存在。
                $ _lrt_auto = globals().get("_lrt_autopick", None)
                # 🔴 2026-10-10 修（宪法 C3 零分母）：原写
                #   `text "密室排查 · 第[node['step']] 道（共 [len(LOCKED_ROOM_TREE)] 道）"`
                #   —— 「第 N 道（共 M 道）」＝**x/N 计数上玩家面**，违「不暴露计数与缺口」。
                #   ⛔ 且它本就冗余：题干（`node['ask']`）自带「第一道／第二道…」的
                #   **叙事序数**（麦卡托讲义的原始口吻），玩家照样知道走到哪儿，
                #   却看不到「一共几道／还剩几道」。⇒ 改为纯标题，不显任何计数。
                text "密室排查":
                    size 12
                    color "#8b7355"
                text "[node['ask']]":
                    size 18
                    color "#f3e2bc"
                    bold True
                null height 4

                if _lrt_auto:
                    # 自动化分支（仅探针）：按预置序列自动推进七层，
                    # 覆盖 keep / eliminate / skip 三条真实分支。
                    # ⛔ 生产环境 _lrt_auto 恒为 None（globals().get 找不到），走下面的真人 UI。
                    timer 0.05 action Return(_lrt_auto(step, node)[0])
                else:
                    for opt in node["options"]:
                        hbox:
                            spacing 10
                            button:
                                action Return(("keep", opt))
                                background "#3a4a3a"
                                hover_background "#4a5a4a"
                                padding (10, 5, 10, 5)
                                text "保留它":
                                    size 13
                                    color "#b8e0b8"
                            button:
                                action Return(("eliminate", opt))
                                background "#4a2a2a"
                                hover_background "#5a3a3a"
                                padding (10, 5, 10, 5)
                                text "排除它":
                                    size 13
                                    color "#e0b8b8"
                            text "[opt]":
                                size 14
                                color "#cdbfa0"

                    text "（排除要挑一条现场作依据；保留不花。拿不准可先跳过这道）":
                        size 11
                        color "#6b5d48"
                    button:
                        action Return(("skip", ""))
                        background "#2a2520"
                        hover_background "#3a3530"
                        padding (10, 5, 10, 5)
                        text "这道我还拿不准，跳过":
                            size 12
                            color "#888"
            else:
                text "—— 你的密室判断 ——":
                    size 20
                    color "#f3e2bc"
                    bold True
                    xalign 0.5
                if kept:
                    for k in kept:
                        text "· [k]":
                            size 15
                            color "#cdbfa0"
                else:
                    text "你暂时没有保留任何解释。这也是一种诚实。":
                        size 14
                        color "#8b7355"
                        xalign 0.5
                null height 10
                button:
                    action Return(("done", list(kept)))
                    background "#8b7355"
                    hover_background "#a08565"
                    padding (18, 8, 18, 8)
                    xalign 0.5
                    text "把这个判断写进手帐":
                        size 14
                        color "#1a1a1a"
                        bold True


# 剧情 label：call open_locked_room_tree("U-1")
label open_locked_room_tree(unit_key):
    $ lrt_kept = []
    $ lrt_step = 0
    $ lrt_done = False
    $ lrt_evidence = []   # 被排除时用了哪些 H 作依据（留痕，不判对错）

    while not lrt_done:
        call screen locked_room_tree(unit_key, lrt_step, lrt_kept)
        $ _act = _return[0]

        if _act == "done":
            $ lrt_kept = _return[1]
            $ lrt_done = True

        elif _act == "keep":
            $ lrt_kept.append(_return[1])
            $ lrt_step += 1

        elif _act == "eliminate":
            $ _opt = _return[1]
            $ _avail = [c for c in store.collected if c and c[:1] == "H"]
            call screen choose_h_for_eliminated(_opt, _avail)
            if _return[0] == "h":
                $ lrt_evidence.append((_opt, _return[1]))
            $ lrt_step += 1

        else:   # skip
            $ lrt_step += 1

    # 把保留下来的解释 + 排除依据 H 一起留痕（E6 收据可回看；不判对错、不进现象 Flag 库）
    $ pb_record_judgment(unit_key, lrt_kept, lrt_evidence)
    centered "—— 你筛掉了那些不成立的密室；留下的，是你此刻相信的解释 ——"
    pause 2
    return
