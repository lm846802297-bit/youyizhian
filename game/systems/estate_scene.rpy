# -*- coding: utf-8 -*-
# ============================================================================
# systems/estate_scene.rpy —— 苍鸦城馆内「地点场景」规则层（探索玩法 · 第 5 件套）
# ----------------------------------------------------------------------------
# 与 `systems/estate_explore.rpy` 的分工（同 `nohu_explore` 的写法：⛔ 一层只干一件事）：
#   · `estate_explore.rpy`＝**移动与时段**（走不走得过去、一天还剩几格——那是它的事）
#   · 本文件＝**到点看见什么、能跟谁说话**（底图／在场立绘／点立绘说哪一句）
#   · `screens/estate_scene_screen.rpy`＝**只画**（⛔ 不含规则、⛔ 不含数据）
#
# 🔴 单一事实源：
#   ① 在场者＝`ESTATE_CAST` 按（当前日, 当前地点）投影 —— ⛔ 不另存第二份日程表。
#      ⇒ 新增一条遭遇自动带出立绘，⛔ 无需改本文件。
#   ② 说哪一句＝仍走 `estate_cast_here()` 那一套（日 ∩ 时段 ∩ 地点 ∩ 未播）；
#      对不上就退到 `ESTATE_CAST_IDLE` 的旁白（⛔ 不硬凑剧情）。
#   ③ 底图＝`ESTATE_SCENE_BG` ＋ `get_week2_bg()`（二周目异变同源，⛔ 抄两份）。
#
# ⛔ 现象层：本层只决定「谁站在这里／说一句什么」，⛔ 不投放线索、⛔ 不写 collected、
#   ⛔ 不判定、⛔ 不弹机制话术。
# ⛔ 零分母：在场人数、遭遇条数 ⛔ 不上屏（屏只画人影，玩家自己数得清几只）。
# ============================================================================
init offset = -3


init python:
    # ---- 底图 ----
    def estate_scene_bg(pid=None):
        """到点该铺哪张底图（二周目异变走 `get_week2_bg` 同源，⛔ 本文件另写一份变体表）。"""
        _p = pid if pid else getattr(store, "estate_here", "")
        _bg = ESTATE_SCENE_BG.get(_p or "", "")
        if not _bg:
            return "bg_hall"
        try:
            return get_week2_bg(_bg)
        except Exception:
            return _bg

    # ---- 在场者（立绘） ----
    def estate_cast_present(pid=None):
        """当前（日, 地点）在场且**有立绘**的人物 ⇒ `[{"who", "spr", "nm"}, …]`。

        · 投影源＝`ESTATE_CAST`（⛔ 第二份日程表）：同一天同一地点登记的遭遇，其 who 视作在场；
          同一人同地多条 ⇒ 只画一次（按表内顺序取第一条，⛔ 叠两个同一人）。
        · **不看时段**：时段只决定「此刻有没有那场对话」（`estate_cast_talk_entry`），
          不决定「人站不站在这里」——否则玩家会看到人凭空消失／出现。
        · 没立绘的人物（`ESTATE_CAST_SPR` 无键，如宫古）⇒ 跳过，⛔ 画占位色块。
        """
        _pid = pid if pid else getattr(store, "estate_here", "")
        _day = estate_current_day()
        _seen = set()
        _out = []
        for _c in getattr(store, "ESTATE_CAST", []):
            try:
                if int(_c.get("day", 0)) != _day:
                    continue
                if _c.get("place") != _pid:
                    continue
            except Exception:
                continue
            _who = _c.get("who") or ""
            if not _who or _who in _seen:
                continue
            _spr = ESTATE_CAST_SPR.get(_who)
            if not _spr:
                continue
            _seen.add(_who)
            _nm = ""
            try:
                _nm = getattr(estate_cast_speaker(_who), "name", "") or ""
            except Exception:
                _nm = ""
            _out.append({"who": _who, "spr": _spr, "nm": _nm})
        return _out

    def estate_scene_slots(n):
        """n 个立绘的横位（屏幕相对 0–1）：1 居中／2 分开／3 摊平／更多均分。"""
        n = max(0, int(n))
        if n <= 1:
            return [0.5]
        if n == 2:
            return [0.34, 0.66]
        if n == 3:
            return [0.22, 0.5, 0.78]
        return [0.12 + 0.76 * _i / (n - 1) for _i in range(n)]

    # ---- 此刻点他能听到哪一场 ----
    def estate_cast_talk_entry(who):
        """点这个立绘：当前（日 ∩ 时段 ∩ 地点）还有**没播过**的遭遇 ⇒ 返回该条，否则 None。

        ⭐ 与旧「走到就自动播」的差别：判定时机从 arrive 挪到**点击**（主人 m00001 的形态），
        但判据一字未改（仍是 日 ∩ 时段 ∩ 地点 ∩ 未播）。
        ⚠️ 干活口仍走 `estate_cast_here(who)`（同源，⛔ 不在这里重抄一遍四条判定，35lz）。
        """
        return estate_cast_here(who)

    def estate_cast_idle_line(who):
        """没对得上的遭遇时的一句旁白（`ESTATE_CAST_IDLE`；取不到 ⇒ 空串，屏上不硬凑）。"""
        _lines = (ESTATE_CAST_IDLE or {}).get(who) or []
        if not _lines:
            return ""
        try:
            return renpy.random.choice(_lines)
        except Exception:
            return _lines[0]

    # ---- 往里走：这个地点有没有「能进去看的东西」 ----
    def estate_scene_forward(pid=None):
        """返回 `("label", 目标段)` / `("site", 站点 id)` / `("", "")`。

        ⭐ 只报**能进**的：剧情段仍受 `ESTATE_WIRED` 白名单（`estate_scene_label` 自己卡），
        站点仍读 `ESTATE_SITES`——本函数 ⛔ 不另立第三份准入表。
        """
        _p = pid if pid else getattr(store, "estate_here", "")
        _lbl = estate_scene_label(_p)
        if _lbl:
            return ("label", _lbl)
        _sid = estate_site_id(_p)
        if _sid:
            return ("site", _sid)
        return ("", "")
