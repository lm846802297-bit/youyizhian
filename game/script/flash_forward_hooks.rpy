# ============================================================
# script/flash_forward_hooks.rpy —— [P0-7] 章末闪前钩子 · 三件套演出
# ============================================================
#   设计规格：design/演出与分镜规范.md §3.8（P0-7 章末闪前钩子）
#   批次：6.0 主阶段 · 批次3 · P0-7（2026-10-01 落地）
#
#   三件套（强制）：
#     1. scene black with dissolve(0.5)        ← 黑场过渡
#     2. $ start_assertion(level=2)            ← P0-2 红字断言（抽空 BGM · 朱红 #a03030）
#     3. show screen ff_text("…") + pause 2.0  ← 朱红居中短句（≤25字 · 无名牌 · 不给跳过）
#     4. $ end_assertion()                     ← 收束（BGM 恢复由调用方下一处 play_bg 处理）
#
#   文案纪律（§3.8）：
#     ⛔ 不得泄露答案——只预告现象 / 元层，不预告结论
#     ⛔ 不得引入新事实——所涉现象须在原作 L37–8790 已有锚点（可 grep 核对）
#     ✅ 可引用原作文本
#
#   边界：闪前钩子与 §6 暗线倒带不得叠加（同一位置只允许一种手法）。
#         ⚠ §6 倒带系统已于 2026-09-11 主人裁定删除（勿复活），故无叠加风险。
#
#   产出：零 Flag（纯演出节拍，不影响判定 / 不计分 / 不进手帐）。
#
#   挂点（5）：
#     ff_d1      d1 章末（d1b_ch3 → d2_morning 前）
#     ff_d2      d2 章末（d2_dinner → search_hub 前）
#     ff_d4      d4 章末（search_ossuary · d4_kisarazu_leave 后 → ch02_start 前）
#     ff_d7      d7 章末（ch3_truth_reveal 收束 → theater_fake_climax 前）
#     ff_l4_pre  L4 剧场入口前（d8 陈词收束 → theater_l4 前）
# ============================================================


## ── 朱红居中文本屏（无名牌 · 复用 P0-2 level=2 配色 #a03030 · 字号 ×1.12）──
## spec §3.8「via text screen (no namebox)」的正确落地：
##   say 屏虽按 assertion_level 渲染朱红，但文本在底部对话框（非居中）；
##   故用独立 screen 实现居中 + 无名牌，配色 / 字号与 P0-2 level=2/3 对齐。
screen ff_text(msg):
    zorder 200
    text msg:
        xalign 0.5
        yalign 0.5
        color "#a03030"
        size int(gui.text_size * preferences.text_size_scale * 1.12)
        text_align 0.5


# ============================================================
# ff_d1 —— d1 章末（双尸后 → 第2日前）
#   元层：案件刚开始。零内容泄漏——不预告具体死者 / 手法 / 时长。
#   锚点核验：无（纯元层判断，不涉现象，不引入新事实）。
#   ⛔ 弃用 spec 候选「婚礼的钟声会再响」——「婚礼」在本作原作无锚点
#      （仅见于借鉴作品《圣女的毒杯》），用则违反「不得引入新事实」。
# ============================================================
label ff_d1:
    scene black with Dissolve(0.5)
    $ start_assertion(level=2)
    show screen ff_text("案件，才刚刚开始。")
    with Dissolve(0.8)
    pause 2.0
    hide screen ff_text with Dissolve(0.5)
    $ end_assertion()
    return


# ============================================================
# ff_d2 —— d2 章末（第2日收束 → 第3日前）
#   现象：斩首尚未结束。预告 d3 畝傍之死（首级涂白粉置自室）。
#   锚点核验：斩首手法已由 d1 伊都 / 有马 头颅对换建立
#      （原作 L937-949「失去躯干的头颅仿佛在召唤新的身体」「不属于同一个主人的
#        头颅与躯体极其自然地取得了协调」）。预告「同一手法将继续」属现象级，不泄漏结论。
# ============================================================
label ff_d2:
    scene black with Dissolve(0.5)
    $ start_assertion(level=2)
    show screen ff_text("斩首，还没有结束。")
    with Dissolve(0.8)
    pause 2.0
    hide screen ff_text with Dissolve(0.5)
    $ end_assertion()
    return


# ============================================================
# ff_d4 —— d4 章末（L1 推理确认 / 开棺 → 第5日前）
#   元层：答案会再变一次。预告 L2+ 推理翻案，不泄漏翻案内容。
#   锚点核验：无（纯元层判断）。多层推理结构已由 L1 建立可知。
# ============================================================
label ff_d4:
    scene black with Dissolve(0.5)
    $ start_assertion(level=2)
    show screen ff_text("答案，还会再变一次。")
    with Dissolve(0.8)
    pause 2.0
    hide screen ff_text with Dissolve(0.5)
    $ end_assertion()
    return


# ============================================================
# ff_d7 —— d7 章末（ch3_truth_reveal 收束 → L3 剧场前）
#   元层：他说的还不是全部。预告 L4+ 翻案（木更津的比拟解非终点）。
#   ⛔ 弃用 spec 候选「她从未回头」——R11＝「我没有回头」（终章文本 · L5 钥匙，
#      需 L4 后才可见，见真相圣经 L452／形式化规范 L441）。在 d7 提前植入该文本
#      会违反核心设计「钥匙在下一层才亮」＝预告结论级泄漏。改用元层判断，不触 R11/R12/R13。
# ============================================================
label ff_d7:
    scene black with Dissolve(0.5)
    $ start_assertion(level=2)
    show screen ff_text("他说的，还不是全部。")
    with Dissolve(0.8)
    pause 2.0
    hide screen ff_text with Dissolve(0.5)
    $ end_assertion()
    return


# ============================================================
# ff_l4_pre —— L4 剧场入口前（d8 陈词收束 → theater_l4 前）
#   元层：你已经在读法里了。预告进入剧场层 / 双重读法。
#   锚点核验：双重读法概念已由 L1–L3 剧场建立可知（玩家已历三轮推理剧场）。
# ============================================================
label ff_l4_pre:
    scene black with Dissolve(0.5)
    $ start_assertion(level=2)
    show screen ff_text("你已经在读法里了。")
    with Dissolve(0.8)
    pause 2.0
    hide screen ff_text with Dissolve(0.5)
    $ end_assertion()
    return
