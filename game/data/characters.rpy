# ============================================================================
# data/characters.rpy —— 角色对象定义（23 个 Character() 定义）
# ----------------------------------------------------------------------------
# ★ 计数：23 个 Character() 定义 = 1 旁白（narrator）+ 1 画外音（kagetsu_vo，无名字·密庄专用）+ 21 有名角色；
#   20 个独立对象（含 2 别名 kazuki→kozuki / hisae→hiasa；narrator 不计入有名角色）。
# ★ 单一事实源：角色码以 design/art-bible/资产规格与命名规范.md §5 为准；
#   who_color 以 design/art-bible/v3.7_名牌色卡权威_20260914.md §1 为准（唯一权威）。
# ★ 剧本请使用这里的变量名（= 角色码），勿在 chXX 里重复 define（会冲突）。
# ★ who_color 21 人全覆盖（v3.7 色卡）；narrator 无名无名牌，不加色。
# ★ 别名行（define x = y）不加 who_color——指向同一 Character 对象，自动继承。
# ★ 玩家操作香月（第一人称）；香月的内心为叙述行（无说话人），走 narrator。
# ★ narrator 在本文件显式定义（what_style="narration"），见下方 ★ narrator 段。
# ============================================================================
init offset = -5

## ── 2026-09-14 P1-5：角色打字速度（cps）分档 ─────────────────────────────
## 全局基准 28 cps（gui.rpy config.default_text_cps / options.rpy preferences.text_cps）。
## 角色 cps 覆盖全局，按辈分/性格分三档：
##   慢档 what_slow_cps=20：年迈/迟缓/凝重（多侍摩、畝傍、椎月、日纱、麦卡托）
##   基准 28 cps：默认，不显式设置（香月、木更津、刑警群、旁白等）
##   快档 what_slow_cps=42：年轻/急促/情绪（静马、双胞胎、雾绘、伊都、堀井）
## 数值可在实测后微调；角色情绪极端时剧本可用 {cps=..} 行内临时覆盖。

## ── ★ narrator（旁白）────────────────────────────────────────────────────
## Ren'Py 8.5 内建 narrator = Character(None, kind=adv, what_style='say_thought')，
## what_style 经 character.py:1119-1133 前缀切分写入 what_args["style"]，再由
## slast.py:985 `keywords.update(...)` 覆盖 say screen 内联的 `style`——所以
## 在 screens.rpy 里写 `if who is None: style "narration"` **永远不生效**。
## 正确做法：改 narrator 的 what_style。kind 省略时自动取 renpy.store.adv（同内建）。
## 本定义在 init -5 生效，早于内建 init 1400 的 `if not hasattr(store,'narrator')`，
## 故内建不会覆盖回 _narrator。
define narrator = Character(None, what_style="narration")

## esc_meta_hooks.rpy 二周目隐藏独白用的旁白说话人（2026-10-04 lint 补齐：
## 此前 `narrate "..."` 的 who 从未定义 → 二周目走到 epilogue:989 会崩）。
## 与 narrator 同渲染（无名字/叙述样式），仅补名字解析，不改任何显示。
define narrate = Character(None, what_style="narration")

## 真香月画外音（无名字 / 无头像 / 纯字幕 · 改编方案 §3.1；不沿用 F.7 交互记号）
## 2026-09-16 迁自 epilogue.rpy（P3-③）；密庄篇专用，无 who_color（无名无名牌）
define kagetsu_vo = Character(None, what_color="#555555")

## ── 命名与配色对齐说明（重要）──────────────────────────────────────────
## ★ 单一事实源＝design/art-bible/美术圣经_有翼之暗.md §5.1（角色码）
##   ＋ design/art-bible/v3.7_名牌色卡权威_20260914.md §1（who_color，唯一权威）。
## ★ 主名＝art-bible 角色码（kozuki / hiasa …）；ch01 正剧实际使用的 kazuki / hisae
##   作为**别名**保留（指向同一 Character 对象，ch01 文本无需改）。
##   → 日后若 design-strategist 把正剧统一到 art-bible 角色码，删掉两行别名即可。
## ★ who_color 21 人全覆盖（v3.7 §1.5 色卡），别名行与 narrator 不加色。
define kozuki      = Character("香月实朝",   who_color="#A67B48", namebox_style="namebox_kozuki")   # 驼金     🟢 主色
define kazuki      = kozuki                                           # ch01 用名（别名）
define kisarazu    = Character("木更津悠也", who_color="#5A7BA8", namebox_style="namebox_kisarazu")   # 侦探蓝   🟢 主色
define kisarazu_phone = Character("木更津悠也", who_color="#5A7BA8", namebox_style="namebox_kisarazu", what_color="#aebdd0", what_prefix="〔電話〕——")   # 電話版 P-B（2026-09-15 拍板）：名牌保持角色蓝不动，只追加正文冷灰＋前缀；无 UI 改动、无名牌换行风险。用途＝直接电话对话段（城崎电话伏笔等）
define makkato     = Character("麦卡托鲇",   who_color="#E8E8E8", namebox_style="namebox_makkato", what_slow_cps=20)   # 雪白 🟢 主色【慢档·沉稳】

define ito         = Character("今镜伊都",   who_color="#5A8098", namebox_style="namebox_ito", what_slow_cps=42)   # 青蓝 🔵 次组【快档·急促】
define arima       = Character("今镜有马",   who_color="#8A6B3D", namebox_style="namebox_arima")   # 马厩深褐 🔵 次组
define unebi       = Character("今镜畝傍",   who_color="#B8A890", namebox_style="namebox_unebi", what_slow_cps=20)   # 微光灰 ⚪ 中性【慢档·年迈】
define sugihiko    = Character("今镜菅彦",   who_color="#A8A0A8", namebox_style="namebox_sugihiko")   # 银灰     ⚪ 中性
define shizuma     = Character("今镜静马",   who_color="#8A6A55", namebox_style="namebox_shizuma", what_slow_cps=42)   # 少年褐 🔵 次组【快档·少年】
define mitsue      = Character("今镜雾绘",   who_color="#F5F0E8", namebox_style="namebox_mitsue", what_slow_cps=42)   # 祭品白 🟢 主色【快档·情绪】
define yugao       = Character("今镜夕颜",   who_color="#8A7080", namebox_style="namebox_yugao")   # 深紫     🟢 主色
define shiizuki    = Character("今镜椎月",   who_color="#8A8078", namebox_style="namebox_shiizuki", what_slow_cps=20)   # 褪色褐 ⚪ 中性【慢档·年迈】
define hiasa       = Character("日纱",       who_color="#5A4A3A", namebox_style="namebox_hiasa", what_slow_cps=20)   # 家政灰褐 ⚪ 中性【慢档·沉稳】（art-bible §5.1；表里对照绢代）
define hisae       = hiasa                                            # ch01 用名（别名）
define kinuyo      = Character("绢代",       who_color="#B5466B", namebox_style="namebox_kinuyo")   # 酒红     🔵 次组（art-bible §5.1 特例：里＝绢代真容）
define tashima     = Character("今镜多侍摩", who_color="#A09878", namebox_style="namebox_tashima", what_slow_cps=20)   # 枯草灰 🔵 次组【慢档·年迈】
define marie       = Character("今镜万里绘", who_color="#E8B8C0", namebox_style="namebox_marie", what_slow_cps=42)   # 淡粉 🔵 次组【快档·少女】（双胞胎·姐）
define kanae       = Character("今镜加奈绘", who_color="#E8B8C0", namebox_style="namebox_kanae", what_slow_cps=42)   # 淡粉 🔵 次组【快档·少女】（双胞胎·妹）
define tsujimura   = Character("辻村警部",   who_color="#B08858", namebox_style="namebox_tsujimura")   # 卡其沙   ⚪ 中性
define horii       = Character("堀井刑警",   who_color="#6E7A92", namebox_style="namebox_horii", what_slow_cps=42)   # 冷钢灰 ⚪ 中性【快档·急躁】
define nakamori    = Character("中森刑警",   who_color="#C09888", namebox_style="namebox_nakamori")   # 暖米     ⚪ 中性（2026-09-12 d3 畝傍案新增）
define yamabe      = Character("山部民生",   who_color="#A68A5A", namebox_style="namebox_yamabe")   # 泥黄     ⚪ 中性
define kawaramachi = Character("河原町祗圆", who_color="#98908A", namebox_style="namebox_kawaramachi")   # 浅灰驼   ⚪ 中性

## ★ 黑影（v2 ch03 尾声新增，Y4 关键改动）——【Round 3 · S3F 已删除】
##   Round 2 曾在此声明 black_shadow = Character("黑影", who_color="#6B6B72", ...)；
##   Round 3 尾声重构为"双线回忆"（Q-E=方案 C · Q-F=Q-B 撤销 · Q-J=顺序切换）后，
##   黑影 character 与 ch3_accusation_panel 均不再需要——香月视角全部走叙述文本
##   （narrator），无需角色台词。详见 design/script/重写草案/ch03_v2.1_尾声重构.md §②。
