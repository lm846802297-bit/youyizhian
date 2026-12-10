# ============================================================================
# script/retro_fake_ending.rpy
# RETRO伪结局推翻重建 —— 一周目结尾的假结局
# ============================================================================

label retro_fake_ending:
    centered "—— 尾声 ——"
    pause 2

    "案子结束了。"
    pause 1.5
    "你找出了凶手，解开了密室，逮捕了犯人。"
    pause 2

    "一切都解决了。"
    pause 2

    centered "【圆满结局】"
    pause 3

    "（……真的吗？）"
    pause 2


    "（……可是，多侍摩的那颗头，为什么会在不该出现的地方，又被人看见一次？）"
    pause 2
    "（那张《死神与少女》的唱片——是谁、在你不知道的时候，把它翻了面？）"
    pause 2
    "（戒指里那行刻着的名字，拼写……怎么好像不太对？）"
    pause 2.5
    "案子是破了。可这几样东西，你到现在，一个都解释不了。"
    pause 2.5

    centered "—— 不对。 ——"
    pause 2

    "这不是结局。"
    pause 1.5
    "这只是开始。"
    pause 2.5

    "当你再次来到这座馆时——你会发现，你之前看到的一切，都是假的。"
    pause 3

    # 解锁推翻重建模式
    $ unlock_retro_mode()
    $ persistent.ending_seen_e1 = True  # 一周目假结局已看完——二周目 RETRO 准入前提
    # ⛔ 2026-10-06 删去 set_visual_layer(5)：该函数已封版（色罩屏改读 truth_layer 真值）。
    #   L5 色罩由下面 open_closure_report("L5")（走 l5_annotation_overview）提交时的
    #   reach_truth_layer(5.0) 归位驱动（方案A·幂等），无需也不应在此手动切。
    #   注意该 closure 仅 week_count>=2 才 call——一周目伪结局停在 L4，L5 读者之位
    #   二周目末才到，三周目经世界崩坏再 reach(6.0) 入 L6。

    # 普通一周目只完成L4；硬核全收集玩家可提前打开L5报告。
    if getattr(store, "week_count", 1) >= 2 or l5_hardcore_pre_memory_ready():
        call open_closure_report("L5")
        call open_step_quiz("L5")

    return
