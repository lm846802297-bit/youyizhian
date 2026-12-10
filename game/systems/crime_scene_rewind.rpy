# ============================================================================
# systems/crime_scene_rewind.rpy —— 死亡现场回溯系统
# ----------------------------------------------------------------------------
# 灵感：幽灵轨迹 / 奥伯拉丁的回归
# 在案发现场倒带，重新观察死亡前后的细节
# ============================================================================
init offset = -3


# ============================================================================
# 数据：各案发现场的回溯片段
# ============================================================================
define REWIND_SCENES = {
    "moon_room": {
        "title": "地狱之门 · 密室",
        "description": "打开地狱之门，里面发现了什么？",
        "timeline": [
            {"time": "发现时", "text": "门厅衣帽架上挂着一颗人头——不是伊都的脸。打开地狱之门，伊都的头摆在里面，有马的无头躯体也在。"},
            {"time": "疑点", "text": "门是从里面锁的——但凶手怎么出来的？门扉上部有若干赤豆大小的贯穿小孔。"},
            {"time": "细节", "text": "尸体周围有橘核十数粒。"},
        ],
        "hidden_clue": "H04",
        "hidden_clue_text": "💡 隐藏线索：有马尸体周围有橘核十数粒——这些橘核是谁放在这里的？",
    },
    "ito_room": {
        "title": "伊都房间 · 无头尸体",
        "description": "伊都的尸体被发现时，头颅已经不在身上了。",
        "timeline": [
            {"time": "发现时", "text": "伊都的尸身没有头。颈根流出的血沾染了红色地毯。"},
            {"time": "细节", "text": "拔下甲胄的铁靴后，木更津发现伊都的双脚已从踝部被截断。"},
            {"time": "疑点", "text": "在房间里发现的是尸身。头颅并不在尸身旁。"},
        ],
        "hidden_clue": "H01",
        "hidden_clue_text": "（再核对一遍：无头的尸身、甲胄的铁靴，以及被截断的双脚。）",
    },
    "hisae_room": {
        "title": "日纱自室 · 矮桌上的唱片与头颅",
        "description": "日纱被斩首，头颅摆在 LP 唱片上，尸身随意丢弃在入口附近。",
        "timeline": [
            {"time": "发现时", "text": "日纱的头被摆在矮桌上的 LP 唱片上，A 面朝上。尸身随意丢弃在入口附近的草席上。"},
            {"time": "疑点", "text": "草席被血染成赤红——瘦小的身躯竟流出那么多血。围裙上也溅到了一点血迹。"},
            {"time": "凌晨两点", "text": "死亡时间推定为凌晨两点左右。唱片被发现时垫在头颅下；单看它的摆放，无法判断它什么时候响过。"},
        ],
        "hidden_clue": "H49",
        "hidden_clue_text": "💡 隐藏线索：日纱约在凌晨两点遇害。",
    },
    "makkato_dead": {
        "title": "麦卡托房间 · 无头死尸",
        "description": "麦卡托死在自己房间，无头死尸倒于桌边，桌上人头戴着印有商标的大礼帽。",
        "timeline": [
            {"time": "发现时", "text": "麦卡托的无头死尸倒在桌边，桌上的人头戴着他那顶印有商标的大礼帽。"},
            {"time": "疑点", "text": "肌肤还保有血色——遇害不到一小时。房门没有上锁。"},
            {"time": "齿轮声", "text": "敲门无回音时，似有轻微的齿轮龃龉之声——齿轮联动，化作了庞大的传动装置。"},
        ],
        "hidden_clue": "H13",
        "hidden_clue_text": "💡 隐藏线索：麦卡托死在自己的房间——无头死尸倒于桌边，桌上的人头戴着他那顶印有商标的大礼帽。遇害不到一小时。",
    },
}


# ============================================================================
# 状态：当前回溯场景
# ============================================================================
default current_rewind_scene = None
default current_rewind_step = 0


# ============================================================================
# 函数：启动回溯
# ============================================================================
label start_rewind_scene(scene_id):
    $ current_rewind_scene = scene_id
    $ current_rewind_step = 0
    # 2026-10-30 接上 auto_set_view_by_week（此前是孤儿门控，判据 35zm）：
    #   ⛔ 必须放在这里（label，只执行一次），**不能放进 screen** ——
    #   screen 里的 `$` 每次重绘都会跑，会把玩家刚选的档位立刻重置回去
    #   （二周目玩家将永远无法选回「表现」）。
    #   仅在本现场有双路线文案时初始化，其余现场不打扰 current_view_mode。
    if DUAL_SCENE_TO_H.get(scene_id):
        $ auto_set_view_by_week()
    # Keep the selected timeline step when a save resumes the call screen.
    $ renpy.retain_after_load()
    call screen rewind_screen()
    return


# ============================================================================
# Screen：回溯界面
# ============================================================================
screen rewind_screen():
    modal True
    zorder 100
    key "game_menu" action [Function(finish_rewind), Return()]

    add Solid("#1a1a1a")

    if current_rewind_scene and current_rewind_scene in REWIND_SCENES:
        $ scene_data = REWIND_SCENES[current_rewind_scene]
        # 🔴 2026-10-06 dict 点访问修复（B1 同源·Bug#57/#58 同款）：scene_data 是 dict，
        #   [scene_data.xxx]/scene_data.xxx 渲染即 AttributeError（lint 查不出）；改 $ 预取 + 键访问
        $ _sd_title = scene_data["title"]
        $ _sd_desc = scene_data["description"]
        $ _sd_tl = scene_data["timeline"]
        $ _sd_hc_text = scene_data["hidden_clue_text"]

        # 标题
        text "⏪ 死亡现场回溯 · [_sd_title]":
            xalign 0.5
            yalign 0.05
            size 28
            color "#cdbfa0"
            bold True

        # 装饰线
        add "#b8924a" xalign 0.5 yalign 0.09 xsize 400 ysize 1

        # 说明
        text _sd_desc:
            xalign 0.5
            yalign 0.12
            size 16
            color "#888"

        # 时间轴
        frame:
            xalign 0.5
            yalign 0.2
            xsize 900
            ysize 60
            background "#2a2520"
            padding (0, 0, 0, 0)
            has hbox

            # 时间进度条
            for i in range(len(_sd_tl)):
                $ step = _sd_tl[i]
                $ is_current = (i == current_rewind_step)

                if is_current:
                    frame:
                        xsize int(900 / len(_sd_tl))
                        ysize 60
                        background "#cdbfa0"

                        text step["time"]:
                            xalign 0.5
                            yalign 0.5
                            size 16
                            color "#2a2a2a"
                            bold True
                else:
                    frame:
                        xsize int(900 / len(_sd_tl))
                        ysize 60
                        background "#3a3530"

                        text step["time"]:
                            xalign 0.5
                            yalign 0.5
                            size 14
                            color "#888"

        # 当前步骤的描述
        frame:
            xalign 0.5
            yalign 0.35
            xsize 800
            ysize 250
            background "#2a2520"
            padding (30, 30, 30, 30)

            $ current_step_data = _sd_tl[max(0, min(current_rewind_step, len(_sd_tl) - 1))]

            text current_step_data["text"]:
                size 22
                color "#f3e2bc"
                line_leading 1.8

        # 「换个眼光」——同一现场的另一套解释（2026-10-30 接入 sci_occult_dual）
        #   ⛔ 只在本现场有双路线文案时出现（DUAL_SCENE_TO_H 未登记 ⇒ 整块不渲染）
        if DUAL_SCENE_TO_H.get(current_rewind_scene):
            $ _dual_h = DUAL_SCENE_TO_H[current_rewind_scene]
            $ _dual_txt = get_h_description(_dual_h)
            if _dual_txt:
                frame:
                    xalign 0.5
                    yalign 0.60
                    xsize 900
                    ysize 76
                    background "#241f1a"

                    vbox:
                        xalign 0.5
                        yalign 0.5
                        spacing 6

                        text "「再看一眼——[_dual_h_view_name(_dual_h)]」":
                            xalign 0.5
                            size 14
                            color "#8b7355"

                        text _dual_txt:
                            xalign 0.5
                            size 16
                            color "#e8d5b0"
                            text_align 0.5

                hbox:
                    xalign 0.5
                    yalign 0.745
                    spacing 24

                    textbutton "表现":
                        action [Function(set_view_mode, "scientific"), Function(renpy.restart_interaction)]
                        text_color ("#f3e2bc" if get_view_mode(_dual_h) == "scientific" else "#6a6258")
                        text_size 15

                    if _dual_active_week() >= 2:
                        textbutton "换一种解释":
                            action [Function(set_view_mode, "occult"), Function(renpy.restart_interaction)]
                            text_color ("#f3e2bc" if get_view_mode(_dual_h) == "occult" else "#6a6258")
                            text_size 15

                    if dual_complete_available(_dual_h):
                        textbutton "看穿":
                            action [Function(set_view_mode, "complete"), Function(renpy.restart_interaction)]
                            text_color ("#f3e2bc" if get_view_mode(_dual_h) == "complete" else "#6a6258")
                            text_size 15

        # 隐藏线索提示（走到最后一步才显示）
        if current_rewind_step == len(_sd_tl) - 1:
            frame:
                xalign 0.5
                yalign 0.72
                xsize 700
                ysize 60
                background "#3a3530"

                text _sd_hc_text:
                    xalign 0.5
                    yalign 0.5
                    size 16
                    color "#cdbfa0"

        # 底部控制按钮
        hbox:
            xalign 0.5
            yalign 0.9
            spacing 30

            textbutton "⏪ 倒回":
                action Function(rewind_step_back)
                text_color "#cdbfa0"
                text_size 16

            textbutton "⏩ 前进":
                action Function(rewind_step_forward)
                text_color "#cdbfa0"
                text_size 16

            textbutton "离开":
                # 🔴 2026-11-07 复原 Return()（P0 死锁）：本屏由 `call screen rewind_screen()` 打开。
                #   `call screen` 实现 = show_screen(_transient=True) + ui.interact()
                #   （SDK renpy/exports/statementexports.py:327-341），只有 Return/Jump/Call 才结束交互；
                #   `renpy.hide_screen` 只是把屏移出场景列表（SDK display/screen.py:1464-1485），
                #   **不会**让 ui.interact 返回 ⇒ 10-13 那次「移除 Return()」会让玩家点「离开」后
                #   屏消失但交互悬挂（黑屏卡死，只能靠 Esc/主菜单逃出）。
                action [Function(finish_rewind), Return()]
                text_color "#888"
                text_size 16
    else:
        textbutton "离开":
            action [Function(finish_rewind), Return()]
            xalign 0.5 yalign 0.9 text_color "#888" text_size 16


# 抽屉回看不调用剧情 label，也不写入线索、视角或剧情回溯步进。
define REWIND_REVIEW_STEPS = (
    ("发现时", ("H02", "H03")),
    ("门扉", ("H18",)),
    ("现场细节", ("H04",)),
)

init python:
    def rewind_review_steps():
        hidden = set(getattr(store, "hidden_clue_positions", None) or {})
        hidden.update(getattr(store, "hidden_clue_ids", ()) or ())
        hidden.difference_update(getattr(store, "clue_order", ()) or ())
        steps = []
        for section, keys in REWIND_REVIEW_STEPS:
            details = tuple(store.clue_meta.get(key, {}).get("text")
                            for key in keys if has(key) and key not in hidden)
            details = tuple(detail for detail in details if detail)
            if details:
                steps.append((section, details))
        return tuple(steps)


screen rewind_review_screen():
    modal True
    zorder 260
    default review_step = 0
    key "game_menu" action Hide("rewind_review_screen")
    add Solid("#1a1a1a", xysize=(config.screen_width, config.screen_height))

    text "现场回看 · 地狱之门":
        xalign 0.5 yalign 0.08 size 26 color "#cdbfa0" bold True

    $ steps = rewind_review_steps()
    if steps:
        $ ix = min(max(0, review_step), len(steps) - 1)
        $ caption, lines = steps[ix]
        frame:
            xalign 0.5 yalign 0.38 xsize 800 background "#2a2520" padding (30, 30, 30, 30)
            vbox:
                spacing 18
                text caption:
                    size 23 color "#cdbfa0"
                for detail in lines:
                    text detail:
                        substitute False
                        size 18 color "#f3e2bc"
        hbox:
            xalign 0.5 yalign 0.75 spacing 28
            if ix > 0:
                textbutton "倒回" action SetScreenVariable("review_step", ix - 1)
            if ix + 1 < len(steps):
                textbutton "前进" action SetScreenVariable("review_step", ix + 1)

    textbutton "离开":
        action Hide("rewind_review_screen")
        xalign 0.5 yalign 0.92 text_color "#888" text_size 16


# ============================================================================
# 函数：控制回溯步骤
# ============================================================================
init python:
    def rewind_step_back():
        global current_rewind_step
        if current_rewind_step > 0:
            current_rewind_step -= 1

    def rewind_step_forward():
        global current_rewind_step, current_rewind_scene

        if current_rewind_scene and current_rewind_scene in REWIND_SCENES:
            scene_data = REWIND_SCENES[current_rewind_scene]
            if current_rewind_step < len(scene_data["timeline"]) - 1:
                current_rewind_step += 1

    def finish_rewind():
        global current_rewind_step, current_rewind_scene

        # 走完整个时间线，奖励隐藏线索
        if current_rewind_scene and current_rewind_scene in REWIND_SCENES:
            scene_data = REWIND_SCENES[current_rewind_scene]
            if current_rewind_step == len(scene_data["timeline"]) - 1:
                _hc_id = scene_data["hidden_clue"]
                _hc_canon = resolve_flag_id(_hc_id)
                if not has(_hc_canon):  # 🔴 2026-10-13 只在首次添加时弹 notify（避免重复提示）
                    add_clue(_hc_canon)
                    # 🔴 2026-10-13 notify 显示标题而非编号：与 add_clue 内部逻辑一致
                    #   （resolve_flag_id 归一 → CLUES/CLUES_H_NEW 兜底 → title 兜底为 cid）
                    _info = CLUES.get(_hc_canon, CLUES_H_NEW.get(_hc_canon, {}))
                    _hc_title = _info.get("title", _hc_canon)
                    renpy.notify("✅ 发现隐藏线索：%s" % _hc_title)

        current_rewind_scene = None
        current_rewind_step = 0
        renpy.hide_screen("rewind_screen")
