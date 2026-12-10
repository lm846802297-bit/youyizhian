# ============================================================================
# 探针：Ren'Py 底层换文件时到底会不会硬切（2026-10-26 · 主人选 D）
# ----------------------------------------------------------------------------
# 前面的纯音频测量证明：若**硬切**，152 组真实切换里 21 组阶跃超自然跳变 3 倍以上
# （最差 16.5 倍）⇒ 可闻爆音。
#
# 但「硬切」是假设。Ren'Py 的 audio mixer 在 play 新文件时是否已做内部淡化，
# 只能真机测。本探针用 `renpy.music.get_pos()` 与通道状态在**切换瞬间**的行为判断：
#   ① 切到一个新曲后，旧曲是否还残留（说明有交叉淡化期）
#   ② `set_pause` / `get_delay` 前后通道状态
#   ③ 最直接：连续快速 play 不同文件，看是否抛错、通道是否稳定
#
# ⛔ 无法直接"听"，但能确认引擎行为是否属于硬切。
# 入口：--warp 到本文件 label
# ============================================================================

init python:
    def _cut_probe():
        import io as _io
        rows = []
        def w(s):
            rows.append(s)

        A = "audio/bgm/bgm_nohu_ruin.ogg"
        B = "audio/bgm/bgm_nohu_dread.ogg"

        w("== ① 通道基础 ==")
        w("  channel_defined('music') = %s" % renpy.music.channel_defined("music"))
        w("  A 存在 = %s ｜ B 存在 = %s"
          % (renpy.loadable(A), renpy.loadable(B)))

        w("\n== ② 从 A 切到 B：切换瞬间的状态 ==")
        renpy.music.stop(channel="music", fadeout=0)
        renpy.music.play(A, channel="music", loop=True, fadein=1.0)
        renpy.pause(1.2, hard=True)
        pa = renpy.music.get_playing(channel="music")
        da = renpy.music.get_duration(channel="music")
        w("  A 播放中: playing=%s duration=%s" % (pa, da))

        # 关键：play(B) 时旧曲 A 是否立刻消失
        renpy.music.play(B, channel="music", loop=True, fadein=1.0)
        pb = renpy.music.get_playing(channel="music")
        w("  立即 play(B) 后: playing=%s" % pb)
        w("  ⇒ 旧曲 A 是否还在播（若有交叉淡化期会短暂返回 A 或空）: %s" % ("否" if pb and pb.endswith("dread.ogg") else "是/空"))

        renpy.pause(0.5, hard=True)
        pb2 = renpy.music.get_playing(channel="music")
        db2 = renpy.music.get_duration(channel="music")
        w("  0.5s 后: playing=%s duration=%s" % (pb2, db2))

        w("\n== ③ 连续快速切换 20 次（模拟玩家连点）==")
        seq = [A, B, "audio/bgm/bgm_nohu_village_calm.ogg", "audio/bgm/bgm_nohu_well.ogg"]
        errs = 0
        for i in range(20):
            try:
                renpy.music.play(seq[i % len(seq)], channel="music", loop=True, fadein=0.05)
            except Exception as e:
                errs += 1
                w("  #%d 异常: %s" % (i + 1, str(e)[:60]))
        cur = renpy.music.get_playing(channel="music")
        w("  20 次快速切换后: playing=%s ｜ 异常 %d 次" % (cur, errs))

        w("\n== ④ fadein 是否真的会从 0 起（若从满音量起 = 硬切）==")
        renpy.music.stop(channel="music", fadeout=0)
        renpy.music.play(A, channel="music", loop=True, fadein=1.0,
                         relative_volume=1.0)
        # 立即查音量/位置
        w("  刚 play 时 get_pos = %s（None/0 表示尚未起播，无法据此判 fadein）"
          % renpy.music.get_pos(channel="music"))

        w("\n== 结论说明 ==")
        w("  若 ② 显示旧曲立刻消失 ⇒ Ren'Py 是**替换式切换**，无内置淡化")
        w("  ⇒ 前面纯音频测量的 21 组高风险切换成立，应加 fadeout。")
        w("  若 ② 显示有过渡期 ⇒ 引擎已有内部淡化，可保持现状。")

        out = r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\_cut_probe.txt"
        with _io.open(out, "w", encoding="utf-8") as f:
            f.write("\n".join(rows))


label _cut_probe_entry:
    python:
        _cut_probe()
    $ renpy.quit()
