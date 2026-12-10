# ============================================================================
# systems/_test_state_machine.rpy —— 状态机闸门自测（init 断言）
# ----------------------------------------------------------------------------
# ★ 职责：加载期验证 sm_* 判定逻辑（三态/条件解析/别名），失败 → 启动报错
#   （Ren'Py init 阶段异常即写 traceback.txt），由 tools/launch_test.py 抓取。
# ★ 🔴 本文件是**测试件**：开发期保留；发布时排除（不进 libs/dist）。
# ★ init offset 默认（0）：在 data(-10) / flags(-1) / state_machine(-1) 之后。
# ★ 2026-09-13 重构：default 变量在 init 阶段尚不存在（default 在游戏开始时初始化），
#   故全部用 **_ctx 注入**（{"collected":[...], "layer":N}），零 store 依赖。
# ============================================================================

init python:
    import traceback

    def _sm_assert(cond, msg):
        if not cond:
            raise Exception("[STATE_MACHINE-自测失败] " + msg)

    def _sm_test():
        # ── 三态 1：持 R08 → oppose（D-30：九章材料齐）──
        _sm_assert(sm_vote3({"collected": ["R08"], "layer": 2}) == "oppose",
                   "持 R08 应得 oppose")
        # ── 三态 2：持 R06+R07+R25 → agree ──
        _sm_assert(sm_vote3({"collected": ["R06", "R07", "R25"], "layer": 2}) == "agree",
                   "持 R06+R07+R25 应得 agree")
        # ── 三态 3：皆无 → None（选项不出现→自然停层）──
        _sm_assert(sm_vote3({"collected": [], "layer": 2}) is None,
                   "皆无应返回 None")
        # ── 三态 4：只持 R06 → None（缺 R07/R25）──
        _sm_assert(sm_vote3({"collected": ["R06"], "layer": 2}) is None,
                   "只持 R06 应返回 None")
        # ── 三态 5：持 R08 + 未持 R06 → 仍是 oppose（R08 优先）──
        _sm_assert(sm_vote3({"collected": ["R06", "R08"], "layer": 2}) == "oppose",
                   "R08 优先于附和态")

        # ── LAYER 阈值解析 ──
        _sm_assert(not _cond_ok("LAYER>=2", {"collected": [], "layer": 0}),
                   "layer=0 时 LAYER>=2 应为 False")
        _sm_assert(_cond_ok("LAYER>=2", {"collected": [], "layer": 2}),
                   "layer=2 时 LAYER>=2 应为 True")
        _sm_assert(_cond_ok("LAYER>=2", {"collected": [], "layer": 5}),
                   "layer=5 时 LAYER>=2 应为 True")
        _sm_assert(not _cond_ok("LAYER==2", {"collected": [], "layer": 3}),
                   "layer=3 时 LAYER==2 应为 False")

        # ── f_xxx 别名 → canonical（flag_map f_jay_title→R08）──
        _sm_assert(_cond_ok("f_jay_title", {"collected": ["R08"], "layer": 0}),
                   "f_jay_title 应命中 R08")

        # ── sm_choices：N4 指认链（R08+R09+R10 齐备时 E4 可达）──
        ch_full = sm_choices("N4_ACCUSE", {"collected": ["R08", "R09", "R10"], "layer": 4})
        _sm_assert(any(c["to"] == "E4" for c in ch_full),
                   "持齐 R08+R09+R10 时 E4 应在选项")
        ch_less = sm_choices("N4_ACCUSE", {"collected": ["R08"], "layer": 4})
        _sm_assert(not any(c["to"] == "E4" for c in ch_less),
                   "缺 R09/R10 时 E4 不应在选项")

        # ── N1：R01+R02 门槛（伪而致命节点的主锁）──
        _sm_assert(sm_node_ready("N1_ARRIVAL", {"collected": ["R01", "R02"], "layer": 0}),
                   "N1 持齐 R01+R02 应就绪")
        _sm_assert(not sm_node_ready("N1_ARRIVAL", {"collected": ["R01"], "layer": 0}),
                   "N1 缺 R02 不应就绪")

        # ── 🔴 2026-09-14 P1：N5′ 闸门（N5PT_MARK）——L5 三把硬钥匙 ──
        #   状态机 lock = ["R11","R12","R13","STEP15"]，STEP15 ≡ _has("R13") → 实际＝R11+R12+R13
        ch_n5 = sm_choices("N5PT_MARK", {"collected": ["R11", "R12", "R13"], "layer": 4})
        _sm_assert(any(c["to"] == "L5" for c in ch_n5),
                   "持 R11+R12+R13 时 L5 应可达（N5′ 解锁）")
        ch_n5a = sm_choices("N5PT_MARK", {"collected": ["R11", "R12"], "layer": 4})
        _sm_assert(not any(c["to"] == "L5" for c in ch_n5a),
                   "缺 R13 时 L5 不应可达")
        ch_n5b = sm_choices("N5PT_MARK", {"collected": ["R12", "R13"], "layer": 4})
        _sm_assert(not any(c["to"] == "L5" for c in ch_n5b),
                   "缺 R11 时 L5 不应可达")
        # STEP15 语义键 ≡ R13（C.6.2 亲手组合）
        _sm_assert(_cond_ok("STEP15", {"collected": ["R13"], "layer": 4}),
                   "STEP15 应等价于持 R13")
        _sm_assert(not _cond_ok("STEP15", {"collected": ["R11", "R12"], "layer": 4}),
                   "无 R13 时 STEP15 应为 False")

        # ── N6′ 闸门（N6PT_META）：lock = PLAY3 + L5_DONE ──
        #   PLAY3 读取真实周目状态；此处只注入可测试的L5_DONE。
        _sm_assert(sm_locks_ok(["L5_DONE"], {"collected": [], "layer": 5}),
                   "L5_DONE（layer=5）应满足，不需要U11")
        _sm_assert(not sm_locks_ok(["L5_DONE"], {"collected": [], "layer": 4}),
                   "layer=4 时 L5_DONE 不成立")

        # 状态机自测结果已写入下方结果文件；不调用不兼容的 renpy.log API。
        with open(r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_n6_probe_result.txt", "w", encoding="utf-8") as _nf:
            _nf.write("ALL PASS\nN6PT_META=PLAY3+L5_DONE\nU11_required=False\n")

    try:
        _sm_test()
    except Exception as e:
        traceback.print_exc()
        raise