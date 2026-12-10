# ============================================================================
# systems/hidden_contradictions.rpy —— 隐性矛盾捕捉系统
# ----------------------------------------------------------------------------
# ★ 设计目标：为细心玩家提供更深的推理体验
#   - 需要结合手帐已解锁线索才能发现
#   - 奖励：墨痕标记 + 手帐追记（深度推理）
# ★ 与 L5 重演矛盾捕捉的区别：
#   - L5：无前置，完全隐藏，时间窗口短（2.0s）
#   - 本系统：需持有线索，微光提示，时间窗口长（3.0s）
# ★ 版本：v1.0 2026-09-21
# ============================================================================

init offset = -8

init python:
    # ========================================================================
    # 数据结构
    # ========================================================================
    
    # 隐性矛盾捕捉记录（当前周目）
    if not hasattr(store, 'hidden_contradictions_caught'):
        hidden_contradictions_caught = set()
    
    # 隐性矛盾定义表
    HIDDEN_CONTRADICTIONS = {
        # ---- L3 畝傍案（3 个）----
        "L3H1": {
            "requires": ["H08", "H36", "H37"],
            "title": "山部证词的时间矛盾",
            "reward_note": "山部证词的时间矛盾：单人作案需至少 20 分钟离开楼梯——但敲击声几乎未停。这意味着要么有人替山部敲锤（不太可能），要么凶手根本不需要那么长时间（如何做到？），要么……凶手不止一人？",
            "category": "L3",
        },
        "L3H2": {
            "requires": ["H08"],
            "requires_flags": ["saw_yamabe_testimony"],  # 需看过山部证词
            "title": "静马的黑色旅行包",
            "reward_note": "静马的黑色旅行包：如果包里是白粉，为何要这么显眼地扛上楼？如果不是白粉，那白粉从何而来？包里到底装了什么？",
            "category": "L3",
        },
        "L3H3": {
            "requires": ["H06", "U11"],
            "title": "我自己的空窗期",
            "reward_note": "我自己的空窗期：连续两起案件，我都恰好在死亡推定时间内没有不在场证明。这是巧合，还是……有人在算计我？",
            "category": "L3",
        },
        
        # ---- L4 静马案（3 个）----
        "L4H1": {
            "requires": ["H09", "H31", "H41"],
            "title": "夕颜的尖叫时机",
            "reward_note": "夕颜的尖叫时机：她为何会因为「水声」就特意跑进浴室？在这栋老宅里，水龙头忘关并不罕见。她是事先知道什么，还是听到了别的声音？",
            "category": "L4",
        },
        "L4H2": {
            "requires": ["H42", "H08"],
            "title": "午夜的「畝傍」",
            "reward_note": "午夜的「畝傍」：夕颜说她在十二点后看到畝傍向静马房间走去——但畝傍早已死亡。她看到的是谁？为什么她能在昏暗中认出「侧脸」？",
            "category": "L4",
        },
        "L4H3": {
            "requires": ["H10", "H43", "R08"],
            "title": "开棺时机的巧合",
            "reward_note": "开棺时机的巧合：多侍摩的头在死后三天被切下，却直到一个月后的今天才被发现——恰好是为了推翻木更津的假说。凶手是否从一开始就在操纵整个推理过程？",
            "category": "L4",
        },
    }
    
    # 手帐追记列表（当前周目）
    if not hasattr(store, 'journal_notes'):
        journal_notes = {}
    
    # ========================================================================
    # 核心函数
    # ========================================================================
    
    def can_catch_hidden_contradiction(hc_id):
        """
        检查玩家是否满足捕捉此隐性矛盾的条件
        
        Args:
            hc_id: 矛盾点 ID（如 "L3H1"）
        
        Returns:
            bool: True=满足条件, False=不满足
        """
        if hc_id not in HIDDEN_CONTRADICTIONS:
            return False
        
        # 如果已捕捉，不再激活（幂等）
        if hc_id in hidden_contradictions_caught:
            return False
        
        hc = HIDDEN_CONTRADICTIONS[hc_id]

        # 🔴 2026-10-26 修（判据 29ey·补4 同一病根：带默认值的取值 ⇒ 解析不到就静默降级）：
        #   ① 字段名两套并存——本文件内建表用 `requires`，而
        #      `data/hidden_contradictions.rpy` 的 `define HIDDEN_CONTRADICTIONS`（init 0）
        #      会**覆盖**本文件 `init offset=-8` 里的赋值，数据表用的键是 **`required_clues`**
        #      ⇒ 旧码 `hc.get("requires", [])` 对数据表恒空 ⇒「需持有线索才能发现」的门控
        #      **形同虚设**（一条线索都没有也能捕捉）。两套键名都认。
        #   ② `week_lock` 数据里有（L4 两条 = 2），代码里**从未读过** ⇒ 二周目专属矛盾
        #      在一周目也可捕捉（剧透）。此处补周目门控，缺省 1 = 一周目即可。
        for clue_id in (hc.get("requires") or hc.get("required_clues") or []):
            if not has(clue_id):
                return False

        if int(getattr(store, "week_count", 1) or 1) < int(hc.get("week_lock") or 1):
            return False
        
        # 检查 flag 要求（如需看过某段剧情）
        for flag in hc.get("requires_flags", []):
            if not getattr(persistent, flag, False):
                return False
        
        return True
    
    # 🔴 别名函数：修复 d3_contradictions.rpy 中的命名不一致问题
    def check_hidden_contradiction_available(hc_id):
        """
        别名函数，等价于 can_catch_hidden_contradiction
        为兼容 d3_contradictions.rpy 中的调用而添加
        
        Args:
            hc_id: 矛盾点 ID（如 "L3_kisa_time"）
        
        Returns:
            bool: True=满足条件, False=不满足
        """
        return can_catch_hidden_contradiction(hc_id)
    
    def catch_hidden_contradiction(hc_id):
        """
        捕捉隐性矛盾（调用时已确认满足条件）
        
        Args:
            hc_id: 矛盾点 ID
        """
        if hc_id in hidden_contradictions_caught:
            return  # 已捕捉，幂等
        
        # 记录到当前周目
        hidden_contradictions_caught.add(hc_id)
        
        # 记录到 persistent（跨周目）
        if not hasattr(persistent, 'hidden_contradictions_caught'):
            persistent.hidden_contradictions_caught = set()
        persistent.hidden_contradictions_caught.add(hc_id)
        
        # 解锁手帐追记
        hc = HIDDEN_CONTRADICTIONS[hc_id]
        # 🔴 兼容两种字段名：reward_note（旧） 和 description（新）
        note_content = hc.get("reward_note") or hc.get("description", "")
        if note_content:
            add_journal_note(hc_id, note_content, hc.get("category", "其他"))
    
    def add_journal_note(note_id, content, category="其他"):
        """
        添加手帐追记（深度推理）
        
        Args:
            note_id: 追记 ID（通常与矛盾点 ID 一致）
            content: 追记内容
            category: 分类（L3/L4/L5 等）
        """
        if note_id in journal_notes:
            return  # 已存在，幂等
        
        journal_notes[note_id] = {
            "content": content,
            "category": category,
            "timestamp": renpy.get_game_runtime(),  # 游戏内运行时间
        }
        
        # 记录到 persistent
        if not hasattr(persistent, 'journal_notes'):
            persistent.journal_notes = {}
        persistent.journal_notes[note_id] = journal_notes[note_id]
        
        # 显示通知
        renpy.notify("手帐已更新（深度推理）")
    
    def get_hidden_contradictions_by_category(category):
        """
        获取指定分类的所有已捕捉矛盾
        
        Args:
            category: 分类（如 "L3"）
        
        Returns:
            list: 矛盾点 ID 列表
        """
        result = []
        for hc_id in hidden_contradictions_caught:
            if HIDDEN_CONTRADICTIONS.get(hc_id, {}).get("category") == category:
                result.append(hc_id)
        return sorted(result)
    
    def get_hidden_contradictions_count():
        """获取已捕捉的隐性矛盾总数"""
        return len(hidden_contradictions_caught)
    
    def get_hidden_contradictions_total():
        """获取所有隐性矛盾总数"""
        return len(HIDDEN_CONTRADICTIONS)


# ============================================================================
# Transform：视觉提示动画
# ============================================================================

# 🔴 补全缺失的 transform 和 image 定义
image contradiction_hint_edge:
    # 使用简单的纯色边框作为视觉提示
    # 真实项目中应替换为美术资产
    Solid("#FF6B3580", xysize=(1920, 10))  # 顶部橙色边框
    xalign 0.5
    yalign 0.0

transform contradiction_edge_flicker:
    # 微光闪烁效果：淡入 → 保持 → 淡出
    alpha 0.0
    linear 0.2 alpha 0.8
    pause 0.2
    linear 0.2 alpha 0.0


# ============================================================================
# Screen：隐性矛盾捕捉界面
# ============================================================================
#
# 🔴 现行状态（2026-10-29 勘察登记）：**未启用、无外部入口**。
#   本屏＋下方 `label try_catch_hidden_contradiction` 构成一条**自洽但断裂**的链：
#     屏 `:231` ← 只被同文件 `label try_catch_hidden_contradiction`（`:280`）内的
#     `call screen`（`:306`）调用；而该 label **全库无任何 jump/call**（唯一的
#     `try_catch_hidden_contradiction("L3H1")` 出现在它自己的 docstring 注释里，非真调用）。
#   ⇒ 玩家永远走不到这条限时捕捉。
#
# ✅ 玩家实际用的是**另一条路**（本文件同一个矛盾数据表）：剧本 `menu` 选项即时判定 ——
#   `script/d3_contradictions.rpy:30／74／117`、`d4_contradictions.rpy:32／98`、
#   `d4_sizuma.rpy:1144`（共 6 处，经 `d3_amine.rpy:1277/1280/1283` 等 call 进入）
#   → `catch_hidden_contradiction(hc_id)`（`:131`）。**那条路是活的、正在用。**
#
# ⛔ 处置：**保留不删**（与 `cross_line_pollution.rpy` / `elimination_matrix.rpy` /
#   `keyword_mystery_match.rpy` 同款「未启用、无入口」登记口径；归档 §一百七十 保留·禁止删除）。
# ⛔ 接入口前须知：
#   ① `timer` 能力在 8.5.3 上可用且**回滚安全**（`TimerState` 继承 `AlwaysRollback`，
#      回滚后重新计时、不误触发——2026-10-29 引擎源码＋真机双证）；但**读档**路径未测，
#      接入口时⛔ 不要跨越可存档点。
#   ② 本屏**无任何正确答案反馈**——超时时 `_last_hc_result="timeout"` 且不发放线索，
#      与"零分母／系统不代劳"同向；接入口时须沿用，⛔ 不得改成"答错扣分"。
#   ③ 若决定接线：入口应落在 `d3_contradictions` 的同一批矛盾点上（把 menu 换成限时屏），
#      ⛔ 不要新造矛盾点——数据表 `HIDDEN_CONTRADICTIONS` 已是唯一事实源。

screen hidden_contradiction_catch(hc_id, duration=3.0):
    """
    隐性矛盾捕捉 screen
    
    Args:
        hc_id: 矛盾点 ID
        duration: 捕捉窗口时长（秒）
    
    Returns:
        "caught": 玩家点击捕捉
        "timeout": 超时未捕捉
        "not_ready": 不满足条件（不应该调用到这里）
    """
    zorder 90
    
    # 检查是否满足条件
    if can_catch_hidden_contradiction(hc_id):
        # 设置超时
        timer duration action Return("timeout")
        
        # 点击任意位置捕捉
        key "mousedown_1" action Return("caught")
        
        # 微光提示（区别于 L5 完全隐藏）
        frame:
            xalign 0.5
            yalign 0.92
            padding (20, 10)
            background "#00000080"
            
            text "（某处似乎有些不对劲……点击捕捉）":
                size 22
                color "#d4af37"
                italic True
                # 微光闪烁效果
                at transform:
                    alpha 0.6
                    linear 0.8 alpha 1.0
                    linear 0.8 alpha 0.6
                    repeat
    else:
        # 不满足条件时，直接返回（理论上不应该调用到这里）
        timer 0.1 action Return("not_ready")


# ============================================================================
# 便捷函数：在剧本中调用
# ============================================================================

label try_catch_hidden_contradiction(hc_id, duration=3.0):
    """
    尝试捕捉隐性矛盾的便捷 label
    
    用法：
        call try_catch_hidden_contradiction("L3H1")
    
    Returns:
        无返回值，但会设置 _last_hc_result 变量：
        - "caught": 成功捕捉
        - "timeout": 超时未捕捉
        - "not_ready": 不满足条件
        - "already_caught": 已捕捉过
    """
    
    # 检查是否已捕捉
    if hc_id in hidden_contradictions_caught:
        $ _last_hc_result = "already_caught"
        return
    
    # 检查是否满足条件
    if not can_catch_hidden_contradiction(hc_id):
        $ _last_hc_result = "not_ready"
        return
    
    # 调用捕捉 screen
    call screen hidden_contradiction_catch(hc_id, duration)
    $ _last_hc_result = _return
    
    # 如果捕捉成功，记录
    if _return == "caught":
        $ catch_hidden_contradiction(hc_id)
    
    return


# ============================================================================
# 初始化：从 persistent 恢复数据
# ============================================================================

init python:
    # 周目开始时，从 persistent 恢复已捕捉的矛盾
    # ⚠ 2026-09-21 修复：persistent 惰性属性 may 返回 None → hasattr 为真但 .copy() 崩
    _hc = getattr(persistent, 'hidden_contradictions_caught', None)
    if _hc:
        hidden_contradictions_caught = _hc.copy()
    
    # 恢复手帐追记
    _jn = getattr(persistent, 'journal_notes', None)
    if _jn:
        journal_notes = _jn.copy()
