# 说明（2026-11-15）：本文件仅为占位，避免探针残留影响加载。
# 3D Stage 运行时目视验证在本机受阻（本轮 6 条路径全部失败，详见交付说明）：
#   ① renpy.exe . quit        → stdout/errors.txt/traceback.txt 全无输出，无法判据
#   ② 手跑 renpy.exe ... lint → 恒报 0 menus（连正常仓亦然），读数不可信
#   ③ --warp <label 名>       → warp.py:67 只收具名节点，scene 语句非具名 ⇒ 抛异常
#   ④ --warp <文件:行号>      → 需从 scene 可达（seenset），实测全线 not found
#   ⑤ renpy.exe ... run       → 走主菜单 → renpy.jump("start") → 窗口被遮挡无法点击
#   ⑥ render_to_file 探针     → 同样卡在 ⑤（进不了 start 就拿不到渲染上下文）
# ✅ 已改用确定性静态证据（SDK 源码，见 vfx.rpy 三之二 节头与 §二十六）。
