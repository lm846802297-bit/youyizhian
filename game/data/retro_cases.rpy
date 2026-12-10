# -*- coding: utf-8 -*-
# ============================================================================
# data/retro_cases.rpy —— RETRO 伪结局推翻：二周目证伪案（4 条）
# ----------------------------------------------------------------------------
# 二周目开场 RETRO 界面逐条检验一周目伪结局的前提。玩法：
#   系统摆出"当初推出该结论的前提 H" + "二周目新拿到的反证"，玩家自己指出哪条前提被污染。
#   证伪一条 → 归因坍缩一层（L2→L3→L4）。选错不解释原因，走一小段错误剧情再回来。
# 铁律：所有 H/R 编号都来自 Flag 主库（data/clues.rpy / 本作真实 R 钥匙），不许编新号。
# 圣经依据：§0.2、§2.1 A.5、附 G（回档=改稿）、H.5 周目×段×链×结局总表。
# ============================================================================
init offset = -10

define RETRO_FALSIFICATIONS = [
    {
        "id": "RF1",
        "week": 2,
        "r_key": "R09",
        "premise_flags": ["H21"],
        "new_evidence": "R09",
        "falsify_question": "一周目你以为「保险柜覆灰均匀＝没人动过＝完美密室」——二周目新拿到的这条，哪一条掀了它？",
        "options": ["H21", "H06", "R09"],
        "answer": "R09",
        "collapse_to_layer": 4,
        "wrong_branch": "d2_retro_wrong_rf1",
    },
    {
        "id": "RF2",
        "week": 2,
        "r_key": "R02",
        "premise_flags": ["H01", "H02"],
        "new_evidence": "H05",
        "falsify_question": "你当初接受「斩首只是为了毁容藏尸」。可这条现场记录，说明斩首根本不是藏——是什么？",
        "options": ["H01", "H02", "H05"],
        "answer": "H05",
        "collapse_to_layer": 3,
        "wrong_branch": "d2_retro_wrong_rf2",
    },
    {
        "id": "RF3",
        "week": 2,
        "r_key": "R03",
        "premise_flags": ["H24"],
        "new_evidence": "H26",
        "falsify_question": "一周目你认定「委托信是伊都亲笔请来侦探的」。可两封信几乎同时送到——这说明什么被污染了？",
        "options": ["H24", "H25", "H26"],
        "answer": "H26",
        "collapse_to_layer": 3,
        "wrong_branch": "d2_retro_wrong_rf3",
    },
    {
        "id": "RF4",
        "week": 2,
        "r_key": "R17",
        "premise_flags": ["H30"],
        "new_evidence": "R10",
        "falsify_question": "你一度把「日纱垂额发、为双胞胎痛哭」当作可怜母亲。二周目回头看，额发后到底藏着什么？",
        "options": ["H30", "H12", "R10"],
        "answer": "R10",
        "collapse_to_layer": 4,
        "wrong_branch": "d2_retro_wrong_rf4",
    },
]

init python:

    def get_retro_case(rf_id):
        """按 id 取一条证伪案。"""
        for c in RETRO_FALSIFICATIONS:
            if c["id"] == rf_id:
                return c
        return None

    def retro_case_text(flag_id):
        """从 Flag 主库取某 H/R 的短文本（供屏上陈列前提/反证）。"""
        try:
            import renpy
            db = renpy.store.CLUES if hasattr(renpy.store, "CLUES") else {}
            if flag_id in db:
                return db[flag_id].get("title", flag_id)
        except Exception:
            pass
        return flag_id
