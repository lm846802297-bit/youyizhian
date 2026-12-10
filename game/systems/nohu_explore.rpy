# ============================================================================
# systems/nohu_explore.rpy —— 《鸦》DLC（野户村）· 探索核心
# ----------------------------------------------------------------------------
# 出处：docs/02_系统设计/鸦DLC_野户村篇_探索玩法设计方案_20261012.md §三
#
# 职责（**只做状态与规则**，⛔ 不含任何文案、⛔ 不开屏）：
#   ① 时段推进（早 → 昼 → 黄昏 → 夜；夜之后进下一天）
#   ② 移动（相邻才可走；走一步 = 1 时段）
#   ③ 勘验消耗（勘一处 = 1 时段）
#   ④ 事件抽取（day〔**日到**〕＋time＋place＋flag ⇒ 返回待播事件 id）
#   ⑤ 幕推进（**由天数推导**：第 1/6/14/20 日 ⇒ 第一/二/三/四幕）
#   ⑥ 章段调度（**由日到触发**；数据 data/nohu_chapters.rpy）
#      ＝施工图 §4.2「章段 ＝ 一个探索时段 ＋ 事件触发点 ＋ 一次时段推进」：
#      章段收束 `nohu_chapter_close("<key>")` ⇒ 交回探索循环 ⇒ 玩家走一个时段
#      ⇒ `nohu_advance_time()` 里 `nohu_take_chapter()` 触发下一个章段。
#      ⛔ 章段优先于事件（同刻两条都命中时先演章段，收束时把该骨架事件登记已播）。
#      ⛔ 本文件不改章段文案、⛔ 不动时钟：时钟只由玩家在探索面的移动／勘验推进。
#
# 🔴 隔离铁律（本 DLC 的立身之本，判据见设计文档 §1.2 / §六）：
#   ⛔ 不调 `record_ending(层号)`、⛔ 不调 `record_ending_reached()`
#      （`systems/week.rpy:71` 会污染 `persistent.achieved_endings` ＋
#        `week_ever_reached` ⇒ 玩家面误报「〔E1〕演出说」）
#   ⛔ 不写 `persistent.e_bad_ends`、⛔ 不写 `persistent.e_rejoin_traces`
#      （那两键语义是「苍鸦城主线的失败 / 回汇足迹」，DLC 与主线无关）
#   ⛔ 不用 `add_clue()`、⛔ 不写 `store.collected`（那是主线线索袋）
#   ✅ 唯一允许写的跨周目键：`persistent.nohu_ending` / `persistent.nohu_seen`
#      / `persistent.nohu_endings_seen`（2026-11-13 主人 opt=add_key_full 加第三个，
#      ⭐ 仍只此三个，⛔ 不得再添——三键语义都是「走到过哪个独立收束」，与主线无关）
# ============================================================================
init offset = -3


# ---------------------------------------------------------------------------
# 状态（存档内；`default` 走 Ren'Py 正规通道，旧存档缺键自动补）
# ---------------------------------------------------------------------------
default nohu_act = 1                 # 当前幕（1–4）
default nohu_day = 1                 # DLC 内第几日（玩家面说「第 N 日」）
default nohu_time = "早"             # 早 / 昼 / 黄昏 / 夜
default nohu_cur_place = "village_in"    # 当前所在地点 id
default nohu_clues = []              # 已得的 N 线索（独立线索袋）
default nohu_visited = []            # 去过的地方（有序）
default nohu_flags = {}              # 剧情开关
default nohu_storehouse_locked = False   # 仓库上锁：ch17 收束置位／ch21 收束清位（照原作 L6473／L7655）
default nohu_seen_events = []        # 已播事件 id（幂等）
default nohu_pending = None          # 待播事件 id（由 take_event 置位）
default nohu_looked = []             # 已勘验的热点 "place:hotspot"
default nohu_closeup = None        # 勘验特写 lightbox：{image, caption} 或 None
default nohu_cast_seen = []           # 已播过的村民遭遇 id（幂等）
default nohu_rain = False             # 探索内是否下雨（呈现层：差分 bg ＋ 环境音共用的天气信号）
default nohu_rain_after = False       # 雨刚停、泥泞未干（呈现层：heron_pond 等地点的「雨后」差分 bg）
                                      #   触发时机＝ch10 雨戏结束后章段内置位；复位时机＝nohu_advance_time 检测到跨日
# 🔴 章段指针（施工图 §4.2）：下一个待演章段在 NOHU_CHAPTERS 的下标。
#   默认值＝**本表写就时的章数** ⇒ 改动前的旧存档（没有本键）视为「已演完既有章段」，
#   从之后新加的章继续；新周目由 `nohu_enter()` 置 1（0 号＝序＋第一章，由 nohu_main 直入）。
#   ⚠️ 加新章时必须同步改这里 —— 门禁 ⑩ 会核「本字面值 == 章段条数」。
default nohu_chapter = 26
default nohu_pending_chapter = None    # 待演章段入口 label（由 take_chapter 置位）


init python:
    NOHU_TIME_ORDER = ["早", "昼", "黄昏", "夜"]

    # ---- 时段 ----
    def nohu_time_index(t=None):
        _t = t if t is not None else getattr(store, "nohu_time", "早")
        return NOHU_TIME_ORDER.index(_t) if _t in NOHU_TIME_ORDER else 0

    def nohu_time_label():
        """玩家面时段名（⛔ 不加天数分母、⛔ 不写「1/4」）。"""
        return getattr(store, "nohu_time", "早")

    def nohu_day_label():
        """玩家面日名。⛔ 不与苍鸦城七日序混称（设计文档 §四 头注）。"""
        return "第 %d 日" % int(getattr(store, "nohu_day", 1))

    def nohu_advance_time(steps=1):
        """推进 n 个时段；跨夜即进下一天。返回推进后是否有待播事件。"""
        for _ in range(max(1, int(steps))):
            _i = nohu_time_index()
            if _i >= len(NOHU_TIME_ORDER) - 1:
                store.nohu_time = NOHU_TIME_ORDER[0]
                store.nohu_day = int(getattr(store, "nohu_day", 1)) + 1
                # 🔴 跨日复位雨后态（ch10「雨后」差分，2026-11-09）：泥泞只维持当日，
                #   次日即干——忠实原作「昨天的雨」语义（§36cb）
                store.nohu_rain_after = False
            else:
                store.nohu_time = NOHU_TIME_ORDER[_i + 1]
        nohu_sync_act()
        # 🔴 章段优先（施工图 §4.2）：这一格该演章段就先演，事件抽取让位
        #   （章段收束时会把本章演完的骨架事件登记为已播 ⇒ ⛔ 不漏、不重）
        if nohu_take_chapter():
            return True
        nohu_take_event()
        return store.nohu_pending is not None

    # ---- 剧情开关 ----
    def nohu_flag(k):
        return bool((getattr(store, "nohu_flags", None) or {}).get(k))

    def nohu_set_flag(k, v=True):
        _f = getattr(store, "nohu_flags", None)
        if _f is None:
            _f = {}
            store.nohu_flags = _f
        _f[k] = v

    # ---- 天气态（2026-11-09 探索氛围差分方案 §1.4）----
    #   探索内是否下雨（呈现层：差分 bg ＋ 环境音共用的信号）。
    #   ⛔ 不做随机下雨（会打乱「雨中看见某物」的原作因果）；
    #     只由章段按原作既有雨戏置位/复位。
    def nohu_set_rain(v):
        store.nohu_rain = bool(v)

    # 🔴 雨后态（2026-11-09 ch10「雨后」差分专项）：雨刚停、地面泥泞未干的短窗口
    #   与 nohu_rain 互斥（置 after=True 时须已 rain=False）；复位＝跨日（advance_time）
    def nohu_set_rain_after(v):
        store.nohu_rain_after = bool(v)

    # ---- 仓库上锁／开锁（2026-10-22 实装 · 启用 data/nohu_places.rpy 的 lock_key 通道）----
    def nohu_lock_storehouse():
        """仓库上锁（照原作 L6473「隔天早晨…门上挂了一道坚固的锁」）。

        调用点＝`nohu_ch17.rpy` 章段收束。置位后 `storehouse`／`attic` 不进任何节点的
        邻接表（地图上只剩「去过」的压暗图标，⛔ 无按钮＝走不过去）。
        若玩家此刻正站在仓库／阁楼（章段 ⛔ 不挪人——从哪儿进章段就回哪儿）⇒ 搬回千本家
        （本章末beat＝「我离开头仪，回到自己的房间」）；⛔ 不搬＝玩家卡死在
        「阁楼唯一邻接点被滤掉」的死节点上（storehouse 被滤 ⇒ attic 无可去之地）。
        """
        if nohu_here() in ("storehouse", "attic"):
            store.nohu_cur_place = "senbon"
        store.nohu_storehouse_locked = True

    def nohu_unlock_storehouse():
        """仓库开锁（照原作 L7655「很幸运地，门上没有上锁」）。

        调用点＝`nohu_ch21.rpy` 章段收束（其 C 段夜访仓库道别之后）。清位后
        `attic` 的 `nohu_attic_trapdoor` 通道恢复可用（终局探索面路线）。
        """
        store.nohu_storehouse_locked = False

    # ---- 移动 ----
    def nohu_can_move(pid):
        return pid in nohu_neighbors(nohu_here())

    def nohu_move_to(pid):
        """走到相邻地点：记足迹、消耗 1 时段、抽事件。返回是否成功。"""
        if not nohu_can_move(pid):
            return False
        store.nohu_cur_place = pid
        _v = getattr(store, "nohu_visited", None)
        if _v is None:
            _v = []
            store.nohu_visited = _v
        if pid not in _v:
            _v.append(pid)
        nohu_advance_time(1)
        return True

    # ---- 勘验 ----
    def nohu_looked_at(pid, hid):
        return ("%s:%s" % (pid, hid)) in (getattr(store, "nohu_looked", None) or [])

    def nohu_mark_looked(pid, hid):
        _l = getattr(store, "nohu_looked", None)
        if _l is None:
            _l = []
            store.nohu_looked = _l
        _k = "%s:%s" % (pid, hid)
        if _k not in _l:
            _l.append(_k)

    def nohu_look(pid, hs):
        """勘验一个热点：N 类收线索，ambient 只给旁白，act 交给剧本 label。

        返回 "clue" / "ambient" / "act"。**消耗 1 时段**（act 类不消耗——
        它本身要播一段演出，演出里有自己的节奏）。

        §五 门控：N 类线索未到最小发放章 → 返回 "ambient"（不标记 looked、
        不发放、不推进时段），玩家在章段推进后可再次勘验获得。
        """
        _t = str(hs.get("type", "N")).lower()
        if _t == "act":
            return "act"
        if _t == "ambient":
            nohu_mark_looked(pid, hs["id"])
            nohu_advance_time(1)
            # 2026-10-23：有特写图 ⇒ 弹 lightbox（对标主篇 flags.rpy:1309 的 ambient closeup 分支）
            if hs.get("closeup"):
                store.nohu_closeup = {"image": hs["closeup"]["image"],
                                      "caption": hs["closeup"].get("caption") or hs.get("narration", "")}
                return "closeup"
            return "ambient"
        # N 类：按硬索引读（fail-fast，⛔ 不 .get 兜底）
        _cid = hs["clue_id"]
        # §五 门控：未到发放时点 → 不标记、不发放、不推进时段
        if not nohu_clue_available(_cid):
            renpy.notify("（这里没有新的发现。）")
            return "ambient"
        nohu_mark_looked(pid, hs["id"])
        nohu_gain(_cid)
        nohu_advance_time(1)
        # 有特写图 ⇒ 交给调用方弹 lightbox（对标主篇 flags.rpy:1297）
        if hs.get("closeup"):
            store.nohu_closeup = {"image": hs["closeup"]["image"],
                                  "caption": hs["closeup"].get("caption") or hs.get("text", "")}
            return "closeup"
        return "clue"

    def nohu_close_closeup():
        """关闭鸦勘验特写 lightbox。对标主篇 close_investigation_closeup()。"""
        store.nohu_closeup = None

    # ---- 事件抽取 ----
    def nohu_event_matches(ev):
        if ev.get("act") is not None and int(getattr(store, "nohu_act", 1)) < int(ev["act"]):
            return False
        if ev.get("day") is not None:
            _d = int(ev["day"])
            _now = int(getattr(store, "nohu_day", 1))
            # 🔴 「日到」＝第 N 日**及以后**都算命中（玩家耗时 ⛔ 不推迟命案）；
            #    `day_exact` 才是「只此一天」（少数当天走访型节拍）。
            if ev.get("day_exact"):
                if _now != _d:
                    return False
            elif _now < _d:
                return False
        if ev.get("time") is not None and getattr(store, "nohu_time", "早") != ev["time"]:
            return False
        if ev.get("place") is not None and nohu_here() != ev["place"]:
            return False
        if ev.get("flag") is not None and not nohu_flag(ev["flag"]):
            return False
        return True

    def nohu_take_event():
        """找出当前条件下第一个未播过的事件 ⇒ 置 `store.nohu_pending`。"""
        _seen = getattr(store, "nohu_seen_events", None) or []
        for _ev in NOHU_EVENTS:
            if _ev["id"] in _seen:
                continue
            if nohu_event_matches(_ev):
                store.nohu_pending = _ev["id"]
                return _ev["id"]
        store.nohu_pending = None
        return None

    def nohu_mark_event_seen(eid):
        _s = getattr(store, "nohu_seen_events", None)
        if _s is None:
            _s = []
            store.nohu_seen_events = _s
        if eid not in _s:
            _s.append(eid)
        store.nohu_pending = None

    # ---- 章段调度（施工图 §4.2；数据 data/nohu_chapters.rpy）----
    def nohu_chapter_next():
        """下一个待演章段（字典）；已全部演完 ⇒ None。"""
        _i = int(getattr(store, "nohu_chapter", 0) or 0)
        _t = NOHU_CHAPTERS
        return _t[_i] if 0 <= _i < len(_t) else None

    def nohu_chapter_matches(ch):
        """章段触发判定：`day`＝「日到」（第 N 日**及以后**）＋ `time`（None＝任何时段）。

        `day=None` ⇒ 永不触发（只有 `nohu_main` 直入的序＋第一章这样写）。
        """
        _d = ch.get("day")
        if _d is None:
            return False
        if int(getattr(store, "nohu_day", 1)) < int(_d):
            return False
        _t = ch.get("time")
        if _t is not None and getattr(store, "nohu_time", None) != _t:
            return False
        return True

    def nohu_take_chapter():
        """这一格该演章段了吗 ⇒ 置 `store.nohu_pending_chapter`（入口 label）。"""
        _ch = nohu_chapter_next()
        if not _ch or not nohu_chapter_matches(_ch):
            return False
        store.nohu_pending_chapter = _ch["label"]
        return True

    def nohu_chapter_close(key):
        """章段收束：登记已演骨架事件 ⇒ 指针前进 ⇒ 交回探索循环（施工图 §4.2）。

        ⛔ 不推时段、⛔ 不抽事件：§4.2 的「一次时段推进」＝玩家在探索面的下一个动作；
           抽事件留到那一刻，避免「刚演完又被抽出来重演」。
        """
        _t = NOHU_CHAPTERS
        _i = -1
        for _k, _c in enumerate(_t):
            if _c.get("key") == key:
                _i = _k
                break
        if _i < 0:
            return False
        for _eid in (_t[_i].get("performed") or []):
            nohu_mark_event_seen(_eid)
        store.nohu_pending = None
        store.nohu_pending_chapter = None
        store.nohu_chapter = _i + 1
        return True

    # ---- 幕推进（🔴 2026-10-14 重排：由「日到」推导，⛔ 不再手动 +1）----
    def nohu_act_for_day(d):
        """第 d 日属于第几幕（读 `data/nohu_events.rpy` 的 `NOHU_ACT_DAYS`）。

        ⛔ 不在这里另写一份幕起日——两处表必同步，唯一事实源在事件表文件。
        """
        _a = 1
        for _act, _d0 in NOHU_ACT_DAYS:
            if int(d) >= int(_d0):
                _a = int(_act)
        return _a

    def nohu_sync_act():
        """把 `store.nohu_act` 对齐到当前天数；返回是否发生了推进。

        调用点＝`nohu_advance_time()` 抽事件之前 ⇒ 「日到」那一格推进时就换幕。
        """
        _a = nohu_act_for_day(int(getattr(store, "nohu_day", 1)))
        if _a != int(getattr(store, "nohu_act", 1)):
            store.nohu_act = _a
            return True
        return False

    def nohu_act_up():
        """保留旧名（旧稿三处幕收束会调它）：幕现在由天数推导，本函数只做同步。

        ⛔ 不再 `act += 1`——旧实现在「日到」语义下会把幕推过头。
        """
        nohu_sync_act()
        return store.nohu_act

    # ---- 入场 ----
    def nohu_enter():
        """从苍鸦城侧进入本 DLC：清空 DLC 自己的全部状态。

        ⛔ 只动 `nohu_*` 前缀的键（判据 35gs：命名空间隔离）。
        """
        store.nohu_act = 1
        store.nohu_day = 1
        store.nohu_time = "早"
        store.nohu_cur_place = NOHU_START
        store.nohu_clues = []
        store.nohu_visited = [NOHU_START]
        store.nohu_flags = {}
        store.nohu_storehouse_locked = False
        store.nohu_seen_events = []
        store.nohu_pending = None
        store.nohu_looked = []
        store.nohu_cast_seen = []
        # 🔴 章段指针＝1：0 号（序＋第一章）即将由 `nohu_main` 直入，⛔ 不经触发。
        store.nohu_chapter = 1
        store.nohu_pending_chapter = None
        # 天气态复位（2026-11-09 探索氛围差分方案 §1.4）：新周目从晴天开始
        store.nohu_rain = False
        store.nohu_rain_after = False

    # ---- 独立终局记账（⛔ 不占 E 层号）----
    def nohu_record_ending(eid):
        """记下 DLC 自己的结局。

        ⛔ 不调 `record_ending` / `record_ending_reached`（会污染层与周目）；
        ✅ 只写三个 DLC 专属键：`persistent.nohu_ending` / `persistent.nohu_seen`
           / `persistent.nohu_endings_seen`（2026-11-13 主人 opt=add_key_full 加）。
        ⭐ `nohu_ending`＝最后一次（覆盖）；`nohu_endings_seen`＝都到过哪些
           （跨周目追加去重，供手帐「走过岔路」回顾）。
        零分母：本函数只追加，不删；未走过的岔路永不进集合 ⇒ 回顾屏只列已触达的。
        """
        persistent.nohu_ending = eid
        persistent.nohu_seen = True
        _seen = getattr(persistent, "nohu_endings_seen", None)
        if _seen is None:
            _seen = []
        if eid not in _seen:
            _seen.append(eid)
        persistent.nohu_endings_seen = _seen

        # 2026-12-10：成就——第一次在野户村走到一段路的尽头
        try:
            unlock_achievement("nohu_first")
        except Exception:
            pass

    # ---- 村民遭遇（设计文档 §3.0.3 第 4 件；数据在 data/nohu_cast.rpy）----
    def nohu_cast_here():
        """当前（幕, 时段, 地点）上有没有未播过的遭遇 ⇒ 返回该条或 None。

        ⛔ 只在「到达」那一刻判定（分派处在剧本 nohu_loop 的 move 分支）；
        ⛔ 地图屏不得读本表（无预知提示，门禁 ⑨ 卡这条）。
        """
        _seen = getattr(store, "nohu_cast_seen", None) or []
        for _c in NOHU_CAST:
            if _c["id"] in _seen:
                continue
            if _c["act"] != store.nohu_act:
                continue
            if _c["time"] != store.nohu_time:
                continue
            if _c["place"] != store.nohu_cur_place:
                continue
            return _c
        return None

    def nohu_cast_seen_mark(eid):
        """记下播过的遭遇 id（幂等）。"""
        _s = getattr(store, "nohu_cast_seen", None)
        if _s is None:
            _s = []
            store.nohu_cast_seen = _s
        if eid not in _s:
            _s.append(eid)

    def nohu_speaker(who):
        """遭遇说话人映射（村民一律匿名，⛔ 不给名牌样式之外的东西）。"""
        return {
            "toi": store.nohu_toi,
            "matsumushi": store.nohu_matsumushi,
            "villager": store.nohu_villager,
        }.get(who, store.nohu_villager)

    # ---- P1 · 选差分 bg（2026-11-09 探索氛围差分方案 §1.2）----
    #   优先级：雨天 > 时段 > 兜底 bg 字段
    #   ⛔ 天气优先于时段：雨天是强视觉信号，盖过黄昏/夜等时段差分
    def nohu_site_bg(pid):
        """按天气+时段选出勘验屏应显示的 bg image 名。

        选图公式：
          if nohu_rain and "雨天" in bg_variants:  → bg_variants["雨天"]
          elif nohu_time in bg_variants:            → bg_variants[nohu_time]
          else:                                      → bg（兜底）
        ⛔ 不崩：pid 不存在 / bg_variants 缺失 / 键值不存在时回落到 bg 或字面量兜底。
        """
        _s = NOHU_SITES.get(pid) or {}
        _bv = _s.get("bg_variants") or {}
        if getattr(store, "nohu_rain", False) and "雨天" in _bv:
            return _bv["雨天"]
        # 🔴 雨后差分（ch10「雨后」专项，2026-11-09）：雨停后 nohu_rain=False，
        #   nohu_rain_after=True；「雨后」键未登记则自然回落时段/兜底（干净降级）
        if getattr(store, "nohu_rain_after", False) and "雨后" in _bv:
            return _bv["雨后"]
        _t = getattr(store, "nohu_time", "早")
        if _t in _bv:
            return _bv[_t]
        return _s.get("bg", "bg_nohu_village_in")

    # ---- P4 · 环境音查表（2026-11-09 探索氛围差分方案 §4.2）----
    #   季节＝秋季（nohu_ending_main.rpy:187 "这个季节的水稻已经抽穗了"）
    #   ⇒ ⛔ 全表不用 cicada；昼间村中屋外用 wind（与 audio_map.rpy 2026-11-08
    #     「秋景改风」批量订正方向一致）。
    #   归类逻辑：水边 → stream（井 → water_well）；室内 → indoor_air；
    #            夜 → night_insects；其余屋外 → wind；雨 → rain（盖过上面所有）
    NOHU_AMBIENCE_MAP = {
        # 水边
        "river":         {"kind": "water"},
        "heron_pond":    {"kind": "water"},
        # 井（单独音效）
        "old_well":      {"kind": "well"},
        "ruin_well":     {"kind": "well"},
        # 室内
        "senbon":        {"kind": "indoor"},
        "storehouse":    {"kind": "indoor"},
        "attic":         {"kind": "indoor"},
        # 村中屋外
        "village_in":    {"kind": "outdoor"},
        "road_end":      {"kind": "outdoor"},
        "backyard":      {"kind": "outdoor"},
        "ruin":          {"kind": "outdoor"},
        # 终局
        "palace":        {"kind": "outdoor"},
    }

    def nohu_ambience_for(place, time, rain):
        """返回当前场景应播的环境音名（字符串），或 None（不播）。

        优先级：雨天 > 夜 > 地点类别。
        返回 None 时调用方不调 play_ambience（接口会静默跳过 None）。
        """
        if rain:
            return "rain"
        info = NOHU_AMBIENCE_MAP.get(place)
        if info is None:
            return None
        kind = info.get("kind", "")
        if kind == "well":
            return "water_well"
        if kind == "indoor":
            return "indoor_air"
        if kind == "water":
            # 水边夜间→夜虫；白天→溪流
            if time == "夜":
                return "night_insects"
            return "stream"
        # kind == "outdoor"：
        if time in ("黄昏", "夜"):
            return "night_insects"
        return "wind"

    def nohu_play_ambience():
        """进入地点/推进时段后调一次；查表 → play_ambience（接口自带不重复播）。"""
        _place = getattr(store, "nohu_cur_place", "")
        _time = getattr(store, "nohu_time", "早")
        _rain = getattr(store, "nohu_rain", False)
        _name = nohu_ambience_for(_place, _time, _rain)
        if _name:
            play_ambience(_name)
