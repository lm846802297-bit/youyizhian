# ============================================================================
# 一次性探针：验证 ch25 三句改动文（{fact}/{claim} 嵌入 say 语句 / kozuki 台词）
# 能被真实渲染管线接受（Text.size() 强制 tokenize + 布局，不启 persistent、不写存档）。
# env 门控：未设 YYZA_CH25_TAGPROBE ⇒ _armed 恒 False ⇒ 三句照常渲染但零副作用。
# 跑完即删（不入仓库）。log 落 basedir 下 _tmp_ch25_tagprobe_result.txt。
# ============================================================================
init python:
    import os as _ct_os
    _ct_armed = bool(_ct_os.environ.get("YYZA_CH25_TAGPROBE"))
    _CT_LOG = _ct_os.path.join(config.basedir, "_tmp_ch25_tagprobe_result.txt")

screen _ct_result_screen():
    modal True
    add Solid("#101010", xysize=(config.screen_width, config.screen_height))
    vbox:
        xalign 0.5
        yalign 0.5
        spacing 8
        text "[_ct_summary]":
            size 20 color "#cdbfa0" xalign 0.5

label _ct_tagprobe_label:
    python:
        _p = 0
        _f = 0
        def _T(tag, cond, detail=""):
            global _p, _f
            if cond: _p += 1
            else: _f += 1
            try:
                with open(_CT_LOG, "a", encoding="utf-8") as fh:
                    fh.write(("[PASS] " if cond else "[FAIL] ") + tag + "  " + detail + "\n")
            except Exception:
                pass

        try:
            open(_CT_LOG, "w", encoding="utf-8").close()
        except Exception:
            pass

        _tags = config.custom_text_tags
        _T("T1 fact/claim 已注册", "fact" in _tags and "claim" in _tags,
           "| keys=%r" % (sorted(_tags.keys()),))

        # 三句改动文 —— 与 ch25 实际文本一致（say 语句最终走 Text 渲染）
        _cases = [
            ("L321", "（{fact}持统院的眉毛抖了一下{/fact}，{claim}看样子我应该是说中了{/claim}。）"),
            ("L327", "（但我看到{fact}他闪烁的眼神{/fact}，{claim}更确信自己的想法无误{/claim}。）"),
            ("L355", "{claim}凶手就是你{/claim}！"),
        ]
        for _name, _s in _cases:
            try:
                _d = Text(_s, style="say_dialogue")
                _d.size()          # 强制 tokenize + 布局 ⇒ 触发 _fact_tag/_claim_tag
                _ok = True
                _err = ""
            except Exception as e:
                _ok = False
                _err = " %r" % (e,)
            _T("T2 %s 渲染不抛异常" % _name, _ok, _err)

        _ct_summary = "PASS %d / FAIL %d" % (_p, _f)
        try:
            with open(_CT_LOG, "a", encoding="utf-8") as fh:
                fh.write("=== END: %s ===\n" % _ct_summary)
        except Exception:
            pass

    $ renpy.quit()
    return
