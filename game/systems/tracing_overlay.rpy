# ============================================================================
# systems/tracing_overlay.rpy —— 追记浮层系统（方案 C：对话框即时提醒 + 手帐完整档案）
# ----------------------------------------------------------------------------
# 归属：engineering-lead（UI 逻辑层）
# 依据：design/系统UX规格_手帐_倒带_空白时间.md §1.3 追记系统
#       v3.6 UI总设计 §1.1.3 追记浮层
#       2026-09-14 对话框改善5 + 方案C
#
# 方案 C 分工：
#   · 对话框（say screen）：显示「最新一条」追记浮层，即时提醒玩家有新追问
#   · 手帐详情页（notebook.rpy）：显示「全部历史」追记列表，完整档案
#
# 纪律（不可违反）：
#   ★ 追记只写「追问」，不写「结论」——由 CLUE_ANNOTATIONS 数据保证
#   ★ 追记只增不减——按 persistent.max_layer_ever 显现，回档不消失
#   ★ 追记浮层禁止弹窗感、禁止高亮、禁止音效、禁止红点——用入场动效替代
#   ★ 对话框浮层显示最新一条，玩家推进对话后自动消失（不阻塞）
# ============================================================================
init offset = -1

## ---- 追记浮层状态 ----
## latest_annotation: (clue_id, clue_title, text) 或 None
##   由 update_latest_annotation() 在层提升时设置；
##   由 say screen 读取并渲染；玩家推进后由 clear_latest_annotation() 清除。
## _seen_annotation_keys: set of (clue_id, threshold) 已提醒过的追记，
##   避免同一层提升反复提醒同一条。
default latest_annotation = None
default _seen_annotation_keys = set()


init python:

    def update_latest_annotation(new_layer):
        """层提升时调用：找出在 new_layer 新解锁的追记，取最新一条写入 latest_annotation。

        逻辑：
          1. 遍历 CLUE_ANNOTATIONS 所有 (cid, [(threshold, text), ...])
          2. 筛选 threshold == new_layer 的条目（即在这一层恰好解锁的）
          3. 跳过已在 _seen_annotation_keys 中标记过的
          4. 取最后一条（按 cid 字典序 + 列表序，视为「最新」）
          5. 写入 latest_annotation = (cid, clue_title, text)
          6. 标记 (cid, threshold) 到 _seen_annotation_keys

        若 new_layer 没有新追记，latest_annotation 保持 None（不清除旧值，
        旧值由 say screen 推进后清除）。
        """
        global latest_annotation, _seen_annotation_keys
        from store import CLUE_ANNOTATIONS, clue_meta

        candidates = []
        for cid, ann_list in CLUE_ANNOTATIONS.items():
            for threshold, text in ann_list:
                if threshold == new_layer:
                    key = (cid, threshold)
                    if key not in _seen_annotation_keys:
                        title = clue_meta.get(cid, {}).get("title", cid)
                        candidates.append((cid, title, text, threshold))

        if candidates:
            # 取最后一条视为最新
            cid, title, text, threshold = candidates[-1]
            latest_annotation = (cid, title, text)
            _seen_annotation_keys.add((cid, threshold))
        # 若无新追记，不改动 latest_annotation（旧值由 say screen 清除）


    def clear_latest_annotation():
        """玩家推进对话后调用：清除对话框追记浮层。

        不影响手帐详情页的追记列表（手帐从 visible_annotations() 实时读取）。
        """
        global latest_annotation
        latest_annotation = None


    def get_latest_annotation():
        """供 say screen 读取：返回 (clue_id, clue_title, text) 或 None。"""
        return latest_annotation


## ===========================================================================
## 追记浮层入场动画（1.2 秒：暗金细线展开 → 文字升起）
## ---------------------------------------------------------------------------
## 实现方式：screen 内用 Fixed 包含「细线 Solid」+「文字 Text」，
##   细线 0→900px 展开（0.4s），文字延迟 0.3s 后淡入升起（0.5s），
##   总时长约 0.8s 可见 + 0.4s 缓冲 = 1.2s 完整入场。
## 此处提供两个原子 transform 供 screen 组合使用。
## ===========================================================================

## 暗金细线：从左到右展开（0.4 秒）
transform tracing_line_expand:
    xsize 0
    linear 0.4 xsize 900

## 追记文字：延迟 0.3 秒后淡入 + 从下方升起（0.5 秒）
transform tracing_text_rise:
    alpha 0.0
    yoffset 8
    pause 0.3
    linear 0.5 alpha 1.0
    linear 0.5 yoffset 0

## 整体容器淡入（兜底，防止子 transform 不同步时闪烁）
transform tracing_fade_in:
    alpha 0.0
    linear 0.3 alpha 1.0


## ===========================================================================
## 追记浮层 screen（供 say screen 用 use 调用）
## ---------------------------------------------------------------------------
## 参数 ann = (clue_id, clue_title, text)
## 视觉：深褐底 #1a140c（2026-11-19 第四刀由米白改暗）+ 暗金描边 + Serif Light 22/26px（切图 900×120 九宫格）
## 入场：1.2 秒（暗金细线展开 0.4s → 文字延迟 0.3s 后淡入升起 0.5s）
## 定位由调用方（say screen）负责，本 screen 只渲染内容。
##
## 🔴 2026-11-17 自适应高度（真机截图复核发现并修）：
##   原 fixed 写死 ysize 120，而字号随 preferences.text_size_scale 缩放
##   （设置面板五档 0.75/1.0/1.25/1.5/1.75）。实测「特大 1.5」「最大 1.75」
##   下正文下半截掉出纸框、压在暗底上不可读。
##   改法：frame 由内容撑高，锚点沿用 ypos 1.0 + yanchor 1.0，底边仍锚
##   「屏幕底 -64」；顶边细线展开动画移入 frame 顶部。任意字号/换行都不裁字。
##   ⚠ 已实测排除两种写法：① 外层套全屏 fixed → 挤动 say screen、正文下移；
##   ② frame 内放多个子项 → 被包进 greedy Fixed、框撑满全屏。
## ===========================================================================
screen tracing_overlay(ann):

    ## 🔴 2026-11-19 定位改到「对话框上沿之外」（原：框内底部）。
    ##   原因（真机截图实证 _shot_anno.png）：正文区宽 1400 后，132–190 高的
    ##   米白便签压在框内会盖住第 2–3 行正文；而框高已缩到 240（1.0 档），
    ##   框内根本没有能同时容纳「正文 + 追记」的余量（那需要 ~400px，正好
    ##   与主人「对话框太大」的要求冲突）。
    ##   新锚点：右对齐（右缘留 60px）、底边贴在框顶上方 14px —— 不压正文、
    ##   不压名牌（名牌在左 360–620，便签左缘 960）、不压右下快捷栏。
    ##   仍保留「贴近对话框」的相对关系：便签紧贴在案卷上沿外，像夹在卷宗上的纸条。
    $ _ts = getattr(preferences, "text_size_scale", 1.0)
    $ _box_top = config.screen_height - saywindow_height(_ts)
    $ _ov_x = config.screen_width - 900 - 60
    $ _ov_y = _box_top - 14

    ## 定位口径（自 2026-11-19 起）：xpos 右对齐、ypos 框顶、yanchor 1.0 锚底。
    ## ⛔ 不要再套全屏 fixed：1080 高的子元素会挤动 say screen 布局
    ##   （实测正文下移 8px、直接压到浮层上沿）。
    ## ⚠ fit-content 上用 yalign 会退化贴顶，故用绝对 ypos + yanchor 1.0。
    if renpy.loadable("images/ui/ui_tracing_overlay.png"):
        ## 切图可用：高度随字号/换行自适应（2026-11-17）
        frame:
            xpos _ov_x
            xsize 900
            ypos _ov_y
            yanchor 1.0
            padding (0, 0)
            background Frame("images/ui/ui_tracing_overlay.png", 8, 8)

            ## ⛔ frame 只放一个子项：多子项会被包进 greedy Fixed → 框被撑成全屏。
            ## 故细线 + 文字都放进同一个 vbox（细线占第一行，文字整体缩进 16）。
            vbox:
                xsize 900
                spacing 0

                ## 入场动画①：顶部暗金细线从左到右展开（0.4s，覆盖静态描边的上边）
                add Solid("#b8924a"):
                    xsize 900
                    ysize 2
                    at tracing_line_expand

                ## 细线 2px + 空隙 12px = 原上内边距 14px
                null height 12

                ## 入场动画②：文字内容延迟 0.3s 后淡入 + 从下方升起（0.5s）
                vbox:
                    xpos 16
                    xsize 868
                    spacing 8
                    at tracing_text_rise

                    ## 追记标题行：▪ 追记 · [线索标题]（22px，暗金）
                    text "▪ 追记 · [ann[1]]":
                        font serif_font("tracing", preferences.text_size_scale)
                        size int(22 * preferences.text_size_scale)
                        color "#c9a75a"
                        kerning 1

                    ## 追记正文：只写追问，不写结论（26px Serif Light，深棕）
                    text "[ann[2]]":
                        font serif_font("tracing", preferences.text_size_scale)
                        size int(26 * preferences.text_size_scale)
                        color "#e3d9c4"
                        line_spacing 4

                ## 底部内边距（等价原 120 高的下留白）
                null height 14
    else:
        ## 2026-09-14 P2-9 兜底：切图缺失时维持原固定 120 观感
        ##   （Solid 米白底 + 四边暗金描边，0 外部依赖）
        ## 🔴 2026-11-19 第四刀（B 案）：兜底色随切图同步改暗（米白 → #1a140c），
        ##   否则切图缺失时回到「亮便签」与暗色 UI 打架。文字色见下方两处 text。
        fixed:
            xpos _ov_x
            xsize 900
            ysize 120
            yanchor 1.0
            ypos _ov_y

            ## 深褐底（#1a140c，与切图内部一致）
            add Solid("#1a140c"):
                xsize 900
                ysize 120

            ## 暗金描边（四边 1px，SDK 无 Frame outline，用 4 个 Solid 模拟）
            add Solid("#b8924a"):
                xsize 900
                ysize 1
                ypos 0
            add Solid("#b8924a"):
                xsize 900
                ysize 1
                ypos 119
            add Solid("#b8924a"):
                xsize 1
                ysize 120
                xpos 0
            add Solid("#b8924a"):
                xsize 1
                ysize 120
                xpos 899

            ## 入场动画①：顶部暗金细线从左到右展开（0.4s）
            add Solid("#b8924a"):
                xsize 0
                ysize 2
                ypos 0
                at tracing_line_expand

            ## 入场动画②：文字延迟 0.3s 后淡入 + 升起
            vbox:
                xpos 16
                ypos 14
                xsize 868
                spacing 8
                at tracing_text_rise

                text "▪ 追记 · [ann[1]]":
                    font serif_font("tracing", preferences.text_size_scale)
                    size int(22 * preferences.text_size_scale)
                    color "#c9a75a"
                    kerning 1

                text "[ann[2]]":
                    font serif_font("tracing", preferences.text_size_scale)
                    size int(26 * preferences.text_size_scale)
                    color "#e3d9c4"
                    line_spacing 4
