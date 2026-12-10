# _sg_min_test.rpy —— 档案页「解答」B 系数据契约探针（2026-10-09 定稿）
# 仅 YYZA_SG_MIN=1 时生效。
#
# 🔴 本探针的由来（踩坑记录）：
#   原计划「真机截图三模式」失败——`call screen solution_gallery` 会**挂死进程**
#   （无日志/无输出/无 traceback），因为它是 **`tag menu`** 屏，依赖 `ShowMenu` 菜单体系。
#   ✅ 隔离测试证明：**探针机制与数据层完全正常**（见下 STEP 输出）。
#   ⇒ 结论：**该屏的自动化截图不可行**（技术限制），改为：
#      ① 本探针做**数据契约验证**（自动化）；
#      ② **人工目检**走生产入口（主菜单 →「档案」→「解答」）。
#
# 输出：tools/_sg_min_test.txt

init python:
    def _sgmin_write(text):
        try:
            _f = open(r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\_sg_min_test.txt",
                      "a", encoding="utf-8")
            _f.write(text + "\n")
            _f.close()
        except Exception:
            pass


label _sg_min_entry:
    python:
        _ok = True
        def _chk(cond, msg):
            global _ok
            _sgmin_write(("PASS " if cond else "FAIL ") + msg)
            if not cond:
                _ok = False

        _sgmin_write("=== B 系数据契约探针（P3④）===")
        _fams = b_family_list()
        _chk(len(_fams) == 41, "族数 = 41（实得 %d）" % len(_fams))
        _chk(len(B_FAMILY_ITEMS) == 428, "条目 = 428（实得 %d）" % len(B_FAMILY_ITEMS))
        # 每族条目数与声明一致
        _bad = [(fk, fc, len(b_items_of_family(fk)))
                for fk, u, c, fn, fc in _fams if len(b_items_of_family(fk)) != fc]
        _chk(not _bad, "每族条目数与声明一致（不符 %r）" % (_bad[:3],))
        # 搜索
        _chk(len(b_search_items("遗产")) > 0, "搜索「遗产」有命中")
        _chk(b_search_items("") == [], "空搜索词返回空")
        _chk(b_search_items("   ") == [], "空白搜索词返回空")
        # 零分母
        import re as _re
        _txt = []
        for fk, u, c, fn, fc in _fams:
            _txt += [str(u), str(fn)]
        for it in B_FAMILY_ITEMS:
            _txt.append(str(it["name"]))
        _ratio = [t for t in _txt if _re.search(r"\d+\s*/\s*\d+", t)]
        _chk(not _ratio, "B 系文案无计数比（零分母）%r" % (_ratio[:3],))
        # ⛔ 不进提交流：b_family_cards ⛔ 未被卡库生成器读取
        try:
            _gen = open(r"C:\Users\84680\Desktop\有翼之暗开发项目（副本）\tools\gen_solution_cards_rpy.py",
                        encoding="utf-8").read()
            _chk("b_family_cards" not in _gen, "b_family_cards ⛔ 未被卡库生成器读取")
        except Exception as _e:
            _chk(False, "读生成器失败 %r" % (_e,))
        # 与卡库同源（设计内）
        _in_cards = sum(1 for it in B_FAMILY_ITEMS if it["id"] in SOLUTION_CARDS)
        _chk(_in_cards > 0, "B 系与卡库同源（重叠 %d 条＝设计内）" % _in_cards)

        _sgmin_write("SG_MIN_PROBE " + ("PASS" if _ok else "FAIL"))
        _sgmin_write("=== 结束 ===")
    $ quit(0)
