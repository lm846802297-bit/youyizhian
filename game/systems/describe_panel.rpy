# ============================================================================
# systems/describe_panel.rpy —— 描述框（R01 追问交互 · renpy.input 版）
# ----------------------------------------------------------------------------
# 归属：engineering-lead（UI 逻辑层）
# 依据：design/script/重写草案/G2_G5_拍板建议.md §1.4
#       YYZA/game/script/d4_sizuma.rpy node_n1_desc_prompt
#
# 背景：Ren'Py 8.5.3 无 `renpy.inputbox` 内建 API（实测 AttributeError）。
#       正确 API 是 `renpy.input(prompt, default="", ..., screen="describe_panel")`，
#       screen 参数可传入自定义 screen，只要求 screen 内有 `input id="input"` 组件。
#       本文件把原 screens.rpy 内建 `input` screen 的样式升级为暗调、Serif 正体，
#       与 notebook.rpy 视觉一致。
#
# 用法（script 层）：
#     $ player_desc = renpy.input(
#         "凶手把第三颗头，藏在了哪里？",
#         screen="describe_panel",
#     ) or ""
#
# ★ 铁律（承接 notebook.rpy）：暗调、accent 金色、不出现系统腔提示、不出现数字分母。
# ============================================================================
init offset = -1

init python:
    import re as _n1_re
    import unicodedata as _n1_ud

    # 接受同一个藏处的常见说法，不把「棺内」当成「遗体之内」。
    _n1_body = r"(?:(?:多侍摩|棺材里|棺里|棺中|棺内|无头|無頭)的?)?(?:死尸|死屍|尸体|屍體|尸身|屍身|遗体|遺體|死者|死人|尸|屍)"
    _n1_inside = r"的?(?:(?:腹腔|胸腔|肚子|腹部)(?:里|裏|裡|内|內|中)?|里头|裏頭|裡頭|里面|裏面|裡面|内部|內部|之中|当中|當中|体内|體內|[里裏裡内內中])"
    _n1_intro = r"(?:(?:我(?:想|猜|觉得|覺得|认为|認為)|其实|其實|应该|應該|大概|可能|就是|而是|而在|所以|就|应该是|應該是))*"
    _n1_subject = r"(?:(?:凶手|兇手|他|她)?(?:把|将|將)?(?:那颗头|那顆頭|第三颗头|第三顆頭|人头|人頭|头|頭)?(?:被|给|給)?)"
    _n1_loc = _n1_re.compile(
        _n1_intro + _n1_subject + r"(?:就|应该|應該|可能|大概)?(?:是|便是)?"
        r"(?:(?:[藏塞放装裝]在|在)?"
        + _n1_body + _n1_inside
        + r"(?:藏着|藏著)?|(?:[藏塞放装裝]进|[藏塞放装裝]進|置入|藏入)(?:了)?"
        + _n1_body + r"(?:" + _n1_inside + r")?)(?:吧|呢|的)?"
    )

    def n1_matches_body_location(answer):
        """一条肯定的藏处描述；允许先排除另一处，再给出答案。"""
        answer = _n1_re.sub(r"\s+", "", _n1_ud.normalize("NFKC", answer))
        if not answer or "?" in answer or "还是" in answer or "還是" in answer:
            return False
        clauses = [c.strip('“”「」『』"') for c in _n1_re.split(r"[,。.!！;；:：、]|(?:而是)", answer) if c]
        if not clauses:
            return False
        # 若有解释，允许「不是某处，而是……」或末尾「因为……」；不把提到答案当成选定答案。
        while clauses and clauses[0].startswith(("不是", "不在", "并非", "並非", "没在", "沒在")):
            if _n1_loc.fullmatch(_n1_re.sub(r"^(?:不是|不在|并非|並非|没在|沒在)", "", clauses[0])):
                return False
            clauses.pop(0)
        if len(clauses) == 2 and clauses[1].startswith(("因为", "因為")):
            clauses.pop()
        return len(clauses) == 1 and _n1_loc.fullmatch(clauses[0]) is not None

screen describe_panel(prompt="请描述："):
    modal True

    # ---- 底：半透明遮罩（覆盖画面，聚焦输入）----
    add Solid("#060504cc")

    frame:
        xalign 0.5
        yalign 0.5
        xsize 900
        padding (40, 32)
        background "#121009e8"

        vbox:
            spacing 20

            # ── 问题（Serif 正体，克制不喧闹）──
            text prompt:
                size 22
                font "fonts/SourceHanSerifSC-Regular.otf"
                color "#f3e2bc"
                xalign 0.5

            # ── 分隔线（accent 金色淡出）──
            add Solid("#b8924a55"):
                xsize 320
                ysize 1
                xalign 0.5

            # ── 输入控件（renpy.input 需要 id="input" 才能路由键盘事件）──
            input id "input":
                xfill True
                xmaximum 820
                xalign 0.5
                color "#ece7dd"
                size 20
                font "fonts/SourceHanSansCN-Regular.otf"
