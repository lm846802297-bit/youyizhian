# -*- coding: utf-8 -*-
# systems/esc_meta_mechanic.rpy —— ESC×3 元游戏机制
# ============================================================
# 设计：玩家在任意对话 pause 点连按 ESC 三次（1秒内）→ 触发香月突破第四堵墙
# 位置：init -1 定义状态 + 检测函数；剧本关键 pause 点调用 check_esc_combo()
# 纪律：
#   ⛔ 不写 persistent（每次新游戏可重新触发，符合"觉醒是过程非状态"）
#   ⛔ 不显示计数/进度（零分母铁律）
#   ⛔ 不阻塞正常流程（检测失败 → 正常 continue）
#   ✅ 触发后标记 _esc_triggered（本 run 幂等，只触发一次）
#   ✅ 触发时同步 hs_ai_reflect_fired["KG_meta_esc3"] = True（计入 P15 判定）
# ============================================================

init -1 python:
    # ---- 状态（store 级，随游戏运行自动重置）----
    store._esc_count = 0
    store._esc_last_time = 0.0
    store._esc_triggered = False

    import time as _meta_time

    def check_esc_combo():
        """在剧本 pause 点调用：检测是否满足 ESC×3 条件。
        
        返回：
          True  → 已触发 meta_scene（调用方应 call secret_meta_scene 后 return）
          False → 未触发（继续正常流程）
        """
        global _esc_count, _esc_last_time, _esc_triggered
        now = _meta_time.time()

        if now - _esc_last_time < 1.0:
            _esc_count += 1
        else:
            _esc_count = 1
        _esc_last_time = now

        if _esc_count >= 3 and not _esc_triggered:
            _esc_triggered = True
            # 幂等：记录一次 AI 反思命中（计入 P15/P16/P17 判定）
            if not hasattr(store, 'hs_ai_reflect_fired'):
                store.hs_ai_reflect_fired = {}
            _kg_id = "KG_meta_esc3"
            if _kg_id not in store.hs_ai_reflect_fired:
                store.hs_ai_reflect_fired[_kg_id] = True
            return True
        return False

    def esc_is_triggered():
        """查询本 run 是否已触发过（供剧本判断是否跳过）。"""
        return bool(_esc_triggered)
