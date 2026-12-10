# 游戏的脚本可置于此文件中。

# 角色一律在 data/characters.rpy 用 define 声明（单一事实源），本文件不再声明角色。

# 游戏入口：start → 序章（script/d0_detective.rpy 的 prologue）。⚠️ 探针分支已于 2026-11-01 全部迁至 _voice_probe.rpy 的 splashscreen，本文件不再挂任何探针。
label start:
    # ⚠️ 2026-11-01：原 12 个 env 门控探针分支**已全部迁走** —— 统一挂到
    #   `_voice_probe.rpy` 的 `label splashscreen`（全项目唯一 boot 期确定执行的入口）。
    #   原因：`label start` 只有在玩家点「开始游戏」后才跑；自动化跑器若不传
    #   RENPY_SKIP_MAIN_MENU，探针会「rc=0 但零产物」（判据 35mx 的原始事故形态）。
    #   迁走后不再依赖任何调用方记得传 env。
    #   ⛔ 别把探针分支加回这里 —— `tools/check_probe_mount.py` 会判红。
    #   探针清单与实际挂载点见 `_voice_probe.rpy` 的 splashscreen 段。
    # P5: 从 persistent 恢复玩家关联数据
    if callable(_restore_player_links):
        $ _restore_player_links()
    # ⛔ 2026-10-07 四不准则：渐晕不再常驻挂载（L1-L2 常驻渐晕＝泄底结构/出戏）。
    #    函数保留在 systems/layer_vignette.rpy，仅在关键叙事节点显式调用。
    jump prologue


# ============================================================================
# 开发工具 label：B 类竖幅 CG 方案 A/B 上屏真机截图专用（2026-09-14）
# ----------------------------------------------------------------------------
# 为什么放在这里：Ren'Py `--warp file:line` 只能跳到「游戏入口可达的语句」，
#   script/d7_church.rpy 与 script/d1_arrival.rpy 里的 label 需经过完整章节链
#   才可达（ch01_start → … → ch2_d7_return），直接 warp 报
#   "Could not find a statement to warp to."。本 label 直接被 start 之前的
#   入口可达（namemap 顶层），warp 稳定命中。
# 用法（tools/_verify_cg_wiring.py）：
#   YYZA_SHOT_FILE=main.rpy YYZA_SHOT_LINE=19|--warp main.rpy:16
#   → 停在 gold_lecture 上屏 + dissolve 落定之后
# ⚠️ 纯测试脚手架，不影响剧本；发布版可整段删除（本文件其余部分不受影响）。
# ============================================================================
label cg_bench_gold:
    scene frame_cg_makkato_lecture with dissolve
    "（麦卡托推论演讲 · 方案 B gold 边框）"
    return

label cg_bench_ash:
    scene frame_cg_makkato_chapel with dissolve
    "（无头死尸 · 方案 B ash 边框 · 933 窄图比例保护）"
    return

label cg_bench_fit:
    scene fit_cg_ito_06_night_corridor with dissolve
    "（鉴识课现场 · 方案 A 模糊放大填充）"
    return

# ---- 2026-09-14 19:0x 新增：本轮 8 张新接入 CG 的真机像素验证脚手架 ----

label cg_bench_mansue_stereo:
    scene frame_cg_mansue_kane_05_stereo_dialogue with dissolve
    "（双胞胎立体声登场 · 方案 B crimson）"
    return

label cg_bench_mansue_railing:
    scene fit_cg_mansue_08_stair_railing with dissolve
    "（楼梯扶手过场 · 方案 A 模糊放大填充）"
    return

label cg_bench_yugao_portrait:
    scene frame_cg_yugao_01_portrait with dissolve
    "（夕颜首次登场·画中走出 · 方案 B crimson）"
    return

label cg_bench_tashima_kinu:
    scene frame_cg_tashima_kinu_14_first_meeting with dissolve
    "（绢代肖像初见 · 方案 B crimson）"
    return

label cg_bench_stair_hand:
    scene frame_cg_kazuki_yugao_13_stair_hand with dissolve
    "（阶梯握手收束 · 方案 B crimson）"
    return

label cg_bench_shizuma_glare:
    scene frame_cg_shizuma_19_stair_glare with dissolve
    "（静马楼梯怒视 · 方案 B crimson）"
    return

label cg_bench_unebi_portrait:
    scene frame_cg_unebi_20_portrait_monologue with dissolve
    "（畝傍案发现·肖像揭真 · 方案 B crimson）"
    return

label cg_bench_hisae_snow:
    scene frame_cg_hisae_09_snow_window with dissolve
    "（日纱雪夜窗前 · 方案 B ash）"
    return

# ---- 2026-09-14 19:4x 追加：备选 d8 arima 系列（933 窄图·ash 冷调追叙）----

label cg_bench_arima_snow:
    scene frame_cg_arima_18_snow_night_return with dissolve
    "（有马雪夜归途 · 方案 B ash · 933 窄图追叙）"
    return

label cg_bench_arima_twins:
    scene frame_cg_arima_twins_17_with_daughters with dissolve
    "（有马与双胞胎 · 方案 B ash · 933 窄图追叙）"
    return

label cg_bench_lake_boat:
    scene frame_cg_lake_boat with dissolve
    "（湖心无头尸 · 方案 B ash · 933 窄图死亡特写）"
    return

# ---- 2026-09-14 21:4x 追加：伪立绘转正 CG（cg_{char}_{NN}）方案 A/B 真机验证脚手架 ----

label cg_bench_spr_fit_kozuki_10:
    scene fit_cg_kozuki_10 with dissolve
    "（转正CG·方案A模糊填充·香月摘镜揭真相）"
    return

label cg_bench_spr_frame_hiasa_10:
    scene frame_cg_hiasa_10 with dissolve
    "（转正CG·方案B crimson·日纱安娜斯塔西亚真容）"
    return

label cg_bench_spr_frame_twins_05:
    scene frame_cg_twins_05 with dissolve
    "（转正CG·方案B crimson·双胞胎立体声登场）"
    return

label cg_bench_entry:
    jump cg_bench_gold_probe
