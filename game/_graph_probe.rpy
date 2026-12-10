# ============================================================================
# _graph_probe.rpy —— 线索图布局探针辅助（env 门控 · 生产零副作用）
# ----------------------------------------------------------------------------
# 🔴 2026-10-11 恢复（主人拍板 · 路线 B）：本文件此前缺失 ⇒ replay.rpy 内 4 处调用
#   （`_gp_log` ×3：layout / focus / daycheck；`_gp_pan_note` ×1：timer）断链，
#   一旦武装探针即 NameError。现按探针族惯例重建（与 `_search_probe.rpy:62`
#   `_voice_probe.rpy:44` 同款 logger），与 `_graph_probe_active()`（replay.rpy）
#   及 `tools/_verify_graph_layout.py`（git `ef8a5dd` 可找）的日志格式协同：
#      layout: n=<int> rings=[...] size=(w,h) center=(cx,cy) pos=[('cid',(x,y)),...]
# 生产安全：仅当 env `YYZA_GRAPH_PROBE` 或 tools/_graph_probe.flag 存在时，
#   replay.rpy 才调用到本文件函数；常规启动零副作用。
# ============================================================================
init offset = -10
init python:
    import os
    import time

    store._GP_LOG_CAP = 40000  # 字节；OC-2 预算 50,000 B，留 10K 余量

    def _gp_trim_log(path, keep=25000):
        """字节级裁尾，失败静默（OC-2 预算治理 · 判据 35lm）。

        🔴 2026-10-16 补：`_gp_log` 与 `_gp_pan_note` 都是 append，且 replay.rpy
        在拖拽/缩放时**每次**调用 `_gp_pan_note` ⇒ 无上限时会撞 OC-2 预算。
        """
        try:
            if os.path.getsize(path) <= keep:
                return
            with open(path, "rb") as _f:
                _data = _f.read()
            with open(path, "wb") as _f:
                _f.write(_data[-keep:])
        except OSError:
            pass

    def _gp_log_path():
        return os.path.join(_graph_probe_tools_dir(), "_graph_probe.log")

    def _gp_trim_if_oversize():
        try:
            _p = _gp_log_path()
            if os.path.getsize(_p) > store._GP_LOG_CAP:
                _gp_trim_log(_p)
        except OSError:
            pass

    def _graph_probe_tools_dir():
        # ⚠ 实测（2026-10-11）：renpy.config.basedir = 项目根（本案＝...\有翼之暗开发项目（副本）\YYZA），
        #   项目 tools 在其**上一级**（项目根\tools）⇒ 须 `..\tools`；`..\..\tools` 会指到桌面根（错）。
        return os.path.join(renpy.config.basedir, "..", "tools")

    def _gp_log(msg):
        """追加一行到 tools/_graph_probe.log（时间戳前缀，族模式）。
        replay.rpy 用它把 layout/focus/daycheck 诊断写给验证器读。"""
        try:
            _gp_trim_if_oversize()
            with open(_gp_log_path(), "a", encoding="utf-8") as f:
                f.write("{} {}\n".format(time.strftime("%H:%M:%S"), msg))
        except Exception:
            pass

    def _gp_pan_note(adjx, adjy, zoom):
        """渲染后由 timer 调用：记录视口拖拽余量 × 缩放（replay.rpy 注释：
        缩放/余量须在渲染之后读，adjustment.range 由 update_offsets 写入）。"""
        try:
            _gp_trim_if_oversize()
            with open(_gp_log_path(), "a", encoding="utf-8") as f:
                f.write("{} pan: adjx={} adjy={} zoom={:.3f}\n".format(
                    time.strftime("%H:%M:%S"), adjx, adjy, zoom))
        except Exception:
            pass