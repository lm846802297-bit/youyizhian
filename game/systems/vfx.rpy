# ============================================================================
# systems/vfx.rpy —— 特效演出统一模块 v1.0（2026-09-15 EVA 落盘）
# ----------------------------------------------------------------------------
# ★ 定位：主人「5. 特效美术」清单高性价比项的实现，调性＝暗黑哥特写实推理。
#   六类清单盘点（2026-09-15）：
#     转场：淡入淡出 ✅（Dissolve/fade 既有）· 黑屏 ✅（scene black）· 闪白/闪色 🔴 本模块 · 撕裂 ⛔ 不做
#     天气：雨雪静态烘焙 BG ✅ 既有 → 🔴 本模块补动态粒子层（雪/雨/光点上浮）
#     光效：theater_vignette 暗角 ✅ 既有 · 镜头光晕/光斑 ⛔ 不做（可后期）
#     情绪特效：立绘表情差分 ✅ 既有 · 汗滴/爱心/阴影线漫画符号 ⛔ 不做（写实调性冲突）
#     屏幕效果：blur/去饱和/暗线 ✅ 既有 → 🔴 本模块补整屏震动 + 噪点层（色差/glitch ⛔ 不做）
#     粒子：🔴 本模块补雪/雨/魔法光点（SparkBurst 类爆散/烟雾 ⛔ 不做——本作无枪战/爆炸段）
# ★ 8.5.3 SDK 查证（2026-09-15，lint 绿真机才爆类已避开）：
#   ⛔ 已移除：Flash / Noise / Leaves / ParticleBurst / hide_layer_at（勿再调用）
#   ✅ 可用：vpunch/hpunch（00definitions.rpy:363）
#           SnowBlossom(d,count,border,xspeed,yspeed,start,fast,horizontal,distribution,animation)
#             （defaultstore.py:170 已暴露；yspeed 可负＝上浮，particle.py:618-621）
#           Fade(out,hold,in,color=)（transition.py:196；官方 docstring 的 flash 即
#             Fade(0.1,0,0.5,color="#fff") → 白闪正解）
#           renpy.show_layer_at([], layer) 空列表＝复位（scenelists.py:622 at_list 空→reset）
# ★ 调用：全部 python 函数，剧本一行 $ 即可；粒子/噪点/雾各有独立 tag 可单独 hide。
# ★ 真机验证：label vfx_demo ＋ tools/_verify_vfx.py（YYZA_VFX_SHOT=1 截图钩子）。
#   2026-09-15 21:53 首轮全绿 **10/10 PASS**（lint 0 error、check_rpy FATAL=0/WARN=6/INFO=3
#   ＝项目基线）：
#     白闪 RGB=(255,255,255) · 暗金闪 RGB=(184,146,74)＝#b8924a 完全命中 · 黑闪 RGB=(0,0,0)
#     震动 MAD=10.3 · 噪点 MAD=16.1 且左上/右下 MAD 比值 0.96（铺满校验）
#     飘雪 d>50=7.4% · 雨丝 d>50=0.54% · 光点 d>50=1.47% · 雾气 MAD=5.5
#   🔴 三条验证期踩坑（都是 lint 查不出、真机才暴露），改前请读：
#     ① demo 里放 say → 窗口被别的应用压住时 AFM 推不动，demo 永远跑不完（exit=124 零截图）
#        → demo 必须零 say，只用 scene / $ / pause(hard=True)。
#     ② SnowBlossom 默认 fast=False → 粒子只从屏幕边缘外生成，叠加 start 随机延迟后
#        开场前几秒粒子密度极低（光点 d>50 仅 0.08%）→ 三个粒子接口必须 fast=True。
#     ③ with_statement 同步阻塞（interact(trans_pause=True)）→ 调用返回时转场早播完，
#        之后再拍只能是转场后画面（三次闪色 MAD=0.00）→ 用 vfx_shot_schedule 在调用
#        **之前**登记，needs_redraw_callbacks 在转场播放帧中命中截图。
# ============================================================================
init offset = -1

## ---------------------------------------------------------------------------
## 一、素材声明（images/ui/，tools/_gen_vfx_particles.py 生成；勿手删）
## ---------------------------------------------------------------------------
image vfx_white = Solid("#ffffff")
image vfx_black = Solid("#000000")
image vfx_gold  = Solid("#b8924a")
image vfx_red   = Solid("#8b0000")   # 色板补充（觉醒系统 #8b0000）；⚠️ V2 红闪不走图层，见三之二

init python:
    renpy.image("vfx_snow_img", "images/ui/vfx_snow.png")
    renpy.image("vfx_rain_img", "images/ui/vfx_rain.png")
    renpy.image("vfx_spark_img", "images/ui/vfx_spark.png")
    for _vfx_i in range(1, 9):
        renpy.image("vfx_noise_%02d" % _vfx_i, "images/ui/vfx_noise_%02d.png" % _vfx_i)
    del _vfx_i
    # 噪点层＝8 帧 0.08s 轮播（老电视雪花）。⛔ 8.5.3 ATL 不支持 image 语句
    # （lint 报 "two expressions in a row"），帧动画一律走 Animation displayable。
    renpy.image("vfx_noise_layer", Animation(
        "vfx_noise_01", 0.08,
        "vfx_noise_02", 0.08,
        "vfx_noise_03", 0.08,
        "vfx_noise_04", 0.08,
        "vfx_noise_05", 0.08,
        "vfx_noise_06", 0.08,
        "vfx_noise_07", 0.08,
        "vfx_noise_08", 0.08,
    ))

## ---------------------------------------------------------------------------
## 二、震动 transform（衰减循环；经 show_layer_at 挂到 master 层）
## ---------------------------------------------------------------------------
transform vfx_shake_t(strength=14.0):
    # 一轮约 0.16s：强→弱→0，repeat 持续到复位；xy 双轴（y 振幅减半）
    xoffset 0
    yoffset 0
    parallel:
        block:
            linear 0.02 xoffset strength
            linear 0.02 xoffset -strength
            linear 0.02 xoffset strength * 0.6
            linear 0.02 xoffset -strength * 0.6
            linear 0.02 xoffset strength * 0.3
            linear 0.02 xoffset -strength * 0.3
            linear 0.02 xoffset strength * 0.15
            linear 0.02 xoffset -strength * 0.15
            linear 0.02 xoffset 0
            repeat
    parallel:
        block:
            linear 0.02 yoffset strength * 0.5
            linear 0.02 yoffset -strength * 0.5
            linear 0.02 yoffset strength * 0.3
            linear 0.02 yoffset -strength * 0.3
            linear 0.02 yoffset strength * 0.15
            linear 0.02 yoffset -strength * 0.15
            linear 0.02 yoffset strength * 0.08
            linear 0.02 yoffset -strength * 0.08
            linear 0.02 yoffset 0
            repeat

## ---------------------------------------------------------------------------
## 三、雾气层漂移（推理剧场/回忆/密室庄氛围）
## ---------------------------------------------------------------------------
transform vfx_fog_drift():
    alpha 0.0
    linear 2.5 alpha 1.0
    block:
        linear 9.0 xoffset 90
        linear 9.0 xoffset -90
        repeat

## ---------------------------------------------------------------------------
## 三之二、觉醒系统备用特效（2026-10-03 补：V1 画面扭曲 / V2 红色闪光）
# 📌 来源：docs/06_美术需求/觉醒系统_美术音频需求说明书_20261219.md §3.3
#    ⚠️ 该说明书工程层已核验大面积失真（立绘目录不存在 / 音频格式不符 /
#       §七 代码引用为编造 / 香月＝男主而非「她」且 P15 根本没登场），
#       详见 docs/06_美术需求/觉醒系统_需求说明书_核验报告_20261003.md。
#       本两项是其中**唯一可直接落地**的部分：纯 ATL、零素材。
# ⛔ 未挂进任何正篇 label（P15/P16/P17 当前是「纯黑场 + 文字」的元层设计，
#    加视觉＝演出层强化，按 MEMORY §二·38 须先跑真相圣经陷阱机制交叉检查再定）。
#    本处仅入库备用：$ vfx_distortion_heavy() / $ vfx_flash_red() 一行调用。
# 🔴 关于「RGB 偏移」：真色差（chromatic aberration）需 register_shader 自定义
#    GL shader，8.5.3 下本模块未铺该路径；且模块 v1.0 盘点已定「色差/glitch
#    ⛔ 不做（写实调性冲突）」。此处用**离散色相抖动**近似——HueMatrix(±chroma)
#    以 0.08s 阶跃翻转，默认幅度 0.03（几乎不可察，只制造"不稳定感"）。
#    ⚠️ 阶跃而非 linear 插值是有意为之：ATL 对 matrixcolor 的插值路径未经真机
#       验证，阶跃赋值不触发插值，零风险。要真色差就走 shader，别在这里堆。
transform vfx_distortion_t(strength=18.0, chroma=0.03, flicker=0.86):
    # ① 双轴衰减震动（与 vfx_shake_t 同构，振幅更大）
    xoffset 0
    yoffset 0
    parallel:
        block:
            linear 0.02 xoffset strength
            linear 0.02 xoffset -strength
            linear 0.02 xoffset strength * 0.6
            linear 0.02 xoffset -strength * 0.6
            linear 0.02 xoffset strength * 0.3
            linear 0.02 xoffset -strength * 0.3
            linear 0.02 xoffset strength * 0.15
            linear 0.02 xoffset -strength * 0.15
            linear 0.02 xoffset 0
            repeat
    parallel:
        block:
            linear 0.02 yoffset strength * 0.5
            linear 0.02 yoffset -strength * 0.5
            linear 0.02 yoffset strength * 0.3
            linear 0.02 yoffset -strength * 0.3
            linear 0.02 yoffset strength * 0.15
            linear 0.02 yoffset -strength * 0.15
            linear 0.02 yoffset strength * 0.08
            linear 0.02 yoffset -strength * 0.08
            linear 0.02 yoffset 0
            repeat
    # ② 透明度闪烁（阶跃：1.0 ↔ flicker，不插值）
    parallel:
        block:
            alpha 1.0
            0.12
            alpha flicker
            0.10
            repeat
    # ③ 色相抖动（阶跃，替代做不了的真 RGB 色差）
    parallel:
        block:
            matrixcolor HueMatrix(-chroma)
            0.08
            matrixcolor HueMatrix(chroma)
            0.08
            repeat

## ---------------------------------------------------------------------------
## 三之二、3D Stage 勘验推近（camera 层变换 · 2026-11-15 新增）
## ---------------------------------------------------------------------------
#   用途：勘验/物证查看时「镜头凑近」，比换一张放大图更连续。
#   取证：Ren'Py 官方 8.5.4 `3dstage.html`；本仓 8.5.3 SDK 源码确认属性齐备
#         （transform.py:1370 perspective / :1404 zpos / :1405 zzoom /
#          :1365 matrixtransform / config.py:1178 perspective 默认三元组 /
#          00definitions.rpy:377 官方自己就在用 `perspective True`）。
#   ⚠️ 官方两条硬坑（本节按此写，别改）：
#     ① 一旦给了 ATL transform，默认 transform 不再生效 ⇒ 必须自己写 xpos/ypos；
#     ② `perspective` 非 false 时 xpos/ypos/zpos/rotate 的语义**反转**（定位相机而非子项）。
#   ⛔ 用途边界：只做**氛围**，⛔ 不得靠景深让线索「只有调过相机才看得见」
#      —— 那会制造玩家面不可达内容，违反 C1／零分母。

transform vfx_camera_zoom_t(zpos_back=-50.0, zoom_to=-160.0, dur=1.4):
    # 相机在 3D 中的位置：zpos 为负＝往后退（画面变小），起点略退、终点更近＝推近。
    # xpos/ypos 必须显式给（见坑①：给了 ATL 就不再套默认 transform）。
    perspective True
    xpos 0
    ypos 0
    zpos zpos_back
    linear dur zpos zoom_to

transform vfx_camera_reset_t(dur=0.6):
    # 归还相机到默认位（不改变画面内容，只把 perspective 归零）
    perspective True
    xpos 0
    ypos 0
    zpos 0
    linear dur zpos 0


## V2 红色闪光：⛔ 不用独立图层，见下方 API vfx_flash_red 的说明
# 🔴 2026-10-03 真机实验结论（三跑 + 两组对照，别再走回头路）：
#   用 renpy.show(独立图层, Transform(alpha=...)) 铺全屏做"闪色"在本项目**不可靠**：
#     ① 同一段代码连跑两次，直拍读数不同（白 alpha=1.0 一次 61、一次 90）；
#     ② 强度不随 alpha 走（白 alpha 0.5→47 / 1.0→61 / 1.0→89，期望 255）；
#     ③ 白光铺满时底图整个消失（与底图相关性 ≈0，正常应是 0.85 白叠加）。
#   旧注曾把诱因记为常驻色罩屏 layer_visual_overlay；该演出遮罩 2026-10-07 已整体移除，
#   本现象（renpy.show 铺色读数不稳）现状无此诱因，判据仍以「改用转场 Fade」为准。
#   ＋ renpy.pause(hard=True) 直拍路径的采样时机不稳。
#   ✅ 可靠路径＝转场（renpy.with_statement(Fade(...))）：01_white 每次精确 255、
#      02_gold 精确 (184,146,74)=#b8924a。故 V2 走 Fade，与既有 vfx_flash 同法。

## 四、API（全部 python 函数，剧本一行 $ 调用）
## ---------------------------------------------------------------------------
init python:
    import os as _vfx_os
    import time as _vfx_time

    _VFX_SHOT_DIR = _vfx_os.path.join(config.basedir, "..", "tools")

    # ---------------------------------------------------------- 闪白/闪色
    def vfx_flash(color="#ffffff", hold=0.06, fade_in=0.18):
        """闪白/闪色转场：瞬间到 color → 短停 → 淡回画面。
        $ vfx_flash()            白闪（爆点/闪电/无头尸初见）
        $ vfx_flash("#b8924a")   暗金闪（推理揭示/关键台词/剧场）
        $ vfx_flash("#000000")   黑闪（断拍/恐怖停顿）
        """
        renpy.with_statement(Fade(0.05, hold, fade_in, color=color))

    # ---------------------------------------------------------- 画面震动
    def vfx_shake_scene(strength=14.0, duration=0.4):
        """整屏震动（master 层 ATL transform，衰减循环）。
        duration>0：震动 duration 秒后自动复位；duration<=0：持续到 vfx_shake_stop()。
        ⛔ 勿与暗线去饱和（stage.push_saturation）同段并行——两者都改 master 层变换。
        """
        renpy.show_layer_at([vfx_shake_t(strength)], layer="master", reset=True)
        if duration and duration > 0:
            renpy.pause(duration)
            renpy.show_layer_at([], layer="master")

    def vfx_shake_stop():
        """提前结束震动（配合 duration<=0 的持续震动）。"""
        renpy.show_layer_at([], layer="master")

    # ------------------------------------------------ 觉醒扭曲（V1，入库备用）
    def vfx_distortion_heavy(strength=18.0, duration=2.5, chroma=0.03, flicker=0.86):
        """觉醒瞬间「画面扭曲」（说明书 §3.3 V1，2–3s）：震动 + 色相抖动 + 闪烁。

        ⚠️ 未挂任何正篇 label——仅入库备用。挂接前须先过 MEMORY §二·38
        （演出层强化＝信息投放）的真相圣经陷阱机制交叉检查，别直接往 P15 里塞。
        ⛔ 勿与暗线去饱和（stage.push_saturation）同段并行——两者都改 master 层变换。
        ⛔ duration<=0 时不自动复位，需显式 vfx_distortion_stop()。
        """
        renpy.show_layer_at([vfx_distortion_t(strength, chroma, flicker)],
                            layer="master", reset=True)
        if duration and duration > 0:
            renpy.pause(duration)
            renpy.show_layer_at([], layer="master")

    def vfx_distortion_stop():
        """提前结束觉醒扭曲（配合 duration<=0 的持续扭曲）。"""
        renpy.show_layer_at([], layer="master")

    # ------------------------------------------------ 3D Stage 勘验推近（可选）
    def vfx_camera_zoom(target=-160.0, start=-50.0, dur=1.4, layer="master"):
        """勘验/物证查看时「镜头凑近」（3D camera 层变换）。

        $ vfx_camera_zoom()                       默认推近
        $ vfx_camera_zoom(target=-240, dur=2.0)   更慢更深

        🔴 与 vfx_shake_scene／vfx_distortion_heavy **互斥**：三者都改 master 层变换，
           同段并行会互相覆盖 ⇒ 用前先 vfx_shake_stop() / vfx_distortion_stop()。
        ⛔ 只做氛围，⛔ 不得用景深藏线索（违 C1／零分母）。
        ⚠️ 需 GL2 渲染路径；非 GL2 后端按本模块既有惯例静默降级（不中断剧情）。
        """
        try:
            renpy.show_layer_at([vfx_camera_zoom_t(start, target, dur)],
                                layer=layer, reset=True, camera=True)
        except Exception:
            # 与 stage._apply_saturation 同一降级策略：后端不支持不得中断剧情
            pass

    def vfx_camera_reset(dur=0.6, layer="master"):
        """归还 3D 相机到默认位（配合 vfx_camera_zoom 用）。"""
        try:
            renpy.show_layer_at([vfx_camera_reset_t(dur)],
                                layer=layer, reset=True, camera=True)
        except Exception:
            pass

    # ------------------------------------- 3D 舞台：纵深 + 立绘景深横移（2026-11-16）
    # 取证＝Ren'Py 官方 3dstage.html；借鉴清单 §二十六·F/G（gl_depth GPU 深度排序 /
    # 相机 xpos 横移＝摇镜头）。⭐ 用途边界：只做氛围，⛔ 不得用景深让线索
    # 「只有调过相机才看得见」——那制造玩家面不可达内容，违反 C1／零分母。
    # ⚠️ 需 GL2 渲染路径；后端不支持时内部 try/except 静默降级，不中断剧情。
    # ⚠️ 相机 transform 的坑（官方原文）：① 给了 ATL 就不再套默认 transform ⇒
    #    必须显式 xpos/ypos；② perspective 非 false 时 xpos/ypos/zpos/rotate 语义反转
    #    （定位相机而非子项）。故每个 transform 都显式写全这四项，保证插值结构性相似。

transform vfx_depth_on_t(dur=0.8):
        # 开 GPU 深度排序 + 相机后退让出纵深。
        # ⚠️ zpos 语义（官方 3dstage.html「negated when perspective is on」）：
        #   perspective True 下 zpos 取反 ⇒ 负值＝相机向后退、画面缩小；
        #   zpos 0 则保持默认位、画面不缩放。纵深层次交给 gl_depth GPU 深度排序。
        perspective True
        gl_depth True
        xpos 0
        ypos 0
        zpos 0
        linear dur zpos 0

transform vfx_depth_off_t(dur=0.6):
        # 归还：关 gl_depth、相机回默认位（零副作用：未开过时 reset 只是摆回默认）
        perspective True
        gl_depth False
        xpos 0
        ypos 0
        zpos 0
        linear dur zpos 0

transform vfx_camera_drift_t(dx=60.0, dur=3.0):
        # 相机横向轻移（摇镜头）：dx 为像素，正值＝相机右移＝画面左移。
        # ⛔ gl_depth 交给 vfx_depth_on_t 管；本 transform 只做横移（reset 会一并归零）。
        perspective True
        xpos 0
        ypos 0
        zpos 0
        linear dur xpos dx

init python:
    def vfx_depth_stage(on=True, dur=0.8, layer="master"):
        """开/关 3D 舞台纵深（gl_depth GPU 深度排序 + 相机略退）。

        $ vfx_depth_stage()      开纵深
        $ vfx_depth_stage(False) 关纵深（归还，幂等）
        ⛔ 只做氛围，⛔ 不得用景深藏线索（违 C1／零分母）。
        🔴 与 vfx_shake_scene／vfx_distortion_heavy 互斥（都改 master 层变换）。
        """
        try:
            _t = vfx_depth_on_t(dur) if on else vfx_depth_off_t(dur)
            renpy.show_layer_at([_t], layer=layer, reset=True, camera=True)
        except Exception:
            pass

    def vfx_camera_drift(dx=60.0, dur=3.0, layer="master"):
        """相机横向轻微横移（「摄影机在场」感）。dx=像素，正＝右移。

        $ vfx_camera_drift()                默认右移 60px / 3s
        $ vfx_camera_drift(dx=-60, dur=3.0) 左移回来
        ⛔ 只做氛围；横移幅度须小（≤80px），过大易把立绘推出取景。
        """
        try:
            renpy.show_layer_at([vfx_camera_drift_t(dx, dur)],
                                layer=layer, reset=True, camera=True)
        except Exception:
            pass

    # ------------------------------------------------ 红色闪光（V2，入库备用）
    def vfx_flash_red():
        """真相揭示「红色闪光」（说明书 §3.3 V2）：#8b0000 全屏 0.05s 起 → 停 0.30s → 淡出 0.15s。

        🔴 实现＝**转场**（Fade），不是独立图层——理由见文件上方「V2 红色闪光」处的
        真机实验结论：本项目用 renpy.show 铺全屏色层做闪色，读数不稳定、强度也不随
        alpha 走。
        转场路径实测精确：白闪恒为 255、暗金闪恒为 (184,146,74)。

        ⚠️ 用法与 vfx_flash 完全一致（含同一个坑）：with_statement 必须紧跟可转场
        语句（scene/show）才生效，中间夹 $ / pause 会占掉或丢掉该槽位——
            $ vfx_flash_red()
            scene bg_xxx
            $ renpy.pause(0.5, hard=True)
        """
        renpy.with_statement(Fade(0.05, 0.30, 0.15, color="#8b0000"))

    # ---------------------------------------------------------- 噪点层
    def vfx_noise_on(alpha=0.3):
        """梦魇/闪回/暗房显影/故障段的老电视雪花噪点。

        ⚠️ 素材仅 512x512，裸 show 只会贴在左上角（真机验证：左上 512 块
        MAD=14.0、右下 512 块 MAD=0.000）→ 必须 Transform 拉伸到全屏 1920x1080。
        拉伸是线性插值，雪花观感不受影响（本来就没结构）。
        """
        renpy.show("vfx_noise_layer", zorder=90,
                   at_list=[Transform(alpha=alpha, xsize=1920, ysize=1080)])

    def vfx_noise_off():
        renpy.hide("vfx_noise_layer")

    # ---------------------------------------------------------- 天气粒子
    def vfx_snow_on(count=120, speed=(60, 140), drift=(-25, 25), zorder=60):
        """动态飘雪：盖在静态雪景 BG 上补「雪还在下」的动感。

        🔴 fast=True 必开（particle.py:700-702）：默认 False 时粒子**只从屏幕
        边缘外**生成（ystart=-border），再叠 start=4.0s 的随机延迟 → 开场头几秒
        只有画面顶部有雪（真机实测 1.4s 时雪只覆盖上方约 15% 画面）。
        fast=True 让粒子从屏幕内随机位置起跳，开场即满密度。
        """
        renpy.show("vfx_snow_layer", what=SnowBlossom(
            "vfx_snow_img", count=count, border=60,
            xspeed=drift, yspeed=speed, start=4.0, fast=True), zorder=zorder)

    def vfx_snow_off():
        renpy.hide("vfx_snow_layer")

    def vfx_rain_on(count=280, speed=(420, 640), slant=(-35, 35), zorder=60):
        """动态雨丝：xspeed 给侧风斜落，yspeed 快。
        count 从 160 提到 280（2026-09-15 真机：160 条单帧 MAD 仅 0.16，几乎看不见）。
        """
        renpy.show("vfx_rain_layer", what=SnowBlossom(
            "vfx_rain_img", count=count, border=40,
            xspeed=slant, yspeed=speed, start=3.0, fast=True), zorder=zorder)

    def vfx_rain_off():
        renpy.hide("vfx_rain_layer")

    def vfx_spark_on(count=90, speed=(-20, -60), drift=(-10, 10), zorder=60):
        """魔法光点/浮尘：yspeed 负 → 从底部升出顶部（回忆/剧场/尘埃）。
        count 从 40 提到 90（2026-09-15 真机：40 个单帧 MAD 仅 0.11，太稀疏）。
        """
        renpy.show("vfx_spark_layer", what=SnowBlossom(
            "vfx_spark_img", count=count, border=40,
            xspeed=drift, yspeed=speed, start=2.0, fast=True), zorder=zorder)

    def vfx_spark_off():
        renpy.hide("vfx_spark_layer")

    # ---------------------------------------------------------- 雾气
    def vfx_fog_on(alpha=0.22, zorder=50):
        """雾气层：三团柔光斑缓慢横移（剧场/回忆/密室庄氛围）。

        ⚠️ vfx_fog_drift 自带 2.5s 淡入（alpha 0→1）——叠上这里的 alpha，
        起效约需 3s 才到全强度。演示/验证需在此后等 ≥3s 再截图。
        """
        fog = Composite(
            (1920, 1080),
            (240, 360), Transform("vfx_snow_img", zoom=9, blur=50, alpha=alpha),
            (860, 180), Transform("vfx_snow_img", zoom=11, blur=60, alpha=alpha * 0.8),
            (1380, 480), Transform("vfx_snow_img", zoom=8, blur=45, alpha=alpha * 0.9),
        )
        renpy.show("vfx_fog_layer", what=fog, at_list=[vfx_fog_drift()], zorder=zorder)

    def vfx_fog_off():
        renpy.hide("vfx_fog_layer")

    # ---------------------------------------------------------- 验证截图钩子
    def vfx_shot_capture(name):
        """开发用：YYZA_VFX_SHOT=1 时截图到 tools/_vfx_<name>.png（真机验证用）。"""
        if _vfx_os.environ.get("YYZA_VFX_SHOT") == "1":
            renpy.screenshot(_VFX_SHOT_DIR + "\\_vfx_" + name + ".png")

    # ---------------------------------------------------------- 延迟截图调度器
    # 🔴 为什么需要它：renpy.with_statement() → interface.do_with() →
    #    interact(trans_pause=True) 是**同步阻塞**的（display/core.py:1469-1480），
    #    转场在调用期间就播完了，返回后再 $ renpy.pause() + capture 只能拍到
    #    转场结束后的画面（真机实测：三次闪色 MAD=0.00、与底图逐像素相同）。
    #    解法：在**调用 with_statement 之前**登记一个时间戳任务，
    #    needs_redraw_callbacks 每帧检查，转场播放中的某一帧被命中即落盘。
    #    （与 _ui_shot_probe.rpy 的 _on_redraw 同法；config.needs_redraw_callbacks
    #    经 --warp/full_restart 后不清空，探针已验证。）
    _VFX_SHOT_PENDING = []   # [(fire_at_epoch, name)]

    def _vfx_redraw_tick():
        now = _vfx_time.time()
        for i in range(len(_VFX_SHOT_PENDING) - 1, -1, -1):
            at, name = _VFX_SHOT_PENDING[i]
            if now >= at:
                _VFX_SHOT_PENDING.pop(i)
                try:
                    renpy.screenshot(_VFX_SHOT_DIR + "\\_vfx_" + name + ".png")
                except Exception:
                    pass
        return False

    def vfx_shot_schedule(name, delay):
        """开发用：登记一个 delay 秒后触发的截图。

        必须在 with_statement / 任何阻塞调用的**之前**调用，
        否则转场早已播完、抓不到中段帧。
        """
        _VFX_SHOT_PENDING.append((_vfx_time.time() + delay, name))

    if _vfx_os.environ.get("YYZA_VFX_SHOT") == "1":
        renpy.config.needs_redraw_callbacks.append(_vfx_redraw_tick)

    def vfx_shot_mode():
        """开发用：YYZA_VFX_SHOT=1 时开自动前进（say 秒过，demo 无人值守跑完）。

        ⚠️ 仅供含 say 语句的 demo 用；vfx_demo 已改为零 say（scene/$/pause(hard=True)
        均不等点击，天然自跑），故不再调用本函数。
        ⚠️ 偏好实例在 renpy.game.preferences（game.py:438），renpy.preferences 是**模块**
        （renpy/__init__.py:760）——设模块属性不生效（2026-09-15 踩坑修正）。
        """
        if _vfx_os.environ.get("YYZA_VFX_SHOT") == "1":
            _p = renpy.game.preferences
            _p.afm_enable = True
            _p.afm_time = 60
            _p.using_afm_enable = False
            _p.afm_after_click = False
            _p.text_cps = 0

    def vfx_shot_quit():
        """开发用：YYZA_VFX_SHOT=1 时 demo 跑完自动退出游戏（供驱动脚本收截图）。"""
        if _vfx_os.environ.get("YYZA_VFX_SHOT") == "1":
            renpy.quit()

## ---------------------------------------------------------------------------
## 六、demo（开发工具：顺序演示全部特效；不接正篇，仅供真机验证/观感微调）
## ---------------------------------------------------------------------------
# ⚠️ 全程零 say 语句：say/menu 会停下等点击，本机有 Hades II / Steam / 浏览器
#    全屏覆盖，游戏窗口不在前台时 AFM 推不动 → demo 永远跑不完（2026-09-15
#    --warp 三跑全超时 exit=124、零截图的根因）。
# ⚠️ scene / show / $ python / pause(hard=True) 都不等点击，无人值守自跑；
#    每步 pause 给渲染器时间把图层画进缓冲，再 renpy.screenshot() 抓内部缓冲
#    （直接取 surftree，绕开 Windows 窗口层级，不受遮挡影响）。
# ⚠️ with_statement 必须紧跟可转场语句（scene/show）才会生效——中间夹 $ pause
#    会占掉或丢掉该槽位，故闪色后一律紧跟 scene bg_hall，再 pause 等转场落定。
# ⚠️ vfx_shake_scene(..., 0)：duration<=0 时不自动复位，持续震动到截图时刻，
#    随后显式 vfx_shake_stop()（用 duration>0 会先 pause 再停，截图抓不到震动中）。
## 3D Stage 专用 demo（2026-11-15）：只演「勘验推近」一段，自带 scene，
##   便于 `--warp systems/vfx.rpy:<本 label 内 scene 行号>` 直接跳到，不必跑完前 11 段。
label vfx_demo_3d:
    scene bg_hall
    $ renpy.pause(0.6, hard=True)
    $ vfx_camera_reset(0.1)
    $ renpy.pause(0.4, hard=True)
    $ vfx_shot_capture("12_cam_before")

    $ vfx_camera_zoom()
    $ renpy.pause(1.7, hard=True)
    $ vfx_shot_capture("12_cam_zoomed")

    $ vfx_camera_reset()
    $ renpy.pause(0.9, hard=True)
    $ vfx_shot_capture("12_cam_restored")

    $ vfx_shot_quit()
    return


label vfx_demo:
    scene bg_hall
    $ renpy.pause(0.6, hard=True)
    $ vfx_shot_capture("00_base")

    # 1–3. 三种闪色：vfx_shot_schedule 必须在 with_statement **之前**登记——
    #    with_statement 同步阻塞到转场播完，返回后再拍只能是转场后的画面。
    #    hold 拉到 0.35s（正常 0.06）把捕捉窗扩到 0.05–0.40s，0.15s 稳落在中段。
    $ vfx_shot_schedule("01_white", 0.15)
    $ vfx_flash(hold=0.35)
    scene bg_hall
    $ renpy.pause(0.3, hard=True)

    $ vfx_shot_schedule("02_gold", 0.15)
    $ vfx_flash("#b8924a", 0.35, 0.22)
    scene bg_hall
    $ renpy.pause(0.4, hard=True)

    $ vfx_shot_schedule("03_black", 0.15)
    $ vfx_flash("#000000", 0.35, 0.15)
    scene bg_hall
    $ renpy.pause(0.3, hard=True)

    # 4. 震动（master 层 transform，截图中）
    $ vfx_shake_scene(16, 0)
    $ renpy.pause(0.25, hard=True)
    $ vfx_shot_capture("04_shake")
    $ vfx_shake_stop()
    $ renpy.pause(0.25, hard=True)

    # 5. 噪点（老电视雪花 8 帧轮播）
    $ vfx_noise_on(0.3)
    $ renpy.pause(0.6, hard=True)
    $ vfx_shot_capture("05_noise")
    $ vfx_noise_off()

    # 6. 飘雪（SnowBlossom 下坠）
    $ vfx_snow_on()
    $ renpy.pause(1.4, hard=True)
    $ vfx_shot_capture("06_snow")
    $ vfx_snow_off()

    # 7. 雨丝（SnowBlossom 快落 + 侧风斜）
    $ vfx_rain_on()
    $ renpy.pause(1.2, hard=True)
    $ vfx_shot_capture("07_rain")
    $ vfx_rain_off()

    # 8. 光点（SnowBlossom yspeed 负 → 上浮）
    $ vfx_spark_on()
    $ renpy.pause(1.4, hard=True)
    $ vfx_shot_capture("08_spark")
    $ vfx_spark_off()

    # 9. 雾气（三团柔光斑横移 + 2.5s 淡入 → 等 3.4s 过完淡入才截）
    $ vfx_fog_on()
    $ renpy.pause(3.4, hard=True)
    $ vfx_shot_capture("09_fog")
    $ vfx_fog_off()

    # 10. 觉醒扭曲（V1：震动 + 色相抖动 + 透明度闪烁；全部阶跃赋值，无插值）
    #     duration=0 → 不自动复位，持续到截图时刻，再显式 stop
    $ vfx_distortion_heavy(18.0, 0)
    $ renpy.pause(0.35, hard=True)
    $ vfx_shot_capture("10_distortion")
    $ vfx_distortion_stop()
    $ renpy.pause(0.25, hard=True)

    # 11. 红色闪光（V2：#8b0000 全屏 0.5s）
    # 🔴 必须走 vfx_shot_schedule（在调用**之前**登记）：vfx_flash_red 是转场，
    #    with_statement 同步阻塞到播完，返回后再拍只能拍到转场后的画面（文件头踩坑③）。
    #    转场后紧跟 scene bg_hall 让 Fade 有落点，再 pause 等落定。
    $ vfx_shot_schedule("11_flash_red", 0.20)
    $ vfx_flash_red()
    scene bg_hall
    $ renpy.pause(0.4, hard=True)

    # 12. 3D Stage 勘验推近（camera 层变换，2026-11-15 新增）
    #     拍三帧：推近前（基准）→ 推近完成 → 归还后，用于目视比对「是否真的凑近」。
    #     ⚠️ 推近是 camera 层变换，不影响图上内容，只改透视 ⇒ 比对看**底图边缘缩放**。
    $ vfx_camera_reset(0.1)
    $ renpy.pause(0.4, hard=True)
    $ vfx_shot_capture("12_cam_before")

    $ vfx_camera_zoom()
    $ renpy.pause(1.7, hard=True)          # dur=1.4，多留 0.3s 落定
    $ vfx_shot_capture("12_cam_zoomed")

    $ vfx_camera_reset()
    $ renpy.pause(0.9, hard=True)          # dur=0.6，多留 0.3s
    $ vfx_shot_capture("12_cam_restored")

    $ vfx_shot_quit()
    return
