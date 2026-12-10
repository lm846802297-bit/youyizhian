# ============================================================================
# systems/theater.rpy —— 推理剧场引擎（2026-09-14 主人拍板）
# ----------------------------------------------------------------------------
# ★ 定位：把「某个人给出的归因」演绎成一段画面 —— ⛔ 演绎的不是事实。
# ★ 覆盖：L1–L5（各层陈词者不同，见真相圣经 F.4）
#     L1 木更津（演出说）· L2 麦卡托（状况构筑）· L3 木更津（指认雾绘）
#     L4 香月（指认绢代）· L5 玩家自己的解答
# ★ 五个不可违反的参数（真相圣经 F.4）：
#     ① 内容 ＝ 某人的归因，⛔ 不是事实
#     ② 每层一份，L5 为终点（⛔ 无「L6 版推理剧场」）
#     ③ ⛔ 无对错反馈（不计数、不给「猜对了」）
#     ④ 素材只用玩家已获得的 Flag
#     ⑤ ⭐ 画面内必须留一处与已获线索矛盾之处
#   ⛔ 不得出现「客观镜头」（全景俯瞰、无人称视角）
#   ⛔ 五层视觉必须能区分「谁在想」
# ★ 画面构成（主人 2026-09-14 修正）：
#     ① 环境＝实拍 CG（去饱和）｜② 人物＝**无脸剪影**｜③ 关键动作＝黑场＋音效＋字幕
#     ＋④ 虚拟感标记（暗角/虚焦/动作不连贯）
# ★ 技术：零新素材。现有 CG ＋ 立绘剪影 ＋ 矩阵变换
#     （SaturationMatrix = 00matrixcolor.rpy:151 / BrightnessMatrix 同文件 / blur = transform.py:1353）
# ============================================================================
init offset = -1

## ---------------------------------------------------------------------------
## 一、推理剧场专用变换（§6 视觉语言）
## ---------------------------------------------------------------------------

## ⭐ 2026-09-14 主人裁定扩展：剧场内**所有画面**一律原图直放（at theater_raw）。
##   剪影 CG：雾中人影版本身就是「环境＋人影」的完整画面，去饱和／羽化会吃掉氛围；
##   非剪影画面（空景 bg／人物特写 CG）：空景直放后色彩更丰富（饱和 2.4×），
##   人物特写经 cg_fit 已内建处理，叠 theater_env 无额外效果。
##   ⚠️ theater_env / theater_vignette 仅 Demo 段收束虚焦（theater_env_soft）仍保留。
transform theater_raw:
    # 空变换：只做标记，便于日后需要时统一回滚
    pass

transform theater_env:
    # ⚠️ 2026-09-14 16:15 主人裁定后：本变换已无使用方（全部原图直放）。
    #   保留定义仅为兼容历史 Demo 脚本；正式内容一律 at theater_raw。
    #   历史：0.18 → 0.05 曾用于让环境与立绘卡片明度接近。
    matrixcolor SaturationMatrix(0.12) * BrightnessMatrix(0.05)

## 环境层（带虚化）：用在需要"更远、更模糊"的回忆感时
transform theater_env_soft:
    matrixcolor SaturationMatrix(0.08) * BrightnessMatrix(0.05)
    blur 3.0

## 人物层：无脸剪影（全剪影——只剩轮廓；⭐ 这是"认不出是谁"的关键）
transform theater_figure:
    # ⚠️ 2026-09-14：zoom 1.84 → 0.72 —— 1.84 会把头脚裁出画面
    #    立绘 1057x1400（3:4）在 1920x1080（16:9）里想「全身可见」，
    #    最大 zoom = 1080/1400 = 0.771；两侧留空无法避免，靠明度/虚化弱化
    matrixcolor BrightnessMatrix(-1.0)
    blur 4.5
    zoom 0.72
    yalign 1.0
    xalign 0.5

## 人物层（半剪影：保留一点体积与衣褶，仍看不清脸）
transform theater_figure_soft:
    matrixcolor BrightnessMatrix(-0.48)
    blur 4.5
    zoom 0.72
    yalign 1.0
    xalign 0.5

## 首尾虚焦（"从记忆里浮起／沉下去"）
## ⛔⚠️ 2026-09-15 真机实测（N5′ 重演探针）：`with theater_focus_in/out` 在 8.5.3 会
##    TypeError: got an unexpected keyword argument 'old_widget'（atl.py:545——无参
##    ATL transform 不能被 instantiate_transition 当转场调用）。两个定义保留仅作档案，
##    ⛔ 勿再以 with 使用；虚焦改用下方 theater_replay_in/out 的「at 挂载动画」。
transform theater_focus_in:
    blur 22.0
    alpha 0.0
    linear 0.9 blur 3.0 alpha 1.0

transform theater_focus_out:
    linear 0.9 blur 22.0 alpha 0.0

## N5′ 重演专用虚焦（2026-09-15）：at 挂载动画（scene ... at theater_replay_in），
##   显示后由后续交互帧驱动 1.1s 由糊转清／1.2s 由清转糊——零转场 API。
transform theater_replay_in:
    blur 22.0
    alpha 0.0
    linear 1.1 blur 0.0 alpha 1.0

transform theater_replay_out:
    linear 1.2 blur 22.0 alpha 0.0

## 关键动作的字幕条（黑场 + 一行字；⛔ 不做实拍）
transform theater_caption:
    xalign 0.5
    yalign 0.5

## 暗角（压住立绘矩形边缘，同时强化「虚拟感」）
## ⚠️ 立绘无 alpha 是矩形卡片（images_spr.rpy 已注明），故用暗角把边缘融进黑暗
# ⚠️ 2026-09-14 修正：左右暗角（实心 Solid）会形成**硬边垂直黑带**，比卡片边界更难看。
#    故只保留上下两条（较自然），左右改由「环境压暗 ＋ 卡片边缘模糊」处理。
#    ⏸ 正式版建议换成**渐变 PNG 遮罩**（Ren'Py 无内建渐变，Solid 只能做硬边）。
## ⭐ 2026-09-14：改用**渐变羽化 PNG**（中心透明 → 边缘渐黑，smoothstep 过渡）
##   ⛔ 旧的 Solid 拼法只能做**硬边**（会形成"画中画"的方形边界），已废弃
##   生成脚本：`_archive/脚本根散落临时脚本_20261003/_gen_vignette_20260914.py`（1920x1080 RGBA，中心 alpha=0、角落 235）
image theater_vignette = "images/ui/theater_vignette.png"


## ---------------------------------------------------------------------------
## 二、推理剧场条（顶部小字：标明"这是谁的结论"）
##     ⛔ 不含任何计数/层数分母（A.5 神秘感守则）
## ---------------------------------------------------------------------------
screen theater_banner(line1, line2):
    zorder 100
    # 叠加层打开时禁用 C 键，避免二次调用重置已点标注（_tag 只在 show_screen 生效；
    # get_screen 第一参数即 tag，按 tag 解析 layer）
    if renpy.get_screen("diagram_ovl") is None:
        ## 2026-10-01 修复：与 say 屏 C 键同因——用包装避免交互停止副作用
        key "c" action Function(open_diagram_from_ui)
    # 🔴 2026-09-18：yalign 0.06 → 0.145
    #   原位置与顶部常驻 overlay「真相层计量器 truth_layer_meter」重叠，
    #   实机截图确认"推理剧场"标题被 TRUTH LAYER 压住一半。
    #   下移到计量器（yalign≈0.03）之下，两者不再打架。
    #   ⛔ 仍不做背景板（background None）：标题是提示不是遮罩，不该压画面。
    frame:
        xalign 0.5
        yalign 0.145
        padding (28, 12)
        background None
        vbox:
            spacing 4
            text line1:
                xalign 0.5
                size 24
                color "#b8924a"
            text line2:
                xalign 0.5
                size 20
                color "#8a8479"


## ---------------------------------------------------------------------------
## P1-2 重演矛盾帧可点覆盖层（2026-09-20）
##   完全透明，点击任意位置捕捉，超时自动继续。
##   返回值："caught"=玩家主动点击 / "timeout"=超时未点（收尾补墨痕）
##   视觉纪律：不做边框/高亮/提示文字；鼠标光标变化暗示可点击但不说明点哪里
## ---------------------------------------------------------------------------
# ⛔ 死代码（2026-10-08 勘察）：本屏无可达调用路径（仅 theater_replay 内 call_screen，而 replay 本身 0 调用不可达）。
#    ⚠️ 但被 _screen_audit_probe.rpy:188 引用 → 归档切走会让该屏审计探针失效，切它必须连探针一起处理。
screen theater_catch(ink_id, duration=2.0):
    # ⛔ 2026-10-07：本屏现仅在 theater_replay（已裁定为不可达的孤立 label）内被 call_screen，
    #   属死代码自洽调用；P1-2 重演矛盾帧交互随重演下线而停用。
    #   代码保留仅供开发留底（归档 §一百七十 保留·禁止删除）。
    #   ⛔ 恢复须知：不得只把 call_screen 加回别的 label——必须先推翻 epilogue.rpy:1152／:1236 两条裁定，
    #   否则等于假复活（MEMORY 铁律 34）。
    zorder 90
    timer duration action Return("timeout")
    key "mousedown_1" action Return("caught")
    # 透明全屏热区（不添加可见元素，screen 本身通过 call_screen  modal 捕获点击）


## ---------------------------------------------------------------------------
## 三、Demo：L1 演绎 ——「木更津的结论：多侍摩还阳说」
##     ⚠️ 本段是**技术验证 Demo**（T2 后处理版），用来验：
##        SaturationMatrix / BrightnessMatrix 的实际观感 · blur 性能 · 剪影效果
##     ⛔ 不是正式内容，正式版由剧本团队按 F.4 规格写
## ---------------------------------------------------------------------------
# ⛔ 死代码（2026-10-08 勘察）：theater_demo_l1 / _cg / _silhc 三个 label 全库 0 调用，不可达（L1 旧演示）。
#    ⛔ 勿在主线 call／jump；区内无活资源，可整块归档（注意 213 行用到 theater_replay_out，定义在 82-88，切走后该 transform 变孤儿、无害）。
#    ✅ 2026-10-22 复核（批 CG · 地面真值，判据 35lc）：全库 `jump|call <名>` 字面量 0；
#       动态跳转（renpy.jump／Jump(／jump expression／call expression）全量排查**无 theater_demo_* 目标** ⇒ 确证不可达。
#       ⇒ 维持 2026-10-07「保留·禁止删除」裁定，本项**收口**（⛔ 不再作为「等点名」待办反复重开）。
label theater_demo_l1:
    $ play_bg("theater_demo")

    # ---- ① 画面：黑底（⛔ 不叠场景 CG）----
    #   🔴 2026-09-14 真机发现：立绘卡片**自带背景**（人物所站的房间），
    #      若再叠一层场景 CG，卡片内部会比外部亮 → 必然形成「画中画」的矩形边界。
    #      ✅ 正确做法：**画面＝立绘卡片本身**（它已含环境），两侧黑底自然融合。
    scene black
    with Dissolve(1.2)
    $ play_sfx("candle")

    show screen theater_banner("推理剧场", "——木更津悠也的结论——")

    # ---- 陈述（极简字幕：只给"他说了什么"，不作叙述）----
    "他说：多侍摩没有死。"
    "他说：两年前下葬的，不是他。"

    # ---- ② 人物：无脸剪影（"还阳"的多侍摩在宅中行走）----
    show spr_tashima_12 at theater_figure_soft
    show theater_vignette
    with Dissolve(0.8)
    $ play_sfx("footsteps_stone")

    "（黑色的轮廓，在这座宅子里走动。）"
    "（没有人认出他。也没有人，需要认出他。）"

    # ---- ③ 关键动作：黑场 + 音效 + 字幕（⛔ 不做实拍）----
    hide spr_tashima_12
    scene black
    with Dissolve(0.6)
    $ play_sfx("lock")

    "而那间屋子，是上了锁的。"
    "——钥匙，在他的左手里。"

    pause 1.2

    # ---- ⑤ 破绽：画面/陈述必须留一处与已获线索矛盾之处 ----
    #     这里用"棺中安眠"的剪影直接顶上来：他已经死了两年，且被斩首。
    show spr_tashima_20 at theater_figure
    with Dissolve(0.9)

    "（……可是。）"
    "（棺里的人，两年前就死了。）"
    "（而且，被砍了头。）"

    pause 1.0
    hide spr_tashima_20

    # ---- 收束：虚焦淡出（2026-09-15 修：with <transform> 8.5.3 TypeError，改 at 动画）----
    show cg_gate at theater_env_soft, theater_replay_out
    pause 1.2

    hide screen theater_banner
    scene black
    with Dissolve(0.8)

    "（——推理剧场，暂告一段落。）"
    return


## ---------------------------------------------------------------------------
## 四、Demo v5：**场景 CG 版**（全屏 CG ＋ 羽化遮罩）
##     ⭐ 与立绘版（theater_demo_l1）的对比点：
##        场景 CG 是 1920x1080 全屏 → **没有立绘卡片的矩形边界问题**
##        （⚠️ 但人物特写 CG 只有 1057x1400，用它会回到同样的边界问题）
##     ⛔ 仍不是正式内容，仅用于比对两种画面来源
## ---------------------------------------------------------------------------
label theater_demo_l1_cg:
    $ play_bg("theater_demo")

    # ---- 全屏场景 CG（去饱和）＋ 羽化暗角 ----
    scene cg_gate at theater_raw
    with Dissolve(1.2)
    $ play_sfx("candle")

    show screen theater_banner("推理剧场", "——木更津悠也的结论——")

    "（这里是地狱之门。）"
    "（没有窗。七八米高处，只有一个箭孔。）"

    "他说：多侍摩没有死。"
    "他说：两年前下葬的，不是他。"

    pause 0.5
    $ play_sfx("lock")

    "（而那间屋子，是上了锁的。）"
    "——钥匙，在他的左手里。"

    pause 1.2

    "（……可是。）"
    "（棺里的人，两年前就死了。）"
    "（而且，被砍了头。）"

    pause 1.0
    hide screen theater_banner
    scene black
    with Dissolve(0.8)

    "（——推理剧场，暂告一段落。）"
    return


## ---------------------------------------------------------------------------
## 五、Demo 对比组：**人物特写 CG** vs **全屏剪影 CG**（都用同一套羽化）
##   🔴 2026-09-14 发现：项目已有「**雾中人影版**」剪影 CG —— R01–R21 共 **21 张，全部 1920x1080**
##      （见 design/art-bible/资产规格与命名规范.md：62/75 行），即**专为推理剧场做的全屏剪影素材**。
##   ⚠️ 而人物特写 CG（如 cg_tashima_20_coffin_rest）仍是 1057x1400 —— 与立绘同规格，会有矩形边界。
## ---------------------------------------------------------------------------

# 🗑 2026-09-21 删 (a)「人物特写 CG 版」label theater_demo_l1_personcg：选型 Demo、全项目零
#   jump/call（死代码），其 unlock_cg("cg_tashima_20_coffin_rest") 永不可达；v7 图鉴解锁由
#   d4 cg_ossuary_body 承担。推理剧场正式段＝theater_l1/l2/l3。详见看板 §一百六十八。
## (b) 全屏剪影 CG 版（「雾中人影版」R21 = 棺·正午）
label theater_demo_l1_silhc:
    $ play_bg("theater_demo")

    scene cg_silhouette_coffin_noon_r21 at theater_raw
    with Dissolve(1.2)

    show screen theater_banner("推理剧场", "——木更津悠也的结论——")
    "（棺。正午的光。）"
    "他说：多侍摩没有死。"
    "（……可是。）"
    "（棺里的人，两年前就死了。）"
    hide screen theater_banner
    scene black
    with Dissolve(0.8)
    "（——推理剧场，暂告一段落。）"
    return


## ===========================================================================
## 六、正式段：L1 推理剧场（接入 d4_lecture 末尾）
## ---------------------------------------------------------------------------
## 位置：辻村「什么都别说了，开棺吧。」之后、`jump node_n1` 之前
## 依据：真相圣经 F.4（五个参数）
## 素材（🔁 2026-09-21 主人定镜头顺序，见 §一百六十九／§一百七十一／§一百七十二）：**两段镜头**——
##    ① 先 **cg_theater_tashima_clean**（颈上无血原版 `cg_tashima_20.jpg`，MD5 FE81504A9F：头颈完好、白衣、
##       安详卧棺、颈根干净；1057×1400 竖幅 fit=contain 居中、两侧黑边）＝**棺中躺着的他**；
##    ② 黑场＋脚步声后切 **cg_silhouette_coffin_noon_r21**（1920×1080 横版剪影 at theater_raw）＝棺盖斜开、
##       棺内空、一道无脸人影已立于棺旁——即**「他出来了」**（起身过程不做实拍，走 F.4 黑场＋音效语言）。
##    ⭐ 推理剧场是木更津的**假想／结论演绎、不是客观现场**，故不出现真实开棺尸体颈上的黑血；
##       有血 v7（cg_ossuary_body＝cg_tashima_20_coffin_rest.jpg）只用于 d4 真实开棺揭示、勘验屏与图鉴。
##    R21 另用于 theater_demo_l1_silhc／theater_cmp_sil 选型 Demo 与 epilogue cg_ossuary_dark（未删，复用）。
## ⭐ 破绽（F.4 参数⑤）：画面顺着假说演到「人已离棺而立」，字幕却顶回「这口棺里躺着的就是多侍摩、一个月前已死」，
##    画面（他出来了）与陈述（他死在棺里）直接对撞。
## ✅ 2026-09-21 对照原作核台词（d4_sizuma:539/547/581/598；真相圣经第一层 :1648/:1673）：
##    多侍摩死于**一个月前**（非「两年前」——两年前入棺的是真日纱，属 L4，木更津此时不知）；
##    假说为本人**还阳／在棺中苏醒**（非「下葬的是别人」的替身说）；密室靠旧主人**第三把钥匙 another key**
##    （非「钥匙在死者左手」——那是凶手错把有马当伊都、有马左手握钥匙、伊都才是左撇子的另一线索，d4:598）。
##    注：保留的选型 Demo（theater_demo_l1_cg/_silhc，零 call）仍含旧「两年前/左手里」字样，系历史留底、不可达，不改。
## ⛔ 纪律：无 BGM（F.4）· 无对错反馈 · 不出现「客观镜头」；竖图两侧黑边为 fit=contain 设计内留白
## ===========================================================================
label theater_l1:
    call prelude_prejudge("L1", "U-1", 1)   # 剧场前预断（灯没亮前你先怎么想，可跳过）
    $ renpy.block_rollback()  # 回退边界：单向门（2026-09-15 待办15·裁定②）
    $ play_bg("theater_l1")
    $ stop_bg(fade=1.4)                 # F.4 规格：无 BGM，只留环境音

    # 🔁 2026-09-21 主人裁定：L1 是**假想演绎**，用颈上无血的原版 cg_tashima_20.jpg（逻辑名
    #   cg_theater_tashima_clean）；真实开棺的有血 v7（cg_ossuary_body）只在 d4 勘验/图鉴。见 §一百七十一。
    scene cg_theater_tashima_clean
    with Dissolve(1.4)
    $ play_sfx("candle")

    show screen theater_banner("推理剧场", "——木更津悠也的结论——")

    "（棺。）"
    "（午后的光，只能照到门口那一小块。）"

    "他说：多侍摩没有死。"
    "他说：他在棺中，苏醒了过来。"

    # ---- ② 他「出来」（2026-09-21 主人定镜头顺序：先棺中躺卧的他 → 再人已离棺）----
    #   关键动作不做实拍（F.4）：黑场＋脚步声，再亮已是 R21——棺盖斜开、棺内空、一道无脸人影立于棺旁。
    #   横版 1920×1080 剪影 at theater_raw（与 L2–L5 同款全屏直放）；不补台词（H27：不替原作补下文）。
    scene black
    with Dissolve(0.6)
    $ play_sfx("footsteps_stone")
    scene cg_silhouette_coffin_noon_r21 at theater_raw
    with Dissolve(1.2)

    pause 0.6
    $ play_sfx("lock")

    "（而那间屋子，是上了锁的。）"
    "——他的手里，还有第三把钥匙。"

    pause 1.2

    # ---- 破绽（F.4⑤）：画面演到假说「人已离棺而立」，字幕却顶回「棺里躺着的就是他、一个月前已死」——画面/陈述对撞 ----
    "（可是。）"
    "（这口棺里躺着的，就是多侍摩。）"
    "（一个月前，就已经死了。）"

    pause 0.8
    hide screen theater_banner
    scene black
    with Dissolve(1.0)
# ⚠️ [10-08 勘察] 该 passage 无注册表键 => play_bg 完全 no-op（BGM 静默跳过保上一曲；环境音通道全程静默，故 :545 守卫不触发） ⛔ 别补键、⛔ 别删这行
    $ play_bg("theater_l1_end")
    return




## ===========================================================================
## 七、正式段：L2 推理剧场（接入 d7_lecture3 末尾）
## ---------------------------------------------------------------------------
## 位置：麦卡托「以上就是我要说的全部。」／「谁也没再说一句话。」之后、
##       掌声与木更津入场之前
## 陈词者：麦卡托（状况构筑 · 指认木更津是共犯／凶手）
## 素材：cg_silhouette_spire_night_r08（尖塔窄窗·礼帽雪茄影＝麦卡托在场）
##       cg_silhouette_kisarazu_spire_night（木更津剪影）
##       cg_silhouette_sugihiko_spire_night（菅彦剪影）
##       cg_silhouette_mitsue_spire_night（雾绘剪影）
## ⭐ 破绽：他说「木更津是凶手」——画面里站在窗前的，却是戴礼帽抽烟的人影
## ⛔ 无 BGM · 无对错反馈 · 不出现客观镜头
## ===========================================================================
label theater_l2:
    call prelude_prejudge("L2", "U-1/U-2", 2)   # 剧场前预断
    $ renpy.block_rollback()  # 回退边界：单向门（2026-09-15 待办15·裁定②）
    $ play_bg("theater_l2")
    $ stop_bg(fade=1.4)

    # ---- 嫌疑人选择：选谁，就显示谁的剪影 ----
    menu:
        "（麦卡托的目光扫过众人。他在指认谁？）"
        "木更津悠也":
            $ _l2_suspect_cg = "cg_silhouette_kisarazu_spire_night"
        "今镜菅彦":
            $ _l2_suspect_cg = "cg_silhouette_sugihiko_spire_night"
        "今镜雾绘":
            $ _l2_suspect_cg = "cg_silhouette_mitsue_spire_night"
        "麦卡托鲇":
            $ _l2_suspect_cg = "cg_silhouette_spire_night_r08"

    $ renpy.show(_l2_suspect_cg, at_list=[theater_raw])
    with Dissolve(1.4)
    $ play_sfx("candle")

    show screen theater_banner("推理剧场", "——麦卡托的结论——")

    "（尖塔。窄窗。）"
    "（逆光里，有一个人影。）"

    # ---- P1-3 D1：锦书翻页（道具特写 · 破绽前置演示 · 2026-09-30 阶段 5）----
    # 位置：麦卡托的结论之前，先演示「锦书＝证据载体」的道具仪式感
    # 呼应：L2 破绽后紧接 D4 卷轴考据（P1-3 D2+D4 已落地）——形成「道具→破绽→考据」递进
    hide screen theater_banner with Dissolve(0.4)
    scene black with Dissolve(0.6)
    call theater_l2_d1_jin
    $ renpy.show(_l2_suspect_cg, at_list=[theater_raw])
    with Dissolve(1.0)
    show screen theater_banner("推理剧场", "——麦卡托的结论——")
    with Dissolve(0.6)

    pause 0.6
    $ play_sfx("lock")

    # ---- 选对/选错反馈（⛔ 必须在他开口说结论**之前**给出：先猜后验）----
    #     错项＝用**剧本推理链**否定（麦卡托刚讲完的那套排除法），不靠画面形态
    if _l2_suspect_cg == "cg_silhouette_kisarazu_spire_night":
        "（麦卡托要指的那个人，是木更津。）"
        "（今镜家的人，静马不会轻易放进门——能让他开门的，只有木更津这个「客人」。）"
    elif _l2_suspect_cg == "cg_silhouette_sugihiko_spire_night":
        "（菅彦？）"
        "（他是排除法里从头到尾没下过楼的那一个——一直待在二楼。）"
        "（在楼上接住那颗头的，是共犯。动刀的人，在楼下。）"
    elif _l2_suspect_cg == "cg_silhouette_mitsue_spire_night":
        "（雾绘？）"
        "（她下过楼梯。麦卡托划名字的时候，她是第一批被划掉的。）"
        "（下过楼的人就不在二楼；不在二楼，就接不上那颗从庭院抛上来的头。）"
    elif _l2_suspect_cg == "cg_silhouette_spire_night_r08":
        "（麦卡托自己？）"
        "（他是被静马请来、站在台上讲推理的那个人。）"
        "（他要指的人，得从坐在他对面的那几个里挑。）"

    "（我抬起头。）"

    "他说：木更津才是本案的真凶。"
    "他说：斩首与密室，都是为了让侦探的逗留显得自然——"
    "——状况构筑。"

    # ---- 破绽段：画面强制切回麦卡托自己(r08)，保证「是他自己」自洽 ----
    $ renpy.show("cg_silhouette_spire_night_r08", at_list=[theater_raw])
    with Dissolve(1.2)

    "（高顶礼帽。黑斗篷。手杖。）"
    "（窗洞中央，站着的人，高挑挺拔。）"

    pause 1.0

    # ---- 破绽：画面（麦卡托自己）与结论（木更津是凶手）对撞 ----
    "（可是。）"
    "（窗前这个人影——不是木更津。）"
    "（是他自己。）"

    # ══════════════════════════════════════════════════════════════════
    # [逆向实装 · 2026-11-05 · 推理剧场「红蓝字」交互层 · 主人裁定 interactive]
    #   灵感：海猫鸣泣之时（红字＝不可否／蓝字＝可驳）
    #   ⭐ 为什么放这里：上面三句是**现象**（画面里站着谁），
    #      上面那句「他说：木更津才是本案的真凶」是**归因**。
    #      本作 C7（现象层不可改）与归因开放，在这里第一次变成玩家手上的动作。
    #   ⛔ 颜色只标「可驳/不可驳」，⛔ 不标「对/错」（C17 系统不得代劳）
    #   ⛔ 不计数（C3）：⛔ 无「共 N 句／还剩 N 次／驳倒 N 条」
    #   ⛔ 驳蓝字只能引红字；引错＝静默（只说"说的不是同一件事"，⛔ 不说"错了"）
    # ══════════════════════════════════════════════════════════════════
    if not trb_done("l2"):
        menu:
            "（把这两句放在一起：一句是他说的，一句是我看见的。）"
            "（驳他：「窗前这个人影——不是木更津。」）":
                $ trb_rebut("l2")
                "[trb_rebut_text('l2')]"
                # ⛔ 不给"你驳对了"的确认：只让现象自己说话（C17）
                "（一个人影，不能同时是他，又不是他。）"
                "（所以那句话，站不住。）"
            "（驳他：「高顶礼帽，黑斗篷，手杖。」）":
                # 引的是**现象但不指向矛盾**（是"他是谁"的线索，不是"他说的对不上"）
                $ act_record("theater_l2_rebut_miss", "stance", "theater", "l2",
                             choice="opt1", text="（驳他：「高顶礼帽，黑斗篷，手杖。」）")
                "[trb_miss_text('l2')]"
                "（这两句可以同时为真。是我找错了地方。）"
            "（先不驳。听他说完。）":
                $ act_record("theater_l2_rebut_skip", "stance", "theater", "l2",
                             choice="opt2", text="（先不驳。听他说完。）")
                "（我把话咽了回去。）"
                "（可那句话，已经在我心里留下了毛边。）"

    pause 0.8

    # ---- P1-3 D3：黑影从走廊走过（剪影演示 · 2026-09-30 阶段 6）----
    # 位置：破绽段之后、D4 卷轴之前——破绽"人影之谜"的视觉化延伸
    hide screen theater_banner with Dissolve(0.4)
    scene black with Dissolve(0.6)
    call theater_l2_d3_corridor  # 内部含 scene black 收尾（横幅由 theater_d3_demo 自挂自摘）

    # ---- P1-3 D4：圣女传说考据（卷轴 lecture · 2026-09-30）----
    # 位置：破绽段后作为「考据延伸」——展示塞尔能小传（呼应 d3_amine.rpy:188-202）
    # ⛔ 此处不再重挂横幅：破绽已播完，D4 卷轴段不挂横幅，重挂＝零内容空转（2026-10-07 审计修）
    hide screen theater_banner with Dissolve(0.4)  # 防御性清理（no-op）
    scene black with Dissolve(0.6)
    call theater_l2_scroll  # 内部含 scene black 收尾

# ⚠️ [10-08 勘察] 该 passage 无注册表键 => play_bg 完全 no-op（BGM 静默跳过保上一曲；环境音通道全程静默，故 :545 守卫不触发） ⛔ 别补键、⛔ 别删这行
    $ play_bg("theater_l2_end")
    return


## ===========================================================================
## 七-A、P1-5 假高潮反转（2026-09-30 批次2 余项）
## ---------------------------------------------------------------------------
## 设计规格：docs/02_系统设计/P1-5_推理剧场假高潮反转_设计规格_20260929.md
## 挂点：L3 之前（木更津指认雾绘前）
## 机制：假解 → 短暂认同 → 自破 → 静默 → 真解引入
## 5 拍约 45-65 秒
## ⚠️ 与 P1_EX 过早指认严格区分（规格 §1.2）：
##   · 假高潮由**侦探主动**触发（演出结构），不是玩家选择
##   · 假高潮**不改变剧情走向**，仅为 L3 铺垫
##   · 演出语言：「我猜对了！……不对。」 vs EX 的「你猜对了但拿不出证据」
## ⛔ 文案纪律：
##   · 假解不得指向真凶（绢代）或关联人（畝傍/香月/伊都）
##   · 假解必须有明显破绽（侦探在拍 3 自破时能自然指出）
##   · 自破由侦探自己说出，简洁有力（≤30 字），指向真解核心（"备用钥匙"）
##   · 自破不得直接说出真解，不得过度表演
## 视觉：复用 P0-7 §3.8 三件套（黑场 + 朱红短句 + 静默）
## ===========================================================================
label theater_fake_climax:
    $ renpy.block_rollback()
    $ play_bg("theater_l3")
    $ stop_bg(fade=1.4)

    # ---- 拍 1：假解（约 15 秒）----
    # 侦探宣称已解，列出三条伪证
    # ⚠️ 三条伪证必须是玩家已能观察到的现象（H 类）
    scene cg_silhouette_koma_r18 at theater_raw
    with Dissolve(1.4)
    $ play_sfx("candle")

    show screen theater_banner("推理剧场", "——木更津悠也的结论——")

    "他说：真相只有一个。"
    "他说：凶手是——"

    pause 0.5
    $ play_sfx("lock")

    "他说：畝傍。"

    pause 0.3

    "他说：第一，地狱之门的目击。"
    "他说：第二，食物分发的权限。"
    "他说：第三，连续数月的投毒。"

    pause 0.8

    # ---- 拍 1 结尾：朱红短句（三件套）----
    hide screen theater_banner
    scene black with Dissolve(0.5)
    $ start_assertion(level=2)
    centered "真相只有一个？" with Dissolve(0.8)
    pause 1.5
    $ end_assertion()

    # ---- 拍 2：短暂认同（约 3-5 秒）----
    # 玩家视角跟随侦探节奏，画面轻微聚焦
    scene cg_silhouette_koma_r18 at theater_raw
    with Dissolve(0.5)
    $ sound_absence(keep="clock_tick", fade=0.5)
    pause 2.0

    # ---- 拍 3：自破（约 15-20 秒）----
    # 侦探突然否掉假解，指向真解核心（"备用钥匙"）
    # ⚠️ 自破语句 ≤30 字，由侦探自己说出
    scene black with Dissolve(0.5)
    $ play_sfx("clock_tick")

    "……不对。"

    pause 0.5

    "这解释不了——"

    pause 0.8

    "备用钥匙。"

    pause 0.5

    "我不是侦探。"

    pause 0.3

    "我只是……一个讲故事的人。"

    pause 1.0

    # ---- 拍 4：静默过渡（约 5 秒）----
    # 黑场，静默
    scene black with Dissolve(0.8)
    $ sound_absence(fade=1.0)
    pause 3.0

    # ---- 拍 5：真解引入（约 5-10 秒）----
    # L3 真解演出正式开场（跳转 theater_l3）
    scene black with Dissolve(0.5)
    return


## ===========================================================================
## 八、正式段：L3 推理剧场（接入 ch3_truth_reveal 末尾）
## ---------------------------------------------------------------------------
## 位置：H14/H15 挂载之后、`jump node_n3` 之前
## 陈词者：木更津（比拟杀人 · 指认雾绘）
## 素材：cg_silhouette_koma_r18（黑暗虚空·九枚静物＝比拟的物象）
## ⭐ 破绽：画面摆齐了靴／橘／白粉／披肩／棺……（原作九件 d7:1369-1370：靴子·橘子·白粉·披肩·棺材／孪生·枪·帽子·十字架）——缺的那一部，是日文名的第十部
## ===========================================================================
label theater_l3:
    call prelude_prejudge("L3", "U-3/U-4", 3)   # 剧场前预断
    $ renpy.block_rollback()  # 回退边界：单向门（2026-09-15 待办15·裁定②）
    $ play_bg("theater_l3")
    $ stop_bg(fade=1.4)

    scene cg_silhouette_koma_r18 at theater_raw
    with Dissolve(1.4)
    $ play_sfx("candle")

    show screen theater_banner("推理剧场", "——木更津悠也的结论——")

    "（黑暗。线框。）"
    "（九枚静物，悬在虚空里。）"

    "他说：这些物象，对着十部国名系列。"
    "他说：凶手是雾绘。"
    "他说：断头台上的她，就是最后一件。"

    pause 0.6
    $ play_sfx("lock")

    "（靴子。橘子。白粉。披肩。棺。）"
    "（连体。枪。礼帽。十字。）"

    pause 1.0

    # ---- P1-3 D1-1：甲胄空无一物（占位 · 2026-09-30 阶段 5 待定）----
    # 位置：九件静物点名之后、D2 断头台三态之前——形成"道具→手法→破绽"递进
    # 象征：靴子被点名 → 特写甲胄内部空无一物 → 强化"铁靴不是凶手所穿"
    # ⛔ 挂点裁定：本处插入后 L3 有 D1+D2+破绽+破绽尾 四层演出，节奏偏紧
    # 决策：暂不接入，等 D1 美术到位 + 节奏验证后再启用（见 P1-3 设计规格 §10.6）
    # 启用方式：在此位置插入：
    #   hide screen theater_banner with Dissolve(0.4)
    #   scene black with Dissolve(0.6)
    #   call theater_l3_d1_armour    # 需新增 label，参考 theater_l2_d1_jin 模式
    #   scene cg_silhouette_koma_r18 at theater_raw
    #   with Dissolve(1.0)
    #   show screen theater_banner("推理剧场", "——木更津悠也的结论——") with Dissolve(0.6)

    # ---- P1-3 D2：断头台活体斩首三态（破绽前置演示 · 2026-09-30）----
    #   演示结束回切原剪影 CG，再进破绽；剧场条标题切「——木更津悠也的结论——」
    hide screen theater_banner with Dissolve(0.4)
    scene black with Dissolve(0.6)
    call theater_l3_tri
    scene cg_silhouette_koma_r18 at theater_raw
    with Dissolve(1.0)
    show screen theater_banner("推理剧场", "——木更津悠也的结论——")
    with Dissolve(0.6)

    # ---- 破绽：第十部是《日本樫鸟之谜》——她看不懂日语 ----
    "（可是。）"
    "（第十部，是日文的书名。）"
    "（而她——读的是拉丁语和英语。）"

    # ══════════════════════════════════════════════════════════════════
    # [逆向实装 · 2026-11-05 · 红蓝字交互层 · L3]
    #   同上：上面三句是现象，上面那句「他说：凶手是雾绘」是归因。
    #   ⛔ 只标可驳/不可驳，⛔ 不标对错；⛔ 不计数；引错静默。
    # ══════════════════════════════════════════════════════════════════
    if not trb_done("l3"):
        menu:
            "（把这两句放在一起：一句是他说的，一句是我看见的。）"
            "（驳他：「第十部，是日文的书名。」）":
                $ trb_rebut("l3")
                "[trb_rebut_text('l3')]"
                "（一个读拉丁语和英语的人，认不出日文。她也不可能把它排进她的第十部。）"
                "（所以那句话，站不住。）"
            "（驳他：「九枚静物，悬在虚空里。」）":
                $ act_record("theater_l3_rebut_miss", "stance", "theater", "l3",
                             choice="opt1", text="（驳他：「九枚静物，悬在虚空里。」）")
                "[trb_miss_text('l3')]"
                "（这两句可以同时为真。是我找错了地方。）"
            "（先不驳。听他说完。）":
                $ act_record("theater_l3_rebut_skip", "stance", "theater", "l3",
                             choice="opt2", text="（先不驳。听他说完。）")
                "（我把话咽了回去。）"
                "（可那句话，已经在我心里留下了毛边。）"

    pause 0.8
    hide screen theater_banner
    scene black
    with Dissolve(1.0)
# ⚠️ [10-08 勘察] 该 passage 无注册表键 => play_bg 完全 no-op（BGM 静默跳过保上一曲；环境音通道全程静默，故 :545 守卫不触发） ⛔ 别补键、⛔ 别删这行
    $ play_bg("theater_l3_end")
    return


## ===========================================================================
## 九、正式段：L4 推理剧场（接入 ch10_l4_start 末尾）
## ---------------------------------------------------------------------------
## 位置：香月指认「今镜绢代」收束后、`jump node_n4` 之前
## 陈词者：香月（＝玩家操作角色）——第一人称「我」
## 素材：cg_silhouette_gallery_night_r14（无限画廊·面部涂没＝身份被抹去）
## ⭐ 破绽：他念出「绢代」之名——画廊两侧肖像脸全被涂黑，没有一张能证明是她（身份是断言、非辨认）
## ⚠️ 视觉：无第三人称旁观者（banner 用「我的结论」）
## ===========================================================================
label theater_l4:
    call prelude_prejudge("L4", "U-5/U-6", 4)   # 剧场前预断
    $ unlock_diagram("b3_wig_head_swap")
    $ unlock_diagram("b4_ash_restore")
    $ renpy.block_rollback()  # 回退边界：单向门（2026-09-15 待办15·裁定②）
    $ play_bg("theater_l4")
    $ stop_bg(fade=1.4)

    scene cg_silhouette_gallery_night_r14 at theater_raw
    with Dissolve(1.4)
    $ play_sfx("candle")

    show screen theater_banner("推理剧场", "——我的结论——")

    "（画廊。金框。百合纹。）"
    "（每一张脸，都被涂黑了。）"

    "我说：日纱就是绢代。"
    "我说：雾绘不可能利用日文的第十部。"
    "我说：密室——本来就不存在。"

    pause 0.6
    $ play_sfx("page_turn")

    "（纤细的人影，立在尽头那点昏黄里。）"
    "（两侧金框里，一张张脸，全是黑的。）"

    pause 1.0

    # ---- P1-3 D1：备用钥匙从灰下取出（道具特写 · 2026-09-30 阶段 5）----
    # 位置：D2 三态之前——先演示「道具本身」（D1 特写），再演示「手法时序」（D2 三态），再破绽
    # 分工：D1＝"钥匙的仪式感"（静帧）｜D2＝"覆灰→取钥→复原"（动态）
    hide screen theater_banner with Dissolve(0.4)
    scene black with Dissolve(0.6)
    call theater_l4_d1_key
    scene black with Dissolve(0.4)

    # ---- P1-3 D2：备用钥匙使用三态（破绽前置演示 · 2026-09-30 阶段 2-3）----
    hide screen theater_banner with Dissolve(0.4)
    scene black with Dissolve(0.6)
    call theater_l4_tri
    scene cg_silhouette_gallery_night_r14 at theater_raw
    with Dissolve(1.0)
    show screen theater_banner("推理剧场", "——我的结论——")
    with Dissolve(0.6)

    # ---- 破绽：名字念得笃定，满廊涂黑的脸却没一张能对上（身份是断言、不是辨认）----
    #   旧破绽「密室不存在→门为何锁着」弃用：L4 已用备用钥匙（d8:368/431）解释锁门，属伪破绽；
    #   改身份/脸母题，贴合 r14「面部涂没＝身份被抹去」，并与 L5「她从未出现（缺席）」区分（本段＝在场却不可辨认）。
    "（可是。）"
    "（我念出了那个名字——）"
    "（这满廊的脸，却没有一张，能证明是她。）"

    pause 0.8
    hide screen theater_banner
    scene black
    with Dissolve(1.0)
# ⚠️ [10-08 勘察] 该 passage 无注册表键 => play_bg 完全 no-op（BGM 静默跳过保上一曲；环境音通道全程静默，故 :545 守卫不触发） ⛔ 别补键、⛔ 别删这行
    $ play_bg("theater_l4_end")
    return


## ===========================================================================
## 十、正式段：L5 推理剧场（接入 ch3_ultimate_confront · 全周目）
## ---------------------------------------------------------------------------
## 🔄 2026-09-15 主人拍板：推理剧场全层（L1–L5）适用一周目+——
##     原「L5 仅二周目+」口径废止。L5 接入点＝置棺室终极对质开场（全周目必经）。
##     一周目语义＝香月自己的解答先以画面演绎（随后对质正文展开）；
##     二周目起语义＝玩家归因的想象（不变）。
##     ⛔ 与「倒带→L5 重演（N5′ 交互节点 · 二周目）」裁定互不相干：剧场是纯演出段，
##        不挂 Flag、无交互、无对错反馈；N5′ 门槛与 L5 层门 Flag 纪律不受影响。
## 位置：对质开场「姑且就做一回木更津」之后、长篇复盘之前
## 陈词者：一周目＝香月 ｜ 二周目+＝读者／玩家自己
## 素材：cg_silhouette_threads_r19（绝对虚空·生命之线被剪断）
## ⭐ 破绽：画面里没有「她」——「她」从来没有被验证过（R11）
## ⚠️ 完全「我」的视角：无任何角色在场；banner 用「我的解答」
## ===========================================================================
label theater_l5:
    # L5剧场由统一门控判定：二周目以上，或一周目满足全收集硬核条件。
    $ _l5_gate = theater_l5_gate_ok() if callable(theater_l5_gate_ok) else False
    if not _l5_gate:
        return
    call prelude_prejudge("L5", "U-7", 5)   # 剧场前预断
    $ renpy.block_rollback()  # 回退边界：单向门（2026-09-15 待办15·裁定②）
    $ play_bg("theater_l5")
    $ stop_bg(fade=1.4)

    scene cg_silhouette_threads_r19 at theater_raw
    with Dissolve(1.4)
    $ play_sfx("candle")

    show screen theater_banner("推理剧场", "——我的解答——")

    "（虚空。）"
    "（三条线。中间一条，已经断了。）"

    "我说：执笔的人，是我。"
    "我说：知情不报的人，是我。"
    "我说：拉上帷幕的人——也是我。"

    pause 0.6
    $ play_sfx("lock")

    "（镰刀横悬。沙漏还在漏。）"
    "（高大人影背对画面。看不见脸。）"

    pause 1.0

    # ---- P1-3 D3：黑影从地下通道走出（剪影演示 · 2026-09-30 阶段 6）----
    # 位置：破绽段之前——"黑影出现"呼应破绽"她从未出现"（在场 vs 缺席的视觉反讽）
    hide screen theater_banner with Dissolve(0.4)
    scene black with Dissolve(0.6)
    call theater_l5_d3_underground  # 内部含 scene black 收尾
    scene cg_silhouette_threads_r19 at theater_raw
    with Dissolve(1.0)
    show screen theater_banner("推理剧场", "——我的解答——")
    with Dissolve(0.6)

    # ---- 破绽：「她」不在画面里 ----
    "（可是。）"
    "（身后的「她」——）"
    "（画面里，从来就没有出现过。）"

    pause 0.8
    hide screen theater_banner
    scene black
    with Dissolve(1.0)
# ⚠️ [10-08 勘察] 该 passage 无注册表键 => play_bg 完全 no-op（BGM 静默跳过保上一曲；环境音通道全程静默，故 :545 守卫不触发） ⛔ 别补键、⛔ 别删这行
    $ play_bg("theater_l5_end")
    # ---- L5 落幕墨痕（原挂 theater_replay，10-07 迁至本活跃段）----
    # 六段空白各压一道「被涂掉的旧文本」：现象层·零信息增量（H27 核稿定稿口径，
    # 不替原作补下文、不给任何指向）；浮现闸门＝reached_layer() >= ink_layer（手帐详情页）——
    #   实测口径：add_ink 签名默认 layer=4（flags.rpy:176），本 6 条未传参 → ink_layer=4；
    #   ⛔ 原注释写 layer=5 属旧设计口径、与实现不符，10-07 订正为实测 4。
    # 玩家去手帐翻，发现「记录被谁动过」＝剧场矛盾点的墨痕化。
    # ⛔ add_ink 幂等且未入账静默跳过；R 类判定链与 U11 公平性区不碰。
    # 迁移依据：theater_replay 为 10-07 全库实测 jump 0 ／ call 0 的孤立 label，
    #   本 6 条是其现全库唯一落账处，不迁移则墨痕永不浮现（10-07 日志 0x-t）。
    $ add_ink("H18", "关于那扇门的一行观察，被涂去了一半。")
    $ add_ink("H03", "关于那具躯体的一行字，被涂掉了。")
    $ add_ink("H23", "指纹记录的下方，压着几行被划掉的字。")
    $ add_ink("H24", "署名之下的日期，被涂改过。")
    $ add_ink("H30", "关于额发的一行观察，被墨线划去了。")
    $ add_ink("H21", "覆灰的那几行，被重新写过。")
    return

## ===========================================================================
## 5.6 theater_replay —— N5′ 重演（2026-09-15 主人拍板采纳 L5 重演方案 · 画面版）
## ----------------------------------------------------------------------------
## 依据：docs/02_系统设计/L5重演系统设计方案_20260914.md §3（机制规格／视觉语言／四参数）＋§5（引信清单）。
## 定位：倒带（09-11 删）的转世——「重演 ＝ 玩家归因的想象」，仅此一次，只服务 L5。
##   ⛔ 不是 F.4 剧场的第 L6 份（参数②：L5 为终点），是 N5′ 节点上的独立一段。
## 触发：ch3_final_scene · n5_blank_reveal（六条批注＝引信）之后 · 玩家选择「重演」；
##   门控 week_count >= 2（二周目限定，主人 2026-09-15 拍板；一周目不出现本选择）。
## 内容：U11 六条暗线批注（真相圣经 F.5「暗线（N5 揭示）」列，单一数据源）的画面化——
##   六段空白 · 第三人称「他」的动作字幕（§3.3：无叙述只有动作）· 虚焦入出 · 无 BGM（静场）。
## ⭐ 破绽（F.6 公平性，§3.3 必留一处矛盾）：末段黑场——稿子第一页页脚压着「——闭幕。」，
##   与 R13「全书最后四字」矛盾（N5′ 时 R13 必已在手）。
## ⛔ 四参数全守：①内容＝玩家归因非事实 ②只此一次 ③无对错反馈/不计数（A.5）④素材只用已获 Flag。
## 音频：play_bg 未注册 cue（BGM 保持/静默＋环境音停）＝静场（§3.3 无 BGM）；音效复用已注册项。
## ⚠️ 本 label 内 scene 会清特效层（与 n5_blank_reveal 同），返回后由调用方维持现状。
## ===========================================================================
## ⛔⛔ 2026-10-07 裁定：本 label 已下线（有记录的主动下线，⛔ 非缺陷）----
##   ① script/epilogue.rpy:1152「L5 达成后不再播放U11回放或设置独立重演入口。」
##   ② script/epilogue.rpy:1236「⛔ 不复活倒带系统（09-11 裁定）」
##   全库 jump 0 ／ call 0＝玩家不可达；代码保留仅供开发留底（归档 §一百七十 保留·禁止删除）。
##   原 6 条 add_ink 墨痕已于 10-07 迁至 theater_l5 尾段，本 label 不再落墨。
##   ⛔ 恢复须知：复活前必须先推翻上面 ①② 两条裁定；只把 call 加回 epilogue 属于
##      「恢复只要改一行」的假复活，与屏/函数引用一并作废（MEMORY 铁律 34）。
# ⛔ 死代码（2026-10-08 勘察）：theater_replay / theater_cmp_bg / theater_cmp_sil 全库 0 调用，不可达（重演已下线）。
#    ⛔ 勿在主线 call／jump。⚠️ 本区块 1042 行起的 transform theater_tri_pos 是**活资源**（被 theater_tri_demo 使用），归档切走前必须先摘出——
#      但按 2026-10-07 裁定本块已登记「保留·禁止删除」，实际处置＝保留（详见看板 §七百二十八）。
#    ⚠️ 另：screen theater_catch 被 _screen_audit_probe.rpy:188 引用，切走会让该探针失效。
#    ✅ 2026-10-22 复核（批 CG · 地面真值）：theater_replay／theater_cmp_bg／theater_cmp_sil 三处
#       全库 0 跳转、动态跳转亦无目标（同 165 行同法复核）⇒ 确证不可达；本块 1042 行起的
#       `transform theater_tri_pos` 仍是**活资源**（被 theater_tri_demo 使用）⇒ 保留不动、⛔ 勿整块切走。
label theater_replay:
    $ renpy.block_rollback()  # 回退边界：单向门（2026-09-15 待办15·裁定②）
    $ reset_theater_catch()  # P1-2：重演开始前重置捕捉列表
    $ play_bg("theater_replay")
    $ stop_bg(fade=1.4)

    show screen theater_banner("重演", "——我以为，当时是这样——")

    # ---- 🔴 P1 冻结探索窗口（2026-10-04 奥伯拉丁借鉴）----
    # Obra Dinn 核心设计：死亡瞬间定格，玩家可自由走动观察。
    # 每段 CG 展示后留 3 秒静帧，玩家可在此窗口内观察画面细节，
    # 再进入矛盾捕捉交互或推进下一段。
    # 注意：with <transform> 8.5.3 会 TypeError，故用 at 挂载动画。
    # ===========================================================================

    # ---- 虚焦入（at 挂载动画 1.1s 由糊转清——⛔ with <transform> 8.5.3 会 TypeError，见 §一）----
    scene cg_replay_d1_gate at theater_replay_in
    $ unlock_cg("cg_replay_d1_gate")
    $ play_sfx("candle")

    "（第一天。三点。）"
    "（他提着灯，走向那扇门——然后，把它从外面合上了。）"

    # ---- [P1] 冻结探索 · 第1段（3 秒静帧观察窗口）----
    pause 3.0

    # [P1-2 矛盾捕捉·第1段] 门/H18
    $ _ret = renpy.call_screen("theater_catch", "H18", 2.0)
    if _ret == "caught":
        $ catch_theater_ink("H18", "关于那扇门的一行观察，被涂去了一半。")

    scene black
    with Dissolve(0.5)
    scene cg_replay_d3_storage at theater_raw
    $ unlock_cg("cg_replay_d3_storage")
    with Dissolve(1.0)

    "（第三天。某扇门开过一次，又合上了。）"
    "（自始至终，没有一个人看见。）"

    # ---- [P1] 冻结探索 · 第2段（3 秒静帧观察窗口）----
    pause 3.0

    # [P1-2 矛盾捕捉·第2段] 躯体/H03
    $ _ret = renpy.call_screen("theater_catch", "H03", 2.0)
    if _ret == "caught":
        $ catch_theater_ink("H03", "关于那具躯体的一行字，被涂掉了。")

    scene black
    with Dissolve(0.5)
    scene cg_replay_d4_corridor at theater_raw
    $ unlock_cg("cg_replay_d4_corridor")
    with Dissolve(1.0)
    $ play_sfx("footsteps_stone")

    "（第四天。零点。）"
    "（他从自己每晚都走的那条走廊的那一侧，回来了。）"

    # ---- [P1] 冻结探索 · 第3段（3 秒静帧观察窗口）----
    pause 3.0

    # [P1-2 矛盾捕捉·第3段] 指纹/H23
    $ _ret = renpy.call_screen("theater_catch", "H23", 2.0)
    if _ret == "caught":
        $ catch_theater_ink("H23", "指纹记录的下方，压着几行被划掉的字。")

    scene black
    with Dissolve(0.5)
    scene cg_replay_d5_lake at theater_raw
    $ unlock_cg("cg_replay_d5_lake")
    with Dissolve(1.0)

    "（第五天。13:30。）"
    "（湖心。双生的人影。）"
    "（他不必在——他早就算准了，这个时辰用不着出面。）"

    # ---- [P1] 冻结探索 · 第4段（3 秒静帧观察窗口）----
    pause 3.0

    # [P1-2 矛盾捕捉·第4段] 署名/H24
    $ _ret = renpy.call_screen("theater_catch", "H24", 2.0)
    if _ret == "caught":
        $ catch_theater_ink("H24", "署名之下的日期，被涂改过。")

    scene black
    with Dissolve(0.5)
    scene cg_replay_d6_room at theater_raw
    $ unlock_cg("cg_replay_d6_room")
    with Dissolve(1.0)

    "（第六天。凌晨两点。她的房间。）"
    "（墙上，是她数过的日子。）"
    "（而门上，没有任何人来过的痕迹。）"

    # ---- [P1] 冻结探索 · 第5段（3 秒静帧观察窗口）----
    pause 3.0

    # [P1-2 矛盾捕捉·第5段] 额发/H30
    $ _ret = renpy.call_screen("theater_catch", "H30", 2.0)
    if _ret == "caught":
        $ catch_theater_ink("H30", "关于额发的一行观察，被墨线划去了。")

    scene black
    with Dissolve(0.5)
    scene cg_replay_d7_hall at theater_raw
    $ unlock_cg("cg_replay_d7_hall")
    with Dissolve(1.0)

    "（第七天。他听完了那第七种解答。）"
    "（台上最后的一件道具，退了场。）"

    # ---- [P1] 冻结探索 · 第6段（3 秒静帧观察窗口）----
    pause 3.0

    # [P1-2 矛盾捕捉·第6段] 覆灰/H21
    $ _ret = renpy.call_screen("theater_catch", "H21", 2.0)
    if _ret == "caught":
        $ catch_theater_ink("H21", "覆灰的那几行，被重新写过。")

    # ---- ⭐ 破绽（F.6）：黑场＋音效＋字幕——与 R13 矛盾，不给任何解释 ----
    scene black
    with Dissolve(0.6)
    $ play_sfx("page_turn")

    "（——还有那部稿子。）"
    "（翻开第一页。页脚，压着一行小字。）"
    "（「——闭幕。」——那四个字，从一开始就写好了。）"

    pause 1.0

    # ---- 虚焦出（at 挂载动画 1.2s 由清转糊，再沉黑场；收束帧＝第一天的那扇门，首尾同景成环）----
    scene cg_gate at theater_env_soft, theater_replay_out
    pause 1.4
    hide screen theater_banner
    scene black
    with Dissolve(0.8)
    return

## ===========================================================================
## 七、同场景对比 Demo（bg 空景 vs 同空间剪影 CG）
##   空间：地下置棺室（bg_crypt 与 cg_silhouette_coffin_noon_r21 同空间、同为 1920x1080）
##   差异：只在"有没有那个人影"
## ===========================================================================
label theater_cmp_bg:
    $ play_bg("theater_cmp")
    $ stop_bg(fade=0.4)
    scene bg_crypt at theater_raw
    with Dissolve(1.0)
    show screen theater_banner("同场景对比 · A", "——空景（无人）——")
    "（地下置棺室。）"
    "（没有人。）"
    hide screen theater_banner
    scene black
    with Dissolve(0.7)
    return

label theater_cmp_sil:
    $ play_bg("theater_cmp")
    $ stop_bg(fade=0.4)
    scene cg_silhouette_coffin_noon_r21 at theater_raw
    with Dissolve(1.0)
    show screen theater_banner("同场景对比 · B", "——雾中人影（同空间）——")
    "（地下置棺室。）"
    "（有一个人影。）"
    hide screen theater_banner
    scene black
    with Dissolve(0.7)
    return


# 🗑 2026-09-21 删「八、组合 Demo · theater_combo」整段（连同 init python declare_cg_frame 注册的
#   cg_frame_coffin_rest）：镜头语言选型 Demo（剪影 → 方案 B 边框推近 → 退回），全项目零 jump/call
#   （死代码）；cg_frame_coffin_rest 仅此段使用，故一并注销。注：正式段 theater_l1 画面 2026-09-21
#   演进：剪影 → v7 有血 cg_ossuary_body（§一百六十九）→ 假想无血原版 cg_theater_tashima_clean（§一百七十一）
#   → **两段镜头：无血卧棺 → 黑场脚步 → R21 空棺人影「他出来了」（§一百七十二）**；
#   l2/l3 仍用各自剪影。清理见 §一百六十八。


## ===========================================================================
## P1-3 D2 墨水画三态演出（2026-09-30 批次2 余项）
## ---------------------------------------------------------------------------
## 设计规格：docs/02_系统设计/P1-3_表演化解说道具_设计规格_20260929.md §2.2
## 素材：1600×480 三态横排图（外发已出图 → cg/diag_*.png，本批 2 张 P1）
## 机制：整图直放 ＋ 黑遮罩逐格淡出（格1 → 格1+2 → 全图），画外音交互驱动
## 布局：图 1600×480 居中偏上（x=160, y=240）；
##       格1 屏 x∈[160,660]｜格2 x∈[710,1210]｜格3 x∈[1260,1760]（间隔 50px）；
##       三格中心 x=410 / 960 / 1510；底部注释 y=758
## 文案纪律（规格 §5.2）：
##   ✅ 每态一句（≤15 字），共三句；三句叙事连贯（初态 → 中段 → 终态）
##   ⛔ 不得在演示中说出真凶
##   ⛔ 不得在演示中说出答案
## 挂点密度（规格 §3.2）：单层最多 2 类道具；D2 全项目 ≤4 处（本批 2 处：L3/L4）
## ⛔ 无 BGM（对齐剧场 F.4）；音效仅复用已注册 page_turn
## ===========================================================================

## 三态图定位（1600×480 居中偏上，为底部注释留空间）
## ⚠️ Ren'Py 8.5.3 ATL 不接受裸 `x`／`y`（会被当表达式触发 "two expressions in a row"）
##    必须用 `xpos`／`ypos`。
# 🔴 活资源（2026-10-08 勘察）：本 transform 被 theater_tri_demo 使用（renpy.show(img, at_list=[theater_tri_pos])）。
#    ⛔ 它虽然在「死代码」theater_cmp_sil 的区间里，但**绝对不能随死代码一起归档切走**。
transform theater_tri_pos:
    xpos 160
    ypos 240

## 三态遮罩 ＋ 底部注释（overlay 随 step 切换；图常驻不动 → 切换时不闪）
##   step=1：遮罩盖住格2＋格3（只露初态）
##   step=2：遮罩只盖格3（露初态＋中段）
##   step=3：无遮罩（三格全露）
## ⚠️ Ren'Py 8.5.3 Screen Language：
##    · `text`／`add Solid(...)` 无参形式不接受块属性 → 套 `hbox:` 才能挂 `xpos`／`ypos`
##    · `xpos` 与 `xalign` 互斥 → 不用 xalign，改用「宽盒 + text_align 0.5」让文本自身居中
##    · caption 盒宽 500 与三格宽度对齐（格1..格3 中心 x=410/960/1510 → 盒左 x=160/710/1260）
screen theater_tri_overlay(step, c1, c2, c3):
    zorder 60

    if step < 2:
        add Solid(Color("#000000")):
            xsize 1050
            ysize 480
            xpos 710
            ypos 240

    if step < 3:
        add Solid(Color("#000000")):
            xsize 500
            ysize 480
            xpos 1260
            ypos 240

    hbox:
        xpos 160
        ypos 758
        xsize 500
        text c1:
            text_align 0.5
            size 30
            color "#b8924a"

    if step >= 2:
        hbox:
            xpos 710
            ypos 758
            xsize 500
            text c2:
                text_align 0.5
                size 30
                color "#b8924a"

    if step >= 3:
        hbox:
            xpos 1260
            ypos 758
            xsize 500
            text c3:
                text_align 0.5
                size 30
                color "#b8924a"

## 通用三态演出流程（画外音交互驱动逐格揭示）
##   img     ：三态图路径字符串（相对 images/）
##   speaker ：陈词者前缀（"他说"／"我说"），运行时拼进对话行
##   banner2 ：剧场条第二行
##   c1..c3  ：三态底部注释（t₀／t₁／t₂）
##   s1..s3  ：三态画外音（每态一句，≤15 字，不含说话人前缀）
## ⚠️ 四处易踩：
##    ① `show <path>` 需要 image label；路径字符串须走 Python `renpy.show(img, at_list=[...])` + `renpy.with_statement(Dissolve(...))`（⛔ renpy 8.5.3 的 renpy.show() 无 transition 形参；原写法 TypeError「unexpected keyword argument 'transition'」）
##    ② `hide screen` 只接受裸屏名（不接受 args）→ 只 `hide screen theater_tri_overlay`
##    ③ Ren'Py 对话行不支持 f-string / `{param}` 插值 → 用 `<expr>` 内联拼接 speaker 与 s
##    ④ ATL transform 只识别 `xpos`/`ypos`；Screen Language 中 `x`/`y` 不是合法属性
label theater_tri_demo(img, speaker, banner2, c1, c2, c3, s1, s2, s3):
    # img 传的是**图解 key**（如 b1_guillotine），按玩家风格选择解析成图像名：
    #   svg → 程序化墨水画 diagram_<key>_ink ；ai → AI 厚涂 diagram_<key>_ai
    $ img = theater_tri_image(img)
    scene black with Dissolve(1.0)
    show screen theater_banner("推理剧场", banner2)
    $ play_sfx("page_turn")

    # 三态图常驻（开头显示一次、结尾隐藏一次；中间只切遮罩 → 图不闪）
    $ renpy.show(img, at_list=[theater_tri_pos])
    $ renpy.with_statement(Dissolve(0.8))

    # 初态：遮罩盖住中段＋终态
    show screen theater_tri_overlay(1, c1, c2, c3) with Dissolve(0.5)

    "<speaker>：<s1>"

    # 中段：遮罩只盖终态
    hide screen theater_tri_overlay
    show screen theater_tri_overlay(2, c1, c2, c3) with Dissolve(0.7)
    $ play_sfx("page_turn")

    "<speaker>：<s2>"

    # 终态：遮罩全撤
    hide screen theater_tri_overlay
    show screen theater_tri_overlay(3, c1, c2, c3) with Dissolve(0.7)
    $ play_sfx("page_turn")

    "<speaker>：<s3>"

    pause 1.2
    $ renpy.hide(img)
    $ renpy.with_statement(Dissolve(0.4))
    hide screen theater_tri_overlay
    # 2026-10-07 横幅审计加固：本 label 在上方挂了 theater_banner，原先一路挂到 return 都不摘，
    #   现有可达路径靠调用方「同 tag 重挂覆盖」兜住（L3:639／L4:707），但新增调用点极易漏 → 改成自挂自摘闭环。
    hide screen theater_banner
    return


## ===========================================================================
## P1-3 D2 · L3 断头台活体斩首三态（挂 theater_l3 破绽段之前）
## ---------------------------------------------------------------------------
## 挂点：推理剧场 L3 密室篇核心（本规格 §2.2 P1／§3.1）
## 手法：断头台**活体**斩首——时序关键＝剑落下时人还活着
## 衔接：三态揭示「机关已复位」后，接 L3 原破绽「第十部是日文书名」
## 文案：三句连贯、不点真凶（不提雾绘）、不点答案（不提比拟杀人／国名系列）
## ===========================================================================
label theater_l3_tri:
    $ unlock_diagram("b1_guillotine")
    call theater_tri_demo("b1_guillotine",
        "他说", "——断头台·活体斩首——",
        "t₀ · 就位", "t₁ · 落刃", "t₂ · 分离",
        "他坐下的时候，还是活的。",
        "剑落下的那一瞬，血还没流。",
        "而机关，已经复位了。")
    return


## ===========================================================================
## P1-3 D2 · L4 备用钥匙使用三态（挂 theater_l4 破绽段之前）
## ---------------------------------------------------------------------------
## 挂点：推理剧场 L4 揭示核心（本规格 §2.2 P1／§3.1）
## 手法：备用钥匙藏于日纱房柜覆灰之下，取用后**回原位覆灰完好**
## ⚠️ L4 陈词者是香月＝玩家「我」，故前缀用「我说」（与 theater_l4 一致）
## 文案：三句连贯、不点真凶（不提绢代／日纱身份）、不点答案（不提密室不存在）
## ===========================================================================
label theater_l4_tri:
    $ unlock_diagram("b2_spare_key")
    call theater_tri_demo("b2_spare_key",
        "我说", "——备用钥匙·覆灰取用——",
        "t₀ · 覆灰", "t₁ · 取钥", "t₂ · 复原",
        "灰很均匀，钥匙在灰下。",
        "灰被拨开，钥匙被取走了。",
        "然后，灰被撒回了原位。")
    return


## P2 B-3/B-4 · 可选三态演出（复用手帐底稿）
## ---------------------------------------------------------------------------
## 不自动插入L4主线，避免额外手法演示堆叠；由回顾/测试挂点主动调用。
## ===========================================================================
# ⛔ 死代码（2026-10-08 勘察）：本 label 全库 0 调用，不可达（规格注明「不自动插入 L4 主线」）。
#    ⛔ 勿在主线 call／jump；区内无活资源，可整块归档。
label theater_l4_b3_tri:
    $ unlock_diagram("b3_wig_head_swap")
    call theater_tri_demo("b3_wig_head_swap",
        "我说", "——假发换头·状态变化——",
        "t₀ · 分离", "t₁ · 换置", "t₂ · 复位",
        "头与身体先分开。",
        "位置在暗处发生交换。",
        "外观恢复原状。")
    return

# ⛔ 死代码（2026-10-08 勘察）：本 label 全库 0 调用，不可达；留着是为将来可能复活的可选三态。
#    ⛔ 勿在主线 call／jump；归档时可与 theater_l4_b3_tri 一起整块切走（区内无活资源）。
#    ✅ 2026-10-22 复核（批 CG）：本 label 与 theater_l4_b3_tri 同法复核仍 0 调用；
#       二者是「上文 6 处死代码」之外另登记的 2 处（合计 8 处不可达），「保留为将来复活可选」不变。
label theater_l4_b4_tri:
    $ unlock_diagram("b4_ash_restore")
    call theater_tri_demo("b4_ash_restore",
        "我说", "——覆灰·状态变化——",
        "t₀ · 均匀", "t₁ · 扰动", "t₂ · 复原",
        "灰面看起来很均匀。",
        "表面留下了拨动痕迹。",
        "灰重新覆盖了表面。")
    return


## ===========================================================================
## P1-3 D4 · 卷轴 lecture（考据型）—— 通用组件
## ---------------------------------------------------------------------------
## 规格：docs/02_系统设计/P1-3_表演化解说道具_设计规格_20260929.md §2.4
## 用途：长段文本讲解（考据／引用／引证），字数 ≤500，总时长 30-60 秒
## 视觉：黑场 + 卷轴式文本（居中，字号 ≥32px）
## 演出：卷轴徐徐展开（1.5s）→ 四段文本依次淡入（每段间隔 5-7s）
## 音效：静默 + 卷轴展开音（复用 page_turn）
## ⛔ 无陈词者画外音，仅字幕式呈现
## ⛔ 不得在考据文本中泄露答案
## ⛔ 不得引导玩家直接跳到真解
## ⚠️ 踩坑提醒：
##   · `alpha` 是 ATL 属性，不能作 Screen Language 的 `text` 块属性 →
##     用 `at fade_in_delay(T)` 挂 transform
##   · `xpos` + `text_align 0.5` 不冲突（text_align 只控制文本在自身盒子内的对齐）
## ===========================================================================

## 卷轴背景（暗色纸面 + 上下金色装饰线）
screen theater_scroll_bg():
    zorder 55
    add Solid(Color("#0a0806")):
        xsize 1600
        ysize 900
        xalign 0.5
        yalign 0.5
    add Solid(Color("#b8924a")):
        xsize 600
        ysize 2
        xalign 0.5
        ypos 200
    add Solid(Color("#b8924a")):
        xsize 600
        ysize 2
        xalign 0.5
        ypos 958

## 段落逐段淡入的 ATL transform（参数化延迟）
##   fade_in_delay(t) = 保持 alpha=0 到 t 秒，再线性淡入 1.0 秒到 alpha=1
transform fade_in_delay(t):
    alpha 0.0
    linear t alpha 0.0
    linear 1.0 alpha 1.0

## 卷轴四段文本（每段挂在自己的延迟 transform 上）
## 段 1 t≈3s / 段 2 t≈9s / 段 3 t≈16s / 段 4 t≈23s（段 4 用金色作结）
screen theater_scroll_text(p1, p2, p3, p4):
    zorder 60

    text p1:
        xpos 260
        ypos 260
        xsize 1400
        text_align 0.5
        size 34
        color "#e6d9b8"
        at fade_in_delay(3.0)

    text p2:
        xpos 260
        ypos 420
        xsize 1400
        text_align 0.5
        size 34
        color "#e6d9b8"
        at fade_in_delay(9.0)

    text p3:
        xpos 260
        ypos 580
        xsize 1400
        text_align 0.5
        size 34
        color "#e6d9b8"
        at fade_in_delay(16.0)

    text p4:
        xpos 260
        ypos 760
        xsize 1400
        text_align 0.5
        size 34
        color "#b8924a"
        at fade_in_delay(23.0)

## 通用卷轴 lecture 演出流程
##   title / subtitle：剧场条第一、二行
##   p1..p4：四段考据文本（含换行，字号 34px、居中）
label theater_scroll_demo(title, subtitle, p1, p2, p3, p4):
    scene black with Dissolve(1.0)
    show screen theater_banner(title, subtitle)
    $ play_sfx("page_turn")

    # 卷轴徐徐展开
    show screen theater_scroll_bg with Dissolve(1.5)
    pause 1.5

    # 四段文本依次淡入（总时长 ~24s，含 ATL 内部延迟）
    show screen theater_scroll_text(p1, p2, p3, p4) with Dissolve(0.5)
    pause 24

    # 收尾：文本先淡出，卷轴随后
    hide screen theater_scroll_text with Dissolve(1.5)
    hide screen theater_scroll_bg with Dissolve(1.0)
    hide screen theater_banner
    scene black with Dissolve(1.0)
    return


## ===========================================================================
## P1-3 D4 · 圣女传说考据（挂 theater_l2 破绽段之后）
## ---------------------------------------------------------------------------
## 挂点：推理剧场 L2 麦卡托状况构筑（本规格 §2.4 P1／§3.1）
## 手法：塞尔能小传（源自《圣女的毒杯》P295 · 圣女传说考据 lecture）
## 文案：四段——①塞尔能其人其事 ②入圣者名 ③「圣／聖」字形考据 ④抄录之俗结语
## ⚠️ L2 陈词者是麦卡托，但卷轴本身是「引用资料」（无陈词者画外音）
## ⚠️ 不点破塞尔能是伪圣者（那属 d7_church.rpy:734 L3 段落的揭示）
## ===========================================================================
label theater_l2_scroll:
    call theater_scroll_demo(
        "推理剧场",
        "——圣女传说考据——",
        "塞尔能者，木工也。\n妻有不贞，投毒于酒。\n幸而保命，然自此疯癫，\n日日夜夜惟觉死亡而已。\n临终悟死，人以为异。",
        "入墓之翌日，其像立于圣者之名下——\n后世称「塞尔能小传」。",
        "又，抄本中「圣」与「聖」两形并存：\n「圣」为后起字形，多见于近世抄本；\n「聖」为古典字形，多见于教令原抄。\n后世抄录多改「圣」，然原抄中「聖」字未绝。",
        "—— 抄录之俗，非信仰之别；\n二字形异，同一圣者。")
    return


## ===========================================================================
## P1-3 D1 · 实体道具特写（阶段 5 · 2026-09-30）
## ---------------------------------------------------------------------------
## 规格：docs/02_系统设计/P1-3_表演化解说道具_设计规格_20260929.md §2.1
##
## ⚠️ 美术状态（2026-09-30 阶段 5 落地时）：
##   · D1 4 张美术**尚未落库**（images/cg/ 无 diag_d1_*）
##   · 本组件采用**占位版**：黑场 + 金色边饰 + 道具名大字标题卡（64px）
##   · 美术到位时**只需**把 `theater_d1_demo` 内部 `text title4` 段替换成
##     `$ renpy.show("cg/diag_d1_xxx.png", at_list=["d1_prop_zoom"], transition=Dissolve(1.5))`
##     —— 挂点 label 和外部调用零改动
##
## ⚠️ 与 D2/D4 的关键差异：
##   · D2 需要 3 态切换 + overlay + 画外音 → 结构最复杂
##   · D4 需要 4 段文本延迟淡入 → 结构居中
##   · **D1 是纯静帧 + 朱红短句**（黑场 + 道具 + 一句象征点破）→ 结构最简
##
## 文案纪律（设计规格 §5.1）：
##   · 陈词者画外音 ≤20 字，必须点破道具的**象征意义**
##   · ⛔ 不得直接说出"这就是凶手"／不得泄露答案
##
## ATL `d1_prop_zoom`（缓推 + 淡入）：
##   · 0–0.5s：alpha 0→1 淡入
##   · 0–4s：zoom 0.85→1.0 缓推（约 25% 缩放，营造"镜头逼近"感）
## ===========================================================================

## 黑场 + 上下金色装饰线（与 D4 卷轴同规格，保持一致视觉语言）
screen theater_d1_bg():
    zorder 55
    add Solid(Color("#0a0806")):
        xsize 1600
        ysize 900
        xalign 0.5
        yalign 0.5
    add Solid(Color("#b8924a")):
        xsize 800
        ysize 2
        xalign 0.5
        ypos 180
    add Solid(Color("#b8924a")):
        xsize 800
        ysize 2
        xalign 0.5
        ypos 720


## 缓推 + 淡入 ATL（美术图 or 占位文本共用）
transform d1_prop_zoom:
    alpha 0.0
    zoom 0.85
    linear 0.5 alpha 1.0
    linear 4.0 zoom 1.0


## 占位版：道具名大字标题卡（美术未到位时的替代物）
##   视觉：黑场中央金色大字道具名，64px，带 d1_prop_zoom 缓推
screen theater_d1_placeholder(title4):
    zorder 60
    text title4:
        xalign 0.5
        yalign 0.5
        size 64
        color "#b8924a"
        at d1_prop_zoom


## 通用 D1 道具特写演出流程
##   title / subtitle：剧场条第一、二行
##   title4：道具名（当前占位版用；美术到位后本参数被忽略，改为图路径传入）
##   voice：陈词者画外音（≤20 字，必须点破道具象征意义）
##   speaker：陈词者名字（L2 = "他说"／L4 = "我说"）
## ⚠️ 与 D4 时序类似：黑场+背景 2s → 道具显影 4s → 画外音 → 收尾淡出
## ⚠️ 总时长约 12-15s（比 D2 三态、D4 卷轴都短，符合"道具特写"节奏）
label theater_d1_demo(title, subtitle, title4, speaker, voice, image_path=None):
    scene black with Dissolve(1.0)
    show screen theater_banner(title, subtitle)
    $ play_sfx("page_turn")

    # 黑场 + 金色边饰徐徐展开
    show screen theater_d1_bg with Dissolve(1.2)
    pause 1.5

    # 道具显影（当前为占位文本；美术到位后替换成 renpy.show(image_path, ...)）
    if image_path:
        $ renpy.show(image_path, at_list=[d1_prop_zoom])
        $ renpy.with_statement(Dissolve(0.4))
    else:
        show screen theater_d1_placeholder(title4) with Dissolve(0.4)
    pause 4.5

    # 陈词者画外音（一句话点破道具象征）
    "<speaker>：<voice>"

    pause 1.0

    # 收尾：道具先淡出，背景随后
    if image_path:
        $ renpy.hide(image_path)
        $ renpy.with_statement(Dissolve(1.2))
    else:
        hide screen theater_d1_placeholder with Dissolve(1.2)
    hide screen theater_d1_bg with Dissolve(1.0)
    hide screen theater_banner
    scene black with Dissolve(1.0)
    return


## ===========================================================================
## P1-3 D1 · L2 锦书翻页（挂 theater_l2 破绽段之前）
## ---------------------------------------------------------------------------
## 挂点：推理剧场 L2 麦卡托状况构筑（本规格 §2.1 P2／§3.1）
## ⚠️ 设计规格原文：D1 锦书＝L2 状况构筑的"关键道具"——麦卡托靠"读锦书"完成结论
## 手法：锦书翻页——纸页翻开，字迹逐行浮现（"证据"呈现的仪式感）
## 文案：陈词者麦卡托（L2 = "他说"），≤20 字点破道具象征
##   · 象征意义：锦书＝"证据的载体"／"结论的凭据"
##   · 呼应 L2 破绽：麦卡托说"真相在锦书里"——但锦书翻到最后，是空白的
##   · ⛔ 不点破"锦书内容其实是伪造的"（那属后续揭示）
##   · ⛔ 不点破真凶（不提木更津身份反转）
## ===========================================================================
label theater_l2_d1_jin:
    call theater_d1_demo(
        "推理剧场",
        "——锦书翻页——",
        "锦书 · 翻页",
        "他说",
        "字，是要一页一页翻的。",
         "prop_d1_brocade_book")
    return


## ===========================================================================
## P1-3 D1 · L4 备用钥匙取灰（挂 theater_l4 D2 三态之前）
## ---------------------------------------------------------------------------
## 挂点：推理剧场 L4 揭示核心（本规格 §2.1 P1／§3.1）
## 手法：备用钥匙从覆灰之下被取出——灰被拨开的瞬间，钥匙在灰下显形
## 与 D2 theater_l4_tri 的分工：
##   · D1 特写＝"道具的仪式感"（单帧，聚焦"钥匙本身"）
##   · D2 三态＝"手法的时序性"（三态，聚焦"覆灰→取钥→复原"过程）
##   · D1 先演示道具 → D2 再演示手法 → 破绽
## 文案：陈词者香月＝"我说"（与 theater_l4 一致）
##   · 象征意义：备用钥匙＝"密室不存在的物证"／"手法的核心机关"
##   · ⛔ 不点破真凶身份（不提绢代＝日纱）
##   · ⛔ 不点破"谁用的钥匙"（那属 L5 终极揭示）
## ===========================================================================
label theater_l4_d1_key:
    call theater_d1_demo(
        "推理剧场",
        "——备用钥匙·覆灰取用——",
        "备用钥匙 · 从灰下取出",
        "我说",
        "灰被拨开，钥匙在灰下。",
         "prop_d1_spare_key")
    return


## ===========================================================================
## P1-3 D1-2 · 戒指翻转展示 —— ⛔ 暂缓，不进 P1-3 推理剧场
## ---------------------------------------------------------------------------
## 设计规格 §2.1 原挂点：L4 香月指认
## ⛔ 2026-09-30 裁定：**不进推理剧场**（P1-3 阶段 5 判定）
##
## 依据（真相圣经 L8368 + D-20 裁定）：
##   · 戒指是凶手（绢代）放的 P3 陷阱误导物，诱导玩家读到"日纱＝椎月"
##   · 真相圣经"P3 陷阱机制"明写：**"陷阱的成功依赖于玩家停在那里——
##     所以实现时不得提前提示『戒指可疑』"**
##   · 若 L4 演示"戒指翻转展示磨损" = 提前揭示 P3 陷阱结构 = 破坏陷阱机制
##
## 未来接入路径：
##   · 待 P3 陷阱揭示环节（L5 或 epilogue 的"陷阱复盘"）独立演示
##   · 演示意义 = "戒指侧面磨损 → 佩戴者身份的暗示"（此时不再需隐瞒陷阱）
##   · 挂点：`epilogue.rpy` P3 陷阱复盘段 或 L5 破绽后的"陷阱回顾"
## ===========================================================================

## ===========================================================================
## P1-3 D3 · 剪影演示（阶段 6 · 2026-09-30）
## ---------------------------------------------------------------------------
## 规格：docs/02_系统设计/P1-3_表演化解说道具_设计规格_20260929.md §2.3
##
## ⚠️ 美术状态（2026-09-30 阶段 6 落地时）：
##   · D3 4 张剪影美术（走廊黑影／举头黑影／地下黑影）**尚未落库**
##   · 本组件采用**程序化占位版**：黑场 + 黑色人形剪影（头+身）
##     · 头 = Solid 椭圆替代圆（Ren'Py 无 Circle，Solid 矩形近似）
##     · 身 = Solid 矩形
##     · ATL 从左向右横移 6s（进入→移动→离开）
##   · 美术到位时**只需**把 `theater_d3_silhouette` 替换成 `$ renpy.show("cg/diag_d3_xxx.png", at_list=["d3_shadow_walk"], transition=...)`
##
## ⚠️ 与 D1/D2/D4 的关键差异：
##   · D1＝黑场 + 道具特写（≤20s，1 句画外音）
##   · D2＝三态横排 + 遮罩（25-30s，3 句画外音）
##   · **D3＝黑场 + 人影剪影横移（7-10s，2 句画外音）**——最短最简
##   · D4＝黑场 + 卷轴 4 段考据（30-60s，无画外音）
##
## 文案纪律（设计规格 §2.3）：
##   · 陈词者画外音 **2 句 ≤30 字**
##   · **只描述动作**，不描述身份
##   · ⛔ 剪影不得露脸／露特征（占位版是纯黑矩形，天然合规）
##   · ⛔ 剪影全库**不超过 2 次**演出出现（D3-1 + D3-3 共 2 次，达上限）
##
## ATL `d3_shadow_walk`（进入→横移→离开）：
##   · 0–1s：alpha 0→1 淡入
##   · 0–6s：xpos -200→1800 横穿画面（"走进→走过→走出"）
##   · 6–7s：alpha 1→0 淡出
## ===========================================================================

## 黑场 + 上下金色装饰线（与 D1/D4 同规格，保持视觉语言一致）
screen theater_d3_bg():
    zorder 55
    add Solid(Color("#0a0806")):
        xsize 1600
        ysize 900
        xalign 0.5
        yalign 0.5
    add Solid(Color("#b8924a")):
        xsize 800
        ysize 2
        xalign 0.5
        ypos 180
    add Solid(Color("#b8924a")):
        xsize 800
        ysize 2
        xalign 0.5
        ypos 720


## 黑影横穿 ATL：淡入 → 从左向右横移 → 淡出
##   x 从 -200（画面外左）到 1800（画面外右），全程 6s
##   alpha 首 1s 淡入、末 1s 淡出（中间稳定在 1.0）
transform d3_shadow_walk:
    xpos -200
    alpha 0.0
    linear 1.0 alpha 1.0
    linear 6.0 xpos 1800
    linear 1.0 alpha 0.0


## 程序化黑影剪影（占位版）：头（圆点）+ 身（矩形）
##   总高约 420px（头 60 + 身 360），占画面 ~45%（符合 §2.3 30-50% 规格）
##   位置基线：y=225 起（头 225-285），y=300 起（身 300-660）
screen theater_d3_silhouette():
    zorder 60
    # 头：60×60 黑矩形（近似圆）
    add Solid(Color("#050303")):
        xsize 60
        ysize 60
        xpos 60
        ypos 225
        at d3_shadow_walk
    # 身：80×360 黑矩形（人形躯干+腿）
    add Solid(Color("#050303")):
        xsize 80
        ysize 360
        xpos 50
        ypos 300
        at d3_shadow_walk


## 通用 D3 剪影演出流程
##   title / subtitle：剧场条第一、二行
##   speaker：陈词者名字（L2 = "他说"／L5 = "我说"）
##   voice1 / voice2：两句画外音（合计 ≤30 字，只描述动作）
## ⚠️ 时序：黑场+背景 2.5s → 剪影横穿 7s → 画外音 2 句 ~4s → 收尾淡出 2s
## ⚠️ 总时长 ~14s（略长于 5-8s 规格，因含淡入淡出＋画外音）
label theater_d3_demo(title, subtitle, speaker, voice1, voice2, shadow_path=None):
    scene black with Dissolve(1.0)
    show screen theater_banner(title, subtitle)
    $ play_sfx("page_turn")

    # 黑场 + 金色边饰展开
    show screen theater_d3_bg with Dissolve(1.2)
    pause 1.0

    # 剪影横穿（ATL 内部 6s 走完）
    if shadow_path:
        $ renpy.show(shadow_path, at_list=[d3_shadow_walk])
    else:
        show screen theater_d3_silhouette with Dissolve(0.5)
    pause 7.0

    # 两句画外音（合计 ≤30 字，只描述动作）
    "<speaker>：<voice1>"
    "<speaker>：<voice2>"

    pause 1.0

    # 收尾
    if shadow_path:
        $ renpy.hide(shadow_path)
    else:
        hide screen theater_d3_silhouette with Dissolve(0.8)
    hide screen theater_d3_bg with Dissolve(1.0)
    hide screen theater_banner
    scene black with Dissolve(1.0)
    return


## ===========================================================================
## P1-3 D3-1 · 黑影从走廊走过（挂 theater_l2 破绽段之后 · D4 卷轴之前）
## ---------------------------------------------------------------------------
## 挂点：推理剧场 L2 麦卡托状况构筑（本规格 §2.3 P1／§3.1）
## 手法：黑影深夜穿过走廊——麦卡托"状况构筑"的视觉化呈现
## 与 L2 其他挂点分工：
##   · D1 锦书翻页（结论前置）—— 证据载体
##   · 破绽（"窗前的人影是他自己"）—— 视觉反讽
##   · **D3 走廊黑影（破绽之后、卷轴之前）** —— "黑影走过"作视觉延伸
##   · D4 圣女传说考据（延伸）—— 学术延展
## 陈词者：麦卡托＝"他说"
##   · ⛔ 不说"那是木更津"（不点破真凶）
##   · ⛔ 不说"那是真凶"（不泄露答案）
##   · ✅ 只描述动作：黑影走过走廊，没有脸，没有身份
## ===========================================================================
label theater_l2_d3_corridor:
    call theater_d3_demo(
        "推理剧场",
        "——黑影·走廊——",
        "他说",
        "有人走过走廊。",
        "看不见脸，只听得见脚步。",
         "d3_corridor_shadow")
    return


## ===========================================================================
## P1-3 D3-3 · 黑影从地下通道走出（挂 theater_l5 破绽段之前）
## ---------------------------------------------------------------------------
## 挂点：推理剧场 L5 读者的归因（本规格 §2.3 P1／§3.1）
## 手法：黑影从地下通道走出——「缺席」主题下的"在场之影"
## 与 L5 破绽的呼应：
##   · D3-3「黑影出现」→ 破绽「她，画面里从来没出现过」
##   · 视觉反讽：黑影（无脸、无身份）在场，而「她」始终缺席
## 陈词者：香月＝"我说"（与 theater_l5 一致）
##   · ⛔ 不说"那是绢代／日纱"（不点破真凶）
##   · ⛔ 不说"那是真凶"（不泄露答案）
##   · ✅ 只描述动作：黑影从地下走出，从黑暗中浮现
## ===========================================================================
label theater_l5_d3_underground:
    call theater_d3_demo(
        "推理剧场",
        "——黑影·地下——",
        "我说",
        "有影，从地下走出来。",
        "她从未出现，只有影。",
         "d3_underground_shadow")
    return


## ===========================================================================
## P1-3 D3-2 · 黑影举着"头" —— ⛔ 暂缓，不进 P1-3 推理剧场
## ---------------------------------------------------------------------------
## 设计规格 §2.1 / §2.3 原挂点：L4 U-2 揭示
## ⛔ 2026-09-30 裁定：**不进推理剧场**（P1-3 阶段 6 判定）
##
## 依据（真相圣经 U-2 章节）：
##   · 黑影举头 = **假发换头手法的可视化**（U-2 有马案 · L4 香月指认核心手法）
##   · L4 已挂 D1 备用钥匙 + D2 断头台三态，节奏已紧
##   · D3-2 若在 L4 演示 = 第三个"手法演示"层 = 节奏堆叠过度
##
## 未来接入路径：
##   · 待 D1 美术到位 + L4 节奏验证（真机试玩）后再启用
##   · 挂点：`theater_l4` 破绽段前，紧邻 D2 断头台三态之后
##   · 或延后到 epilogue 陷阱复盘段（此时手法已完全揭示，可自由回顾）
## ===========================================================================

