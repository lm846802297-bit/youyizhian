# ============================================================================
# systems/clue_toast.rpy —— J 微反馈：线索入手帐时的克制角标
# ----------------------------------------------------------------------------
# 归属：engineering-lead（UI 反馈层）
# 依据：design/gdd/01_推理拼图系统.md §3.1「组合成功时轻微闪光，不弹提示」
#       design/gdd/02_手帐系统.md §① Aesthetics「手帐是我爬出来的地图」
#       阅读隧道清单 §② J 类（即时手帐微反馈 · 一处改全脚本受益）
# 落地：systems/flags.rpy add_clue() 在「首次获取且非 silent」时 renpy.show_screen
# ----------------------------------------------------------------------------
# 纪律（GDD §⑤ 禁区 / 约束 #9）：
#   · 不弹提示框、不计数、不显示「3/5」分母、不给结论、不点名缺项
#   · silent=True（U 类无声写入）不触发——U 栏不该吸引注意
#   · 幂等重入不重复触发（was_new 判定在 add_clue 内）
#   · 0.8s 自动消失；rapid 批量写入只闪一次（show_screen 幂等，timer 不重置）
# ============================================================================

screen acquired_toast(label="手帐"):
    """「＋ [label]」角标：新线索/角色首次入手时 0.8s 克制闪现（label 区分 手帐/图鉴）。"""

    zorder 300   # 与 rc_toast 同层；高于 quick_menu(100)、notebook(200)

    frame:
        xalign 0.95
        yalign 0.92
        background Solid("#14100cee")
        padding (22, 10)

        text "＋ [label]":
            size 18
            color "#b8924a"          # accent 金色（与 describe_panel / reasoning_chain_ui 同色板）

    timer 0.8 action Hide("acquired_toast")
