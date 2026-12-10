# ============================================================================
# systems/ai_brain/brain_main.rpy —— AI 角色对话入口（2026-09-18 原型）
# ----------------------------------------------------------------------------
# ★ 用法：剧情内任意处 `call ai_chat("kisarazu")` 即可进入与木更津的对话。
#   可用角色码见 brain_characters.rpy 的 AI_CHARACTERS 键：
#     "kisarazu" 木更津悠也 ｜ "makkato" 麦卡托鲇
#     "mitsue" 今镜雾绘    ｜ "shizuma" 今镜静马
# ★ 对话结束返回后，可读取：
#     ai_sessions[char]  对话记录（含 AI 回复，可接入手帐「访谈录」）
#     ai_last_clue       规则层命中的线索事件 cid（若有）
# ★ 开发自测：主菜单/任意处 `call ai_chat_demo`（不污染正剧）。
# ★ 配置：见 brain_core.rpy 的 ai_config（enabled/base_url/model）。
# ============================================================================

init python:
    def set_story_day(day):
        day = int(day)
        store.saved_story_day = day
        store.ai_config["current_day"] = day

    def sync_story_day_to_chapter(title):
        # Shared by chapter saves and pre-date-field saves. Leave unknown titles unchanged.
        # Epilogue saves use the final investigation day for legacy date recovery.
        titles = {"第一日": 1, "第二日": 2, "第三日": 3, "第四日": 4,
                  "第五日": 5, "第六日": 6, "第七日": 7, "尾声": 7, "序章": 1}
        day = titles.get(title)
        if day is not None:
            set_story_day(day)

    def restore_story_day():
        day = store.saved_story_day
        if day is None:
            sync_story_day_to_chapter(store.current_chapter)
        else:
            set_story_day(day)


label ai_chat(char="kisarazu", day=None):
    if day is not None:
        $ set_story_day(day)
    $ ai_open_session(char)
    $ _AIRuntime.vadj = renpy.ui.adjustment()
    call screen ai_chat_screen(char)
    $ ai_close_session(char)
    $ _AIRuntime.vadj = None
    return

label ai_chat_demo:
    scene black
    "——你想与某人谈谈。"
    call ai_chat("kisarazu")
    "你结束了这场对话。"
    if ai_last_clue:
        "（手帐似乎多了些什么……）"
    call ai_chat("makkato")
    call ai_chat("mitsue")
    call ai_chat("shizuma")
    return
