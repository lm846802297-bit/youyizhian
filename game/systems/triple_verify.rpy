# ============================================================================
# systems/triple_verify.rpy —— 三人成组验证锁定
# 灵感：奥伯拉丁的回归
# 填3条R钥匙，一次性验真，全对锁定，错了不提示哪条错
# ============================================================================
init offset = -3

default verify_slots = [None, None, None]
default verify_slot_index = 0  # 当前要填的槽位

# 正确的三人成组答案（对照圣经 L490：L5 铁三角 = R11+R12+R13，缺一不可）
# 这三条不是物证，是香月（执笔者）在终章自己写下的三句元自我指认。
define CORRECT_TRIPLE = ["R11", "R12", "R13"]

# R钥匙列表：三句必选 + R14~R17 说明项（圣经：说明项只加分、填进三槽不算）
# 🔴 2026-10-10 修（四不）：
#   · ⛔ 移除玩家面上的 "（佐证，非铁三角）"——"铁三角"是 L5 机制词，属开发者术语；
#     改为面向玩家、不出戏的说法（"……这句话还不能立住这一层"）。
#   · ⛔ 渲染时不再拼 key_id 前缀（原 :106 `key["id"] + " · " + key["name"]` 会显示 R##）。
define AVAILABLE_R_KEYS = [
    {"id": "R11", "name": "「我没有回头」——她从未被证实"},
    {"id": "R12", "name": "「我一开始就知道你的身份」——知情不报"},
    {"id": "R13", "name": "「——闭幕。」——主谋即神"},
    {"id": "R14", "name": "咖啡馆「正好就在」——这一句还不能立住这一层"},
    {"id": "R15", "name": "奎因签名权归香月——这一句还不能立住这一层"},
    #   🔴 2026-10-10 修（线索语义检查器 REACHABLE）：原写「麦卡托之死的受益者——这一句还不能立住这一层」，
    #      ⛔ 丢失了注册表 R16 的核心语义（`data/clues.rpy:151`「最大受益者」：
    #      **麦卡托是孪生哥哥龙树赖家，与香月同为椎月之子、同在继承顺位上；他一死，香月便成了最大受益者**）。
    #      ⇒ 只写"受益者"玩家读不出「为何是他」；补回**孪生／同顺位**这一支点。
    {"id": "R16", "name": "他与我流着同样的血，又同在一张继承顺位上——他一死，我便成了最大受益者"},
]

init python:
    def _tv_label(slot_text):
        """渲染层剥离开发者编号（四不 C4）。

        `verify_slots` 内部存 "R11 · 「我没有回头」——她从未被证实"，
        ⛔ 但 R##/H## 编号不得上玩家面。此处只砍掉前缀，⛔ 不改存储值
        （:44 的 `slot.split(" · ")[0]` 判定逻辑仍依赖它）。
        """
        if not slot_text:
            return slot_text
        parts = slot_text.split(" · ", 1)
        return parts[1] if len(parts) > 1 else slot_text

    def fill_verify_slot(key_id, key_name):
        """把R钥匙填入当前槽位"""
        global verify_slot_index
        if verify_slot_index < 3:
            verify_slots[verify_slot_index] = key_id + " · " + key_name
            verify_slot_index += 1
            renpy.restart_interaction()
        else:
            # 槽已填满还在点钥匙——静默无反应会让玩家以为坏了
            renpy.notify("已经放满了——点「摆齐了，立住它」，或先「重置」再来。")

    def triple_verify_review_ready():
        return getattr(store, "layer", 0) >= 5 and all(has(cid) for cid in CORRECT_TRIPLE)

    def reset_verify_slots():
        store.verify_slots = [None, None, None]
        store.verify_slot_index = 0

    def close_triple_verify_review():
        reset_verify_slots()
        renpy.hide_screen("triple_verify_screen")

    def check_triple_verify(review=False):
        """检查三人成组是否正确"""
        global verify_slots, verify_slot_index
        if review and not triple_verify_review_ready():
            close_triple_verify_review()
            return
        # 提取钥匙ID
        selected = []
        for slot in verify_slots:
            if slot:
                selected.append(slot.split(" · ")[0])

        # 检查是否填满
        if len(selected) < 3:
            renpy.notify("还有空着的地方——先都放上。")
            return

        # 旧存档可能已在提前打开的画面中；未收集的条目不能验真。
        if not all(has(cid) for cid in selected):
            reset_verify_slots()
            renpy.notify("有些话还没听到。先往下看。")
            renpy.restart_interaction()
            return

        # 检查是否全对（不提示哪条错；贴圣经：错了=停在这一层，可重排，不惩罚）
        if sorted(selected) == sorted(CORRECT_TRIPLE):
            if review:
                close_triple_verify_review()
                return
            try: unlock_achievement("triple_verify")
            except Exception: pass
            renpy.notify("三句齐了——立住了。")
            # ⛔ 四不·无开发者术语：原为"（佐证项不进三槽；它们只决定结局文本的分量。）"
            #    ——"佐证项""三槽"是机制词，改为玩家口吻。
            renpy.notify("剩下那几句也留着——它们会让最后的话更重一些。")
            # 锁定完成，重置
            verify_slots = [None, None, None]
            verify_slot_index = 0
            # 🔴 2026-10-30 接入 epilogue 时修的卡死隐患：原实现只 hide_screen、**不 Return()**。
            #   在 `call screen triple_verify_screen()` 语境下，屏幕被隐藏但调用未返回
            #   ⇒ 剧情永远停在这里（玩家看不到任何反应）。Show 语境下无此问题，
            #   故原实现单独用没暴露。现补 Return(True)：无论 Show 还是 call 都安全。
            renpy.hide_screen("triple_verify_screen")
            return True
        else:
            # ⛔ 四不：原"把不是铁三角的那张换下来"含机制词"铁三角"
            renpy.notify("这一层还立不住。哪一句撑不住，就把它换下来，重排。")
            # 不惩罚、不清零重输，只提示停在这一层（圣经 A.3）
            renpy.restart_interaction()


screen triple_verify_screen(review=False):
    modal True
    zorder 100
    $ _close = Function(close_triple_verify_review) if review else Return()
    key "game_menu" action _close
    add Solid("#1a1a1a")

    text "三句铁证":
        xalign 0.5 yalign 0.05 size 26 color "#cdbfa0" bold True
    add "#b8924a" xalign 0.5 yalign 0.085 xsize 300 ysize 1
    text "要立住这一层，靠的是写下这些话的人，自己写下的三句——齐了，你才看得到真相":
        xalign 0.5 yalign 0.115 size 14 color "#888"

    # 验真槽
    hbox:
        xalign 0.5 yalign 0.27 spacing 30

        for i in range(3):
            frame:
                xsize 150 ysize 80 background "#3a3530" padding (10, 10, 10, 10)
                # ⛔ 宪法 C3 零分母：⛔ 不写 "槽位 1/2/3" 这类计数（原为 "槽位 [i+1]"）
                text "空位":
                    xalign 0.5 yalign 0.3 size 12 color "#888"
                if verify_slots[i] and has(verify_slots[i].split(" · ", 1)[0]) and (not review or triple_verify_review_ready()):
                    text _tv_label(verify_slots[i]):
                        xalign 0.5 yalign 0.7 size 14 color "#f3e2bc" bold True
                else:
                    text "（空）":
                        xalign 0.5 yalign 0.7 size 14 color "#f3e2bc" bold True

    # R钥匙列表（6条，ysize 须容下 padding+标题+6行按钮，否则溢出压住底部按钮）
    frame:
        xalign 0.5 yalign 0.43 xsize 700 ysize 330 background "#2a2520" padding (20, 20, 20, 20)
        has vbox
        text "已收集的读法（点一条填进去）：":
            size 16 color "#8b7355" bold True
        null height 15

        vbox spacing 10:
            $ _collected_keys = [k for k in AVAILABLE_R_KEYS if has(k["id"]) and (not review or triple_verify_review_ready())]
            if not _collected_keys:
                text "（还有些话没听到。先往下看。）" size 14 color "#888"
            for key in _collected_keys:
                button:
                    action Function(fill_verify_slot, key["id"], key["name"])
                    xfill True background "#3a3530" hover_background "#cdbfa0" padding (8, 8, 8, 8)
                    text key["name"]:
                        size 14 color "#f3e2bc"

    hbox:
        xalign 0.5 yalign 0.93 spacing 30
        textbutton "摆齐了，立住它":
            action Function(check_triple_verify, review)
            text_color "#cdbfa0" text_size 16
        textbutton "重置":
            action Function(reset_verify_slots)
            text_color "#888" text_size 14
        textbutton "关闭":
            action _close text_color "#888" text_size 14
