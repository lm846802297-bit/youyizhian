# -*- coding: utf-8 -*-
# ============================================================================
# script/estate_map_hub.rpy —— 苍鸦城馆内地图 · 主循环与到点分派（B 方案试点）
# ----------------------------------------------------------------------------
# 入口：`script/d1_arrival.rpy` 的 `search_hub` menu 第 4 项
#       「（在园子里走走。）」`if check_week2_unlocked()` → `jump estate_map_hub`
#       ⛔ 既有三个直达项（鸦舍塔／温室／蔷薇园）**未删**：试点期保留降级路径，
#          地图屏真机若出问题，玩家仍能照旧直达。
#
# 出口：`Return("end")` → `jump search_hub`（回到原来的搜查中枢，⛔ 不改主循环）
#
# 🔴 主循环三段（2026-10-23 第 5 件套改造后）：
#   ① `estate_map_loop`  地图屏：点相邻节点移动（⛔ 不读遭遇表、⛔ 不写谁在哪）
#   ② `estate_scene_view` **地点场景**：走到就看见——底图 ＋ 在场人物立绘；
#      点立绘 → `estate_cast_talk`（有对得上的遭遇就播，否则一句旁白）；
#      「（往里头走。）」→ `estate_place_enter`（剧情段／勘验站）；
#      「（回身。）」→ 回地图。
#   ③ `estate_place_enter` 原「到点分派」四段（剧情段 → 站点 → 兜底），逻辑零变化，
#      只是从「到达即自动演」改为「玩家点了才进」。
#
# 🔴 为什么把「自动播遭遇」改成「点立绘播」（主人 m00001 的形态，不是偏好问题）：
#   自动播与「点立绘对话」是**同一件事的两种触发**，两个都在 ⇒ 点立绘时已播过，
#   点击变成死交互（玩家点了没反应＝体验缺陷）。⇒ 触发点唯一：**点立绘**。
#   判据一字未改（仍是 日 ∩ 时段 ∩ 地点 ∩ 未播），门禁 ⑫ 仍机械复算可达性；
#   改变的只有判定时机（arrive → 点击）。
#
# 🔴 到点分派为什么是「动态跳转」而不是 if 链：
#   唯一事实源＝`systems/estate_explore.rpy` 的 `ESTATE_SCENE_LABELS`（地点 → 既有 label）。
#   if 链会造出第二个事实源（35lz 双事实源禁各自漂移）。
#   ⚠️ 代价：静态跳转扫描器**看不穿** `jump expression` ⇒ 由 `tools/check_estate_map.py`
#      ⑦组逐个枚举字典值、核「目标 label 在全库存在」（同鸦 DLC 事件表动态派发的处置）。
#
# 🔴 走进去之后怎么回地图：
#   三处既有 label（`search_raven_tower`／`search_greenhouse`／`search_rose_pergola`）
#   收尾原本无条件 `jump search_hub`。本轮各加一层分流：
#       if estate_from_map: → 清标记 → jump estate_map_loop
#   ⇒ 从地图进来的回地图，从旧入口进来的照旧回 search_hub（⛔ 原路径零变化）。
#   ⛔ 这叫「回汇型 label」——**不可用 `call`**（label 内 `jump` 会离开 call 栈，
#      直接跳出到 search_hub，回不到地图）。判据：jump 型 label 不可 call。
#
# 🔴 第 4 件套（NPC 日程遭遇）／第 5 件套（地点场景屏）的分工：
#   · 数据＝`data/estate_cast.rpy`（谁·哪天·哪个时段·在哪）；规则＝`systems/estate_scene.rpy`
#   · 本文件只做**分派**；⛔ 地图屏不读 cast 表（无预知提示——走到场景里才知道）
#   · ⚠️ 可达性：一条 cast 真能触发 ⇔ 日可见性 ∩ 时段（进场重置早·走一步推进 ⇒ 场景只到昼/黄昏/夜）
#      ∩ 拓扑（沿途当天都可见）——门禁 `check_estate_map.py` ⑫ 组机械复算，⛔ 死数据即红。
# ============================================================================


label estate_map_hub:
    ## 从主线进图：落点＝门厅（`ESTATE_START`），清「来自地图」标记
    $ estate_enter_map(ESTATE_START)
    jump estate_map_loop


label estate_map_loop:
    call screen estate_map_screen()
    $ _estate_r = str(_return)
    if _estate_r == "end":
        jump search_hub
    if _estate_r.startswith("move:"):
        $ _estate_ok = estate_move_to(_estate_r.split(":", 1)[1])
        if _estate_ok:
            jump estate_scene_view
    ## ⛔ 非相邻的点走不过去（`estate_move_to` 返回 False）⇒ 停在原地，
    ##    ⛔ 不静默放行、⛔ 不报错弹窗（玩家面不该出现机制话术）
    jump estate_map_loop


label estate_map_arrive:
    ## 🔴 兼容入口：旧的「到点」语义现在落在场景屏（第 5 件套）
    ##   ⚠️ 保留本 label：⑦ 组门禁与既有调用方都按这个名字找入口，⛔ 不删名改义
    jump estate_scene_view


label estate_scene_view:
    ## 第 5 件套：到点先「看见」——底图 ＋ 在场立绘；说话由玩家点立绘发起
    ##   ⛔ 这里不写文案、不判可见性（规则在 systems/estate_scene.rpy，数据在 data/）
    call screen estate_scene_screen()
    $ _estate_rs = str(_return)
    if _estate_rs.startswith("talk:"):
        $ _estate_who = _estate_rs.split(":", 1)[1]
        call estate_cast_talk(_estate_who)
        jump estate_scene_view
    if _estate_rs == "in":
        jump estate_place_enter
    ## 其余（含 `leave`）＝回身回地图
    jump estate_map_loop


label estate_cast_talk(who):
    ## 点某个人物立绘：有**对得上**的遭遇就播它，否则给一句旁白（⛔ 不硬凑剧情）
    ##   ⛔ 现象层：不投放线索、不下结论；播完仍在原地（玩家可继续点别人／往里走）
    # 地点屏是覆盖层；关闭后若直接播台词，会露出上一幕底图且人物立绘消失。
    # 将当前地点的同源底图和在场立绘放到主场景层，保证对话仍发生在眼前地点。
    $ _estate_bg = estate_scene_bg(estate_here)
    $ _estate_cast = estate_cast_present(estate_here)
    $ _estate_slots = estate_scene_slots(len(_estate_cast))
    scene expression _estate_bg with dissolve
    python:
        for _estate_i, _estate_person in enumerate(_estate_cast):
            _estate_tag = "estate_cast_" + _estate_person["who"]
            _estate_display = estate_scene_spr(_estate_person["spr"], 800, False)
            _estate_display = Transform(
                _estate_display,
                xalign=_estate_slots[_estate_i],
                yalign=1.0,
                yoffset=-152,
            )
            renpy.show(_estate_tag, what=_estate_display, tag=_estate_tag, layer="master")
    $ _estate_entry = estate_cast_talk_entry(who)
    if _estate_entry:
        call estate_cast_play(_estate_entry)
    else:
        ## 🔴 [2026-11-15 回退重放不重掷] 闲谈旁白走 save_polish_stable：
        ##   `estate_cast_idle_line` 内部用 renpy.random.choice 随机挑一句（estate_scene.rpy），
        ##   若直接 `$ _estate_idle = estate_cast_idle_line(who)`，玩家在 `[_estate_idle]`
        ##   这条交互边界往回回退再放行，会重掷出**另一句**（官方 save_load_rollback 文档：
        ##   读档／回退回到 while/语句开头重跑，随机即被重掷）。
        ##   改走 `save_polish_stable`（save_polish.rpy）＝在 checkpoint 边界取一次值，
        ##   回退重放读回同一值，堵住「回退刷随机结果」。⭐ 这是 save_polish_stable
        ##   在本仓的**首个真实调用点**（此前仅有 docstring 示例、零调用＝死代码）。
        ##   契约：调用点须在**脚本语句边界**（此处 `$` 即是，✅ 非 screen 的 Function()），
        ##   key 带 `who` 前缀——同一 label 对不同人物各自独立记账，互不串值。
        $ _estate_idle = save_polish_stable("estate_idle_" + who,
                                             lambda: estate_cast_idle_line(who))
        if _estate_idle:
            "[_estate_idle]"
    # 移除主场景层的临时立绘；返回地点屏时由 screen 按当前状态重画。
    scene expression _estate_bg
    return


label estate_place_enter:
    ## 原「到点分派」四段（逻辑零变化，⛔ 只换了触发点：到达 → 玩家点「往里头走」）
    # 地点屏使用覆盖层；切入剧情或氛围勘验前，先把同一地点底图落到主场景层。
    $ _estate_entry_bg = estate_scene_bg(estate_here)
    scene expression _estate_entry_bg with dissolve
    ## ① 剧情段分派
    $ _estate_lbl = estate_scene_label()
    if _estate_lbl:
        $ estate_from_map = True
        jump expression _estate_lbl
    ## ② 没有剧情段的地点：先看它有没有**氛围勘验站**（`ESTATE_SITES`，纯 ambient 零线索）
    ## 🔴 通路点（门厅/走廊/礼拜堂）原本只有一行 desc「点了没反应」
    ##   ⇒ 有站点就进勘验屏自由看；`start_investigation` 在 skip 模式自动收集直返（flags:735），
    ##   且这三站 `required` 空 ⇒ 屏上无"待完成"压力，玩家想退随时退。
    $ _estate_site = estate_site_id()
    if _estate_site:
        $ _estate_desc = estate_here_desc()
        if _estate_desc:
            "[_estate_desc]"
        call play_investigation(_estate_site)
        jump estate_map_loop
    ## ③ 既无剧情段也无可看之物 ⇒ 只出该地点的所见，然后回环（⛔ 不困人、⛔ 不报错）
    ## 🔴 2026-10-23 修：原为写死台词「（门厅。楼梯就在那边。）」——走到走廊/礼拜堂也会说「门厅」＝
    ##   地名错位（真机走一圈必现）。⇒ 改为读**当前地点**的 desc（同源 ESTATE_PLACES，⛔ 不另写文案）；
    ##   desc 空则退回地点名，两者都空才用中性话（⛔ 不硬编码任何一个地名）。
    $ _estate_desc = estate_here_desc()
    if _estate_desc:
        "[_estate_desc]"
    else:
        $ _estate_nm = estate_here_name()
        if _estate_nm:
            "（[_estate_nm]。）"
        else:
            "（四下看了看。）"
    jump estate_map_loop


label estate_cast_play(cast):
    ## 播发一条 NPC 遭遇：head 旁白 → lines 台词（有 Character 才 say）→ tail 旁白 → 记幂等
    ## ⛔ 现象层：只播所见，⛔ 不下结论、⛔ 不投放线索（不 add_clue/不写 collected）
    ## ⚠️ 用 `python:` 块（同 data/nohu_cast.rpy 的播发范式）：Ren'Py 脚本层
    ##    ⛔ 不能裸写函数调用（须 `$`），且 say 语句只认字符串字面量／插值 `[var]`
    ##    ⇒ 变长台词一律走 `renpy.say()`（who=None ⇒ 旁白）。
    $ _c = cast
    $ _estate_head = _c.get("head") or ""
    if _estate_head:
        "[_estate_head]"
    python:
        _estate_spk = estate_cast_speaker(_c.get("who") or "")
        for _estate_ln in (_c.get("lines") or []):
            renpy.say(_estate_spk, _estate_ln)
    $ _estate_tail = _c.get("tail") or ""
    if _estate_tail:
        "[_estate_tail]"
    $ estate_cast_seen_mark(_c["id"])
    return
