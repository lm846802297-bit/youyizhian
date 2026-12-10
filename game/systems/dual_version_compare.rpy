# ============================================================================
# systems/dual_version_compare.rpy —— 双版本事件重现对比（重做版 2026-10-03）
# ----------------------------------------------------------------------------
# 灵感：The Darkest Files / 真相圣经 §6.4 认知污染
# 同一"叙述镜头"在第一遍所见 vs 高层回看的并排 diff——差异点就是双重读法的入口。
# ⛔ 纪律（圣经 §6.4）：被污染的只能是"叙述镜头"，现象层 H（死亡/物证）在两版中
#    必须一致——差异不得涉及 H 字段本身，只许是"画面里多/少了什么、怎么被叙述"。
# ⛔ 视角对＝"第一遍所见 vs 高层回看"（非"香月 vs 麦卡托"——麦卡托第五天才登场，
#    前期现场他不在，不存在同场双视角）。
# ⛔ LP A/B 面系改编加码（圣经 L4214 明注原作未标 A/B 面），数据标 inference=True，
#    不参与任何层门判定。
# ============================================================================
init offset = -3


# ============================================================================
# 数据：对比场景（差异 = 叙述层差异 → 揭示 R 钥匙）
# ============================================================================
define COMPARE_SCENES = {
    "vault_ash": {
        "title": "保险柜・那层灰",
        "left_version": "第一遍所见",
        "right_version": "高层回看",
        "desc_left": "备用钥匙存于日纱房保险柜，表面覆着均匀的薄灰——仿佛从未有人动过。",
        "desc_right": "那层灰，覆得太匀了。匀到不像自然落灰，像是有人取走钥匙后，重新撒上去的。",
        "clue": "R09",
        "layer_required": 4,
        "inference": False,
    },
    "forehead_hair": {
        "title": "额发之后",
        "left_version": "第一遍所见",
        "right_version": "高层回看",
        "desc_left": "日纱垂着额发，低着头——一个安静、不起眼的女佣。",
        "desc_right": "额发之后，是一张与楼梯平台那幅肖像画相合的脸。",
        "clue": "R10",
        "layer_required": 4,
        "inference": False,
    },
    "lp_record": {
        "title": "唱片・两面",
        "left_version": "第一遍所见",
        "right_version": "高层回看",
        "desc_left": "唱片上是《死神与少女》——她死时，放的是这首。",
        "desc_right": "唱片的另一面，是德沃夏克的《美国》——什么时候翻的面？又是谁翻的？",
        "clue": None,
        "layer_required": 5,
        "inference": True,   # A/B 面系改编加码，圣经 L4214
    },
}


# ============================================================================
# 状态：当前对比场景 / 已找到的差异（随存档）
# ============================================================================
default current_compare_scene = "vault_ash"
default persistent.found_dual_differences = []


# ============================================================================
# Screen：对比界面
# ============================================================================
screen dual_version_compare_screen():
    modal True
    zorder 250

    add Solid("#0a0a0a", xysize=(config.screen_width, config.screen_height))

    if current_compare_scene in COMPARE_SCENES:
        $ scene = COMPARE_SCENES[current_compare_scene]
        # 🔴 2026-10-06 dict 点访问修复（B1 同源·Bug#57/#58 同款）：scene 是 dict，
        #   [scene.xxx] 渲染即 AttributeError（lint 查不出）；改 $ 预取 + 简单插值
        $ _dv_title = scene["title"]
        $ _dv_left = scene["left_version"]
        $ _dv_desc_left = scene["desc_left"]
        $ _dv_right = scene["right_version"]
        $ _dv_desc_right = scene["desc_right"]

        text "双版本重现・[_dv_title]":
            xalign 0.5 yalign 0.04 size 24 color "#cdbfa0" bold True

        add "#b8924a" xalign 0.5 yalign 0.075 xsize 350 ysize 1

        text "同一幕，读两遍。把不一样的地方找出来——那往往就是钥匙。":
            xalign 0.5 yalign 0.1 size 14 color "#888"

        # 左版（第一遍所见）
        frame:
            xalign 0.25 yalign 0.16 xsize 450 ysize 420 background "#2a2520" padding (15, 15, 15, 15)
            has vbox
            text "[_dv_left]":
                xalign 0.5 size 18 color "#cdbfa0" bold True
            null height 12
            frame:
                xalign 0.5 xsize 390 ysize 330 background "#1c1814" padding (18, 18, 18, 18)
                text "[_dv_desc_left]":
                    xalign 0.5 yalign 0.5 size 15 color "#f3e2bc"

        # 右版（高层回看）
        frame:
            xalign 0.75 yalign 0.16 xsize 450 ysize 420 background "#2a2520" padding (15, 15, 15, 15)
            has vbox
            text "[_dv_right]":
                xalign 0.5 size 18 color "#cdbfa0" bold True
            null height 12
            frame:
                xalign 0.5 xsize 390 ysize 330 background "#1c1814" padding (18, 18, 18, 18)
                text "[_dv_desc_right]":
                    xalign 0.5 yalign 0.5 size 15 color "#f3e2bc"

        # 已找到的差异
        frame:
            xalign 0.5 yalign 0.72 xsize 800 ysize 100 background "#3a3530" padding (15, 15, 15, 15)
            has vbox
            text "已找到的差异：":
                size 16 color "#8b7355" bold True
            null height 6
            if len(persistent.found_dual_differences) == 0:
                text "（还没有找到——再看一遍？）":
                    size 14 color "#888"
            else:
                for cid in persistent.found_dual_differences:
                    text "· 已翻出：[cid]":
                        size 14 color "#f3e2bc"

        # 底部按钮
        hbox:
            xalign 0.5 yalign 0.92 spacing 30
            textbutton "翻出这一处不同":
                action Function(find_one_difference)
                text_color "#cdbfa0" text_size 16
            # 🔴 2026-10-11 修：dual_version_compare_screen（modal True, zorder 250）
            #    由 Show() 叠加层打开（screens.rpy:749），Return() 不关屏会卡死。正解 Hide()。
            textbutton "关闭":
                action Hide("dual_version_compare_screen")
                text_color "#888" text_size 14


# ============================================================================
# 函数：翻出一处差异（→ 揭示 R 钥匙 / 或标记加码项）
# ============================================================================
init python:
    def find_one_difference():
        """翻出一处叙述层差异。若该场景揭示 R 钥匙则 add_clue（幂等），
        LP 加码场景只标记"两面"，不授 R、不参与层门。"""
        global current_compare_scene

        if current_compare_scene not in COMPARE_SCENES:
            return

        scene = COMPARE_SCENES[current_compare_scene]
        cid = scene["clue"]

        # 幂等：已翻过本场景的差异则提示
        if scene["title"] in persistent.found_dual_differences:
            renpy.notify("这一处你已经翻过了。")
            return

        persistent.found_dual_differences.append(scene["title"])

        if cid is not None:
            # 授 R 钥匙（R09 覆灰 / R10 额发）——仅当已到揭示层
            if scene["layer_required"] <= current_layer():
                add_clue(cid)
                renpy.notify("翻出不同——获得了读法钥匙 %s" % cid)
            else:
                renpy.notify("这一处不同……现在你还不该看见它。")
        else:
            # LP 加码项：只留痕，不授钥匙（A/B 面系改编加码，不进层门）
            renpy.notify("翻出不同——但它没有答案，只有两面。")
