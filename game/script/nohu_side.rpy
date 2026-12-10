# ============================================================================
# script/nohu_side.rpy —— 《鸦》DLC（野户村篇）· 村侧子地图循环
# ----------------------------------------------------------------------------
# 由 script/nohu_ch03.rpy 的 `call nohu_side_run` 进入（C6 段，废屋门内之后）。
# 🔴 零时段：本文件 ⛔ 不调 nohu_advance_time／nohu_move_to／nohu_look。
# 🔴 出口：`leave` 即 return，回到第三章 C6 之后继续朝萩段（D）。
# ⭐ v2（2026-10-15）：NC 改为**按章 ctx 分组**——调用点须在 `call` 的紧邻上一行
#   `$ nohu_side_set_ctx("<章key>")`（旧存档无该键 ⇒ default 补 "ch03" ⇒ v1 行为不变）。
# ============================================================================


label nohu_side_run:

    # ⭐ v2：章 ctx 由调用点置位（紧邻上一行）。这里 ⛔ 不置位——
    #   万一行号漂移导致调用点漏置，沿用上一章 ctx 好过把未登记章静默置成空表。
    $ store.nohu_side_at = NOHU_SIDE_START

label nohu_side_loop:

    $ _sres = renpy.call_screen("nohu_side_screen")

    if _sres == "leave":
        return

    if _sres == "look":
        $ _stext = nohu_side_look()
        if _stext:
            "[_stext]"
            pause 1.5
        else:
            "（这里没有新的东西可看了。）"
        jump nohu_side_loop

    if str(_sres).startswith("move:"):
        $ _smove = str(_sres)[5:]
        $ nohu_side_move(_smove)
        $ _sname = NOHU_SIDE_NODES.get(_smove, {}).get("name", "")
        $ _smsg = "他走到%s。" % _sname
        "[_smsg]"
        pause 0.8

    jump nohu_side_loop
