# ============================================================================
# systems/mm_cast.rpy —— 标题界面「角色群像」剪影系统 v2（mm_cast）
# ----------------------------------------------------------------------------
# 玩法（主人 2026-09-14 需求 + v2 打磨）：
#   * 标题背景上按纵深排布全体角色立绘
#   * 未出场角色：灰阶剪影 + 暗金描边（提示可交互），鼠标划过立即浮亮
#   * 已出场角色（剧本内 mark_mm_unlocked 埋点）：压暗彩色立绘
#   * 鼠标划过角色：0.22s 平滑浮现为明亮立绘 + 顶部名牌「◈ 角色名」
#   * 每次新角色在游戏中首次登场 → 封面多亮一个（persistent 跨周目保留）
# ----------------------------------------------------------------------------
# 版本记录：
#   v1 (2026-09-14)：imagebutton idle/hover 双态矩阵直切（已验证 hover 触发可靠）
#   v2 (2026-09-14)：主人选定打磨——
#     * 平滑浮现：hovered/unhovered 不再重建 screen，改用
#       renpy.show/hide 托管「亮态渐入层」（tag mm_light_<code>，layer=screens，
#       zorder 40），ATL `alpha 0 -> linear 0.22 -> 1` 每轮 hover 重播 → 平滑浮现；
#       回落瞬时（hide 直撤，点亮慢/熄灭快符合惯例）
#     * 剪影暗金描边：unlocked=false 的 idle 图 = Composite(描边PNG, 立绘矩阵图)，
#       描边由 tools/bake_spr_outline.py 预烘焙（images/spr/outline/），hover 后随
#       idle 层消失
#     * 无立绘角色过滤：mm_active_cast() 剔除 spr_<code>_01.png 不存在的角色
#       （当前：kinuyo 美术未交付 spr_kinuyo_base_stand.png，交付后自动出现）
#   v2 验收（2026-09-14 深夜）：**通过**——idle/mid/hover/stay 四态字节
#       1729K/1774K/1816K/1816K，idle→mid 328k px 变、mid→hover 427k px 变、
#       hover→stay 0 px（名牌常量稳定），名牌「◈ 香月实朝」在 y=19-45，
#       亮态立绘层 y=331-945 渐入。测试页 tools/_mm_v2_compare.png。
#   ⛔ 铁律（踩过的坑）：
#     * ATL `on hover` 在 8.5.3 键盘焦点下事件方向不可靠 → 弃用
#     * `hovered SetVariable` restart_interaction 打断动画 → 用 renpy.show 托管层
#     * 鼠标模拟（MouseMove action）被 preferences.mouse_move 拦 + 不产生事件
#     * **renpy.show 的动画参数名是 at_list（不是 at=）**：at= 会被当未知 ATL
#       属性静默吞掉，亮态层永远卡在 alpha 0（v2 首轮验收踩坑，2026-09-14 深夜）
# ============================================================================
init offset = -1

init python:

    import os

    # ========================================================================
    # 解锁状态（persistent，跨周目；与 gallery.rpy 同款铁律）
    # ========================================================================
    if not isinstance(persistent.mm_unlocked, set):
        persistent.mm_unlocked = set()

    def mark_mm_unlocked(code):
        """剧本埋点：角色本作首次登场时调用，封面该角色由剪影点亮为彩色。
        幂等。通常在首次发言台词之前插入：
            $ mark_mm_unlocked('kozuki')
        """
        if code not in persistent.mm_unlocked:
            persistent.mm_unlocked.add(code)

    def mm_is_unlocked(code):
        return code in persistent.mm_unlocked

    # ========================================================================
    # 角色配置表（出场顺序 = MM_CAST 列表顺序；追加新角色到末尾）
    # ------------------------------------------------------------------------
    #   code : data/characters.rpy 的角色码
    #   name : 封面名牌显示名
    #   x    : 立绘左上角 x
    #   yb   : 立绘底边 y（全局统一地平线）
    #   h    : 立绘目标高度（纵深：远小近大）
    # ========================================================================
    MM_CAST = [
        # ---- 近景前排（大立绘，右侧主力）----
        dict(code="kozuki",    name="香月实朝",   x=1260, yb=1045, h=680),
        dict(code="kisarazu",  name="木更津悠也", x=1565, yb=1045, h=680),
        dict(code="makkato",   name="麦卡托鲇",   x=1860, yb=1045, h=680),
        # ---- 中景排（次大，错位分布）----
        dict(code="mitsue",    name="今镜雾绘",   x=880,  yb=900,  h=520),
        dict(code="yugao",     name="今镜夕颜",   x=1150, yb=910,  h=520),
        dict(code="unebi",     name="今镜畝傍",   x=1420, yb=920,  h=520),
        dict(code="sugihiko",  name="今镜菅彦",   x=1690, yb=925,  h=520),
        # ---- 远景排（小立绘，靠边）----
        dict(code="marie",     name="今镜万里绘", x=590,  yb=800,  h=400),
        dict(code="kanae",     name="今镜加奈绘", x=850,  yb=810,  h=400),
        dict(code="shizuma",   name="今镜静马",   x=1110, yb=815,  h=400),
        dict(code="kinuyo",    name="绢代",       x=1370, yb=805,  h=400),
        dict(code="yamabe",    name="山部民生",   x=1630, yb=800,  h=400),
        # ---- 角落点缀（刑警组小剪影）----
        dict(code="tsujimura", name="辻村警部",   x=430,  yb=700,  h=260),
        dict(code="horii",     name="堀井刑警",   x=1880, yb=740,  h=260),
        dict(code="nakamori",  name="中森刑警",   x=470,  yb=520,  h=220),
    ]

    # 已确认「当前剧本有正式台词」的角色码（无台词角色保持剪影，剧本补写后自然点亮）
    MM_LIVE_CODES = [
        "kozuki", "kisarazu", "makkato", "mitsue", "yugao",
        "unebi", "sugihiko", "shizuma",
        "marie", "kanae", "kinuyo",
        "tsujimura", "horii", "nakamori", "yamabe",
    ]

    def mm_entry(code):
        for e in MM_CAST:
            if e["code"] == code:
                return e
        return None

    def mm_spr_path(code):
        """立绘图片路径；不存在返回 None（如 kinuyo 美术未到位）。"""
        p = os.path.join(renpy.config.gamedir, "images", "spr",
                         "spr_{}_01.png".format(code))
        return p if os.path.exists(p) else None

    def mm_active_cast():
        """主菜单实际展示的角色：
        1) 有台词 或 已解锁；2) 立绘文件存在（无素材角色自动隐藏，素材到位即出现）。
        """
        return [e for e in MM_CAST
                if (e["code"] in MM_LIVE_CODES or mm_is_unlocked(e["code"]))
                and mm_spr_path(e["code"])]

    def mm_cast_dim(e):
        """按立绘原始宽高比换算显示宽（保比例）。"""
        img = "spr_{}_01".format(e["code"])
        try:
            w0, h0 = renpy.image_size(img)
        except Exception:
            w0, h0 = 1000, 1400
        ew = int(round(e["h"] * w0 / float(h0)))
        return img, ew, e["h"]

    def mm_mat_idle(e):
        """常驻矩阵：未解锁=灰阶剪影；已解锁=彩色压暗（可辨色相）。"""
        if mm_is_unlocked(e["code"]):
            return BrightnessMatrix(-0.28)
        return BrightnessMatrix(-0.50) * SaturationMatrix(0)

    def mm_mat_hover(e):
        """亮起矩阵：已解锁=明亮浮现；未解锁=剪影微亮。"""
        if mm_is_unlocked(e["code"]):
            return BrightnessMatrix(0.08)
        return BrightnessMatrix(-0.30) * SaturationMatrix(0)

    # ========================================================================
    # v2 平滑浮现：renpy.show/hide 托管的亮态渐入层 + 名牌
    # ========================================================================
    def mm_idle_disp(e):
        """idle 显示对象：未解锁 = 描边 + 灰剪影；已解锁 = 压暗彩绘。"""
        img, ew, eh = mm_cast_dim(e)
        base = Transform(img, matrixcolor=mm_mat_idle(e), size=(ew, eh))
        if mm_is_unlocked(e["code"]):
            return base
        ol_path = os.path.join(renpy.config.gamedir, "images", "spr", "outline",
                               "spr_{}_01_outline.png".format(e["code"]))
        if os.path.exists(ol_path):
            ol = Transform(ol_path, size=(ew, eh))   # ⛔ 描边须与立绘同尺寸缩放，否则轮廓错位
            return Composite((ew, eh), (0, 0), ol, (0, 0), base)
        return base

    def mm_light_disp(e):
        """亮态渐入层显示对象（独立 tag 托管，matrixcolor 用 hover 矩阵）。"""
        img, ew, eh = mm_cast_dim(e)
        return Transform(img, matrixcolor=mm_mat_hover(e),
                         size=(ew, eh), pos=(e["x"], e["yb"] - eh))

    def mm_hover_on(code):
        """进入 hover：亮态层渐入 + 名牌显示（renpy.show 不重建主菜单 screen）。"""
        e = mm_entry(code)
        if e is None:
            return
        # ⛔ 动画走 renpy.show 的 at_list（不是 Transform(at=...)）：
        #    at= 会被当未知 ATL 属性静默吞掉，亮态层永远卡在 alpha 0（v2 首轮验收踩坑）。
        renpy.show("mm_light_{}".format(code), what=mm_light_disp(e),
                   at_list=[mm_light_fade], layer="screens", zorder=40)
        renpy.show("mm_nameplate",
                   what=Text("◈ " + e["name"], font=gui.nameplate_font, size=28,
                             color="#e8cf9a", kerning=6,
                             outlines=[(1, "#0d0a08cc", 0, 0), (2, "#0d0a0866", 0, 0)],
                             align=(0.5, 0.0), yoffset=10),
                   layer="screens", zorder=45)

    def mm_hover_off(code):
        """离开 hover：亮态层撤回、名牌隐藏（回落瞬时）。"""
        renpy.hide("mm_light_{}".format(code), layer="screens")
        renpy.hide("mm_nameplate", layer="screens")

# ============================================================================
# v2 渐入动画（亮态层每次 renpy.show 重播）
# ============================================================================
transform mm_light_fade:
    alpha 0.0
    linear 0.22 alpha 1.0

# ============================================================================
# 主菜单角色群像 screen（由 main_menu use 进来；zorder 在背景之上、导航之下）
# ============================================================================
screen mm_cast_layer():
    zorder 3

    for e in mm_active_cast():
        python:
            img, ew, eh = mm_cast_dim(e)
            x = e["x"]
            y = e["yb"] - eh
            idle_disp = mm_idle_disp(e)

        imagebutton:
            pos (x, y)
            action NullAction()
            idle idle_disp
            hover Null()
            hovered Function(mm_hover_on, e["code"])
            unhovered Function(mm_hover_off, e["code"])
            ## 甲4（2026-10-25）：剪影按 alpha 精确命中——此前矩形判定，点人物旁边的空白
            ## 也会触发（玩家观感是「点错了人」）。探不出 alpha ⇒ 回退 None（维持旧行为）。
            focus_mask focus_mask_for(img)