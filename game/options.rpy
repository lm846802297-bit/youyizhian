## 此文件包含有可自定义您游戏的设置。
##
## 以“##”开头的语句是注释，您不应该对其取消注释。以“#”开头的语句是注释掉的代码，
## 在适用的时候您可能需要对其取消注释。


## 基础 ##########################################################################

## 用户可读的游戏名称。此命令用来设置默认窗口标题，并且会在界面和错误报告中出
## 现。
##
## 带有 _() 的字符串表示其可被翻译。

define config.name = _("有翼之暗")

## ---------------------------------------------------------------------------
## 🔴 2026-10-08：开发者模式开关（warp / 开发者菜单）
##   根因：renpy/warp.py:56 `if not renpy.config.developer: raise "Can't warp, developer mode disabled."`
##         本项目原本全库未设此值 → 所有 `run --warp` 冒烟**静默失效**：
##         Ren'Py 把该异常吞成错误屏、继续跑主线撞 menu 卡死，现象与崩溃一模一样、
##         stdout 零 traceback → 过去所有「warp 冒烟无异常＝通过」的结论都不可信。
##   另见：YYZA/game/_u_reach_probe.rpy（探针必须靠 warp 才能跑）。
## ⚠️ 打包发布前：True 会在正式版开放开发者菜单（shift+D、warp 等），
##    发布前按需改回 False，或按 build 变体控制。
## ---------------------------------------------------------------------------
define config.developer = True

## 🔴 2026-09-24 修复：hash_seen=False 已在 Ren'Py SDK config.py 中设为默认值
## 原因：hash_seen=True 时 seen_key 为 hash64 大整数（~1.2e19），而 _seen_ever
## 在运行时可能变为 array.array（heisenbug），大整数无法作为 array 索引。
## 已修改：C:\Renpy\renpy-8.5.3-sdk\renpy\config.py:1538  hash_seen = False


## 决定上面给出的标题是否显示在标题界面屏幕。设置为 False 来隐藏标题。

define gui.show_name = True


## 游戏版本号。

define config.version = "0.1.0"


## 放置在游戏内“关于”屏幕上的文本。将文本放在三个引号之间，并在段落之间留出空
## 行。

define gui.about = _p("""
《有翼之暗》Ren'Py 互动改编 · 非商业同人作品。

本作系对麻耶雄嵩《有翼之暗》（新星出版社 2014 年 8 月版，张舟 译）的非商业同人改编，仅供个人学习与交流，不用于任何商业用途。原作小说版权归原作者麻耶雄嵩及出版方所有。

本项目为独立制作的互动阅读体验，剧本、代码与美术均为二次创作，如涉版权问题请联系删除。

字体：
本游戏使用 Source Han Serif（思源宋体）作为衬线字体。
Source Han Serif 是 Adobe 与 Google 合作开发的开源字体，
遵循 SIL Open Font License 1.1 授权。
字体项目地址：https://github.com/adobe-fonts/source-han-serif
""")


## 在构建的发布版中，可执行文件和目录所使用的短名称。此处仅限使用 ASCII 字符，并
## 且不能包含空格、冒号或分号。

define build.name = "WingedDarkness"


## 音效和音乐 #######################################################################

## 这三个变量控制哪些内置的混音器会默认显示给用户。将其中一个设置为 False 将隐藏
## 对应的混音器。

define config.has_sound = True
define config.has_music = True
define config.has_voice = True
define config.sample_voice = "audio/voice/makkato/makkato_001.ogg"


## 为了让用户在音效或语音轨道上播放测试音频，请取消对下面一行的注释并设置播放的
## 样本声音。

# define config.sample_sound = "sample-sound.ogg"
# define config.sample_voice = "sample-voice.ogg"


## 将以下语句取消注释就可以设置标题界面播放的背景音乐文件。此文件将在整个游戏中
## 持续播放，直至音乐停止或其他文件开始播放。

# define config.main_menu_music = "main-menu-theme.ogg"


## 转场 ##########################################################################
##
## 这些变量用来控制某些事件发生时的转场。每一个变量都应设置成一个转场，或者是
## None 来表示无转场。

## 进入或退出游戏菜单。

define config.enter_transition = dissolve

## 🔴 2026-10-07 退出加固（卡死修复）：
##   · 原 `config.quit_action` 未设（None）→ 窗口 × 走 `exports.quit(save=True)`，
##     但该路径**要等当前交互收尾**；`--warp` 直进无出口交互屏（如 call_screen 无 Return）
##     时交互永不结束 → 点 × 卡死、进程不退（实测 2m42s+）。
##   · 现设 quit_action = renpy.quit：窗口 × 走 quit_action 分支**无条件立即退出**，
##     不等交互收尾；⛔ 不影响玩家正常退出（正常流程本就直接退、无确认）。
define config.quit_action = renpy.quit
define config.exit_transition = dissolve


## 各个游戏菜单之间的转场。

define config.intra_transition = dissolve


## 载入游戏后使用的转场。

define config.after_load_transition = None


## 在游戏结束之后进入主菜单时使用的转场。

define config.end_game_transition = None


## 用于控制在游戏开始标签不存在时转场的变量。作为替代，在显示初始化场景后使用
## with 语句。


## 窗口管理 ########################################################################
##
## 此命令控制对话框窗口何时显示。若为 show，对话框将总是显示。若为 hide，对话框
## 仅在对话出现时显示。若为 auto，对话框会在 scene 语句前隐藏，并在有新对话时重
## 新显示。
##
## 在游戏开始后，可以用 window show、window hide 和 window auto 语句来改变其状
## 态。

define config.window = "auto"


## 用于显示和隐藏对话框窗口的转场

define config.window_show_transition = Dissolve(.2)
define config.window_hide_transition = Dissolve(.2)


## 鼠标指针 ####################################################################
## 指针规格（v3.6 §3.2）：默认/按钮/文本为现行实装（config.mouse 三键）；
## 链接键已于 2026-10-10 移除（见下方 UI-01d），触摸为触屏备用。

## ===========================================================================
## 2026-09-15 UI-01：自定义鼠标指针正式接线（此前仅定义变量、无 config.mouse
## 引用，5 张 cursor_*.png 实际未生效）
## ---------------------------------------------------------------------------
## 8.5.3 SDK 查证（renpy/display/core.py:959 `fn, x, y = i`）：
##   config.mouse 条目为 (文件名, 热点x, 热点y) 三元组，走 SDL ColorCursor
##   硬件光标，热点显式可配——切图无需改动。
## 样式名解析（renpy/display/focus.py:244-257）：
##   · Button 及其子类（textbutton/imagebutton）悬停时引擎自动取
##     style.mouse or "button"，无需任何样式改动；
##   · input 默认样式不绑定 mouse 属性，已在 screens.rpy 的 style input
##     补 mouse "text"；（hyperlink_text 的 mouse "link" 随 link 键一并移除，
##     见 UI-01d）；
##   · 引擎无 "touch" 样式名触发点，cursor_touch.png 暂不入表（留作触屏备用素材）。
## 热点为 PIL alpha 实测值（48×48 切图）：箭头尖 (6,2)、指尖 (15,2)、
## 工字取图形中心 (24,24)。
## 2026-09-15 UI-01b：button 光标主人裁定重绘为清晰指向手形（AI 出图＋抠底
## 像素化＋家族双色对齐），旧版备份 assets_archive\cursor_button_v1_20260915.png。
## 2026-09-15 UI-01c：主人拍板镜像为右手朝向（指尖转指左上，经典手形方向），
## 镜像前版本备份 assets_archive\cursor_button_v2_righttilt_20260915.png。
## 2026-10-10 UI-01d：owner 拍板移除 "link" 键（游戏无超链接，链扣光标永不
## 触发；10-08 并行会话已删 config.mouse 的 link 行，此处补齐注释与归档）。
##   cursor_link.png 归档至 assets_archive\cursor_link_archived_20261010_ui01d.png
##   （不删，留备用）；原接线版本备份 assets_archive\options_rpy_backup_20261010_ui01d_link.rpy。
## 玩家侧回退：preferences.system_cursor 可随时切回系统指针。
## ===========================================================================
define config.mouse = {
    "default" : [ ("images/ui/cursor_default.png", 6, 2) ],
    "button"  : [ ("images/ui/cursor_button.png", 15, 2) ],
    "text"    : [ ("images/ui/cursor_text.png", 24, 24) ],
    }


## 默认设置 ########################################################################

## 控制默认的文字显示速度。默认的 0 为瞬间，而其他数字则是每秒显示出的字符数。

## 2026-09-14 改善4：从 0（瞬显）改为 28（约 35ms/字），启用打字机逐字效果。
default preferences.text_cps = 28


## 默认的自动前进延迟。数字越大，等待时间越长，有效范围为 0 - 30。

## 2026-09-14 P2-10：从 15 调到 9（原 15 等待偏长，自动模式节奏拖沓；9 约 2 秒/句）
default preferences.afm_time = 9


## 2026-09-14 P1-7：快进策略（已读 / 未读区分）
## ----------------------------------------------------------------------------
## 推理 AVG 原则：宁可让未读停下，也不能让玩家手滑跳过关键线索。
## Ren'Py 无稳定公开 API 按「单句已读/未读」动态切换快进速度，故采用更安全的策略：
##   · 已读：快速回看，config.skip_delay=0.15s/句（默认 0.5，约 3 倍速回看）
##   · 未读：默认「不跳过」，快进遇到未读句自动停下让玩家阅读
##           （玩家可在设置里手动开启「跳过未读」，开启后沿用同一速度）
##   · 选项后停止快进，防止跳过选项引出的关键分支
##     （skip_after_choices 是 preferences 变量而非 config 变量，8.5.3 真机 lint 确认；
##      引擎默认即 False，此处显式 default 以锁定「选项后停」策略）
init python:
    config.skip_delay = 0.15

## 默认关闭「跳过未读文本」（只快进已读），保护推理线索不被误跳。
## 2026-09-15 待办16修正：原 `skip_unseen_seen` 为拼写错误——引擎真字段名是
##   `skip_unseen`（无 _seen 后缀），旧名注册的是引擎不读的死偏好字段，
##   "未读不跳过"全靠引擎出厂默认 False 兜底。改正后保护显式生效。
##   设置页「快进 → 未读文本」按钮（screens.rpy Preference("skip","toggle")）
##   切换的正是本字段，二者同源联动。
default preferences.skip_unseen = False

## 选项后停止快进（preferences 层，非 config）
default preferences.skip_after_choices = False


## 存档目录 ########################################################################
##
## 控制 Ren'Py 放置游戏存档的特定操作系统目录。存档文件将放置在：
##
## Windows：%APPDATA\RenPy\<config.save_directory>
##
## Macintosh：$HOME/Library/RenPy/<config.save_directory>
##
## Linux：$HOME/.renpy/<config.save_directory>
##
## 该语句通常不应变更，若要变更，应为有效字符串而不是表达式。

define config.save_directory = "WingedDarkness-1788970333"

## 云存档 ##########################################################################
## 禁用 Ren'Py 内置云存档同步（config.has_sync），所有存档仅本地存储。
##
## 🔴 这是**有意的设计决策**（2026-11-15 复核确认），⛔ 不是缺陷、⛔ 不要当 bug 修：
##    · UI 已接好：screens.rpy 存档页的「上传同步／下载同步」按钮由
##      `if config.has_sync:` 守卫（关掉后整块不渲染，比官方 get_sensitive() 变灰更干净）。
##    · 打开的真实代价：玩家存档（含 persistent＝通关记录／CG 解锁／设置）会上传到
##      第三方服务器 sync.renpy.org；官方只保证留存 1 天；需隐私政策披露数据出境；
##      且存档是 pickle 格式（官方 security.html：存档等同可执行代码，只应载入可信来源）。
##    · 本项目是单机悬疑推理，存档跨设备搬运的价值 < 存档不出本机的确定性 ⇒ 保持 False。
##    · 若要改：属**发布期决策，须主人裁定**，并补隐私政策＋真机双向验证（见
##      参考资料/开源仓库借鉴清单_全游戏开发.md §二十七）。
##    · ⛔ 任何报告不得把本项写成「云同步功能缺失／坏了」。

define config.has_sync = False


## 图标 ##########################################################################
##
## 在任务栏或 Dock 上显示的图标。

define config.window_icon = "gui/window_icon.png"


## 构建配置 ########################################################################
##
## 此部分控制 Ren'Py 如何将您的项目转变为发行版文件。

init python:

    ## 以下函数接受文件模式。文件模式不区分大小写，并与基础目录的相对路径相匹
    ## 配，包括或不包括 /。如果多个模式匹配，则使用第一个模式。
    ##
    ## 在一个模式中：
    ##
    ## / 是目录分隔符。
    ##
    ## * 匹配所有字符，目录分隔符除外。
    ##
    ## ** 匹配所有字符，包括目录分隔符。
    ##
    ## 例如，“*.txt”匹配基础目录中的 txt 文件，“game/**.ogg”匹配游戏目录或任何子
    ## 目录中的 ogg 文件，“**.psd”匹配项目中任何位置的 psd 文件。

    ## 将文件列为 None 来使其从构建的发行版中排除。

    build.classify('**~', None)
    build.classify('**.bak', None)
    build.classify('**/.**', None)
    build.classify('**/#**', None)
    build.classify('**/thumbs.db', None)

    ## 🔴 2026-09-18 打包硬门补充（QA 轮 · 发布前排除测试件）：
    ##   1. 探针文件（YYZA_* 环境变量门控的开发工具，运行时安全但不应进发布包）
    ##   2. _test_*（systems/_test_state_machine.rpy 为 init 断言、末行 raise——
    ##      对开发是守门员，对玩家是启动崩溃；⛔ 只打包排除，开发期保留文件）
    ##   3. 带日期后缀的 .bak_*（**/**.bak 匹配不到，如 options.rpy.bak_20260917_voice）
    ##   4. saves/ 探针存档（开发痕迹，玩家存档不该被打包携带）
    ##   5. 开发日志（log.txt / errors.txt）
    build.classify('game/**_probe.rpy', None)
    build.classify('game/**_probe.rpyc', None)
    ## 🔴 上面两条只匹配「文件名以 _probe.rpy 结尾」的探针；`_probe_ap_cards.rpy`、
    ##    `_probe_twoview.rpy` 这种「_probe 打头」的 22 个文件全部漏网、会随发行包发布
    ##    （.rpyc 可反编译 ⇒ 探针里的内部 flag／结局数据等于剧透）。
    ##    2026-11-06 实测：72 个 *probe*.rpy 里 22 个漏过上面两条规则。⇒ 补一条按子串排除。
    build.classify('game/**/*probe*.rpy', None)
    build.classify('game/**/*probe*.rpyc', None)
    build.classify('game/**_test*.rpy', None)
    build.classify('game/**_test*.rpyc', None)
    build.classify('game/**.rpy.bak*', None)
    build.classify('game/saves/**', None)
    build.classify('game/log.txt', None)
    build.classify('log.txt', None)
    build.classify('errors.txt', None)

    ## 若要封装文件，需将其列为“archive”。

    # build.classify('game/**.png', 'archive')
    # build.classify('game/**.jpg', 'archive')

    ## 匹配为文档模式的文件会在 Mac 应用程序构建中被复制，因此它们同时出现在 APP
    ## 和 ZIP 文件中。

    build.documentation('*.html')
    build.documentation('*.txt')


## 执行应用内购需要一个 Google Play 许可密钥。许可密钥可以在 Google Play 开发者
## 控制台的“Monetize” > “Monetization Setup” > “Licensing”页面找到。

# define build.google_play_key = "..."


## 与 itch.io 项目相关的用户名和项目名，以 / 分隔。

# define build.itch_project = "renpytom/test-project"
