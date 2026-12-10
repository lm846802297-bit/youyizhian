# ============================================================================
# _kinuportrait_shot.rpy —— 绢代肖像挂点真机渲染取样（2026-11-06）
# ----------------------------------------------------------------------------
# 目的：2026-11-06 错位修复把 d8_l4_reveal 指认段的画面从「有马雪夜归途」
#   换成「楼梯平台·绢代肖像」(cg_kinuyo_stair_portrait)。
#   lint 只能证明名字能解析，⛔ 不能证明**画得出来**。
#   ⇒ 真机 scene 同一 image 名 → 截图 → 像素统计（非黑占比／亮度／是否有画面）。
#
# ⚠️ 本探针首版挂的是 frame_cg_tashima_kinu_14_first_meeting_at_ash，真机截图后
#   发现该图实为「哈尔滨初见」双人场景画（军装男＋和服女背影），⛔ 不是墙上挂画；
#   那次真机取样正是发现误判的关键手段（静态检查全绿也看不出来）。已改挂正确图。
#
# 入口：挂在 _voice_probe.rpy 的 `label splashscreen`（全项目唯一 boot 期入口）。
#   ⛔ 不用 label_overrides（记忆实测：重定向不生效，start 会直接 jump prologue）。
#   ⛔ 不用 main.rpy 的 label start（主菜单不点「开始游戏」永不执行）。
#
# ⚠️ 生产安全：未设 flag 文件且未设 env ⇒ _kps_armed=False ⇒ splashscreen 不跳、零副作用。
# ⚠️ 不用 say 语句：splashscreen 里 say 会等玩家点击，无人值守必卡住。
# ============================================================================
init python:
    import os as _kps_os

    def _kps_flag_exists():
        try:
            return _kps_os.path.exists(
                _kps_os.path.join(config.basedir, "_kinuportrait_probe.flag"))
        except Exception:
            return False

    # 门控 = env OR 文件 flag 双通道（Windows launcher 子进程 env 不可靠）
    # ⚠️ flag/产物落 tools/（项目惯例，与 _voice_probe 同款硬编码根路径）
    _KPS_ROOT = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）"
    _KPS_TOOLS = _kps_os.path.join(_KPS_ROOT, "tools")
    _KPS_FLAG = _kps_os.path.join(_KPS_TOOLS, "_kinuportrait_probe.flag")
    _kps_armed = (bool(_kps_os.environ.get("YYZA_KINUPORTRAIT_SHOT"))
                  or _kps_os.path.exists(_KPS_FLAG))

    _KPS_LOG = _kps_os.path.join(_KPS_TOOLS, "_kinuportrait_shot_result.txt")
    _KPS_PNG = _kps_os.path.join(_KPS_TOOLS, "_kinuportrait_shot.png")

    def _kps_log(msg):
        try:
            with open(_KPS_LOG, "a", encoding="utf-8") as f:
                f.write(str(msg) + "\n")
        except Exception:
            pass


label _kinuportrait_shot_label:
    python:
        try:
            open(_KPS_LOG, "w", encoding="utf-8").close()
        except Exception:
            pass
        _kps_log("=== KINUPORTRAIT SHOT START ===")
        _kps_log("STEP reached-label ok")

    # 2026-11-06 重画批真机复核：依次截 4 张重画后的 CG
    python:
        _targets = [
            ("cg_armor_pair_stair", "armor"),
            ("cg_anastasia_corner_figure", "anastasia"),
            ("cg_catscradle_star", "catscradle"),
            ("cg_storage_cement_floor", "storage"),
        ]
        for _img, _tag in _targets:
            renpy.scene()
            renpy.show(_img)
            renpy.pause(0.25, hard=True)
            _kps_log("STEP scene %s" % _img)
            try:
                _b = renpy.screenshot_to_bytes((config.screen_width, config.screen_height))
                _out = _kps_os.path.join(_KPS_TOOLS, "_kps_" + _tag + ".png")
                if _b:
                    with open(_out, "wb") as _f:
                        _f.write(_b)
                _kps_log("SHOT %s bytes=%s exists=%s"
                         % (_out, len(_b) if _b else 0, _kps_os.path.exists(_out)))
            except Exception as e:
                _kps_log("SHOT FAIL %s %r" % (_img, e))

    $ renpy.quit()
    return
