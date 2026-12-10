# ============================================================================
# systems/manor_compare.rpy —— 密室庄客厅「找不同」双帧对比
# ----------------------------------------------------------------------------
# 逆向实装 #2（独立两帧对比）· 落点 A 密室庄客厅（主人 2026-11-01 裁定）
# 灵感：I'm on Observation Duty 系列「找出变了的那一处」
# 报告 §2.3-2.5：保留骨头＝「你必须自己判断变的是哪一处，系统不告诉你对错」
# ⛔ 三条必须砍（报告 §2.4）：backlog 计数（C3 零分母）／报错累积到死（C1/C4）
#    ／随机生成异常（总方针④ 可追溯）⇒ 本实现固定 1 条、不计数、不判对错。
# ⛔ K-7（报告 §2.5 修正二）：本表 ⛔ 不与任何 R 钥匙挂钩（撞 C17 系统不得代劳）。
# ⛔ C16：密室庄独立，风格只在本章内消费，⛔ 不回流主线。
# ============================================================================
init offset = -3


# ============================================================================
# 数据：密室庄客厅找不同异常表
# ----------------------------------------------------------------------------
# 每条 = 一处「可观察的单点差异」。
#   base    = A 帧（基线，完整画面）
#   altered = B 帧（同构图，仅此处不同）
#   desc    = 该差异的现象描述（玩家面 · 现象层 · ⛔ 不揭示因果/推理）
# ⛔ 只登记「可观察的物」，⛔ 不登记任何线索/推理内容（撞 C17）。
# ⛔ 本表固定、无随机（总方针④ 可追溯）；seed_key 仅预留扩展，当前恒取 0 号。
# ============================================================================
define MANOR_COMPARE_ANOMALIES = {
    "manor_living": [
        {
            "slot": "floating_paper",
            "type": "vanish",
            "base": "bg_manor_living_day",
            "altered": "bg_manor_living_compare_b",
            "desc": "漂浮的稿纸，少了一张",
        },
    ],
}


# ============================================================================
# 函数：从该场景异常表挑 1 条（⛔ 永远只挑 1 条，不计数）
# ----------------------------------------------------------------------------
# 报告 §2.4 obs_anomaly_pick：seed_key 决定挑哪条 ⇒ 同一周目内固定，跨周目才变。
# ⚠️ 密室庄为一次性演出（manor.rpy 明注），本表仅 1 条 ⇒ 恒取 0 号。
# ⛔ 不显示「共 N 处/还差几处」（C3 零分母）。
# ============================================================================
init python:
    def manor_compare_pick(scene_id, seed_key):
        """从该场景异常表里挑 1 条（⛔ 永远只挑 1 条）。

        seed_key 决定挑哪条 ⇒ 同一周目内固定，跨周目才变。
        返回 dict（含 base/altered/desc）或 None（场景无表时）。
        """
        pool = MANOR_COMPARE_ANOMALIES.get(scene_id) or []
        if not pool:
            return None
        return pool[hash(seed_key) % len(pool)]


# ============================================================================
# Screen：找不同双帧对比（左 A 帧 / 右 B 帧）
# ----------------------------------------------------------------------------
# 一个只渲染两帧的 screen（报告 §2.5）。玩家在剧本 menu 里自辨差异。
# ⛔ 本屏 ⛔ 不判对错、⛔ 不计数、⛔ 不显示「还差几处」（C3/C17）。
# ⛔ 不挂钩 R 钥匙（K-7）；不碰坐标/字号/颜色（同 corridor_break 纪律）。
# ⛔ 不 modal —— 用 call screen 由剧本控制返回（非 Show/Hide，避免卡死）。
# ============================================================================
screen manor_compare_screen(anom=None):
    modal True
    zorder 250

    add Solid("#0a0a0a", xysize=(config.screen_width, config.screen_height))

    if anom is not None:
        $ _cmp_base = anom["base"]
        $ _cmp_altered = anom["altered"]
        # 不在玩家作答前显示差异描述。

        # 标题（现象层 · ⛔ 不揭示因果/推理）
        text "——同一间客厅，两帧画面——":
            xalign 0.5 yalign 0.03 size 22 color "#cdbfa0" bold True

        text "看仔细。变了的那一处，只有你自己知道。" :
            xalign 0.5 yalign 0.075 size 14 color "#888"

        # 左帧（A · 基线）
        frame:
            xpos 40 yalign 0.16 xsize 880 ysize 500
            background "#2a2520" padding (10, 10, 10, 10)
            add _cmp_base:
                xysize (860, 480)
                xalign 0.5 yalign 0.5
            text "A" xalign 0.5 yalign 0.02 size 14 color "#cdbfa0" bold True

        # 右帧（B · 变了一处）
        frame:
            xpos 1000 yalign 0.16 xsize 880 ysize 500
            background "#2a2520" padding (10, 10, 10, 10)
            add _cmp_altered:
                xysize (860, 480)
                xalign 0.5 yalign 0.5
            text "B" xalign 0.5 yalign 0.02 size 14 color "#cdbfa0" bold True

        # 现象提示（⛔ 现象层，不揭示因果）
        text "两幅画面里，有哪一处不一样？" xalign 0.5 yalign 0.87 size 16 color "#f3e2bc"

        # 底部：继续（返回剧本 menu，⛔ 本屏不判对错）
        textbutton "回到画面（自己判断）":
            xalign 0.5 yalign 0.94
            action Return(True)
