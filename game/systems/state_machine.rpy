# ============================================================================
# systems/state_machine.rpy —— 状态机运行时闸门（阶段 5 edges 落地）
# ----------------------------------------------------------------------------
# ★ 数据源：data/state_machine.json（＝脚本/分支图/有翼之暗_状态机_edges.json 的游戏侧副本，
#   来自状态机设计阶段5_20260913 + 真相圣经 H.0.3 L2 链修正 D-29～D-32）
# ★ 职责：把"锁与钥匙"从文档变成运行时判定——剧本不再手写 lock 主逻辑，
#   只查 sm_* 接口；与 flags.rpy（has/add_clue/set_layer）配套。
# ★ 可测性（2026-09-13 重构）：所有判定函数接受可选 _ctx 上下文注入
#   （{"collected":[...], "layer":N}），缺省时读 store；
#   init 阶段 default 变量尚不存在，故自测一律走 _ctx 注入（见 _test_state_machine.rpy）。
# ★ init offset = -1：在 data/ 之后、玩法层之前（与 flags.rpy 同层）。
# ============================================================================
init offset = -1

init python:
    import json
    import re

    _SM = None
    try:
        _SM = json.loads(renpy.file("data/state_machine.json").read().decode("utf-8"))
    except Exception:
        _SM = None

    def sm_loaded():
        return _SM is not None

    def sm_node(nid):
        """取节点定义（None 若缺失）。"""
        if not _SM:
            return None
        for n in _SM.get("nodes", []):
            if n.get("id") == nid:
                return n
        return None

    def _sm_ctx_coll(ctx):
        return ctx.get("collected") if ctx and "collected" in ctx else None

    def _sm_ctx_layer(ctx):
        return ctx.get("layer") if ctx and "layer" in ctx else None

    def _has(cid, ctx):
        col = _sm_ctx_coll(ctx)
        if col is not None:
            return cid in col
        return has(cid)

    def _has_alias(name, ctx):
        col = _sm_ctx_coll(ctx)
        if col is not None:
            return FLAG_ALIAS.get(name, name) in col
        return has_alias(name)

    def _layer(ctx):
        lv = _sm_ctx_layer(ctx)
        if lv is not None:
            return lv
        return current_layer()

    def _cond_ok(cond, ctx=None):
        """判定一条 lock/unlock 条件串。支持：
           · "R01" / "H26" / "U11"      —— 是否已持有（canonical）
           · "f_boots_missing"          —— f_xxx 别名（has_alias）
           · "LAYER>=N"                 —— 当前层阈值（>= > <= < == 均支持）
           · "STEP15" / "L5_DONE" / "PLAY2" / "PLAY3" 等语义键
        """
        _SEM = {
            "STEP15": lambda: _has("R13", ctx),              # 步 15 前置：R13 闭幕（C.6.2 亲手组合）
            "L5_DONE": lambda: _layer(ctx) >= 5,
            "PLAY2":   lambda: getattr(persistent, "week_ever_reached", 1) >= 2,
            "PLAY3":   lambda: getattr(persistent, "week_ever_reached", 1) >= 3,
            "CH6":     lambda: True,
            "CH7":     lambda: True,
            "CH9":     lambda: True,
            "CH10":    lambda: True,
        }
        c = cond.strip()
        if c in _SEM:
            return _SEM[c]()
        if c.upper().startswith("LAYER"):
            m = re.match(r"LAYER\s*(>=?|<=?|==)\s*(\d+)", c.upper())
            if m:
                op, v = m.group(1), int(m.group(2))
                cur = _layer(ctx)
                return {"==": cur == v, ">": cur > v, ">=": cur >= v,
                        "<": cur < v, "<=": cur <= v}.get(op, False)
        if c.startswith("f_"):
            return _has_alias(c, ctx)
        return _has(c, ctx)

    def sm_locks_ok(lock_list, ctx=None):
        """lock 列表全部满足才算通过。空/None → True。"""
        if not lock_list:
            return True
        return all(_cond_ok(x, ctx) for x in lock_list)

    def sm_node_ready(nid, ctx=None):
        """节点入口守卫：主锁（nodes[].locked_by）是否满足。"""
        n = sm_node(nid)
        if n is None:
            return True
        return sm_locks_ok(n.get("locked_by"), ctx)

    def sm_choices(nid, ctx=None):
        """选择点可用选项：from==nid 的 choice 边且 lock 满足 → [{to,label,note}]。"""
        if not _SM:
            return []
        out = []
        for e in _SM.get("edges", []):
            if e.get("from") == nid and e.get("type") == "choice":
                if sm_locks_ok(e.get("lock"), ctx):
                    out.append({"to": e["to"], "label": e.get("label", e["to"]),
                                "note": e.get("note", "")})
        return out

    def sm_fallback(nid):
        """节点兜底去向（edge type=fallback）。"""
        if not _SM:
            return None
        for e in _SM.get("edges", []):
            if e.get("from") == nid and e.get("type") == "fallback":
                return e.get("to")
        return None

    def sm_vote3(ctx=None):
        """N3 专用三态判定：'oppose'/'agree'/None。ctx 注入参见文件头。"""
        if sm_locks_ok(["R08"], ctx):
            return "oppose"
        if sm_locks_ok(["R06", "R07", "R25"], ctx):
            return "agree"
        return None

    def sm_route(nid, ctx=None):
        """通用路由：{'kind':'choice','choices':[...]} 或 {'kind':'fallback','to':...}。"""
        ch = sm_choices(nid, ctx)
        if ch:
            return {"kind": "choice", "choices": ch}
        return {"kind": "fallback", "to": sm_fallback(nid)}