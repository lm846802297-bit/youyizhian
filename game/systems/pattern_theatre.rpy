# ============================================================================
# systems/pattern_theatre.rpy —— PATTERN 手帐活页剧场（觉醒结局演出）
# ----------------------------------------------------------------------------
# 2026-09-29 Phase 2 骨架（v2 定稿方案；设计文档见
#   docs/02_系统设计/PATTERN演出集成设计_20260929.md）
#
# 触发入口：
#   · 觉醒版（88 秒）：p15_anti_ending / p16_anti_ending / p17_anti_ending
#     开头 jump pattern_theatre_act1
#   · 回响页版（75 秒）：手帐「回响」页触发（决策 6-B）
#
# 5 Act 演出剧本（对齐 v2 文档 §十一）：
#   Act 1（15s）· 烛光序幕——黑场亮起，手帐翻入（简版：文字淡入，Phase 3 加 SVG 手写）
#   Act 2（25s）· 编号树展开——六字母 F/T/K/D/M/X（简版：字母淡入，Phase 3 加 SVG）
#   Act 3（30s）· 排除演出——10 卡 pattern_line 逐卡呈现（Phase 4 加粒子/印章/鼠标变钢笔）
#   Act 4（10s）· 合页——剩一张（由 hs_reflect_fired 阈值判定；P15/X-01、P16/K-02、P17/F-01+F-02）
#   Act 5（5s） · 觉醒独白衔接（return 到调用方 label，不侵入原独白脚本）
#
# 消费数据：SOLUTION_CARDS 中 P 卡的 pattern_id + pattern_line 字段
#   （由 tools/gen_solution_cards_rpy.py 生成，见 PATTERN_MAP）
#
# 关键铁律（沿用项目既有）：
#   · ATL 块内禁 if 分支——全部用表达式（同 notebook_3d.rpy:1927 注释）
#   · ⛔ Ren'Py 数据行不写行内注释（注释吞行尾括号，见 MEMORY_DETAIL §十三 教训 2）
#   · ⛔ 演出层原创不侵入剧本层：原 p*_anti_ending 独白脚本一行不改
#
# 2026-09-29 15:55 修：原稿用 `timer X action Expression(...)` / `action Return` 语法错
#   —— Ren'Py 的 timer action 必须接 action 类型，Expression/Return 都不是 action。
#   改用 `pause X`（同步阻塞）+ `$ pattern_theatre_next_act()` 顺序推进。
# ============================================================================


## ===========================================================================
## 玩家参与度三档开关（Phase 5.5）
## ===========================================================================
# auto: 全播（pause 3.0 阻塞，玩家被动观看）
# semi: 每卡停 3s 等玩家点击（pause 无超时，半交互）
# full: 手动点节点顺序（future，先跳过）
default pattern_theatre_interactivity = "auto"


## ===========================================================================
## PATTERN 演出状态变量
## ===========================================================================
init python:
    # 演出当前 Act 编号（1..5）
    _pattern_act = 1
    # Act 3 当前卡索引（0..9，10 卡）
    _pattern_card_idx = 0
    # 演出结束后剩余的一张卡（Act 4 用）
    _pattern_final_card = None
    # 演出源（"awakening" / "echo"）
    _pattern_source = "awakening"
    # Full Interactive：已揭示的卡片索引集合（手动点节点模式）
    _pattern_revealed = set()
    # Full Interactive：当前选中的卡片索引（-1 = 未选中）
    _pattern_full_selected = -1


## ===========================================================================
## 初始化：从 SOLUTION_CARDS 构建演出顺序与数据池
## ===========================================================================
init python:

    # 10 卡演出顺序（F/T/K/D/M/X 六字母全覆盖；F-03 已回退、M-02 元层 不入演出）
    # 与 solution_cards.rpy PATTERN_MAP 严格对齐
    PATTERN_ORDER = [
        "P-P1",
        "P-P2",
        "P-P3",
        "P-P4",
        "P-P5（P5-b）",
        "P-P8",
        "P-P9",
                "P-P5",
        "P-P7",
        "P-P11",
    ]

    # Act 3 逐卡数据：[(pattern_id, pattern_line), ...]
    PATTERN_LINES = []
    for _rid in PATTERN_ORDER:
        _card = SOLUTION_CARDS.get(_rid)
        if _card is None:
            raise Exception("[PATTERN] SOLUTION_CARDS 缺 %s（请检查 gen_solution_cards_rpy.py PATTERN_MAP）" % _rid)
        PATTERN_LINES.append((_card["pattern_id"], _card["pattern_line"]))

    # W1 连锁清算链数据源（File 26 §26.3.1 · 引用 W1_CHAIN 常量）
    # 供觉醒演出「清算链可视化」Phase 4+ 使用
    # 格式：[(unit, day, killer, label), ...]
    W1_CHAIN_VIZ = []
    try:
        from data.w_series import W1_CHAIN as _w1
        W1_CHAIN_VIZ = [(r["unit"], r["day"], r["killer"]) for r in _w1]
    except Exception:
        pass  # W1_CHAIN 未加载时降级为空，不影响演出

    # Act 4 三结局分歧：剩余的一张卡 ID
    # P15 (hs_reflect_fired >= 14 且 hs_ai_reflect_fired == 0) → X-01 (P-P7)
    # P16 (12 <= hs_reflect_fired < 14)                        → K-02 (P-P5（P5-b）)
    # P17 (hs_ai_reflect_fired >= 1)                            → F-01+F-02 (P-P1 + P-P2)
    #
    # ⚠️ 与 ending_profile.rpy 阈值判定保持一致；此处只做演出选卡，不改判定逻辑
    PATTERN_FINAL_BY_VARIANT = {
        "p15": ["P-P7"],
        "p16": ["P-P5（P5-b）"],
        "p17": ["P-P1", "P-P2"],
    }

    # =========================================================================
    # Phase 3 · PATTERN 假设树扇形布局
    # =========================================================================
    # 6 字母（F/T/K/D/M/X）按 60° 间隔分布，F 在顶部（-90°），逆时针展开。
    # 每字母下挂的 P 卡编号小标签（与 §11.3 Act 2 剧本一致）。
    # 坐标中心 (960, 540)，半径 220——Act 2 screen 用此表定位。
    import math as _math
    PATTERN_LETTER_LAYOUT = [
        ("F", -90, ["F-01", "F-02"]),
        ("T", -30, ["T-01"]),
        ("K", 30,  ["K-01", "K-02"]),
        ("D", 90,  ["D-01", "D-02", "D-03"]),
        ("M", 150, ["M-01"]),
        ("X", 210, ["X-01", "X-02"]),
    ]
    PATTERN_LETTER_POSITIONS = []
    _PT_CX, _PT_CY, _PT_R = 960, 540, 220
    for _letter, _angle, _codes in PATTERN_LETTER_LAYOUT:
        _rad = _math.radians(_angle)
        PATTERN_LETTER_POSITIONS.append((
            _letter,
            _PT_CX + _PT_R * _math.cos(_rad),
            _PT_CY + _PT_R * _math.sin(_rad),
            _codes,
        ))

    # Act 2 演出总时长（秒）
    PATTERN_ACT2_DURATION = 25.0
    # Act 3 每卡时长（秒）——10 卡 × 3s = 30s
    PATTERN_ACT3_PER_CARD = 3.0
    # 每字母 fadein 延迟（秒）——1.5s 起，每字母 0.5s 递进
    PATTERN_LETTER_FADE_DELAY = 1.5
    PATTERN_LETTER_FADE_STEP = 0.5


## ===========================================================================
## 工具函数
## ===========================================================================
init python:

    def pattern_theatre_start(source="awakening", variant=None):
        """演出入口：重置状态并按 source 分支。
        source="awakening" → 演满 Act 1-5（88 秒）
        source="echo"      → 演到 Act 3 结束（75 秒，不接 4/5，回响页可重演版）
        """
        store._pattern_act = 1
        store._pattern_card_idx = 0
        store._pattern_source = source
        store._pattern_variant = variant
        store._pattern_final_card = None
        return None

    def pattern_theatre_next_act():
        """Act 推进器：act1→2→3；act3 每卡推进；act3 满 10 卡后进 act4；act4 后进 act5。"""
        act = store._pattern_act
        if act == 1:
            store._pattern_act = 2
        elif act == 2:
            store._pattern_act = 3
            store._pattern_card_idx = 0
        elif act == 3:
            idx = store._pattern_card_idx
            if idx < len(PATTERN_LINES) - 1:
                store._pattern_card_idx = idx + 1
            else:
                # 11 张卡都放完——进 Act 4 或结束（echo 版不接 4/5）
                if store._pattern_source != "echo":
                    store._pattern_act = 4
                    _resolve_final_card()
                else:
                    store._pattern_act = 99  # 特殊标记：echo 版演出完毕
        elif act == 4:
            store._pattern_act = 5
        # act == 5 由调用方 return 处理
        return None

    def _resolve_final_card():
        """按当前觉醒变体（P15/P16/P17）选择 Act 4 剩余卡。
        与 ending_profile.rpy::_stackable_variant_keys 的阈值一致。
        """
        variant = getattr(store, "_pattern_variant", None)
        if variant not in PATTERN_FINAL_BY_VARIANT:
            # Older saves / standalone entry: derive a display fallback only.
            rf = getattr(store, "hs_reflect_fired", None) or {}
            ai = getattr(store, "hs_ai_reflect_fired", None) or {}
            rf_count = rf if isinstance(rf, int) else len(rf)
            ai_count = ai if isinstance(ai, int) else len(ai)
            if ai_count >= 1:
                variant = "p17"
            elif 12 <= rf_count < 14:
                variant = "p16"
            else:
                variant = "p15"
        store._pattern_final_card = list(PATTERN_FINAL_BY_VARIANT.get(variant, ["P-P7"]))
        return None

    def _pattern_cancel_echo():
        """End only the optional replay, leaving the story context intact."""
        store._pattern_act = 99
        renpy.music.stop(channel="sound", fadeout=0.2)
        if renpy.music.get_playing(channel="voice") in (
            "audio/sfx/pfx_stamp_drop.wav", "audio/sfx/pfx_ink_splash.wav"
        ):
            renpy.music.stop(channel="voice", fadeout=0.2)

    def _pattern_echo_done():
        """回响页版判定：echo 演出结束（Act 3 放完 11 卡）。"""
        return store._pattern_source == "echo" and store._pattern_act >= 4

    def pattern_theatre_full_reveal(idx):
        """Full Interactive: 手动揭示第 idx 张卡片。
        idx: 卡片索引（0..10）
        """
        if idx < 0 or idx >= len(PATTERN_LINES):
            return None
        if idx in store._pattern_revealed:
            return None
        # 标记为已揭示
        store._pattern_revealed.add(idx)
        # 更新选中状态
        store._pattern_full_selected = idx
        # 播放音效
        if "因此矛盾" in PATTERN_LINES[idx][1]:
            renpy.play("audio/sfx/pfx_stamp_drop.wav", channel="voice", fadein=0.2)
        else:
            renpy.play("audio/sfx/pfx_ink_splash.wav", channel="voice", fadein=0.2)
        # 如果全部揭示，推进到 Act 4
        if len(store._pattern_revealed) >= len(PATTERN_LINES):
            if store._pattern_source != "echo":
                store._pattern_act = 4
                _resolve_final_card()
            else:
                store._pattern_act = 99
        return None

    def pattern_theatre_full_check_done():
        """Full Interactive: 检查是否全部揭示完毕。"""
        return len(store._pattern_revealed) >= len(PATTERN_LINES)


## ===========================================================================
## Phase 4 · ATL 动画定义
## ===========================================================================

# 红墨水粒子飞溅（参考 replay.rpy graph_dust 风格）
# dx/dy: 起始位置；dly: 延迟（秒）
transform pattern_ink_dust(dx, dy, dly):
    pos (dx, dy)
    alpha 0.0
    xzoom 0.3
    yzoom 0.3
    pause dly
    linear 0.4 alpha 0.75 xzoom 0.6 yzoom 0.6
    linear 0.6 alpha 0.4 xzoom 1.0 yzoom 1.0
    linear 0.5 alpha 0.0 xzoom 1.6 yzoom 1.6
    repeat

# 「因此矛盾」印章 fall-drop 动画
# 从屏幕上方 fall 到目标位置，轻微旋转，最后微震模拟"盖章"
transform pattern_stamp_drop():
    yoffset -220
    alpha 0.0
    rotate -8
    pause 1.4
    linear 0.5 yoffset 0 alpha 1.0 rotate -3
    linear 0.15 yoffset 4
    linear 0.15 yoffset -2
    linear 0.15 yoffset 1
    linear 0.2 yoffset 0 rotate 0

# 烛光呼吸（背景暖光模拟）
# 用 alpha 呼吸模拟烛光闪烁
transform pattern_candle_flicker():
    alpha 0.55
    linear 1.4 alpha 0.75
    linear 0.9 alpha 0.50
    linear 1.3 alpha 0.70
    linear 1.1 alpha 0.55
    linear 0.8 alpha 0.80
    linear 1.2 alpha 0.55
    repeat

# 烛光光晕呼吸（用于 Act 1 中心光晕）
transform pattern_candle_glow():
    alpha 0.25
    linear 2.0 alpha 0.45
    linear 1.5 alpha 0.20
    linear 1.8 alpha 0.50
    linear 1.4 alpha 0.25
    repeat


## ===========================================================================
## Act 1 · 烛光序幕（15s）
## ===========================================================================
label pattern_theatre_act1(variant=None):
    $ pattern_theatre_start("awakening", variant)
    play sound "audio/sfx/pfx_candle_light.wav" fadein 0.3
    # ↓ [2026-10-14 Act1 环境音] 烛光序幕：点烛音效后 15.0s 静默，垫环境音。
    #   F.4 呈现规格「无 BGM／只留环境音」⇒ 用 ambience_fireplace（键 "fireplace"，
    #   audio_map.rpy:701 注释「壁炉噼啪」、:733 用于「烛火噼啪」）⇒ 与"烛光"对应。
    #   loop=True（MP3 时长无法实测，loop 保证覆盖）；volume 0.12 同 Act2；
    #   fadein 3.0 避开点烛音效；audio 通道与 sound 分离可叠加。
    #   ⛔ Act1 内收束（12.0s 后 stop fadeout 3.0）——不泄漏进 Act2。
    # [2026-10-14] ⛔不用 `play audio`：实测本环境 audio 通道不发音（renpy.play() 后四项观测全空）⇒ 改走实测可用的 sound 通道
    play sound "audio/sfx/ambience_fireplace.mp3" loop volume 0.12 fadein 3.0
    show screen pattern_theatre_act1_screen
    $ renpy.pause(12.0, modal=False)
    stop sound fadeout 3.0
    $ renpy.pause(3.0, modal=False)
    hide screen pattern_theatre_act1_screen
    jump pattern_theatre_act2


## ===========================================================================
## Act 2 · 编号树展开（25s）
## ===========================================================================
label pattern_theatre_act2:
    $ store._pattern_act = 2
    play sound "audio/sfx/pfx_page_flip.wav"
    # ↓ [2026-10-14 B4 折中] Act2 编号树展开：实测 25.0s 静默（PATTERN 最长静默段），垫环境音。
    #   F.4 呈现规格「无 BGM／只留环境音」（audio_map.rpy:765 / theater.rpy:321 /
    #   epilogue.rpy:1440 三处取证）⇒ 用 ambience_wind 环境音（死资产复活），⛔ 不上 BGM。
    #   音源 30.00s / 44100Hz 单声道，天然覆盖 25s，无需 loop；volume 0.12 极低不抢戏；
    #   fadein 3.0 避开开头翻页音效；用 audio 通道与 sound 通道分离，可叠加不互断。
    #   ⛔ 必须在 Act2 内收束（22.0s 后 stop fadeout 3.0）——否则泄漏进 Act3，
    #      并破坏 P15 独白起点 L1888「无音乐·留静」的「静→空」弧线。
    #   ✅ echo 版（pattern_theatre_echo L398）内联实现、不走本 label ⇒ 天然豁免，无需 source 判断。
    # [2026-10-14] ⛔不用 `play audio`：实测本环境 audio 通道不发音（renpy.play() 后四项观测全空）⇒ 改走实测可用的 sound 通道
    play sound "audio/sfx/ambience_wind.wav" volume 0.12 fadein 3.0
    show screen pattern_theatre_act2_screen
    $ renpy.pause(22.0, modal=False)
    stop sound fadeout 3.0
    $ renpy.pause(3.0, modal=False)
    hide screen pattern_theatre_act2_screen
    jump pattern_theatre_act3


## ===========================================================================
## Act 3 · 排除演出（30s，10 卡 × 3s）
## ===========================================================================
label pattern_theatre_act3:
    $ store._pattern_act = 3
    $ store._pattern_card_idx = 0
    $ store._pattern_revealed = set()
    $ store._pattern_full_selected = -1
    
    # Phase 5.7: Full Interactive 手动点节点分支
    if store.pattern_theatre_interactivity == "full":
        show screen pattern_theatre_act3_full_screen
        # 等待玩家手动点节点揭示所有卡片
        while store._pattern_act == 3 and len(store._pattern_revealed) < len(PATTERN_LINES):
            $ renpy.pause(0.5, modal=False)
        hide screen pattern_theatre_act3_full_screen
    else:
        show screen pattern_theatre_act3_screen
        # 每张卡 3 秒；循环 11 次；pause 阻塞，$ 推进
        # Phase 5.5：参与度三档开关
        #   auto: pause 3.0（全播，当前行为）
        #   semi: pause（等玩家点击，半交互）
        while store._pattern_act == 3 and store._pattern_card_idx < len(PATTERN_LINES):
            play sound "audio/sfx/pfx_ink_splash.wav"
            if "因此矛盾" in PATTERN_LINES[store._pattern_card_idx][1]:
                $ renpy.pause(0.5, modal=False)
                if store._pattern_act == 3:
                    play sound "audio/sfx/pfx_stamp_drop.wav"
            if store._pattern_act == 3:
                if store.pattern_theatre_interactivity == "auto":
                    $ renpy.pause(3.0, modal=False)
                else:
                    pause
                $ pattern_theatre_next_act()
        hide screen pattern_theatre_act3_screen
    
    if store._pattern_echo_done():
        return
    # Phase 4+: P7-b 达成时插入清算链可视化演出
    $ _pattern_chain_jump = False
    python:
        try:
            _pattern_chain_jump = bool(store.w_series_p7b_gate() and store.W1_CHAIN_VIZ)
        except Exception:
            _pattern_chain_jump = False
    if _pattern_chain_jump:
        jump pattern_theatre_chain
    jump pattern_theatre_act4


## ===========================================================================
## Act 4 · 合页剩一张（10s）
## ===========================================================================
label pattern_theatre_act4:
    $ _resolve_final_card()
    play sound "audio/sfx/pfx_book_close.wav" fadein 0.2
    # ↓ [2026-10-14 Act4 环境音] 合页剩一张：合书音效后 10.0s 静默，垫环境音。
    #   F.4「无 BGM／只留环境音」⇒ 用 sfx_clock_tick（键 "clock_tick"，audio_map.rpy:278）；
    #   该音在项目中是「空茫／沉默／收束」语义符号（ch3_no_answer／n3_stuck／多处收束时钟）
    #   ⇒ 与"合页·剩一张"的收束语境吻合。loop=True；volume 0.10（比 Act1/2 更轻，
    #   免滴答声压过"剩一张"的静）；fadein 2.0 避开合书音效。
    #   ⛔ Act4 内收束（7.0s 后 stop fadeout 3.0）——不泄漏进 Act5／P15 独白起点。
    # [2026-10-14] ⛔不用 `play audio`：实测本环境 audio 通道不发音（renpy.play() 后四项观测全空）⇒ 改走实测可用的 sound 通道
    play sound "audio/sfx/sfx_clock_tick.mp3" loop volume 0.10 fadein 2.0
    show screen pattern_theatre_act4_screen
    $ renpy.pause(7.0, modal=False)
    stop sound fadeout 3.0
    $ renpy.pause(3.0, modal=False)
    hide screen pattern_theatre_act4_screen
    jump pattern_theatre_act5


## ===========================================================================
## Act 5 · 觉醒独白衔接（无独立演出，直接 return）
## ===========================================================================
label pattern_theatre_act5:
    return


## ===========================================================================
## 回响页触发函数（决策 6-B；从 hypothesis_ui.rpy 按钮调用）
## ===========================================================================
init python:
    def _pattern_echo_trigger():
        """回响页触发 PATTERN 演出（75s 精简版）。

        隐藏手帐后在独立上下文播放；结束后回到触发前的剧情位置。
        """
        # Match the panel close buttons before entering the replay context.
        _hs_set_mode(None)
        renpy.hide_screen("hypothesis_panel")
        renpy.call_in_new_context("pattern_theatre_echo")


## ===========================================================================
## 回响页触发入口（决策 6-B；75s 精简版：Act 1 + Act 2 + Act 3）
## ===========================================================================
label pattern_theatre_echo:
    $ pattern_theatre_start("echo")
    show screen pattern_theatre_echo_exit
    play sound "audio/sfx/pfx_candle_light.wav" fadein 0.3
    # ↓ [2026-10-14] echo 版 Act1 与觉醒版 Act1 等长（15.0s）却只有瞬时点烛音 ⇒
    #   补壁炉环境音（同觉醒版 Act1：ambience_fireplace，时长守恒 15.0=12+3+3）。
    #   ⛔ 不动 Act2（echo 10s vs 觉醒 25s，已减半的精简版）／Act3。
    play sound "audio/sfx/ambience_fireplace.mp3" loop volume 0.12 fadein 3.0
    show screen pattern_theatre_act1_screen
    $ renpy.pause(12.0, modal=False)
    if store._pattern_act == 99:
        jump pattern_theatre_echo_exit
    stop sound fadeout 3.0
    $ renpy.pause(3.0, modal=False)
    hide screen pattern_theatre_act1_screen
    if store._pattern_act == 99:
        jump pattern_theatre_echo_exit
    $ store._pattern_act = 2
    play sound "audio/sfx/pfx_page_flip.wav"
    show screen pattern_theatre_act2_screen
    $ renpy.pause(10.0, modal=False)
    hide screen pattern_theatre_act2_screen
    if store._pattern_act != 99:
        call pattern_theatre_act3 from _pattern_echo_after_act3
    jump pattern_theatre_echo_exit


label pattern_theatre_echo_exit:
    hide screen pattern_theatre_act1_screen
    hide screen pattern_theatre_act2_screen
    hide screen pattern_theatre_echo_exit
    return


screen pattern_theatre_echo_exit():
    zorder 110
    $ _leave_echo = [Function(_pattern_cancel_echo), Return(True)]
    key "K_ESCAPE" action _leave_echo
    textbutton "退出重演":
        xalign 0.97
        ypos 28
        padding (18, 9)
        background Solid("#211910")
        hover_background Solid("#453725")
        text_color "#f3e2bc"
        text_size 22
        text_font "fonts/SourceHanSerifSC-Regular.otf"
        action _leave_echo


## ===========================================================================
## Screen · Act 1 烛光序幕
## 简版：黑场 + 中心文字淡入（Phase 3 会加 SVG 手写 + 烛光 shader）
## ===========================================================================
screen pattern_theatre_act1_screen():
    zorder 100
    modal True

    # 黑色背景
    frame:
        xfill True
        yfill True
        background Solid("#000000")

    # 烛光呼吸光晕（中心暖光）
    add Solid("#f3e2bc"):
        xpos 0.5 xanchor 0.5
        ypos 0.5 yanchor 0.5
        xsize 1200
        ysize 1200
        at pattern_candle_glow

    frame:
        xfill True
        yfill True
        background None

        vbox:
            xpos 0.5 xanchor 0.5
            ypos 0.5 yanchor 0.5
            spacing 32

            text "苍鸦城的烛光，亮起——":
                size 28
                color "#f3e2bc"

            text "你的手帐，翻开——":
                size 24
                color "#d4c5a9"

            text "六种手记，写在同一本手帐上——":
                size 22
                color "#b8924a"


## ===========================================================================
## Screen · Act 2 编号树展开（简版：六字母列表淡入）
## ===========================================================================
screen pattern_theatre_act2_screen():
    zorder 100
    modal True

    # 背景
    frame:
        xfill True
        yfill True
        background Solid("#000000")

    # 中心标题
    text "手帐 · 排除之树":
        xpos 0.5 xanchor 0.5
        ypos 40 yanchor 0.0
        size 26
        color "#b8924a"
        bold True
        font "fonts/SourceHanSerifSC-Regular.otf"

    # 副标题
    # 🔴 2026-10-16 修（宪法 C3 零分母）：原写「六字母编号 · **十二张假设** · **一张未被编号**」
    #   ——「十二张假设」＝**暴露总数**（与宪法明禁的「共 N 层」同型；同屏说明文字 :566 已于
    #   2026-10-10 因同样理由去掉「共 10 卡」）；「一张未被编号」＝**暴露缺口量**。
    #   ⇒ 去掉计数与缺口量，保留「并非每一张都进了编号体系」这个不带数量的说法；
    #     下方 Act4 的「剩下这个，不是编号。」（:737）不依赖具体数字，语义不减。
    text "六字母编号 · 并非每一张":
        xpos 0.5 xanchor 0.5
        ypos 80 yanchor 0.0
        size 14
        color "#9d8b6f"
        italic True
        font "fonts/SourceHanSerifSC-Regular.otf"

    # 6 字母扇形辐射——F(-90) T(-30) K(30) D(90) M(150) X(210)
    for _i, _entry in enumerate(PATTERN_LETTER_POSITIONS):
        $ _letter, _lx, _ly, _codes = _entry
        # 字母（大写字母金色）
        text _letter:
            xpos _lx
            xanchor 0.5
            ypos _ly - 30
            yanchor 0.5
            size 42
            color "#b8924a"
            bold True
            font "fonts/SourceHanSerifSC-Regular.otf"

        # 编号小标签（字母下方，每个编号 22px 递进）
        for _j, _code in enumerate(_codes):
            text _code:
                xpos _lx
                xanchor 0.5
                ypos _ly + 22 + _j * 22
                yanchor 0.5
                size 15
                color "#d4c5a9"
                font "fonts/SourceHanSerifSC-Regular.otf"

    # 说明文字（底部）
    # 🔴 2026-10-10 修（宪法 C3 零分母）：原写「**共 10 卡**，每一张都是侦探在书页上排除的假设。」
    #   ——「共 N …」与宪法明令禁止的「共 N 层」**完全同型**（暴露总数／暗示缺口）。
    #   ⇒ 去掉总数，只留「每一张都是…」这个不带计数的说法，语义不减。
    text "每一张，都是侦探在书页上排除的假设。":
        xpos 0.5 xanchor 0.5
        ypos 980 yanchor 0.5
        size 14
        color "#9d8b6f"
        italic True
        font "fonts/SourceHanSerifSC-Regular.otf"


## ===========================================================================
## Screen · Act 3 排除演出（逐卡 pattern_line）
## ===========================================================================
screen pattern_theatre_act3_screen():
    zorder 100
    modal True

    # This screen owns dismissal while the semi-interactive script is waiting.
    if store.pattern_theatre_interactivity != "auto":
        key "dismiss" action Return(True)

    $ cur = store._pattern_card_idx
    $ has_cards = len(PATTERN_LINES) > 0
    $ _line = PATTERN_LINES[cur][1] if has_cards and cur < len(PATTERN_LINES) else ""
    $ _pid = PATTERN_LINES[cur][0] if has_cards and cur < len(PATTERN_LINES) else ""

    # 背景
    frame:
        xfill True
        yfill True
        background Solid("#0a0806")

    # 背景烛光呼吸（轻微暗角，用大尺寸 Solid 覆盖全屏）
    add Solid("#0a0806"):
        xsize 2000
        ysize 2000
        at pattern_candle_flicker

    # 顶部：当前 pattern_id（金色大字 + 衬线体）
    if _pid:
        text _pid:
            xpos 0.5 xanchor 0.5
            ypos 80 yanchor 0.0
            size 44
            color "#b8924a"
            bold True
            font "fonts/SourceHanSerifSC-Regular.otf"

        # 分隔线（金色横线）
        add Solid("#b8924a"):
            xpos 0.5 xanchor 0.5
            ypos 140 yanchor 0.5
            xsize 400
            ysize 1

        # 红墨水粒子飞溅（从 pattern_id 附近弹 5 个）
        add Solid("#a04030"):
            xsize 6
            ysize 6
        add Solid("#a04030"):
            xsize 5
            ysize 5
        add Solid("#c05040"):
            xsize 4
            ysize 4
        add Solid("#a04030"):
            xsize 5
            ysize 5
        add Solid("#c05040"):
            xsize 4
            ysize 4

    # 中部：pattern_line 逐字揭示——for 遍历字符，每字独立 FadeIn
    # 用 vbox 布局（换行由 xmaximum 控制），但逐字揭示需要 hbox 单行
    # 折中方案：整段用一个 text + 逐字 reveal 效果通过 xfade/mask 实现
    # 简化实现：整段 fadein + 前 5 字用金色高亮（模拟"刚写下的墨迹"）
    if _line:
        # 前半段（金色高亮——"刚写下"的墨迹）
        $ _half_len = min(5, len(_line))
        $ _head = _line[:_half_len]
        $ _tail = _line[_half_len:]
        if _head:
            text _head:
                xpos 0.5 xanchor 0.5
                ypos 200 yanchor 0.0
                size 22
                color "#d4b886"
                line_spacing 8
                font "fonts/SourceHanSerifSC-Regular.otf"
        if _tail:
            text _tail:
                xpos 0.5 xanchor 0.5
                ypos 260 yanchor 0.0
                size 22
                color "#f3e2bc"
                line_spacing 8
                font "fonts/SourceHanSerifSC-Regular.otf"

        # 「因此矛盾」标签（如果 pattern_line 含此关键词）
        # 用 fall-drop 动画模拟印章落下的效果
        if "因此矛盾" in _line:
            text "—— 因此矛盾 ——":
                xpos 0.5 xanchor 0.5
                ypos 540 yanchor 0.5
                size 18
                color "#a04030"
                bold True
                font "fonts/SourceHanSerifSC-Regular.otf"
                at pattern_stamp_drop

            # 印章落下的红墨水粒子（在标签位置弹 3 个）
            add Solid("#a04030"):
                xsize 5
                ysize 5
            add Solid("#c05040"):
                xsize 4
                ysize 4
            add Solid("#a04030"):
                xsize 5
                ysize 5

    # 底部：卡片进度指示器（11 个小圆点）
    hbox:
        xpos 0.5 xanchor 0.5
        ypos 960 yanchor 0.5
        spacing 10
        for _i in range(len(PATTERN_LINES)):
            text ("●" if _i <= cur else "○"):
                size 14
                color ("#b8924a" if _i <= cur else "#5f564a")

    # 底部说明
    text "你在书页上划掉第 " + str(cur + 1) + " 张假设":
        xpos 0.5 xanchor 0.5
        ypos 1000 yanchor 0.5
        size 12
        color "#5f564a"
        italic True
        font "fonts/SourceHanSerifSC-Regular.otf"


    if store.pattern_theatre_interactivity != "auto":
        textbutton "继续" action Return(True) xalign 0.92 yalign 0.92


## ===========================================================================
## Screen · Act 4 合页（剩一张）
## ===========================================================================
screen pattern_theatre_act4_screen():
    zorder 100
    modal True

    $ finals = store._pattern_final_card or ["P-P7"]

    frame:
        xfill True
        yfill True
        background Solid("#000000")

        vbox:
            xpos 0.5 xanchor 0.5
            ypos 0.5 yanchor 0.5
            spacing 40

            text "十二张被划掉。":
                size 24
                color "#5f564a"

            for _rid in finals:
                $ _fin_card = SOLUTION_CARDS.get(_rid, {})
                $ _pid = _fin_card.get("pattern_id", "?")
                $ _ptitle = _fin_card.get("title", "")
                text "{} — {}".format(_pid, _ptitle):
                    size 26
                    color "#f3e2bc"
                    bold True

            text "剩下这个，不是编号。":
                size 20
                color "#d4c5a9"

            text "是所有没被编号的人。":
                size 20
                color "#d4c5a9"


## ===========================================================================
## 全局入口 label（供 p15/p16/p17_anti_ending 挂载）
## ===========================================================================
label pattern_theatre_entry:
    jump pattern_theatre_act1



## ===========================================================================
## Screen · Act 3 Full Interactive（手动点节点模式）
## ===========================================================================
screen pattern_theatre_act3_full_screen():
    zorder 100
    modal True

    $ total = len(PATTERN_LINES)
    $ revealed = store._pattern_revealed
    $ selected = store._pattern_full_selected
    $ _line = PATTERN_LINES[selected][1] if selected >= 0 and selected < total else ""
    $ _pid = PATTERN_LINES[selected][0] if selected >= 0 and selected < total else ""
    $ _done = len(revealed) >= total

    # 背景
    frame:
        xfill True
        yfill True
        background Solid("#0a0806")

    # 背景烛光呼吸
    add Solid("#0a0806"):
        xsize 2000
        ysize 2000
        at pattern_candle_flicker

    # 顶部标题
    text "手帐 · 逐条点开":
        xpos 0.5 xanchor 0.5
        ypos 60 yanchor 0.0
        size 28
        color "#b8924a"
        bold True
        font "fonts/SourceHanSerifSC-Regular.otf"

    # 🔴 2026-10-11 修（宪法 C3·不暴露计数与缺口）：原文末
    #   「（已揭示 %d/%d）」是 **x/N 计数比** —— 既报总量又报缺口，属禁止清单第 1 条。
    #   改为纯现象层引导句，不出现任何计数/比例/进度。
    text "点击左侧节点，逐条揭示你的排除推理":
        xpos 0.5 xanchor 0.5
        ypos 100 yanchor 0.0
        size 14
        color "#8a7d6b"
        font "fonts/SourceHanSerifSC-Regular.otf"

    # 左侧：假设树节点列表
    frame:
        xpos 60
        ypos 160
        xsize 360
        ysize 700
        padding (12, 16)
        background Solid("#1a1410")

        vbox:
            spacing 4
            for _i in range(total):
                $ _is_revealed = _i in revealed
                $ _is_selected = _i == selected
                $ _pid_i = PATTERN_LINES[_i][0]
                $ _label = "✓ " + _pid_i if _is_revealed else "○ " + _pid_i
                $ _color = "#7fb8b8" if _is_revealed else "#d4b886"
                
                if _is_revealed:
                    frame:
                        xfill True
                        ypadding 8
                        xpadding 16
                        background Solid("#1a3a2a")
                        text _label:
                            size 16
                            color _color
                            font "fonts/SourceHanSerifSC-Regular.otf"
                            bold _is_selected
                else:
                    textbutton _label:
                        xfill True
                        ypadding 8
                        xpadding 16
                        text_size 16
                        text_font "fonts/SourceHanSerifSC-Regular.otf"
                        text_color _color
                        # 2026-10-07：原 Frame(Solid, (0,0,0,0)) 把四元组当 border，
                        #   self.left 成 tuple → imagelike min(int,tuple) 崩。0 边框 Frame
                        #   本就等同纯色底，直接用 Solid。
                        background Solid("#2a2018")
                        # 🔴 2026-10-11 修：原 `Call("pattern_theatre_full_reveal", _i)` ——
                        #   `pattern_theatre_full_reveal` 是 **python def**（本文件 :207），不是 label；
                        #   `Call` 是 label 跳转 action ⇒ 点到必崩（并且 **lint 完全不报**：实测 EXIT=0 静默）。
                        #   正确形态＝`Function(...)`（同项目既有写法：dual_opposition_ui.rpy:211 等）。
                        action Function(pattern_theatre_full_reveal, _i)

    # 右侧：当前选中卡的 pattern_line
    if _line:
        frame:
            xpos 460
            ypos 160
            xsize 700
            ysize 700
            padding (20, 24)
            background Solid("#1a1410")

            vbox:
                spacing 20
                align (0.5, 0.5)
                
                # pattern_id（金色大字）
                text _pid:
                    size 32
                    color "#b8924a"
                    bold True
                    font "fonts/SourceHanSerifSC-Regular.otf"
                
                # 分隔线
                add Solid("#b8924a"):
                    xsize 200
                    ysize 1
                
                # pattern_line（逐字高亮）
                $ _half_len = min(8, len(_line))
                $ _head = _line[:_half_len]
                $ _tail = _line[_half_len:]
                
                if _head:
                    text _head:
                        size 22
                        color "#d4b886"
                        line_spacing 8
                        font "fonts/SourceHanSerifSC-Regular.otf"
                        xsize 660
                
                if _tail:
                    text _tail:
                        size 22
                        color "#f3e2bc"
                        line_spacing 8
                        font "fonts/SourceHanSerifSC-Regular.otf"
                        xsize 660
                
                # 「因此矛盾」标签
                if "因此矛盾" in _line:
                    text "—— 因此矛盾 ——":
                        size 18
                        color "#a04030"
                        bold True
                        font "fonts/SourceHanSerifSC-Regular.otf"
                        at pattern_stamp_drop

    # 完成提示
    if _done:
        text "所有假设已揭示，进入合页……":
            xpos 0.5 xanchor 0.5
            ypos 900 yanchor 0.5
            size 20
            color "#b8924a"
            bold True
            font "fonts/SourceHanSerifSC-Regular.otf"


## ===========================================================================
