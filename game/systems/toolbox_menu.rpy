# ============================================================================
# systems/toolbox_menu.rpy —— 推理工具箱菜单
# ----------------------------------------------------------------------------
# 把9个交互系统的入口整合到一个弹出菜单里
# 从手帐底部"🔧 工具箱"按钮打开
# init offset = -2
# ============================================================================
init offset = -2


# ============================================================================
# 入口就绪判定（2026-10-12 加 · 主人裁定 方案A「未就绪就不显示」）
# ----------------------------------------------------------------------------
# 🔴 修：本工具箱的活按钮里，下列 5 个屏的屏体首层是 `if <模型>:` 守卫，而按钮
#   原本只 `ShowTransient("<屏>")`、**从不调 `start_*()` 初始化模型** ⇒
#   模型为 None 时那层 `add Solid("#1a1a1a", xysize=(1280, 720))` 照画，屏上却
#   一个子元素都不渲染（**连"关闭"按钮都在 if 里面**）＋ `modal True`
#   ⇒ 全屏纯黑、无可点元素；其中 4 屏**没有 ESC 出口**（只有
#   `audio_reasoning_screen` 有 `key "K_ESCAPE"`，见其 :128）
#   ⇒ 玩家一点即**软锁**，只能强杀进程。
#   ⚠️ 可达路径（2026-10-12 更新）：**新账**底部「抽屉」
#     （`YYZA/game/systems/notebook_3d.rpy`，action
#     `Function(renpy.show_screen, "toolbox_menu")`）→ 点这 5 项之一。
#     ⛔ 旧那条路（标题界面「◇ 手账（旧版·对比）」→ 旧账
#     `systems/notebook.rpy:920`「抽屉」）已于同日按主人裁定撤下：
#     `screens.rpy:1091-1096` 现只留撤除说明，旧账整体零可达。
# ✅ 修法（参照 can_enter_retro() 反剧透门控先例：未就绪**完全不显示**）：
#   模型未初始化时整个按钮不画 —— 玩家看不到、也就点不到；⛔ 不写
#   "未解锁／暂未开放"字样（宪法 C3 零分母：玩家面不得出现缺口表达）。
# ⚠️ 判据：模型非 None ⇔ 该系统的剧情段已 `start_*()` 且尚未完成/清空
#   （fill_blank_puzzle／contradiction_match 答对后会置回 None，见各自 submit）。
# ⛔ 其余 27 个入口的现有行为不动（不属本类 ⇒ `tb_sys_ready` 恒 True）。
# ============================================================================
init python:
    _TB_SYS_MODEL = {
        "fill_blank_puzzle": "current_puzzle",
        "contradiction_match": "current_contradiction",
        "interrogation_screen": "current_interrogation",
        "audio_reasoning_screen": "current_audio_scene",
        "identity_deduction_screen": "current_identity",
    }

    def tb_sys_ready(screen_name):
        """该「系统屏」入口现在是否可用（= 其模型已由 start_*() 初始化）。

        走 `getattr(store, ..., None)`：模型变量都在各 systems/*.rpy 的
        `init python:` 顶层赋值、必然存在，但用 getattr 兜底可免"旧存档/加载
        顺序"导致的 NameError 把整个工具箱拉黑。
        """
        _attr = _TB_SYS_MODEL.get(screen_name)
        if _attr is None:
            return True
        return getattr(store, _attr, None) is not None


# ============================================================================
# Screen：推理工具箱
# ============================================================================
screen toolbox_menu():
    modal True
    # 🔴 2026-10-12 抬 zorder 100 → 250（主人裁定「抽屉关掉后回到手帐」）：
    #   手帐 `notebook_3d_screen` 是 `zorder 200`（:949，为压过 quick_menu(100)），
    #   本屏若仍 100，则从**新账**「抽屉」打开时会被手帐整个盖住＝入口是死的。
    #   抬到 250 后本屏叠在手帐之上，关闭本屏（关闭按钮 action `Hide("toolbox_menu")`）
    #   即**原样回到手帐**（手帐全程未摘屏，读到哪一页都不变）。
    #   ⚠️ 子屏亦须同高：33 个 `ShowTransient(...)` 已一律补 `_zorder=250`
    #   （SDK 实证：`renpy/display/screen.py:1373-1374` `if _zorder is None:
    #    _zorder = d.zorder` ⇒ 显式 `_zorder` 覆盖屏体声明的 zorder；
    #    `renpy/common/00action_control.rpy:113-115`（Show 收 `_zorder`）／
    #    `:184-199`（ShowTransient → Show(..., _transient=True, **kwargs)））。
    #   ✅ 与既有层级不冲突：quick_menu 100 ＜ 手帐 200 ＜ 本屏与子屏 250 ＝
    #      假设面板 `screens/hypothesis_ui.rpy` 250（同级，互不同屏出现）。
    zorder 250

    # 🔴 2026-10-12 m01331 加（主人授权「逐项处理上面 2/4/5/7」之 ⑦）：
    #   本屏是 `modal True`，而它自己**没有任何 ESC 出口**——screen 级 `key`
    #   声明必须在屏体里，⛔ 不能挂在 `frame`/`vbox` 子块内（那是 children 的属性、
    #   不在 screen scope，lint 会报 `key is not a property of ...`）。
    #   机理（SDK 8.5.3 实证）：当「抽屉开着（本屏 250）＋ 手帐（journal_ovl 200）」
    #   同时在屏时，ESC 的事件链是——
    #   · 本屏的 `modal True` 使 ESC 在 screens 层被 `IgnoreLayers` 截断
    #     （`renpy/display/screen.py:812` 对 modal 屏 raise；`focus.py:426/488`
    #      凡 `gen != modal_generation` 一律 continue ⇒ 手帐自己的
    #      `notebook_3d.rpy:982 key "K_ESCAPE" action Function(_journal_force_close)`
    #      收不到；`behavior.py:880` 还要求 `is_focused()`）；
    #   · 但 underlay 的 `_default_keymap`（`game_menu = _invoke_game_menu`，
    #     `renpy/common/00keymap.rpy:43/443/466`）**仍在** focus_roots 里
    #     （`core.py:2506-2509` 把 `config.underlay` 逐个 add；
    #      `focus.py:393-397` 对 `IgnoreLayers` 是 pass 不是 break）；
    #   ⇒ 实际行为＝**ESC 唤出 Ren'Py 系统游戏菜单**，既关不掉抽屉、也关不掉手帐。
    #   另：若本屏单独开着（未来入口直开、手帐已摘），ESC 同样只能唤出系统菜单
    #   ⇒ 抽屉没有自己的键盘出口。
    # ✅ 修法：补一条 `key "K_ESCAPE" action Hide("toolbox_menu")`，语义与「关闭」
    #   按钮完全一致（overlay 语义，非 `call screen` ⇒ 用 Hide 不用 Return；
    #   先例＝`systems/audio_reasoning.rpy:128` 2026-09-18 卡死修复所加）。
    #   ⛔ 不写"未解锁"、不提示错误——纯静默关闭，符合本作零系统腔纪律。
    #   ⚠️ 手帐侧**不动**：两级各管一级、互不越权——摘掉抽屉后事件链恢复原状，
    #      再按 ESC 就照旧关手帐。
    key "K_ESCAPE" action Hide("toolbox_menu")

    # 半透明背景
    # 🔴 2026-11-07 修：原写 `xysize=(1280, 720)`——那是 1280×720 时代的分辨率，
    #   本作实际以 1920×1080 出图，于是这层遮罩只压暗左上 2/3×2/3，右侧与下沿
    #   **完全没压暗**：背后的游戏画面在边缘亮着，只有中间的 frame 挡住才不显眼。
    #   反例先例＝`thought_cabinet.rpy:158` 同形态已修（去掉 xysize 即铺满整屏）。
    #   ⛔ 不要再给它加尺寸：Ren'Py 的 `add Solid(color)` 无尺寸时填满可用空间，
    #   加尺寸就只能挡住那个矩形。
    add Solid("#000000cc")

    frame:
        xalign 0.5
        yalign 0.5
        xsize 640
        ysize 560
        background "#2a2520"
        padding (35, 35, 35, 35)

        # 显式 vbox：frame 多子节点会被丢进 Fixed 不堆叠（slparser.py:549）
        vbox:

            # 标题栏
            hbox:
                spacing 10
                xalign 0.5

                text "✦" size 28 color "#b8924a"
                text "手帐 · 抽屉" size 28 color "#cdbfa0" bold True

            # 装饰线
            add "#b8924a" xalign 0.5 yalign 0.13 xsize 400 ysize 1

            null height 20

            # 可滚动内容区（viewport，2026-10-11 修溢出：内容约 830px > 可用 490px）
            viewport:
                id "tb_viewport"
                xsize 552
                ysize 380
                mousewheel True
                draggable True
                # 2026-10-25：重排成 6 组后内容约 830px > 视口 380px，只有滚轮/拖拽没有「下面还有」的
                #   视觉提示 ⇒ 加项目已有的 `style vscrollbar`（screens.rpy:57，宽 gui.scrollbar_size=18）。
                #   ⚠️ 外层 frame 内宽 = 640−2×35 = 570，视口必须让出 18 给竖条（552+18=570 恰好装下），
                #   否则 side 宽 588 > 570 会把竖条挤到框外 ⇒ 实测像素里根本看不到滚动条。
                scrollbars "vertical"

                vbox:
                    # 🔴 2026-10-25 重排：按钮按 6 组玩家语汇归类（推理工具 / 证据与卷宗 / 审讯与感知 /
                    #   追查真相 / 时间与记忆 / 周目与剧场）。只换位置，action 参数与撤下说明注释原样迁移。

                    text "▎推理工具" size 16 color "#8b7355":
                        xalign 0
                        yoffset -5

                    null height 8

                    vbox:
                        spacing 6
                        xalign 0

                        button:
                            action ShowTransient("archive_library", _zorder=250)
                            xfill True
                            ypadding 8
                            background None
                            hover_background "#3a3530"

                            hbox:
                                spacing 12
                                xalign 0

                                text "▸" size 20 color "#8b7355"
                                text "档案库 · 搜索线索" size 18 color "#cdbfa0"

                        if tb_sys_ready("fill_blank_puzzle"):
                            button:
                                action ShowTransient("fill_blank_puzzle", _zorder=250)
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "填空推理拼图" size 18 color "#cdbfa0"

                        if tb_sys_ready("contradiction_match"):
                            button:
                                action ShowTransient("contradiction_match", _zorder=250)
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "双证矛盾指认" size 18 color "#cdbfa0"

                        if stepwise_quiz_ready():
                            button:
                                action ShowTransient("stepwise_quiz_screen", _zorder=250)
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "阶梯式推理提问" size 18 color "#cdbfa0"

                        if week_count >= 3 and grad_review_available:
                            button:
                                action ShowTransient("rules_graduation_screen", review=True, _zorder=250)
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"
    
                                hbox:
                                    spacing 12
                                    xalign 0
    
                                    text "▸" size 20 color "#8b7355"
                                    text "毕业考试 · 三条规则" size 18 color "#cdbfa0"

                        # 暂不接入叠图占位页：没有拖拽或剧情触发逻辑，示例文字也不是本作案情。

                        if partner_review_questions():
                            button:
                                action ShowTransient("partner_reasoning_check_screen", _zorder=250)
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "搭档推理纠错" size 18 color "#cdbfa0"

                        button:
                            action ShowTransient("tips_archive_screen", _zorder=250)
                            xfill True
                            ypadding 8
                            background None
                            hover_background "#3a3530"

                            hbox:
                                spacing 12
                                xalign 0

                                text "▸" size 20 color "#8b7355"
                                text "提示档案" size 18 color "#cdbfa0"

                        # [2026-10-02 隐藏] 棋盘推理——generic 样例（管家/女仆站位），本作不是棋盘推演玩法，
                        # 真推理由六层演说+Flag承载；对照圣经判定不接，从工具箱撤出，文件保留备查。

                        # [2026-10-02 隐藏] 三要素排除矩阵（Cluedo 模板）与本作"真凶绢代+比拟杀人"结构不符，
                        # 对照圣经判定不接，故从工具箱撤出；screen 文件保留备查，不在玩家面前出戏。

                    null height 15

                    text "▎证据与卷宗" size 16 color "#8b7355":
                        xalign 0
                        yoffset -5

                    null height 8

                    vbox:
                        spacing 6
                        xalign 0

                        button:
                            action ShowTransient("clue_combination_screen", _zorder=250)
                            xfill True
                            ypadding 8
                            background None
                            hover_background "#3a3530"

                            hbox:
                                spacing 12
                                xalign 0

                                text "▸" size 20 color "#8b7355"
                                text "线索组合台" size 18 color "#cdbfa0"

                        button:
                            action ShowTransient("bookmark_system_screen", _zorder=250)
                            xfill True
                            ypadding 8
                            background None
                            hover_background "#3a3530"

                            hbox:
                                spacing 12
                                xalign 0

                                text "▸" size 20 color "#8b7355"
                                text "三色书签标注" size 18 color "#cdbfa0"

                        if triple_verify_review_ready():
                            button:
                                id "tb_triple_verify_screen"
                                action [Function(reset_verify_slots), ShowTransient("triple_verify_screen", review=True, _zorder=250)]
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "三人成组 · 摆三句铁证" size 18 color "#cdbfa0"

                        if letter_office_entries():
                            button:
                                action ShowTransient("letter_office_screen", _zorder=251)
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "侦探信箱 · 已读来信" size 18 color "#cdbfa0"

                        if false_clue_review_ready():
                            button:
                                id "tb_false_clue_marker_screen"
                                action ShowTransient("false_clue_marker_screen", _zorder=250)
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "假线索标记 · 错误前提" size 18 color "#cdbfa0"

                        if evidence_chain_entries():
                            button:
                                action ShowTransient("evidence_chain_screen", _zorder=251)
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "物证 · 前后对照" size 18 color "#cdbfa0"

                        button:
                            action ShowTransient("color_coded_clues_screen", _zorder=250)
                            xfill True
                            ypadding 8
                            background None
                            hover_background "#3a3530"

                            hbox:
                                spacing 12
                                xalign 0

                                text "▸" size 20 color "#8b7355"
                                text "分色线索 · 归类" size 18 color "#cdbfa0"

                        # [2026-10-02 隐藏] 关键词×谜配对——generic 假说（丝线锁门/冰锥凶器），与本作"密室根本不存在、
                        # 备用钥匙+撒灰"的真相正面冲突；对照圣经判定不接，撤出，文件保留备查。

                        # [2026-10-02 隐藏] 自由配对证词找矛盾——Staffer Case 模板，generic 样例（管家厨房/女仆11点/
                        # 船医死亡时间10点半/门房登记簿/炉火记录）；本作"配对找矛盾"由双证矛盾指认屏承担。撤出。
                        # button:
                        #     action ShowTransient("free_contradiction_screen")
                        #     xfill True
                        #     ypadding 8
                        #     background None
                        #     hover_background "#3a3530"
                        #
                        #     hbox:
                        #         spacing 12
                        #         xalign 0
                        #
                        #         text "▸" size 20 color "#8b7355"
                        #         text "自由配对证词找矛盾" size 18 color "#cdbfa0"

                    null height 15

                    text "▎审讯与感知" size 16 color "#8b7355":
                        xalign 0
                        yoffset -5

                    null height 8

                    vbox:
                        spacing 6
                        xalign 0

                        if tb_sys_ready("interrogation_screen"):
                            button:
                                action ShowTransient("interrogation_screen", _zorder=250)
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "微表情审讯" size 18 color "#cdbfa0"

                        if tb_sys_ready("audio_reasoning_screen"):
                            button:
                                action ShowTransient("audio_reasoning_screen", _zorder=250)
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "听觉推理片段" size 18 color "#cdbfa0"

                        if tb_sys_ready("identity_deduction_screen"):
                            button:
                                action ShowTransient("identity_deduction_screen", _zorder=250)
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "身份交叉推断" size 18 color "#cdbfa0"

                        if testimony_review_entries():
                            button:
                                action ShowTransient("testimony_reliability_screen", _zorder=250)
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "证词回看" size 18 color "#cdbfa0"

                        if has("R09"):
                            button:
                                action ShowTransient("perjury_detection_screen", review=True, _zorder=250)
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "他在撒谎 · 拍桌反驳" size 18 color "#cdbfa0"

                        button:
                            action Function(say_monologue, "new_clue")
                            xfill True
                            ypadding 8
                            background None
                            hover_background "#3a3530"

                            hbox:
                                spacing 12
                                xalign 0

                                text "▸" size 20 color "#8b7355"
                                text "内心独白 · 软提示" size 18 color "#cdbfa0"

                        # [2026-10-25 移除] 证词交叉验证——原为 `NullAction()` + `sensitive False` 的灰字
                        #   「（暂未开放）」占位。它等于向玩家点明「这里本该有内容而缺」= 暴露缺口
                        #   （零分母：不暴露计数与缺口）；屏文件 testimony_cross_check 保留备查，⛔ 不上屏。
                        # [2026-10-02 隐藏] 证人技能——generic 样例，且时间线与本作冲突（写"死亡时间晚10点半/
                        # 管家11点打电话"，本作实为深夜3:00-3:30）；证人能力验证不由本作承载，对照圣经判定不接，撤出，文件保留备查。

                        # [2026-10-02 隐藏] 人格特质审讯（极乐迪斯科模板：属性刷成功率）与本作"玩家独立判断、无失败"
                        # 形态冲突，对照圣经判定不接；screen 文件保留备查。

                        # [2026-10-02 隐藏] 他说的和他的表情——generic 测试数据（witness_1/witness_2"我当时很冷静什么都没看见"），
                        # 与苍鸦城人物无关；本作情绪弱证据由微表情测谎(interrogation_screen)承担。撤出。
                        # button:
                        #     action ShowTransient("emotion_content_contrast_screen")
                        #     xfill True
                        #     ypadding 8
                        #     background None
                        #     hover_background "#3a3530"
                        #
                        #     hbox:
                        #         spacing 12
                        #         xalign 0
                        #
                        #         text "▸" size 20 color "#8b7355"
                        #         text "他说的和他的表情" size 18 color "#cdbfa0"

                        # [2026-10-03 隐藏] 法庭对质·拍桌反驳——courtroom_rebuttal 的 COURTROOM_SCENES 仍是
                        # generic 逆转裁判壳（suspect=木更津、"山部刑警是自杀"本作无此人、银质烛台/书房脚印、
                        # H07/H15 解释是编的）。d8 L4 段挂错位置的 call 已撤（绢代段基调是无可辩驳，不拍桌）。
                        # 真·麦卡托vs木更津互驳属 §7.2 P0 内容活，落在 d7_church L2，待单独设计数据。
                        # button:
                        #     action Call("start_courtroom", "final_confrontation")
                        #     xfill True
                        #     ypadding 8
                        #     background None
                        #     hover_background "#3a3530"
                        #
                        #     hbox:
                        #         spacing 12
                        #         xalign 0
                        #
                        #         text "▸" size 20 color "#8b7355"
                        #         text "法庭对质 · 拍桌反驳" size 18 color "#cdbfa0"

                    null height 15

                    text "▎追查真相" size 16 color "#8b7355":
                        xalign 0
                        yoffset -5

                    null height 8

                    vbox:
                        spacing 6
                        xalign 0

                        button:
                            action ShowTransient("quinn_works_screen", _zorder=250)
                            xfill True
                            ypadding 8
                            background None
                            hover_background "#3a3530"

                            hbox:
                                spacing 12
                                xalign 0

                                text "▸" size 20 color "#8b7355"
                                text "国名系列 · 十部" size 18 color "#cdbfa0"

                        if cognitive_filter_hotspots(current_filter_scene):
                            button:
                                action ShowTransient("cognitive_filter_screen")
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "换一种眼光 · 场景调查" size 18 color "#cdbfa0"

                        button:
                            # 🔴 2026-10-10 激活：思维内阁由「暂未开放」改为**可用**。
                            #   原为 NullAction() + sensitive False（灰化占位）。
                            #   激活依据＝该屏已改造为真实新交互（数据源 FORESHADOWING_POINTS
                            #   此前全库零引用 ⇒ 首次上屏，非重复）。
                            action ShowTransient("thought_cabinet_screen", _zorder=250)
                            xfill True
                            ypadding 8
                            background None
                            hover_background "#3a3530"

                            hbox:
                                spacing 12
                                xalign 0

                                text "▸" size 20 color "#8b7355"
                                # ⛔ 四不：⛔ 不写「R钥匙」「内化」等机制词，改玩家能懂的文案
                                # 2026-11-07 名词与底栏按钮、屏内标题统一为「伏笔日志」
                                # 同日再收：砍掉「· 此刻最想知道什么」——那是 10-10 的旧命名，
                                #   挂在「伏笔日志」后面读来偏长；屏内副标题已承担说明职责，
                                #   入口再带一个问句，等条目读旧后会变成没人应答的邀请。
                                text "伏笔日志" size 18 color "#cdbfa0"

                        button:
                            action ShowTransient("story_flowchart_screen", _zorder=251)
                            xfill True
                            ypadding 8
                            background None
                            hover_background "#3a3530"

                            hbox:
                                spacing 12
                                xalign 0

                                text "▸" size 20 color "#8b7355"
                                text "读法轨迹 · 你走过的路" size 18 color "#cdbfa0"

                        if tr_available():
                            button:
                                action ShowTransient("timeline_reconstruction_screen", _zorder=250)
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "时间线排序 · 事件重建" size 18 color "#cdbfa0"

                        # 多视点演示未接入剧情，保留原型，不在抽屉暴露示例。

                        if rewind_review_steps():
                            button:
                                action ShowTransient("rewind_review_screen")
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "死亡现场回溯" size 18 color "#cdbfa0"

                        # [2026-10-03 恢复] 海龟汤·对 U 谜团提问——题库已换本作真实 U（U11 时间轴空白/
                        # U14 黑色旅行包/U01 痛哭过度/U07 歪斜肖像画），是/否/无关/无法回答四态，
                        # "无法回答"传达理性边界（§1.7）；epilogue 不再 call（改玩家主动入口）。
                        button:
                            action Function(open_turtle_soup, "U11")
                            xfill True
                            ypadding 8
                            background None
                            hover_background "#3a3530"

                            hbox:
                                spacing 12
                                xalign 0

                                text "▸" size 20 color "#8b7355"
                                text "海龟汤 · 对未解之物提问" size 18 color "#cdbfa0"

                        button:
                            action ShowTransient("chat_dialogue_screen", _zorder=250)
                            xfill True
                            ypadding 8
                            background None
                            hover_background "#3a3530"

                            hbox:
                                spacing 12
                                xalign 0

                                text "▸" size 20 color "#8b7355"
                                text "手机聊天 · 实时对话" size 18 color "#cdbfa0"

                        # [2026-11-07 撤] 原「伏笔回收日志」→ 旧屏 foreshadowing_log_screen。
                        #   撤因＝① 与本目上方「伏笔日志」是同一功能两处入口；
                        #   ② 旧屏 fs3/fs4 在 L5 入口即给结论（圣经《约束 #9 详解》判定刀 ⇒ 代劳）。
                        #   旧屏文件保留备查。
                        # 复用当前手帐的线索页，不播放旧终局过场。
                        if renpy.get_screen("notebook_3d_screen") is not None:
                            button:
                                action [Function(_journal_jump_to_title, "未解之物"), Hide("toolbox_menu")]
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "翻到未解之物" size 18 color "#cdbfa0"

                        # [2026-10-02 隐藏] 客观日志——硬编 generic 时间线（22:15门房/23:00炉火熄灭），与本作死亡推定
                        # 深夜3:00-3:30 不符；本作没有门房登记/炉火记录玩法，对照圣经判定不接，撤出，文件保留备查。

                        # [2026-10-03 隐藏] 人物剪影——silhouette_gallery.rpy 是 generic 样例
                        # （仆人A/客人B/医生C/长子F/次子G，不是本作17人；revealed 硬编码不从对话抠）。
                        # 真 17 人双阶段揭名（日纱→椎月→绢代）未建前先撤出。
                        # button:
                        #     action ShowTransient("silhouette_gallery_screen")
                        #     xfill True
                        #     ypadding 8
                        #     background None
                        #     hover_background "#3a3530"
                        #
                        #     hbox:
                        #         spacing 12
                        #         xalign 0
                        #
                        #         text "▸" size 20 color "#8b7355"
                        #         text "人物剪影 · 逐个揭名" size 18 color "#cdbfa0"

                        # [2026-10-03 隐藏] 你到底是谁——identity_reveal.rpy 是 generic 样例且事实错误：
                        # 右边写"真实的你=木更津/案件中心"，与本作真相正面冲突（玩家操控的是香月，
                        #   木更津是侦探不是"你的真实身份"）；且静态屏随便点开即误导+剧透。
                        # 本作 §6.2 明禁"对玩家说你就是谁"，递归靠批注墙+收据，不需要这种屏。
                        # button:
                        #     action ShowTransient("identity_reveal_screen")
                        #     xfill True
                        #     ypadding 8
                        #     background None
                        #     hover_background "#3a3530"
                        #
                        #     hbox:
                        #         spacing 12
                        #         xalign 0
                        #
                        #         text "▸" size 20 color "#8b7355"
                        #         text "你到底是谁" size 18 color "#cdbfa0"

                    null height 15

                    text "▎时间与记忆" size 16 color "#8b7355":
                        xalign 0
                        yoffset -5

                    null height 8

                    vbox:
                        spacing 6
                        xalign 0

                        button:
                            action ShowTransient("loop_memory_screen", _zorder=250)
                            xfill True
                            ypadding 8
                            background None
                            hover_background "#3a3530"

                            hbox:
                                spacing 12
                                xalign 0

                                text "▸" size 20 color "#8b7355"
                                text "前世的记忆 · 时间循环" size 18 color "#cdbfa0"

                        button:
                            action ShowTransient("view_mode_switcher", _zorder=250)
                            xfill True
                            ypadding 8
                            background None
                            hover_background "#3a3530"

                            hbox:
                                spacing 12
                                xalign 0

                                text "▸" size 20 color "#8b7355"
                                text "科学/灵异 视角切换" size 18 color "#cdbfa0"

                        # [2026-10-02 隐藏] NPC日程表——只有管家一条 generic 排班（早8厨房/晚10偷打电话），
                        # 本作时间已由死亡推定深夜3:00-3:30/不在场证明时间线承载；对照圣经判定不接，撤出，文件保留备查。

                        # [2026-10-02 隐藏] 时间窗JUMP跨线——428 模板（同一天切多个时间窗、多人物线因果共享），
                        # 本作是单线六层演说、无跨线跳转；对照圣经判定不接，撤出，文件保留备查。

                        # [2026-10-02 隐藏] 跨线污染·因果共享——Never7/Remember11 模板（A线动作污染B线现场：花瓶碎了/
                        # 管家喝醉/窗户开着），全 generic 场景状态；本作是单线六层演说、无 A/B 双线，对照圣经判定不接，撤出。
                        # button:
                        #     action ShowTransient("cross_line_pollution_screen")
                        #     xfill True
                        #     ypadding 8
                        #     background None
                        #     hover_background "#3a3530"
                        #
                        #     hbox:
                        #         spacing 12
                        #         xalign 0
                        #
                        #         text "▸" size 20 color "#8b7355"
                        #         text "跨线污染 · 因果共享" size 18 color "#cdbfa0"

                        # [2026-10-02 隐藏] 守夜观察日志（generic 样例）——本作没有守夜玩法，"时间"已由死亡时间推定/
                        # 不在场证明时间线承载，对照圣经判定不接；screen 文件保留备查。

                    null height 15

                    text "▎周目与剧场" size 16 color "#8b7355":
                        xalign 0
                        yoffset -5

                    null height 8

                    vbox:
                        spacing 6
                        xalign 0

                        if meta_chat_review_lines():
                            button:
                                action ShowTransient("meta_chat_room_screen", _zorder=250)
                                xfill True
                                ypadding 8
                                background None
                                hover_background "#3a3530"

                                hbox:
                                    spacing 12
                                    xalign 0

                                    text "▸" size 20 color "#8b7355"
                                    text "对话室 · 当面说破" size 18 color "#cdbfa0"

                        button:
                            action ShowTransient("achievement_system_screen", _zorder=250)
                            xfill True
                            ypadding 8
                            background None
                            hover_background "#3a3530"

                            hbox:
                                spacing 12
                                xalign 0

                                text "▸" size 20 color "#8b7355"
                                text "成就" size 18 color "#cdbfa0"

                        # ⛔ 2026-10-06 反剧透门控：「推翻你的答案」(RETRO) 是二周目专属元推理系统。
                        #   原按钮无条件显示，玩家一周目开局就能点开——面板直接写着「你以为案子结束了？」、
                        #   列出 RF1–RF4 这些后期结论当可推翻前提，并可当场做 4 条证伪、每条 advance +1.0
                        #   把真相层从 L1 刷到 L5（提前触发后期色罩/辉光管「？？？」）＝ meta 剧透 + 刷层。
                        #   现以 can_enter_retro()（看完一周目假结局 E1 / 二周目起）为闸，未解锁完全不显示。
                        # 🔴 2026-10-10 撤下该按钮（原 `ShowTransient("retro_rebuild_screen")`）：
                        #   取证发现它指向的是**已封版的早期原型**（`systems/retro_rebuild.rpy:12-18`
                        #   横幅：「死屏组封版 · 2026-10-02 …… 本组无人 ShowScreen，保留仅为存档参考，
                        #   ⛔ 勿恢复」）。真·二周目证伪已由 `data/retro_cases.rpy` 的 RF1–RF4 ＋
                        #   `screen retro_falsify_screen` 承担，且**已在二周目开场自动走完**：
                        #   `script/d1_arrival.rpy:56` `call retro_intro_cutscene`（内含
                        #   `:635 call screen retro_falsify_screen()` 的 RF1–RF4 证伪 loop）。
                        #   ⇒ 该按钮是**封版时未一并清理的残留入口**：
                        #     ① 它打开的是旧原型（9 条单条点开即推翻），⛔ 不是真系统（4 条三选一判定）；
                        #     ② 真系统的形态是 `call screen`（`:748` 用 `Return("proceed")`），
                        #        ⛔ 不能用 `ShowTransient` 打开；
                        #     ③ 玩家在二周目开场**必经**该仪式，⛔ 不需要工具箱再给一个入口
                        #        （且重入会重播 `scene black` ＋ 5 句独白，不合工具箱语义）。
                        #   ⚠️ 若将来想给「重入证伪」入口，须**另建**一个只读回顾屏，
                        #      ⛔ 不可直接 `ShowTransient` 这两个屏中的任何一个。
                        #
                        # button:
                        #     action ShowTransient("retro_rebuild_screen")
                        #     xfill True
                        #     ypadding 8
                        #     background None
                        #     hover_background "#3a3530"
                        #
                        #     hbox:
                        #         spacing 12
                        #         xalign 0
                        #
                        #         text "▸" size 20 color "#8b7355"
                        #         text "推翻你的答案" size 18 color "#cdbfa0"

                        # [2026-10-03 隐藏] 三层线索合成——generic 壳（配方是"脚印+窗锁=凶手从窗户进出"等
                        # 与真相圣经正面冲突的占位），且圣经 C.3 明言双重读法"不作代码实现依据、正确实现是
                        # C.3b 手帐批注系统（已实装）"，合成屏属圣经判死的"提交判定"路线，撤出工具箱，文件保留备查。
                        #     action ShowTransient("three_layer_synthesis_screen")

                        # [2026-10-03 隐藏] 双版本事件对比——systems/dual_version_compare.rpy 的
                        # screen 是 generic 样例（书房窗户/烛台差异、"找到一个差异"按钮随机 add_clue
                        # 白领 H15/H07，破坏取证；🏠占位待美术）。真·双版本是 script/dual_version_compare.rpy
                        # 的 label（d5_makkato:129 二周目纯演出，麦卡托甩斗篷/香月盯背影），不走此屏。
                        # button:
                        #     action ShowTransient("dual_version_compare_screen")
                        #     xfill True
                        #     ypadding 8
                        #     background None
                        #     hover_background "#3a3530"
                        #
                        #     hbox:
                        #         spacing 12
                        #         xalign 0
                        #
                        #         text "▸" size 20 color "#8b7355"
                        #         text "双版本事件对比" size 18 color "#cdbfa0"

                        # [2026-10-06 隐藏] 旧「结案文书·鉴定书」入口（case_closure_screen）——
                        #   该屏是被 layer_closure_report 取代的旧版：从工具箱打开时 current_report_level
                        #   为 None，正文一片空白，而「提交鉴定书」按钮走 check_closure_report（"简化版：
                        #   直接通过"）每次无条件 advance_truth_layer(1.0)。玩家可在一周目开局反复点开、
                        #   无限提交，把真相层从 L1 刷到 L6，提前触发后期色罩/辉光管内容＝严重剧透+破环。
                        #   正典结案文书只在剧情层门由 open_closure_report("Lx") 自动 call，无工具箱入口。
                        #   文件 case_closure_report.rpy 保留备查，勿从此处恢复按钮。
                        # button:
                        #     action ShowTransient("case_closure_screen")
                        #     xfill True
                        #     ypadding 8
                        #     background None
                        #     hover_background "#3a3530"
                        #
                        #     hbox:
                        #         spacing 12
                        #         xalign 0
                        #
                        #         text "▸" size 20 color "#8b7355"
                        #         text "结案文书 · 鉴定书" size 18 color "#cdbfa0"

                        # [2026-10-03 隐藏] 家族关系网——family_tree.rpy 是 generic 样例且数据张冠李戴
                        # （家主写成"有马一"，实际是多侍摩；多侍摩写成伊都"次子"，实际是伊都之父；
                        #   菅彦写成同代三子，实际差一辈；只 4 人，手册要 17 人+随层标签+揭名）。
                        # 真 17 人关系网未建前先撤出，避免玩家看到错误家谱出戏；文件保留备查。
                        # button:
                        #     action ShowTransient("family_tree_screen")
                        #     xfill True
                        #     ypadding 8
                        #     background None
                        #     hover_background "#3a3530"
                        #
                        #     hbox:
                        #         spacing 12
                        #         xalign 0
                        #
                        #         text "▸" size 20 color "#8b7355"
                        #         text "家族关系网 · 谱系图" size 18 color "#cdbfa0"

                        # [2026-10-03 隐藏] 密室庄·记忆陈列馆——memory_chamber_screen 是 generic 占位壳：
                        # 示例物品写死、"木更津 香月"把两个角色拼错、唱片脑补成"隔壁弹琴"、
                        # 🏛️📦👥✨ emoji、"拿起查看/离开"空 Return。真·密室庄已收口到 script/manor.rpy
                        # （Q7 终局定稿 + bg 崩坏组），玩家走三周目不接受→世界崩坏→E6→manor 真入口。
                        # button:
                        #     action ShowTransient("memory_chamber_screen")
                        #     xfill True
                        #     ypadding 8
                        #     background None
                        #     hover_background "#3a3530"
                        #
                        #     hbox:
                        #         spacing 12
                        #         xalign 0
                        #
                        #         text "▸" size 20 color "#8b7355"
                        #         text "密室庄 · 记忆陈列馆" size 18 color "#cdbfa0"

                    null height 15

            # 关闭按钮
            # 🔴 2026-10-11 方案B（工具箱转常驻）：本屏入口由 ShowTransient 改 Show
            #   （notebook.rpy 手帐抽屉按钮）。常驻后 Return() 不再适用——它只结束交互、
            #   不关屏（modal 吞 ESC）⇒ 必须显式 Hide 本屏。
            #   预期副作用：33 个子屏的 Return() 结束时只清「子屏(transient)」、本屏保留
            #   ⇒ 统一「关子屏后回到工具箱」，消掉此前 26 塌回手帐／7 留在工具箱 的不一致。
            textbutton "关闭":
                action Hide("toolbox_menu")
                xalign 0.5
                text_color "#888"
                text_size 16
