# ============================================================================
# data/coverage_matrix.rpy -- File 21 Comprehensive Phase: Coverage Data Layer
# ============================================================================
# Positioning: Truth Bible 6.7 File 21 'Comprehensive Phase' runtime interface
#   - 21.2 Per-candidate coverage check (9 candidates)
#   - 21.4 Three global solution types (A single / B segment / C relay)
#   - 21.6 Player depth and coverage
#   - 21.7 Layer gate thresholds
# Data source: tools/gen_coverage.py, extracted from truth bible (do not hand-edit)
# ============================================================================

init -1 python:

    # -- 21.2 per-candidate coverage table --
    # units: [U-1..U-7] status codes: ok/warn/no/na
    COVERAGE_CANDIDATES = {
        'L5': {
            'name': 'L5 Kigetsu solo',
            'units': ['no', 'ok', 'ok', 'warn', 'ok', 'ok', 'no'],
            'coverage': 0.64,
            'score': '4.5/7',
            'gap': 'U-1 (absent in Kyoto) / U-7 (cafe alibi)',
        },
        'L5P10': {
            'name': 'L5 + P10 apparatus（待核）',
            'units': ['no', 'ok', 'ok', 'warn', 'ok', 'ok', 'ok'],
            'coverage': None,
            'score': '待核',
            'gap': 'P10 尚未核实，不计入当前覆盖率',
            'pending': True,
        },
        'L5P4': {
            'name': 'L5 + P4 segment（当前最高已确认）',
            'units': ['ok', 'ok', 'ok', 'ok', 'ok', 'ok', 'warn'],
            'coverage': 0.93,
            'score': '6.5/7',
            'gap': 'U-7 needs apparatus or accomplice; P10 remains pending',
            'recommended': True,
        },
        'L5P4P10': {
            'name': 'L5 + P4 + P10（待核）',
            'units': ['ok', 'ok', 'ok', 'ok', 'ok', 'ok', 'ok'],
            'coverage': None,
            'score': '待核',
            'gap': 'P10 尚未核实，不计入当前覆盖率',
            'pending': True,
        },
        'L4': {
            'name': 'L4 Kuroda (90 y/o)',
            'units': ['warn', 'warn', 'warn', 'ok', 'no', 'warn', 'no'],
            'coverage': 0.36,
            'score': '2.5/7',
            'gap': 'comprehensive failure on capability items',
        },
        'L3': {
            'name': 'L3 Kirie',
            'units': ['no', 'no', 'no', 'no', 'ok', 'warn', 'ok'],
            'coverage': 0.29,
            'score': '2/7',
            'gap': 'nearly comprehensive failure',
            'note': 'U-7 is self-decapitation',
        },
        'P3': {
            'name': 'P3 Shiizuki',
            'units': ['no', 'no', 'no', 'ok', 'no', 'ok', 'warn'],
            'coverage': 0.36,
            'score': '2.5/7',
            'gap': 'D-23 recalculation (warn -> no)',
            'note': 'persuasiveness derives from identity/motive evidence, not feasibility',
        },
        'P1': {
            'name': 'P1 twins collusion',
            'units': ['no', 'ok', 'ok', 'warn', 'ok', 'ok', 'no'],
            'coverage': 0.64,
            'score': '4.5/7',
            'gap': 'same gap as L5',
        },
        'Q5a': {
            'name': 'Q5-a identity slot replacement',
            'units': ['na', 'na', 'na', 'ok', 'na', 'ok', 'na'],
            'coverage': None,
            'score': 'N/A',
            'gap': 'mechanism layer, does not count toward coverage rate',
            'mechanism': True,
        },
    }

    # -- 21.6 player depth table --
    DEPTH_TABLE = [
        {'layer': 'L1', 'solution': 'Tasujimaro (performance theory)', 'coverage': 0.14, 'score': '1/7', 'estimate': True},
        {'layer': 'L2', 'solution': 'Kisotsu', 'coverage': 0.21, 'score': '1.5/7', 'estimate': True},
        {'layer': 'L3', 'solution': 'Kirie', 'coverage': 0.29, 'score': '2/7'},
        {'layer': 'L4', 'solution': 'Kuroda (official answer)', 'coverage': 0.36, 'score': '2.5/7'},
        {'layer': 'L5', 'solution': 'Kigetsu', 'coverage': 0.64, 'score': '4.5/7'},
        {'layer': 'L5P4', 'solution': 'segment coverage（P10待核）', 'coverage': 0.93, 'score': '6.5/7'},
    ]

    # -- 21.7 layer gate thresholds --
    LAYER_GATES = [
        {'layer': 'L4', 'threshold': 0.36, 'flag_ratio': 'approx 1/3 of H/R'},
        {'layer': 'L5', 'threshold': 0.64, 'flag_ratio': 'approx 2/3 + U series'},
        {'layer': 'L5_FULL', 'threshold': 1.0, 'flag_ratio': 'all H/R/U'},
    ]

    # -- 21.4 three global solution types --
    GLOBAL_TYPES = {
        'A': {
            'name': 'single coverage',
            'desc': 'a single attribution covers all units',
            'verdict': 'does not hold in this work (max single = 64%)',
        },
        'B': {
            'name': 'segment coverage',
            'desc': 'L5 + P4 current confirmed coverage; U-7 apparatus or accomplice remains pending',
            'verdict': 'P10 pending; not a current implementation recommendation',
            'recommended': False,
        },
        'C': {
            'name': 'relay coverage',
            'desc': 'Q5-a as mechanism layer (identity slot replaceable, executable by anyone)',
            'verdict': 'compatible with B (stackable, non-exclusive)',
        },
    }

    # -- query interfaces --

    def coverage_candidate(cid):
        """Return candidate's coverage data."""
        c = COVERAGE_CANDIDATES.get(cid)
        return dict(c) if c else None

    def coverage_all():
        """Return the full candidate coverage table."""
        return {k: dict(v) for k, v in COVERAGE_CANDIDATES.items()}

    def coverage_recommended():
        """Return the highest currently confirmed coverage candidate."""
        return dict(COVERAGE_CANDIDATES['L5P4'])

    def coverage_depth(layer):
        """Return a row of the depth table by layer id."""
        for d in DEPTH_TABLE:
            if d['layer'] == layer:
                return dict(d)
        return None

    def coverage_gate(layer):
        """Return the layer-gate threshold for the layer."""
        for g in LAYER_GATES:
            if g['layer'] == layer:
                return dict(g)
        return None

    def coverage_stats():
        """Summary statistics: 9 candidates, 3 types, 6 depths."""
        return {
            'candidates': len(COVERAGE_CANDIDATES),
            'types': len(GLOBAL_TYPES),
            'depths': len(DEPTH_TABLE),
            'recommended': 'L5P4',
        }

    def coverage_kg_context(player_text, player_layer=None):
        """AI knowledge injection: coverage structure."""
        asks_about_coverage = any(k in (player_text or "")
                                  for k in ['覆盖率', '掌握多少', '真相比例', '还差', '层门', '阈值'])
        # Match the notebook's truth-reveal gate. The coverage page is hidden
        # until max_layer_ever >= 5, so AI context must not reveal it earlier.
        if not asks_about_coverage or getattr(persistent, "max_layer_ever", 0) < 5:
            return ''
        hits = []
        hits.append('【覆盖率结构知识】没有全能解：当前已确认的单一解最高 64%；L4 官方答案仅 36%；L5+P4 可覆盖 93%，U-7 的装置/协助者部分仍待核。')
        if player_layer:
            d = coverage_depth(player_layer)
            if d:
                _score = d['score']
                _sol = d['solution']
                _est = '（估算值）' if d.get('estimate') else ''
                hits.append('你当前层 %s（覆盖 %s %s%s），解答：%s' % (d['layer'], _score, d['coverage'], _est, _sol))
        return '；'.join(hits) if hits else ''