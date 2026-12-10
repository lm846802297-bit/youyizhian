# ============================================================================
# systems/emotion_content_contrast.rpy —— 情绪-内容矛盾分析
# ⛔⛔ 已封版（2026-10-02）——generic 测试数据（witness_1/witness_2"我当时很冷静什么都没看见"），
#   与苍鸦城人物无关；工具箱入口已注释隐藏。本作情绪弱证据由微表情测谎(interrogation_screen)承担。
# 升级微表情系统：证人嘴上说的和脸上表现的不一致
# ============================================================================
init offset = -3

# 测试数据：证人证词 + 情绪表情
define TESTIMONY_WITH_EMOTION = [
    {
        "id": "witness_1",
        "text": "我当时很冷静，什么都没看见。",
        "emotion": "紧张（眉毛上扬，眼神躲闪）",
        "contradiction": "嘴上说冷静，但表情很紧张——他在隐瞒什么。",
    },
    {
        "id": "witness_2",
        "text": "我和死者关系很好，听到消息我很伤心。",
        "emotion": "平静（嘴角没有笑意，眼神空洞）",
        "contradiction": "嘴上说伤心，但表情很平静——他和死者的关系可能没那么好。",
    },
]

default selected_witness = None

init python:
    def analyze_emotion_contrast(witness_id):
        """分析情绪和内容的矛盾"""
        global selected_witness
        selected_witness = witness_id
        # 找到对应证人
        for w in TESTIMONY_WITH_EMOTION:
            if w["id"] == witness_id:
                renpy.notify("🔍 分析结果：" + w["contradiction"])
                return


screen emotion_content_contrast_screen():
    modal True
    zorder 100
    add Solid("#1a1a1a", xysize=(1280, 720))

    text "🔍 情绪-内容矛盾分析":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 350 ysize 1
    text "证人嘴上说的和脸上表现的不一致——找出矛盾点":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 证人列表
    frame:
        xalign 0.5 yalign 0.2 xsize 900 ysize 600 background "#2a2520" padding (25, 25, 25, 25)
        vbox spacing 20:
            for witness in TESTIMONY_WITH_EMOTION:
                button:
                    action Function(analyze_emotion_contrast, witness["id"])
                    xfill True padding (15, 15, 15, 15)
                    background "#3a3530" hover_background "#cdbfa0"
                    vbox spacing 8:
                        text "💬 证词：" + witness["text"]:
                            size 16 color "#f3e2bc"
                        text "😐 表情：" + witness["emotion"]:
                            size 14 color "#888"

    textbutton "关闭":
        action Return() xalign 0.5 yalign 0.94 text_color "#888" text_size 14
