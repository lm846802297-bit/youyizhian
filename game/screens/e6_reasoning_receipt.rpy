##############################################################################
# e6_reasoning_receipt.rpy — E6 推理轨迹收据
# 触发条件：N3 表决时选择"不接受"第四层解答
# 功能：陈列玩家的推理历程，展示排除法轨迹，教育推理的不完备性
# 参考文献：
#   - 麻耶雄嵩《没有答案的绘本》（排除法的悖论）
#   - 法眼青山《后期奎因问题的三个层次》
#   - 哥德尔不完备定理
# 设计原则：
#   - 避免开发者术语
#   - 避免剧透（用占位符代替具体凶手名字）
#   - 可视化排除法过程
##############################################################################

# ============================================================
# [SCREEN] reasoning_receipt
#   功能：展示玩家的推理轨迹
#   策略：从 hs_results 读取历史，用抽象表达呈现
# ============================================================
screen reasoning_receipt():
    tag menu
    modal True
    key "K_ESCAPE" action Return()
    key "dismiss" action Return()
    
    # 背景
    add "gui/overlay/confirm.png"
    
    frame:
        style_prefix "receipt"
        xalign 0.5
        yalign 0.5
        xsize 900
        ysize 700
        
        has vbox
        spacing 15
        
        # 标题
        text "你留下的推理" style "receipt_title"
        
        null height 10
        
        # 内容区域（可滚动）
        viewport:
            scrollbars "vertical"
            mousewheel True
            ysize 520
            
            vbox:
                spacing 20
                xsize 850
                
                # 第一层推理
                vbox:
                    spacing 8
                    text "在调查的初期……" style "receipt_section_header"
                    
                    hbox:
                        spacing 10
                        text "你排除了：" style "receipt_label"
                        text "[receipt_l1_excluded]" style "receipt_content_dim"
                    
                    hbox:
                        spacing 10
                        text "你确信：" style "receipt_label"
                        text "[receipt_l1_conclusion]" style "receipt_content_highlight"
                    
                    hbox:
                        spacing 10
                        text "依据：" style "receipt_label"
                        text "[receipt_l1_evidence]" style "receipt_content"
                
                null height 5
                text "━━━━━━━━━━━━━━━━━━━━━━" style "receipt_divider"
                null height 5
                
                # 第三层推理
                vbox:
                    spacing 8
                    text "随着调查深入……" style "receipt_section_header"
                    
                    hbox:
                        spacing 10
                        text "你排除了：" style "receipt_label"
                        text "之前的结论" style "receipt_content_strikethrough"
                    
                    hbox:
                        spacing 10
                        text "你又排除了：" style "receipt_label"
                        text "[receipt_l3_excluded]" style "receipt_content_dim"
                    
                    hbox:
                        spacing 10
                        text "你认为：" style "receipt_label"
                        text "[receipt_l3_conclusion]" style "receipt_content_highlight"
                    
                    hbox:
                        spacing 10
                        text "依据：" style "receipt_label"
                        text "[receipt_l3_evidence]" style "receipt_content"
                
                null height 5
                text "━━━━━━━━━━━━━━━━━━━━━━" style "receipt_divider"
                null height 5
                
                # 第四层推理
                vbox:
                    spacing 8
                    text "最终你确信……" style "receipt_section_header"
                    
                    hbox:
                        spacing 10
                        text "你排除了：" style "receipt_label"
                        text "之前所有的结论" style "receipt_content_strikethrough"
                    
                    hbox:
                        spacing 10
                        text "真凶是：" style "receipt_label"
                        text "[receipt_l4_conclusion]" style "receipt_content_highlight"
                    
                    hbox:
                        spacing 10
                        text "依据：" style "receipt_label"
                        text "[receipt_l4_evidence]" style "receipt_content"
                
                null height 10
                text "━━━━━━━━━━━━━━━━━━━━━━" style "receipt_divider_thick"
                null height 10
                
                # 矛盾分析
                vbox:
                    spacing 8
                    text "你划出来的，不止一个答案" style "receipt_analysis_header"
                    
                    text "每一处，都是你自己动手划掉的。" style "receipt_analysis"
                    text "可划到最后，你的答案换过不止一次。" style "receipt_analysis"
                    
                    null height 8
                    
                    text "你划掉的那些，和你留下的那些——" style "receipt_analysis"
                    text "  每一处都有依据，也都说得通。" style "receipt_analysis_indent"
                    text "  可它们没法同时成立。" style "receipt_analysis_indent"
                
                null height 10
                text "━━━━━━━━━━━━━━━━━━━━━━" style "receipt_divider_thick"
                null height 10
                
                # 推理的不完备性
                vbox:
                    spacing 8
                    text "你手上的线索，是不是齐的？" style "receipt_analysis_header"
                    
                    text "要划掉一个可能，你得先确定——该看的都看过了。" style "receipt_analysis"
                    text "可这一点，从头到尾没有人能替你担保。" style "receipt_analysis"
                    
                    null height 8
                    
                    text "只差一样没看到，划掉的结论就可能是错的。" style "receipt_analysis"
                    text "  你怎么知道，没有那一样？" style "receipt_analysis_indent"
                    
                    null height 8
                    
                    text "答案：你没法知道。" style "receipt_analysis_conclusion"
        
        # 按钮区域
        hbox:
            xalign 0.5
            spacing 20
            
            textbutton "你划掉的顺序" action Show("elimination_trace_screen")
            textbutton "那几句话" action Show("godel_proof_screen")
            textbutton "关闭" action Return()


# ============================================================
# [SCREEN] elimination_trace_screen
#   功能：展示玩家在不同层级的排除过程（排除法轨迹）
#   策略：每层 = 排除 N 条假说 → 得出一个结论（抽象表达，不剧透）
#   数据源：prepare_elimination_trace() 生成的 elim_* 变量
# ============================================================
screen elimination_trace_screen():
    # 明细叠在收据上方，不占用其 menu tag。
    zorder 10
    modal True
    
    add "gui/overlay/confirm.png"
    
    frame:
        style_prefix "receipt"
        xalign 0.5
        yalign 0.5
        xsize 900
        ysize 700
        
        has vbox
        spacing 15
        
        text "你划掉的顺序" style "receipt_title"
        
        null height 10
        
        viewport:
            scrollbars "vertical"
            mousewheel True
            ysize 520
            
            vbox:
                spacing 20
                xsize 850
                
                # 第一层推理
                vbox:
                    spacing 8
                    text "最初那一次：" style "receipt_section_header"
                    
                    hbox:
                        spacing 10
                        text "你排除了：" style "receipt_label"
                        text "[elim_l1_count] 条假说" style "receipt_content_dim"
                    
                    hbox:
                        spacing 10
                        text "结论：" style "receipt_label"
                        text "[elim_l1_conclusion]" style "receipt_content_highlight"
                
                null height 5
                text "━━━━━━━━━━━━━━━━━━━━━━" style "receipt_divider"
                null height 5
                
                # 第三层推理
                vbox:
                    spacing 8
                    text "后来那一次：" style "receipt_section_header"
                    
                    hbox:
                        spacing 10
                        text "你排除了：" style "receipt_label"
                        text "之前的结论 + [elim_l3_count] 条假说" style "receipt_content_dim"
                    
                    hbox:
                        spacing 10
                        text "结论：" style "receipt_label"
                        text "[elim_l3_conclusion]" style "receipt_content_highlight"
                
                null height 5
                text "━━━━━━━━━━━━━━━━━━━━━━" style "receipt_divider"
                null height 5
                
                # 第四层推理
                vbox:
                    spacing 8
                    text "最后那一次：" style "receipt_section_header"
                    
                    hbox:
                        spacing 10
                        text "你排除了：" style "receipt_label"
                        text "之前的所有结论 + [elim_l4_count] 条假说" style "receipt_content_dim"
                    
                    hbox:
                        spacing 10
                        text "结论：" style "receipt_label"
                        text "[elim_l4_conclusion]" style "receipt_content_highlight"
                
                null height 10
                text "━━━━━━━━━━━━━━━━━━━━━━" style "receipt_divider_thick"
                null height 10
                
                # 矛盾分析
                vbox:
                    spacing 8
                    text "矛盾分析" style "receipt_analysis_header"
                    
                    text "你留下的，不止一个结论。" style "receipt_analysis"
                    text "可每一个，都是你自己动手划出来的。" style "receipt_analysis"
                    
                    null height 8
                    
                    text "它们彼此对不上。" style "receipt_analysis"
                    text "  能划掉它们的那条线，你手上没有。" style "receipt_analysis_indent"
                    text "  没有的东西，也就没法拿它去证明什么。" style "receipt_analysis_indent"
        
        # 按钮区域
        hbox:
            xalign 0.5
            spacing 20
            
            textbutton "返回" action Hide("elimination_trace_screen")


# ============================================================
# [SCREEN] godel_proof_screen
#   功能：展示哥德尔不完备定理的游戏化解释
# ============================================================
screen godel_proof_screen():
    # 明细叠在收据上方，不占用其 menu tag。
    zorder 10
    modal True
    
    add "gui/overlay/confirm.png"
    
    frame:
        style_prefix "godel"
        xalign 0.5
        yalign 0.5
        xsize 800
        ysize 650
        
        has vbox
        spacing 15
        
        text "有些事，证明不了" style "godel_title"
        
        null height 10
        
        viewport:
            scrollbars "vertical"
            mousewheel True
            ysize 500
            
            vbox:
                spacing 15
                xsize 750
                
                text "你手上握着的每一条，都摆得住。" style "godel_text"
                text "  可要下一个结论，靠的不只是线索。" style "godel_text_indent"
                text "  还有你没看见的那一条。" style "godel_text_indent"
                
                null height 10
                text "━━━━━━━━━━━━━━━━━━━━━━" style "godel_divider"
                null height 10
                
                text "你试着把它补上：" style "godel_section"
                
                text "先假设它确实存在——" style "godel_text"
                text "  “只是还没有人看见。”" style "godel_text_quote"
                
                null height 8
                
                text "如果它存在：" style "godel_text"
                text "  你的结论就永远差一步" style "godel_text_indent"
                text "  → 差一步，就不算证明" style "godel_text_arrow"
                
                null height 8
                
                text "如果它不存在：" style "godel_text"
                text "  你也没法证明它不存在" style "godel_text_indent"
                text "  → 同样不算证明" style "godel_text_arrow"
                
                null height 10
                
                text "结论：" style "godel_section"
                text "  两边你都走到底，可两边都证明不完。" style "godel_text_conclusion"
                
                null height 10
                text "━━━━━━━━━━━━━━━━━━━━━━" style "godel_divider"
                null height 10
                
                text "翻回你自己写下的那些：" style "godel_section"
                
                text "你的答案不止一个，而且每一个都摆得住。" style "godel_text"
                text "你没法证明，其中哪一个才是对的。" style "godel_text"
                
                null height 8
                
                text "没有人瞒下过一条线索。" style "godel_text_highlight"
                text "你手上的，就是全部；而全部，不够。" style "godel_text_highlight"
        
        textbutton "返回" action Hide("godel_proof_screen") xalign 0.5


# ============================================================
# [STYLES] 收据界面样式
# ============================================================
style receipt_frame:
    background Frame("gui/frame.png", 10, 10)
    padding (30, 30)

style receipt_title:
    size 32
    color "#FFFFFF"
    xalign 0.5
    font "fonts/SourceHanSerifSC-Regular.otf"

style receipt_section_header:
    size 22
    color "#E9A568"
    font "fonts/SourceHanSerifSC-Regular.otf"

style receipt_label:
    size 18
    color "#A0A0A0"

style receipt_content:
    size 18
    color "#FFFFFF"

style receipt_content_dim:
    size 18
    color "#808080"

style receipt_content_highlight:
    size 20
    color "#38BDF8"
    bold True

style receipt_content_strikethrough:
    size 18
    color "#606060"
    strikethrough True

style receipt_divider:
    size 16
    color "#404040"
    xalign 0.5

style receipt_divider_thick:
    size 18
    color "#606060"
    xalign 0.5

style receipt_analysis_header:
    size 24
    color "#6EE7B7"
    font "fonts/SourceHanSerifSC-Regular.otf"

style receipt_analysis:
    size 18
    color "#D0D0D0"
    line_spacing 4

style receipt_analysis_indent:
    size 17
    color "#B0B0B0"
    line_spacing 4

style receipt_analysis_conclusion:
    size 20
    color "#38BDF8"
    bold True

# ============================================================
# [STYLES] 哥德尔证明界面样式
# ============================================================
style godel_frame:
    background Frame("gui/frame.png", 10, 10)
    padding (30, 30)

style godel_title:
    size 28
    color "#FFFFFF"
    xalign 0.5
    font "fonts/SourceHanSerifSC-Regular.otf"

style godel_text:
    size 17
    color "#D0D0D0"
    line_spacing 6

style godel_text_indent:
    size 16
    color "#B0B0B0"
    line_spacing 6

style godel_text_quote:
    size 17
    color "#E9A568"
    italic True

style godel_text_arrow:
    size 17
    color "#6EE7B7"

style godel_section:
    size 20
    color "#38BDF8"
    bold True

style godel_text_conclusion:
    size 18
    color "#6EE7B7"
    bold True

style godel_text_highlight:
    size 18
    color "#38BDF8"
    bold True

style godel_divider:
    size 16
    color "#404040"
    xalign 0.5


# ============================================================
# [FUNCTION] 准备收据数据
#   功能：从 hs_results 读取历史，生成抽象表达
# ============================================================
# 🔴 Bug#57 同类加固（2026-10-10 _screen_sweep_probe）：本屏数据由
#   prepare_receipt_data() 在**运行时**写入（receipt_l1_excluded / elim_l1_count 等）——
#   若未经该函数就渲染（当前无 show 点＝死 UI，但未来接线可能踩到）→ NameError。
#   这里给默认值兜底，使本屏可独立渲染。
default receipt_l1_excluded = "［多个假说］"
default receipt_l1_conclusion = ""
default receipt_l1_evidence = ""
default receipt_l3_excluded = ""
default receipt_l3_conclusion = ""
default receipt_l3_evidence = ""
default receipt_l4_conclusion = ""
default receipt_l4_evidence = ""
default elim_l1_count = 0
default elim_l1_conclusion = ""
default elim_l3_count = 0
default elim_l3_conclusion = ""
default elim_l4_count = 0
default elim_l4_conclusion = ""

init python:
    def _card_stage(sid, card):
        """
        卡 → 收据三段（1=初期 / 3=深入 / 4=终局）。⛔ 不剧透（只用层字段，不读标题内容）。

        归段规则（2026-10-03 调查定案——卡的 layer 字段是权威，U 系前缀与层无关）：
          · 卡自带 layer（真相圣经三维绑定表）：
              layer 0/1 → 初期段（layer 0＝不受层门控的早期假说，最早可得，就近归初期）
              layer 2/3 → 深入段（L2 状况构筑 + L3 比拟，时间序上位于中段）
              layer 4/5 → 终局段（L4 终局 + L5 绑定卡，收据叙事到 L4 为止）
          · layer 缺失时回退启发式：U1- 前缀 → 初期；nature 含 L3/L4 → 对应段；否则不归段。
        诚实限制：hs_results 无时间戳，layer 0 的卡无法还原"玩家何时驳回"——按最早可得就近归段。
        """
        L = (card or {}).get("layer", None)
        if L is None:
            # 回退启发式（仅当卡缺 layer 字段——实测 348 张全部带字段，此路理论兜底）
            if isinstance(sid, str) and sid.startswith("U1-"):
                return 1
            nature = (card or {}).get("nature", "")
            if "L4" in nature:
                return 4
            if "L3" in nature:
                return 3
            return None
        if L <= 1:
            return 1
        if L <= 3:
            return 3
        return 4  # layer 4 或 5

    def prepare_receipt_data():
        """
        从 hs_results 读取玩家的推理历程，生成收据数据
        策略：用占位符代替具体凶手名字，避免剧透
        """
        global receipt_l1_excluded, receipt_l1_conclusion, receipt_l1_evidence
        global receipt_l3_excluded, receipt_l3_conclusion, receipt_l3_evidence
        global receipt_l4_conclusion, receipt_l4_evidence
        
        # 默认值（如果没有历史记录）
        receipt_l1_excluded = "［多个假说］"
        receipt_l1_conclusion = "［某人］是真凶"
        receipt_l1_evidence = "［线索 A］［线索 B］［线索 C］"
        
        receipt_l3_excluded = "［多个假说］"
        receipt_l3_conclusion = "［另一人］才是真凶"
        receipt_l3_evidence = "［线索 D］［线索 E］［线索 F］"
        
        receipt_l4_conclusion = "［第三人］是真凶"
        receipt_l4_evidence = "［线索 G］［线索 H］［线索 I］"
        
        # 从 hs_results 读取实际数据
        try:
            from store import SOLUTION_CARDS, hs_results
            
            # 收集各段 verified 的卡（层归段见 _card_stage——卡 layer 字段权威）
            verified_cards = {}
            for sid, result in (hs_results or {}).items():
                if result == "verified" and sid in SOLUTION_CARDS:
                    card = SOLUTION_CARDS[sid]
                    stage = _card_stage(sid, card)
                    if stage is None:
                        continue
                    if stage not in verified_cards:
                        verified_cards[stage] = []
                    verified_cards[stage].append(card)
            
            # L1 段（初期）
            if 1 in verified_cards and verified_cards[1]:
                card = verified_cards[1][0]
                receipt_l1_conclusion = _abstract_conclusion(1)
                receipt_l1_evidence = _format_evidence(card.get("drive", []))
                receipt_l1_excluded = "［初步排除的假说］"
            
            # L3 段（深入）
            if 3 in verified_cards and verified_cards[3]:
                card = verified_cards[3][0]
                receipt_l3_conclusion = _abstract_conclusion(3)
                receipt_l3_evidence = _format_evidence(card.get("drive", []))
                receipt_l3_excluded = "［早期的结论］"
            
            # L4 段（终局）
            if 4 in verified_cards and verified_cards[4]:
                card = verified_cards[4][0]
                receipt_l4_conclusion = _abstract_conclusion(4)
                receipt_l4_evidence = _format_evidence(card.get("drive", []))
        
        except Exception as e:
            # 容错：如果出错，使用默认值
            pass
    
    def _abstract_conclusion(layer):
        """
        按层级返回统一的抽象占位结论。⛔ 不解析任何卡标题——100% 防剧透。

        L1 → "［某人］是真凶"
        L3 → "［另一人］才是真凶"
        L4 → "［第三人］才是真凶"
        其他 → "［某个假说］"
        """
        if layer == 1:
            return "［某人］是真凶"
        if layer == 3:
            return "［另一人］才是真凶"
        if layer == 4:
            return "［第三人］才是真凶"
        return "［某个假说］"
    
    def _format_evidence(drive_list):
        """
        格式化线索列表
        例如：["H23", "H45", "R06"] → "［指纹分析］［双生疑云］［比拟成立］"
        """
        if not drive_list:
            return "［若干线索］"
        
        try:
            from store import CLUES
            evidence_names = []
            for clue_id in drive_list[:3]:  # 最多显示3个
                if clue_id in CLUES:
                    name = CLUES[clue_id].get("title", clue_id)
                    evidence_names.append(f"［{name}］")
            
            if len(drive_list) > 3:
                evidence_names.append(f"等 {len(drive_list)} 条线索")
            
            return "".join(evidence_names) if evidence_names else "［若干线索］"
        except:
            return "［若干线索］"


    def prepare_elimination_trace():
        """
        从 hs_results 读取玩家的"排除轨迹"——每层排除了多少假说、得出什么结论。
        策略：
          · 被排除的假说 = hs_results 中 rejected 的卡（玩家亲手否掉的）
          · 结论 = verified 的卡（抽象表达，⛔ 不剧透）
          · 按层（L1/L3/L4）分组，每层显示"排除 N 条 → 结论［某人］"
        """
        global elim_l1_count, elim_l1_conclusion
        global elim_l3_count, elim_l3_conclusion
        global elim_l4_count, elim_l4_conclusion

        # 默认值（无历史时）
        elim_l1_count = 0
        elim_l1_conclusion = "［尚未定论］"
        elim_l3_count = 0
        elim_l3_conclusion = "［尚未定论］"
        elim_l4_count = 0
        elim_l4_conclusion = "［尚未定论］"

        try:
            from store import SOLUTION_CARDS, hs_results
            rejected = {1: 0, 3: 0, 4: 0}   # 各段被排除假说数（归段见 _card_stage）
            verified = {1: None, 3: None, 4: None}  # 各段结论卡 sid

            for sid, result in (hs_results or {}).items():
                if sid not in SOLUTION_CARDS:
                    continue
                card = SOLUTION_CARDS[sid]
                stage = _card_stage(sid, card)   # 卡 layer 字段权威（⛔ 非 U 系前缀）
                if stage is None:
                    continue
                if result == "rejected":
                    rejected[stage] = rejected.get(stage, 0) + 1
                elif result == "verified" and verified.get(stage) is None:
                    verified[stage] = sid

            # 填充
            if rejected.get(1, 0) > 0 or verified.get(1):
                elim_l1_count = rejected.get(1, 0)
                elim_l1_conclusion = _abstract_conclusion(1) if verified.get(1) else "［尚未定论］"
            if rejected.get(3, 0) > 0 or verified.get(3):
                elim_l3_count = rejected.get(3, 0)
                elim_l3_conclusion = _abstract_conclusion(3) if verified.get(3) else "［尚未定论］"
            if rejected.get(4, 0) > 0 or verified.get(4):
                elim_l4_count = rejected.get(4, 0)
                elim_l4_conclusion = _abstract_conclusion(4) if verified.get(4) else "［尚未定论］"
        except Exception:
            # 容错：保持默认值
            pass


# ============================================================
# [LABEL] e6_reasoning_receipt_entry
#   功能：E6 收据的入口点
#   触发条件：N3 表决时选择"不接受"
# ============================================================
label e6_reasoning_receipt_entry:
    # 准备数据
    $ prepare_receipt_data()
    $ prepare_elimination_trace()
    
    # 场景过渡
    scene black with fade
    pause 1.0
    
    "你的推理，留下了痕迹。"
    
    pause 0.8
    
    "那些曾经确信、后来又划掉的……"
    "那些每一步都站得住、却互相矛盾的结论……"
    
    pause 1.0
    
    "它们没有被你带走。"
    "它们留在了这张纸上。"
    
    pause 1.2
    
    # 显示收据界面
    call screen reasoning_receipt
    
    # 收据关闭后
    scene black with fade
    pause 1.0
    
    "纸翻到这儿——"
    "下面没有再写着的了。"
    
    pause 1.5
    
    # 返回主线（待接入）
    return
