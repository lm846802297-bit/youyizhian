# ============================================================================
# systems/autosave.rpy —— N 节点前自动存档（选择点独立槽位）
# ----------------------------------------------------------------------------
# 依据：真相圣经「每个 N 节点前自动存档」（基于原作版 L648）＋
#       「选择点前自动存档：每个 N 节点前强制写入独立槽位，不依赖玩家手动存」
#       （基于原作版 L770 / 开发版 L2923）；主人 2026-09-15 拍板实施。
# 归属：engineering-lead（UI 逻辑层）。
#
# ★ 范围：主线四层 N1–N4 表决/选择节点（node_n1~node_n4 label 首行调用）。
#   密室庄 choice1/choice2 为零影响演出选择（manor v4.5 裁定），不在节点清单；
#   epilogue 的 n5_blank_reveal 为演出 label，非选择点，不接。
# ★ 独立槽位：写入 checkpoint-n1 ~ checkpoint-n4，与手动存档（"1-1"…页-槽名）
#   和引擎轮换自动存档（"auto-1"…）互不覆写——不依赖玩家手动存。
# ★ 覆写语义：同一节点每次进入都覆写本节点槽位（槽内=该节点菜单前的最新状态）。
# ★ 无声：不弹任何提示、无音效（手帐铁律 B「系统腔禁令」同源精神）。
# ★ 引擎查证（8.5.3 SDK renpy/loadsave.py）：renpy.save(slotname, extra_info=…,
#   include_screenshot=True) 为公开导出 API；renpy.force_autosave 不采用——
#   它写的是引擎轮换 auto 槽，不满足「独立槽位」要求（SDK 源码已核对）。
# ★ 读档入口：screens.rpy file_slots 读取页底部「选择点」条（仅读取页显示，
#   保存页不显示、不提供手动覆写入口）。
# ============================================================================

## 2026-09-17：选择点解锁状态（persistent，跨周目保留）
## 方案 B 改进版：二周目起显示已解锁的节点，避免初见剧透
default persistent.checkpoint_unlocked = set()

init python:

    def node_autosave(node_name):
        """N 节点入口自动存档：把当前状态写入该节点的专属独立槽位。

        node_name: "n1" ~ "n4"；槽位名 checkpoint-<node_name>。
        任何异常都吞掉并只写日志——存档失败不可阻断剧情推进。
        
        2026-09-17 新增：同时标记该节点为已解锁（persistent），
        供 screens.rpy 读取界面判断显示（二周目 + 已解锁 → 显示按钮）。
        """
        slotname = "checkpoint-" + node_name
        try:
            renpy.save(slotname, extra_info="选择点 " + node_name.upper())
            # 标记解锁（persistent 自动持久化）
            if persistent.checkpoint_unlocked is None:
                persistent.checkpoint_unlocked = set()
            persistent.checkpoint_unlocked.add(node_name)
        except Exception as e:
            print("node_autosave(%s) failed: %r" % (node_name, e))
        # 2026-09-15 待办15·裁定②：N 节点存档点即回退屏障——玩家可回退至
        # 本节点重新决策，但不能穿过 checkpoint 使槽位内容与回退状态错位。
        renpy.block_rollback()


## ----------------------------------------------------------------------------
## 章首自动存档（P1 路线图 · 2026-09-18）
## ----------------------------------------------------------------------------
## 每个章首（chapter_title_intro 返回时）静默写入独立槽位 chapter-<id>。
## 不 block_rollback（章首不是决策点，允许玩家回退到上一章）。
## 同章重复进入覆写同槽（槽内 = 该章开头最新状态）。
## 无声：不弹提示、无音效。
## ----------------------------------------------------------------------------
init python:

    _CHAPTER_SLOT_MAP = {
        "序章":   "prologue",
        "第一日": "d1",
        "第二日": "d2",
        "第三日": "d3",
        "第四日": "d4",
        "第五日": "d5",
        "第六日": "d6",
        "第七日": "d7",
        "尾声":   "epilogue",
    }
    _STORY_DAY_CHAPTER = {
        1: "第一日", 2: "第二日", 3: "第三日", 4: "第四日",
        5: "第五日", 6: "第六日", 7: "第七日",
    }

    # 章首槽按剧情先后排序（读取端「最近一章」用，⛔ 只在内部用，不显示给玩家）
    _CHAPTER_ORDER = ["prologue", "d1", "d2", "d3", "d4", "d5", "d6", "d7", "epilogue"]

    def named_resume_slot_available(slot):
        """Return whether the shortcut archive has a readable story log."""
        if not renpy.can_load(slot):
            return False
        try:
            # This screen check reads the ZIP member and checks its CRC.
            # Ren'Py validates trust and restores game state on an explicit click.
            log_data, _ = renpy.loadsave.location.load(slot)
            return bool(log_data)
        except Exception as e:
            renpy.log("[autosave] resume slot %s is unreadable: %r" % (slot, e))
            return False

    def recent_checkpoint_slot():
        """Return the most recently written, unlocked, readable decision save."""
        unlocked = getattr(persistent, "checkpoint_unlocked", None) or ()
        candidates = ["checkpoint-" + node for node in ("n4", "n3", "n2", "n1") if node in unlocked]
        best_slot = None
        best_mtime = None
        for slot in candidates:
            try:
                if not named_resume_slot_available(slot):
                    continue
                mtime = renpy.slot_mtime(slot)
                if mtime is not None and (best_mtime is None or mtime > best_mtime):
                    best_slot = slot
                    best_mtime = mtime
            except Exception as e:
                renpy.log("[autosave] recent_checkpoint_slot(%s) probe failed: %r" % (slot, e))
        return best_slot

    def recent_chapter_slot():
        """返回当前章节可用的最近章首槽；标题界面沿用全局最近章节。

        游戏中优先当前章节；旧存档没有该章首时回退到更早的章首。
        没有可读取的章首存档时返回 None。

        🔴 设计约束（宪法 C3 零分母／C1 不剧透）：本函数只回答「哪一个」，
        绝不返回数量、更不返回列表——UI 只许出现一个按钮，
        ⛔ 不得出现「共 N 章 / 第 x/N 章」这类进度表达。
        """
        _chapter = getattr(store, "current_chapter", "") or ""
        if not _chapter:
            _chapter = _STORY_DAY_CHAPTER.get(getattr(store, "saved_story_day", None), "")
        if not main_menu and _chapter in _CHAPTER_SLOT_MAP:
            _chapter_index = _CHAPTER_ORDER.index(_CHAPTER_SLOT_MAP[_chapter])
            _eligible_chapters = reversed(_CHAPTER_ORDER[:_chapter_index + 1])
        else:
            _eligible_chapters = reversed(_CHAPTER_ORDER)

        for _id in _eligible_chapters:
            _s = "chapter-" + _id
            try:
                if named_resume_slot_available(_s):
                    return _s
            except Exception as e:                              # noqa: BLE001
                renpy.log("[autosave] recent_chapter_slot(%s) 探测失败: %r" % (_s, e))
        return None

    def chapter_autosave(num):
        """章首自动存档：把当前状态写入 chapter-<id> 槽位。

        num: chapter_title_intro 的第一参数（如 "第一日"）。
        任何异常吞掉并写日志——存档失败不可阻断剧情。
        """
        _id = _CHAPTER_SLOT_MAP.get(num)
        if not _id:
            return
        slotname = "chapter-" + _id
        try:
            renpy.save(slotname, extra_info="章首 " + num)
        except Exception as e:
            # §5.5（2026-10-25）：章首存档失败同样要留痕，别只 print
            renpy.log("[autosave] chapter_autosave(%s) 失败: %r" % (num, e))
            print("chapter_autosave(%s) failed: %r" % (num, e))


## ----------------------------------------------------------------------------
## 槽位 meta 层（C-5 分层存档 · 2026-09-18）
## ----------------------------------------------------------------------------
## 保存时把当前周目+章节写入 extra_info，读档界面显示。
## persistent 层（跨周目真相）和周目层（week_count 存档变量）本就正确，
## 这里只做第三层：槽位预览信息。
## ----------------------------------------------------------------------------
init python:

    _WEEK_CN = {1: "一周目", 2: "二周目", 3: "三周目"}

    def save_with_meta(slot):
        """保存到指定槽位，附加周目+章节 meta。

        🔴 2026-10-25 修（真机探针实证，见 tools/_savefix_probe.txt）：
        `slot` 必须先归一成 **str**。screens.rpy:1672 `$ slot = i + 1` 传进来是
        **int**，而 renpy/savelocation.py:150 做 `slotname + renpy.savegame_suffix`
        ⇒ int + str **TypeError**，被本函数外层 try/except 吞掉 ⇒
        **手动存档静默失效**（实证：2026-09-18 之后无任何新手动存档落盘，
        A 臂 save_with_meta(9) 不落盘／B 臂 save_with_meta("9-9") 正常落盘）。
        内建 FileSave 吃 int 没事，是 00action_file.rpy 的 __slotname 内部做了
        str()；本项目走 Function 恰好绕过了那层归一。
        """
        slot = str(slot)
        try:
            w = store.week_count
            wk = _WEEK_CN.get(w, "第{}周".format(w))
            ch = store.current_chapter or ""
            # 周目 → _save_name（存档格由 FileSaveName 显示）；
            # 章节 → 自定义 json 键 chapter（由 get_slot_meta 读取）。两行互补不重复。
            renpy.save(slot, extra_info=wk,
                       extra_json=({"chapter": ch} if ch else None))
        except Exception as e:
            # 🔴 2026-10-25 §5.5：不再只 print（发行版里 stdout 玩家看不见、也无日志）。
            # renpy.log 写进 log.txt，玩家报「存档没反应」时能查到真实异常。
            renpy.log("[autosave] save_with_meta(%s) 首存失败: %r" % (slot, e))
            print("save_with_meta(%s) failed: %r" % (slot, e))
            # 降级：无 meta 也要存（同样已归一成 str）
            try:
                renpy.save(slot)
            except Exception as e2:
                renpy.log("[autosave] save_with_meta(%s) 降级也失败: %r" % (slot, e2))
                print("save_with_meta(%s) fallback failed: %r" % (slot, e2))

    def get_slot_meta(slot):
        """读取槽位的章节信息（save_with_meta 写入的 chapter 键），空槽返回空串。

        🔴 2026-10-25 修：原实现调 `renpy.exports.file_slot_info` —— 该函数
        **在 8.5.3 全 SDK 不存在**（全库零命中）⇒ 恒 AttributeError 被吞 ⇒
        恒返回 "" ⇒ screens.rpy:1691 那行永远空白。改用真实 API renpy.slot_json。
        """
        try:
            data = renpy.slot_json(str(slot))
            if isinstance(data, dict):
                return data.get("chapter", "") or ""
        except Exception as e:                                  # noqa: BLE001
            # §5.5：返回空串是既定契约（存档格副标题可有可无），但异常必须留痕，
            # 否则「副标题不显示」和「读档失败」在日志里长得一模一样。
            renpy.log("[autosave] get_slot_meta(%s) 读 json 失败: %r" % (slot, e))
        return ""
