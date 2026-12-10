# -*- coding: utf-8 -*-
# data/estate_scene.rpy —— 苍鸦城馆内「地点场景」数据（探索玩法 · 第 5 件套）
# ----------------------------------------------------------------------------
# 出处：主人 m00001「建议把探索做成跟鸦一样，有地图，有图标，点图标到场景后显示
#       bg，再显示在场的人物立绘，点击人物立绘可以和人物对话」⇒ 本文件是该改造的
#       **数据层**（形态层在 `screens/estate_scene_screen.rpy`，规则层在
#       `systems/estate_scene.rpy`，⛔ 三处各司其职、不互相抄数据）。
#
# 🔴 单一事实源（判据 35lz：A 写 B 读的双事实源必须有对账门禁）：
#   · **哪张底图** ⇒ 本文件 `ESTATE_SCENE_BG`（地点 id → BG 名）。二周目园囿三点的
#     异变底图**不另写一份**，统一走 `systems/week.rpy:get_week2_bg()`（同源）。
#   · **谁在场** ⇒ ⛔ 本文件不登记第二份日程：在场者＝`data/estate_cast.rpy` 的
#     `ESTATE_CAST` 按（当前日, 地点）投影（`systems/estate_scene.rpy:estate_cast_present`）。
#     ⇒ 加一条遭遇＝立绘自动跟着出现，⛔ 不用再改这里。
#   · **哪张立绘** ⇒ 本文件 `ESTATE_CAST_SPR`（who → 已声明的 `image spr_*` 名）。
#     只收**确认有 PNG 透明底立绘**的角色：宫古（miyako）零立绘 ⇒ 不登记，屏上跳过。
#   · **没话说时说什么** ⇒ 本文件 `ESTATE_CAST_IDLE`（每人 1–2 句**旁白级**现象）。
#
# ⛔ 现象层纪律（宪法 C1／C7）：
#   · idle 只写「看得见的样子」，⛔ 不下结论、⛔ 不暗示谁做了什么、⛔ 不投放线索、
#     ⛔ 不写「他在等你／他有话要说」这类机制话术（那是调度层的事，⛔ 不入台词）。
#   · ⛔ 零分母：玩家面 ⛔ 不出现「共 N 人／还差 N 条」。
#   · 立绘登场 ⛔ 不播 head/tail 台词（那属于点击后播的遭遇本身），本层只负责「站在那里」。
# ----------------------------------------------------------------------------

init offset = -1

# ------------------------------------------------------------------
# ESTATE_SCENE_BG —— 地点 → 底图（玩家面看到的「到这儿了」）
#   取值都在 `images_bg.rpy` 已注册（Ren'Py `image` 声明），⛔ 不写文件路径。
#   ⚠️ 二周目异变（温室／蔷薇园／鸦舍塔）不在此表内写两套：走 `get_week2_bg()`。
# ------------------------------------------------------------------

define ESTATE_SCENE_BG = {
    "hall":         "bg_hall",
    "corridor":     "bg_corridor2f_night",
    "portrait_hall": "bg_portrait_gallery_night_56b",
    "ito_room":     "bg_ito_room",
    "arima_room":   "bg_arima_room",
    "hisae_room":   "bg_hisae_room",
    "chapel":       "bg_chapel_day",
    "storage_room": "bg_attic_storage",
    "ossuary":      "bg_ossuary",
    "hellgate":     "bg_hell_gate_exterior",
    "rose_pergola": "bg_rose_pergola",
    "greenhouse":   "bg_greenhouse",
    "raven_tower":  "bg_raven_tower",
    "lakeboat":     "bg_lake_day",
}

# ------------------------------------------------------------------
# ESTATE_CAST_SPR —— who → 立绘（png 透明底；`images_spr_png.rpy` 已声明）
#   选图原则：**站姿／基准像**（⛔ 剧情特写），免得在场景里摆出与当下剧情无关的表情动作。
#   ⚠️ 立绘高约 1400px，⛔ 直接 show 会超出 1080 屏 ⇒ 屏内一律经 `spr_fit_alpha()`
#      （`images_spr_png.rpy:288`，按 `_SPR_SIZE` 等比缩到指定高）。
#   ⚠️ hisae 是 `hiasa` 的别名（`data/characters.rpy:65`）⇒ 立绘前缀是 `spr_hiasa_*`。
# ------------------------------------------------------------------

define ESTATE_CAST_SPR = {
    "hisae":     "spr_hiasa_01",      # 走廊恭立（家政妇基准站姿）
    "yamabe":    "spr_yamabe_01",     # 后门搓帽
    "tsujimura": "spr_tsujimura_01",  # 门厅记事本
    "shizuma":   "spr_shizuma_04",    # 房间内踱步
    "marie":     "spr_marie_01",      # 单人基准_居中低发髻抱福尔摩斯
    "kanae":     "spr_kanae_01",      # 单人基准_侧发髻持扑克牌
    "kisarazu":  "spr_kisarazu_01",   # 名侦探基准（挑绷子红线／帽子）
    "makkato":   "spr_makkato_01",    # 麦卡托基准（高筒礼帽／黑斗篷）
    "horii":     "spr_horii_01",      # 堀井基准（灰色西装／笔记本）
    "miyako":    "spr_miyako_01",     # 宫古·伙房女佣端托盘（2026-10-23 批 A 新出）
}

# ------------------------------------------------------------------
# ESTATE_CAST_IDLE —— 在场但「此刻没有对得上的遭遇」时，点立绘听到的一句
#   纪律：**只有现象**（动作／姿态／环境），⛔ 不含任何剧情信息、⛔ 不含判定、⛔ 不含机制词。
#   取用＝`systems/estate_scene.rpy:estate_cast_idle_line()`（随机取一句；同一条重复点
#   不会每次都一样，但⛔ 不记账、⛔ 不影响任何判定）。
# ------------------------------------------------------------------

define ESTATE_CAST_IDLE = {
    "hisae": [
        "（日纱把手拢在围裙前，微微低下头。）",
        "（日纱看了我一眼，又去看窗外的天色。）",
    ],
    "yamabe": [
        "（山部搓着手里的帽子，朝我笑了一下。）",
        "（山部往墙根挪了挪，给我让出路来。）",
    ],
    "tsujimura": [
        "（辻村合上记事本，指节在封皮上敲了两下。）",
        "（辻村警部盯着脚下的那块地毯。）",
    ],
    "shizuma": [
        "（静马倚在门边，没出声。）",
        "（静马把烟按灭在窗台上，转身走了半步。）",
    ],
    "marie": [
        "（万里绘抱着书，抬眼看我。）",
        "（万里绘把书页按平，没有抬头。）",
    ],
    "kanae": [
        "（加奈绘把扑克牌收进袖口，歪头看我。）",
        "（加奈绘踩着地毯的边线过来，又退回去。）",
    ],
    "kisarazu": [
        "（木更津把帽子摘下来，又戴了回去。）",
        "（木更津两手之间缠着红线，没有抬头。）",
    ],
    "makkato": [
        "（麦卡托拄着棒状拐杖，用杖尖点着地毯。）",
        "（麦卡托把大礼帽的帽檐往上顶了顶。）",
    ],
    "horii": [
        "（堀井刑警把笔记本合上，夹回腋下。）",
        "（堀井刑警靠着墙，冷冷地看着我。）",
    ],
    "miyako": [
        "（宫古把托盘换了只手，垂着眼没作声。）",
        "（宫古往墙边让了让，端着托盘等在那里。）",
    ],
}
