# -*- coding: utf-8 -*-
# systems/meta_hint.rpy —— 元层提示「这一环，嫌疑落在谁身」（W1 方向格投影）
# ----------------------------------------------------------------------------
# ★ 定位：把已存在的 AI 层元层提示（data/w_series.rpy :: w_series_kg_context）
#   **升格为玩家可见 UI 的呈现层**——本件不新造概念、不新造数据。
#   数据源＝data/w_series_cells.rpy :: W1_DIRECTION_CELLS（10 格）。
#   设计规格：docs/02_系统设计/元层提示UI_你正在被谁嫁祸_设计规格_20261001.md
#
# ★ 核心语义（规格 §1.1）：本件回答的不是"凶手是谁"，而是
#   **"此刻谁被架到了火上"**——⛔ 绝不显示"嫁祸主体"（给主体＝直接送答案）。
#
# ★ 红线（规格 §九 永久不做 10 条）：
#   ⛔ 不显示嫁祸主体　⛔ 不用 ? 占位　⛔ 不显示"杀/亡/终"格
#   ⛔ 不写 persistent（档位须可倒退：链被证伪 → 提示消失）
#   ⛔ 不接 AI 注入（AI 侧 w_series_kg_context 已存在，⛔ 不重复接线）
#   ⛔ 不新增成就/不新增 P 编号
#
# ★ 零 persistent 原则（规格 §4.1）：本文件所有函数**纯函数化**，
#   档位每次实时算出。⛔ 不缓存到 persistent——否则"已看过的提示赖着不走"。
# ============================================================================

init -1 python:

    # ========================================================================
    # 配色（规格 §6.2/§6.3 —— ⛔ 沿用既有色板，净新增色值 = 1）
    # ========================================================================

    def mh_direction_colors():
        """方向码 → 色值（规格 §6.3 逐字沿用 attribution_matrix_player.rpy）。
        返 {'继': 色, '守': 色, ...}，⛔ 缺失键不抛异常（UI 侧 .get 兜底）。"""
        return {
            '杀': '#8a8a8a',   # ⛔ 本件不呈现，保留占位以免上游加码时缺键
            '亡': '#6b7280',   # ⛔ 同上
            '终': '#6b7280',   # ⛔ 同上
            '继': '#c9b98a',   # 主提示（弱色）
            '守': '#8d9a88',   # 副提示
        }

    def mh_mark_color(mark):
        """揭示档位 → 色值（规格 §6.4 三档）。
        强＝主标题色；弱＝继色本体；结构＝证据文本色。"""
        return {
            '强': '#e8ddc8',
            '弱': '#c9b98a',
            '结构': '#6b7280',
        }.get(mark, '#6b7280')

    # 反误读脚注**强制**降调色（规格 §6.5）
    MH_CAUTION_COLOR = '#8a8a8a'
    MH_CAUTION_TEXT = "「悬于谁身」不等于「凶手是谁」。"

    # ========================================================================
    # 当前单元（规格 §2.2）
    # ========================================================================

    def mh_current_unit():
        """当前单元＝手帐时间线上**最近一次埋点的日**所映射的清算单元。

        ⛔ 与 timeline_marks 同源（add_timeline_mark）。无埋点 → None。
        """
        try:
            marks = getattr(store, "timeline_marks", {}) or {}
        except Exception:
            return None
        if not marks:
            return None
        try:
            day = max(int(d) for d in marks.keys())
        except (TypeError, ValueError):
            return None
        return mh_unit_for_day(day)

    def mh_unit_for_day(day):
        """日 → 单元（规格 §2.2 对应表）。⛔ 一日可能对应两单元（d4 → U-3/U-4），
        此时返回**较后**的单元（U-4）——与 W1_CHAIN 的推进顺序一致。"""
        try:
            d = int(day)
        except (TypeError, ValueError):
            return None
        best = None
        for unit, uday in W1_UNIT_DAY.items():
            if uday == d:
                if best is None or unit > best:
                    best = unit
        return best

    def mh_current_day():
        """当前埋点日（无埋点 → None）。"""
        try:
            marks = getattr(store, "timeline_marks", {}) or {}
            return max(int(d) for d in marks.keys()) if marks else None
        except (TypeError, ValueError):
            return None

    # ========================================================================
    # 三闸门（规格 §2.1/§2.2）
    # ========================================================================

    def mh_display_gate_met():
        """显示门（三者 AND，规格 §2.1）：
          ① 当前层 ≥ L5　② P7-b 门控成立　③ 当前单元至少有一格可揭示
        任一不满足 → **整块不存在**（不是显示空块）。"""
        try:
            if not w_series_p7b_gate():
                return False
        except Exception:
            return False
        return bool(mh_cells_for_unit(mh_current_unit()))

    def mh_cells_for_current():
        """当前单元的**可揭示**格列表（已过 §2.2 三态闸门 ＋ §2.1 显示门 ①②）。

        🔴 2026-10-01 修正：原实现**只过 §2.2 逐格闸门、不过显示门**，
           导致 layer<L5 或链被证伪时仍返回非空列表（真机探针块 2/3 抓到）。
           规格 §2.1 明确「任一不满足 → **整块不存在**」。
        ⛔ 保留 mh_cells_for_unit() 作为**纯逐格闸门**入口（探针按单元断言用）。
        """
        if not mh_display_gate_met():
            return []
        return mh_cells_for_unit(mh_current_unit())

    def mh_cells_for_unit(unit):
        """指定单元的可揭示格。
          闸门：方向码 ∈ {继, 守}（语义） AND 该单元 ≠ U-7（终点） AND 可提取文案
        ⛔ **不可揭示的格不占位、不计入分母**（规格 §2.2 零剧透）。"""
        if not unit:
            return []
        if unit == W1_TERMINAL_UNIT:
            return []
        out = []
        for c in w_series_cells_for_unit(unit):
            if c.get("code") not in ("继", "守"):
                continue      # ⛔ 杀/亡/终 不进（语义闸门，§1.5）
            row = dict(c)
            row["name"] = w_series_cell_subject_name(c.get("subject_id"))
            row["line"] = mh_cell_line(c)
            if not row["line"]:
                continue      # ⛔ 无文案 → 不占位
            out.append(row)
        return out

    def mh_cell_line(cell):
        """单格提示文案（规格 §4.3 揭示档位三拍中的**第二拍**：结构句）。

        ⛔ 本拍**只描述结构**（"这一格存在"），⛔ 不含结论、不含主体。
        ⚠️ 具体文案随上游 META 定稿（规格 §九 本轮第 8 条「不填具体提示文案的定稿」）。
        """
        code = cell.get("code")
        sid = cell.get("subject_id")
        name = cell.get("name") or w_series_cell_subject_name(sid)
        if code == "继":
            # 「继承」＝嫌疑在此人身上换了手——既承接前案的余烬，又把火引向下一处
            return "{name}。名字被写在了下一页。".format(name=name)
        if code == "守":
            # 「守」＝保护链条不被发现——用另一种方式参与
            return "{name}。有人在替他/她护着这一环。".format(name=name)
        return ""

    def mh_hint_level(unit=None):
        """提示档位（规格 §2.1 ③ 的对外形式）：
          0 ＝ 不显示（显示门未过）
          1 ＝ 结构（只有格，没有强度信息）
          2 ＝ 单源（弱）
          3 ＝ 交叉（强，双源同格）
        ⛔ 返回值**每次实时算出**，不缓存、不落 persistent（规格 §4.1）。
        ⚠️ 显式传 unit 时**只过逐格闸门**（探针按单元断言用）；
           ⛔ 传 None（默认）时**过完整显示门**。"""
        u = unit if unit is not None else mh_current_unit()
        if u is None:
            return 0
        if unit is None and not mh_display_gate_met():
            return 0
        cells = mh_cells_for_unit(u)
        if not cells:
            return 0
        if any(c.get("mark") == "强" for c in cells):
            return 3
        if any(c.get("mark") == "弱" for c in cells):
            return 2
        return 1

    def mh_has_hint():
        """手帐渲染层用：当前是否应插入元层提示块。"""
        return mh_hint_level() > 0

    # ========================================================================
    # 双源同格（规格 §4.4 —— ⛔ 唯一"强"交叉：守格 × 指）
    # ========================================================================

    def mh_is_dual_source(subject_id):
        """该角色当前是否处于「双源同格」（归因轴 ★ 时间轴均有支点）。

        ⛔ 文件 26 §26.7.3 全库只有 1 组：(U-5/U-6, 3麦卡托) 守 × (3, 2) 指。
        ⛔ 纯查表，**不扫描** attribution_dlc（O(n) 全量重算，规格 §5.2 约束 3）。
        """
        try:
            sid = int(subject_id)
        except (TypeError, ValueError):
            return False
        return sid == 3   # 3麦卡托 —— 规格 §4.4 单组白名单

    # ========================================================================
    # UI 消费（规格 §三 —— 手帐页内**追加**块，不新增页签）
    # ========================================================================

    def mh_rows_for_render():
        """渲染用行列表（规格 §三 5 层元件：标题/档位条/格行/空态/反误读脚注）。
        ⛔ 脚注**强制常驻**（规格 §四 ④）；空态（无提示）返回 []，⛔ 不显示空块。"""
        cells = mh_cells_for_current()
        if not cells:
            return []
        rows = [
            {"kind": "title", "text": "这一环，嫌疑落在谁身"},
            {"kind": "level", "level": mh_hint_level(), "text": mh_level_text()},
        ]
        for c in cells:
            rows.append({
                "kind": "cell",
                "text": c.get("line", ""),
                "name": c.get("name", ""),
                "color": mh_mark_color(c.get("mark")),
                "strong": c.get("mark") == "强",
            })
        # ⛔ 反误读脚注**强制常驻**（规格 §四 ④）：禁止性信息，⛔ 不用亮色
        rows.append({"kind": "notice", "text": MH_CAUTION_TEXT,
                     "color": MH_CAUTION_COLOR})
        return rows

    def mh_level_text():
        """档位 → 档位条文案（规格 §4.2 四档：静默/结构/单源/交叉）。"""
        return {0: "", 1: "有些东西浮出来了。", 2: "这条我猜到了。", 3: "这条我看清了。"}.get(
            mh_hint_level(), "")

    def mh_block_visible():
        """手帐渲染门（与 mh_has_hint 同义，供 screen 直接调用）。"""
        return bool(mh_rows_for_render())
