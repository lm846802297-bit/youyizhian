# ==========================================================================
# systems/film_grain.rpy · 甲7「胶片颗粒 + 暗角」自定义 GL shader
# 2026-10-25（RenPy 引擎逆向 甲档第 7 项）
#
# 目的：给**框内 CG** 加一层极轻的电影胶片质感——颗粒（grain）＋暗角（vignette）。
#   · 零素材：纯片元着色器算出来，不占一张图。
#   · ⛔ 只套 CG 外层（systems/stage.rpy 的 cg_frame 中央那张），
#     **⛔ 绝不铺全屏**——项目实测过「全屏独立图层 Transform 铺闪色」不可靠
#     （见 systems/vfx.rpy 的 v1.0 结论：读数不稳/底图消失）。
#
# 引擎事实（renpy/gl2/gl2shadercache.py:33 `renpy.register_shader`）：
#   · variables= 里声明本 shader 用到的 uniform / attribute / varying；
#   · fragment_<优先级> 是**插进全局片元管线**的代码块，不是独立着色器；
#   · `tex0`（采样器）与 `v_tex_coord`（varying 纹理坐标）引擎已声明，
#     ⛔ 这里**不可重复声明**（重复声明＝编译期 duplicate declaration）。
#   · 自动可用 uniform：`u_time`（秒，逐帧变）、`u_random`、`u_model_size`（该 drawable 的像素尺寸）。
#     颗粒靠 u_time 逐帧抖动才像胶片（静止的噪点看起来像脏屏）。
#   · 触发前提：model-based renderer（本项目 gl2，正常满足）。软件渲染下不挂 shader，
#     走原 Transform —— 见 _film_shader_ok()。
# ==========================================================================

# 🔴 必须 init -10：`images_cg.rpy` 里 declare_cg_frame() 在 init 0 就调 cg_frame()，
# 而同名顶层的 images_cg.rpy 排在 systems/ 之前加载 ⇒ 若这里也用 init 0，film_grain 未定义就
# NameError（2026-10-25 真机踩到）。init -10 保证先于此定义。
init -10 python:

    # ---- 全局开关：万一某台机器上 shader 编不过，把它改 False 即可整体回退 ----
    _FILM_ENABLED = True

    # 颗粒强度（0.0–0.10 之间肉眼舒适；0.035 ≈ 35mm 轻微颗粒）
    _FILM_GRAIN = 0.035
    # 暗角强度（0.0–0.6；0.18 只压四角，不压中央人物）
    _FILM_VIGNETTE = 0.18

    def _film_shader_ok():
        """当前渲染器能否跑自定义 shader（软件渲染不能）。"""
        if not _FILM_ENABLED:
            return False
        try:
            info = renpy.get_renderer_info()
            return bool(info) and info.get("renderer") == "gl2"
        except Exception:
            return False

    renpy.register_shader(
        "yyza.film",
        # ⚠️ `u_time` **必须自己声明**——引擎只负责给它填值，不会替你声明。
        # 不声明就是编译期 `error C1503: undefined variable "u_time"`（2026-10-25 真机踩到）。
        variables="""
        uniform float u_time;
        uniform float u_grain;
        uniform float u_vignette;
        uniform vec2 u_model_size;
        """,
        fragment_450="""
        // ---- 颗粒：按像素坐标哈希出逐帧白噪 ----
        // floor(uv*size) 让噪点对齐像素格（不做插值，颗是颗）；
        // u_time 进哈希 ⇒ 每帧不同 ⇒ 像胶片在走，而不是屏幕上有脏点。
        vec2 _fpx = floor(v_tex_coord * u_model_size);
        float _fn = fract(
            sin(dot(_fpx + vec2(u_time * 137.0, u_time * 311.0),
                    vec2(12.9898, 78.233))) * 43758.5453);
        vec3 _fc = gl_FragColor.rgb + (_fn - 0.5) * u_grain;

        // ---- 暗角：以中心为原点做径向衰减，只压四角 ----
        vec2 _fd = v_tex_coord - vec2(0.5, 0.5);
        float _fv = 1.0 - clamp(dot(_fd, _fd) * 2.0, 0.0, 1.0) * u_vignette;
        gl_FragColor = vec4(_fc * _fv, gl_FragColor.a);
        """)

    def film_grain(child, grain=None, vignette=None):
        """给 child 套「胶片颗粒＋暗角」。

        · grain/vignette 为 None ⇒ 用全局默认（_FILM_GRAIN / _FILM_VIGNETTE）
        · grain=0.0 ⇒ 干净关闭（逐处可退，不必改全局开关）
        · 非 gl2 渲染器 ⇒ 原样返回 child（不改变画面，也不报错）
        """
        if grain is None:
            grain = _FILM_GRAIN
        if vignette is None:
            vignette = _FILM_VIGNETTE
        # 🔴 关键：**不在这里查渲染器**。cg_frame() 是 init 期构造的（declare_cg_frame），
        # 那时 get_renderer_info() 还没准备好 —— 若在此处判渲染器，shader 会被静默丢掉，
        # 且在真机上永远不生效（难查的「写了但没效果」）。Transform(shader=) 在非
        # model-based 渲染器下本来就被忽略，不会报错 ⇒ 无条件下发最安全。
        if not _FILM_ENABLED or (grain <= 0.0 and vignette <= 0.0):
            return child
        return Transform(child, shader="yyza.film",
                         u_grain=float(grain), u_vignette=float(vignette))

    # ==========================================================================
    # 🔴 2026-10-29 加（主人 m01359 · 缝延展条）：`film_grain` 的**同一层暗角**，
    #    但横向坐标钉死在「内容的哪一列」，⛔ 不是钉在自己那张小图的中间。
    #
    #    为什么需要（真机 14 帧取证）：缝延展条不走 film_grain，而中央 CG 走 ——
    #    暗角 `_fv = 1 - clamp(d·d*2,0,1)*0.18` 在**内容左边缘那一列**（uv.x=0 ⇒ d.x=-0.5）
    #    就已经把亮度乘掉 ~9%（实测 `lake_boat` 源图第 0 列 123.66 → 帧上内容首列 109.45，
    #    即 ×0.885；`makkato_chapel` 88.00→78.30 ×0.890；`twins` 38.90→34.12 ×0.877）。
    #    ⇒ 缝（未压暗）比紧挨着的内容亮 8~14 阶，读作一条 1px 发丝亮线
    #      （`check_cg_gap_fill.py` 报 C2 Δ+10.8／C4 13.0）。
    #    ⛔ 用「缝也套 film_grain」解决不了：那样暗角会按**缝自己那张 47×1080 小图**重新算，
    #      缝的内端反而被压暗 ~8%，变成暗线（只是把假边换个颜色）。
    #    ✅ 正解＝第二个 shader，把 d.x 钉死成内容边缘那一列（左 -0.5／右 +0.5），
    #      只让 d.y 跟着走 ⇒ 缝的每一行亮度＝内容该行边缘列亮度 × 同一条暗角。
    #    ⚠️ 横向不看（整条缝用同一个 x）是**有意的**：缝向外 45px 若继续按暗角衰减，
    #      内端虽对齐但外端会更黑，而那里已经有 mask 渐隐到黑底，多压一次只会让渐隐过早。
    # ==========================================================================
    renpy.register_shader(
        "yyza.film_edge",
        variables="""
        uniform float u_time;
        uniform float u_grain;
        uniform float u_vignette;
        uniform vec2 u_model_size;
        uniform float u_edge_dx;
        """,
        fragment_450="""
        vec2 _fpx = floor(v_tex_coord * u_model_size);
        float _fn = fract(
            sin(dot(_fpx + vec2(u_time * 137.0, u_time * 311.0),
                    vec2(12.9898, 78.233))) * 43758.5453);
        vec3 _fc = gl_FragColor.rgb + (_fn - 0.5) * u_grain;

        // 只有 y 跟着走；x 钉在内容边缘（左 -0.5／右 +0.5）
        vec2 _fd = vec2(u_edge_dx, v_tex_coord.y - 0.5);
        float _fv = 1.0 - clamp(dot(_fd, _fd) * 2.0, 0.0, 1.0) * u_vignette;
        gl_FragColor = vec4(_fc * _fv, gl_FragColor.a);
        """)

    def film_grain_edge(child, edge="l", grain=None, vignette=None):
        """缝延展条专用：暗角横向钉死在内容边缘列。

        edge="l" ⇒ 内容左边缘（uv.x=0 ⇒ d.x=-0.5）；edge="r" ⇒ 右边缘（d.x=+0.5）。
        与 `film_grain` 同一套 grain/vignette 默认值、同一个全局开关。
        """
        if grain is None:
            grain = _FILM_GRAIN
        if vignette is None:
            vignette = _FILM_VIGNETTE
        if not _FILM_ENABLED or (grain <= 0.0 and vignette <= 0.0):
            return child
        return Transform(child, shader="yyza.film_edge",
                         u_grain=float(grain), u_vignette=float(vignette),
                         u_edge_dx=(-0.5 if edge == "l" else 0.5))
