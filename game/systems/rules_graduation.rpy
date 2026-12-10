# ============================================================================
# systems/rules_graduation.rpy —— 毕业考试：归纳这座馆的三条底层规则
# ----------------------------------------------------------------------------
# 灵感：寒蝉鸣泣之时 规则X/Y/Z
# 三周目终局。答案不是"凶手是谁"，而是使六层归因得以成立的元规则：
#   规则一（现象恒定）：死者、顺序、比拟对应从不改变，变的只是解释；
#   规则二（叙述污染）：你读到的一切经过香月之手——他占据"叙述者"；
#   规则三（递归无顶）：每个答案都预设一个写下答案的人——绢代之上有香月，香月之上有你。
# UI：关键词组句（点碎片进槽），不是自由输入。伪碎片来自被推翻的 L1–L3。
# 判定：集合匹配（不卡顺序）；错了静默失败、换措辞，不卡死、不唯一堵死。
# ============================================================================
init offset = -3

# 三槽：每槽是一组"必选碎片 id"，玩家把碎片点进对应槽即可（不卡顺序）。
define GRAD_RULE_SLOTS = [
    {
        "name": "规则一 · 什么从不改变",
        "must": {"phenom_dead", "phenom_quinn"},
    },
    {
        "name": "规则二 · 你的眼睛被谁借走",
        "must": {"narrator_pen"},
    },
    {
        "name": "规则三 · 谁给的答案",
        "must": {"recursive_you"},
    },
]

# 碎片池：左列可点，点中后进当前槽。标 ★ 的是正确碎片，其余是被推翻的下层伪规则。
define GRAD_FRAGMENTS = [
    # —— 正确碎片 ——
    {"id": "phenom_dead", "text": "死者是谁、哪天死、什么死法——从不改变", "correct": True},
    {"id": "phenom_quinn", "text": "每一具尸体对应哪部奎因——从不改变", "correct": True},
    {"id": "narrator_pen", "text": "你读到的一切，都经过香月之手", "correct": True},
    {"id": "recursive_you", "text": "每个答案背后，都有一个写下答案的人", "correct": True},
    # —— 伪碎片（来自被推翻的 L1–L3，看似合理实则是下层归因）——
    {"id": "fake_stage", "text": "这是一场演出，木更津说的就是真相", "correct": False},
    {"id": "fake_lock", "text": "密室是机械手法，从外面用丝线锁的", "correct": False},
    {"id": "fake_mist", "text": "凶手是雾绘，比拟杀人的凶手就是她", "correct": False},
    {"id": "fake_time", "text": "证词都被时间错位污染了", "correct": False},
    {"id": "fake_end", "text": "真相只在最后一刻才会自己显现", "correct": False},
    {"id": "fake_out", "text": "凶手是外面闯进来的人", "correct": False},
]

default grad_slots = [[], [], []]   # 三槽各放碎片 id
default grad_review_available = False
default grad_cursor = 0             # 当前往哪一槽放


init python:
    def grad_slot_ok(slot_idx):
        """该槽必须正好是必选碎片（不计顺序，混入伪碎片不通过）。"""
        need = GRAD_RULE_SLOTS[slot_idx]["must"]
        have = set(grad_slots[slot_idx])
        return have == need

    def grad_all_ok():
        return all(grad_slot_ok(i) for i in range(3))

    def grad_put(frag_id):
        """把碎片点进当前槽；再次点同一块则从它所在的槽取回。"""
        for slot in grad_slots:
            if frag_id in slot:
                slot.remove(frag_id)
                return
        grad_slots[grad_cursor].append(frag_id)


    def grad_review_toggle(slots, cursor, frag_id):
        # Return a new draft, never touch the story answer.
        if any(frag_id in slot for slot in slots):
            return tuple(tuple(fid for fid in slot if fid != frag_id) for slot in slots)
        return tuple(slot + (frag_id,) if i == cursor else slot for i, slot in enumerate(slots))

    def grad_review_submit(slots):
        if all(set(slot) == rule["must"] for slot, rule in zip(slots, GRAD_RULE_SLOTS)):
            renpy.notify("你归纳出了这些规则。")
        else:
            renpy.notify("你拼出了一个版本。")


screen rules_graduation_screen(review=False):
    modal True
    zorder 200
    default review_slots = ((), (), ())
    default review_cursor = 0
    $ shown_slots = review_slots if review else grad_slots
    $ shown_cursor = review_cursor if review else grad_cursor
    key "game_menu" action (Hide("rules_graduation_screen") if review else Return("leave"))
    add Solid("#0a0a0a", xysize=(config.screen_width, config.screen_height))

    text "—— 毕业考试 · 归纳这座馆的三条底层规则 ——":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    text "答案不是「凶手是谁」。把碎片点进槽里——什么从不改变？你的眼睛被谁借走？谁给的答案？":
        xalign 0.5 yalign 0.105 size 14 color "#888"

    # 左：碎片池
    frame:
        xalign 0.08 yalign 0.18 xsize 480 ysize 500 background "#15120e" padding (18, 18, 18, 18)
        has vbox
        text "碎片池（点选放入，再点取回）：":
            size 15 color "#8b7355" bold True
        null height 10
        vbox spacing 8:
            for f in GRAD_FRAGMENTS:
                $ _in = any(f["id"] in shown_slots[i] for i in range(3))
                $ _fc = "#6b5d48" if _in else "#cdbfa0"
                textbutton "[f['text']]":
                    xsize 440
                    action (SetScreenVariable("review_slots", grad_review_toggle(review_slots, review_cursor, f["id"])) if review else Function(grad_put, f["id"]))
                    text_size 13
                    text_color _fc

    # 右：三槽
    frame:
        xalign 0.62 yalign 0.18 xsize 520 ysize 500 background "#15120e" padding (18, 18, 18, 18)
        vbox spacing 14:
            for i in range(3):
                $ _ok = set(shown_slots[i]) == GRAD_RULE_SLOTS[i]["must"]
                $ _okc = "#9ab89a" if _ok else "#b8924a"
                vbox:
                    xsize 480
                    text "[GRAD_RULE_SLOTS[i]['name']]":
                        size 15 color _okc bold True
                    for fid in shown_slots[i]:
                        $ _ft = next((f["text"] for f in GRAD_FRAGMENTS if f["id"] == fid), fid)
                        text "· [_ft]":
                            size 12 color "#888"
                    textbutton ("← 当前规则" if shown_cursor == i else ("选择规则一", "选择规则二", "选择规则三")[i]):
                        id ("grad_select_%d" % i)
                        action (SetScreenVariable("review_cursor", i) if review else SetVariable("grad_cursor", i))
                        text_size 12
                        text_color "#cdbfa0"

    hbox:
        xalign 0.5 yalign 0.92 spacing 30
        textbutton "提交我归纳的三条规则":
            action (Function(grad_review_submit, review_slots) if review else Return("submit"))
            text_size 16 text_color "#cdbfa0"
        textbutton "先不答，离开":
            action (Hide("rules_graduation_screen") if review else Return("leave"))
            text_size 14 text_color "#888"
