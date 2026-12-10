# -*- coding: utf-8 -*-
# ============================================================================
# systems/diagram_system.rpy —— 图解系统（P0-3 图解作为推理道具）
# ----------------------------------------------------------------------------
# 规格源：docs/02_系统设计/P0-3_图解作为推理道具_设计规格_20260929.md
# 状态：6.0 主阶段集成（2026-10-01）
# 功能：
#   - 图解数据管理（平面图、坐席图的注记点/区域/连线）
#   - 图解显示界面（支持缩放、标注高亮、图例说明）
#   - 与手账系统集成（作为新增书页）
# ============================================================================

# ==========================================================================
# 图解数据（P0-3：平面图/坐席图）
# ==========================================================================
default diagram_unlocked = set()
default current_diagram_id = None
default current_diagram_annotation = ""
# 当前选中标注关联的线索 ID 列表（点击图上标注点时更新；侧栏渲染跳转链接）
default current_diagram_linked_clues = []
# ⚠️ 2026-10-01 裁定：**不接 AI 厚涂版**，全图解恒走程序化 SVG →
#    原 `default diagram_art_style` 与风格切换按钮已移除。

default DIAGRAM_DATA = {
    "mansion_1f": {
        "title": "主宅邸 1F 平面图", "description": "今镜宅邸一楼布局",
        "image": "images/diagrams/mansion_1f.svg",
        "thumbnail": "images/diagrams/mansion_1f.svg",
        "legend": [("#F5E6C8", "S1 可通行门"), ("#C4A878", "S2 上锁门外开"), ("#8B2635", "S3 内反锁门"), ("#3A3A3A", "S6 隐蔽通道")],
        "annotations": [
            {"type":"area", "x":100, "y":250, "width":280, "height":300, "label":"地狱之门", "description":"独立屋子与大理石门。", "revealed_by":"H03",
             "linked_clues": ["H03", "H18", "H02"]},
            {"type":"point", "x":920, "y":250, "label":"餐室", "description":"家族聚餐所在区域。", "revealed_by":"H01",
             "linked_clues": ["H01"]},
            {"type":"point", "x":500, "y":50, "label":"肖像画", "description":"楼梯平台的肖像画位置。", "revealed_by":"U07",
             "linked_clues": ["U07", "R10"]},
        ],
    },
    "mansion_2f": {
        "title": "主宅邸 2F 平面图", "description": "今镜宅邸二楼布局",
        "image": "images/diagrams/mansion_2f.svg",
        "thumbnail": "images/diagrams/mansion_2f.svg",
        "legend": [("#F5E6C8", "S1 可通行门"), ("#8B2635", "S3 内反锁门"), ("#8B2635", "案发现场")],
        "annotations": [
            {"type":"area", "x":200, "y":100, "width":280, "height":180, "label":"有马房间", "description":"房门内反锁的房间。", "revealed_by":"H06",
             "linked_clues": ["H06", "H35"]},
            {"type":"area", "x":200, "y":300, "width":280, "height":200, "label":"伊都房间", "description":"第一案现场。", "revealed_by":"H01",
             "linked_clues": ["H01", "H07"]},
            {"type":"point", "x":770, "y":100, "label":"日纱房", "description":"备用钥匙保管处。", "revealed_by":"H21",
             "linked_clues": ["H21", "R09"]},
            {"type":"point", "x":1070, "y":520, "label":"宫古房间", "description":"伙房女佣居所。", "revealed_by":"H08",
             "linked_clues": ["H08"]},
        ],
    },
    "b1_guillotine": {
        "title": "B-1 断头台活体斩首",
        "description": "三态图：就位、落刃、分离。",
        "image": "images/diagrams/b1_guillotine_tri.svg",
        "thumbnail": "images/diagrams/b1_guillotine_tri.svg",
        "legend": [("#F5E6C8", "现象"), ("#C4A878", "动作"), ("#8B2635", "关键状态")],
        "annotations": [],
    },
    "b2_spare_key": {
        "title": "B-2 备用钥匙使用",
        "description": "三态图：覆灰、取钥、复原。",
        "image": "images/diagrams/b2_spare_key_tri.svg",
        "thumbnail": "images/diagrams/b2_spare_key_tri.svg",
        "legend": [("#F5E6C8", "现象"), ("#C4A878", "动作"), ("#3A3A3A", "复原状态")],
        "annotations": [],
    },
    "a3_mephisto_4f": {
        "title": "密室庄 4F 空间图", "description": "密室庄四层空间关系与状态图例。",
        "image": "images/diagrams/mephisto_4f_legend.svg",
        "thumbnail": "images/diagrams/mephisto_4f_legend.svg",
        "legend": [("#F5E6C8", "S1 可通行门"), ("#C4A878", "S2 外侧上锁"), ("#8B2635", "S3 内侧反锁"), ("#3A3A3A", "S6 隐蔽通道")],
        "annotations": [
            {"type":"area", "x":90, "y":145, "width":470, "height":145, "label":"楼梯平台", "description":"进入 4F 的唯一入口。",
             "linked_clues": ["R19"]},
            {"type":"area", "x":90, "y":560, "width":470, "height":145, "label":"理科准备室", "description":"密室庄核心房间，状态标记最密集处。",
             "linked_clues": ["R19", "R21"]},
            {"type":"area", "x":90, "y":1020, "width":470, "height":145, "label":"储藏间", "description":"狭长储物空间，与外廊相连。",
             "linked_clues": []},
        ],
    },
    "b3_wig_head_swap": {
        "title": "B-3 假发换头", "description": "三态图：分离、换置、复位。",
        "image": "images/diagrams/b3_wig_head_swap_tri.svg",
        "thumbnail": "images/diagrams/b3_wig_head_swap_tri.svg",
        "legend": [("#F5E6C8", "现象"), ("#C4A878", "动作"), ("#8B2635", "关键状态")], "annotations": [],
    },
    "b4_ash_restore": {
        "title": "B-4 覆灰撒放", "description": "三态图：均匀、扰动、复原。",
        "image": "images/diagrams/b4_ash_restore_tri.svg",
        "thumbnail": "images/diagrams/b4_ash_restore_tri.svg",
        "legend": [("#F5E6C8", "现象"), ("#C4A878", "动作"), ("#3A3A3A", "复原状态")], "annotations": [],
    },
    "nohu_cinnabar_cycle": {
        "title": "丹砂的永恒还原", "description": "三态图：丹砂、烧炼成汞、复归丹砂。",
        "image": "images/diagrams/nohu_cinnabar_cycle_tri.svg",
        "thumbnail": "images/diagrams/nohu_cinnabar_cycle_tri.svg",
        "legend": [("#F5E6C8", "现象"), ("#C4A878", "动作"), ("#8B2635", "关键状态")], "annotations": [],
    },
    "seat_c2_funeral": {
        "title": "告别会灵堂坐席图", "description": "告别会当场物理位置；不显示身份错置结论。",
        "image": "images/diagrams/seat_c2_funeral.svg",
        "thumbnail": "images/diagrams/seat_c2_funeral.svg",
        "legend": [("#F5E6C8", "在场席位"), ("#3A3A3A", "空位")],
        "annotations": [
            {"type":"area", "x":570, "y":180, "width":780, "height":250, "label":"祭坛／灵柩", "description":"多侍摩棺木所在。",
             "linked_clues": ["H10", "U53"]},
            {"type":"point", "x":960, "y":760, "label":"访客席", "description":"非家族成员就座处。",
             "linked_clues": ["H10"]},
        ],
    },
    "dinner_d1": {
        "title": "第1天晚餐坐席图", "description": "第1天晚餐桌前物理位置；侦探/访客就座。",
        "image": "images/diagrams/dinner_d1.svg",
        "thumbnail": "images/diagrams/dinner_d1.svg",
        "legend": [("#F5E6C8", "在场者座位"), ("#3A3A3A", "空位"), ("#38BDF8", "侦探/访客")],
        "annotations": [
            {"type":"point", "x":350, "y":280, "label":"菅彦", "description":"在场者。", "revealed_by":"H01",
             "linked_clues": ["H14"]},
            {"type":"point", "x":600, "y":240, "label":"畝傍", "description":"第二把交椅。", "revealed_by":"H01",
             "linked_clues": ["H08", "H36"]},
            {"type":"point", "x":280, "y":360, "label":"雾绘", "description":"菅彦之女。", "revealed_by":"H01",
             "linked_clues": ["H15"]},
            {"type":"point", "x":850, "y":280, "label":"静马", "description":"堂亲。", "revealed_by":"H01",
             "linked_clues": ["H09", "H41"]},
            {"type":"point", "x":920, "y":360, "label":"夕颜", "description":"静马之妹。", "revealed_by":"H01",
             "linked_clues": ["H31"]},
            {"type":"point", "x":400, "y":420, "label":"香月", "description":"叙述者。", "revealed_by":"H01",
             "linked_clues": ["H01"]},
            {"type":"point", "x":800, "y":420, "label":"木更津", "description":"名侦探。", "revealed_by":"H01",
             "linked_clues": ["H01"]},
        ],
    },
}

init python:
    # 图解原生尺寸 —— 查看器按宽度自适应缩放用。
    # ⚠️ 不能用 Displayable.get_size()：Ren'Py 8.5.3 的 Displayable 没有该方法
    #    （全 SDK 只有 core.py 的模块级 get_size），故显式登记。
    DIAGRAM_NATIVE_SIZE = {
        "mansion_1f": (1920, 1080),
        "mansion_2f": (1920, 1080),
        "dinner_d1": (1920, 1080),
        "seat_c2_funeral": (1920, 1080),
        "a3_mephisto_4f": (900, 1500),
        "b1_guillotine": (1600, 480),
        "b2_spare_key": (1600, 480),
        "b3_wig_head_swap": (1600, 480),
        "b4_ash_restore": (1600, 480),
        "nohu_cinnabar_cycle": (1600, 480),
    }

    def diagram_fit(diagram_id, view_w=1180):
        """返回 (显示宽, 显示高, 缩放系数)。只按**宽度**适配，让三格图一次看全；
        高度溢出（如密室庄 900×1500）交给 viewport 纵向滚动。"""
        w, h = DIAGRAM_NATIVE_SIZE.get(diagram_id, (1600, 480))
        k = min(1.0, float(view_w) / w) if w else 1.0
        return int(w * k), int(h * k), k

    def unlock_diagram(diagram_id):
        """剧情解锁图解；幂等，状态随存档回退。"""
        if diagram_id in store.DIAGRAM_DATA:
            store.diagram_unlocked.add(diagram_id)
            return True
        return False

    def is_diagram_unlocked(diagram_id):
        return diagram_id in getattr(store, "diagram_unlocked", set())

    def unlock_all_diagrams():
        store.diagram_unlocked = set(store.DIAGRAM_DATA.keys())

    def diagram_ids_for_journal():
        return [did for did in ("mansion_1f", "mansion_2f", "dinner_d1", "a3_mephisto_4f", "b1_guillotine", "b2_spare_key", "b3_wig_head_swap", "b4_ash_restore", "seat_c2_funeral") if is_diagram_unlocked(did)]

    def theater_tri_image(key):
        """剧场 `renpy.show` 用的**图像名**（不带扩展名）。

        统一走程序化墨水画 `*_ink`（手账才是图解风 `*_tri.svg`）。
        ⚠️ 2026-10-01 裁定：**不接 AI 厚涂版**，无风格分支；
           查看器直接读 `diagram["image"]`，不再有切换按钮。
        """
        return "diagram_{}_ink".format(key)

    def theater_context_diagram():
        """按当前推理层选择一个已解锁的剧场关联图解。"""
        layer = int(getattr(store, "layer", 0))
        if layer >= 3 and is_diagram_unlocked("mansion_2f"):
            return "mansion_2f"
        if is_diagram_unlocked("dinner_d1"):
            return "dinner_d1"
        if is_diagram_unlocked("mansion_1f"):
            return "mansion_1f"
        return None

    def show_diagram_overlay(diagram_id=None):
        """在对话/推理剧场上方打开图解叠加层。"""
        diagram_id = diagram_id or theater_context_diagram()
        if not diagram_id or not is_diagram_unlocked(diagram_id):
            return False
        store.current_diagram_id = diagram_id
        store.current_diagram_annotation = ""
        store.current_diagram_linked_clues = []
        renpy.show_screen("diagram_viewer", diagram_id, _standalone=True, _tag="diagram_ovl")
        return True

    def open_diagram_from_ui(diagram_id=None):
        """从 UI 按钮打开图解叠加层（手账缩略图/标题、对话 C 键）。

        ⛔ 2026-09-18 v12 教训 + SDK 00action_other.rpy:572 官方文档：Function
        action 返回非 None → 交互停止（宿主屏关闭/宿主对话推进）。show_diagram_overlay
        返回 True/False 不能直接作 action；此包装吞掉返回值，一律 return None。
        """
        show_diagram_overlay(diagram_id)
        return None

    def close_diagram_overlay():
        # 与屏内 ESC/关闭按钮的 Hide("diagram_ovl") 走同一路径：
        # hide_screen 第一参数是 tag（按 tag 解析 layer），不是 screen 名。
        renpy.hide_screen("diagram_ovl")

    def show_diagram(diagram_id):
        """显示指定图解的全屏界面
        
        Args:
            diagram_id: 图解ID（如 'mansion_1f', 'mansion_2f', 'dinner_d1'）
        """
        store.current_diagram_id = diagram_id
        renpy.call_screen("diagram_viewer", diagram_id)
    
    def get_diagram_data(diagram_id):
        """获取图解数据
        
        Args:
            diagram_id: 图解ID
            
        Returns:
            dict: 包含图解元数据和注记数据
        """
        return store.DIAGRAM_DATA.get(diagram_id, {})
    
    def get_visible_annotations(diagram_id):
        """获取当前可见的注记列表
        
        Args:
            diagram_id: 图解ID
            
        Returns:
            list: 可见注记列表
        """
        diagram = get_diagram_data(diagram_id)
        if not diagram:
            return []
        
        annotations = diagram.get("annotations", [])
        visible = []
        for anno in annotations:
            revealed_by = anno.get("revealed_by")
            if revealed_by and not has(revealed_by):
                continue
            visible.append(anno)
        return visible

    # ------------------------------------------------------------------
    # 标注 → 线索跳转（2026-10-01 · P1 增强）
    #   复用手账既有机制：journal_sel_clue 展开详情 + _journal_jump_to_title
    #   按页标题翻页（与追记页跨页联动同型）。
    # ------------------------------------------------------------------
    _DIAGRAM_CLUE_PAGE = {"H": "案件线索", "R": "推理钥匙", "U": "未解之物"}

    def _diagram_visible_linked_clues(cids):
        """Only show clues whose detail can currently be opened in the notebook."""
        if not cids:
            return []
        categories = {store.clue_meta.get(cid, {}).get("category") for cid in cids}
        visible = {
            row["cid"]
            for cat in categories.intersection(_DIAGRAM_CLUE_PAGE)
            for row in clue_rows_by_cat(cat)
            if not row["hidden"]
        }
        return [cid for cid in cids if cid in visible]

    def jump_to_clue_from_diagram(cid):
        """Land on a visible clue, even if an earlier page turn is still active."""
        if not _diagram_visible_linked_clues((cid,)):
            return
        category = store.clue_meta[cid]["category"]
        index = _journal_page_index(_DIAGRAM_CLUE_PAGE[category])
        if index is None:
            return
        _journal_flip_selfheal()
        if store.journal_flipping:
            # The earlier flip already committed its page. Cancel its animation
            # so the new explicit navigation cannot be swallowed by its guard.
            store.journal_flipping = False
            store.journal_target = 0
            store.journal_flip_deadline = 0.0
            store.journal_current = index
        else:
            _journal_jump_to(index)
        store.journal_sel_clue = cid

    def navigate_to_clue_from_diagram(cid, standalone=False):
        """Open the notebook when a standalone diagram has no notebook beneath it."""
        if not _diagram_visible_linked_clues((cid,)):
            return
        jump_to_clue_from_diagram(cid)
        if not standalone:
            return
        if (renpy.get_screen("journal_ovl") is None
                and renpy.get_screen("notebook_3d_screen") is None):
            renpy.show_screen(
                "notebook_3d_screen",
                _standalone=True,
                _open_on_clue=True,
                _tag="journal_ovl",
            )

# ============================================================================
# 图解显示界面
# ============================================================================

screen diagram_viewer(diagram_id, _standalone=False):
    """图解查看器界面
    
    Args:
        diagram_id: 图解ID
    """
    tag diagram_viewer
    zorder 250
    modal True
    
    # 获取图解数据
    $ diagram = get_diagram_data(diagram_id)
    $ title = diagram.get("title", "图解")
    # ⚠️ 2026-10-01 裁定：不接 AI 厚涂版 → 直接读登记的矢量文件，无风格分支
    $ image_name = diagram.get("image", "")
    $ annotations = get_visible_annotations(diagram_id)
    $ legend = diagram.get("legend", [])
    # 自适应：按宽度缩放至视区 1180，让三格图（1600 宽）一次看全；
    # 下方标注坐标必须乘同一 _fit，否则标记与图像错位。
    $ _dw, _dh, _fit = diagram_fit(diagram_id, 1180)
    
    # 背景
    add Solid("#0B0E14")
    
    # 主容器
    frame:
        xalign 0.5
        yalign 0.5
        xsize 1600
        ysize 900
        background "#1E293B"
        padding (20, 20)
        
        vbox:
            spacing 10
            
            # 标题栏
            hbox:
                xfill True
                
                text title:
                    size 32
                    color "#F8FAFC"
                    bold True
                
                # 右侧：仅关闭（2026-10-01 裁定不接 AI 版 → 移除风格切换按钮）
                textbutton "✕ 关闭":
                    xalign 1.0
                    text_size 24
                    text_color "#F8FAFC"
                    text_hover_color "#38BDF8"
                    action (Hide("diagram_ovl") if _standalone else Return())
            
            # 主内容区（图解 + 图例）
            hbox:
                spacing 20
                xfill True
                yfill True
                
                # 图解显示区
                frame:
                    background "#0F172A"
                    padding (10, 10)
                    xsize 1200
                    yfill True
                    
                    viewport:
                        draggable True
                        mousewheel True
                        scrollbars "both"
                        xmaximum 1180
                        ymaximum 820
                        
                        fixed:
                            # 显示图解图像
                            # ⚠️ 不加 xalign/yalign：让 fixed 自然包裹图像、原点与图像左上角重合，
                            #    否则图像在 fixed 内偏移 → 移出可视区，且下方标注的绝对坐标全部错位。
                            if image_name:
                                add image_name:
                                    xsize _dw
                                    ysize _dh
                                
                                # 叠加注记标记
                                for anno in annotations:
                                    $ x = int(anno.get("x", 0) * _fit)
                                    $ y = int(anno.get("y", 0) * _fit)
                                    $ label = anno.get("label", "")
                                    $ _desc = anno.get("description", "")
                                    $ _linked = anno.get("linked_clues", [])
                                    $ anno_type = anno.get("type", "point")
                                    
                                    if anno_type == "point":
                                        # 点标记
                                        button:
                                            xpos x
                                            ypos y
                                            xysize (30, 30)
                                            background Solid("#8B2635")
                                            hover_background "#38BDF8"
                                            action [SetVariable("current_diagram_annotation", _desc),
                                                    SetVariable("current_diagram_linked_clues", _linked)]
                                            tooltip _desc
                                            
                                            text label:
                                                size 14
                                                color "#FFFFFF"
                                                xalign 0.5
                                                yalign 0.5
                                    
                                    elif anno_type == "area":
                                        # 区域标记
                                        $ width = int(anno.get("width", 100) * _fit)
                                        $ height = int(anno.get("height", 100) * _fit)
                                        
                                        button:
                                            xpos x
                                            ypos y
                                            xysize (width, height)
                                            background Solid("#8B263588")
                                            hover_background Solid("#C4A87888")
                                            action [SetVariable("current_diagram_annotation", _desc),
                                                    SetVariable("current_diagram_linked_clues", _linked)]
                                            tooltip _desc
                                            
                                            text label:
                                                size 16
                                                color "#F8FAFC"
                                                xalign 0.5
                                                yalign 0.5
                
                # 图例和说明区
                frame:
                    background "#0F172A"
                    padding (15, 15)
                    xsize 350
                    yfill True
                    
                    viewport:
                        mousewheel True
                        scrollbars "vertical"
                        ymaximum 820
                        
                        vbox:
                            spacing 15
                            
                            # 图例标题
                            text "图例":
                                size 24
                                color "#F8FAFC"
                                bold True
                            
                            # 图例项
                            for item in legend:
                                hbox:
                                    spacing 10
                                    
                                    # 图例符号
                                    frame:
                                        xysize (20, 20)
                                        background item[0]
                                    text item[1]:
                                        size 18
                                        color "#D4C5A9"
                            
                            # 分隔线
                            if legend and annotations:
                                null height 10
                                frame:
                                    xfill True
                                    ysize 1
                                    background "#5F564A"
                                null height 10
                            
                            # 注记说明标题
                            if annotations:
                                text "标注说明":
                                    size 24
                                    color "#F8FAFC"
                                    bold True
                            
                            # 注记详细说明
                            for anno in annotations:
                                $ label = anno.get("label", "")
                                $ desc = anno.get("description", "")
                                
                                if label and desc:
                                    vbox:
                                        spacing 5
                                        
                                        text "[label]":
                                            size 18
                                            color "#F3E2BC"
                                            bold True
                                        
                                        text desc:
                                            size 16
                                            color "#9D8B6F"
                                            xmaximum 310

                            # 当前选中标注（点击图上标注点后更新；
                            # 此前该变量只写不读 → 点击无可见反馈）
                            if current_diagram_annotation:
                                null height 10
                                frame:
                                    xfill True
                                    padding (10, 10)
                                    background "#152033"
                                    vbox:
                                        spacing 6
                                        text current_diagram_annotation:
                                            size 16
                                            color "#38BDF8"
                                            xmaximum 310
                                        # 关联线索跳转（2026-10-01 · P1 增强）
                                        # 点击 → 设 journal_sel_clue + 翻页 + 关闭图解回手账
                                        $ _visible_linked = _diagram_visible_linked_clues(current_diagram_linked_clues)
                                        if _visible_linked:
                                            null height 4
                                            text "关联线索：":
                                                size 14
                                                color "#9D8B6F"
                                            for _cid in _visible_linked:
                                                $ _ctitle = store.clue_meta.get(_cid, {}).get("title", _cid)
                                                textbutton "→ [_ctitle]":
                                                    text_size 14
                                                    text_color "#38BDF8"
                                                    text_hover_color "#F8FAFC"
                                                    action [Function(navigate_to_clue_from_diagram, _cid, _standalone),
                                                            (Hide("diagram_ovl") if _standalone else Return())]
    
    if _standalone:
        key "K_ESCAPE" action Hide("diagram_ovl")
    else:
        key "K_ESCAPE" action Return()


# ============================================================================
# 快捷调用函数
# ============================================================================

label show_mansion_1f:
    # 显示大宅一楼平面图
    $ show_diagram("mansion_1f")
    return

label show_mansion_2f:
    # 显示大宅二楼平面图
    $ show_diagram("mansion_2f")
    return

label show_dinner_seating:
    # 显示晚餐坐席图
    $ show_diagram("dinner_d1")
    return
