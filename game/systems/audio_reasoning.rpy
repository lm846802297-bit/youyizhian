# ============================================================================
# systems/audio_reasoning.rpy —— 听觉推理片段系统（#06）
# ----------------------------------------------------------------------------
# 归属：engineering-lead（推理剧场层）
# 依据：脚本/交互系统设计/有翼之暗_交互系统06_听觉推理片段.md
#
# ★ 核心思路：推理剧场加入音频层，玩家靠耳朵（而非眼睛）还原案发经过。
# ★ 听觉线索类型：脚步声 / 对话片段 / 物体声 / 环境音（钟声报时）
# ★ 玩法：时间轴流动 → 玩家暂停并标记声音来源 → 验证对错
# ★ 铁律：不是所有线索都视觉化，有些必须靠"听"才能获得
# init offset = -8
# ============================================================================
init offset = -8


init python:
    renpy.music.register_channel("reasoning_cue", mixer="sfx", loop=False)

    # ========================================================================
    # 数据模型
    # ========================================================================

    class AudioCue:
        """一个听觉线索事件。

        Attributes:
            cue_id: 事件ID
            time_offset: 在时间轴上的偏移（秒）
            sound_type: 声音类型（footstep / dialogue / object / ambient）
            sound_name: 音效文件名（占位，后续替换真实素材）
            description: 声音描述（给玩家看的文字说明）
            correct_room: 正确的声源位置（房间ID）
            correct_time: 正确的时间点（分钟）
            reward_flag: 正确标记后获得的 Flag
        """
        def __init__(self, cue_id, time_offset, sound_type, sound_name,
                     description, correct_room, correct_time, reward_flag=""):
            self.cue_id = cue_id
            self.time_offset = time_offset
            self.sound_type = sound_type
            self.sound_name = sound_name
            self.description = description
            self.correct_room = correct_room
            self.correct_time = correct_time
            self.reward_flag = reward_flag
            self.user_room = None  # 玩家标记的房间
            self.user_time = None  # 玩家标记的时间

        def check(self):
            """检查玩家标记是否正确。"""
            room_ok = (self.user_room == self.correct_room)
            time_ok = (self.user_time == self.correct_time)
            return room_ok and time_ok


    class AudioReasoningScene:
        """一个听觉推理场景（一段时间的回溯）。

        Attributes:
            scene_id: 场景ID
            title: 场景标题
            duration: 总时长（秒）
            cues: 听觉线索事件列表 [AudioCue]
            room_map: 房间布局描述 [{id, name, x, y}]
        """
        def __init__(self, scene_id, title, duration, cues, room_map):
            self.scene_id = scene_id
            self.title = title
            self.duration = duration
            self.cues = cues
            self.room_map = room_map
            self.current_time = 0  # 当前时间轴位置（秒）
            self.is_playing = False
            # 🔴 #6 顺走时钟：段间静止——只有 cue 在播时 current_time 才推进
            self.current_cue = None          # 正在播的 AudioCue（None＝段间静止）
            self.is_paused = False           # 玩家按「暂停」＝我要标记，冻结该时刻
            # 离散刻度：1 播放秒 = 1 游戏分钟（2:05/2:10/…/3:30），
            # 刻度集含全部 correct_time（10/25/45/60）⇒ 严格相等判定有解
            self.time_ticks = [5, 10, 15, 20, 25, 30, 40, 45, 50, 60, 70, 75, 85, 90]
            # 🔴 #6 标记三步状态存对象上（init python 与 Function(action) 两侧都能可靠读写；
            #    屏内 default+global 的写法会让 Function 拿不到屏局部 ⇒ 静默失效）
            self.marking = False             # 标记三步进行中（时钟停）
            self.mark_cue_id = None          # 待标记的 cue
            self.sel_room = None             # 玩家已选房间
            self.sel_time = None             # 玩家已选刻度

        def get_cues_at_time(self, t):
            """获取时间 t 附近的线索。

            #6 段边界：命中点向前含 3 秒宽限（cue 播完后仍可按标记）。
            cue 起点为 time_offset，本段活跃区间 = [time_offset, time_offset+2+3]。
            """
            return [c for c in self.cues if 0 <= t - c.time_offset <= 5]

        def mark_cue(self, cue_id, room, time):
            """玩家标记一个线索的位置和时间。

            🔴 #6 主人裁定（纯演出·不投手帐）：答对只推进叙事，⛔ 不把 H10-H13 写入手帐。
            四条奖励手帐全靠各自主线来源（d4:1039/d5:677/勘验屏 hs_h12/d7:1244），
            audio_reasoning 不设第二通道（避 C-10/C-3 高危面 + 双来源混乱）。
            check() 仍返回布尔，供屏侧推进叙事用（不显示对错）。
            """
            for cue in self.cues:
                if cue.cue_id == cue_id:
                    cue.user_room = room
                    cue.user_time = time
                    return cue.check()


    # 当前听觉推理场景
    current_audio_scene = None


    def _audio_seconds_to_clock(sec):
        """把播放秒折成钟点。标题写「凌晨2:00-3:30」=90 分钟=duration 90 秒，
        故 1 播放秒 = 1 游戏分钟；2:00 起。"""
        m = 120 + int(sec)
        return "{}:{:02d}".format(m // 60, m % 60)


    def _audio_advance_clock():
        """顺走时钟（屏内 timer 每秒调一次）。

        🔴 #6 段边界统一语义（修「段只走 1 tick 即卡死」缺陷）：
          current_cue ＝ 正在响/刚停的段（段窗 + 3 秒宽限 = 标记窗口）。
          · current_cue 为空：若此刻已落在某段窗内则接管它；否则时钟 +1。
          · current_cue 非空：时钟 +1；越过段窗+宽限即清空、进入段间。
          时间轴只逐秒前进（⛔ 不跳段）；「暂停」只在标记窗口内有效，
          窗口外静默（守 C-8 不给对错）；宽限过后错过即失效，保「错即失效」张力。
        """
        s = current_audio_scene
        if not s or not s.is_playing or s.is_paused or s.marking:
            return
        # 整段播完（到 duration）即停表收尾
        if s.current_time >= s.duration:
            s.is_playing = False
            s.current_cue = None
            renpy.music.stop(channel="reasoning_cue", fadeout=0.2)
            return
        c = s.current_cue
        if c is None:
            for nxt in s.cues:
                if nxt.time_offset <= s.current_time <= nxt.time_offset + 2:
                    s.current_cue = nxt
                    _audio_play_cue(nxt)   # 🔴 2026-11-07：线索真的放出来（此前只置标记、不出声）
                    return
            s.current_time += 1
        else:
            s.current_time += 1
            if s.current_time > c.time_offset + 2 + 3:
                s.current_cue = None   # 标记窗口关闭 → 段间静默
                renpy.music.stop(channel="reasoning_cue", fadeout=0.2)


    def _audio_play_cue(cue):
        """把「此刻正在响」的线索变成真的声音（2026-11-07 补）。

        🔴 修的真问题：本系统标题是「靠耳朵还原案发经过」，屏里却只显示
           `· [description]` 一行字，`sound_name` 从定义起**没有任何播放点**
           （全库 grep 只有赋值与注释）⇒ 玩法全程无声，玩家只能读字猜。
        口径：
          · 单通道（sound）：新线索自然顶掉上一条，不叠成噪音；
          · 响度走 AUDIO_LEVEL（与游戏内音效同一响度，⛔ 不另造一套）；
          · 放过即解锁音效鉴赏（同一文件、同一 id，幂等）。
        """
        try:
            p = "audio/sfx/" + cue.sound_name
            if not renpy.loadable(p):
                return
            renpy.sound.play(p, channel="reasoning_cue", relative_volume=AUDIO_LEVEL.get(p, 1.0))
            unlock_sfx_file(cue.sound_name)
        except Exception:
            pass


    def _audio_begin_mark():
        """「暂停（我要标记）」：冻结当前时刻，进入标记三步（存对象上）。

        只能标记「此刻在响或刚停（3 秒宽限）」的声音；无命中则静默返回（守 C-8 不给对错）。
        """
        s = current_audio_scene
        if not s or not s.is_playing or s.marking or not s.current_cue:
            return
        s.is_paused = True
        s.marking = True
        s.mark_cue_id = s.current_cue.cue_id
        renpy.music.set_pause(True, channel="reasoning_cue")
        s.sel_room = None
        s.sel_time = None


    def _audio_pick_room(rid):
        s = current_audio_scene
        if s and s.marking:
            s.sel_room = rid


    def _audio_pick_time(t):
        s = current_audio_scene
        if s and s.marking:
            s.sel_time = t


    def _audio_confirm_mark():
        """确认标记：room+time 齐备才投递 mark_cue（签名不变）；标记完复位、恢复走表。"""
        s = current_audio_scene
        if not s or not s.marking or not s.sel_room or s.sel_time is None:
            return
        s.mark_cue(s.mark_cue_id, s.sel_room, s.sel_time)
        _audio_cancel_mark()

    def _audio_cancel_mark():
        s = current_audio_scene
        if not s or not s.marking:
            return
        s.marking = False
        s.mark_cue_id = None
        s.sel_room = None
        s.sel_time = None
        s.is_paused = False
        renpy.music.set_pause(False, channel="reasoning_cue")

    def _audio_restart():
        """Rewind without erasing any markers already confirmed."""
        s = current_audio_scene
        if not s:
            return
        renpy.music.stop(channel="reasoning_cue", fadeout=0)
        _audio_cancel_mark()
        s.current_cue = None
        s.current_time = 0
        s.is_playing = True
        renpy.music.set_pause(False, channel="reasoning_cue")


    def hide_audio_reasoning():
        """#6 安全回收：停音源 + 清场 + 关屏。

        ⛔ 不用 Return()（overlay 里无调用方 ⇒ 永久盖屏卡死，见屏头 2026-09-18 注记）。
        hide_screen 对未显示屏为静默 no-op，重复点击安全。
        """
        global current_audio_scene
        s = current_audio_scene
        if s:
            s.is_playing = False
            s.current_cue = None
            s.marking = False
            s.is_paused = False
        current_audio_scene = None
        # 2026-11-07：线索现在真的会响 ⇒ 关屏时必须停声源，否则最后一条线索会拖到屏外。
        try:
            renpy.music.stop(channel="reasoning_cue", fadeout=0)
            renpy.music.set_pause(False, channel="reasoning_cue")
        except Exception:
            pass
        renpy.hide_screen("audio_reasoning_screen")


    def start_audio_reasoning(scene_id):
        """启动一个听觉推理场景。"""
        global current_audio_scene
        # 从预定义场景中加载
        if scene_id in AUDIO_SCENES:
            data = AUDIO_SCENES[scene_id]
            cues = [AudioCue(**c) for c in data["cues"]]
            current_audio_scene = AudioReasoningScene(
                scene_id=data["scene_id"],
                title=data["title"],
                duration=data["duration"],
                cues=cues,
                room_map=data["room_map"],
            )
            _audio_restart()
            renpy.show_screen("audio_reasoning_screen")
        else:
            renpy.error("Unknown audio scene: %s" % scene_id)


# ============================================================================
# Screen：听觉推理界面
# ============================================================================
screen audio_reasoning_screen():
    modal True
    zorder 100

    # 🔴 2026-09-18 修（卡死修复 · 由二周目礼拜堂段走查抓出）：
    #   本屏是 **show_screen 挂的 overlay**，不是 call screen。原三个按钮全是
    #   `action Return()`——在 overlay 里 Return() 返回不到任何调用方，
    #   **屏又 modal True + zorder 100 永久盖在后续对话之上，ESC 也关不掉**。
    #   表现：玩家在 d7_church:502 的听觉推理段走不下去，整段卡死。
    #   ⛔ 此前该段被 d7_church 的 R≥3 门槛 else 分支 `jump e_makkato_outro`
    #      挡在前面，持有 R<3 的玩家根本走不到 ⇒ bug 长期未暴露。
    #      修好门槛后暴露出来。**门槛本身仍要修**（见 d7_church.rpy 同日注记）。
    # ✅ 修法：ESC 可关（overlay 语义），三个按钮改为真正 Hide 本屏。
    #   ⛔ 不写"未解锁"、不提示错误——纯静默关闭，符合本作零系统腔纪律。

    key "K_ESCAPE" action Function(hide_audio_reasoning)

    # 🔴 #6 顺走时钟：每秒推进一次（段间静止，见 _audio_advance_clock）
    timer 1.0 repeat True action Function(_audio_advance_clock)


    add Solid("#1a1a1a")

    if current_audio_scene:
        # 标题
        text "🔊 听觉推理 · [current_audio_scene.title]":
            xalign 0.5
            yalign 0.05
            size 28
            color "#cdbfa0"
            bold True

        # 装饰线
        add "#b8924a" xalign 0.5 yalign 0.09 xsize 350 ysize 1

        # 时间轴
        frame:
            xalign 0.5
            yalign 0.13
            xsize 900
            ysize 60
            background "#2a2520"

            text "⏱️ [current_audio_scene.title] · [_audio_seconds_to_clock(current_audio_scene.current_time)]":
                xalign 0.5
                yalign 0.3
                size 18
                color "#8b7355"

            # #6 离散刻度时间条：标记模式下点选时间（刻度集含全部 correct_time）
            hbox:
                xalign 0.5
                yalign 0.65
                spacing 4
                for _t in current_audio_scene.time_ticks:
                    $ _tsel = (current_audio_scene.sel_time == _t)
                    $ _tselc = "#e8d9b0" if _tsel else "#7a6a4a"
                    textbutton "{0}".format(_audio_seconds_to_clock(_t)):
                        action If(current_audio_scene.marking, Function(_audio_pick_time, _t), None)
                        text_size 13
                        text_color _tselc

        # 房间平面图（#6 房间＝可点热点；room_map 的 x/y 为 600×320 帧内绝对坐标）
        frame:
            xalign 0.5
            yalign 0.26
            xsize 600
            ysize 320
            background "#2a2520"

            text "🏠 洋馆平面图" size 16 color "#6a5a40":
                xalign 0.5
                yalign 0.04

            # 标记模式下点选房间（非标记时热点静默不可点）
            for room in current_audio_scene.room_map:
                $ _rsel = (current_audio_scene.sel_room == room["id"])
                $ _rselc = "#e8d9b0" if _rsel else "#8b7355"
                textbutton room["name"]:
                    xpos (room["x"] - 60)
                    ypos (room["y"] - 18)
                    xsize 120
                    action If(current_audio_scene.marking, Function(_audio_pick_room, room["id"]), None)
                    text_size 16
                    text_color _rselc

        # 当前听到的声音
        frame:
            xalign 0.5
            yalign 0.75
            xsize 800
            ysize 120
            background "#2a2520"
            padding (15, 15, 15, 15)

            has vbox
            text "👂 你听到了：" size 18 color "#8b7355":
                xalign 0.5

            null ysize 8

            # #6 读 current_cue（正在播的段），避免把宽限内已过 cue 当成「正在听」
            $ _live = current_audio_scene.current_cue
            if _live:
                text "· [_live.description]" size 16 color "#cdbfa0":
                    id "reasoning_cue_text"
                    xalign 0.5
            else:
                text "（周围很安静……）" size 16 color "#666":
                    xalign 0.5

        # 底部按钮
        hbox:
            xalign 0.5
            yalign 0.95
            spacing 20

            # 🔧 #6 暂停＝「我要标记」：冻结当前时刻，进入标记模式（不再误关屏）
            textbutton "⏸ 暂停（我要标记）":
                action Function(_audio_begin_mark)
                sensitive bool(current_audio_scene.current_cue and not current_audio_scene.marking)
                text_color "#cdbfa0"
                text_size 18

            # 标记中：选房间 + 拖刻度后确认
            if current_audio_scene.marking:
                textbutton "✔ 确认标记":
                    action Function(_audio_confirm_mark)
                    sensitive bool(current_audio_scene.sel_room and current_audio_scene.sel_time is not None)
                    text_color "#e8d9b0"
                    text_size 18
                textbutton "取消标记":
                    action Function(_audio_cancel_mark)
                    text_color "#cdbfa0"
                    text_size 18
            else:
                textbutton "从头回溯":
                    action Function(_audio_restart)
                    text_color "#cdbfa0"
                    text_size 18

            # 🔧 结束回溯＝安全回收（停音源+清场+关屏；保 2026-09-18 卡死修复）
            textbutton "结束回溯":
                action Function(hide_audio_reasoning)
                text_color "#888"
                text_size 16


# ============================================================================
# 示例场景数据
# ============================================================================
init python:
    AUDIO_SCENES = {
        "night_of_murder": {
            "scene_id": "night_of_murder",
            "title": "案发当晚 · 凌晨2:00-3:30",
            "duration": 90,  # 90秒（实际游戏中会拉长）
            "room_map": [
                {"id": "hall", "name": "大厅", "x": 300, "y": 175},
                {"id": "study", "name": "书房", "x": 150, "y": 100},
                {"id": "corridor", "name": "走廊", "x": 300, "y": 100},
            ],
            "cues": [
                {
                    "cue_id": "c1",
                    "time_offset": 10,
                    "sound_type": "footstep",
                    "sound_name": "ambience_footsteps.wav",   # ✅ 2026-10-09 补：改用实存素材 ambience_footsteps.wav（24s 脚步环境音）。原 sfx_footsteps_stone.wav 仅 0.28s 单步声，不足以表现「从一楼上到二楼」
                    "description": "楼梯上传来缓慢的脚步声，从一楼上到二楼",
                    "correct_room": "corridor",
                    "correct_time": 10,
                    "reward_flag": "H10",
                },
                {
                    "cue_id": "c2",
                    "time_offset": 25,
                    "sound_type": "dialogue",
                    "sound_name": "dialogue_door.wav",   # ✅ 2026-10-09 定稿：IndexTTS2（C:\yyza_tts）+ 麦卡托降噪音色 voice_refs/makkato_denoised.wav 合成「你真的要这么做？」（情绪=压抑低声犹豫地质问），再经 350Hz 低通×2级联 + 音量×0.55 模拟「隔着门偷听」→ 成品 1.59s/22050Hz/单声道，频谱质心 239Hz（词听不清、仅剩语调节奏）
                    "description": "隔着门听到半截对话：「……你真的要这么做？」",
                    "correct_room": "study",
                    "correct_time": 25,
                    "reward_flag": "H11",
                },
                {
                    "cue_id": "c3",
                    "time_offset": 45,
                    "sound_type": "object",
                    "sound_name": "sfx_glass_break.wav",   # ✅ 2026-10-09 修：原名 glass_break.wav 不存在，实际文件为 sfx_glass_break.wav（见 data/audio_map.rpy:273）
                    "description": "一声清脆的玻璃破碎声",
                    "correct_room": "study",
                    "correct_time": 45,
                    "reward_flag": "H12",
                },
                {
                    "cue_id": "c4",
                    "time_offset": 60,
                    "sound_type": "ambient",
                    "sound_name": "clock_tower.wav",   # ✅ 2026-10-09 补：谜题要求「敲响三下」判凌晨3点。实存素材 sfx_church_bell.mp3 经包络检测**只有 1 响**（3.04s），故以其为素材按 1.5s 间隔拼接成三响，成品 clock_tower.wav（5.50s，击打位于 0.03/1.53/3.03s）
                    "description": "钟楼敲响了三下——凌晨3点整",
                    "correct_room": "hall",
                    "correct_time": 60,
                    "reward_flag": "H13",
                },
            ],
        },
    }
