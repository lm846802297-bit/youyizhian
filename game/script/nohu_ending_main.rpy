# ============================================================================
# script/nohu_ending_main.rpy —— 《鸦》DLC（野户村篇）· 主脚本
# ----------------------------------------------------------------------------
# 出处：docs/02_系统设计/鸦DLC_野户村篇_探索玩法设计方案_20261012.md
# 底本：脚本/原作/鸦_麻耶雄嵩.md（⛔ 外部只读；引用行号均回原文核过）
#
# ⚠️ 文件名的选择不是随意的：`tools/check_mainline_invented_dialogue.py`
#    只扫 `script/` 下的文件，并按 `EXCL_FILE`
#    `(branch|ending|outro|epilogue|manor|rejoin|retro|_n[1-4]_|world_break)`
#    按**文件名**豁免。本 DLC 是**独立内容**（同密室庄），不是苍鸦城主线
#    ⇒ 文件名含 `ending` 使其落在豁免面内（判据 m01429：分支／结局／独立内容
#      允许自造台词；主线 ⛔ 不允许）。
#
# 🔴 四条禁写（设计文档 §1.2／§六）：
#    ⛔ `record_ending(层号)`　⛔ `record_ending_reached()`
#    ⛔ `register_rejoin_trace`　⛔ `persistent.e_bad_ends`
#    ✅ 唯一记账＝`nohu_record_ending()` → `persistent.nohu_ending/nohu_seen`
#       ＋ `persistent.nohu_endings_seen`（2026-11-13 主人 opt=add_key_full 加第三键）
#
# 🔴 揭示顺序照原作（主人 m13504「不软化」＋ m13513 自我订正「⛔ 不用『后置』」）：
#    原作哪一幕给现象，这一幕就给；原作什么时候点破，就什么时候点破。
#
# 文本纪律：⛔ 旁白不出现「结局／路线／选项」等出戏词；⛔ 不给计数；
#           ⛔ 不给情绪结论（该给现象，不给「我觉得」）；⛔ 不代玩家推理。
# ============================================================================


# ---------------------------------------------------------------------------
# 主循环
# ---------------------------------------------------------------------------
# 只有移动能安排村民遭遇，首次原地等待或勘验也会进入剧情分派。
default _nce = None

label nohu_loop:

    # 进入/回流地图屏时挂环境音（2026-11-09 探索氛围差分方案 §4.2）
    #   覆盖面：首次进入、移动返回、等一会儿返回、勘验「离开」返回、章段收束返回。
    #   接口自带同名不重复播 ⇒ 重复调用无副作用；雨天态变了（章段置位/复位）
    #   也会经这里换到/换离雨声。
    $ nohu_play_ambience()

    $ _nres = renpy.call_screen("nohu_map_screen")

    ## 🆕 2026-11-15「合上手帐」二次确认放在 nohu_leave_early 顶部（防误触整局重启）。
    ##   end 分支仍直接 jump（check_branch_nohu_leave 判据①正则：if _nres=="end": 紧接 jump），
    ##   确认在 nohu_leave_early 开头先问一次，取消则回 nohu_loop，确认才继续收束。
    ##   ⛔ 不在地图屏内用 Confirm action：Return 恒 selected ⇒ 确认屏永不弹（§14 静默失败）。
    if _nres == "end":
        jump nohu_leave_early

    if _nres == "rest":
        $ nohu_advance_time(1)
        jump nohu_after_time

    if str(_nres).startswith("move:"):
        $ nohu_move_to(str(_nres)[5:])
        # 村民遭遇：只在这一刻判定（走到对上才知道，⛔ 无预知提示）
        $ store._nce = nohu_cast_here()
        jump nohu_after_time

    if str(_nres).startswith("look:"):
        $ _npid = str(_nres)[5:]
        jump nohu_scene_loop

    jump nohu_after_time


# ---------------------------------------------------------------------------
# 勘验循环（在同一地点反复看，直到点「离开」）
# ---------------------------------------------------------------------------
# 3D 相机「是否已推近」标志：防循环每转一圈重推（见 label 内说明）。
default _nohu_cam_pushed = False

label nohu_scene_loop:

    # 勘验推近（3D Stage camera 层变换）：进来凑近看，离开归还。
    # ⛔ 只做空间氛围，⛔ 不改变任何信息投放（C1／零分母）。
    # ⚠️ 后端不支持时 vfx_camera_zoom 内部静默降级，不中断剧情。
    # 🔴 只在**首次进入**推近：本 label 是循环体（热点看完会 jump 回顶部），
    #    若无条件再调一次，每转一圈都会从起点重推 ⇒ 画面一跳一跳。
    if not store._nohu_cam_pushed:
        $ store._nohu_cam_pushed = True
        $ vfx_camera_zoom()

    $ _sres = renpy.call_screen("nohu_scene_screen", _npid)

    # 旧档可能停在还有待播剧情的勘验屏，先处理它再允许下一次勘验。
    if _sres == "leave" or store.nohu_pending or store.nohu_pending_chapter:
        jump nohu_after_time

    if str(_sres).startswith("act:"):
        # act 类热点会进别的 label/屏 —— 先归还相机，避免 3D 变换带出去影响后续演出。
        $ vfx_camera_reset()
        $ store._nohu_cam_pushed = False
        $ _alab = str(_sres)[4:]
        call expression _alab
        jump nohu_scene_loop

    # 普通热点：环境旁白或收线索
    $ _ahid = str(_sres)[4:]
    $ _ahs = nohu_find_hotspot(_npid, _ahid)
    $ _akind = nohu_look(_npid, _ahs)

    if _akind == "closeup":
        # 有特写图：弹 lightbox，关掉后回到本屏（对标主篇 closeup 流程）
        # 与 clue 同款：只报「记下了」，⛔ 不解释用途
        $ renpy.notify("（记在手帐上。）")
        call screen nohu_closeup_overlay   # 点任意处 → Return(True) 关闭后继续
    elif _akind == "clue":
        # 只报「记下了」，⛔ 不解释这条有什么用（U 类同款纪律）
        $ renpy.notify("（记在手帐上。）")
    elif _akind == "ambient":
        $ _anar = _ahs.get("narration", "")
        if _anar:
            "[_anar]"

    # 看完旁白或特写就接上本时段的剧情，避免下一次点击覆盖待播事件。
    if store.nohu_pending or store.nohu_pending_chapter:
        jump nohu_after_time
    jump nohu_scene_loop


# ---------------------------------------------------------------------------
# 时段推进之后：先看有没有待播事件
# ---------------------------------------------------------------------------
label nohu_after_time:

    # 相机兜底归还：勘验屏的任何出口（含异常路径）都必须把 3D 变换收回来，
    # 否则 perspective 会带进后续 scene/章段，整段演出都被透视影响。
    # 幂等：未推近时 reset 只是把相机摆回默认位，零副作用。
    if store._nohu_cam_pushed:
        $ vfx_camera_reset()
        $ store._nohu_cam_pushed = False

    if store.nohu_pending:
        $ _nev = store.nohu_pending
        $ nohu_mark_event_seen(_nev)
        call expression "nohu_ev_" + _nev
        jump nohu_after_time

    # 村民遭遇（剧本事件播完之后再播；⛔ 播过即清，绝不再触发）
    if store._nce:
        call nohu_encounter
    $ store._nce = None

    # 🔴 章段触发点（施工图 §4.2）：这一格该演章段 ⇒ 最后演章段。
    #   · 章段入口 label 由 `nohu_take_chapter()`（在 nohu_advance_time 内）置位
    #     ⇒ 动态派发目标可枚举：`data/nohu_chapters.rpy` 的 NOHU_CHAPTERS。
    #   · 放在村民遭遇**之后**：章段会 `jump` 走并最后由自己收束回 nohu_loop，
    #     ⇒ 若放在最前面，本格该播的遭遇（`store._nce`）就会被下一次移动覆盖掉。
    if store.nohu_pending_chapter:
        $ _nch = store.nohu_pending_chapter
        $ store.nohu_pending_chapter = None
        jump expression _nch

    jump nohu_loop


# ---------------------------------------------------------------------------
# 村民遭遇（数据 data/nohu_cast.rpy；⛔ 走过去才知道，⛔ 播过不再播）
# ---------------------------------------------------------------------------
label nohu_encounter:

    $ _nce = store._nce
    $ _nhead = _nce.get("head", "")
    if _nhead:
        "[_nhead]"
        pause 1.2
    $ _nspk = nohu_speaker(_nce["who"])
    python:
        for _nline in _nce["lines"]:
            renpy.say(_nspk, _nline)
            renpy.pause(1.0)
    $ _ntail = _nce.get("tail", "")
    if _ntail:
        "[_ntail]"
        pause 1.5
    $ nohu_cast_seen_mark(_nce["id"])
    return


# ---------------------------------------------------------------------------
# 半路离开（⛔ 不写任何主线键；只把 DLC 自己的状态留在存档里）
# ---------------------------------------------------------------------------
label nohu_leave_early:
    # 🆕 2026-11-15「合上手帐」二次确认（防误触整局重启）
    #   地图屏点一下就收束+full_restart 代价重 ⇒ 这里先问一次；取消则回探索地图不离开。
    #   C4：确认屏文案不含「结局／路线／选项／DLC」出戏词、不剧透收束性质。
    if not renpy.call_screen("nohu_map_leave_confirm"):
        jump nohu_loop
    # 🆕 2026-11-12 补成第三条独立收束（原为空壳：两句就 full_restart，无收束屏、无记账）
    #   语义：玩家中途合上手帐、沿来路走回去 ⇒ ⛔ 不写主线键、⛔ 不碰 E 层，
    #   走 DLC 自己的 nohu_record_ending（同 nohu_above/below）。
    #   C4：收束屏不出现「结局／DLC」等出戏词。
    scene black with fade
    pause 1.0
    "（我把手帐合上了。）"
    pause 1.5
    "（有些事，不是我现在能弄明白的。）"
    pause 1.5
    "（我沿着来时的路，往回走。）"
    pause 2.0
    "（村子在我身后，一点一点合上了。）"
    # ---- 二级态度选择（2026-11-15 方案①零分歧）：两档都收回本结局，C6 不判对错 ----
    menu nohu_leave_dwell:
        "（就这样回去吧。）":
            pause 1.2
            "（我没有再回头看那座村子。）"
            pause 2.2
            "（有些事情，不是站在原地多待一会儿就能弄明白的。）"
            pause 2.4
        "（在坡上再站一会儿。）":
            # 🆕 2026-11-15 真岔路：多留一日 → 独立子结局 nohu_leave_ridge
            #   （叙事席 N5／宪法席硬约束6：从晨到暮自然过渡，禁跳变）
            jump nohu_leave_ridge
    pause 2.0
    scene black with fade
    pause 1.5
    $ nohu_record_ending("nohu_leave")
    $ _nret = renpy.call_screen("nohu_ending_screen", ending_id="nohu_leave")
    $ renpy.full_restart()
    return

# ---------------------------------------------------------------------------
# 🆕 2026-11-15 半路离开·真岔路子结局：坡上驻足（ending_id = nohu_leave_ridge）
# ---------------------------------------------------------------------------
# 语义：玩家「在坡上再站一会儿」⇒ 多留了一整日，从晨到暮看着村子，天黑透前下山。
#   ⛔ 不写任何主线键、⛔ 不碰 E 层，走 DLC 自己的 nohu_record_ending（同 nohu_leave）。
#   C4：收束屏不出现「结局／路线／选项」等出戏词；C6：不判对错；C17：不代玩家推理。
#   叙事席 N5：现象只给无人称环境声，不点破「和原作结尾那次回头不一样」（守留白）。
#   现象层安全（宪法席 C7）：纯氛围观望，不改谁死／顺序／物证／到场者身份。
# ---------------------------------------------------------------------------
label nohu_leave_ridge:
    # ---- 从晨到暮自然过渡（宪法席硬约束6，禁跳变）----
    "（我没急着走。露水还没干，我把手帐又翻开了一遍。）"
    pause 1.6
    "（村里有炊烟升起来。田埂上有人挑着担子走过，没往这边看。）"
    pause 1.8
    "（日头一点点偏西。影子从脚边拉长，慢慢爬上了坡。）"
    pause 1.8
    # ---- 傍晚：环境声，无人称（叙事席 N5，不写「蝉声最后一下」的宿命修饰）----
    "（风里有一阵蝉声，不知什么时候停了。）"
    pause 1.6
    "（归鸟掠过屋顶。灯一盏一盏亮起来。）"
    pause 1.8
    "（山下的村子像退潮时留在沙滩上的贝壳，一点一点合拢。）"
    pause 2.0
    "（我在坡顶站着，露水打湿了鞋尖。）"
    pause 2.0
    "（天黑透之前，我下了山。）"
    pause 2.2
    scene black with fade
    pause 1.5
    $ nohu_record_ending("nohu_leave_ridge")
    $ _nret = renpy.call_screen("nohu_ending_screen", ending_id="nohu_leave_ridge")
    $ renpy.full_restart()
    return


# ===========================================================================
# 第一幕 · 抵达
# ===========================================================================
label nohu_main:
    $ nohu_enter()

    # ------------------------------------------------------------------
    # 🔴 2026-10-14 批 1 接线（施工图 §4.5）：本 label 原在此处内联演出
    #   「门后 → 山路 → 鸦群 → 醒来 → 头仪登场 → 村名 → jump nohu_loop」
    #   （原第 144–239 行，共 98 行）。该段已按《鸦》原作 L81–L452 逐拍扩写、
    #   保真搬迁至 `script/nohu_ch00-01.rpy` 的 `nohu_ch00_prologue`＋`nohu_ch01_arrival`：
    #   ⛔ 无内容丢失，扩写后涵盖原作序（15 拍）＋第一章（41 拍）。
    #   ⛔ 本 label 的位置与名字**不动**：`tools/check_nohu_dlc.py` ⑦ 要求
    #     `ENTRY_TARGET = "nohu_main"` 在全库定义唯一，且 `d4_branch_snow.rpy` 只 jump 它。
    #   ⛔ 也**不移交** `nohu_ev_*`／热点 act 类 label 的定义位置：同器 ⑦ 要求它们
    #     仍在本文件本体（动态派发目标可枚举）⇒ 只把「线性开幕」移交。
    #   🔴 2026-10-14 续（施工图 §4.2 实装）：开幕链已不是「一条线性链」——
    #     章段各自收束（`nohu_chapter_close`）后交回 `nohu_loop`，由 `nohu_after_time`
    #     顶上的章段分派按「日到」进入下一章（表＝`data/nohu_chapters.rpy`）。
    #     本 header 的 `jump` 只负责 0 号章段（序＋第一章）。
    # ------------------------------------------------------------------
    # 2026-12-10：《鸦》DLC 入场标题（黑场 → 「鸦」浮现；⛔ 不带任何篇名/地名，可点击跳过）
    call nohu_title_card

    jump nohu_ch00_prologue


# ===========================================================================
# 事件演出
# ===========================================================================

# ---- 第一幕 · 第 1 日（`day_exact`）：起来走动 ----
label nohu_ev_wake:
    "（我先走到村口。）"
    pause 1.2
    "（稻草屋顶挨着稻草屋顶。田里的水亮得刺眼。）"
    pause 1.5
    "（这个季节的水稻已经抽穗了。）"
    pause 1.5
    return


# ---- 第二幕 · 第 6 日：鹭之池畔的尸体（照原作 L2495–L2501；`place` 门控的细节拍）----
label nohu_ev_first_body:
    scene bg_nohu_heron_pond with dissolve
    pause 1.2
    "（池边围了几个人。）"
    pause 1.5
    "（有人躺在水边。）"
    pause 1.5
    "（是个年轻男人。我没有见过他。）"
    pause 2.0
    "（他的后脑有一处凹陷。脖子上有一圈痕。）"
    pause 1.5
    "（衣服是湿的。）"
    pause 2.0
    "（旁边的人说，人是天亮前死的。）"
    pause 2.0
    "（没有人说话。也没有人走过去。）"
    pause 2.0
    $ nohu_set_flag("saw_body")
    return


# ---- 第一幕 · 第 9 日 黄昏：出不去（照原作 L4710–L4776）----
#   ⚠️ 2026-10-15 修（第一幕时间线重排收口）：原钉 day 3 有两处不对——
#     ① 照原作揭示顺序，这段「该如何离开这座村庄」属**第十三章**（L4446–L4779），
#        钉在第 3 日＝把第十三章的内容提前泄露；
#     ② 与第十三章章段 D 段「道路尽头」撞车 ⇒ 同一条路放两遍。
#     ⇒ day 改 9、由 ch13 章段 `performed` 登记已播（⛔ 不再以事件形式重播）。
#     本 label 保留给「未走 ch13 的旧存档」兜底（幂等，seen 判定照旧）。
label nohu_ev_no_way_out:
    scene bg_nohu_road_end with dissolve
    pause 1.2
    "（我顺着坡往上走。）"
    pause 1.5
    "（灌木和树。坡上连一条小径都没有。）"
    pause 2.0
    "（回头，也是一样的坡。）"
    pause 2.0
    "（我照着记忆走了几遍。每次都停在不同的地方。）"
    pause 2.0
    "（来时的路，认不出来了。）"
    pause 2.0
    "（村里人说过，周围这四座山是神的地方，不许上去。）"
    pause 1.5
    "（不许上去——和上不去，是两回事。）"
    pause 2.0
    return


# ---- 第一幕 · 第 5 日 黄昏：薪能祭典与鸦群（照原作 L2127–L2313）----
label nohu_ev_kagura:
    scene bg_nohu_kamiyashiro_stage with fade
    pause 1.2
    "（傍晚之前，村里人都往神社去了。）"
    pause 1.5
    "（舞台搭在神社境内的后方。正面的屋檐上挂着一块木雕。）"
    pause 2.0
    "（木雕上刻着四格菱纹。绿、白、黑、黄，中间那一格是空的。）"
    pause 2.0
    "（台下坐了四五百个人，全是男人。）"
    pause 1.5
    "（女人和孩子留在家里。）"
    pause 2.0
    "（我在头仪身边坐下。）"
    pause 1.5
    "（乙骨也在人堆里。他绷着脸。）"
    pause 2.0
    "（天还没有黑透。）"
    pause 1.5
    "（有声音从山那边过来。）"
    pause 1.5
    "（不是鼓。）"
    pause 2.0
    "（是乌鸦。）"
    pause 1.5
    "（一大群。它们从山上压下来，把剩下那点天色盖住了。）"
    pause 2.0
    "（台下的人开始跑。有人喊出声。）"
    pause 1.5
    "（持统院把本殿的门关上了。）"
    pause 2.0
    "（我站在樱花树旁边，没有动。）"
    pause 1.5
    "（它们只追那些一边尖叫一边跑的人。）"
    pause 2.0
    "（头仪看着散开的人群。）"
    pause 1.5
    nohu_toi "真惨。"
    pause 1.2
    nohu_toi "恐怖才是它们的食粮。"
    pause 2.0
    $ nohu_set_flag("saw_kagura")
    return


# ---- 第一幕收束 · 第 5 日 夜 ----
# 🔴 2026-10-18 主人裁定「乙」：本拍（幕末氛围三句）已**搬入章段** ch07 末尾
#   （`YYZA/game/script/nohu_ch07.rpy`），并由 `data/nohu_chapters.rpy` 的
#   `ch07.performed` 登记为已播 ⇒ 探索循环⛔ 不再抽到它。
#   本 label 只作**兜底**：门禁 `tools/check_nohu_dlc.py:495` 要求每个事件 id 都有
#   `nohu_ev_<id>` label；旧存档若 `nohu_pending` 停在 `act1_close`，仍能安全 call 到此。
#   ⛔ 正文不再复制一份（防双事实源漂移）；`nohu_act_up()` 亦不再调用（幕由天数推导）。
label nohu_ev_act1_close:
    return


# ---- 第二幕 · 第 6 日 早：远臣的死讯（照原作 L2467–L2505）----
label nohu_ev_endo_death:
    scene bg_nohu_senbon with dissolve
    pause 1.2
    "（早上，头仪到千本家来了。）"
    pause 1.5
    "（他把我叫到一边，声音压得很低。）"
    pause 1.5
    # [立绘接线·2026-10-29] 头仪——低声通报远臣死讯
    #   表情 `_ti`（疲惫）：紧接 :311「他的表情否认了」＋夜间死亡连锁。
    show expression spr_fit_alpha("spr_nohu_toi_01_ti") as spr_toi at sprite_center
    pause 0.8
    nohu_toi "远臣昨天晚上被杀了。"
    pause 2.0
    "（我问，是乌鸦吗。）"
    pause 1.2
    "（他的表情否认了。）"
    pause 2.0
    "（我又问，是谁杀的。）"
    pause 1.2
    nohu_toi "不知道。"
    pause 2.0
    # ⭐ 2026-10-29 补挂：与 ch08:147 同一场景（远臣倒在鹭之池畔），
    #   cg_nohu_yuki_body_at_pond 归位后此处也应有画面（原文「倒在鹭之池边」与画面泥岸俯卧一致）。
    scene cg_nohu_yuki_body_at_pond with dissolve
    $ unlock_cg("cg_nohu_yuki_body_at_pond")
    pause 1.5
    "（今天早上，有人发现远臣倒在鹭之池边。）"
    pause 1.5
    "（发现他的是到池边钓鱼的老人。）"
    pause 2.0
    "（后脑被重击过。脖子上有一圈绳子的痕。）"
    pause 2.0
    "（露水把他的衣服浸透了——人是在天亮前死的。）"
    pause 2.5
    "（昨天晚上他从祭典回去之后没有回菅平家。七点半左右回到翼赞会的宿舍，之后就没有人再见过他。）"
    pause 2.5
    "（来报信的是菅平家的佣人。）"
    pause 1.5
    "（远臣是蝉子的未婚夫。）"
    pause 2.0
    nohu_toi "我们今天要去菅平家。你今天就待在家里，别出门哪。"
    pause 2.0
    "（笃郎站在廊下看着我。）"
    pause 1.5
    "（他的眼神像是这件事是我带来的一样。）"
    pause 2.0
    $ nohu_set_flag("endo_dead")
    return


# ---- 第二幕 · 第 8 日 夜：夜里的啜泣声（照原作 L2349–L2367）----
label nohu_ev_cry_night:
    scene bg_nohu_senbon with dissolve
    pause 1.2
    "（半夜醒了一次。）"
    pause 1.5
    "（有声音。很细，像是有人在哭。）"
    pause 2.0
    "（声音从千本家那头来。）"
    pause 1.5
    "（我站在院子里听了一会儿。）"
    pause 2.0
    "（声音是从柿子树后面那间仓库来的。）"
    pause 2.0
    "（过了一阵，有人影从仓库那边走回正房。）"
    pause 2.0
    "（太暗了，看不清是谁。）"
    pause 2.0
    "（声音停了。）"
    pause 2.0
    $ nohu_set_flag("heard_cry")
    return


# ---- 第二幕 · 第 9 日 昼：白天再访阁楼（照原作 L2707–L2719）----
label nohu_ev_attic_day:
    scene bg_nohu_attic with dissolve
    pause 1.2
    "（白天再来，看得清多了。）"
    pause 1.5
    "（她的脸和手是布做的。上了肉色。）"
    pause 2.0
    "（长得像这家的小姐。可是更成熟一些。）"
    pause 2.0
    "（底布是青竹色的，颜料还鲜。一整面袖子上画着红白相间的梅花。）"
    pause 2.0
    "（她不像放了很久的东西。顶多半年。）"
    pause 2.0
    "（这村里的人，衣服和房子都用最亮的颜色。）"
    pause 2.0
    return


# ---- 第二幕 · 第 13 日 早：乙骨的死讯（照原作 L5223–L5245）----
label nohu_ev_ebisu_death:
    scene bg_nohu_senbon with dissolve
    pause 1.2
    "（早上，芹槻家的使者来了。）"
    pause 1.5
    "（他说老爷想见我，要谈一件事。）"
    pause 2.0
    "（等我到了芹槻家，他坐在上座。）"
    pause 1.5
    "（他说，住在巳贺家的乙骨昨天晚上被人杀了。）"
    pause 2.5
    "（继远臣之后，又轮到乙骨。）"
    pause 2.0
    "（他说村里人都怕了，问我有没有线索。）"
    pause 2.0
    "（他停了一下。）"
    pause 1.2
    "（然后他说，昨天晚上有人在乙骨家门前看到了我。）"
    pause 2.5
    # ⛔ 注销死 flag：ebisu_dead 在 NOHU_EVENTS 中不存在（只有 ebisu_death 事件 ID），
    #   全库零外部读者，nohu_set_flag 纯死写。2026-10-17 依主人裁定注销（m05006）。
    return


# ---- 第二幕收束 · 第 13 日 夜 ----
# 🔴 2026-10-18 主人裁定「乙」：本拍已**搬入章段** ch16 末尾
#   （`YYZA/game/script/nohu_ch16.rpy`），由 `data/nohu_chapters.rpy` 的
#   `ch16.performed` 登记为已播。本 label 仅作兜底（同 `act1_close` 说明）。
label nohu_ev_act2_close:
    return


# ---- 第三幕 · 第 14 日 昼：废屋（照原作 L5447–L5459）----
label nohu_ev_ruin_found:
    scene bg_nohu_ruin with dissolve
    pause 1.2
    "（沿着河走到头，有一间单独的屋子。）"
    pause 1.5
    "（没有人住。门上的铰链随时会掉。）"
    pause 2.0
    "（推开的时候，门叫了一声。）"
    pause 1.5
    "（里头和外面不一样。）"
    pause 2.0
    "（东西摆得很整齐。地上几乎看不见灰。）"
    pause 2.0
    "（这里空了半年。）"
    pause 2.0
    return


# ---- 第三幕 · 第 19 日 早：阿啄的死讯（照原作 L7329–L7393）----
label nohu_ev_kuzuya_death:
    scene bg_nohu_senbon with dissolve
    pause 1.2
    "（今天早上，千本家的门开得很晚。）"
    pause 1.5
    "（头仪把我叫过去。他的脸色不好。）"
    pause 1.5
    nohu_toi "阿啄死了。"
    pause 2.0
    "（他昨天晚上没有回家。他哥哥找到千本家来过。）"
    pause 2.0
    "（尸体今天凌晨在镜川南边的中州上被找到的。）"
    pause 1.5
    "（那是孩子们常去钓鱼的地方。）"
    pause 2.0
    "（人是用绳子绞死的。衣服全湿了。）"
    pause 2.0
    "（身上没有被乌鸦啄过的痕迹。）"
    pause 2.5
    "（昨天傍晚，村里又飞过一次大群的乌鸦。）"
    pause 2.0
    "（除了祭典那天，这是头一次。）"
    pause 2.5
    # ⛔ 注销死 flag：kuzuya_dead 在 NOHU_EVENTS 中不存在（只有 kuzuya_death 事件 ID），
    #   全库零外部读者，nohu_set_flag 纯死写。2026-10-17 依主人裁定注销（m05006）。
    return


# ---- 第三幕收束 · 第 19 日 夜 ----
# 🔴 2026-10-18 主人裁定「乙」：本拍已**搬入章段** ch20 末尾
#   （`YYZA/game/script/nohu_ch20.rpy`），由 `data/nohu_chapters.rpy` 的
#   `ch20.performed` 登记为已播。本 label 仅作兜底（同 `act1_close` 说明）。
label nohu_ev_act3_close:
    return


# ---- 第四幕 · 第 20 日 昼：被围与夜逃（照原作 L7515–L7533、L7689）----
label nohu_ev_cornered:
    scene bg_nohu_senbon with fade
    pause 1.2
    "（从昨天下午开始，大门外面就没有安静过。）"
    pause 1.5
    "（翼赞会的人要千本家把我交出去。）"
    pause 2.0
    "（头仪没有答应。他把大门关上了。）"
    pause 2.0
    "（笃郎站在廊下。）"
    pause 1.5
    "（他说，他们不会因为头仪不肯交人就罢手。）"
    pause 2.0
    "（他又说，我是傍晚回来的。）"
    pause 2.0
    "（人要是死在傍晚，那就有可能是我下的手。）"
    pause 2.5
    "（我站在廊下听他说完。）"
    pause 1.5
    "（为什么一个十一岁的孩子会被人杀掉。）"
    pause 2.0
    "（那天夜里，我离开了千本家。）"
    pause 1.5
    "（我顺着河往南走。野长濑的废屋在河堤后面。）"
    pause 2.0
    "（村里人大多不愿意走近那间屋子。）"
    pause 2.0
    "（我在那里过了一夜。）"
    pause 2.0
    $ nohu_set_flag("cornered")
    return


# ---- 第四幕 · 第 20 日起（到达山门那一刻）：上山的门（照原作 L8555–L8579）----
label nohu_ev_palace_open:
    scene bg_nohu_palace with dissolve
    pause 1.2
    "（我沿河岸往上走。河底的石头越来越湿。）"
    pause 1.5
    "（两股水在这里碰头。我挑了偏西的那一条。）"
    pause 2.0
    "（树后头看得见一座屋子。）"
    pause 1.5
    "（它建在泉水上。）"
    pause 2.0
    "（门口没有人。）"
    pause 1.5
    "（门上刻着巨大的四格菱纹。）"
    pause 2.0
    "（推门的时候我就想到了——这里本不该有人进得来。）"
    pause 2.0
    # 「到过山门」记号：ch25 `performed=["palace_open"]` (`data/nohu_chapters.rpy:275`) 已作为该 flag 的
    #   外部读者（章段 gating，骨架事件吞掉）。2026-10-17 依主人裁定保留，无需补读者（m05006）。
    $ nohu_set_flag("palace_open")
    return


# ===========================================================================
# 交互热点（act 类）
# ===========================================================================

# ---- 仓库：陡梯 → 阁楼 ----
label nohu_storehouse_stairs:
    scene bg_nohu_attic with dissolve
    pause 1.2
    "（梯子很陡。）"
    pause 1.5
    "（阶上蒙着灰。灰面上没有脚印。）"
    pause 2.0
    "（我扶着墙上去。）"
    pause 2.0
    return


# ---- 河边：洗石与水痕（原创村景补白 · 只写现象）----
label nohu_river_washstone:
    scene bg_nohu_river with dissolve
    $ play_ambience("stream")
    pause 1.2
    "（岸边有一块平整的石头，被水冲得发亮。）"
    pause 1.5
    "（石头边上摆着一件摊开的衣物，已经半干了。）"
    pause 2.0
    "（石头背面长着一小片青苔，朝着背水那一侧。）"
    pause 2.0
    "（水声一直没停过。）"
    pause 2.0
    return


# ---- 河边：踏脚石与水尺（原创村景补白 · 只写现象）----
label nohu_river_stones:
    scene bg_nohu_river with dissolve
    $ play_ambience("stream")
    pause 1.2
    "（浅水里排着几块踏脚石，石头之间水面比别处稍暗。）"
    pause 1.5
    "（一根木桩立在水里，桩身刻着几道横线，被水泡得模糊。）"
    pause 2.0
    "（最底下一道线几乎贴着水面。）"
    pause 2.0
    return


# ---- 河边：系船的木桩（原创村景补白 · 只写现象）----
label nohu_river_stake:
    scene bg_nohu_river with dissolve
    $ play_ambience("stream")
    pause 1.2
    "（水边斜插着一根木桩，桩顶被绳子勒出一圈浅槽。）"
    pause 1.5
    "（绳子另一头松松地绕在岸边一块石头上，末端垂进水里。）"
    pause 2.0
    "（桩子周围的水面上浮着几圈细细的波纹，慢慢散开。）"
    pause 2.0
    return


# ---- 村口：道旁的旧石（原创村景补白 · 只写现象）----
label nohu_villagein_stone:
    scene bg_nohu_village_in with dissolve
    $ play_ambience("wind")
    pause 1.2
    "（田埂中间立着一块石头。）"
    pause 1.5
    "（石头半人高，被磨得圆钝，看不出原来的角。）"
    pause 2.0
    "（正面刻过字，如今只剩下几道浅槽。）"
    pause 2.0
    "（石头底下积着一小汪水。有孩子蹲在那儿玩。）"
    pause 2.0
    return


# ---- 千本家：院子与水缸（原创村景补白 · 只写现象）----
label nohu_senbon_courtyard:
    scene bg_nohu_senbon with dissolve
    $ play_ambience("cicada")
    pause 1.2
    "（绕到屋子侧面，有一小块空地。）"
    pause 1.5
    "（地上摆着一口水缸，缸沿缺了一块。）"
    pause 2.0
    "（缸里的水面离缸口不远，落着一片叶子。）"
    pause 2.0
    "（空地尽头是矮墙，墙外能望见田。）"
    pause 2.0
    return


# ---- 千本家：门楣木牌（原创村景补白 · 只写现象）----
label nohu_senbon_nameplate:
    scene bg_nohu_senbon with dissolve
    $ play_ambience("cicada")
    pause 1.2
    "（门楣上钉着一块木牌，字迹淡得快看不清。）"
    pause 1.5
    "（木牌一角翘起来，钉子松了，风一过就轻轻磕在门框上。）"
    pause 2.0
    "（门缝里黑着，凑近能闻到一股淡淡的陈灰味。）"
    pause 2.0
    return


# ---- 千本家：屋侧小棚（原创村景补白 · 只写现象）----
label nohu_senbon_shed:
    scene bg_nohu_senbon with dissolve
    $ play_ambience("cicada")
    pause 1.2
    "（屋侧搭着一间小棚，顶上苫着草席，边角卷了起来。）"
    pause 1.5
    "（棚底下堆着几件农具，柄上包着褪色的布。）"
    pause 2.0
    "（最里头倒扣着一只木桶，桶底朝外，缺了一道箍。）"
    pause 2.0
    return


# ---- 旧井：井栏与井底（原创器物补白 · 只写现象）----
label nohu_oldwell_shaft:
    scene bg_nohu_old_well with dissolve
    pause 1.2
    "（掀开木盖，井里很暗。）"
    pause 1.5
    "（井栏内侧勒着一圈绳痕，一道叠着一道。）"
    pause 2.0
    "（朝井底看下去，水面在很深的地方。看不清有多深。）"
    pause 2.0
    "（井里有一股水气。凉的。）"
    pause 2.0
    "（我把木盖重新压好。）"
    pause 1.5
    return


# ---- 废屋：水瓶与烤窑（照原作 L5505–L5507）----
label nohu_ruin_jar:
    scene bg_nohu_ruin with dissolve
    pause 1.2
    "（墙边有一个石盖，掀开是个烤窑。）"
    pause 1.5
    "（窑旁边放着一个瓶子。）"
    pause 2.0
    "（里头的水放了很久。凑近能闻到味。）"
    pause 2.0
    "（瓶口大到能装下一个人。）"
    pause 2.0
    "（我从水面抬起头。）"
    pause 1.5
    "（格子窗外面，屋檐下头，有一口井。）"
    pause 2.0
    "（上头压着木盖。）"
    pause 2.0
    return


# ---- 第四幕：宫殿内部 → 地板下的暗门 → 井底 ----
label nohu_palace_hall:
    scene bg_nohu_palace with dissolve
    $ play_bg("nohu_palace")
    pause 1.2
    "（里头比外面宽。）"
    pause 1.5
    "（墙是平的，摆设摆得很齐。地上连一粒灰都没有。）"
    pause 2.0
    "（没有住过人的痕迹。）"
    pause 2.0
    "（像一间做给人看的屋子。）"
    pause 2.0

    # ---- 四格菱纹上的血迹（照原作 L8573）----
    "（我回头看了一眼那扇门。）"
    pause 1.5
    # ⭐ 2026-10-29 补画面（零新绘·复用既有资产）：本 label 原 121 行**零 CG**，
    #   而此处原文「四格菱纹最上头那一格涂成绿色／上面有一两滴东西（眼睛那么高）」
    #   与 `cg_nohu_gate_crest`（四格菱纹木门·右上格绿·有暗色滴痕）逐字对应。
    #   该图 ch07:97／ch12:124／ch18:206 已在用、图鉴已有条目 ⇒ unlock_cg 幂等。
    #   ⚠️ 只接这一张：ch26 终局另有 14 张 CG 承担宝座／人偶／河底，
    #      ⛔ 不在本探索面支线重复，避免与正规章段抢戏（一处意象只给一次）。
    scene cg_nohu_gate_crest with dissolve
    $ unlock_cg("cg_nohu_gate_crest")
    pause 1.5
    "（四格菱纹最上头那一格涂成绿色。）"
    pause 2.0
    "（上面有一两滴东西。在眼睛那么高的位置。）"
    pause 2.0
    "（离远一点看，看不出来。）"
    pause 2.0
    # ⚠️ 必须切回本殿全景：下一段是帘幕与宝座，若停在菱纹特写上，
    #    「屋子最里面挂着一幅帘幕」就会没有画面承接。
    scene bg_nohu_palace with dissolve
    pause 1.0

    # ---- 终局：帘幕（照原作 L8709–L8771）----
    "（屋子最里面挂着一幅帘幕。）"
    pause 2.0
    "（帘幕后头有人。）"
    pause 2.0

    makkato "你终于抵达这里了。"
    pause 2.0
    "（这个声音……）"
    pause 2.0
    show expression spr_fit_alpha("spr_makkato_01_cl") as spr_makkato at sprite_center with dissolve
    pause 1.5
    "（坐在四色宝座上的，是身穿晚礼服、头戴大礼帽的麦卡托。）"
    pause 1.5
    makkato "你的推理相当不错。"
    pause 1.5
    "（他盘腿坐在宝座上，面带微笑，替我鼓掌。干燥的拍手声，空荡荡地消失在天花板上。）"
    pause 2.0
    show expression spr_fit_alpha("spr_makkato_01_sm") as spr_makkato at sprite_center
    pause 0.8
    makkato "我一直在等你拉开帘幕。像这样端端正正坐在这里，还挺累人的。"
    pause 2.0

    makkato "我叫做麦卡托。"
    pause 1.5
    "（你不是大镜吗？我问他。他摇了摇头。）"
    pause 1.5
    show expression spr_fit_alpha("spr_makkato_01_mk") as spr_makkato at sprite_center
    pause 0.8
    makkato "很遗憾，我并不是大镜，也不想成为那种东西。"
    pause 2.0

    "（帘幕后头没有别人。）"
    pause 1.5
    makkato "在这里。"
    pause 1.5
    "（他抬起拐杖，指了指右边的角落。）"
    pause 2.0
    "（那件白色的和服，被丢在角落里。腰上系着红色的腰带。）"
    pause 2.0
    "（是一具人偶。）"
    pause 2.0
    "（没有脸。）"
    pause 2.0
    "（右手只有四根指头。）"
    pause 2.5

    # ---- 诡计层：大镜真身（照原作 L8805–L8871）----
    makkato "大镜已经死了。"
    pause 2.0
    makkato "大镜是在半年前一个下雪的夜晚死的。你看到那个人偶，应该也已经发觉到真相了吧？"
    pause 2.5
    kazuki "难道……野长濑就是大镜？"
    pause 1.5
    makkato "他是自杀。"
    pause 1.5
    makkato "野长濑拿刀刺向自己之后，刻意在手上沾血，刀柄则维持干净的样子。他想藉此让别人以为他是被人杀害的。"
    pause 2.5
    makkato "野长濑的错误在于他不知道雪停之后，周围没有留下脚印。"
    pause 2.5

    # ---- 收尾：点火（照原作 L8771）----
    "（麦卡托从口袋里掏出打火机，点燃了帘幕。）"
    pause 2.0
    "（干燥的帘幕起火后，火势伴着白烟逐渐扩大。）"
    pause 2.5

    # ---- 终局收束：破伤风 → 托付（照原作 L9009–L9029）----
    makkato "你恐怕是在遭到乌鸦攻击的时候，罹患了破伤风。"
    pause 2.0
    "（他看着我右手上的绷带。）"
    pause 1.5
    kazuki "破伤风……我会死吗？"
    pause 1.5
    makkato "在这里大概已经来不及救治了。"
    pause 2.0
    kazuki "可是，我死了的话，松虫怎么办……"
    pause 2.0
    makkato "她的事就交给我吧。"
    pause 2.0
    "（麦卡托说完，轻轻摇晃着拐杖离开了。他的脚步相当轻盈。）"
    pause 2.0
    "（山上吹来含着灰烬的风。）"
    pause 2.0
    "（我朝着溪流爬去。只差一点，明明只差那么一点。）"
    # ---- 二级态度选择（2026-11-15 方案①零分歧）：两档都收回本结局，C6 不判对错 ----
    menu nohu_above_dwell:
        "（就这样爬下去。）":
            pause 1.2
            "（我用尽最后一点力气，朝溪水那边挪。）"
            pause 2.2
            "（答案已经到了嘴边，可我再也问不出来了。）"
            pause 2.4
        "（在原地再躺一会儿。）":
            pause 1.2
            "（我停在原地，仰面望着天。）"
            pause 2.2
            "（山上的风把灰烬吹过头顶。帘幕的火还在烧，隔着坡，闻得到那股焦味。）"
            pause 2.4
            "（差一点。我只差那么一点，就能问完那个答案。）"
            pause 2.4
    pause 2.0
    call nohu_final_coda

    # ---- 玩家自己收束（⛔ 系统不替他下结论）----
    $ nohu_record_ending("nohu_above")
    $ _nret = renpy.call_screen("nohu_ending_screen", ending_id="nohu_above")
    $ renpy.full_restart()
    return


# ---------------------------------------------------------------------------
# 终局共通收束（照原作 L9045–L9053；两支结局共用，⛔ 不写任何主线键）
# ---------------------------------------------------------------------------
label nohu_final_coda:
    $ play_bg("nohu_end")
    scene black with fade
    pause 1.5
    "（……让我到河里吧。）"
    pause 2.0
    "（微弱的光线，微弱的声音。乌鸦的声音。）"
    pause 2.5
    "（最后，我忽然自重力中得到解放。柔软的一层水膜包覆住我，降低炙热的体温。）"
    pause 2.5
    "（苍白的河底，有光。）"
    pause 2.5
    "（不久后，当蝴蝶的踪影消失，原本没有流水的河床中，河水开始潺潺地流动……）"
    pause 3.0
    return


# ---- 阁楼：地板上的暗门 → 竖穴 → 横穴 → 井底（照原作 L8463–L8511）----
label nohu_attic_trapdoor:
    scene bg_nohu_attic with dissolve
    pause 1.2
    "（墙角那块地板，和旁边的木纹对不齐。）"
    pause 1.5
    "（中间有一道线，成直角。）"
    pause 2.0

    menu:
        "（掀开它。）":
            pass
        "（不去碰。）":
            jump nohu_trapdoor_back

    pause 1.0
    $ play_bg("nohu_well")
    "（我把地板抬起来。底下有风。）"
    pause 2.0
    "（很凉。看不到底。）"
    pause 1.5
    "（壁上挂着绳梯。）"
    pause 2.0
    "（我抓着它下去。）"
    pause 2.0
    "（五六公尺之后，竖井转成横的。）"
    pause 2.0
    "（窄得只够一个人过。是人凿出来的。）"
    pause 2.0
    "（前面有光。）"
    pause 2.0

    scene bg_nohu_palace with dissolve
    pause 1.2
    # ---- 照原作 L8479-8499：这一拍的全部冲击力在「她不该活着」 ----
    "（洞穴深处有光。风从那边来。）"
    pause 1.5
    "（有人在下面喊一个名字。是个女人的声音。）"
    pause 2.0
    "（——帝加。）"
    pause 1.5
    "（我往前走了几步。）"
    pause 1.2
    "（一个穿白和服的年轻女人，抱着那只白兔，站在光里。）"
    pause 2.5
    "（兔子蹭了蹭她的脸。）"
    pause 2.0
    "（她抬起头。）"
    pause 1.5
    "（——松虫。）"
    pause 1.5
    "（那张脸，和仓库里那尊人偶一模一样。）"
    pause 2.0
    # [服装差分·2026-10-24] 松虫终局态立绘（抱白兔帝加）——贴合 :750 旁白「抱着那只白兔」，final 立绘自带抱兔造型
    show expression spr_fit_alpha("spr_nohu_matsumushi_final") as spr_matsu at sprite_center with dissolve
    pause 1.6

    nohu_matsumushi "你就是珂允先生吧。"
    pause 2.0
    "（她叫错了名字。）"
    pause 2.0
    "（我告诉了她我姓什么。她听完，点了点头，像是这件事并不重要。）"
    pause 2.0

    "（……你还活着。）"
    pause 2.0

    nohu_matsumushi "我在等你。父亲曾说，你一定能够带我出去。"
    pause 2.5
    "（她把手伸过来。手是凉的。）"
    pause 2.0
    "（她说，在这里待久了，血都不热了。）"
    pause 2.0
    $ nohu_gain("N13")
    $ nohu_gain("N14")
    $ renpy.notify("（记在手帐上。）")
    pause 2.0
    hide spr_matsu with dissolve
    pause 1.0

    # ---- 辨红绿（照原作 L8635–L8651）----
    scene bg_nohu_village_in with fade
    pause 1.2
    "（天亮之前，我把她带了出来。）"
    pause 2.0
    "（路过村口的时候，天刚亮。）"
    pause 1.5
    # ---- 辨红绿 CG（2026-10-14 接入；主人重出「四指版」后替换，照原作 L8635/L8641）----
    scene cg_nohu_red_green with dissolve
    pause 0.8
    "（我身上那件外套，是红的。）"
    pause 2.0
    "（我随手问了旁边一个人，这是什么颜色。）"
    pause 2.0

    nohu_villager "……不是绿色吗？"
    pause 2.5
    "（我又问了两个。）"
    pause 1.5
    "（答案一样。）"
    pause 2.5
    "（我这才想起那间屋子地板上的血。）"
    pause 2.0
    "（那是红的。）"
    pause 2.0
    "（可屋子里的人，谁也没有提过它。）"
    pause 2.5
    $ nohu_gain("N12")
    $ renpy.notify("（记在手帐上。）")
    pause 2.0

    # ---- 五年后再会（spr_nohu_matsumushi_live_kimono 挂点；2026-11-09 接线）----
    scene black with dissolve
    pause 1.5
    "（不知过了多少年。）"
    show expression spr_fit_alpha("spr_nohu_matsumushi_live_kimono") as spr_matsu at sprite_center with dissolve
    "（村口那株老梅又开了。一位穿青竹色和服、袖口绣着红白梅花的姊姊，静静立在花影下，朝我轻轻点了点头。）"
    # ---- 二级态度选择（2026-11-15 方案①零分歧）：两档都收回本结局，C6 不判对错 ----
    menu nohu_below_dwell:
        "（朝她点点头，转身离开。）":
            pause 1.2
            "（我朝她点了点头。她也没说话。）"
            pause 2.2
            "（有些重逢，不需要再问什么。）"
            pause 2.4
        "（在花影下多站一会儿。）":
            pause 1.2
            "（我没有马上走。我站在花影下，陪她一起看那株老梅。）"
            pause 2.2
            "（花瓣落下来一点，落在她袖口的红白梅花上，分不清哪是花、哪是绣的。）"
            pause 2.4
            "（然后我转身，往村口走去。）"
            pause 2.4
    pause 2.0
    hide spr_matsu with dissolve
    pause 1.0

    # ---- 终局收束（照原作 L9049–L9053；共通段）----
    call nohu_final_coda

    # ---- 收束 ----
    $ nohu_record_ending("nohu_below")
    $ _nret = renpy.call_screen("nohu_ending_screen", ending_id="nohu_below")
    $ renpy.full_restart()
    return


# ---- 暗门：选择「不去碰」----
label nohu_trapdoor_back:
    "（我把手收了回来。）"
    pause 1.5
    "（有些地板，掀开来就再也合不上了。）"
    pause 2.0
    return


# ===========================================================================
# 角色定义（本 DLC 专属；⛔ 不改 characters.rpy 的主线 21 人表）
# ===========================================================================
## 头仪：千本家的当主。说话慢、不解释、不说多余的话。
## 配色取自 art-bible 褪色褐族（年迈档），⛔ 不新建色卡条目。
define nohu_toi = Character("头仪", who_color="#8A8078", namebox_style="namebox_shiizuki", what_slow_cps=20)
## 松虫：井底那个人。⛔ 本 DLC 里她只有一个称呼，不加头衔。
define nohu_matsumushi = Character("松虫", who_color="#E8E8E8", namebox_style="namebox_mitsue", what_slow_cps=20)
## 村民：无名。⛔ 不给名字、不给名牌样式（他只是一句回答）。
define nohu_villager = Character("村民", who_color="#A8A0A8", namebox_style="namebox_sugihiko")
## 麦卡托：沿用 characters.rpy 已有的 `makkato`（⛔ 不新建同名对象——
## 该角色在本项目已属密室庄段，判据 35fy 的反向应用：有原作支撑，不是我编的）。
