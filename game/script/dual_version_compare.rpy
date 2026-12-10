# ============================================================================
# script/dual_version_compare.rpy
# 双版本事件重现对比 —— 香月视角 vs 麦卡托视角
# ============================================================================

label dual_version_compare:
    # 只在二周目触发
    if persistent.week_ever_reached >= 2:
        centered "—— 同一个晚上，不同的眼睛 ——"
        pause 2

        centered "【香月看到的】"
        pause 1.5

        "麦卡托华丽地甩了甩黑斗篷，潇洒地上楼去了。"
        pause 1.5
        "（这个侦探……好像有点不靠谱？）"
        pause 2

        centered "【麦卡托看到的】"
        pause 2

        "这个年轻人——香月，他盯着我的背影看了很久。"
        pause 1.5
        "他在怀疑我吗？还是在……观察我？"
        pause 2

        "有意思。"
        pause 1.5
        "这座馆里的每个人，都藏着秘密。"
        pause 2.5

        centered "—— 同一个场景，两种真相 ——"
        pause 2

        "你看到的是表面。"
        pause 1.5
        "别人看到的是你看不到的部分。"
        pause 2.5

    return
