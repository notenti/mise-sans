"""Turn the trained network (reader.npz) into OpenType lookups.

The network gives every word a learned 8-bit code, then reads the line forwards and backwards with a small memory of
one-bit neurons. A memory of n bits has 2**n possible contents, so each step is a finite table: (memory, word code) ->
memory. Here codes and memories are invisible glyphs that sit behind the words, and every table entry is a contextual
substitution, so the font computes exactly what the network computes.
  1 word -> code          a spelling rule per known word; other words get a code from their last two letters
  2 forward pass          left to right, using what the previous word left behind
  3 forward memory + code -> symbol
  4 backward pass         a reverse-chaining lookup, right to left
  5 result -> letters     semibold twins, one set per kind; then the invisible glyphs are removed
"""
import re
import numpy as np
from fontTools.ttLib.tables import otTables as ot

FOLD = dict(zip('éèêñçîïâáàäãåíóôöõúüûø’ʼ×', "eeenciiaaaaaaioooouuuo''x"))
TOK = re.compile(r"[a-z']+|[0-9]+|\S")
CLASSES = 10
FRACTIONS = '½¼¾⅓⅔⅛⅜⅝⅞'
norm = lambda c: FOLD.get(c.lower(), c.lower())
let = lambda c: ord(c) - 96 if len(c) == 1 and 'a' <= c <= 'z' else 0

def tokens(t):
    return [(m[0], m.start(), m.end()) for m in TOK.finditer(''.join(map(norm, t)))]

def code(T, w):
    V = T['index']
    if w[0].isdigit(): return int(T['code'][V['#%d' % min(len(w), 3)]])
    if w[0].isalpha() or w[0] == "'":
        return int(T['code'][V[w]]) if w in V else int(T['suffix'][27 * let(w[-2] if len(w) > 1 else "'") + let(w[-1])])
    return int(T['code'][V.get('½' if w in FRACTIONS else '-' if w in '-‐‑‒–—' else w, 0)])

def load(path):
    z = np.load(path); T = {k: z[k] for k in z.files}; T['index'] = {w: i for i, w in enumerate(T['words'].tolist())}; return T

def pending(T, t):
    """Someone is still typing the last word, so the network doesn't see it yet: one or two letters after another word ("low h"; after a number they count, "2 c"),
    or, however long, letters that are not a word the network knows ("350 peop")."""
    m = re.search(r"[a-z']+$", ''.join(map(norm, t)))
    return bool(m) and (m[0] not in T['index'] or re.search(r"[a-z'] [a-z']{1,2}$", ''.join(map(norm, t))) is not None)

def run(T, t):
    """The same tables in plain Python: [(start, end, class)] for each word. Classes: amount, minutes, heat, size, cue, hours, other time, machine setting ("on medium speed", "high pressure"), the temperature food reaches = 1..9"""
    k = tokens(t); f = 0; e = []
    if pending(T, t): k.pop()
    for w, _, _ in k:
        c = code(T, w); f = int(T['fw'][f, c]); e.append(int(T['sym'][f, c]))
    b = 0; out = []
    for (_, i, j), x in zip(reversed(k), reversed(e)):
        b = int(T['bk'][b, x]); out.append((i, j, int(T['out'][b])))
    return out[::-1]

def codes(T): return sorted(set(T['code'].tolist()) | set(T['suffix'].tolist()))
def names(T, Z=0):
    nf, ne, nb = len(T['fw']), T['bk'].shape[1], len(T['bk'])
    return ([] if Z else ['blank1', 'blank2', 'spent']) + [f'w{Z + i}' for i in codes(T)] + [f'f{Z + i}' for i in range(nf)] + [f'e{Z + i}' for i in range(ne)] + [f'b{Z + i}' for i in range(nb)] + [f'o{Z + i}' for i in range(len(KIND) + 1 if Z else CLASSES)]

# The second network (level.npz, training/level.py) reads the line once more and only says what a heat level belongs to: a stove (1), a machine (2), or the line doesn't tell (3).
# It never makes a word bold or plain. It picks the style, and so the picture, of a level the first network has marked: flame, dial, or no picture.
KIND = {1: {'m': 'f', 'f': 'f'}, 2: {'f': 'm', 'm': 'm'}, 3: {'f': 'b', 'm': 'b', 'b': 'b'}}

STYLE = {'b': (1, 7), 'm': (4, 8), 't': (2,), 'h': (6,), 'f': (3,), 'i': (9,)}      # doneness cues (5) are learned, which keeps them from being taken for times or heat, but not drawn

def lookups(T, chars, plain, twin, gid, first, Z=0, sets=None):
    """chars: glyph -> normalised character. plain: glyphs no rule has styled yet. twin(glyph, style) -> glyph or None.
    first: index of the first new lookup. Returns (lookups, indices the feature runs, mark filtering sets)"""
    LK, top, sets = [], [], [] if sets is None else sets
    def cov(gs):
        c = ot.Coverage(); c.glyphs = sorted(set(gs), key=gid); return c
    def cdef(d, cls):
        c = cls(); c.classDefs = dict(d); return c
    def add(typ, subs, tokens_only=None, run=False):
        L = ot.Lookup(); L.LookupType = typ; L.LookupFlag = 0; L.SubTable = subs; L.SubTableCount = len(subs)
        if tokens_only is not None:                      # skip every letter and space: only these invisible glyphs are seen
            L.LookupFlag = 0x12; L.MarkFilteringSet = len(sets); sets.append(sorted(tokens_only, key=gid))
        LK.append(L); i = first + len(LK) - 1
        if run: top.append(i)
        return i
    def single(m):
        s = ot.SingleSubst(); s.mapping = dict(m); return s
    def rec(seq, i):
        r = ot.SubstLookupRecord(); r.SequenceIndex = seq; r.LookupListIndex = i; return r
    def chain2(cv, sets_, back=None, inp=None, ahead=()):          # ahead: glyphs, one of which has to follow. sets_: input class of the first glyph -> [(backtrack, rest of input, records)]
        s = ot.ChainContextSubst(); s.Format = 2; s.Coverage = cov(cv)
        s.BacktrackClassDef = cdef(back or {}, ot.BacktrackClassDef); s.InputClassDef = cdef(inp or {}, ot.InputClassDef); s.LookAheadClassDef = cdef({g: 1 for g in ahead}, ot.LookAheadClassDef)
        s.ChainSubClassSet = []
        for k in range(max(sets_) + 1):
            if k not in sets_: s.ChainSubClassSet.append(None); continue
            cs = ot.ChainSubClassSet(); cs.ChainSubClassRule = []
            for bt, ip, recs in sets_[k]:
                r = ot.ChainSubClassRule(); r.Backtrack = bt; r.BacktrackGlyphCount = len(bt); r.Input = ip; r.InputGlyphCount = len(ip) + 1
                r.LookAhead = [1] if ahead else []; r.LookAheadGlyphCount = len(r.LookAhead); r.SubstLookupRecord = recs; r.SubstCount = len(recs); cs.ChainSubClassRule.append(r)
            cs.ChainSubClassRuleCount = len(cs.ChainSubClassRule); s.ChainSubClassSet.append(cs)
        s.ChainSubClassSetCount = len(s.ChainSubClassSet); return s
    def chain3(back, inp, look, recs):
        s = ot.ChainContextSubst(); s.Format = 3; s.BacktrackCoverage = [cov(x) for x in back]; s.InputCoverage = [cov(x) for x in inp]; s.LookAheadCoverage = [cov(x) for x in look]
        s.BacktrackGlyphCount, s.InputGlyphCount, s.LookAheadGlyphCount = len(back), len(inp), len(look); s.SubstLookupRecord = recs; s.SubstCount = len(recs); return s
    def rsub(m, look, back=()):
        s = ot.ReverseChainSingleSubst(); s.Format = 1; gs = sorted(m, key=gid); s.Coverage = cov(gs); s.Substitute = [m[g] for g in gs]; s.GlyphCount = len(gs)
        s.BacktrackCoverage = [cov(x) for x in back]; s.BacktrackGlyphCount = len(s.BacktrackCoverage); s.LookAheadCoverage = [cov(x) for x in look]; s.LookAheadGlyphCount = len(s.LookAheadCoverage); return s
    def multiple(m):
        s = ot.MultipleSubst(); s.mapping = m; return s
    def ligature(m):
        l = ot.LigatureSubst(); l.ligatures = {}
        for (a, b), g in m.items():
            x = ot.Ligature(); x.LigGlyph = g; x.Component = [b]; x.CompCount = 2; l.ligatures.setdefault(a, []).append(x)
        return l
    LET = [g for g, c in chars.items() if let(c) or c == "'"]; DIG = [g for g, c in chars.items() if c in '0123456789' and len(c) == 1]
    SPACE = [g for g, c in chars.items() if c == ' ']; PUN = [g for g in chars if g not in LET and g not in DIG and g not in SPACE]
    lcls = {g: let(chars[g]) or 27 for g in LET}
    # 1 a blank behind every word, number and mark; then its code
    addZ = add(2, [multiple({g: [g, 'blank1'] for g in LET + DIG})])
    half = [chain3([], [LET], [list(chars)], [rec(0, addZ)]), chain3([SPACE, ['blank1'], LET], [LET], [], []), chain3([LET, SPACE, ['blank1'], LET], [LET], [], [])]      # see pending()
    add(6, [s for X in (LET, DIG) for s in (chain3([], [X], [X], []), *(half if X is LET else []), chain3([], [X], [], [rec(0, addZ)]))], run=True)
    put = {c: add(1, [single({'blank1': f'w{Z + c}'})]) for c in codes(T)}
    add(2, [multiple({g: [g, f'w{Z + code(T, chars[g])}'] for g in PUN})], run=True)
    by = {}
    for w, i in T['index'].items():
        if re.fullmatch("[a-z']+", w): by.setdefault(let(w[0]) or 27, []).append((w, int(T['code'][i])))
    inp = lcls | {'blank1': 28}; subs = []
    for k, ws in sorted(by.items()):
        rules = [([1], [], [])] + [([], [let(c) or 27 for c in w[1:]] + [28], [rec(len(w), put[c_])]) for w, c_ in ws]
        subs.append(chain2([g for g in LET if lcls[g] == k], {k: rules}, back={g: 1 for g in LET}, inp=inp))
    n = ['#1', '#2', '#3']
    for d in (3, 2, 1): subs.append(chain3([DIG] * (d - 1), [DIG, ['blank1']], [], [rec(1, put[int(T['code'][T['index'][n[d - 1]]])])]))
    add(6, subs, run=True)
    sfx = T['suffix'].reshape(27, 27); rules = {}
    for y in range(27):                                  # unknown words: last two letters
        rules[y or 27] = [([x or 27], [28], [rec(1, put[int(sfx[x, y])])]) for x in range(27)] + [([], [28], [rec(1, put[int(sfx[0, y])])])]
    add(6, [chain2(LET, rules, back=lcls, inp=inp, ahead=chars)], run=True)      # not at the very end: see pending()
    # 2 forward
    W, F = codes(T), range(len(T['fw'])); add(2, [multiple({f'w{Z + c}': [f'w{Z + c}', 'blank2'] for c in W})], run=True)
    putf = {t: add(1, [single({'blank2': f'f{Z + t}'})]) for t in F}; subs = []; same = {}
    for c in W: same.setdefault(T['fw'][:, c].tobytes(), []).append(c)
    for cs in same.values():
        col = T['fw'][:, cs[0]]; goal = sorted(set(col.tolist())); k = {t: i + 1 for i, t in enumerate(goal)}
        subs.append(chain2([f'w{Z + c}' for c in cs], {0: [([k[t]], [1], [rec(1, putf[t])]) for t in goal] + [([], [1], [rec(1, putf[int(col[0])])])]},
                           back={f'f{Z + s}': k[int(col[s])] for s in F}, inp={'blank2': 1}))
    add(6, subs, tokens_only=[f'w{Z + c}' for c in W] + ['blank2'] + [f'f{Z + s}' for s in F], run=True)
    # 3 symbol
    E = range(T['bk'].shape[1]); pute = [add(1, [single({f'w{Z + c}': f'e{Z + x}' for c in W})]) for x in E]; subs = []; same = {}
    for c in W: same.setdefault(T['sym'][:, c].tobytes(), []).append(c)
    for cs in same.values():
        col = T['sym'][:, cs[0]]; goal = sorted(set(col.tolist())); k = {t: i + 1 for i, t in enumerate(goal)}
        subs.append(chain2([f'w{Z + c}' for c in cs], {0: [([], [k[t]], [rec(0, pute[t])]) for t in goal]}, inp={f'f{Z + s}': k[int(col[s])] for s in F}))
    add(6, subs, run=True)
    add(1, [single({f'f{Z + s}': 'spent' for s in F})], run=True)
    add(4, [ligature({(f'e{Z + x}', 'spent'): f'e{Z + x}' for x in E})], run=True)
    # 4 backward
    BK = range(len(T['bk']))
    add(8, [rsub({f'e{Z + x}': f"b{Z + int(T['bk'][j, x])}" for x in E}, [[f'b{Z + j}']]) for j in BK] + [rsub({f'e{Z + x}': f"b{Z + int(T['bk'][0, x])}" for x in E}, [])],
        tokens_only=[f'e{Z + x}' for x in E] + [f'b{Z + j}' for j in BK], run=True)
    # 5 draw
    add(1, [single({f'b{Z + j}': f"o{Z + int(T['out'][j])}" for j in BK})], run=True); subs = []
    for k, to in KIND.items() if Z else ():              # a level the first network marked: this one says which kind, right to left through the words it marked together
        m = {f'{g}.{a}': f'{g}.{b}' for g in {h.rsplit('.', 1)[0] for h in chars if h[-2:] in ('.f', '.m')} if chars.get(g) and (let(chars[g]) or chars[g] in ' -') for a, b in to.items() if f'{g}.{a}' in chars and f'{g}.{b}' in chars}
        subs += [rsub(m, [[f'o{Z + k}']]), rsub(m, [sorted(set(m.values()), key=gid)])]
    for s, cl in STYLE.items() if not Z else ():
        o = [f'o{c}' for c in cl]
        for X in (LET, DIG, PUN):
            m = {g: twin(g, s) for g in X if g in plain and twin(g, s) and (chars[g] != ',' or s == 'u')}
            if not m: continue
            subs.append(rsub(m, [o]))
            if X is not PUN: subs.append(rsub(m, [list(m.values())]))
        after = [twin(g, s) for g in plain if twin(g, s)] + [g for g in chars if g not in plain and s != 'u' and not g.endswith('.u')]
        subs.append(rsub({g: twin(g, s) for g in SPACE if g in plain and twin(g, s)}, [after], back=[o]))
    add(8, subs, run=True)
    add(1, [single({f'o{Z + c}': 'spent' for c in range(len(KIND) + 1 if Z else CLASSES)})], run=True)
    drawn = list(chars) + [twin(g, s) for g in plain for s in STYLE if twin(g, s)]
    add(4, [ligature({(g, 'spent'): g for g in dict.fromkeys(drawn)})], run=True)
    return LK, top, sets
