# ============================================================================
# systems/audio_vs_text.rpy —— 同一场景的「声音版 vs 文字版」细节差异
# ----------------------------------------------------------------------------
# 逆向实装（谱系总表 §六 补 A · 弟切草「音声小说：声音＋文字双轨恐怖」）
# 主人 2026-11-05 裁定「两项都做（弟切草先）」。
#
# ★ 弟切草的核心（报告原文）：
#   「同一段剧情，你读到的和听到的是**两套信息**。」
#
# ★ 本作的落点（取证，⛔ 非凭空设计）：
#   ① 听觉版＝`systems/audio_reasoning.rpy` 的 `night_of_murder` 场景
#      （凌晨 2:00–3:30，4 条 cue：脚步声上楼／隔门对话／玻璃破碎／钟声三响）
#      挂点 `script/d7_church.rpy:591`（既有）。
#   ② 文字版＝**玩家自己的记录**，`script/cognitive_filter_intro.rpy:17`：
#         "第一日凌晨三点。我写着：那时我睡了。"
#      —— 同一个时段，记录里只有「那时我睡了」六个字。
#   ⇒ 剧本本来就埋了这个对照，本文件只是把它**显式摆出来**。
#
# ⛔ 四条纪律：
#   ① ⛔ 不新增事实（C7）：两侧内容全部取自现役数据（AUDIO_SCENES 的 description
#      ＋ 剧本原文），⛔ 不发明第五个声音、⛔ 不发明记录里的新句子
#   ② ⛔ 不给裁定（C17）：只说"记录里没有"，⛔ 不说"所以你记错了/有人删了"
#   ③ ⛔ 不计数（C3）：⛔ 无「共 N 处差异／发现 N 项」
#   ④ ⛔ 不投手帐、不挂钩 R 钥匙（K-7）：纯展示段，零存档副作用
# ============================================================================
init offset = -8


# ============================================================================
# 数据：文字记录 vs 听觉版的差异表
# ----------------------------------------------------------------------------
# 每行 = 听觉版里**确实出现**的一件事，以及**玩家记录里对应写了什么**。
#   heard      听觉版现象（⛔ 逐字取自 AUDIO_SCENES 的 description，不重写）
#   recorded   玩家记录里的写法（⛔ 本作只有一句：那时我睡了）
#   gap        呈现给玩家的**事实陈述**（⛔ 只陈述"有没有"，⛔ 不解释为什么）
# ⛔ 本表固定、无随机（总方针④ 可追溯）
# ============================================================================
define AUDIO_TEXT_GAPS = {
    "night_of_murder": {
        "text_side": "（第一日凌晨三点。我写着：那时我睡了。）",
        "text_source": "cognitive_filter_intro.rpy:17",
        "rows": [
            {
                "heard": "楼梯上传来缓慢的脚步声，从一楼上到二楼",
                "recorded_present": False,
                "gap": "（我的记录里，没有脚步声。）",
            },
            {
                "heard": "隔着门听到半截对话：「……你真的要这么做？」",
                "recorded_present": False,
                "gap": "（我的记录里，没有那句话。）",
            },
            {
                "heard": "一声清脆的玻璃破碎声",
                "recorded_present": False,
                "gap": "（我的记录里，没有碎东西。）",
            },
            {
                "heard": "钟楼敲响了三下——凌晨3点整",
                "recorded_present": True,
                "gap": "（只有这一件，我记下了：三点。）",
            },
        ],
        # 收束：⛔ 只陈述对照结果，⛔ 不给"你记错了"之类的裁定
        "close": "（同一个夜里，我听见的，比我写下的多。）",
    },
}


# ============================================================================
# 函数
# ----------------------------------------------------------------------------
init python:
    def avt_cfg(scene_id):
        """取该场景的文字/听觉对照配置（无则 None）。"""
        return AUDIO_TEXT_GAPS.get(scene_id)

    def avt_rows(scene_id):
        """逐行差异（供剧本遍历）。"""
        cfg = AUDIO_TEXT_GAPS.get(scene_id) or {}
        return cfg.get("rows", [])

    def avt_text_side(scene_id):
        """文字版：玩家记录里怎么写的。"""
        cfg = AUDIO_TEXT_GAPS.get(scene_id) or {}
        return cfg.get("text_side", "")

    def avt_gap_line(scene_id, idx):
        """第 idx 行的差异陈述（⛔ 只陈述有没有，⛔ 不解释为什么）。"""
        rows = (AUDIO_TEXT_GAPS.get(scene_id) or {}).get("rows", [])
        if 0 <= idx < len(rows):
            return rows[idx].get("gap", "")
        return ""

    def avt_close_line(scene_id):
        """收束句（⛔ 不给裁定）。"""
        cfg = AUDIO_TEXT_GAPS.get(scene_id) or {}
        return cfg.get("close", "")

    def avt_recorded_only_count(scene_id):
        """⚠️ **仅供探针断言用**，⛔ 绝不上屏（零分母铁律）。
        返回「记录里确实记下的」条数。"""
        rows = (AUDIO_TEXT_GAPS.get(scene_id) or {}).get("rows", [])
        return sum(1 for r in rows if r.get("recorded_present"))
