# systems/audio_space.rpy
# 《有翼之暗》空间听感层（2026-10-25 · v1.0）
#
# 为什么有这个文件
# ----------------
# Ren'Py 8.5.3 **有实时音频滤波器**：`renpy.audio.filter`（Cython 编译进引擎，16 类
# Biquad / Reverb / 组合器），调用口 `renpy.music.set_audio_filter(channel, filter,
# replace=False, duration=0.016)`（renpy/audio/music.py:659）。
# 此前项目以为「Ren'Py 8 无实时低通/失真」（data/audio_map.rpy 旧注释），故只做了
# 「通道音量随层抽离」这一半——**该判断已实证为误**，详见
# docs/02_系统设计/说明_RenPy引擎能力逆向_20261025.md（甲1）。
#
# 职责：按「空间」给环境音通道换听感。不换素材、不动音量总线、不新增任何素材。
#   · 走廊/大厅 → 混响长尾（声音在石头里多停一会儿）
#   · 户外风/雨/蝉 → 掐掉闷在胸口的低频隆隆
#   · 井底/隔墙   → 低通（只剩闷响，字面意义上的「听不真切」）
#   · 耳内/心跳   → 带通（主观听觉，声音发生在头部里面）
#
# 铁律（引擎事实，改动前先读）
# ----------------------------
#   1. 滤镜对象**有状态**（doc「Filter Reuse」）⇒ 每次调用必须新建，⛔ 不得缓存复用，
#      否则上一场的混响尾音会漏进下一场。
#   2. 滤镜开着时通道播完会补 **2 秒静音**（doc「Silence Padding」）⇒ 尾音期
#      `get_playing()` / `get_pos()` 仍报在播，⛔ 别拿它当「播完了」的判据。
#   3. `replace=True` 才作用于**正在播的**音频；否则下一次 queue 才生效。
#   4. 滤镜**不能自己写**（doc 明写 for performance reasons），只能用引擎给的类。
#
# 用法（剧本里一行）：
#   $ set_space("corridor")          # 走廊
#   $ set_space("clear")             # 复位
# 环境音播放时会按 AMBIENCE 名字**自动**挂对应空间（见 apply_ambience_space），
# 剧本里通常不需要手动调。

init -20 python:

    def _af_mod():
        """滤镜模块。单独取一层，避免 `af` 别名与 init 顺序耦合。"""
        return renpy.audio.filter

    # ------------------------------------------------------------------
    # 1. 空间预设
    # ------------------------------------------------------------------
    # 键 = 空间名（剧本/探针用）；值 = 无参构建器（每次调用新建滤镜对象，见铁律 1）。
    # 参数含义（doc/audio_filters.html）：
    #   Reverb(resonance=.5, dampening=880, wet=1.0, dry=1.0)
    #       resonance 反馈量（越大尾音越长，过大失控）；dampening 高频衰减
    #   Lowpass(frequency=350, q=1.0) 12dB/oct；q 越大截止点越凸
    #   Highpass(frequency=350, q=1.0)；Bandpass(frequency=350, q=1.0)
    #   WetDry(filter, wet, dry) 干湿混合；列表 = Sequence（依次串联）
    SPACE_BUILDERS = {
        # 大厅／教堂：长尾、高频被石头吃掉一点
        "hall":     lambda: _af_mod().Reverb(resonance=0.55, dampening=1600, wet=0.28, dry=1.0),
        # 走廊：略掐高频 + 中等混响（比大厅近、比房间远）
        "corridor": lambda: [
            _af_mod().Lowpass(frequency=6200, q=0.7),
            _af_mod().Reverb(resonance=0.60, dampening=2200, wet=0.22, dry=1.0),
        ],
        # 室内房间：几乎察觉不到的短混响（只让声音不「贴脸」）
        "room":     lambda: _af_mod().WetDry(
            _af_mod().Reverb(resonance=0.42, dampening=2600, wet=1.0, dry=1.0),
            wet=0.18, dry=1.0,
        ),
        # 隔墙／闷响：只剩闷住的中低频
        "muffled":  lambda: _af_mod().Lowpass(frequency=900, q=0.8),
        # 井底／地窖：闷 + 明显混响（潮、空、贴着耳朵回来）
        "well":     lambda: [
            _af_mod().Lowpass(frequency=1500, q=0.9),
            _af_mod().Reverb(resonance=0.68, dampening=3000, wet=0.35, dry=1.0),
        ],
        # 户外空旷：掐掉 85Hz 以下的地面隆隆，风/雨/蝉不再像「胸口里响」
        "outdoor":  lambda: _af_mod().Highpass(frequency=85, q=0.7),
        # 耳内主观听觉：只剩中间一条频带（心跳、耳鸣、只听得见自己）
        "inner":    lambda: _af_mod().Bandpass(frequency=1100, q=0.9),
        # 复位：等效直通（用超采样率的低通当恒等，⛔ 不用 Null——它在引擎里可能是单例，
        # 单例一旦带状态就会被下一场继承，违反铁律 1）
        "clear":    lambda: _af_mod().Lowpass(frequency=20000, q=0.7),
    }

    # 环境音名 → 空间名（data/audio_map.rpy 的 AMBIENCE 表键）
    # 只登记语义明确的；没登记的一律 clear（宁可不加效果，也不乱加）。
    SPACE_BY_AMBIENCE = {
        "wind":           "outdoor",
        "rain":           "outdoor",
        "cicada":         "outdoor",
        "night_insects":  "outdoor",
        "crowd_festival": "outdoor",
        "water_well":     "well",
        "fireplace":      "room",
        # 走廊脚步（audio_map.rpy:546 ch1_hall / :549 ch1_arima / :613 密室脚步）
        # 特意给「走廊」而不是「房间」：石头长廊的脚步声本来就该有拖尾。
        "footsteps":      "corridor",
        "heartbeat":      "inner",
    }

    # ------------------------------------------------------------------
    # 2. 应用
    # ------------------------------------------------------------------
    def _build_space(kind, extra_lowpass=None):
        """构建滤镜（可能是单个对象或列表）。未知空间 → None。"""
        b = SPACE_BUILDERS.get(kind)
        if b is None:
            return None
        filt = b()
        if extra_lowpass is None:
            return filt
        # 层抽离：在空间预设之外再压一层低通（声音变远、发闷）
        lp = _af_mod().Lowpass(frequency=extra_lowpass, q=0.8)
        return filt + [lp] if isinstance(filt, list) else [filt, lp]

    def _layer_lowpass_for(coef):
        """按真相层抽离系数给额外低通截止频率；1.0（不抽离）返回 None。
        L1 1.00 正常 / L2 0.66 / L3 0.85 / L4 0.55 / L5 0.28 / L6 0.00。
        曲线刻意保守：最狠也只到 1100Hz，避免把雨声压成「没声」。"""
        try:
            coef = float(coef)
        except (TypeError, ValueError):
            return None
        if coef >= 0.95:
            return None
        if coef >= 0.8:
            return 4200
        if coef >= 0.6:
            return 3000
        if coef >= 0.4:
            return 2000
        if coef >= 0.1:
            return 1400
        return 1100

    def set_space(kind, fade=0.8, channel="ambience"):
        """切换某通道的空间听感。kind ∈ SPACE_BUILDERS；未知 → 不做任何事（防御）。

        返回 True = 已施加；False = 未施加（未知空间 / 构建异常，已记 renpy.log）。
        滤镜每次新建（铁律 1）；replace=True 立即作用于正在播的音频（铁律 3）。"""
        if kind not in SPACE_BUILDERS:
            return False
        coef = None
        if channel == "ambience":
            try:
                coef = amb_layer_coef()
            except Exception:
                coef = None
        try:
            filt = _build_space(kind, _layer_lowpass_for(coef))
            renpy.music.set_audio_filter(channel, filt, replace=True, duration=fade)
        except Exception as e:                                  # noqa: BLE001
            # ⛔ 不静默吞：滤镜是听感增强，失败不该崩，但必须留痕（§5.5 纪律）
            renpy.log("[audio_space] 施加失败 channel=%r kind=%r: %r" % (channel, kind, e))
            return False
        _now = dict(getattr(store, "_audio_space_now", None) or {})
        _now[channel] = kind
        store._audio_space_now = _now
        return True

    def clear_space(fade=0.8, channel="ambience"):
        """复位通道听感（等效直通）。"""
        return set_space("clear", fade=fade, channel=channel)

    def apply_ambience_space(name, fade=1.2):
        """环境音换段时自动挂空间（由 play_ambience 调用）。"""
        kind = SPACE_BY_AMBIENCE.get(name, "clear")
        return set_space(kind, fade=fade, channel="ambience")

    def refresh_ambience_filter(fade=1.0):
        """按当前环境音 + 当前层，重算一次滤镜。
        apply_layer_audio 升层后调（音量已变，这里补上「变闷」那一半）。"""
        cur = (getattr(store, "_ambience_current", None) or {}).get("name")
        if not cur:
            return clear_space(fade=fade)
        return apply_ambience_space(cur, fade=fade)

    def audio_space_now(channel="ambience"):
        """探针读：该通道当前空间名（未施加返回 None）。"""
        return (getattr(store, "_audio_space_now", None) or {}).get(channel)

# 当前各通道的空间名（回滚安全：default 而非 init 赋值）
default _audio_space_now = {}
