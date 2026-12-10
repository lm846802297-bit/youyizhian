# ============================================================================
# systems/stage.rpy —— 演出层最小封装（AVG / CG 切换 + 占位兜底 + 终局入口）
# ----------------------------------------------------------------------------
# 归属：engineering-lead。依据：ADR-002《画面形态与渲染分层》＋
#       design/演出与分镜规范.md（§6 暗线去饱和 / §9.2 给 engineering 的接口）。
#
# ★ 本轮为"最小可跑集"：只为让 ch01 的 `scene cg_x / scene bg_x` 有图可显。
#   真实资产经 images.rpy 声明；缺失者自动占位（见 images.rpy）。
# ★ 剧本若只需"换背景/换 CG"，可直接用 Ren'Py 原生 scene/show；
#   需要"站位/立绘/CG 适配"时再用 stage.avg() / stage.cg()。
# ★ 暗线去饱和（push/pop_saturation）为 §6.2 写死规格的实现；
#   与明线物理隔离，勿在明线段调用。
# init offset = -1
# ============================================================================
init offset = -1


## ---- 终局文案（控制清单 C-13）----
## ★ 已迁移至 script/endings.rpy（C-13 目标归属）。此处不得再定义 ENDING_BASE / ENDING_LINE，
##   否则与 endings.rpy 重名（define 二次定义 → 报错）。
##   剧本引用方式：$(store.ENDING_LINE.get(layer, store.ENDING_BASE))


## ---- 立绘站位（art-bible §3.3：一律 yalign 1.0，勿用居中）----
transform sprite_left:
    xalign 0.12
    yalign 1.0

transform sprite_center:
    xalign 0.5
    yalign 1.0

transform sprite_right:
    xalign 0.88
    yalign 1.0

# 2026-10-25（d3 执手段实证）：方案 B 画框段用的「右内侧」站位——仍在画面右侧，
# 但右缘不顶到哥特侧边框内沿（`sprite_right` 0.88 会把立绘右缘压上边框 = 矩形贴线错觉）。
transform sprite_right_inner:
    xalign 0.72
    yalign 1.0

# 2026-11-16（3D Stage 立绘景深 · 借鉴清单 §二十六·G · 主人裁定 both）：
#   立绘给 zpos 分层 + 走 GPU 深度排序，配合 vfx_depth_stage()/vfx_camera_drift()
#   做「立绘站在三维场景里、相机轻微横移」的纵深演出。
# 🔴 纯增量：既有 sprite_left/center/right 一字未动（全部在用，动了会波及数百处接线）；
#   想用景深版就显式写 at sprite_left_deep（可回退＝改回 sprite_left 即还原）。
# 🔴 yalign 一律 1.0（art-bible §3.3，同既有档）；zpos 负值＝在 perspective 下取反，等效更靠近观众（略大）。
#   官方 3dstage.html 属性表：「negated when perspective is on」。
#   sprite_*_deep 的 zpos -80 提供深度差（立绘略大 1.07×、在背景之前），供 gl_depth GPU 深度排序使用。
# ⛔ 用途边界：只做景深氛围，⛔ 不得靠 zpos 让立绘「挡住线索」——违 C1／零分母。
transform sprite_left_deep:
    xalign 0.12
    yalign 1.0
    zpos -80

transform sprite_center_deep:
    xalign 0.5
    yalign 1.0
    zpos -80

transform sprite_right_deep:
    xalign 0.88
    yalign 1.0
    zpos -80

# 2026-10-25（主人 m01081）：「原来的装饰框位置刚好放立绘」——
# 方案 B 画框的右侧边条 555px 宽（x 1365~1920），立绘宽 491 ⇒ 居中落点 x=1397，
# 换算 xalign＝1397/(1920-491)＝0.978。立绘整体落在装饰边条上，不压中央槽。
transform sprite_frame_right:
    xalign 0.978
    yalign 1.0

# 2026-10-27（主人 m02507 批准精修 · d5 麦卡托雪夜退场）：
#   `sprite_frame_right`(0.978) 只对**窄画布**立绘够用：辻村 w=566 ⇒ x=1324；
#   而 makkato_02 画布 **w=577** ⇒ x=0.978×(1920−577)=1313，仍压中央槽 **52px**（实测 bounds）。
#   本档改用绝对 `xpos 1365` 贴槽界，再配 `zoom 0.9615` 收窄到 555。
# 🔴 2026-10-27 订正（证伪了本段初版说法）：初版写「该立绘右侧有 168px 透明边距，22px 裁切
#   全在透明区」——**错的**。引擎 `spr_fit_alpha_bbox` 对**有 bbox 数据**的立绘会先裁到人物
#   包围盒再缩放（images_spr_bbox.rpy:894-911）：`_SPR_BBOX["spr_makkato_02"]=(0,0,777,1400)`
#   ⇒ 显示画布 **＝人物本身 577 宽**，右侧透明边距 **＝0**，超屏 22px 就是**人物右缘被裁 22px**。
#   ⇒ 正解是把画布本身收到 555：`577.2 × 0.9615 = 555.0`，右缘 1365+555.0=1920 **恰好齐屏**，
#   零超屏、零压中央槽、不裁本体。护栏器 `tools/check_flush_margin.py` 守这条（bbox 分支边距 0）。
#   ⚠️ 换别的立绘用本档前，先跑该器确认「超屏量 ≤ 透明边距」（无 bbox 的老立绘才可能有边距）。
transform sprite_frame_right_flush:
    xpos 1365
    zoom 0.9615
    yalign 1.0

# 🔴 2026-11-01（W-M08 卡③ · 判据 35ql/§5.4）：`spr_makkato_12` 专用 flush 档。
#   ⛔ 不复用上面那档：`zoom 0.9615` 是为 `spr_makkato_02` 量身算的
#   （其 bbox=(0,0,777,1400) ⇒ nw=577 ⇒ 577×0.9615=555.0 恰好齐屏）。
#   `spr_makkato_12` 的 bbox=(68,55,996,1358) ⇒ 人物 928×1303 ⇒ nw=round(928×1040/1303)=741，
#   沿用 0.9615 ⇒ 显示宽 712.5、右缘 2077.5 ⇒ 超屏 +157.5px，人物右侧被硬裁。
#   正解：zoom ≤ 555/741 = 0.7490；取 0.745 ⇒ 显示宽 552.0、右缘 1917（留 3px 余量）。
transform sprite_frame_right_flush_mk12:
    xpos 1365
    zoom 0.745
    yalign 1.0

# 2026-10-25（d3 执手段实证 · 主人 m01067 批准）：暖光 CG 段的立绘「暖偏」补正。
# ⚠️ matrixcolor 的 TintMatrix 是**乘法**（#fff0e0 ⇒ R×1.00 / G×0.94 / B×0.88），
#    只挪色相不动明度层级 ⇒ 暗部不会提亮、高光不会溢出；
#    ⛔ 别用 BrightnessMatrix 负值压暗（本项目踩过：`enhance(-0.72)` 会全黑）。
transform sprite_warm:
    matrixcolor TintMatrix("#fff0e0")


# 2026-10-25（d2 双胞胎段 · 主人 m01205 批准）：双人同场对话的「成对站位」。
#   d2 双胞胎段原用 sprite_left/sprite_right（实测 x=153~794 / 1155~1763，间距 361px），
#   读起来像「门厅两端对望」，缺「围着主角」的包围感 ⇒ 各向内收 ~130px，间距约 101px（2026-10-25 二次内收）。
#   ⚠️ 只服务双人同场段，⛔ 别当通用站位用。
transform sprite_pair_left:
    xalign 0.22
    yalign 1.0

transform sprite_pair_right:
    xalign 0.78
    yalign 1.0
    yoffset -18  # 对齐 marie 头顶：bbox 差 24px，但视觉头饰顶点 -24 会反超 7px ⇒ 定稿 -18

# 2026-10-25（d2 双胞胎段）：背景压暗 ~10%——窗子亮度会抢立绘的脸。
#   🔴 必须用 **TintMatrix 乘法**（#e6e6e6 ⇒ R/G/B 各 ×0.902）：保留相对层次、不裁暗部。
#   ⛔ 别用 BrightnessMatrix 负值——它是**加法偏移**（-0.18 ⇒ 各通道减 46/255），
#      而 bg_guestroom_night 本就是夜景底图，减完把整片暗墙压成纯黑：
#      实测 `BrightnessMatrix(-0.18)` 版截图中央区纯黑像素 **48.8%**（原图 0.1%），
#      子代理目视报「台灯旁一块异常黑块、像掉帧」；换 TintMatrix 后回到 0.1%（≈未压暗水平）。
#      ⚠️ 系数别压太低：×0.863 时复核报「右墙画框区只剩亮度 10-30、天花板 y0-100 压到 7-15」
#      ⇒ 定稿用 ×0.902（#e6e6e6）。
#   ⚠️ 只作用于 bg 层（`scene bg_room at bg_dim`），立绘亮度不受影响。
transform bg_dim:
    matrixcolor TintMatrix("#e6e6e6")  # ×0.902：0.863 会把右墙画框/天花板褶皱压平
# 2026-10-25（d3 案发现场对谈段）：装饰边框的**左侧边条**站位。
#   与 `sprite_frame_right`(0.978) 对称：左边条 x∈[0,555]、立绘宽约 491 ⇒ 居中 x=32。
#   ⚠️ 只服务「CG 已画出主体、立绘只做对谈者」的 frame 段，⛔ 别当通用站位用。
transform sprite_frame_left:
    xalign 0.0224
    yalign 1.0

# 2026-10-27（主人 m02112 批准「木更津选 B 档」；m02385「按你建议」定档 0.85）：
#    `sprite_frame_left` 只挪位置不缩放：木更津画布 w=760 > 左边条 555，
#    且本段中央槽经 `slot_w=700` 收窄到 x∈[610,1310] ⇒ 首版实测压槽 176px。
#    ⚠️ 档位演进（⛔ 别凭印象改回去）：zoom=610/760=0.802632 时**恰好不压槽**（右缘 610＝槽界），
#       但画布只剩 610x834.6，视觉评审判「人物偏小、与 CG 人物体量不匹配」；
#       0.85 时画布 646x883.2，**刻意略压槽 36px**，体量匹配明显变好（评审 7.5/10，选此档），
#       代价＝头顶余量 22%→17% 屏高（仍安全未顶边）。0.90 未试。
transform sprite_frame_left_compact:
    zoom 0.85
    xalign 0.0
    yalign 1.0

transform sprite_slot(x):
    xpos x
    yalign 1.0

transform face_overlay:
    # art-bible §3.4：五官 overlay 固定绘制区 x∈[380,820], y∈[200,460]
    xpos 380
    ypos 200


## ---- 演出层封装 + 暗线去饱和 ----
init python:

    _sat_stack = []

    def _apply_saturation():
        """把当前饱和系数应用到 master 层（暗线用）。"""
        v = _sat_stack[-1] if _sat_stack else 1.0
        try:
            renpy.show_layer_at([Transform(matrixcolor=SaturationMatrix(v))],
                                layer="master")
        except Exception:
            # 渲染后端不支持时静默降级（不得中断剧情）
            pass

    def push_saturation(value=0.2):
        """进入暗线：去饱和（演出规范 §6.2，四项写死之一）。"""
        _sat_stack.append(value)
        _apply_saturation()

    def pop_saturation():
        """离开暗线：恢复饱和。"""
        if _sat_stack:
            _sat_stack.pop()
        _apply_saturation()

    # ==================================================================
    # 方案 A「模糊放大填充」—— B 类次级人物 CG（1057×1400 等竖幅）上 16:9
    # 权威：design/art-bible/资产规格与命名规范.md §1.3
    # 🔴 2026-09-14：原 size+crop 写法在 8.5.3 被静默忽略（crop 越界），
    #    正解是 Composite ＋ 底板负 y 偏移。详见 tools/_crop_probe.txt。
    # ★ 关键 CG 走方案 B（cg_frame / 侧边哥特边框）；边框未到位前暂用本函数。
    # ==================================================================
    _CG_FIT_EXTS = (".jpg", ".jpeg", ".png", ".webp")
    # ===== BEGIN CG_STATIC_TABLE（自动生成 · 勿手改）=====
    # ------------------------------------------------------------------
    # 由 tools/_gen_cg_size_table.py 生成 @ 2026-09-19 03:04
    # 数据源 = YYZA/game/images/cg/ 实际文件（PIL 只读文件头取尺寸）
    # 用途   = init 期 _resolve_cg_src / _cg_src_size 直接查表，
    #          避免 349 次 renpy.loadable 磁盘 stat + renpy.image_size
    #          解码。命中 miss 时自动回退现算（新增 CG 忘更新表不致命）。
    # ⛔ 手改无效——重跑 tools/_gen_cg_size_table.py 会整体覆盖本区块。
    # ⚠️  CG 被替换成不同分辨率版本后必须重跑，否则构图几何会算错。
    # ------------------------------------------------------------------
    _CG_STATIC_TABLE = {
        "cg_arima_01": ("images/cg/cg_arima_01.jpg", (933, 1400)),
        "cg_arima_02": ("images/cg/cg_arima_02.jpg", (933, 1400)),
        "cg_arima_03": ("images/cg/cg_arima_03.jpg", (933, 1400)),
        "cg_arima_04": ("images/cg/cg_arima_04.jpg", (933, 1400)),
        "cg_arima_05": ("images/cg/cg_arima_05.jpg", (933, 1400)),
        "cg_arima_06": ("images/cg/cg_arima_06.jpg", (933, 1400)),
        "cg_arima_07": ("images/cg/cg_arima_07.jpg", (933, 1400)),
        "cg_arima_08": ("images/cg/cg_arima_08.jpg", (933, 1400)),
        "cg_arima_09": ("images/cg/cg_arima_09.jpg", (933, 1400)),
        "cg_arima_10": ("images/cg/cg_arima_10.jpg", (933, 1400)),
        "cg_arima_11": ("images/cg/cg_arima_11.jpg", (933, 1400)),
        "cg_arima_12": ("images/cg/cg_arima_12.jpg", (933, 1400)),
        "cg_arima_13": ("images/cg/cg_arima_13.jpg", (933, 1400)),
        "cg_arima_14": ("images/cg/cg_arima_14.jpg", (933, 1400)),
        "cg_arima_15": ("images/cg/cg_arima_15.jpg", (933, 1400)),
        "cg_arima_16": ("images/cg/cg_arima_16.jpg", (933, 1400)),
        "cg_arima_17": ("images/cg/cg_arima_17.jpg", (933, 1400)),
        "cg_arima_18": ("images/cg/cg_arima_18.jpg", (933, 1400)),
        "cg_arima_18_snow_night_return": ("images/cg/cg_arima_18_snow_night_return.jpg", (933, 1400)),
        "cg_arima_19": ("images/cg/cg_arima_19.jpg", (933, 1400)),
        "cg_arima_20": ("images/cg/cg_arima_20.jpg", (933, 1400)),
        "cg_arima_scene": ("images/cg/cg_arima_scene.jpg", (1920, 1080)),
        "cg_arima_twins_17_with_daughters": ("images/cg/cg_arima_twins_17_with_daughters.jpg", (933, 1400)),
        "cg_arrival_wide": ("images/cg/cg_arrival_wide.jpg", (1920, 1080)),
        "cg_church_final": ("images/cg/cg_church_final.jpg", (1920, 1080)),
        "cg_church_truth": ("images/cg/cg_church_truth.jpg", (2048, 1152)),
        "cg_dawn_wide": ("images/cg/cg_dawn_wide.jpg", (1920, 1080)),
        "cg_ev_arima_photos": ("images/cg/cg_ev_arima_photos.jpg", (1920, 1080)),
        "cg_ev_brocade_note": ("images/cg/cg_ev_brocade_note.jpg", (1920, 1080)),
        "cg_ev_cleaver_weapon": ("images/cg/cg_ev_cleaver_weapon.jpg", (1920, 1080)),
        "cg_ev_orange_pips": ("images/cg/cg_ev_orange_pips.jpg", (1920, 1080)),
        "cg_ev_queen_book": ("images/cg/cg_ev_queen_book.jpg", (1920, 1080)),
        "cg_ev_ring_shiitsuki": ("images/cg/cg_ev_ring_shiitsuki.jpg", (1920, 1080)),
        "cg_ev_two_letters": ("images/cg/cg_ev_two_letters.jpg", (1920, 1080)),
        "cg_gate": ("images/cg/cg_gate.jpg", (1920, 1080)),
        "cg_hall": ("images/cg/cg_hall.jpg", (1920, 1080)),
        "cg_hiasa_01": ("images/cg/cg_hiasa_01.jpg", (1057, 1400)),
        "cg_hiasa_02": ("images/cg/cg_hiasa_02.jpg", (1057, 1400)),
        "cg_hiasa_03": ("images/cg/cg_hiasa_03.jpg", (1057, 1400)),
        "cg_hiasa_04": ("images/cg/cg_hiasa_04.jpg", (1057, 1400)),
        "cg_hiasa_05": ("images/cg/cg_hiasa_05.jpg", (1057, 1400)),
        "cg_hiasa_06": ("images/cg/cg_hiasa_06.jpg", (1057, 1400)),
        "cg_hiasa_07": ("images/cg/cg_hiasa_07.jpg", (1057, 1400)),
        "cg_hiasa_08": ("images/cg/cg_hiasa_08.jpg", (1057, 1400)),
        "cg_hiasa_09": ("images/cg/cg_hiasa_09.jpg", (1057, 1400)),
        "cg_hiasa_10": ("images/cg/cg_hiasa_10.jpg", (1057, 1400)),
        "cg_hiasa_11": ("images/cg/cg_hiasa_11.jpg", (1057, 1400)),
        "cg_hiasa_12": ("images/cg/cg_hiasa_12.jpg", (1057, 1400)),
        "cg_hiasa_13": ("images/cg/cg_hiasa_13.jpg", (1057, 1400)),
        "cg_hiasa_14": ("images/cg/cg_hiasa_14.jpg", (1057, 1400)),
        "cg_hiasa_15": ("images/cg/cg_hiasa_15.jpg", (1057, 1400)),
        "cg_hiasa_16": ("images/cg/cg_hiasa_16.jpg", (1057, 1400)),
        "cg_hiasa_17": ("images/cg/cg_hiasa_17.jpg", (1057, 1400)),
        "cg_hiasa_18": ("images/cg/cg_hiasa_18.jpg", (1057, 1400)),
        "cg_hiasa_19": ("images/cg/cg_hiasa_19.jpg", (1057, 1400)),
        "cg_hiasa_20": ("images/cg/cg_hiasa_20.jpg", (1057, 1400)),
        "cg_hisae_02_corridor_moonlight": ("images/cg/cg_hisae_02_corridor_moonlight.jpg", (1057, 1400)),
        "cg_hisae_09_snow_window": ("images/cg/cg_hisae_09_snow_window.jpg", (1057, 1400)),
        "cg_horii_01": ("images/cg/cg_horii_01.jpg", (1057, 1400)),
        "cg_horii_02": ("images/cg/cg_horii_02.jpg", (1057, 1400)),
        "cg_horii_03": ("images/cg/cg_horii_03.jpg", (1057, 1400)),
        "cg_horii_04": ("images/cg/cg_horii_04.jpg", (1057, 1400)),
        "cg_horii_05": ("images/cg/cg_horii_05.jpg", (1057, 1400)),
        "cg_horii_06": ("images/cg/cg_horii_06.jpg", (1057, 1400)),
        "cg_horii_07": ("images/cg/cg_horii_07.jpg", (1057, 1400)),
        "cg_horii_08": ("images/cg/cg_horii_08.jpg", (1057, 1400)),
        "cg_horii_09": ("images/cg/cg_horii_09.jpg", (1057, 1400)),
        "cg_horii_10": ("images/cg/cg_horii_10.jpg", (1057, 1400)),
        "cg_horii_11": ("images/cg/cg_horii_11.jpg", (1057, 1400)),
        "cg_horii_12": ("images/cg/cg_horii_12.jpg", (1057, 1400)),
        "cg_horii_13": ("images/cg/cg_horii_13.jpg", (1057, 1400)),
        "cg_horii_14": ("images/cg/cg_horii_14.jpg", (1057, 1400)),
        "cg_horii_15": ("images/cg/cg_horii_15.jpg", (1057, 1400)),
        "cg_horii_16": ("images/cg/cg_horii_16.jpg", (1057, 1400)),
        "cg_horii_17": ("images/cg/cg_horii_17.jpg", (1057, 1400)),
        "cg_horii_18": ("images/cg/cg_horii_18.jpg", (1057, 1400)),
        "cg_horii_19": ("images/cg/cg_horii_19.jpg", (1057, 1400)),
        "cg_horii_20": ("images/cg/cg_horii_20.jpg", (1057, 1400)),
        "cg_horii_kisarazu_03_confrontation": ("images/cg/cg_horii_kisarazu_03_confrontation.jpg", (1057, 1400)),
        "cg_ito_01": ("images/cg/cg_ito_01.jpg", (1057, 1400)),
        "cg_ito_02": ("images/cg/cg_ito_02.jpg", (1057, 1400)),
        "cg_ito_03": ("images/cg/cg_ito_03.jpg", (1057, 1400)),
        "cg_ito_04": ("images/cg/cg_ito_04.jpg", (1057, 1400)),
        "cg_ito_05": ("images/cg/cg_ito_05.jpg", (1057, 1400)),
        "cg_ito_06": ("images/cg/cg_ito_06.jpg", (1057, 1400)),
        "cg_ito_06_night_corridor": ("images/cg/cg_ito_06_night_corridor.jpg", (1057, 1400)),
        "cg_ito_07": ("images/cg/cg_ito_07.jpg", (1057, 1400)),
        "cg_ito_08": ("images/cg/cg_ito_08.jpg", (1057, 1400)),
        "cg_ito_09": ("images/cg/cg_ito_09.jpg", (1057, 1400)),
        "cg_ito_10": ("images/cg/cg_ito_10.jpg", (1057, 1400)),
        "cg_ito_11": ("images/cg/cg_ito_11.jpg", (1057, 1400)),
        "cg_ito_12": ("images/cg/cg_ito_12.jpg", (1057, 1400)),
        "cg_ito_13": ("images/cg/cg_ito_13.jpg", (1057, 1400)),
        "cg_ito_14": ("images/cg/cg_ito_14.jpg", (1057, 1400)),
        "cg_ito_15": ("images/cg/cg_ito_15.jpg", (1057, 1400)),
        "cg_ito_16": ("images/cg/cg_ito_16.jpg", (1057, 1400)),
        "cg_ito_17": ("images/cg/cg_ito_17.jpg", (1057, 1400)),
        "cg_ito_18": ("images/cg/cg_ito_18.jpg", (1057, 1400)),
        "cg_ito_19": ("images/cg/cg_ito_19.jpg", (1057, 1400)),
        "cg_ito_20": ("images/cg/cg_ito_20.jpg", (1057, 1400)),
        "cg_ito_unebi_14_argument": ("images/cg/cg_ito_unebi_14_argument.jpg", (1057, 1400)),
        "cg_kanae_01": ("images/cg/cg_kanae_01.jpg", (1057, 1400)),
        "cg_kanae_02": ("images/cg/cg_kanae_02.jpg", (1057, 1400)),
        "cg_kanae_03": ("images/cg/cg_kanae_03.jpg", (1057, 1400)),
        "cg_kanae_04": ("images/cg/cg_kanae_04.jpg", (1057, 1400)),
        "cg_kanae_07": ("images/cg/cg_kanae_07.jpg", (1057, 1400)),
        "cg_kanae_08": ("images/cg/cg_kanae_08.jpg", (1057, 1400)),
        "cg_kanae_09": ("images/cg/cg_kanae_09.jpg", (1057, 1400)),
        "cg_kanae_10": ("images/cg/cg_kanae_10.jpg", (1057, 1400)),
        "cg_kanae_11": ("images/cg/cg_kanae_11.jpg", (1057, 1400)),
        "cg_kanae_12": ("images/cg/cg_kanae_12.jpg", (1057, 1400)),
        "cg_kanae_14": ("images/cg/cg_kanae_14.jpg", (1057, 1400)),
        "cg_kanae_15": ("images/cg/cg_kanae_15.jpg", (1057, 1400)),
        "cg_kanae_16": ("images/cg/cg_kanae_16.jpg", (1057, 1400)),
        "cg_kanae_18": ("images/cg/cg_kanae_18.jpg", (1057, 1400)),
        "cg_kanae_19": ("images/cg/cg_kanae_19.jpg", (1057, 1400)),
        "cg_kanae_20": ("images/cg/cg_kanae_20.jpg", (1057, 1400)),
        "cg_kane_16_darkroom_kneel": ("images/cg/cg_kane_16_darkroom_kneel.jpg", (1057, 1400)),
        "cg_kawaramachi_01": ("images/cg/cg_kawaramachi_01.jpg", (1057, 1400)),
        "cg_kawaramachi_02": ("images/cg/cg_kawaramachi_02.jpg", (1057, 1400)),
        "cg_kawaramachi_03": ("images/cg/cg_kawaramachi_03.jpg", (1057, 1400)),
        "cg_kawaramachi_04": ("images/cg/cg_kawaramachi_04.jpg", (1057, 1400)),
        "cg_kawaramachi_05": ("images/cg/cg_kawaramachi_05.jpg", (1057, 1400)),
        "cg_kawaramachi_06": ("images/cg/cg_kawaramachi_06.jpg", (1057, 1400)),
        "cg_kawaramachi_07": ("images/cg/cg_kawaramachi_07.jpg", (1057, 1400)),
        "cg_kawaramachi_08": ("images/cg/cg_kawaramachi_08.jpg", (1057, 1400)),
        "cg_kawaramachi_09": ("images/cg/cg_kawaramachi_09.jpg", (1057, 1400)),
        "cg_kawaramachi_10": ("images/cg/cg_kawaramachi_10.jpg", (1057, 1400)),
        "cg_kawaramachi_11": ("images/cg/cg_kawaramachi_11.jpg", (1057, 1400)),
        "cg_kawaramachi_12": ("images/cg/cg_kawaramachi_12.jpg", (1057, 1400)),
        "cg_kawaramachi_13": ("images/cg/cg_kawaramachi_13.jpg", (1057, 1400)),
        "cg_kawaramachi_14": ("images/cg/cg_kawaramachi_14.jpg", (1057, 1400)),
        "cg_kawaramachi_15": ("images/cg/cg_kawaramachi_15.jpg", (1057, 1400)),
        "cg_kawaramachi_16": ("images/cg/cg_kawaramachi_16.jpg", (1057, 1400)),
        "cg_kawaramachi_17": ("images/cg/cg_kawaramachi_17.jpg", (1057, 1400)),
        "cg_kawaramachi_18": ("images/cg/cg_kawaramachi_18.jpg", (1057, 1400)),
        "cg_kawaramachi_19": ("images/cg/cg_kawaramachi_19.jpg", (1057, 1400)),
        "cg_kawaramachi_20": ("images/cg/cg_kawaramachi_20.jpg", (1057, 1400)),
        "cg_kazuki_yugao_13_stair_hand": ("images/cg/cg_kazuki_yugao_13_stair_hand.jpg", (1057, 1400)),
        "cg_kinuyo_stair_portrait": ("images/cg/cg_kinuyo_stair_portrait.jpg", (2048, 1152)),
        "cg_kirie_gallows_scene": ("images/cg/cg_kirie_gallows_scene.jpg", (1920, 1080)),
        "cg_kirihe_17_gallows_stand": ("images/cg/cg_kirihe_17_gallows_stand.jpg", (1057, 1400)),
        "cg_kirihe_makkato_19_meeting": ("images/cg/cg_kirihe_makkato_19_meeting.jpg", (1057, 1400)),
        "cg_kisarazu_01": ("images/cg/cg_kisarazu_01.jpg", (1047, 1400)),
        "cg_kisarazu_02": ("images/cg/cg_kisarazu_02.jpg", (1047, 1400)),
        "cg_kisarazu_03": ("images/cg/cg_kisarazu_03.jpg", (1057, 1400)),
        "cg_kisarazu_04": ("images/cg/cg_kisarazu_04.jpg", (1057, 1400)),
        "cg_kisarazu_05": ("images/cg/cg_kisarazu_05.jpg", (1057, 1400)),
        "cg_kisarazu_06": ("images/cg/cg_kisarazu_06.jpg", (1057, 1400)),
        "cg_kisarazu_07": ("images/cg/cg_kisarazu_07.jpg", (1057, 1400)),
        "cg_kisarazu_08": ("images/cg/cg_kisarazu_08.jpg", (1057, 1400)),
        "cg_kisarazu_09": ("images/cg/cg_kisarazu_09.jpg", (1057, 1400)),
        "cg_kisarazu_10": ("images/cg/cg_kisarazu_10.jpg", (1057, 1400)),
        "cg_kisarazu_11": ("images/cg/cg_kisarazu_11.jpg", (1057, 1400)),
        "cg_kisarazu_12": ("images/cg/cg_kisarazu_12.jpg", (1057, 1400)),
        "cg_kisarazu_13": ("images/cg/cg_kisarazu_13.jpg", (1057, 1400)),
        "cg_kisarazu_14": ("images/cg/cg_kisarazu_14.jpg", (1057, 1400)),
        "cg_kisarazu_15": ("images/cg/cg_kisarazu_15.jpg", (1057, 1400)),
        "cg_kisarazu_16": ("images/cg/cg_kisarazu_16.jpg", (1057, 1400)),
        "cg_kisarazu_17": ("images/cg/cg_kisarazu_17.jpg", (1057, 1400)),
        "cg_kisarazu_18": ("images/cg/cg_kisarazu_18.jpg", (1057, 1400)),
        "cg_kisarazu_19": ("images/cg/cg_kisarazu_19.jpg", (1057, 1400)),
        "cg_kisarazu_20": ("images/cg/cg_kisarazu_20.jpg", (1057, 1400)),
        "cg_kozuki_01": ("images/cg/cg_kozuki_01.jpg", (1057, 1400)),
        "cg_kozuki_02": ("images/cg/cg_kozuki_02.jpg", (1057, 1400)),
        "cg_kozuki_03": ("images/cg/cg_kozuki_03.jpg", (1057, 1400)),
        "cg_kozuki_04": ("images/cg/cg_kozuki_04.jpg", (1057, 1400)),
        "cg_kozuki_05": ("images/cg/cg_kozuki_05.jpg", (1057, 1400)),
        "cg_kozuki_06": ("images/cg/cg_kozuki_06.jpg", (1057, 1400)),
        "cg_kozuki_07": ("images/cg/cg_kozuki_07.jpg", (1057, 1400)),
        "cg_kozuki_08": ("images/cg/cg_kozuki_08.jpg", (1057, 1400)),
        "cg_kozuki_09": ("images/cg/cg_kozuki_09.jpg", (1057, 1400)),
        "cg_kozuki_10": ("images/cg/cg_kozuki_10.jpg", (1057, 1400)),
        "cg_kozuki_11": ("images/cg/cg_kozuki_11.jpg", (1057, 1400)),
        "cg_kozuki_12": ("images/cg/cg_kozuki_12.jpg", (1057, 1400)),
        "cg_kozuki_13": ("images/cg/cg_kozuki_13.jpg", (1057, 1400)),
        "cg_kozuki_14": ("images/cg/cg_kozuki_14.jpg", (1057, 1400)),
        "cg_kozuki_15": ("images/cg/cg_kozuki_15.jpg", (1057, 1400)),
        "cg_kozuki_16": ("images/cg/cg_kozuki_16.jpg", (1057, 1400)),
        "cg_kozuki_17": ("images/cg/cg_kozuki_17.jpg", (1057, 1400)),
        "cg_kozuki_18": ("images/cg/cg_kozuki_18.jpg", (1057, 1400)),
        "cg_kozuki_19": ("images/cg/cg_kozuki_19.jpg", (1057, 1400)),
        "cg_kozuki_20": ("images/cg/cg_kozuki_20.jpg", (1057, 1400)),
        "cg_lake_boat": ("images/cg/cg_lake_boat.jpg", (933, 1400)),
        "cg_lake_boat_scene": ("images/cg/cg_lake_boat_scene_v2.jpg", (1920, 1080)),
        "cg_makkato_01": ("images/cg/cg_makkato_01.jpg", (1057, 1400)),
        "cg_makkato_02": ("images/cg/cg_makkato_02.jpg", (1057, 1400)),
        "cg_makkato_03": ("images/cg/cg_makkato_03.jpg", (933, 1400)),
        "cg_makkato_04": ("images/cg/cg_makkato_04.jpg", (933, 1400)),
        "cg_makkato_05": ("images/cg/cg_makkato_05.jpg", (1057, 1400)),
        "cg_makkato_06": ("images/cg/cg_makkato_06.jpg", (933, 1400)),
        "cg_makkato_07": ("images/cg/cg_makkato_07.jpg", (1057, 1400)),
        "cg_makkato_08": ("images/cg/cg_makkato_08.jpg", (933, 1400)),
        "cg_makkato_09": ("images/cg/cg_makkato_09.jpg", (1057, 1400)),
        "cg_makkato_10": ("images/cg/cg_makkato_10.jpg", (933, 1400)),
        "cg_makkato_11": ("images/cg/cg_makkato_11.jpg", (1057, 1400)),
        "cg_makkato_12": ("images/cg/cg_makkato_12.jpg", (1057, 1400)),
        "cg_makkato_13": ("images/cg/cg_makkato_13.jpg", (1057, 1400)),
        "cg_makkato_14": ("images/cg/cg_makkato_14.jpg", (1057, 1400)),
        "cg_makkato_15": ("images/cg/cg_makkato_15.jpg", (1057, 1400)),
        "cg_makkato_16": ("images/cg/cg_makkato_16.jpg", (1057, 1400)),
        "cg_makkato_17": ("images/cg/cg_makkato_17.jpg", (933, 1400)),
        "cg_makkato_18": ("images/cg/cg_makkato_18.jpg", (1057, 1400)),
        "cg_makkato_19": ("images/cg/cg_makkato_19.jpg", (933, 1400)),
        "cg_makkato_20": ("images/cg/cg_makkato_20.jpg", (933, 1400)),
        "cg_makkato_chapel": ("images/cg/cg_makkato_chapel.jpg", (933, 1400)),
        "cg_makkato_hall": ("images/cg/cg_makkato_hall.jpg", (1920, 1080)),
        "cg_makkato_dead_scene": ("images/cg/cg_makkato_dead_scene.jpg", (1920, 1072)),
        "cg_makkato_guest_room": ("images/cg/cg_makkato_guest_room.jpg", (1920, 1072)),
        "cg_makkato_lecture": ("images/cg/cg_makkato_lecture.jpg", (1057, 1400)),
        # 案发现场CG（2026-09-19 导入）
        "cg_ito_room_scene": ("images/cg/cg_ito_room_scene.jpg", (1920, 1080)),
        "cg_arima_hellgate": ("images/cg/cg_arima_hellgate.jpg", (1920, 1080)),
        "cg_hiasa_death": ("images/cg/cg_hiasa_death.jpg", (1920, 1080)),
        "cg_sugihiko_cross": ("images/cg/cg_sugihiko_cross.jpg", (1920, 1080)),
        "cg_arima_death": ("images/cg/cg_arima_death.jpg", (1920, 1080)),
        "cg_mansue_08_stair_railing": ("images/cg/cg_mansue_08_stair_railing.jpg", (1057, 1400)),
        "cg_mansue_kane_05_stereo_dialogue": ("images/cg/cg_mansue_kane_05_stereo_dialogue.jpg", (1057, 1400)),
        "cg_marie_01": ("images/cg/cg_marie_01.jpg", (1057, 1400)),
        "cg_marie_02": ("images/cg/cg_marie_02.jpg", (1057, 1400)),
        "cg_marie_03": ("images/cg/cg_marie_03.jpg", (1057, 1400)),
        "cg_marie_04": ("images/cg/cg_marie_04.jpg", (1057, 1400)),
        "cg_marie_07": ("images/cg/cg_marie_07.jpg", (1057, 1400)),
        "cg_marie_08": ("images/cg/cg_marie_08.jpg", (1057, 1400)),
        "cg_marie_09": ("images/cg/cg_marie_09.jpg", (1057, 1400)),
        "cg_marie_10": ("images/cg/cg_marie_10.jpg", (1057, 1400)),
        "cg_marie_11": ("images/cg/cg_marie_11.jpg", (1057, 1400)),
        "cg_marie_12": ("images/cg/cg_marie_12.jpg", (1057, 1400)),
        "cg_marie_14": ("images/cg/cg_marie_14.jpg", (1057, 1400)),
        "cg_marie_15": ("images/cg/cg_marie_15.jpg", (1057, 1400)),
        "cg_marie_16": ("images/cg/cg_marie_16.jpg", (1057, 1400)),
        "cg_marie_18": ("images/cg/cg_marie_18.jpg", (1057, 1400)),
        "cg_marie_19": ("images/cg/cg_marie_19.jpg", (1057, 1400)),
        "cg_marie_20": ("images/cg/cg_marie_20.jpg", (1057, 1400)),
        "cg_mephisto_map_4f": ("images/cg/cg_mephisto_map_4f.png", (566, 1301)),
        "cg_mitsue_01": ("images/cg/cg_mitsue_01.jpg", (1057, 1400)),
        "cg_mitsue_02": ("images/cg/cg_mitsue_02.jpg", (1057, 1400)),
        "cg_mitsue_03": ("images/cg/cg_mitsue_03.jpg", (1776, 2352)),
        "cg_mitsue_04": ("images/cg/cg_mitsue_04.jpg", (1057, 1400)),
        "cg_mitsue_05": ("images/cg/cg_mitsue_05.jpg", (1776, 2352)),
        "cg_mitsue_06": ("images/cg/cg_mitsue_06.jpg", (1057, 1400)),
        "cg_mitsue_07": ("images/cg/cg_mitsue_07.jpg", (1057, 1400)),
        "cg_mitsue_08": ("images/cg/cg_mitsue_08.jpg", (1057, 1400)),
        "cg_mitsue_09": ("images/cg/cg_mitsue_09.jpg", (1057, 1400)),
        "cg_mitsue_10": ("images/cg/cg_mitsue_10.jpg", (1057, 1400)),
        "cg_mitsue_11": ("images/cg/cg_mitsue_11.jpg", (1776, 2352)),
        "cg_mitsue_12": ("images/cg/cg_mitsue_12.jpg", (1057, 1400)),
        "cg_mitsue_13": ("images/cg/cg_mitsue_13.jpg", (1057, 1400)),
        "cg_mitsue_14": ("images/cg/cg_mitsue_14.jpg", (1057, 1400)),
        "cg_mitsue_15": ("images/cg/cg_mitsue_15.jpg", (1057, 1400)),
        "cg_mitsue_16": ("images/cg/cg_mitsue_16.jpg", (1057, 1400)),
        "cg_mitsue_17": ("images/cg/cg_mitsue_17.jpg", (1057, 1400)),
        "cg_mitsue_18": ("images/cg/cg_mitsue_18.jpg", (1776, 2352)),
        "cg_mitsue_19": ("images/cg/cg_mitsue_19.jpg", (1057, 1400)),
        "cg_mitsue_20": ("images/cg/cg_mitsue_20.jpg", (1057, 1400)),
        "cg_ossuary_open": ("images/cg/cg_ossuary_open.jpg", (1920, 1080)),
        "cg_ossuary_body": ("images/cg/cg_tashima_20_coffin_rest.jpg", (1057, 1400)),   # A3 开棺揭示帧（2026-09-20 接入；🔁 2026-09-21 主人裁定换稿→cg_tashima_20_coffin_rest.jpg v7 黑血版，规格 1057×1400 不变；旧断头稿归档 design/art_backup/）
        "cg_ossuary_bloodstain": ("images/cg/cg_ossuary_bloodstain.jpg", (1920, 1080)),  # L4 二周目深层矛盾捕捉·骨室血迹对比特写（2026-09-22 接入）
        "cg_replay_d1_gate": ("images/cg/cg_replay_d1_gate.jpg", (1920, 1080)),      # L5 重演·第1天 地狱之门被合上（2026-09-22 接入）
        "cg_replay_d3_storage": ("images/cg/cg_replay_d3_storage.jpg", (1920, 1080)), # L5 重演·第3天 储藏室的门（空景无人）
        "cg_replay_d4_corridor": ("images/cg/cg_replay_d4_corridor.jpg", (1920, 1080)),# L5 重演·第4夜 走廊那侧回来
        "cg_replay_d5_lake": ("images/cg/cg_replay_d5_lake.jpg", (1920, 1080)),       # L5 重演·第5天 湖心小船双生人影
        "cg_replay_d6_room": ("images/cg/cg_replay_d6_room.jpg", (1920, 1080)),       # L5 重演·第6天 她的房间（少女剪影）
        "cg_replay_d7_hall": ("images/cg/cg_replay_d7_hall.jpg", (1920, 1080)),       # L5 重演·第7天 最后一件道具退场
        # M11 木更津离开苍鸦城（2026-09-22 接入）
        "cg_kisarazu_leave_01": ("images/cg/cg_kisarazu_leave_01.jpg", (1920, 1080)),  # 雪径黄昏·人影渐远
        "cg_kisarazu_leave_02": ("images/cg/cg_kisarazu_leave_02.jpg", (1920, 1080)),  # 苍鸦城远景·雪径
        # P2 点缀 CG（2026-09-22 接入）
        "cg_p2_atmo_01_moonlight_blade": ("images/cg/cg_p2_atmo_01_moonlight_blade.jpg", (1920, 1080)),
        "cg_p2_atmo_02_hearth_fire": ("images/cg/cg_p2_atmo_02_hearth_fire.jpg", (1920, 1080)),
        "cg_p2_atmo_03_snow_window": ("images/cg/cg_p2_atmo_03_snow_window.jpg", (1920, 1080)),
        "cg_p2_atmo_04_room_candle": ("images/cg/cg_p2_atmo_04_room_candle.jpg", (1920, 1080)),
        "cg_p2_atmo_05_chapel_candle": ("images/cg/cg_p2_atmo_05_chapel_candle.jpg", (1920, 1080)),
        "cg_p2_atmo_06_snow_night_window": ("images/cg/cg_p2_atmo_06_snow_night_window.jpg", (1920, 1080)),
        "cg_p2_atmo_07_hellgate_facade": ("images/cg/cg_p2_atmo_07_hellgate_facade.jpg", (1920, 1080)),
        "cg_p2_atmo_08_lake_mirror": ("images/cg/cg_p2_atmo_08_lake_mirror.jpg", (1920, 1080)),
        "cg_p2_memory_01_cafe_protagonist": ("images/cg/cg_p2_memory_01_cafe_protagonist.jpg", (1920, 1080)),
        "cg_p2_memory_02_cafe_kozuki": ("images/cg/cg_p2_memory_02_cafe_kozuki.jpg", (1920, 1080)),
        "cg_p2_memory_03_corridor_protagonist": ("images/cg/cg_p2_memory_03_corridor_protagonist.jpg", (1920, 1080)),
        "cg_p2_memory_04_corridor_kozuki": ("images/cg/cg_p2_memory_04_corridor_kozuki.jpg", (1920, 1080)),
        "cg_p2_memory_05_scene_protagonist": ("images/cg/cg_p2_memory_05_scene_protagonist.jpg", (1920, 1080)),
        "cg_p2_memory_06_scene_kozuki": ("images/cg/cg_p2_memory_06_scene_kozuki.jpg", (1920, 1080)),
        "cg_p2_memory_07_dark_branch": ("images/cg/cg_p2_memory_07_dark_branch.jpg", (1920, 1080)),
        "cg_p2_memory_08_frozen_frame": ("images/cg/cg_p2_memory_08_frozen_frame.jpg", (1920, 1080)),
        "cg_p2_memory_09_ossuary_final": ("images/cg/cg_p2_memory_09_ossuary_final.jpg", (1920, 1080)),
        "cg_p2_memory_10_morning_sunlight": ("images/cg/cg_p2_memory_10_morning_sunlight.jpg", (1920, 1080)),
        "cg_p2_memory_11_night_manor": ("images/cg/cg_p2_memory_11_night_manor.jpg", (1920, 1080)),
        "cg_shiizuki_01": ("images/cg/cg_shiizuki_01.jpg", (1047, 1400)),
        "cg_shiizuki_02": ("images/cg/cg_shiizuki_02.jpg", (1057, 1400)),
        "cg_shiizuki_03": ("images/cg/cg_shiizuki_03.jpg", (1057, 1400)),
        "cg_shiizuki_04": ("images/cg/cg_shiizuki_04.jpg", (1057, 1400)),
        "cg_shiizuki_05": ("images/cg/cg_shiizuki_05.jpg", (1057, 1400)),
        "cg_shiizuki_06": ("images/cg/cg_shiizuki_06.jpg", (1057, 1400)),
        "cg_shiizuki_07": ("images/cg/cg_shiizuki_07.jpg", (1057, 1400)),
        "cg_shiizuki_08": ("images/cg/cg_shiizuki_08.jpg", (1057, 1400)),
        "cg_shiizuki_09": ("images/cg/cg_shiizuki_09.jpg", (1057, 1400)),
        "cg_shiizuki_10": ("images/cg/cg_shiizuki_10.jpg", (1057, 1400)),
        "cg_shiizuki_11": ("images/cg/cg_shiizuki_11.jpg", (1057, 1400)),
        "cg_shiizuki_12": ("images/cg/cg_shiizuki_12.jpg", (1057, 1400)),
        "cg_shiizuki_13": ("images/cg/cg_shiizuki_13.jpg", (1057, 1400)),
        "cg_shiizuki_14": ("images/cg/cg_shiizuki_14.jpg", (1057, 1400)),
        "cg_shiizuki_15": ("images/cg/cg_shiizuki_15.jpg", (1057, 1400)),
        "cg_shiizuki_16": ("images/cg/cg_shiizuki_16.jpg", (1057, 1400)),
        "cg_shiizuki_17": ("images/cg/cg_shiizuki_17.jpg", (1057, 1400)),
        "cg_shiizuki_18": ("images/cg/cg_shiizuki_18.jpg", (1057, 1400)),
        "cg_shiizuki_19": ("images/cg/cg_shiizuki_19.jpg", (1057, 1400)),
        "cg_shiizuki_20": ("images/cg/cg_shiizuki_20.jpg", (1057, 1400)),
        "cg_shizuki_01_cell_kneel": ("images/cg/cg_shizuki_01_cell_kneel.jpg", (1047, 1400)),
        "cg_shizuki_02_cell_chains": ("images/cg/cg_shizuki_02_cell_chains.jpg", (1057, 1400)),
        "cg_shizuki_kinu_15_confrontation": ("images/cg/cg_shizuki_kinu_15_confrontation.jpg", (1057, 1400)),
        "cg_shizuma_01": ("images/cg/cg_shizuma_01.jpg", (1057, 1400)),
        "cg_shizuma_02": ("images/cg/cg_shizuma_02.jpg", (1776, 2352)),
        "cg_shizuma_03": ("images/cg/cg_shizuma_03.jpg", (1776, 2352)),
        "cg_shizuma_04": ("images/cg/cg_shizuma_04.jpg", (1057, 1400)),
        "cg_shizuma_05": ("images/cg/cg_shizuma_05.jpg", (1776, 2352)),
        "cg_shizuma_06": ("images/cg/cg_shizuma_06.jpg", (1057, 1400)),
        "cg_shizuma_07": ("images/cg/cg_shizuma_07.jpg", (1776, 2352)),
        "cg_shizuma_08": ("images/cg/cg_shizuma_08.jpg", (1057, 1400)),
        "cg_shizuma_09": ("images/cg/cg_shizuma_09.jpg", (1057, 1400)),
        "cg_shizuma_10": ("images/cg/cg_shizuma_10.jpg", (1057, 1400)),
        "cg_shizuma_11": ("images/cg/cg_shizuma_11.jpg", (1057, 1400)),
        "cg_shizuma_12": ("images/cg/cg_shizuma_12.jpg", (1057, 1400)),
        "cg_shizuma_13": ("images/cg/cg_shizuma_13.jpg", (1057, 1400)),
        "cg_shizuma_14": ("images/cg/cg_shizuma_14.jpg", (1057, 1400)),
        "cg_shizuma_15": ("images/cg/cg_shizuma_15.jpg", (1057, 1400)),
        "cg_shizuma_16": ("images/cg/cg_shizuma_16.jpg", (1057, 1400)),
        "cg_shizuma_17": ("images/cg/cg_shizuma_17.jpg", (1776, 2352)),
        "cg_shizuma_18": ("images/cg/cg_shizuma_18.jpg", (1057, 1400)),
        "cg_shizuma_19": ("images/cg/cg_shizuma_19.jpg", (1057, 1400)),
        "cg_shizuma_19_stair_glare": ("images/cg/cg_shizuma_19_stair_glare.jpg", (1057, 1400)),
        "cg_shizuma_20": ("images/cg/cg_shizuma_20.jpg", (1057, 1400)),
        "cg_shizuma_bath": ("images/cg/cg_shizuma_bath.jpg", (1920, 1072)),
        "cg_silhouette_boat_afternoon_r15": ("images/cg/cg_silhouette_boat_afternoon_r15.jpg", (1920, 1080)),
        "cg_silhouette_cell_night_r03": ("images/cg/cg_silhouette_cell_night_r03.jpg", (1920, 1080)),
        "cg_silhouette_chapel_dawn_r07": ("images/cg/cg_silhouette_chapel_dawn_r07.jpg", (1920, 1080)),
        "cg_silhouette_coffin_noon_r21": ("images/cg/cg_silhouette_coffin_noon_r21.jpg", (1920, 1080)),
        "cg_silhouette_funeral_dawn_r05": ("images/cg/cg_silhouette_funeral_dawn_r05.jpg", (1920, 1080)),
        "cg_silhouette_corridor_night_r10": ("images/cg/cg_silhouette_corridor_night_r10.jpg", (1920, 1080)),
        "cg_silhouette_cradle_night_r20": ("images/cg/cg_silhouette_cradle_night_r20.jpg", (1920, 1080)),
        "cg_silhouette_gallery_night_r14": ("images/cg/cg_silhouette_gallery_night_r14.jpg", (1920, 1080)),
        "cg_silhouette_harbin_night_r01": ("images/cg/cg_silhouette_harbin_night_r01.jpg", (1920, 1080)),
        "cg_silhouette_inverted_night_r17": ("images/cg/cg_silhouette_inverted_night_r17.jpg", (1920, 1080)),
        "cg_silhouette_koma_r18": ("images/cg/cg_silhouette_koma_r18.jpg", (1920, 1080)),
        "cg_silhouette_pavilion_afternoon_r09": ("images/cg/cg_silhouette_pavilion_afternoon_r09.jpg", (1920, 1080)),
        "cg_silhouette_piano_night_r02": ("images/cg/cg_silhouette_piano_night_r02.jpg", (1920, 1080)),
        "cg_silhouette_pond_night_r04": ("images/cg/cg_silhouette_pond_night_r04.jpg", (1920, 1080)),
        "cg_silhouette_pond_shore_night_r16": ("images/cg/cg_silhouette_pond_shore_night_r16.jpg", (1920, 1080)),
        "cg_silhouette_redhall_night_r13": ("images/cg/cg_silhouette_redhall_night_r13.jpg", (1920, 1080)),
        "cg_silhouette_spiral_night_r06": ("images/cg/cg_silhouette_spiral_night_r06.jpg", (1920, 1080)),
        "cg_silhouette_spire_night_r08": ("images/cg/cg_silhouette_spire_night_r08.jpg", (1920, 1080)),
        "cg_silhouette_kisarazu_spire_night": ("images/cg/cg_silhouette_kisarazu_spire_night.jpg", (1920, 1080)),
        "cg_silhouette_sugihiko_spire_night": ("images/cg/cg_silhouette_sugihiko_spire_night.jpg", (1920, 1080)),
        "cg_silhouette_mitsue_spire_night": ("images/cg/cg_silhouette_mitsue_spire_night.jpg", (1920, 1080)),
        "cg_silhouette_threads_r19": ("images/cg/cg_silhouette_threads_r19.jpg", (1920, 1080)),
        "cg_silhouette_twins_day_r12": ("images/cg/cg_silhouette_twins_day_r12.jpg", (1920, 1080)),
        "cg_sugihiko_01": ("images/cg/cg_sugihiko_01.jpg", (1057, 1400)),
        "cg_sugihiko_02": ("images/cg/cg_sugihiko_02.jpg", (1057, 1400)),
        "cg_sugihiko_03": ("images/cg/cg_sugihiko_03.jpg", (1057, 1400)),
        "cg_sugihiko_04": ("images/cg/cg_sugihiko_04.jpg", (1057, 1400)),
        "cg_sugihiko_05": ("images/cg/cg_sugihiko_05.jpg", (1057, 1400)),
        "cg_sugihiko_06": ("images/cg/cg_sugihiko_06.jpg", (1057, 1400)),
        "cg_sugihiko_07": ("images/cg/cg_sugihiko_07.jpg", (1057, 1400)),
        "cg_sugihiko_08": ("images/cg/cg_sugihiko_08.jpg", (1057, 1400)),
        "cg_sugihiko_09": ("images/cg/cg_sugihiko_09.jpg", (1057, 1400)),
        "cg_sugihiko_10": ("images/cg/cg_sugihiko_10.jpg", (1057, 1400)),
        "cg_sugihiko_11": ("images/cg/cg_sugihiko_11.jpg", (1057, 1400)),
        "cg_sugihiko_12": ("images/cg/cg_sugihiko_12.jpg", (1057, 1400)),
        "cg_sugihiko_13": ("images/cg/cg_sugihiko_13.jpg", (1057, 1400)),
        "cg_sugihiko_14": ("images/cg/cg_sugihiko_14.jpg", (1057, 1400)),
        "cg_sugihiko_15": ("images/cg/cg_sugihiko_15.jpg", (1057, 1400)),
        "cg_sugihiko_16": ("images/cg/cg_sugihiko_16.jpg", (1057, 1400)),
        "cg_sugihiko_17": ("images/cg/cg_sugihiko_17.jpg", (1057, 1400)),
        "cg_sugihiko_18": ("images/cg/cg_sugihiko_18.jpg", (1057, 1400)),
        "cg_sugihiko_19": ("images/cg/cg_sugihiko_19.jpg", (1057, 1400)),
        "cg_sugihiko_20": ("images/cg/cg_sugihiko_20.jpg", (1057, 1400)),
        "cg_tashima_01": ("images/cg/cg_tashima_01.jpg", (1057, 1400)),
        "cg_tashima_02": ("images/cg/cg_tashima_02.jpg", (1057, 1400)),
        "cg_tashima_03": ("images/cg/cg_tashima_03.jpg", (1057, 1400)),
        "cg_tashima_04": ("images/cg/cg_tashima_04.jpg", (1057, 1400)),
        "cg_tashima_05": ("images/cg/cg_tashima_05.jpg", (1057, 1400)),
        "cg_tashima_06": ("images/cg/cg_tashima_06.jpg", (1057, 1400)),
        "cg_tashima_07": ("images/cg/cg_tashima_07.jpg", (1057, 1400)),
        "cg_tashima_08": ("images/cg/cg_tashima_08.jpg", (1057, 1400)),
        "cg_tashima_09": ("images/cg/cg_tashima_09.jpg", (1057, 1400)),
        "cg_tashima_10": ("images/cg/cg_tashima_10.jpg", (1057, 1400)),
        "cg_tashima_11": ("images/cg/cg_tashima_11.jpg", (1057, 1400)),
        "cg_tashima_12": ("images/cg/cg_tashima_12.jpg", (1057, 1400)),
        "cg_tashima_13": ("images/cg/cg_tashima_13.jpg", (1057, 1400)),
        "cg_tashima_14": ("images/cg/cg_tashima_14.jpg", (1057, 1400)),
        "cg_tashima_15": ("images/cg/cg_tashima_15.jpg", (1057, 1400)),
        "cg_tashima_16": ("images/cg/cg_tashima_16.jpg", (1057, 1400)),
        "cg_tashima_17": ("images/cg/cg_tashima_17.jpg", (1057, 1400)),
        "cg_tashima_18": ("images/cg/cg_tashima_18.jpg", (1057, 1400)),
        "cg_tashima_19": ("images/cg/cg_tashima_19.jpg", (1057, 1400)),
        "cg_tashima_20": ("images/cg/cg_tashima_20.jpg", (1057, 1400)),
        "cg_tashima_20_coffin_rest": ("images/cg/cg_tashima_20_coffin_rest.jpg", (1057, 1400)),
        "cg_tashima_kinu_14_first_meeting": ("images/cg/cg_tashima_kinu_14_first_meeting.jpg", (1057, 1400)),
        "cg_tsujimura_01": ("images/cg/cg_tsujimura_01.jpg", (1057, 1400)),
        "cg_tsujimura_02": ("images/cg/cg_tsujimura_02.jpg", (1057, 1400)),
        "cg_tsujimura_03": ("images/cg/cg_tsujimura_03.jpg", (1057, 1400)),
        "cg_tsujimura_04": ("images/cg/cg_tsujimura_04.jpg", (1057, 1400)),
        "cg_tsujimura_05": ("images/cg/cg_tsujimura_05.jpg", (1057, 1400)),
        "cg_tsujimura_06": ("images/cg/cg_tsujimura_06.jpg", (1057, 1400)),
        "cg_tsujimura_07": ("images/cg/cg_tsujimura_07.jpg", (1057, 1400)),
        "cg_tsujimura_08": ("images/cg/cg_tsujimura_08.jpg", (1057, 1400)),
        "cg_tsujimura_09": ("images/cg/cg_tsujimura_09.jpg", (1057, 1400)),
        "cg_tsujimura_10": ("images/cg/cg_tsujimura_10.jpg", (1057, 1400)),
        "cg_tsujimura_11": ("images/cg/cg_tsujimura_11.jpg", (1057, 1400)),
        "cg_tsujimura_12": ("images/cg/cg_tsujimura_12.jpg", (1057, 1400)),
        "cg_tsujimura_13": ("images/cg/cg_tsujimura_13.jpg", (1057, 1400)),
        "cg_tsujimura_14": ("images/cg/cg_tsujimura_14.jpg", (1057, 1400)),
        "cg_tsujimura_15": ("images/cg/cg_tsujimura_15.jpg", (1057, 1400)),
        "cg_tsujimura_16": ("images/cg/cg_tsujimura_16.jpg", (1057, 1400)),
        "cg_tsujimura_17": ("images/cg/cg_tsujimura_17.jpg", (1057, 1400)),
        "cg_tsujimura_18": ("images/cg/cg_tsujimura_18.jpg", (1057, 1400)),
        "cg_tsujimura_19": ("images/cg/cg_tsujimura_19.jpg", (1057, 1400)),
        "cg_tsujimura_20": ("images/cg/cg_tsujimura_20.jpg", (1057, 1400)),
        "cg_twins_05": ("images/cg/cg_twins_05.jpg", (1057, 1400)),
        "cg_twins_06": ("images/cg/cg_twins_06.jpg", (1057, 1400)),
        "cg_twins_13": ("images/cg/cg_twins_13.jpg", (1057, 1400)),
        "cg_twins_17": ("images/cg/cg_twins_17.jpg", (1057, 1400)),
        "cg_unebi_01": ("images/cg/cg_unebi_01.jpg", (1057, 1400)),
        "cg_unebi_02": ("images/cg/cg_unebi_02.jpg", (1057, 1400)),
        "cg_unebi_03": ("images/cg/cg_unebi_03.jpg", (1057, 1400)),
        "cg_unebi_04": ("images/cg/cg_unebi_04.jpg", (1057, 1400)),
        "cg_unebi_05": ("images/cg/cg_unebi_05.jpg", (1057, 1400)),
        "cg_unebi_06": ("images/cg/cg_unebi_06.jpg", (1057, 1400)),
        "cg_unebi_07": ("images/cg/cg_unebi_07.jpg", (1057, 1400)),
        "cg_unebi_08": ("images/cg/cg_unebi_08.jpg", (1057, 1400)),
        "cg_unebi_09": ("images/cg/cg_unebi_09.jpg", (1057, 1400)),
        "cg_unebi_10": ("images/cg/cg_unebi_10.jpg", (1057, 1400)),
        "cg_unebi_11": ("images/cg/cg_unebi_11.jpg", (1057, 1400)),
        "cg_unebi_12": ("images/cg/cg_unebi_12.jpg", (1057, 1400)),
        "cg_unebi_13": ("images/cg/cg_unebi_13.jpg", (1057, 1400)),
        "cg_unebi_14": ("images/cg/cg_unebi_14.jpg", (1057, 1400)),
        "cg_unebi_15": ("images/cg/cg_unebi_15.jpg", (1057, 1400)),
        "cg_unebi_16": ("images/cg/cg_unebi_16.jpg", (1057, 1400)),
        "cg_unebi_17": ("images/cg/cg_unebi_17.jpg", (1057, 1400)),
        "cg_unebi_18": ("images/cg/cg_unebi_18.jpg", (1057, 1400)),
        "cg_unebi_19": ("images/cg/cg_unebi_19.jpg", (1057, 1400)),
        "cg_unebi_20": ("images/cg/cg_unebi_20.jpg", (1057, 1400)),
        "cg_unebi_20_portrait_monologue": ("images/cg/cg_unebi_20_portrait_monologue.jpg", (1057, 1400)),
        "cg_unebi_storage": ("images/cg/cg_unebi_storage_v2.jpg", (1920, 1080)),
        "cg_yamabe_01": ("images/cg/cg_yamabe_01.jpg", (1057, 1400)),
        "cg_yamabe_02": ("images/cg/cg_yamabe_02.jpg", (1057, 1400)),
        "cg_yamabe_03": ("images/cg/cg_yamabe_03.jpg", (1057, 1400)),
        "cg_yamabe_04": ("images/cg/cg_yamabe_04.jpg", (1057, 1400)),
        "cg_yamabe_05": ("images/cg/cg_yamabe_05.jpg", (1057, 1400)),
        "cg_yamabe_06": ("images/cg/cg_yamabe_06.jpg", (1057, 1400)),
        "cg_yamabe_07": ("images/cg/cg_yamabe_07.jpg", (1057, 1400)),
        "cg_yamabe_08": ("images/cg/cg_yamabe_08.jpg", (1057, 1400)),
        "cg_yamabe_09": ("images/cg/cg_yamabe_09.jpg", (1057, 1400)),
        "cg_yamabe_10": ("images/cg/cg_yamabe_10.jpg", (1057, 1400)),
        "cg_yamabe_11": ("images/cg/cg_yamabe_11.jpg", (1057, 1400)),
        "cg_yamabe_12": ("images/cg/cg_yamabe_12.jpg", (1057, 1400)),
        "cg_yamabe_13": ("images/cg/cg_yamabe_13.jpg", (1057, 1400)),
        "cg_yamabe_14": ("images/cg/cg_yamabe_14.jpg", (1057, 1400)),
        "cg_yamabe_15": ("images/cg/cg_yamabe_15.jpg", (1057, 1400)),
        "cg_yamabe_16": ("images/cg/cg_yamabe_16.jpg", (1057, 1400)),
        "cg_yamabe_17": ("images/cg/cg_yamabe_17.jpg", (1057, 1400)),
        "cg_yamabe_18": ("images/cg/cg_yamabe_18.jpg", (1057, 1400)),
        "cg_yamabe_19": ("images/cg/cg_yamabe_19.jpg", (1057, 1400)),
        "cg_yamabe_20": ("images/cg/cg_yamabe_20.jpg", (1057, 1400)),
        "cg_yugao_01": ("images/cg/cg_yugao_01.jpg", (1057, 1400)),
        "cg_yugao_01_portrait": ("images/cg/cg_yugao_01_portrait.jpg", (1057, 1400)),
        "cg_yugao_02": ("images/cg/cg_yugao_02.jpg", (1057, 1400)),
        "cg_yugao_03": ("images/cg/cg_yugao_03.jpg", (1057, 1400)),
        "cg_yugao_04": ("images/cg/cg_yugao_04.jpg", (1057, 1400)),
        "cg_yugao_05": ("images/cg/cg_yugao_05.jpg", (1057, 1400)),
        "cg_yugao_06": ("images/cg/cg_yugao_06.jpg", (1057, 1400)),
        "cg_yugao_07": ("images/cg/cg_yugao_07.jpg", (1057, 1400)),
        "cg_yugao_08_rain_corridor_lantern": ("images/cg/cg_yugao_08_rain_corridor_lantern.jpg", (1057, 1400)),
        "cg_yugao_10_snow_black_umbrella": ("images/cg/cg_yugao_10_snow_black_umbrella.jpg", (1057, 1400)),
        "cg_yugao_08": ("images/cg/cg_yugao_08.jpg", (1057, 1400)),
        "cg_yugao_09": ("images/cg/cg_yugao_09.jpg", (1057, 1400)),
        "cg_yugao_10": ("images/cg/cg_yugao_10.jpg", (1057, 1400)),
        "cg_yugao_11": ("images/cg/cg_yugao_11.jpg", (1057, 1400)),
        "cg_yugao_12": ("images/cg/cg_yugao_12.jpg", (1057, 1400)),
        "cg_yugao_13": ("images/cg/cg_yugao_13.jpg", (1057, 1400)),
        "cg_yugao_14": ("images/cg/cg_yugao_14.jpg", (933, 1400)),
        "cg_yugao_15": ("images/cg/cg_yugao_15.jpg", (1057, 1400)),
        "cg_yugao_16": ("images/cg/cg_yugao_16.jpg", (1057, 1400)),
        "cg_yugao_17": ("images/cg/cg_yugao_17.jpg", (1057, 1400)),
        "cg_yugao_18": ("images/cg/cg_yugao_18.jpg", (1057, 1400)),
        "cg_yugao_19": ("images/cg/cg_yugao_19.jpg", (1057, 1400)),
        "cg_yugao_20": ("images/cg/cg_yugao_20.jpg", (1057, 1400)),
    }
    _CG_SRC_TABLE = dict((k, v[0]) for k, v in _CG_STATIC_TABLE.items())
    _CG_SIZE_TABLE = dict((k, v[1]) for k, v in _CG_STATIC_TABLE.items())
    # 额外注册完整路径作 key：_cg_src_size / _resolve_cg_src 的入参
    # 有时是 "images/cg/xxx.jpg" 而非 base 名，两种形态都要能命中。
    # .update() 是方法调用而非顶层赋值，不新增 store 绑定，安全。
    _CG_SRC_TABLE.update((v[0], v[0]) for k, v in _CG_STATIC_TABLE.items())
    _CG_SIZE_TABLE.update((v[0], v[1]) for k, v in _CG_STATIC_TABLE.items())
    # ⚠️ 刻意用生成器表达式而非 for + del：init python 块**顶层**赋值与
    #    循环变量会进入 Ren'Py 共享 store 命名空间，短裸名（如 _p）会撞
    #    Ren'Py 内置 minstore._p() 文本转义函数（options.rpy:30 /
    #    endings.rpy / script 目录下暗线剧本大量调用），且 del 会把它删掉，
    #    直接 NameError 崩在启动画面。同项目纪律见
    #    systems/vfx_probe.rpy:46 与 _ui_shot_probe.rpy:36。
    #    生成器表达式作用域自闭，零 store 泄漏。
    # ⚠️ 本注释刻意不写暗线剧本的文件名：check_rpy C-03 对明线文件
    #    做纯文本扫描（不区分注释），此处若出现该文件名会被误判为
    #    「防剧透物理隔离被破坏」而报 FATAL。
    # ===== END CG_STATIC_TABLE =====

    # ==================================================================
    # ⚡ 2026-09-16 启动耗时优化（两步）：纯函数缓存 ＋ 离线静态表
    # ------------------------------------------------------------------
    # 病灶：images_cg_spr.rpy:763 的 init python 块对 349 个 CG base 各调
    #   4 次 declare（1× fit ＋ 3× frame 变体），每次都经 cg_fit/cg_frame
    #   调 _cg_src_size，而它每次都重跑：
    #     ① _resolve_cg_src —— 最多 4 次 renpy.loadable() 磁盘 stat 逐扩展名
    #     ② renpy.image_size() —— 打开源图取尺寸（JPEG 平均 271 KB）
    #   1396 次重复计算、结果完全相同，零缓存。
    #   真机铁证：YYZA/log.txt「Init at game/images_cg_spr.rpy:763 took
    #   12398 ms」/「Running init code took 12620 ms」——全项目 init 期
    #   98% 的时间集中在这一个块。
    #
    # 第一步（本文件内）：两个纯函数加进程内 dict 缓存
    #   → 1756 次磁盘 stat + 1400 次解码 降到 349 + 349
    #   → init 12620 ms → 3105 ms（-75%）
    #   返回值为 str / tuple（不可变），缓存与直算语义完全等价，
    #   零视觉影响、零接线变更。
    #
    # 第二步（上方 CG_STATIC_TABLE 区块，由 tools/_gen_cg_size_table.py 生成）：
    #   剩余 2901 ms 全部是「首次」349 次真实打开 JPEG 取尺寸。这些尺寸是
    #   静态事实，离线提取成 dict 后 init 期只查表不碰磁盘。
    #   ⚠️ 不能靠改 init offset 解决——Ren'Py 所有 init 块（不管 offset 多大）
    #   都必须在主菜单显示前执行完，offset 只决定块间顺序，推迟不了启动。
    #
    # ⚠️ 查表 miss 时回退现算：新增 CG 后忘重跑生成脚本，功能零影响，
    #   只是那一张慢一次。两层缓存都写，避免同进程内重复查表。
    # ==================================================================
    _CG_SRC_CACHE = {}    # image 名 → loadable 路径（运行期命中，不重复查表）
    _CG_SIZE_CACHE = {}   # image 名 → (w, h)（运行期命中，不重复查表）

    def _resolve_cg_src(img):
        """把 image 名解析为 loadable 路径；解析不到则原样返回（交给 image 名查找）。"""
        if not isinstance(img, str):
            return img
        cached = _CG_SRC_CACHE.get(img)
        if cached is not None:
            return cached
        if img in _CG_SRC_TABLE:
            _CG_SRC_CACHE[img] = _CG_SRC_TABLE[img]
            return _CG_SRC_TABLE[img]
        if ("/" in img) or img.lower().endswith(_CG_FIT_EXTS):
            _CG_SRC_CACHE[img] = img
            return img
        for ext in _CG_FIT_EXTS:
            rel = "images/cg/%s%s" % (img, ext)
            if renpy.loadable(rel):
                _CG_SRC_CACHE[img] = rel
                return rel
        _CG_SRC_CACHE[img] = img
        return img

    def _cg_src_size(img):
        """读源图尺寸；失败则回退 1057×1400（规格基准）。"""
        key = img if isinstance(img, str) else str(img)
        cached = _CG_SIZE_CACHE.get(key)
        if cached is not None:
            return cached
        if key in _CG_SIZE_TABLE:
            _CG_SIZE_CACHE[key] = _CG_SIZE_TABLE[key]
            return _CG_SIZE_TABLE[key]
        src = _resolve_cg_src(img)
        size = None
        try:
            if isinstance(src, str) and renpy.loadable(src):
                size = renpy.image_size(src)
        except Exception:
            pass
        if size is None:
            size = (1057, 1400)
        _CG_SIZE_CACHE[key] = size
        return size

    def cg_fit(img, blur=24,
               sat_bg=0.06, bright_bg=-0.5,
               sat_fg=0.12, bright_fg=0.02):
        """3:4 竖幅 CG → 16:9 方案 A「模糊放大填充」。

        返回 Composite displayable，可直接：
          · renpy.show(tag, what=cg_fit("cg_xxx"))
          · image 声明：renpy.image("fit_cg_xxx", cg_fit("cg_xxx"))
          · 或用 declare_cg_fit("cg_xxx")

        几何（自适应源尺寸 src_w×src_h）：
          底板 zoom = 1920/src_w → 放大后高 H；y_off = -(H-1080)/2
          前景 size = (src_w*1080/src_h, 1080)，水平居中
        ⚠️ matrixcolor 内外层都写（外层 at transform 盖不到 Composite 内层）。
        ⛔ 勿再写 size+crop——crop 按源图坐标，越界会被静默忽略。
        """
        src = _resolve_cg_src(img)
        src_w, src_h = _cg_src_size(img)
        SW, SH = 1920, 1080
        zoom = float(SW) / float(src_w)
        scaled_h = int(round(src_h * zoom))
        y_off = -int(round((scaled_h - SH) / 2.0))
        fg_w = int(round(src_w * float(SH) / float(src_h)))
        fg_x = int(round((SW - fg_w) / 2.0))
        return Composite(
            (SW, SH),
            (0, y_off), Transform(
                src, zoom=zoom, blur=blur,
                matrixcolor=SaturationMatrix(sat_bg) * BrightnessMatrix(bright_bg)),
            (fg_x, 0), Transform(
                src, size=(fg_w, SH),
                matrixcolor=SaturationMatrix(sat_fg) * BrightnessMatrix(bright_fg)),
        )

    def declare_cg_fit(src_name, fit_name=None, **kw):
        """注册 scene 可用的 fitted image（方案 A）。

        默认命名：cg_tashima_20_coffin_rest → fit_cg_tashima_20_coffin_rest
        返回 fit_name（字符串），便于剧本 scene fit_cg_xxx。
        kw 透传给 cg_fit（blur / sat_bg / bright_bg / sat_fg / bright_fg）。
        🔴 明线用须传 sat_fg=1.0, bright_fg=0.0 ——
           默认值（sat_fg=0.12）是给推理剧场暗线调的，明线不传会把剧情画面去饱和。
        """
        if fit_name is None:
            fit_name = "fit_" + src_name
        renpy.image(fit_name, cg_fit(src_name, **kw))
        return fit_name

    # ==================================================================
    # 方案 B「侧边哥特装饰边框」—— B 类**关键**人物 CG（1057×1400）上 16:9
    # 权威：design/art-bible/资产规格与命名规范.md §1.3 方案 B
    #   左面板 x∈[0,555] · 中央原图 810×1080 x∈[555,1365] · 右面板 x∈[1365,1920]
    # 🔴 2026-09-14 16:2x：素材已落位 images/ui/frame_panel_{variant}_{l,r}.png
    #   （crimson 主 / ash 冷 / gold 圣，555×1080 RGBA）。
    # ⭐ 2026-10-25 扩充至 8 套（+ frost 雪青 / dusk 暮紫 / moss 苔绿 / ember 炭红 / ink 墨黑）：
    #   生成器＝tools/gen_frame_panels_variants.py（确定性、可逐像素复核，零 AI 生图 ⇒ 零人物/水印风险）；
    #   ⛔ 不是换色同构：各带专属母题（六角霜花／藤蔓卷草／苔痕石缝／飞火星灰烬／墨晕朱印），
    #   均压到 p99 L≤40 不抢画面。
    # ⚠️ 边框素材本身已做低饱和低对比（"退后"）→ ⛔ 勿再套 matrixcolor（二次去饱和发灰）。
    # ⚠️ 中央原图 1057×1400 → 810×1080 仅 0.7% 形变，人眼无感；拉伸即可，勿写 size+crop。
    #   推理剧场用 sat/bright 只压中央画面（如 sat=0.12），边框保持原色。
    # ==================================================================
    _FRAME_PANEL = "images/ui/frame_panel_%s_%s.png"
    # ⭐ 2026-10-25 增 neutral（第 9 套）：中性暖灰「素纹」，专管日常/居所/室内对话。
    #   为什么不是改 crimson：crimson 权威语义只该管「门厅/室内事件」，而它实际承担了多数日常画面；
    #   「把 crimson 调淡」会同时破坏它的语义与已有 16 处挂点的意图 ⇒ 另立一套（判据 35tj）。
    _FRAME_VARIANTS = ("crimson", "ash", "gold", "frost", "dusk", "moss", "ember", "ink", "neutral")
    # 🔴 缝填充「整条统一压暗」已废除（2026-10-27 下午 · 逐列测量证伪）。
    #   原先把延展条整体乘 TintMatrix("#808080")（×0.50），理由是「向画框沉下去」。
    #   实测（`tools/_tmp_measure_gapfill_20261027.py`，4 张 gap=45 的 CG 全量）：
    #   缝内**贴 CG 那一列**因此比 CG 自身边缘列暗 **34.1～53.4 亮度单位** ⇒
    #   接缝处出现一道 45px 宽的**暗色沟槽**，比「纯黑缝」更难看（纯黑至少是硬边界，沟槽是假渐变）。
    #   ⛔ 收敛办法不是调系数（0.5→0.7 仍差 20+），而是**让接缝处亮度等于 CG 边缘像素**：
    #   渐隐交给 mask（`images/ui/cg_gap_mask_{l,r}.png`，实测 alpha l: 0→252 / r: 255→3，
    #   即「贴 CG 端不透明、向外到黑」）⇒ 接缝台阶降到 **0.45～1.19**，色温差 ≤1.9。
    #   ⛔ 别再给延展条加任何 TintMatrix/BrightnessMatrix 压暗；要调就改 mask 的曲线。
    _GAP_FEATHER = 2      # 向 CG 底下多铺的像素（防发丝缝），不再是压暗系数

    def cg_frame(img, variant="crimson", sat=1.0, bright=0.0, slot_w=810):
        """B 类关键人物 CG → 16:9 方案 B「侧边哥特装饰边框」。

        返回 Composite displayable，可直接：
          · renpy.show(tag, what=cg_frame("cg_xxx", variant="ash"))
          · image 声明：renpy.image("frame_cg_xxx", cg_frame("cg_xxx", variant="ash"))
          · 或用 declare_cg_frame("cg_xxx", variant="ash")

        甲7（2026-10-25）：中央画面外面还套了一层 `film_grain()`——极轻的胶片颗粒＋四角暗角
        （systems/film_grain.rpy，自定义 GL shader，零素材）。它作用在**中央 CG 这一张**上，
        ⛔ 不铺全屏。想要某张 CG 干净无颗粒 ⇒ 该处用 `film_grain(..., grain=0.0)` 或
        把 `_FILM_ENABLED` 置 False。

        变体：crimson（主·门厅/室内）｜ash（冷·雪地/地下/死亡现场）｜gold（圣·礼拜堂/终局）
              frost（雪青·雪原/湖面/庭园）｜dusk（暮紫·黄昏/告白独白）｜moss（苔绿·温室/地下祭坛）
              ember（炭红·火场/焚炉/烛火/地狱之门）｜ink（墨黑·世界崩坏/稿纸/元层/终局黑场）
        ⚠️ variant 非法时回退 crimson（不中断剧情）。
        ⛔ 本函数产出的画面整体应配 `at theater_raw`（零处理）——
           去饱和已在中央 CG 内部完成，外层再套 theater_env 会二次去饱和边框。
        🔴 比例保护（2026-09-14 16:5x）：中央槽为 810×1080（比例 0.75）。
           · 源图按高度适配后宽度 ≥slot_w → 槽内填满（1057×1400 为 815，轻拉伸 0.7% 无感）
           · 源图宽度 <slot_w（如 933×1400 → 720）→ **等比适配居中**，两侧留黑；
             ⛔ 禁拉伸填满（933→810 压扁 12% 肉眼可见）。黑边像画框内嵌小画，可接受。

        🔴 `slot_w`（2026-10-25 加 · 主人 m01706 选 A）：**内容区宽**，默认 810＝整槽。
          调小后在 810 槽内**等比居中**（同时缩高、上下也留黑，⛔ 不横向压扁），
          两侧/上下露出纯黑 —— 用途是给「大画布立绘压槽」腾出净空
          （判据 35qt）：`cg_unebi_20_portrait_monologue` 用 700 ⇒ 辻村越界 41px→0、
          木更津 231px→176px，且 55px 黑边立起一道原本缺失的画框内边界。
          ⛔ 别再缩更小：508 时还会把 CG 缩成小幅挂画，丧肖像画的仪式感。
        """
        if variant not in _FRAME_VARIANTS:
            variant = "crimson"
        src = _resolve_cg_src(img)
        src_w, src_h = _cg_src_size(img)
        slot_w = max(1, min(810, int(slot_w)))          # 内容区宽（≤810，防写错撑破画框）
        inner_x = 555 + (810 - slot_w) // 2             # 内容区在 810 槽内居中
        fit_w = int(round(src_w * 1080.0 / float(src_h)))
        fg_y = 0
        if fit_w >= slot_w:
            fg_w, fg_x = slot_w, inner_x
            if slot_w < 810:
                # 🔴 收窄时必须同时缩高（2026-10-25 实测）：1057x1400 的 fit_w=815，
                #   槽宽 810 时只压 0.7%（无感），但 slot_w=700 时**横向压 14%**——脸会被拉宽。
                #   收窄=等比缩成小幅挂画（上下各留黑），⛔ 不是横向压扁。
                fg_h = int(round(1080.0 * slot_w / float(fit_w)))
                fg_y = (1080 - fg_h) // 2
            else:
                fg_h = 1080
        else:
            fg_w, fg_x, fg_h = fit_w, inner_x + (slot_w - fit_w) // 2, 1080
        # 🔴 缝填充（2026-10-27 加 · 主人 m02385 选定「方案 C」）：
        #   源图按高适配宽 < 内容区宽时（如 933×1400 → 720，两侧各留 45px 纯黑），
        #   真机上那是一条**锐利的结构性缝**，读成「CG 被贴进画框」。
        #   做法：取源图**最外 1px** 横向拉伸填缝（⛔ 不用高斯模糊 —— 保留结构）。
        #   🔴 2026-10-29 修（主人 m01359 · 真机 14 帧取证）：原为「最外 4px」——
        #     4px 横向拉伸后，mask 在**内端** alpha→255 露出的却是**第 3 列**，而内容
        #     首列是**第 0 列** ⇒ 两列之差＝该 CG 边缘 4px 内的亮度梯度，实测
        #     `lake_boat` 缝内端 121 → 内容首列 110（**−11 阶**）、`makkato_chapel` 90 → 82（−8 阶），
        #     读作一条 1px 宽的**发丝亮线**（(`check_cg_gap_fill.py` 报 C2 Δ+10.8／C4 13.0）。
        #     裁成 1px 后内端必然等于内容首列 ⇒ 零阶跃；竖向结构仍在（C3 量的是竖向相关）。
        #   ⛔ 不在延展条上做统一压暗（2026-10-27 逐列测量证伪，见上方 `_GAP_FEATHER`），
        #   接缝亮度＝CG 边缘像素，再用 AlphaMask 从 CG 边向外渐隐到黑底。
        #   ⛔ 为什么不用「模糊底板」：实测模糊带最亮处贴在 CG 边（29.3 > CG 自身首列 24.8）
        #   ⇒ 贴边亮圈；且带内是中性灰而 CG 边是暖褐 ⇒ 色温必断（2026-10-27 逐列测量）。
        gap = (slot_w - fit_w) // 2 if fit_w < slot_w else 0
        layers = [
            (0, 0), Solid("#000000"),          # 🔴 底板必须不透明（2026-10-25 实测）： 
            #   中央槽留透明时，真机透出的是 **灰色 #7A7A7A～#8C8C8C 的渐变**（不是黑），
            #   55px 宽的黑边会变成一道灰亮条，读起来像漏光而不是画框内嵌 ⇒ 先铺纯黑。
            (0, 0), Transform(_FRAME_PANEL % (variant, "l")),
        ]
        if gap > 0:
            # ⚠️ 只跟中央 CG 用同一份 sat/bright（视觉一致），⛔ 不再额外压暗——
            #   接缝处亮度必须等于 CG 边缘像素，渐隐全靠 mask（见 `_GAP_FEATHER` 上方测量记录）。
            _flat = SaturationMatrix(sat) * BrightnessMatrix(bright)
            _ext = _GAP_FEATHER                   # 向 CG 底下多铺 2px，防发丝缝
            _bw = gap + _ext
            for _side in ("l", "r"):
                if _side == "l":
                    _crop, _x0 = (0, 0, 1, src_h), fg_x - gap
                    _mask = "images/ui/cg_gap_mask_l.png"
                else:
                    _crop, _x0 = (max(0, src_w - 1), 0, 1, src_h), fg_x + fg_w - _ext
                    _mask = "images/ui/cg_gap_mask_r.png"
                layers += [
                    (_x0, fg_y),
                    # 🔴 2026-10-29：延展条必须跟内容吃**同一条暗角**（`film_grain_edge`，
                    #   横向钉死在内容边缘列）——否则缝比紧挨着的内容亮 8~14 阶（实测），
                    #   读作 1px 发丝亮线。⛔ 别直接套 `film_grain`：那会按缝自己那张
                    #   47×1080 小图重算暗角，内端被压暗 ~8% ⇒ 暗线（只是换个颜色）。
                    film_grain_edge(
                        AlphaMask(
                            Transform(src, crop=_crop, xysize=(_bw, fg_h), matrixcolor=_flat),
                            Transform(_mask, xysize=(_bw, fg_h))),
                        edge=_side),
                ]
        layers += [
            (fg_x, fg_y), film_grain(
                Transform(src, size=(fg_w, fg_h),
                          matrixcolor=SaturationMatrix(sat) * BrightnessMatrix(bright))),
            (1365, 0), Transform(_FRAME_PANEL % (variant, "r")),
        ]
        return Composite((1920, 1080), *layers)

    def declare_cg_frame(src_name, fit_name=None, variant="crimson", sat=1.0, bright=0.0,
                         slot_w=810):
        """注册 scene 可用的方案 B framed image。

        默认命名：cg_tashima_20_coffin_rest → frame_cg_tashima_20_coffin_rest
        返回 fit_name（字符串），便于剧本 scene frame_cg_xxx。
        """
        if fit_name is None:
            fit_name = "frame_" + src_name
        renpy.image(fit_name, cg_frame(src_name, variant=variant, sat=sat, bright=bright,
                                       slot_w=slot_w))
        return fit_name

    class _Stage(object):
        """演出层最小切换器：只做"清场 → 铺底 → 摆位"。"""

        def avg(self, bg=None, left=None, center=None, right=None):
            """AVG 段：背景 + 0–2 名立绘（art-bible §3.3 站位）。"""
            renpy.scene()
            if bg:
                renpy.show(bg)
            for name, x in ((left, 0.12), (center, 0.5), (right, 0.88)):
                if name:
                    renpy.show(name, at_list=[sprite_slot(x)])

        def cg(self, name, fit="auto"):
            """CG 段：全屏插画。fit：auto / fill(方案A) / none。

            fill → 方案 A（cg_fit）；auto/none → 原图直放（A 类 16:9 用）。
            ⚠️ renpy.show 的第一个参数必须是 tag 字符串；displayable 走 what=。
            """
            renpy.scene()
            if fit == "fill":
                renpy.show(name, what=cg_fit(name))
            else:
                renpy.show(name)

        def clear(self):
            renpy.scene()


define stage = _Stage()


## ---- 终局入口（统一此入口；ch01 与各章共用）----
##   ★ 本函数只做"记录"，不渲染画面：终局画面（黑屏→一句话→两按钮）由**调用方**决定。
##     · ch01 自行内联终局画面（〔返回选择点〕/〔就这样结束〕）；
##     · 后续章节可用 notebook.rpy 的 ending_screen（统一视觉）。
##   两者共用同一记录点，C-13 的目标是把"文案"集中（见 ENDING_LINE）。
label show_ending(layer=0):
    $ record_ending(layer, week_count)
    # DLC 第二功能（2026-09-21）：结局收束变体——按画像追加终局追问。
    #   统一收口点：E1/E2/E3/E4 均经本 label（E5/E7 在 epilogue.rpy 各自补调）。
    #   引擎 systems/ending_profile.rpy · 表 data/ending_variants.rpy。
    #   幂等（append_annotation 同 (cid, layer, line) 不重复）；C.3b 只写追问。
    $ ending_apply_variant(layer)
    return
