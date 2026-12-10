# ============================================================
# data/clue_links.rpy —— 手帐自由关联系统 · 数据层
# P5 Feature · 2026-10-04
# ============================================================
# 功能：玩家手动建立线索之间的关联（A → B），纯展示，不影响判定
#   · 关联类型：因果/对比/补充/疑问
#   · 仅存储，不计入推理链判定（零分母，不阻塞）
#   · persistent 跨存档保留
#
# 依据：《奥伯拉丁的回归》跨场景线索交叉借鉴（2026-10-04）
#   Obra Dinn 核心设计：玩家是唯一索引者，信息打散在各场景
#   对应 YYZA：手帐自由关联 = 玩家自主建立线索间的连接
# ============================================================

# ---- 关联类型定义 ----
init python:
    LINK_TYPES = {
        "cause":  dict(label="因果",  color="#e8a050"),   # A 导致 B
        "contrast": dict(label="对比", color="#a070d0"),   # A 与 B 矛盾
        "support":  dict(label="补充", color="#60b080"),   # A 佐证 B
        "question": dict(label="疑问", color="#70a0e0"),   # A 引出 B 的问题
    }

# ---- 默认关联数据（空，玩家自行添加）----
default player_links = []
# 每条记录: {"from": cid_a, "to": cid_b, "type": link_type, "note": "玩家批注"}

# ---- 已保存的关联（persistent，跨周目保留）----
init python:
    # 首次启动或加载存档时，从 persistent 恢复 player_links
    # 注意：persistent 在游戏启动后才会加载，因此这里只是初始化
    if not hasattr(persistent, "saved_player_links"):
        persistent.saved_player_links = []

    def _restore_player_links():
        """从 persistent 恢复玩家关联（在游戏启动时调用）。"""
        if persistent.saved_player_links and not player_links:
            player_links[:] = list(persistent.saved_player_links)

    # 注册到 renpy.store 以便其他模块调用
    store._restore_player_links = _restore_player_links

    def get_all_clue_ids():
        """返回所有已解锁线索 ID（H/R/U 三系）。"""
        _all = []
        if hasattr(store, 'clue_order'):
            _all = list(store.clue_order)
        return _all

    def link_exists(from_id, to_id):
        """检查两个线索之间是否已有关联（无向）。"""
        for _link in player_links:
            if (_link["from"] == from_id and _link["to"] == to_id) or \
               (_link["from"] == to_id and _link["to"] == from_id):
                return True
        return False

    def add_player_link(from_id, to_id, link_type, note=""):
        """添加一条玩家关联。"""
        if from_id == to_id:
            return False
        if not has(from_id) or not has(to_id):
            return False
        if link_exists(from_id, to_id):
            return False  # 已存在

        player_links.append({
            "from": from_id,
            "to": to_id,
            "type": link_type,
            "note": note,
        })
        # 同步到 persistent（跨存档）
        persistent.saved_player_links = list(player_links)
        return True

    def remove_player_link(from_id, to_id):
        """删除一条关联。"""
        for _i, _link in enumerate(player_links):
            if (_link["from"] == from_id and _link["to"] == to_id) or \
               (_link["from"] == to_id and _link["to"] == from_id):
                player_links.pop(_i)
                persistent.saved_player_links = list(player_links)
                return True
        return False

    def add_player_link_ui(from_id, to_id, link_type, note=""):
        """按钮封装：⛔ 吞掉 add_player_link 的布尔返回值。

        🔴 2026-10-11 修（35eb 族）：`Function(add_player_link, ...)` 返回
        True/False ⇒ `behavior.run()` 返回非 None ⇒ `Button.event` 返回非 None
        ⇒ Ren'Py 结束当前交互（core.py:2776 `while rv is None:`）。宿主
        screens/notebook_link_editor.rpy 由 systems/notebook.rpy:400
        `Show("notebook_link_editor")` 打开（Show 语境）⇒ 一按「建立关联」就关屏，
        关联建没建成、为什么被拒（自关联／线索未持有／已存在）全都看不到——
        本屏 `:81/188` 的 `_msg` 反馈也因此永远读不到。

        返回语义保留在 add_player_link 本体（供判定/探针读），按钮走本封装。
        """
        add_player_link(from_id, to_id, link_type, note)

    def remove_player_link_ui(from_id, to_id):
        """按钮封装：⛔ 吞掉 remove_player_link 的布尔返回值。同 add_player_link_ui。"""
        remove_player_link(from_id, to_id)

    def get_link_count():
        """当前关联总数。"""
        return len(player_links)

    def get_related_clues(cid):
        """获取与某线索有关联的所有线索 ID。"""
        _related = set()
        for _link in player_links:
            if _link["from"] == cid:
                _related.add(_link["to"])
            elif _link["to"] == cid:
                _related.add(_link["from"])
        return list(_related)
