# ============================================================================
# systems/layer_closure_report.rpy —— 每层结案文书
# ----------------------------------------------------------------------------
# 灵感：弗莱明庄园命案 + 少年宋慈
# 但根据《有翼之暗》特点调整：
#   这不是"填对就通关"的考试——每一层的结论，都会在下一层被推翻。
#   玩家填的不是"真相"，而是"你此刻相信的解释"。
# ============================================================================
init offset = -3


# ============================================================================
# 数据：各层结案文书
# 注意：这里的"correct"只是"这一层的自洽解释"，不是最终真相
# ============================================================================
define CLOSURE_REPORT_DATA = {
    "L1": {
        "title": "第一份报告书 · 木更津的见解",
        "subtitle": "（第一天看完现场——木更津怎么解释这两具尸体）",
        # ⛔ 2026-10-06 反剧透：此处原第 2/3 字段让玩家第一天就把死法对应到"照着某本书布置"
        #   并选"像奎因哪本书·中国橘子之谜"——但"十部奎因国名系列＝比拟杀人"是【第九章 L3】
        #   才揭示的核心诡计（R06，需≥7 条 H）。第一天点破＝提前泄 L3 的底。
        #   L1 木更津只有最表层的"演出说"：斩首是摆给人看的，密室先存疑；不碰书名、不碰真解答。
        "fields": [
            {
                "key": "cause_of_death",
                "label": "致死原因",
                "options": ["斩首", "毒杀", "溺死", "刺杀"],
                "self_consistent": "斩首",
            },
            {
                "key": "beheading_meaning",
                "label": "头颅为何被摆在显眼处",
                "options": ["演给在场众人看的", "毁尸灭迹、让人认不出", "凶手一时失控", "某种宗教仪式"],
                "self_consistent": "演给在场众人看的",
            },
            {
                "key": "locked_room_guess",
                "label": "对那间反锁房间的第一判断",
                "options": ["像搭好的舞台布景，先存疑", "凶手用了某种机械机关", "凶手从窗户出入", "门其实根本没锁"],
                "self_consistent": "像搭好的舞台布景，先存疑",
            },
        ],
        "post_text": "木更津的解释似乎很圆满。但……总觉得哪里不对。",
    },
    "L2": {
        "title": "第二份报告书 · 麦卡托的状况构筑",
        "subtitle": "（推翻木更津的演出说，提出密室讲义）",
        "fields": [
            {
                "key": "lock_room_type",
                "label": "密室类型",
                "options": ["内部门锁", "窗户逃走", "钥匙调换", "心理密室"],
                "self_consistent": "心理密室",
            },
            {
                "key": "culprit_position",
                "label": "凶手位置",
                "options": ["外来者", "馆内人", "死者自己", "叙述者"],
                "self_consistent": "馆内人",
            },
        ],
        "post_text": "麦卡托的推理更严密。但……他说的就一定是真的吗？",
    },
    "L3": {
        "title": "第三份报告书 · 雾绘的比拟",
        "subtitle": "（推翻麦卡托，指向雾绘是凶手）",
        "fields": [
            {
                "key": "true_culprit",
                "label": "真凶身份",
                "options": ["日纱婆婆", "雾绘", "麦卡托", "香月"],
                "self_consistent": "雾绘",
            },
            {
                "key": "motive",
                "label": "杀人动机",
                "options": ["复仇", "灭口", "遗产", "信仰"],
                "self_consistent": "信仰",
            },
        ],
        "post_text": "雾绘是凶手？这似乎是最合理的解释。但……为什么？",
    },
    "L4": {
        "title": "第四份报告书 · 香月的指认",
        "subtitle": "（推翻雾绘说，指向绢代/日纱）",
        "fields": [
            {
                "key": "identity_replacement",
                "label": "这宅子里，谁和谁其实是同一个人？",
                "options": ["没有这种事", "日纱其实就是椎月", "雾绘其实是加奈绘", "香月不是香月"],
                "self_consistent": "日纱其实就是椎月",
            },
            {
                "key": "core_truth",
                "label": "核心真相",
                "options": ["复仇杀人", "身份替换", "诅咒杀人", "遗产争夺"],
                "self_consistent": "身份替换",
            },
        ],
        "post_text": "香月指认了真凶。一切都解释通了。但……香月为什么知道这么多？",
    },
    "L5": {
        "title": "第五份报告书 · 识破",
        "subtitle": "（推翻香月，叙述者本身就是问题）",
        "fields": [
            {
                "key": "narrator_truth",
                "label": "叙述者真相",
                "options": ["香月是清白的", "香月是共犯", "香月就是凶手", "香月不存在"],
                "self_consistent": "香月就是凶手",
            },
        ],
        "post_text": "你识破了叙述者的诡计。但……这就是终点了吗？",
    },
    "L6": {
        "title": "第六份报告书 · 你的控诉清单",
        "subtitle": "（不是解谜——是你自己的行为档案）",
        "fields": [
            {
                "key": "your_choice",
                "label": "你选择了相信谁？",
                "options": ["木更津", "麦卡托", "香月", "你自己"],
                "self_consistent": "你自己",
            },
        ],
        "post_text": "没有正确答案。你选择相信谁，谁就是你的真相。",
    },
}


# ============================================================================
# 状态：当前正在填写的文书
# ============================================================================
default closure_current_layer = ""
default closure_answers = {}
# L5 批注读取本次游玩、随存档及回滚的文书；跨周目档案另存。
default closure_run_reports = {}


# ============================================================================
# Screen：结案文书填写界面
# ============================================================================
screen closure_report_screen(layer_key):
    $ report = CLOSURE_REPORT_DATA[layer_key]
    # 🔴 2026-10-07 dict 点访问修复（B1 同源·主线必经 L1-L4 升层 call）：report 是 dict，
    #   [report.title] 渲染即 AttributeError；改 $ 预取 + 简单插值（title/fields 必填契约，其余 .get）
    $ _cr_title = report["title"]
    $ _cr_subtitle = report.get("subtitle", "")
    $ _cr_fields = report["fields"]
    $ _cr_post = report.get("post_text", "")

    # 黑色半透明背景
    add Solid("#000000dd", xysize=(config.screen_width, config.screen_height))

    frame:
        xalign 0.5
        yalign 0.5
        xsize 700
        ysize 550
        background "#1a1a1a"
        padding (30, 30, 30, 30)

        vbox:
            spacing 15
            xalign 0.5

            # 标题
            text "[_cr_title]":
                size 22
                color "#cdbfa0"
                bold True
                xalign 0.5

            # 副标题
            text "[_cr_subtitle]":
                size 12
                color "#888"
                xalign 0.5

            # 填写说明
            text "写下你此刻相信的解释：":
                size 14
                color "#aaa"
                xalign 0.5

            # 字段列表
            vbox:
                spacing 15
                xalign 0

                for field in _cr_fields:
                    vbox:
                        spacing 5

                        # 🔴 2026-10-07 dict 点访问修复（B1 同源·第 4 处）：field 是
                        #   CLOSURE_REPORT_DATA 里的 **dict**（键 key/label/options/
                        #   self_consistent，见本文件 16 行起定义），`field.label` 点访问
                        #   会 AttributeError → 屏渲染抛异常 → d0_detective:294 的
                        #   `call open_closure_report("L1")` 当场炸 → 错误屏 → 窗口死掉
                        #   （＝主人报的「游戏开了关不了」真凶）。改 $ 预取 + 简单插值。
                        $ _cr_field_label = field["label"]
                        text "[_cr_field_label]":
                            size 16
                            color "#f3e2bc"

                        # 选项按钮（选中态高亮：已选的那个变金色底）
                        hbox:
                            spacing 10

                            for option in field["options"]:
                                $ _sel = (closure_answers.get(field["key"], "") == option)
                                $ _mark = ("● " if _sel else "")
                                button:
                                    action SetDict(closure_answers, field["key"], option)
                                    background "#2a2520"
                                    hover_background "#3a3530"
                                    padding (10, 5, 10, 5)

                                    text "[_mark][option]":
                                        size 13
                                        color "#cdbfa0"

            # 提交按钮（所有字段都选了才可点——防漏填空交，不判对错）
            $ _unfilled = [f["key"] for f in _cr_fields if f["key"] not in closure_answers]
            if _unfilled:
                # 🔴 2026-10-30 修（宪法 C3 零分母）：原文「（还有 [len(_unfilled)] 格没写…）」
                #   直接把**还差几格**报给玩家 ⇒ 典型进度分母。
                #   ⇒ 只提示"还没填完"，⛔ 不报数、⛔ 不给总数。
                text "（还没填完——先把你此刻的想法写完）":
                    size 12
                    color "#8a6a5a"
                    xalign 0.5

            hbox:
                spacing 20
                xalign 0.5

                button:
                    action Return("submit")
                    sensitive (not _unfilled)
                    background "#8b7355"
                    hover_background "#a08565"
                    padding (20, 8, 20, 8)

                    text "写下这份解释":
                        size 16
                        color "#1a1a1a"
                        bold True

                # 附保留意见：同样提交、不拦层门，但留痕进 E6 收据（玩家可不信而故事继续）
                button:
                    action Return("reserve")
                    background "#3a2f2a"
                    hover_background "#4a3a32"
                    padding (20, 8, 20, 8)

                    text "我不完全认同，先记下":
                        size 13
                        color "#c0a090"

                button:
                    action Return("cancel")
                    background "#2a2520"
                    hover_background "#3a3530"
                    padding (20, 8, 20, 8)

                    text "再想想":
                        size 14
                        color "#888"


# ============================================================================
# data/closure_consequences.rpy 的配套呈现 label（#3 结案后果）
# ----------------------------------------------------------------------------
# ★ 纯函数 closure_consequence_lines/focus 在 data/closure_consequences.rpy（init python）。
# ★ 呈现：沿用本文件 L305-308/L318-321 的 centered + pause + [简单var] 风格。
# ★ 三分支：submit / reserve 均在 post_text 后调用；cancel 不呈现。
# ★ 铁律（宪法席 §C 一票否决清单执行）：
#   ① 只写现象零评价（C4）——后果句已在数据层固定，不在运行时拼接任何评价。
#   ② 无对照（C6+C1）——只呈现命中的分叉，不给"另一种选择"文本。
#   ③ 35le——已死/缺席角色的分叉键在数据层不创建 ⇒ 命中即安全；全 miss 走兜底纯氛围。
# ============================================================================
label show_closure_consequence(layer_key):
    # 取该层已填的答案，逐字段拼键查表；命中的分叉才呈现（无指名/miss = 纯氛围兜底）
    $ _scc_layer = layer_key
    $ _scc_report = CLOSURE_REPORT_DATA.get(_scc_layer, {})
    $ _scc_fields = _scc_report.get("fields", [])
    $ _scc_hit_keys = []
    python:
        store._scc_hit_keys = []
        for _f in _scc_fields:
            _fk = _f.get("key", "")
            _fv = closure_answers.get(_fk, "")
            if not _fv:
                continue
            _ck = "%s:%s" % (_scc_layer, _fv)
            if _ck in CLOSURE_CONSEQUENCES:
                store._scc_hit_keys.append(_ck)
    # 呈现命中的后果句（通常 0–1 条；多条则按序）；全 miss 走兜底纯氛围
    python:
        store._scc_all_lines = []
        for _hk in store._scc_hit_keys:
            store._scc_all_lines.extend(CLOSURE_CONSEQUENCES[_hk].get("lines", []))
        if not store._scc_all_lines:
            store._scc_all_lines = list(CLOSURE_CONSEQUENCE_FALLBACK["lines"])
    # 逐句呈现，风格与 post_text 一致（centered + pause）
    python:
        for _scc_line in store._scc_all_lines:
            store._scc_cur_line = _scc_line
            renpy.show_screen("closure_consequence_line_screen", text=_scc_line)
            renpy.pause(1.6)
    return

# 后果单句屏（极简黑底居中，与 closure_report_screen 视觉一致；可返回、供 timer 取帧）
screen closure_consequence_line_screen(text):
    add Solid("#000000cc", xysize=(config.screen_width, config.screen_height))
    text "[text]":
        size 18
        color "#cdbfa0"
        xalign 0.5
        yalign 0.5
        text_align 0.5

# ============================================================================
# 剧情函数：打开结案文书
# ============================================================================
label open_closure_report(layer_key):
    # L5 特殊路径（2026-10-02）：L5 不发第二份标准答案——
    #   不是再填一张四选一，而是把 L1–L4 你亲手写下的旧解释一张张摊开，
    #   让你自己看见"每一份都踩在上一个已经塌掉的前提上"。不判对错、不给正确答案。
    if layer_key == "L5":
        call l5_annotation_overview()
        return

    $ report = CLOSURE_REPORT_DATA[layer_key]
    # 🔴 2026-10-07 dict 点访问修复：label 文本插值 [report.post_text] 同崩，预取兜底
    $ _lcr_post = report.get("post_text", "")
    $ closure_answers = {}

    # 方案A（2026-10-06）：结案文书改"目标层归位" reach()，替代无脑 advance(+1)。
    #   只进不退、天然幂等——同层重交/回滚重交/二周目重走都不净增，根治与 RETRO 双重计数。
    #   目标层须复刻旧 +1 的一周目曲线：L1 文书后 2.0、L3 后 3.0、L4 后 4.0；
    #   L2 主人裁定礼拜堂纯演出、不发文书（3.0 仅占位，活流程不调）。
    $ _closure_target = {"L1": 2.0, "L2": 3.0, "L3": 3.0, "L4": 4.0}.get(layer_key, float(int(layer_key[1:])))

    call screen closure_report_screen(layer_key)

    if _return == "submit":
        # 注意：这里不是"判对错"——是"你写下了你的解释"
        # ★ 把玩家填的解释存进 persistent 留痕：L5 批注总览 / E6 收据要摊出来回看
        $ persistent.closure_history = (getattr(persistent, "closure_history", None) or [])
        $ persistent.closure_history.append({"layer": layer_key, "answers": dict(closure_answers)})
        $ closure_run_reports[layer_key] = dict(closure_answers)
        # 成就：通关 L1 / L3
        if layer_key == "L1":
            $ unlock_achievement("finish_l1")
        elif layer_key == "L3":
            $ unlock_achievement("finish_l3")
        centered "—— 你写下了这份解释 ——"
        pause 2
        "[_lcr_post]"
        pause 2
        # #3 结案后果：世界回应玩家的判断（只现象零评价·判据 35le·数据层已禁已死者键）
        call show_closure_consequence(layer_key)

        # 提升真相层（方案A：目标层归位，幂等只进不退）
        $ reach_truth_layer(_closure_target)

    elif _return == "reserve":
        # 附保留意见：同样推进（不拦层门），但留痕进 E6 收据
        $ pb_note_refusal(int(layer_key[1:]))
        $ persistent.closure_history = (getattr(persistent, "closure_history", None) or [])
        $ persistent.closure_history.append({"layer": layer_key, "answers": dict(closure_answers), "reserve": True})
        $ closure_run_reports[layer_key] = dict(closure_answers)
        centered "—— 你写下了这份解释，并在旁边留了一行你的保留意见 ——"
        pause 2
        "[_lcr_post]"
        pause 2
        # #3 结案后果：reserve 分支同样呈现（玩家保留意见但世界仍回应他的指名）
        call show_closure_consequence(layer_key)
        $ reach_truth_layer(_closure_target)  # 方案A：附保留同样归位（幂等）

    # 2026-10-07 体验补：二周目重交 L1 时，辉光管已在开场证伪后归位 L2（reach 幂等不跳管），
    #   玩家可能误以为文书没生效。补一句香月第一人称反馈——不点破凶手/手法，只点出"带着怀疑重看"。
    if check_week2_unlocked() and layer_key == "L1":
        centered "（同样的大厅，同样两具尸体。）"
        pause 1.5
        "（可这一次，我知道该先盯哪一块阴影。）"
        pause 1.5

    return


# ============================================================================
# L5 批注总览（2026-10-02）
#   戒律：L5 不发第二份标准答案。不再四选一"叙述者是谁"，
#   而是把 L1–L4 你亲手写下的旧解释一张张摊开——你自己看见每一份
#   都踩在上一个已经塌掉的前提上。不判对错、不给正确答案。
# ============================================================================
label l5_annotation_overview:
    centered "第五份。"
    pause 1.0
    centered "这一回，不让你再填新的。"
    pause 1.2
    centered "我把你前几层亲手写下的，一张张摊开。"
    pause 1.5

    python:
        # 不从跨周目档案猜测文书归属。旧存档的新字段默认为空，历史照常保留。
        _lines = []
        for _L in ("L1", "L2", "L3", "L4"):
            if _L not in closure_run_reports:
                continue
            _d = CLOSURE_REPORT_DATA.get(_L, {})
            _lines.append(("TITLE", _d.get("title", _L)))
            for _k, _v in closure_run_reports[_L].items():
                _lab = next((f["label"] for f in _d.get("fields", []) if f["key"] == _k), _k)
                _lines.append(("ROW", "　%s → %s" % (_lab, _v)))
            _lines.append(("NOTE", ""))

    python:
        if not _lines:
            renpy.say(None, "（眼下没有可摊开的文书。那就从这里重新想一遍。）")
            renpy.pause(2.0)
        else:
            for _line in _lines:
                _kind = _line[0]
                _text = _line[1]
                if _kind == "TITLE":
                    renpy.say(None, _text)
                    renpy.pause(1.0)
                elif _kind == "ROW":
                    renpy.say(None, _text)
                    renpy.pause(0.6)
                else:
                    renpy.say(None, "——这份说法，是靠哪一条，才让你信了的？")
                    renpy.pause(1.2)
                    renpy.say(None, "你现在看见了。那条前提，早就塌了。")
                    renpy.pause(1.6)

    centered "所以这一层，我不让你再交一个新答案。"
    pause 1.3
    if _lines:
        centered "你只要站在这里——看着它们一层压着一层，全是踩在上一个的前提上。"
    else:
        centered "先想一想，你是从哪一条前提走到这里的。"
    pause 2.0

    $ persistent.closure_history = (getattr(persistent, "closure_history", None) or []) + [{"layer": "L5", "answers": {}, "annotation_overview": True}]
    $ reach_truth_layer(5.0)  # 方案A：L5 读者之位归位（幂等；受周目上限保护，一/二周目即 5.x「？？？」）
    return
