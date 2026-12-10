# ============================================================================
# systems/time_loop_memory.rpy —— 时间循环记忆机制
# ----------------------------------------------------------------------------
# 灵感：Outer Wilds / The Sexy Brutale
# 周目之间保留"前世记忆"，有些线索只有带着前世记忆才能发现
# ============================================================================
init offset = -3


# ============================================================================
# 持久化数据：跨周目保留的记忆
# ============================================================================
default persistent.loop_memories = []


# ============================================================================
# 函数：记录一条前世记忆
# ============================================================================
init python:
    def record_loop_memory(memory_id, memory_text):
        """记录一条跨周目的记忆。"""
        if not hasattr(persistent, "loop_memories"):
            persistent.loop_memories = []

        # 避免重复
        for m in persistent.loop_memories:
            if m["id"] == memory_id:
                return

        persistent.loop_memories.append({
            "id": memory_id,
            "text": memory_text,
            "week": persistent.week_ever_reached,
        })

    def has_loop_memory(memory_id):
        """检查是否有某条前世记忆。"""
        if not hasattr(persistent, "loop_memories"):
            return False
        for m in persistent.loop_memories:
            if m["id"] == memory_id:
                return True
        return False

    def get_loop_memory_count():
        """获取已收集的前世记忆数量。"""
        if not hasattr(persistent, "loop_memories"):
            return 0
        return len(persistent.loop_memories)


# ============================================================================
# Screen：前世记忆回顾界面
# ============================================================================
screen loop_memory_screen():
    modal True
    zorder 100
    key "K_ESCAPE" action Hide("loop_memory_screen")

    add Solid("#1a1a1a", xysize=(1280, 720))

    # 标题
    text "🔄 前世的记忆":
        xalign 0.5
        yalign 0.05
        size 28
        color "#cdbfa0"
        bold True

    # 装饰线
    add "#b8924a" xalign 0.5 yalign 0.09 xsize 300 ysize 1

    # 说明
    text "这些是你之前发现的秘密——这一次，你记得了。":
        xalign 0.5
        yalign 0.12
        size 16
        color "#888"

    # 记忆列表
    frame:
        xalign 0.5
        yalign 0.18
        xsize 800
        ysize 500
        background "#2a2520"
        padding (25, 25, 25, 25)

        if not persistent.loop_memories:
            # 空状态
            text "🌫️":
                xalign 0.5
                yalign 0.4
                size 60
                color "#666"
            text "还没有前世记忆。第一次通关后再来看看吧。":
                xalign 0.5
                yalign 0.55
                size 18
                color "#888"
        else:
            # 记忆列表
            vbox:
                spacing 15
                xalign 0

                for m in persistent.loop_memories:
                    frame:
                        xfill True
                        background "#3a3530"
                        padding (15, 15, 15, 15)

                        has vbox
                        text "📜 第 [m['week']] 次记忆 · [m['id']]":
                            size 16
                            color "#8b7355"
                            bold True

                        null height 5

                        text m["text"]:
                            size 16
                            color "#f3e2bc"
                            line_leading 1.5

    # 关闭按钮
    textbutton "关闭":
        action Hide("loop_memory_screen")
        xalign 0.5
        yalign 0.93
        text_color "#888"
        text_size 16
