# ============================================================================
# systems/test_harness.rpy —— 交互系统统一测试入口
# ----------------------------------------------------------------------------
# 开发者测试用：call test_xxx 即可进入对应系统的测试
# ⛔ 本文件＝开发者控制台测试入口，生命周期随 config.developer；
#    **不可归档、不可删**（归档/删掉＝控制台入口断链，QA 再无系统自测入口）；
#    10 个 label 全文零 persistent / store. / add_clue 写入，纯演示＋return。
# ============================================================================


# ============================================================================
# P0 系统测试
# ============================================================================

label test_archive_library:
    "【测试】档案库搜索系统"
    $ renpy.show_screen("archive_library")
    return

label test_fill_blank:
    "【测试】填空推理拼图 · L1_main"
    $ start_fill_blank_puzzle("L1_main")
    return

label test_contradiction:
    "【测试】双证矛盾指认 · L3H1"
    $ start_contradiction_match("L3H1_yamabe_time")
    return


# ============================================================================
# P1 系统测试
# ============================================================================

label test_interrogation:
    "【测试】微表情审讯 · 山部"
    $ start_interrogation("山部",
        questions=[
            {"id": "q1", "text": "你昨晚六点在哪里？", "hit_level": 2, "secret_id": "S1", "answer": "我……我在自己房间里。"},
            {"id": "q2", "text": "储藏室的食材是你放的吗？", "hit_level": 1, "secret_id": "", "answer": "是、是的。每天都是我去放。"},
            {"id": "q3", "text": "你听到过畝傍的声音吗？", "hit_level": 0, "secret_id": "", "answer": "没有。我什么都没听到。"},
        ],
        secrets=[{"id": "S1", "reward_flag": "R08"}])
    return

label test_monologue:
    "【测试】内心独白系统"
    $ say_monologue("new_clue")
    return

label test_audio_reasoning:
    "【测试】听觉推理 · 案发当晚"
    $ start_audio_reasoning("night_of_murder")
    return


# ============================================================================
# P2 系统测试
# ============================================================================

label test_multi_perspective:
    "【测试】多视点交叉叙事"
    $ renpy.show_screen("perspective_switcher")
    return

label test_identity:
    "【测试】身份推断面板 · 日纱"
    $ start_identity_deduction("hiyosa")
    return

label test_memory_chamber:
    "【测试】密室庄记忆陈列馆"
    $ renpy.show_screen("memory_chamber_screen")
    return


# ============================================================================
# 全部测试入口
# ============================================================================
label test_all_systems:
    "===== 交互系统测试列表 ====="
    "P0: test_archive_library / test_fill_blank / test_contradiction"
    "P1: test_interrogation / test_monologue / test_audio_reasoning"
    "P2: test_multi_perspective / test_identity / test_memory_chamber"
    "===== 输入 call test_xxx 即可进入对应测试 ====="
    return
