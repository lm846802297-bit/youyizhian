# -*- coding: utf-8 -*-
# ============================================================================
# systems/truth_layer_meter.rpy —— 真相层变动率计（辉光管 · 命运石之门风）
# ----------------------------------------------------------------------------
# 屏幕右上角常驻。改造要点（对照用户规格 + 圣经 §1.3/§2.1 A.3）：
#   ① 量程 1.000–6.999（原写死 5.999）。
#   ② 层名读 data/layer_gates.rpy 唯一表：木更津演出/麦卡托状况/木更津比拟/
#      香月绢代/读者之位/玩家收据（原"第一幕~终章"全部作废）。
#   ③ 数值由层门事件驱动（2026-10-06 方案A：目标层归位 reach_truth_layer，只进不退、幂等；
#      旧 advance_truth_layer 保留兼容并受同样钳制）：结案文书 L1→2/L3→3/L4→4、L5 总览→5、
#      二周目 RETRO 开场证伪后基线→2、三周目密室庄世界崩坏→6。层内拿 R 钥匙只动小数位、
#      不过层门绝不跳整数（on_r_key_obtained）。周目上限（方案B）：一/二周目封顶 5.999，
#      L6「改稿 N 次」仅三周目 E6 可达，杜绝跨周目双重计数提前点亮终局形态。
#   ④ L5 不给定格：玩家永远看不到 L5.000——数值区显示"？？？"，层名仍写"读者之位"。
#   ⑤ L6 不显示数字，显示收据计数（已改稿 N 次，见 E6）。
#   ⑥ 配色读 layer_gates.rpy 唯一表，本文件不再自带第二套。
# ============================================================================
default truth_layer = 1.000

init python:
    import math

    # ---------- 周目上限（方案B · 纵深防御） ----------
    def truth_layer_week_cap():
        """本周目真相层硬顶：一/二周目 5.999（最高只到 L5 读者之位「？？？」）；
        L6 玩家·收据（辉光管「改稿 N 次」）是三周目 E6 专属，低周目任何加法都点不亮——
        防止双重计数或误调在通关前提前暴露终局形态。"""
        try:
            wk = getattr(persistent, "week_ever_reached", 1)
        except Exception:
            wk = 1
        return 6.999 if wk >= 3 else 5.999

    # ---------- 层门跳变（旧接口，保留兼容；同样受周目上限钳制） ----------
    def advance_truth_layer(amount):
        """相对抬升（旧用法）。封顶＝本周目上限。"""
        global truth_layer
        truth_layer = min(truth_layer + amount, truth_layer_week_cap())

    def set_truth_layer(layer):
        """直接设定（收尾/特殊用），受本周目上限钳制。"""
        global truth_layer
        truth_layer = min(float(layer), truth_layer_week_cap())

    # ---------- 目标层归位（方案A · 主力接口） ----------
    def reach_truth_layer(target):
        """把真相层抬到目标层 target：只进不退、不超过 target、不超本周目上限。
        结案文书 / RETRO 二周目基线 / 密室庄 L6 一律走它，替代无脑 +1——
        ① 天然幂等：同层重复提交、回滚重交、跨周目重走都不净增；
        ② 根治二周目「开场证伪 +1×4、又重走文书 +1×4」双重计数把数值刷爆到 L6。"""
        global truth_layer
        old_int = math.floor(truth_layer)
        new = min(max(truth_layer, float(target)), truth_layer_week_cap())
        truth_layer = new
        # 2026-10-07 拍板：不持续挂暗角（全程挂淡色调＝出戏/玩家发闷）。
        #   整数层跨门时只做一次 0.3s 黑闪转场（layer_flash_transition）＝层门仪式，
        #   平时画面完全干净。L1(new<=1) 该函数返回 None，不闪、不挂。
        if math.floor(new) != old_int:
            try:
                renpy.transition(layer_flash_transition(new))
            except Exception:
                pass

    # ---------- 层内微涨（拿 R 钥匙）：只动小数，不越下一层门 ----------
    def on_r_key_obtained(flag_id=None):
        """拿到 R 钥匙——在当前层小数位前进一点点，营造"接近感"；
        绝不跨过下一层整数门（层门外拿再多 R 也不跳整数位）。"""
        global truth_layer
        cur = truth_layer
        cur_int = math.floor(cur)
        next_gate = float(cur_int) + 1.0
        # 已贴到层门就不再动（等真正的层门事件）；再叠本周目上限兜底
        new = min(cur + 0.01, next_gate - 0.001, truth_layer_week_cap())
        if new > cur:
            truth_layer = new

    # ---------- 显示用：层名/配色，唯一数据源 layer_gates.rpy ----------
    def get_layer_name(layer):
        return layer_name_of(layer)

    def get_layer_color(layer):
        return layer_color_of(layer)

    def is_layer5(layer):
        """处于读者之位（整数 5）——UI 不给定格数值。"""
        return 5.0 <= layer < 6.0

    def is_layer6(layer):
        return layer >= 6.0


# ============================================================================
# Screen：真相层计量器（常驻右上角）
# ============================================================================
screen truth_layer_meter():
    # 主菜单/标题屏不显示——辉光管是游戏内叙事道具，不该顶着主菜单亮着
    if not main_menu:
        frame:
            xalign 1.0
            yalign 0.0
            xoffset -20
            yoffset 20
            background "#8b735533"
            padding (13, 9, 13, 9)

            has vbox
            frame:
                background "#1a1a1add"
                padding (10, 6, 10, 6)

            vbox:
                spacing 2
                xalign 0.5

                text "真相":
                    size 10
                    color "#8b7355"
                    xalign 0.5

                # 🔴 2026-10-03 修：原为 `$ layer_color = get_layer_color(truth_layer)` ＋
                #   `color "[layer_color]"` / `background "[layer_color]"` 插值——
                #   `$` 在 screen 内是**局部量**，而样式属性（color/background）在
                #   **per_interact** 阶段才求值，此时局部量已失效 → `Color('[layer_color]')`
                #   抛「must be 3,4,6,8 hex digits」→ **一旦渲染该屏即崩**。
                #   （该屏 2026-10-02 才挂进 config.overlay_screens；此后探针均为
                #     python-only、不做 interact，故一直未暴露。）
                #   ✅ 改为**直接调用**，不依赖插值（行为不变，且不再有求值时机问题）。

                # —— 数值区（2026-10-07 四不准则：⛔ 不剧透 / 无术语 / 玩家看得懂 / 不出戏）——
                #    ⛔ 禁 L1.000 / 层名 / TRUTH LAYER / 改稿 N 次（剧透+术语）。
                #    平时停挂（screens.rpy:798 注释），仅剧情关键节点可 show；此处仅叙事文案。
                if is_layer6(truth_layer):
                    # L6：不显示数字，只显示"行为厚度"的叙事表述
                    $ _revs = getattr(persistent, "pb_total_revisions", 0) or 0
                    text "控诉清单已写下 [_revs] 页":
                        size 18
                        color get_layer_color(truth_layer)
                        bold True
                        xalign 0.5
                elif is_layer5(truth_layer):
                    # L5：不给定格数字，保持悬念
                    text "？？？":
                        size 22
                        color get_layer_color(truth_layer)
                        bold True
                        xalign 0.5
                else:
                    # 其余层：不显示层号，只给"接近真相"的叙事提示
                    text "离真相，更近了一步":
                        size 14
                        color get_layer_color(truth_layer)
                        bold True
                        xalign 0.5

                # ⛔ 2026-10-07 四不准则：层名是剧透（"木更津・演出"直接点名谁在想），移除。
                # ⛔ 2026-10-07 四不准则：进度条"量程 1..6"是泄底结构（玩家会联想"有 6 档真相"），移除。


label truth_layer_update:
    # 剧情中调用——提示真相层提升了。
    "（你感觉……离真相更近了一点。）"
    pause 1.5
    return
