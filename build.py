"""Build Mise Sans, a font for recipes: python3 build.py <allo|geist> [outdir]

Everything happens in the font's own tables (GSUB substitutions), so it works wherever OpenType does and the
text underneath stays plain ("1/2 cup", "350°F"). Needs fonttools, brotli, numpy and skia-pathops.
  calt  a small trained network (reader.npz, see reader.py) reads the line and decides which words are amounts, times, heat
        or sizes, which turn semibold.
        There are no matching rules: "350°F", "2 cups" and "the remaining" are all its own finds.
        Also ordinary number setting, which highlights nothing: 1/2, 2-3 and 9x13 as fractions, dash and times sign
  The pictures below are part of calt too, so they are on by default. ss01 and ss02 stay for pages that already ask for them.
  ss01  pictures in front of the times and heat the network found; the digits only say how full to draw the clock
  ss02  (with ss01) cups and spoons that count and fill, and long waits: a moon for overnight, a calendar for days
  ss03  half and what is left
"""
import math, re, sys, unicodedata
from fontTools.ttLib import TTFont, newTable
from fontTools.varLib import instancer
from fontTools import subset
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib.tables import otTables as ot
import pathops, numpy as np, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reader

HERE = os.path.dirname(os.path.abspath(__file__))
BASES = {'allo': ('sources/allo/AlloVariable.woff2', 'Mise Sans', 'MiseSans', 'Based on Allo by Josh Puckett and Inter by The Inter Project Authors.'),
         'geist': ('sources/geist/Geist-Variable.ttf', 'Mise Sans Geist', 'MiseSansGeist', 'Based on Geist by Vercel, in collaboration with basement.studio.')}
base = sys.argv[1]; src, FAMILY, FILE, CREDIT = BASES[base]; src = os.path.join(HERE, src); npz = os.path.join(HERE, 'reader.npz')
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'fonts', base); os.makedirs(out, exist_ok=True); VERSION = '0.23'
OPSZ, BOLD = 16, 600
DIG = 'zero one two three four five six seven eight nine'.split()
LOW = [chr(c) for c in range(97, 123)]
UP = [chr(c) for c in range(65, 91)]
UNICODES = [*range(0x20, 0x7F), *range(0xA0, 0x180), 0x2BC, 0x2C6, 0x2DC, *range(0x2010, 0x2015), *range(0x2018, 0x201F),
            0x2022, 0x2026, 0x2032, 0x2033, 0x2044, 0x20AC, 0x2122, 0x2153, 0x2154, 0x215B, 0x215C, 0x215D, 0x215E, 0x2212]

def static(wght):
    f = instancer.instantiateVariableFont(TTFont(src), {k: v for k, v in {'opsz': OPSZ, 'wght': wght}.items() if k in {a.axisTag for a in TTFont(src)['fvar'].axes}})
    frac = {}
    for r in f['GSUB'].table.FeatureList.FeatureRecord:
        if r.FeatureTag in ('numr', 'dnom'):
            for i in r.Feature.LookupListIndex:
                for st in f['GSUB'].table.LookupList.Lookup[i].SubTable:
                    st = getattr(st, 'ExtSubTable', st)
                    for k, v in getattr(st, 'mapping', {}).items():
                        if k in DIG: frac[k, r.FeatureTag] = v
    o = subset.Options(); o.layout_features = ['kern', 'mark', 'mkmk']; o.glyph_names = True; o.name_IDs = ['*']; o.notdef_outline = True
    s = subset.Subsetter(o); s.populate(unicodes=UNICODES, glyphs=list(frac.values())); s.subset(f)
    return f, frac

font, frac = static(400)
bold, _ = static(BOLD)
heavy, _ = static(780)     # small fraction figures need more weight to match the semibold beside them
if 'GSUB' in font: del font['GSUB']
gs, bs, hs = font.getGlyphSet(), bold.getGlyphSet(), heavy.getGlyphSet()
glyf, hmtx, cmap = font['glyf'], font['hmtx'], font.getBestCmap()
UPM, CAP = font['head'].unitsPerEm, font['OS/2'].sCapHeight
order = list(font.getGlyphOrder())
twin = {}            # new glyph -> the glyph whose kerning it shares

def add(name, glyph, adv, base=None):
    glyf[name] = glyph
    glyph.recalcBounds(glyf)
    hmtx[name] = (round(adv), getattr(glyph, 'xMin', 0) if glyph.numberOfContours else 0)
    if name not in order: order.append(name)
    if base: twin[name] = base

def draw(gset, name, dx=0):
    p = pathops.Path(); r = DecomposingRecordingPen(gset); gset[name].draw(r)
    r.replay(TransformPen(p.getPen(glyphSet=gset), (1, 0, 0, 1, dx, 0))); p.simplify(fix_winding=True); return p

def to_glyph(path):
    t = TTGlyphPen(None); path.draw(Cu2QuPen(t, 1.0, reverse_direction=False)); return t.glyph()

# ---- semibold twins, one set per kind of number so the font can remember what it is reading
NUM = DIG + [frac[d, t] for t in ('numr', 'dnom') for d in DIG]
VULGAR = [cmap[c] for c in (0xBC, 0xBD, 0xBE, 0x2153, 0x2154, 0x215B, 0x215C, 0x215D, 0x215E)]
NUM += VULGAR
FRACS = {frac[d, t] for t in ('numr', 'dnom') for d in DIG} | set(VULGAR) | {cmap[0x2044]}
nb = cmap[0xA0]
for t_ in font['cmap'].tables:                          # the no-break hyphen a page uses to hold 3-5 together: same drawing, same rules
    if t_.isUnicode(): t_.cmap[0x2010] = t_.cmap[0x2011] = cmap[0x2D]
hyph, dash, times, deg, slash, fbar = cmap[0x2D], cmap[0x2013], cmap[0xD7], cmap[0xB0], cmap[0x2F], cmap[0x2044]
add('thin', TTGlyphPen(None).glyph(), hmtx['space'][0] * .55)
dot_, comma = cmap[0x2E], cmap[0x2C]
SEP = ['space', nb, 'thin', hyph, dash, fbar, dot_, comma]
def boldtwin(g, s):
    n = f'{g}.{s}'
    if s != 'b' and f'{g}.b' in hmtx.metrics:
        p = TTGlyphPen(dict.fromkeys(order)); p.addComponent(f'{g}.b', (1, 0, 0, 1, 0, 0)); add(n, p.glyph(), hmtx[f'{g}.b'][0], g)
    elif g in ('space', nb, 'thin'): add(n, TTGlyphPen(None).glyph(), hmtx[g][0], g)
    else:
        f, g_ = (heavy, hs) if g in FRACS else (bold, bs)
        add(n, to_glyph(draw(g_, g)), f['hmtx'][g][0], g)
KINDS = {'b': 'amount', 't': 'minutes', 'h': 'hours', 'o': 'oven temperature', 'i': 'food temperature', 'm': 'size or machine setting'}
for s in KINDS:
    for g in NUM + SEP: boldtwin(g, s)
PUNCT = [cmap[ord(c)] for c in "'’,()%/éèñ"]
for g in LOW + UP + [deg, times] + PUNCT: boldtwin(g, 'b')
for g in LOW + UP + [deg, times] + PUNCT: boldtwin(g, 'm')          # m: a size, or a mixer setting
for g in LOW + UP + ['space', nb, hyph, dash, *PUNCT[:2]]: boldtwin(g, 'f')          # f: a heat level

# ---- pictures, sized to the capitals
S = CAP * 1.1; R = S / 2; CY = CAP / 2; LSB = UPM * .02; ADV = S + LSB + UPM * .17; CX = LSB + R; W = UPM * .078
def circle(p, x, y, r, cw=True):
    k = .5522847 * r; a = [((x, y + r)), ((x + k, y + r), (x + r, y + k), (x + r, y)), ((x + r, y - k), (x + k, y - r), (x, y - r)),
        ((x - k, y - r), (x - r, y - k), (x - r, y)), ((x - r, y + k), (x - k, y + r), (x, y + r))]
    p.moveTo(a[0]); [p.curveTo(*c) for c in a[1:]]; p.closePath()
def disc(x, y, r):
    q = pathops.Path(); circle(q.getPen(), x, y, r); return q
def rrect(x0, y0, x1, y1, r):
    q = pathops.Path(); p = q.getPen(); k = r * .4477
    p.moveTo((x0 + r, y0)); p.lineTo((x1 - r, y0)); p.curveTo((x1 - k, y0), (x1, y0 + k), (x1, y0 + r)); p.lineTo((x1, y1 - r))
    p.curveTo((x1, y1 - k), (x1 - k, y1), (x1 - r, y1)); p.lineTo((x0 + r, y1)); p.curveTo((x0 + k, y1), (x0, y1 - k), (x0, y1 - r))
    p.lineTo((x0, y0 + r)); p.curveTo((x0, y0 + k), (x0 + k, y0), (x0 + r, y0)); p.closePath(); return q
def op(a, b, how): return pathops.op(a, b, getattr(pathops.PathOp, how))
def clock(mins):
    ring = op(disc(CX, CY, R), disc(CX, CY, R - W), 'DIFFERENCE'); r = R - W * 1.75
    if mins >= 60: return op(ring, disc(CX, CY, r), 'UNION')
    q = pathops.Path(); p = q.getPen(); p.moveTo((CX, CY)); n = max(3, mins)   # a one-minute sliver would vanish at text size
    for i in range(n + 1):
        a = 2 * math.pi * i / 60; p.lineTo((CX + 2 * R * math.sin(a), CY + 2 * R * math.cos(a)))
    p.closePath(); return op(ring, op(q, disc(CX, CY, r), 'INTERSECTION'), 'UNION')
for m in range(1, 61): add(f'clock{m}', to_glyph(clock(m)), ADV)
def oven():
    x0, x1, y0, y1 = LSB, LSB + S, CY - R, CY + R
    o = op(rrect(x0, y0, x1, y1, S * .14), rrect(x0 + W, y0 + W, x1 - W, y1 - W, S * .08), 'DIFFERENCE')
    o = op(o, rrect(x0 + W / 2, y1 - S * .36, x1 - W / 2, y1 - S * .36 + W, 1), 'UNION')
    return op(o, rrect(x0 + S * .24, y0 + S * .22, x1 - S * .24, y0 + S * .47, S * .05), 'UNION')
def thermo():
    y0, y1 = CY - R, CY + R; b = S * .23; t = S * .15; x = LSB + b; cy = y0 + b
    o = op(disc(x, cy, b), rrect(x - t, cy, x + t, y1, t * .99), 'UNION')
    return op(o, rrect(x - t + W * .85, cy + S * .42, x + t - W * .85, y1 - W * .85, (t - W * .85) * .9), 'DIFFERENCE')
def flame(level):
    w, x, b, t = S * .4, LSB + S * .4, CY - R, CY + R
    q = pathops.Path(); p = q.getPen()          # a flame leaning right, with a second, lower tongue on the left
    p.moveTo((x + S * .06, t)); p.curveTo((x + S * .1, t - S * .26), (x + w, b + S * .62), (x + w, b + S * .37)); p.curveTo((x + w, b + S * .14), (x + w * .6, b), (x, b))
    p.curveTo((x - w * .6, b), (x - w, b + S * .14), (x - w, b + S * .37)); p.curveTo((x - w, b + S * .52), (x - w * .85, b + S * .62), (x - w * .62, b + S * .72))
    p.curveTo((x - w * .55, b + S * .6), (x - w * .42, b + S * .55), (x - w * .25, b + S * .55)); p.curveTo((x - w * .3, b + S * .75), (x - w * .1, b + S * .92), (x + S * .06, t)); p.closePath()
    def inset(k):
        e = pathops.Path(q); e.stroke(k * 2, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4); e.convertConicsToQuads(); return op(q, e, 'DIFFERENCE')
    h = {1: .2, 2: .33, 3: .45, 4: .62, 5: 2}[level] * S
    if level == 5: return q                       # high: solid
    return op(op(q, inset(W * .95), 'DIFFERENCE'), op(inset(W * .5), rrect(LSB - 9, b, LSB + S, b + h, 1), 'INTERSECTION'), 'UNION')
def even(l):                                            # the same flame, filled in even steps: open, a quarter, half, three quarters, solid
    q = flame(5); return q if l == 5 else op(op(q, shrink(q, W * .95), 'DIFFERENCE'), op(q, rrect(LSB - 9, CY - R - 9, LSB + S, CY - R + S / 20 * (0, .5, 4.6, 7.8, 10.8)[l], 1), 'INTERSECTION') if l > 1 else pathops.Path(), 'UNION')
def shrink(q, k):
    e = pathops.Path(q); e.stroke(k * 2, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4); e.convertConicsToQuads(); return op(q, e, 'DIFFERENCE')
for l in range(1, 6): add(f'flame{l}', to_glyph(even(l)), LSB + S * .8 + UPM * .15)
add('oven', to_glyph(oven()), ADV); add('thermo', to_glyph(thermo()), LSB + S * .46 + UPM * .15)

# ---- ss02: pictures that count and scale, drawn on a 24-unit grid with y pointing down
from fontTools.svgLib.path import parse_path
K = S / 20
def grid(path):
    q = pathops.Path(); path.draw(TransformPen(q.getPen(), (K, 0, 0, -K, LSB, CY + 12 * K))); q.simplify(fix_winding=True); return q
def solid(d):
    q = pathops.Path(); parse_path(d, q.getPen()); q.convertConicsToQuads(); return q
def line(d, w=2.1):
    q = solid(d); q.stroke(w, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4); q.convertConicsToQuads(); q.simplify(); return q
def dot(x, y, r): return disc(x, y, r)
def ell(x, y, rx, ry):
    q = pathops.Path(); disc(0, 0, 1).draw(TransformPen(q.getPen(), (rx, 0, 0, ry, x, y))); return q
def box(x0, y0, x1, y1): return solid(f'M{x0} {y0}H{x1}V{y1}H{x0}Z')
def all_(*ps):
    o = ps[0]
    for p in ps[1:]: o = op(o, p, 'UNION')
    return o
def ring(x, y, r, w): return op(dot(x, y, r + w / 2), dot(x, y, r - w / 2), 'DIFFERENCE')
WILD = []
def pic(n, p, w): add(n, to_glyph(grid(p)), LSB + w * K); WILD.append(n)
LEVEL = {'0': 0, '18': .16, '14': .28, '13': .37, '12': .52, '23': .67, '34': .76, '1': 1,      # how full, by fraction
         '01': .12, '02': .22, '03': .33, '04': .43, '06': .61, '07': .71, '08': .8, '09': .87}      # and by tenth: 0.6 is 06
SHARE = {'18': 1 / 8, '14': 1 / 4, '13': 1 / 3, '12': 1 / 2, '23': 2 / 3, '34': 3 / 4, **{f'0{n}': n / 10 for n in (1, 2, 3, 4, 6, 7, 8, 9)}}
def level(v):                                           # the drawing nearest to a part of a whole; too little to show is '0'
    return '0' if v < .05 else min(SHARE, key=lambda k: abs(SHARE[k] - v))
CUP = 'M3 4h13.4l-1.3 15a2.2 2.2 0 0 1-2.2 2H6.5a2.2 2.2 0 0 1-2.2-2z'
for n, fr in LEVEL.items():
    if fr:
        pic('cup' + n, all_(line(CUP), line('M16.2 7.5h2.3a2.2 2.2 0 0 1 2.2 2.2v1.6a3.4 3.4 0 0 1-3.4 3.4h-1.4'), op(solid(CUP), box(0, 21 - 17 * fr, 24, 21), 'INTERSECTION')), 21.6)
        for u, w, rx, ry in (('tsp', 8, 2.7, 3.6), ('tbsp', 11, 4.3, 5.6)):
            x, y = w / 2 + .6, 22 - ry
            pic(u + n, all_(op(ell(x, y, rx + .9, ry + .9), ell(x, y, rx - .9, ry - .9), 'DIFFERENCE'), op(ell(x, y, rx, ry), box(0, y + ry - 2 * ry * fr, 24, 24), 'INTERSECTION'), line(f'M{x} {y - ry}V3.4', 1.9), line(f'M{x} 5.6V2.8', 3)), w)
def pie(a, b, r=9.6):
    p = lambda t: (12 + r * math.sin(2 * math.pi * t), 12 - r * math.cos(2 * math.pi * t)); q = pathops.Path(); e = q.getPen(); e.moveTo((12, 12))
    for i in range(41): e.lineTo(p(a + (b - a) * i / 40))
    e.closePath(); return q
pic('half', all_(ring(12, 12, 9.6, 2.1), pie(.5, 1)), 23); pic('third', all_(ring(12, 12, 9.6, 2.1), pie(0, 1 / 3)), 23)
pic('rest', all_(pie(0, .5, 10.6), *(dot(12 - 9.6 * math.sin(math.pi * i / 8), 12 - 9.6 * math.cos(math.pi * i / 8), 1.05) for i in range(1, 8))), 23)
# long waits: a dark clock with a moon for overnight; a solid calendar with a dot a day
def shifted(p, m):
    q = pathops.Path(); p.draw(TransformPen(q.getPen(), m)); return q
pic('night', op(dot(12, 12, 10.4), shifted(op(dot(0, 0, 6.7), dot(3.6, -3.6, 5.7), 'DIFFERENCE'), (1, 0, 0, 1, 11.2, 12.8)), 'DIFFERENCE'), 23)
DAYS = {1: [1], 2: [2], 3: [3], 4: [2, 2], 5: [3, 2], 6: [3, 3], 7: [4, 3], 8: [4, 4]}
for n, rows_ in DAYS.items():
    r_, gx = ((1.9, 5.3) if n < 4 else (1.6, 5) if n < 7 else (1.35, 4.5)); page_ = solid('M4.700 4H19.300A3.200 3.200 0 0 1 22.500 7.200V19.300A3.200 3.200 0 0 1 19.300 22.500H4.700A3.200 3.200 0 0 1 1.500 19.300V7.200A3.200 3.200 0 0 1 4.700 4Z')
    page_ = op(all_(page_, line('M7 1.800v3', 2.6), line('M17 1.800v3', 2.6)), box(0, 8.15, 24, 9.45), 'DIFFERENCE')
    for y_, m_ in enumerate(rows_):
        for x_ in range(m_): page_ = op(page_, dot(12 + (x_ - (m_ - 1) / 2) * gx, 15.8 + (y_ - (len(rows_) - 1) / 2) * 5, r_), 'DIFFERENCE')
    pic(f'cal{n}', page_, 23.5)
for n in (1, 2, 3):
    pic(f'oven{n}', all_(op(solid('M4 1.500H20A3 3 0 0 1 23 4.500V20A3 3 0 0 1 20 23H4A3 3 0 0 1 1 20V4.500A3 3 0 0 1 4 1.500Z'), solid('M4.500 3.500H19.500A1.400 1.400 0 0 1 21 5V19.500A1.400 1.400 0 0 1 19.500 21H4.500A1.400 1.400 0 0 1 3 19.500V5A1.400 1.400 0 0 1 4.500 3.500Z'), 'DIFFERENCE'), line('M2.500 7.800H21.500', 1.8),
        *(line(f'M{12 + (i - (n - 1) / 2) * 5:.1f} 18.600c-1.700-1.500 1.700-2.700 0-4.200s.7-2 0-2.600', 1.8) for i in range(n))), 27)
for n, h in enumerate((2.6, 5.6, 8.6, 11.4), 1): pic(f'thermo{n}', all_(line('M4.200 13.600V4.400a2.800 2.800 0 0 1 5.600 0v9.200a4.700 4.700 0 1 1-5.600 0z', 1.8), dot(7, 17.4, 3), line(f'M7 17V{16.4 - h}', 2.4)), 16)
# hours sweep a 12-hour face the way minutes sweep a 60-minute one, in a heavier rim so 3 hours can't pass for 15 minutes
def hour_face(h):
    h = min(h, 11)          # never a whole circle, which reads as a button
    return op(ring(12, 12, 9.45, 2.9), pie(0, h / 12, 7), 'UNION')
PARTS = {f'{n}{t}': n + int(t) / 10 ** len(t) for n in range(1, 11) for t in ('25', '5', '75')}          # hours175 is an hour and three quarters
for n, h in {**{n: n for n in range(1, 13)}, **PARTS}.items():
    glyf[f'hours{n}'] = to_glyph(grid(hour_face(h))); glyf[f'hours{n}'].recalcBounds(glyf); hmtx[f'hours{n}'] = (round(LSB + 23 * K + UPM * .12), glyf[f'hours{n}'].xMin)
    if f'hours{n}' not in order: order.append(f'hours{n}')
glyf['clock60'] = to_glyph(grid(hour_face(1))); glyf['clock60'].recalcBounds(glyf); hmtx['clock60'] = hmtx['hours1']          # 60 to 79 minutes
# bigger volumes, weights, small amounts and packages; anything that holds something fills to match the number
def minus(a, *ps):
    for p in ps: a = op(a, p, 'DIFFERENCE')
    return a
JUG = 'M6 6.500C6 9 2 10 2 13.500V19.700A2 2 0 0 0 4 21.700H16.500A2 2 0 0 0 18.500 19.700V13C18.500 9.500 12 9.500 12 6.500Z'
for n, fr in LEVEL.items():
    if not fr: continue
    for u, top in (('pint', 6.2), ('quart', .9)):
        w, y = 14.2, top + 7.4
        pic(u + n, all_(line(f'M2 {y}L4.600 {top + 3}H{w - 2.6}L{w} {y}V21.200H2Z', 1.9), line(f'M4.600 {top + 2.6}V{top + .9}H{w - 2.6}V{top + 2.6}', 1.9), box(2, 21.2 - (21.2 - y) * fr, w, 21.4)), w + 1.6)
    pic('gal' + n, all_(line(JUG, 1.9), line('M6 2.600H12', 2.8), line('M12.500 6H15.500A3 3 0 0 1 18.500 9V13', 1.9), op(solid(JUG), box(0, 21.7 - 15 * fr if fr < 1 else 0, 24, 24), 'INTERSECTION')), 20.5)
    bar = solid('M2.600 7.500H24.400A1.600 1.600 0 0 1 26 9.100V17.400A1.600 1.600 0 0 1 24.400 19H2.600A1.600 1.600 0 0 1 1 17.400V9.100A1.600 1.600 0 0 1 2.600 7.500Z'); cut = 1 + 25 * fr
    ticks = [line(f'M{x} 6V11.500', 1.7) for x in (5.2, 9.4, 13.5, 17.6, 21.8)]
    pic('stick' + n, all_(minus(op(bar, box(0, 0, cut, 24), 'INTERSECTION'), *ticks), line('M2.600 7.500H24.400A1.600 1.600 0 0 1 26 9.100V17.400A1.600 1.600 0 0 1 24.400 19H2.600A1.600 1.600 0 0 1 1 17.400V9.100A1.600 1.600 0 0 1 2.600 7.500Z', 1.9) if fr < 1 else ticks[0] if 0 else op(bar, box(0, 0, 0, 0), 'INTERSECTION'), *(op(t, box(cut, 7, 30, 12), 'INTERSECTION') for t in ticks)), 27.8)
pic('beaker', all_(line('M3 2.700H15.500M4.300 3V19.200A2.200 2.200 0 0 0 6.500 21.400H12.500A2.200 2.200 0 0 0 14.700 19.200V3', 1.9), line('M14.500 7H11.300M14.500 10.700H11.300', 1.7), solid('M4.300 13.200H14.700V19.200A2.200 2.200 0 0 1 12.500 21.400H6.500A2.200 2.200 0 0 1 4.300 19.200Z')), 17.6)
pic('scale', all_(line('M2.800 3.200H20.200', 2.6), line('M11.500 3.500V8', 2.4), minus(solid('M6.600 7.200H16.400A2 2 0 0 1 18.300 8.600L21.600 20A2 2 0 0 1 19.700 22.400H3.300A2 2 0 0 1 1.400 20L4.700 8.600A2 2 0 0 1 6.600 7.200Z'), dot(11.5, 14.9, 4.7)), line('M11.500 14.900L13.600 12.800', 1.8)), 23.5)
GR = [(3.4, 19.2), (9.4, 19.2), (6.4, 13.8), (12.4, 13.8), (15.4, 19.2), (9.4, 8.4)]
for n, w in ((2, 12.5), (4, 15.5), (6, 18.5)):          # smidgen, pinch and dash, centered on the capitals like every other picture
    up = (min(y for _, y in GR[:n]) + max(y for _, y in GR[:n])) / 2 - 12; pic(f'grain{n}', all_(*(dot(x, y - up, 2.3) for x, y in GR[:n])), w)
def drop(x, y, k): return solid(f'M{x} {y}C{x} {y} {x + 6 * k} {y + 7.5 * k} {x + 6 * k} {y + 12 * k}A{6 * k} {6 * k} 0 0 1 {x - 6 * k} {y + 12 * k}C{x - 6 * k} {y + 7.5 * k} {x} {y} {x} {y}Z')
pic('drop1', drop(6.6, 4.5, .95), 13.5); pic('drop3', all_(drop(10, 1.2, .55), drop(5, 11.5, .55), drop(15, 11.5, .55)), 19.5)
pic('can', all_(line('M2.500 5V19C2.500 20.600 5.500 21.800 9 21.800S15.500 20.600 15.500 19V5', 1.9), minus(ell(9, 5, 7.45, 3.65), ell(9, 5, 5.55, 1.75)), solid('M2.500 9.800C4 11 6.300 11.500 9 11.500S14 11 15.500 9.800V16.600C14 17.800 11.700 18.300 9 18.300S4 17.800 2.500 16.600Z')), 18.2)
pic('jar', all_(solid('M4.300 1.700H13.700A1.300 1.300 0 0 1 15 3V5.200H3V3A1.300 1.300 0 0 1 4.300 1.700Z'), line('M4.300 7.300C2.800 8 2.200 9 2.200 10.600V19A2.600 2.600 0 0 0 4.800 21.600H13.200A2.600 2.600 0 0 0 15.800 19V10.600C15.800 9 15.200 8 13.700 7.300Z', 1.9), solid('M2.200 13H15.800V19A2.600 2.600 0 0 1 13.200 21.600H4.800A2.600 2.600 0 0 1 2.200 19Z')), 18.6)
pic('packet', all_(line('M2.500 2.600H15.500V21.400H2.500Z', 1.9), line('M2.500 6.400H15.500', 1.7), box(5.6, 10, 12.4, 17.6)), 18.2)
for n in range(1, 6):
    a = math.radians(-120 + 60 * (n - 1)); arc = pathops.Path(); e_ = arc.getPen(); P_ = [(12 + 9.3 * math.sin(t), 13 - 9.3 * math.cos(t)) for t in (math.radians(-130 + 260 * i / 60) for i in range(61))]
    e_.moveTo(P_[0]); [e_.lineTo(q) for q in P_[1:]]; e_.endPath(); arc.stroke(2.1, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4); arc.convertConicsToQuads(); arc.simplify()
    pic(f'dial{n}', all_(arc, line(f'M12 13L{12 + 6.2 * math.sin(a):.2f} {13 - 6.2 * math.cos(a):.2f}', 2.6), dot(12, 13, 2.5)), 23.8)
pic('broil', all_(line('M4 2.500H20A2 2 0 0 1 22 4.500V20A2 2 0 0 1 20 22H4A2 2 0 0 1 2 20V4.500A2 2 0 0 1 4 2.500Z', 2), line('M6 7H18', 2.4), *(line(f'M{x} 11c-1.700 1.400 1.700 2.500 0 3.900s.6 1.900 0 2.500', 1.8) for x in (7.5, 12, 16.5))), 25)
add('gapafter', TTGlyphPen(None).glyph(), UPM * .15)

for p_ in ('pint1', 'quart1', 'gal1', 'beaker', 'scale', 'stick1', 'can', 'jar', 'packet', 'grain4', 'grain6', 'grain2', 'drop1', 'drop3', 'cup1', 'tbsp1', 'tsp1', 'cal1', 'cal7', 'cal8'): add(f'sign_{p_}', TTGlyphPen(None).glyph(), 0)
KIT = ('cup', 'tbsp', 'tsp', 'pint', 'quart', 'gal', 'stick')          # what can be partly full
for u in KIT: add(f'part_{u}', TTGlyphPen(None).glyph(), 0)
NET = reader.load(npz); LEVEL = reader.load(os.path.join(HERE, 'level.npz'))
assert not set(reader.names(NET) + reader.names(LEVEL, 1000)) & set(order), 'glyph name already taken'
for n in reader.names(NET) + reader.names(LEVEL, 1000): add(n, TTGlyphPen(None).glyph(), 0)
font.setGlyphOrder(order); glyf.glyphOrder = order; font['maxp'].numGlyphs = len(order)

# ---- the new glyphs kern like the letters they came from
kids = {}
for n, b in twin.items(): kids.setdefault(b, []).append(n)
gid = {g: i for i, g in enumerate(order)}
def widen(cov, sub=None, field=None):
    gl = cov.glyphs; rows = list(getattr(sub, field)) if sub else [None] * len(gl)
    pairs = {g: r for g, r in zip(gl, rows)}
    for g in gl:
        for k in kids.get(g, []): pairs[k] = pairs[g]
    ks = sorted(pairs, key=gid.get); cov.glyphs = ks
    if sub: setattr(sub, field, [pairs[k] for k in ks])
for lk in font['GPOS'].table.LookupList.Lookup:
    for st in lk.SubTable:
        st = getattr(st, 'ExtSubTable', st)
        if st.LookupType != 2: continue
        if st.Format == 1:
            for ps in {id(x): x for x in st.PairSet}.values():
                for r in list(ps.PairValueRecord):
                    for k in kids.get(r.SecondGlyph, []):
                        n = ot.PairValueRecord(); n.SecondGlyph, n.Value1, n.Value2 = k, r.Value1, getattr(r, 'Value2', None); ps.PairValueRecord.append(n)
                ps.PairValueRecord.sort(key=lambda r: gid[r.SecondGlyph]); ps.PairValueCount = len(ps.PairValueRecord)
            widen(st.Coverage, st, 'PairSet'); st.PairSetCount = len(st.PairSet)
        else:
            widen(st.Coverage)
            for cd in (st.ClassDef1, st.ClassDef2):
                for g, c in list(cd.classDefs.items()):
                    for k in kids.get(g, []): cd.classDefs[k] = c

# ---- setting numbers, and the pictures for what the network finds
def cls(xs): return '[' + ' '.join(xs) + ']'
tag = lambda gl, s: cls(f'{g}.{s}' for g in gl)
D = cls(DIG)
fea = ['languagesystem DFLT dflt; languagesystem latn dflt;']
allnum = NUM + SEP
N, DN = [frac[d, 'numr'] for d in DIG], [frac[d, 'dnom'] for d in DIG]
fea += [f'lookup nu {{ sub {D} by {cls(N)}; }} nu;', f'lookup dn {{ sub {D} by {cls(DN)}; }} dn;',
        f'lookup fb {{ sub {slash} by {fbar}; }} fb;', f'lookup th {{ sub [space {nb}] by thin; }} th;',
        f'lookup en {{ sub {hyph} by {dash}; }} en;', f'lookup mu {{ sub x by {times}; }} mu;']
ANY = cls(NUM)
# 1/2 -> a fraction, unless it is part of a longer number or a date; 2-3 -> 2–3; 9x13 -> 9×13
fea.append(f"""lookup setnum {{
  ignore sub [{' '.join(DIG)} {slash} period] {D}' {slash}' {D}';
  ignore sub {D}' {slash}' {D}' [{' '.join(DIG)} {slash}];
  sub {D}' lookup nu {slash}' lookup fb {D}' lookup dn;
}} setnum;
lookup setnum2 {{ sub {D} [space {nb}]' lookup th {cls(N + VULGAR)}; }} setnum2;
lookup setnum3 {{ sub {ANY} {hyph}' lookup en {ANY}; sub {D} x' lookup mu {D}; }} setnum3;""")

fea.append('feature calt { lookup setnum; lookup setnum2; lookup setnum3; } calt;')

# the word at the cursor: up to three letters of it, on their own, could be anything ("T" is a tablespoon or the start of "Toss"), so they stay plain until something follows
have = set(font.getGlyphOrder()); AL = {c: [c] + [f'{c}.{s}' for s in 'bmthfoi' if f'{c}.{s}' in have] for c in LOW + UP}; LA = cls(x for v in AL.values() for x in v)
OTHER = cls(sorted({g for g in have if g.split('.')[0] not in AL and not re.match(r'(blank|spent|clock|hours|cal|oven|thermo|flame|gapafter|[wfebo]\d+$|\.)', g)}))
ONB = cls(sorted(g for g in have if g.split('.')[0] in ('space', nb, hyph, dash, cmap[0xB0], cmap.get(0xBA, '')) and '.' in g and g.rsplit('.', 1)[1] in 'bmthfoi') + sorted(g for g in have if g.split('.')[0] in DIG or g.split('.')[0] == slash))
any_ = lambda c: cls(AL[c] + AL[c.upper()]); short = []
for n in range(3): short.append(f"  ignore sub {LA}' {' '.join([LA] * n)} {OTHER};"); short.append(f"  ignore sub {ONB} {' '.join([LA] * n)} {LA}';")
short += [f"  ignore sub {LA}' {LA} {LA} {LA};", f"  ignore sub {LA} {LA}' {LA} {LA};", f"  ignore sub {LA} {LA} {LA}' {LA};", f"  ignore sub {LA} {LA} {LA} {LA}';"]
for w in ('low', 'one', 'two', 'six', 'ten'): short += [f"  ignore sub {' '.join(any_(x) + (chr(39) if j == k else '') for j, x in enumerate(w))};" for k in range(3)]
fea.append('lookup fresh {\n' + '\n'.join(short) + '\n' + '\n'.join(f"  sub {x}' by {c};" for c, v in AL.items() for x in v[1:]) + '\n} fresh;\nfeature calt { lookup fresh; } calt;')

# 1,5 and .5: the network leaves the comma, or a point in front, out of the number, so they join it here and the picture goes before the whole of it
DS = {s: cls(f'{g}.{s}' for g in DIG) for s in 'bth'}
for s in 'bth': fea.append(f"lookup dot_{s} {{ sub {dot_} by {dot_}.{s}; }} dot_{s};\nlookup comma_{s} {{ {' '.join(f'sub {g} by {comma}.{s};' for g in (comma, *(f'{comma}.{x}' for x in 'bth' if x != s)))} }} comma_{s};")
fea.append(f"lookup joined {{\n  ignore sub {cls([x for v in AL.values() for x in v] + [g for g in sorted(have) if g.split('.')[0] in NUM])} {dot_}';\n"
    + '\n'.join(f"  sub {dot_}' lookup dot_{s} {DS[s]};\n  sub {DS[s]} [{' '.join([comma, *(f'{comma}.{x}' for x in 'bth')])}]' lookup comma_{s} {DS[s]};" for s in 'bth') + '\n} joined;\nfeature ss01 { lookup joined; } ss01;')

# pictures: the first number of a run says how full the clock is
for m in range(1, 61):
    d = DIG[m // 10] if m >= 10 else DIG[m]
    fea.append(f'lookup c{m} {{ sub {d}.t by clock{m} {d}.t; }} c{m};')
def every(gl, s, pic): return '\n'.join(f'  sub {g}.{s} by {pic} {g}.{s};' for g in gl)
start = [g for g in NUM if g not in DN] + [dot_]
fea.append('lookup c_full {\n' + every(start, 'h', 'clock60') + '\n' + every(start, 't', 'clock60') + '\n} c_full;')
fea.append('lookup c_half {\n' + every(start, 't', 'clock1') + '\n} c_half;')
fea.append('lookup p_oven {\n' + every(DIG, 'o', 'oven') + '\n} p_oven;\nlookup p_thermo {\n' + every(DIG, 'o', 'thermo') + '\n' + every(DIG, 'i', 'thermo') + '\n} p_thermo;')
T, H, O = (tag(NUM, s) for s in 'tho'); Dt, Do = tag(DIG, 't'), tag(DIG, 'o'); 
styles = lambda c: cls(sorted(g for g in have if re.fullmatch(re.escape(cmap[ord(c)]) + r'(\.[bthofmi])?', g)))          # a character in every kind of mark, or none
def once(s, first):                                     # one picture per range: "8-10 minutes", "1 1/2 hours", "10 to 12", "1 hour 20"
    n, sp = tag(NUM, s), cls(f'{g}.{s if s not in "oi" else "f"}' for g in ('space', nb)); sep = cls([f'{g}.{s}' for g in SEP] + ([f'space.f', f'{nb}.f', f'{hyph}.f'] if s in 'oi' else []))
    let_ = lambda c: f'{c}.f' if s in 'oi' else f'{c}.b'
    any_ = cls(sorted({g for g in have if re.fullmatch(f'(space|{nb})(\\.[bth])?', g)}))
    dots = cls(f'{dot_}.{x}' for x in 'bth'); nums = cls(sorted({f'{g}.{x}' for g in NUM for x in 'bth'} & have))
    return (f"  ignore sub {dots} {first}'; ignore sub {nums} {dots}'; ignore sub {nums} {styles(':')} {first}'; ignore sub {LA} {dot_}.{s}';\n" if s in 'bth' else '') + ''.join(f"  ignore sub {b} {first}';\n" for b in (n, f'{n} {sep}', f"{n} {sp} {let_('t')} {let_('o')} {sp}", f"{n} {sp} {let_('o')} {let_('r')} {sp}", f"[u.b h.b] r.b {sp}", f"[u.b h.b] r.b s.b {sp}", f"{n} [h.b space.h {nb}.h] {sp}", f"{n} h.b", f"{n} {sp} h.b {sp}", *(f"{u} {any_} [a a.b] [n n.b] [d d.b] {any_}" for u in ('u.b r.b', 'r.b s.b', 'h.b r.b')))[:4 if s in 'oi' else 12])
# a picture is refused when the letter after its number belongs to another kind of thing: no clock on "68C" or "20 coworkers", no thermometer on "200 g" or "5 minutes"
def but(s, first, follow):
    gp = cls(f'{g}{x}' for g in ('space', nb) for x in ('', *(f'.{y}' for y in 'bthof')) if g + x in have); d = cls(f'{g}.{s}' for g in DIG)
    return ''.join(f"  ignore sub {first}' {' '.join([d] * n + g)} {follow};\n" for n in range(3) for g in ([], [gp]))
marks = lambda w: cls(sorted(g for g in have if g.split('.')[0] in w and re.fullmatch(r'[A-Za-z]+(\.[bthofmi])?', g)))
DEGS = cls(sorted(g for g in have if g.split('.')[0] in ('C', 'F', deg) and re.fullmatch(r'\w+(\.[bthofmi])?', g)) + list('cfgklp'))
st = [once('t', tag(start, 't')) + but('t', tag(start, 't'), DEGS)]
st += [f"  sub {Dt}' lookup c_half {m}{g}s.b e.b c.b;" for m in ('', Dt + " ") for g in ('', f"[space.t {nb}.t space.b {nb}.b] ")]          # "30 seconds to 1 minute"
st.append(f"  sub {Dt}' lookup c_full {Dt}' {Dt}';")
for a in range(1, 10):
    for b in range(10):
        m = a * 10 + b; st.append(f"  sub {DIG[a]}.t' lookup {'c%d' % m if m <= 60 else 'c_full'} {DIG[b]}.t';")
st += [f"  sub {DIG[m]}.t' lookup c{m};" for m in range(1, 10)] + [f"  sub {tag(start, 't')}' lookup c_half;"]
# "3 days or 15m" reads as one stretch of minutes, so each number takes its kind of time from its own unit
to = lambda s, t: [f'{g}.{t}' for g in NUM + SEP if f'{g}.{s}' in have and f'{g}.{t}' in have]
KT = {(s, t): f'as_{s}{t}' for s, t in (('t', 'h'), ('t', 'b'), ('h', 't'), ('h', 'b'))}
for (s, t), n in KT.items(): fea.append(f"lookup {n} {{ {' '.join(f'sub {g[:-2]}.{s} by {g};' for g in to(s, t) if g.rsplit('.', 1)[0] not in ('space', nb))} }} {n};")
UT = {'h': ('h.b o.b', 'h.b r.b'), 't': ('m.b i.b',), 'b': ('d.b a.b', 'w.b e.b', 'w.b k.b', 'm.b o.b', 's.b e.b', 'y.b e.b')}; sr = []
for (s, t), n in KT.items():
    D_ = cls(f'{g}.{s}' for g in NUM if f'{g}.{s}' in have and f'{g}.{t}' in have and g not in ('space', nb)); G_ = f'[{" ".join(sorted({f"{g}.{x}" for g in ("space", nb) for x in "bth"} & have))}]'
    J_ = cls(f'{g}.{x}' for g in NUM + SEP for x in {s, 'b'} if f'{g}.{x}' in have); OR_ = [f'{G_} {w} {G_}' for w in ('t.b o.b', 'o.b r.b')]
    for run_ in [' '.join([J_] * i) for i in range(6)] + [' '.join([J_] * i + [o] + [J_] * j) for o in OR_ for i in range(3) for j in (1, 2)]:
        for u in UT[t]: sr += [f"  sub {D_}' lookup {n} {run_} {g} {u};" for g in ('', G_)]
sp2 = []
for t in 'thb':                                          # and the space before the unit goes along
    fr = [f'{g}.{x}' for g in ('space', nb) for x in 'bth' if x != t and f'{g}.{x}' in have and f'{g}.{t}' in have]
    if fr: fea.append(f"lookup sp_{t} {{ {' '.join(f'sub {x} by {x[:-1]}{t};' for x in fr)} }} sp_{t};"); sp2 += [f"  sub {cls(f'{g}.{t}' for g in NUM if f'{g}.{t}' in have)} {cls(fr)}' lookup sp_{t} {u};" for u in UT[t]]
gh = f'[{" ".join(sorted({f"{g}.{x}" for g in ("space", nb) for x in "bth"} & have))}]'; dh = cls(f'{g}.h' for g in DIG)
sr = [f"  ignore sub [h.b r.b s.b] {m} {dh}';" for m in ('', gh, dh, f'{gh} {dh}')] + sr          # "1 hr 20 min" is one wait with one picture
fea.append('lookup sorts {\n' + '\n'.join(sr) + '\n} sorts;')
fea.append('lookup sorts_ {\n' + '\n'.join(sp2) + '\n} sorts_;')
fea.append('lookup clocks {\n' + '\n'.join(st) + '\n} clocks;')
kitch = lambda s: ' '.join(f"ignore sub {tag(start, s)}' [space.{s} {nb}.{s} space.b {nb}.b] {u};" for u in ('c.b u.b', 't.b b.b', 't.b s.b', 't.b e.b'))      # never a clock on a cup or a spoon
fea.append(f"lookup clocksh {{ {once('h', tag(start, 'h'))} {but('h', tag(start, 'h'), DEGS)} {kitch('h')} sub {tag(start, 'h')}' lookup c_full; }} clocksh;")
ANYG = cls(sorted({g for g in font.getGlyphOrder() if not re.match(r'(space|blank|spent|clock|hours|cal|oven|thermo|flame|gapafter|[wfebo]\d+$|\.)', g) and g != nb and not g.startswith(nb + '.') and g.split('.')[0] not in NUM}))
Nth = cls(sorted({f'{g}.{s}' for g in NUM for s in 'th'} & set(font.getGlyphOrder()))); CK = cls(f'clock{n}' for n in range(1, 61)); GP = cls(x for x in font.getGlyphOrder() if re.fullmatch(f'(space|{nb})(\\.[bth])?', x))
fea.append('lookup early {\n' + '\n'.join(f"  ignore sub {CK}' {' '.join([Nth] * n + s)} {ANYG};" for n in range(1, 6) for s in ([], [GP]) if s or n < 5)
    + '\n' + '\n'.join(f"  ignore sub {CK}' [{dot_}.t {dot_}.h] {' '.join([Nth] * n + s)} {ANYG};" for n in range(1, 4) for s in ([], [GP])) + f"\n  sub {CK}' by spent;\n}} early;")          # a number still being typed gets its clock when the unit starts
hot = cls(d + '.o' for d in DIG[2:])
CEL = [f"{deg}.b' C.f'", "C.f'", f"[space.f {nb}.f space.b {nb}.b]' {deg}.b' C.f'", f"[space.f {nb}.f]' C.f'", f"[space.f {nb}.f]' " + ' '.join(f"{c}.f'" for c in 'degrees') + f" [space.f {nb}.f]' C.f'"]          # 180°C, 180C, 180 °C, 180 C
ov = lambda s, *g: f"sub {s}' lookup p_oven " + ' '.join(x if x.endswith("'") else x + "'" for x in g) + ';'
fea.append(f"lookup temps {{ {once('o', Do)} {but('o', Do, cls(marks('gmklspy')[1:-1].split() + [c for c in 'ABDEGHIJKLMNOPQRSTUVWXYZ']))} ignore sub {Do}' {Do} {Do} {cls(sorted(g for g in have if g.split('.')[0] in (hyph, dash)))} {' '.join([cls(sorted(g for g in have if g.split('.')[0] in DIG))] * 4)}; ignore sub r.f k.f [space.f {nb}.f] {Do}'; ignore sub d.f [space.f {nb}.f] {Do}'; "
    + ' '.join(ov('one.o', tag(DIG[2:], 'o'), Do, c) + ' ' + ov('two.o', Do, Do, c) for c in CEL)          # an oven from 120°C or 250°F up; below that it is a food, oil or water, so a thermometer
    + f" {ov('two.o', tag(DIG[5:], 'o'), Do)} {ov(tag(DIG[3:], 'o'), Do, Do)} sub {Do}' lookup p_thermo {Do}' {Do}'; sub {Do}' lookup p_thermo {Do}' [{deg}.b C.f F.f c.f f.f space.f {nb}.f {hyph}.f {dash}.f]; sub {Do}' lookup p_thermo {deg}.b; }} temps;")
Di = tag(DIG, 'i'); fea.append(f"lookup inside {{ {once('i', Di)} ignore sub d.f [space.f {nb}.f] {Di}'; sub {Di}' lookup p_thermo; }} inside;")
fea.append('feature ss01 { lookup sorts; lookup sorts_; lookup clocks; lookup clocksh; lookup early; lookup temps; lookup inside; } ss01;')          # spelled-out times and temperatures join below

# flames, once the network has found a heat level
def f_(w): return [('space' if c == ' ' else hyph if c == '-' else c) + '.f' for c in w]
alt = {f'space.f': f'[space.f {nb}.f]', f'{hyph}.f': f'[space.f {hyph}.f]'}
F = cls(c + '.f' for c in LOW + UP + ['space', nb, hyph])
def gaps(s): return cls(f'{g}.{x}' for g in ('space', nb) for x in (s if s in 'fm' else 'bth'))
for l in range(1, 6): fea.append(f'lookup fl{l} {{ ' + ' '.join(f'sub {c}.f by flame{l} {c}.f;' for c in 'lmhg') + f' }} fl{l};')
nob = ' '.join(f"ignore sub {w_[0]}.f' {' '.join(c + '.f' for c in w_[1:])} [space.f {nb}.f] {z};" for w_ in ('low', 'medium', 'high') for z in ('b.f o.f i.f l.f', 's.f i.f m.f'))     # "a low boil" is not a stove setting
nob += f" ignore sub r.f [space.f {nb}.f] o.f n.f [space.f {nb}.f] h.f'; ignore sub [l.f h.f]' [o.f i.f] [w.f g.f] [space.f {nb}.f] b.f r.f; ignore sub l.f' o.f w.f [space.f {nb}.f] b.f r.f; ignore sub h.f' i.f g.f h.f [space.f {nb}.f] b.f r.f;"
nob += f" ignore sub t.f e.f l.f y.f [space.f {nb}.f] [l.f h.f]'; ignore sub m.f' e.f d.f i.f u.f m.f [{hyph}.f space.f {nb}.f] h.f o.f t.f; ignore sub m.f' o.f d.f e.f r.f a.f t.f e.f {gaps("f")} [o o.f] [v v.f];"
def halves(s):                                            # only one half of "medium-low" is marked: "medium" would be the wrong level, so no picture
    o = lambda c: cls(sorted(g for g in have if g.split('.')[0] == c and g != f'{c}.{s}' and re.fullmatch(r'\w(\.[bthofmi])?', g))); a = lambda c: cls(sorted(g for g in have if g.split('.')[0] == c and re.fullmatch(r'\w(\.[bthofmi])?', g)))
    j = cls(sorted(g for g in have if g.split('.')[0] in ('space', nb, hyph) and re.fullmatch(r'[^.]+(\.[bthofmi])?', g))); m = [f'{c}.{s}' for c in 'medium']; M = f'[m.{s} M.{s}]'
    k = cls(sorted(g for g in have if g.split('.')[0] in ('space', nb, hyph) and not g.endswith('.' + s) and re.fullmatch(r'[^.]+(\.[bthofmi])?', g)))          # or both halves are, but not the hyphen
    return ' '.join(f"ignore sub {M}' {' '.join(m[1:])} {j} {o(p)} {a(q)}; ignore sub {a('u')} {o('m')} {j} {p}.{s}'; ignore sub {M}' {' '.join(m[1:])} {k} {p}.{s}; ignore sub u.{s} m.{s} {k} {p}.{s}';" for p, q in ('lo', 'hi'))
fea.append(f'lookup flames {{ {nob} {halves('f')} ignore sub {cls(c + ".f" for c in LOW + UP)} {hyph}.f [l.f h.f]\'; ignore sub {cls(c + ".f" for c in LOW + UP)} [{" ".join(c + ".f" for c in "lmh")}]\'; ignore sub [m.f o.f] [space.f {nb}.f] [{" ".join(c + ".f" for c in "lmh")}]\';')
for w, l in (('low to medium', 2), ('medium to high', 4), ('moderately low', 2), ('moderately high', 4), ('moderate', 3), ('gentle heat', 1), ('med-low', 2), ('med-high', 4), ('medium-low', 2), ('medium-high', 4), ('medium', 3), ('med', 3), ('high', 5), ('low', 1)):
    g = [alt.get(x, x) for x in f_(w)]; fea.append(f"  sub {g[0]}' lookup fl{l} " + ' '.join(x + "'" for x in g[1:]) + ';')
fea.append('} flames;\nfeature ss01 { lookup flames; } ss01;')

# ss02: the network says "this is an amount"; the digits and the unit it marked say how much to draw
made = {}
FIRST = [g + '.b' for g in start]
def put(*pics, before=None, gap=True):
    k = (pics, before, gap)
    if k not in made:
        made[k] = f'pic{len(made)}'; fea.append(f'lookup {made[k]} {{ ' + ' '.join(f"sub {g} by {' '.join(pics)} {'gapafter ' if gap else ''}{g};" for g in (before or FIRST)) + f' }} {made[k]};')
    return made[k]
SP, AB = cls(['space.b', f'{nb}.b']), cls(['space.b', f'{nb}.b', f'{hyph}.b', f'{dash}.b'])
w_ = lambda w, s='b': [f'{c}.{s}' for c in w]
loose = lambda w: [f'[{c} {c}.b]' for c in w]
TWO = {}                                                # the first two decimals: {(first, level): [second digits]}; one alone reads as if a zero followed
for a in range(10):
    for b in range(10): TWO.setdefault((a, level((a * 10 + b) / 100)), []).append(DIG[b])
def parts(s, most=9):                                   # every part of a whole written as a fraction: (glyphs, its value)
    for g, c in zip(VULGAR, '¼½¾⅓⅔⅛⅜⅝⅞'): yield [f'{g}.{s}'], unicodedata.numeric(c)
    for d in range(2, most + 1):
        for n in range(1, d): yield [f"{frac[DIG[n], 'numr']}.{s}", f'{fbar}.{s}', f"{frac[DIG[d], 'dnom']}.{s}"], n / d
# first a plain cup, spoon, cube... in front of a number with that unit; then the number says how many and how full
Q = tag([g for g in NUM + SEP if g not in ('space', nb)], 'b'); B1 = tag(NUM, 'b')
runs_ = [[Q] * i for i in range(7)] + [[Q] * i + [SP, 't.b', 'o.b', SP] + [Q] * j for i in range(2) for j in range(1, 4)]
G1 = cls(FIRST); GAP = f'[space {nb} space.b {nb}.b]'; rules = []
HARD = cls(c + '.b' for c in LOW + UP)
UNITS = [(w, p) for p, W_ in (('pint1', 'pint pt'), ('quart1', 'quart qt'), ('gal1', 'gal'), ('beaker', 'fl ml mL millil liter litre dl dL decil cl centil'), ('scale', 'oz ounce lb pound kg kilo gram gm gr'), ('stick1', 'stick'), ('can', 'can tin'), ('jar', 'jar'),
         ('packet', 'packet package pkg envelope sachet'), ('grain4', 'pinch'), ('grain6', 'dash'), ('grain2', 'smidg'), ('drop1', 'drop'), ('drop3', 'splash drizzle glug squeeze')) for w in W_.split()]
MOD = 'heaping heaped rounded level scant generous packed'.split()
LP, RP, SL, DOT = (f'[{g} {g}.b]' for g in (cmap[0x28], cmap[0x29], slash, cmap[0x2E]))
KITW = [('cup', 'cup1'), ('tbsp', 'tbsp1'), ('Tbsp', 'tbsp1'), ('tbs', 'tbsp1'), ('Tbs', 'tbsp1'), ('tbl', 'tbsp1'), ('tablesp', 'tbsp1'), ('tsp', 'tsp1'), ('teasp', 'tsp1')]
# step 1: a mark in front of each unit the network made bold. step 2: the number before a mark gets its picture. step 3: the marks go
mark = {}; mr = [f"  ignore sub {HARD} {HARD}'; ignore sub g.b' r.b i.b; ignore sub q.b' u.b a.b r.b t.b e.b; ignore sub c.b' l.b o.b; "]
def sign(p, first):
    if p not in mark: mark[p] = [f'sign_{p}', set()]
    mark[p][1].add(first); return f'mk_{p}'
for w, p in (('can', 'can'), ('tin', 'can'), ('jar', 'jar'), ('pack', 'packet'), ('envelope', 'packet')):          # 1 (14-oz) can, 1 14-ounce can
    for i in (1, 2, 3):
        for s in ([AB], []):
            for u in ('oz', 'ounce', 'g'):
                q = ' '.join([Q] * i + s + w_(u)); lp = cmap[0x28]
                for v in (lp, lp + '.b'): mr.append(f"  sub {v}' lookup {sign(p, v)} {q} {RP} {SP} {' '.join(w_(w))};")
                for d in DIG[1:]: mr.append(f"  sub {G1} {SP} {d}.b' lookup {sign(p, d + '.b')} {' '.join([Q] * (i - 1) + s + w_(u))} {SP} {' '.join(w_(w))};") if i < 4 and w == 'can' else None
for m in MOD:
    for u, p in KITW[:2] + KITW[6:]: mr.append(f"  sub {m[0]}.b' lookup {sign(p, m[0] + '.b')} {' '.join(w_(m)[1:])} {SP} {' '.join(w_(u))};")
mr.append('  subtable;')
for w, p in KITW + [('day', 'cal1'), ('week', 'cal7'), ('wk', 'cal7'), ('month', 'cal8'), ('mos', 'cal8'), ('year', 'cal8'), ('dsp', 'tbsp1'), ('dessertsp', 'tbsp1'), ('spoonful', 'tbsp1')] + UNITS: mr.append(f"  sub {w[0]}.b' lookup {sign(p, w[0] + '.b')} {' '.join(w_(w)[1:])};")
mr.append('  subtable;')
HALF = {'cup': 'cu', 'cal1': 'da', 'cal7': 'we wee', 'cal8': 'mo mon mont ye yea', 'tbsp1': 'ta tab tabl table tables tb', 'tsp1': 'te tea teas ts', 'pint1': '', 'quart1': 'qu qua quar', 'gal1': '', 'stick1': 'sti stic', 'scale': 'ou oun ounc po pou poun gra kil', 'beaker': 'lit lite mil mill', 'cup1': 'cu', 'grain4': 'pinc', 'drop1': 'dro', 'drop3': 'spl spla splas driz drizz'}
for p, W_ in HALF.items():                               # a unit still being typed keeps its picture: 2 cu, 3 tabl, 2 da
    for w in W_.split():
        if p != 'cup': q = [c + '.b' for c in w]; mr.append(f"  ignore sub {q[0]}' {' '.join(q[1:])} {HARD}; sub {q[0]}' lookup {sign(p, q[0])} {' '.join(q[1:])};")
mr.append('  subtable;')
for w, p in (('c', 'cup1'), ('C', 'cup1'), ('T', 'tbsp1'), ('t', 'tsp1'), ('d', 'cal1'), ('l', 'beaker'), ('L', 'beaker'), ('g', 'scale')): mr.append(f"  ignore sub {w}.b' {HARD}; sub [{B1[1:-1]} {SP[1:-1]}] {w}.b' lookup {sign(p, w + '.b')};")          # clipped: 2c, 1T, 3d
for m, L_ in mark.values(): fea.append(f"lookup mk_{m[5:]} {{ {' '.join(f'sub {x} by {m} {x};' for x in sorted(L_))} }} mk_{m[5:]};")
fea.append('lookup signs {\n' + '\n'.join(mr) + '\n} signs;')
runs2 = [[Q] * i for i in range(7)] + [[Q] * i + [SP, *j, SP] + [Q] * k for j in (['t.b', 'o.b'], ['o.b', 'r.b']) for i in range(4) for k in range(1, 4)]
rules = [f"  ignore sub {x} {G1}';" for x in (f'{Q} {SP} {LP}', f"{Q} {SP} {cls(m for m, _ in mark.values())} {LP}", f'{HARD} {SP} {LP}', f'{HARD} {DOT} {SP} {LP}', f'{HARD} [space {nb}] {LP}', SL, f'l.b b.b {SP}', f'l.b b.b s.b {SP}', f'l.b b.b {DOT} {SP}', f'u.b n.b d.b {SP}', f'u.b n.b d.b s.b {SP}')]
R2 = [f"  sub {G1}' lookup {put(p)} {' '.join(m + s + [mark[p][0]])};" for m in runs2 for s in ([SP], []) for p in mark]
OFA = [f"[space {nb} space.b {nb}.b]", '[o o.b]', '[f f.b]', f"[space {nb} space.b {nb}.b]", 'a.b', SP]          # 1/2 of a cup
R2 += [f"  sub {G1}' lookup {put(p)} {' '.join(m + OFA + [mark[p][0]])};" for m in ([], [f'{fbar}.b', tag(DN, 'b')]) for p in mark]
rules += [y for i in range(0, len(R2), 160) for y in ['  subtable;', *R2[i:i + 160]]]
fea.append('lookup units {\n' + once('b', G1) + f"  ignore sub b y [space {nb}] {G1}';\n" + '\n'.join(rules) + '\n} units;')
fea.append('lookup unsign { ' + ' '.join(f'sub {m} {x} by {x};' for m, L_ in mark.values() for x in sorted(L_)) + ' } unsign;')
rules = [f"  sub {G1}' lookup {put('clock1', gap=False)} {' '.join(m + s + w_('sec'))};" for m in runs_ for s in ([SP], [])] + [f"  ignore sub {G1}' {' '.join(m + s + ['s.b', 'e.b', HARD])};" for m in runs_ for s in ([SP], [])] + [f"  sub {G1}' lookup {put('clock1', gap=False)} {' '.join(m + s + w_('se'))};" for m in runs_ for s in ([SP], [])] + [f"  ignore sub {G1}' {' '.join(m + s + ['s.b', HARD])};" for m in runs_ for s in ([SP], [])] + [f"  sub {G1}' lookup {put('clock1', gap=False)} {' '.join(m + s + ['s.b'])};" for m in runs_ for s in ([SP], [])]
fea.append('lookup seconds {\n' + once('b', G1) + '\n'.join(rules) + '\n} seconds;\nfeature ss01 { lookup seconds; } ss01;')
split = lambda r, n=120: [y for i in range(0, len(r), n) for y in ['  subtable;', *r[i:i + n]]][1:]          # one subtable has room for only so many rules
# the whole number says how many, and leaves a blank for the part; then the part fills the blank: 1.6 cups, 0.25 tsp, .5 cup, 1,5 cups, 2 3/8 cups
rules, grown = [], {}; PT, ANYD = f'[{dot_}.b {comma}.b]', tag(DIG, 'b'); num_, den_ = (tag([frac[d, t] for d in DIG], 'b') for t in ('numr', 'dnom'))
def grow(n, part, g):                                   # n whole ones, and a part, in front of a number that starts with g
    m = {'cal1': [f'cal{min(n, 8)}']} if n else {}
    if n + part <= 4: m |= {u + '1': [u + '1'] * n + [f'part_{u}'] * part for u in KIT}
    else: rules.append(f"  ignore sub {cls(u + '1' for u in KIT)}' gapafter {g};")          # past four, one picture stands for all
    if not m: return
    if str(m) not in grown:
        grown[str(m)] = f'grow{len(grown)}'; fea.append(f'lookup {grown[str(m)]} {{ ' + ' '.join(f"sub {a} by {' '.join(b)};" for a, b in m.items()) + f' }} {grown[str(m)]};')
    rules.append(f"  sub {cls(m)}' lookup {grown[str(m)]} gapafter {g};")
FR_ = [tag(VULGAR, 'b'), f'{num_} {fbar}.b {den_}']
for g in (*FR_, f'{dot_}.b'): grow(0, 1, g)
for n in range(10):
    d = DIG[n] + '.b'
    if n:
        for g in FR_: grow(n, 1, f'{d} {g}'); grow(n, 1, f'{d} thin.b {g}'); grow(n, 1, f'{d} [{hyph}.b {dash}.b] {g}')
        grow(1000, 0, f'{d} {comma}.b {ANYD} {ANYD} {ANYD}')          # 1,500 is a thousand and a half
        grow(n, 0, f"{d} {PT} zero.b {tag(TWO[0, '0'], 'b')}"); grow(n, 1, f'{d} {PT} zero.b {ANYD}'); grow(n, 0, f'{d} {PT} zero.b')
    grow(n, 1, f'{d} {PT} {ANYD}')
    if n: grow(10, 0, f'{d} {ANYD}'); grow(n, 0, d)
for k in SHARE: fea.append(f'lookup fill{k} {{ ' + ' '.join(f'sub part_{u} by {u}{k};' for u in KIT) + f' }} fill{k};')
fills = [(f'{w}{" ".join(g)}', level(v)) for g, v in parts('b') for w in ('', ANYD + ' ', ANYD + ' thin.b ', f'{ANYD} [{hyph}.b {dash}.b] ')]
for w in (f'{dot_}.b', f'{ANYD} {PT}'): fills += [(f"{w} {DIG[a]}.b {tag(L_, 'b')}", k if k != '0' else '01') for (a, k), L_ in TWO.items()] + [(f'{w} {DIG[a]}.b', level(a / 10) if a else '01') for a in range(10)]
fills = [f"  sub {cls('part_' + u for u in KIT)}' lookup fill{k} gapafter {g};" for g, k in fills]
fea.append('lookup to_cal8 { sub cal7 by cal8; } to_cal8;')
rules += [f"  sub cal7' lookup to_cal8 gapafter {cls(d + '.b' for d in DIG[2:])};", f"  sub cal7' lookup to_cal8 gapafter one.b {tag(DIG, 'b')};"]
fea.append('lookup counts {\n' + '\n'.join(split(rules)) + '\n} counts;\nlookup fills {\n' + '\n'.join(split(fills)) + '\n} fills;')
def joins(s): return cls(f'{g}.{x}' for g in (hyph, dash) for x in (s if s in 'fm' else 'bth'))
ANYGAP = cls(sorted(g for g in have if re.fullmatch(f'(space|{nb})(\\.[bth])?', g)))
OF = '\1\2\3\1'                                        # " of ", which the network may leave plain
def words(name, s, entries, gap=True, feature=None):                            # a picture before a marked phrase
    letters = cls(c + '.' + s for c in LOW + UP); gl = lambda p: [ANYGAP if c == '\1' else '[o o.b]' if c == '\2' else '[f f.b]' if c == '\3' else gaps(s) if c == ' ' else joins(s) if c == '-' else f'{c}.{s}' for c in p]; r_ = [f"  ignore sub {letters} {letters}';"]
    for p, pc in entries:
        g = gl(p); both = (g[0], f'{p[0].upper()}.{s}'); g[0] = cls(both)          # a sentence may start with it
        if p.endswith(' quart'): r_.append(f"  ignore sub {g[0]}' {' '.join(g[1:])} e.{s};")          # "a quarter" is no quart
        r_.append(f"  sub {g[0]}' lookup {put(*(pc if isinstance(pc, tuple) else (pc,)), before=both, gap=gap)} {' '.join(g[1:])};")
    r_ = [r_[0]] + [y for i in range(1, len(r_), 120) for y in ['  subtable;', *r_[i:i + 120]]]          # rules that share a class layout pack into one subtable
    fea.append(f'lookup {name} {{\n' + '\n'.join(r_) + f'\n}} {name};')
put('rest', before=('r.b',))
words('parts', 'b', [('the remaining', 'rest'), ('the rest', 'rest'), ('the other half', 'rest'), ('half', 'half'), ('a third', 'third'), ('one third', 'third')])
fea[-1] = fea[-1].replace("  sub [t.b T.b]'", f"  ignore sub t.b h.b e.b [space.b {nb}.b] r.b' e.b;\n  ignore sub o.b t.b h.b e.b r.b [space.b {nb}.b] h.b' a.b;\n  sub [t.b T.b]'", 1).replace('\n} parts;', "\n  sub r.b' lookup " + put('rest', before=('r.b',)) + " e.b m.b a.b i.b n.b;\n} parts;")
fea[-1] = fea[-1].replace("{\n", "{\n" + f"  ignore sub h.b' a.b l.b f.b [space.b space.t space.h {nb}.b {nb}.t {nb}.h] a.b; ignore sub [a.b o.b]' [space.b {nb}.b] t.b h.b i.b r.b d.b [space.b {nb}.b] o.b f.b [space.b {nb}.b] a.b;\n", 1)      # "half an hour" and "half a cup" have pictures of their own
words('night_', 'b', [('overnight', 'night')])
# the same pictures for numbers written as words: "nine minutes", "half an hour", "a cup", "three hundred degrees"
ONES = 'one two three four five six seven eight nine ten eleven twelve'.split(); NW = {w: i + 1 for i, w in enumerate(ONES)} | {'fifteen': 15, 'eighteen': 18, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'ninety': 90}
NW |= {f'{t}-five': NW[t] + 5 for t in ('twenty', 'thirty', 'forty', 'fifty')}; WORD = {v: k for k, v in NW.items()}
pairs = [(a, b) for a in NW.values() for b in NW.values() if b - a in (1, 2, 5, 10, 15) and (a < 13 or a % 5 == 0)]
def spelled(unit, pic_, top=99):                       # "nine min", "five to six min", "three or four min"
    P = [(f'{WORD[a]} {j} {WORD[b]} {unit}', pic_(a)) for a, b in pairs if a <= top for j in ('to', 'or')]
    return P + [(f'{w} {unit}', pic_(n)) for w, n in NW.items() if n <= top]
clk = lambda n: f'clock{min(n, 60)}' if n < 80 else 'hours15'
def spare(L, s='b'):                                    # one picture per phrase: not again at "six" in "five to six", at "four" in "twenty-four", at "an hour" in "half an hour"
    e = cls(f'{c}.{s}' for c in 'eorntxy'); sp = gaps(s); hy = joins(s); x = cls(sorted({f'{p[0]}.{s}' for p, _ in L} | {f'{p[0].upper()}.{s}' for p, _ in L}))
    return f"  ignore sub {e} {sp} t.{s} o.{s} {sp} {x}'; ignore sub {e} {sp} o.{s} r.{s} {sp} {x}'; ignore sub {hy} {x}'; ignore sub f.{s} {sp} a.{s}'; ignore sub a.{s} {sp} [f.{s} q.{s} h.{s}]'; ignore sub o.{s} n.{s} {sp} h.{s}' a.{s}; ignore sub o.{s} n.{s} e.{s} {sp} [h.{s} q.{s}]' [a.{s} u.{s}]; ignore sub [f.{s} s.{s} d.{s} r.{s} {' '.join(f'{g}.{s}' for g in [*DN, *VULGAR] if f'{g}.{s}' in have)}] {ANYGAP} [o o.{s}] [f f.{s}] {ANYGAP} a.{s}';\n"
def family(name, s, L, gap, feature):
    L = sorted(dict(L).items(), key=lambda e: -len(e[0])); words(name, s, L, gap); fea[-1] = fea[-1].replace(f'lookup {name} {{\n', f'lookup {name} {{\n' + spare(L, s), 1); 
    if feature == 'ss01': fea.append(f'feature ss01 {{ lookup {name}; }} ss01;')
family('said_min', 'b', spelled('min', clk) + spelled('sec', lambda n: 'clock1', 99) + [('a minute', 'clock1'), ('one half hour', 'clock30'), ('one-half hour', 'clock30'), ('one quarter hour', 'clock15'), ('three quarter hour', 'clock45'), ('three-quarter hour', 'clock45'), ('three quarters hour', 'clock45'), ('three-quarters hour', 'clock45'), ('a couple of min', 'clock2'), ('a few min', 'clock3'), ('few min', 'clock3'), ('several min', 'clock5'), ('a couple min', 'clock2'), ('a few sec', 'clock1'), ('a couple of sec', 'clock1'),
    ('half an hour', 'clock30'), ('half hour', 'clock30'), ('a half hour', 'clock30'), ('a quarter of an hour', 'clock15'), ('a quarter hour', 'clock15'), ('three quarters of an hour', 'clock45'), ('quarter of an hour', 'clock15'), ('three-quarters of an hour', 'clock45')], False, 'ss01')
hrs = lambda n: f'hours{min(n, 12)}'
family('said_long', 'b', spelled('hour', hrs, 20) + spelled('day', lambda n: f'cal{min(n, 8)}') + spelled('week', lambda n: 'cal7' if n == 1 else 'cal8') + spelled('month', lambda n: 'cal8') + [('an hour and a half', 'hours15'), ('an hour', 'hours1'), ('about an hour', 'hours1'), ('a full hour', 'hours1'), ('a good hour', 'hours1'),
    ('a few hour', 'hours3'), ('several hour', 'hours5'), ('a couple of hour', 'hours2'), ('a couple hour', 'hours2'), ('twenty-four hour', 'hours12'), ('forty-eight hour', 'hours12'), ('a day', 'cal1'), ('a full day', 'cal1'), ('all day', 'cal1'), ('a few day', 'cal3'), ('several day', 'cal5'), ('a couple of day', 'cal2'), ('a week', 'cal7'),
    ('a few week', 'cal8'), ('a couple of week', 'cal8'), ('a fortnight', 'cal8'), ('a year', 'cal8'), ('all night', 'night'), ('until morning', 'night'), ('until the next day', 'cal1'), ('a month', 'cal8'), ('a few month', 'cal8'), ('a couple of month', 'cal8')], True, 'ss02_')
kits = []
for u, p in (('cup', 'cup'), ('tablesp', 'tbsp'), ('teasp', 'tsp'), ('tbsp', 'tbsp'), ('tsp', 'tsp')):
    for w, n in [('a', 1), ('one', 1), ('two', 2), ('three', 3), ('four', 4), ('a heaping', 1), ('a level', 1)]: kits.append((f'{w} {u}', (p + '1',) * n))
    for w, n in NW.items():
        if 4 < n < 13: kits.append((f'{w} {u}', (p + '1',)))
    kits += [(f'half a {u}', (p + '12',)), (f'a half {u}', (p + '12',)), (f'one half {u}', (p + '12',)), (f'a quarter {u}', (p + '14',)), (f'a quarter of a {u}', (p + '14',)), (f'three quarters of a {u}', (p + '34',)), (f'a third of a {u}', (p + '13',)), (f'two thirds of a {u}', (p + '23',))]
    kits += [(f'{WORD[a]} {j} {WORD[c]} {u}', (p + '1',) * min(a, 4) if a < 5 else (p + '1',)) for a in range(1, 9) for c in (a + 1, a + 2) for j in ('to', 'or')] + [(f'a {m} {u}', (p + '1',)) for m in MOD]
    if u == 'cup': kits.append((f'a cup and a half', (p + '1', p + '12')))
for w, p in UNITS:
    if len(w) < 3 or w in ('pkg', 'millil', 'decil', 'centil'): continue
    many = p[-1] == '1' and p != 'drop1'; kits += [(f'{a} {w}', (p,) * n if many else (p,)) for a, n in (('a', 1), ('one', 1), ('two', 2), ('three', 3), ('four', 4), ('a few', 1), ('several', 1), ('eight', 1), ('six', 1))]
    if many: kits += [(f'{a} {w}', (p[:-1] + '12',)) for a in ('half a', 'a half')]
    elif p == 'scale' or p == 'beaker': kits += [(f'half a {w}', (p,)), (f'a hundred {w}', (p,))]
    if p[:5] == 'grain' or p == 'drop3': kits += [(f'a {m} {w}', (p,)) for m in ('big', 'generous', 'large', 'small', 'good', 'little', 'tiny')]
kits += [('a spoonful', ('tbsp1',)), ('a large spoonful', ('tbsp1',)), ('a heaping spoonful', ('tbsp1',))]
for u, p in (('tablesp', 'tbsp1'), ('teasp', 'tsp1'), ('cup', 'cup1')): kits += [(f'{a} {u}', (p,)) for a in ('a few', 'several', 'a scant', 'a couple of')]
PW = {'12': ('a half', 'one half', 'one-half', 'half'), '14': ('a quarter', 'one quarter', 'one-quarter', 'quarter'), '34': ('three quarters', 'three-quarters', 'three quarter', 'three-quarter'), '13': ('a third', 'one third', 'one-third'), '23': ('two thirds', 'two-thirds', 'two third', 'two-third')}
for k, W_ in PW.items():
    for u, p in (('cup', 'cup'), ('tablesp', 'tbsp'), ('teasp', 'tsp'), ('tbsp', 'tbsp'), ('tsp', 'tsp'), ('pint', 'pint'), ('quart', 'quart'), ('gal', 'gal'), ('stick', 'stick')): kits += [(w + g + u, (p + k,)) for w in W_ for g in (' ', OF + 'a ') if ' ' in w or '-' in w or g != ' ']
kits += [(f'{w} {u}', (p,)) for w in NW for u, p in (('millil', 'beaker'), ('gram', 'scale'), ('ounce', 'scale'), ('pound', 'scale'))]
family('said_kit', 'b', kits, True, 'ss02_')
fea.append(f"lookup everyhour {{ sub y [space {nb} space.b {nb}.b space.h {nb}.h] h.b' lookup {put('hours1', before=('h.b',))} o.b u.b r.b; }} everyhour;")
fea.append('\n'.join(f'lookup dl{n} {{ ' + ' '.join(f'sub {g}.m by dial{n} gapafter {g}.m;' for g in ['l', 'm', 'h', 'f', 's', 'L', 'M', 'H', 'S', *DIG]) + f' }} dl{n};' for n in range(1, 6)))
g_ = lambda w: ' '.join(f'[{c}.m {c.upper()}.m]' if c.isalpha() else gaps('m') if c == ' ' else f'[{hyph}.m space.m {nb}.m]' for c in w); dm = cls(d + '.m' for d in DIG); pc = cmap[0x25] + '.m'
dl = lambda w, n, more='': f"  sub {g_(w[0])}' lookup dl{n} {g_(w[1:])}{more};"
fea.append('lookup dials {\n' + halves('m') + '\n' + f"  ignore sub {cls(c + '.m' for c in LOW + UP)} {cls(c + '.m' for c in 'lmhfsLMHS')}'; ignore sub {hyph}.m {cls(c + '.m' for c in 'lmhLMH')}'; ignore sub r.f [space {nb} space.f {nb}.f] [o o.f o.m] [n n.f n.m] [space {nb} space.f {nb}.f space.m {nb}.m] h.m'; ignore sub {dm} {dm}'; ignore sub m.m {gaps('m')} [l.m h.m]';\n"
    + '\n'.join([dl('medium-low', 2), dl('medium-high', 4), dl('medium', 3), dl('low', 1), dl('high', 5), dl('full power', 5), dl('half power', 3)] + [dl('speed ', 5, f' {DIG[1]}.m {DIG[0]}.m')] + [dl('speed ', max(1, min(5, (n + 1) // 2)), f' {DIG[n]}.m') for n in range(1, 10)]
    + [f"  sub {d}.m' lookup dl{n} {dm} {pc} {gaps('m')} p.m;" for n, L_ in ((1, DIG[1:3]), (2, DIG[3:4]), (3, DIG[4:7]), (4, DIG[7:9]), (5, DIG[9:])) for d in L_] + [f"  sub one.m' lookup dl5 {dm} {dm} {pc};"] + [f"  sub {dm}' lookup dl5 {m} {gaps('m')} p.m s.m i.m;" for m in ('', dm)])
    + '\n} dials;\nfeature ss01 { lookup dials; } ss01;')
family('said_hot', 'f', [('gas mark', 'oven'), ('gas Mark', 'oven'), ('a very slow oven', 'oven1'), ('a slow oven', 'oven1'), ('a low oven', 'oven1'), ('a cool oven', 'oven1'), ('a warm oven', 'oven1'), ('a moderate oven', 'oven2'), ('a hot oven', 'oven3'), ('a very hot oven', 'oven3'), ('a moderately hot oven', 'oven2'),
    ('room temp', 'thermo1'), ('cool room temp', 'thermo1'), ('broiler', 'broil'), ('high broil', 'broil'), ('low broil', 'broil'), ('a hot broiler', 'broil')] + [(f'gas {w}', 'oven2') for w in ONES[:9]] + [(f'{w} hundred', 'oven') for w in ('two', 'three', 'four', 'five')], False, 'ss01')
# half an hour is half a clock; from an hour up the slice is out of 12 hours, also for 90 or 120 minutes
def hrs_(n, v):                                         # n hours and a part: under an hour in minutes, then to the nearest quarter
    if not n: return f'clock{max(1, round(v * 60))}'
    q = int(v * 4 + .5); return f'hours{min(12, n + q // 4)}' if q % 4 == 0 or n > 10 else f'hours{n}{(0, 25, 5, 75)[q]}'
wr = [([*w, *g], hrs_(n, v)) for g, v in parts('h', 4) for n in range(10) for w in ([[f'{DIG[n]}.h'], [f'{DIG[n]}.h', 'thin.h'], [f'{DIG[n]}.h', f'[{hyph}.h {dash}.h]']] if n else [[]])]
for n in ['', *range(13)]:
    whole = [f'{dot_}.h'] if n == '' else [f'{DIG[int(c)]}.h' for c in str(n)] + [f'[{dot_}.h {comma}.h]']; two = {}
    for i in range(100): two.setdefault((i // 10, hrs_(n, i / 100) if n else hrs_(0, i // 5 / 20)), []).append(DIG[i % 10])          # an hour's first part goes by threes of minutes
    one = {}
    for a in range(10): one.setdefault(hrs_(n or 0, a / 10), []).append(DIG[a])
    wr += [([*whole, f'{DIG[a]}.h', tag(L_, 'h')], p) for (a, p), L_ in two.items()] + [([*whole, tag(L_, 'h')], p) for p, L_ in one.items()]
mins = {}
for m in range(68, 200): mins.setdefault((m // 10, hrs_(0, m / 60) if m < 60 else hrs_(m // 60, m % 60 / 60)), []).append(DIG[m % 10])          # 75 minutes is an hour and a quarter
mins = [([f'{DIG[int(c)]}.t' for c in str(a)] + [tag(L_, 't')], p) for (a, p), L_ in sorted(mins.items(), key=lambda e: -e[0][0])]
to = sorted({p for _, p in wr} | {p for _, p in mins} | {f'hours{n}' for n in (15, 25, *range(1, 13))})
fea.append('\n'.join(f'lookup to_{p} {{ sub clock60 by {p}{"" if p.startswith("clock") else " gapafter"}; }} to_{p};' for p in to))
fea.append('lookup waits {\n' + '\n'.join(split([f"  sub clock60' lookup to_{p} {' '.join(g)};" for g, p in wr]
    + [f"  sub clock60' lookup to_hours{n} one.h {DIG[n - 10]}.h;" for n in (10, 11)] + [f"  sub clock60' lookup to_hours12 {tag(DIG[1:], 'h')} {tag(DIG, 'h')};"] + [f"  sub clock60' lookup to_hours{n} {DIG[n]}.h;" for n in range(1, 10)]
    + [f"  sub clock60' lookup to_{p} {' '.join(g)};" for g, p in mins] + [f"  sub clock60' lookup to_hours4 {tag(DIG[2:], 't')} {Dt} {Dt};"]))+ '\n} waits;')
fea.append('feature ss01 { lookup waits; } ss01;')
fea.append('\n'.join(f'lookup to_o{n} {{ sub oven by oven{n}; }} to_o{n};' for n in (1, 2, 3)) + '\n' + '\n'.join(f'lookup to_t{n} {{ sub thermo by thermo{n}; }} to_t{n};' for n in (1, 2, 3, 4)))
dg = lambda a, b: cls(f'{d}.{s}' for d in DIG[a:b] for s in 'oi'); dD = dg(0, 10); CD, FD = [f'[{deg}.b space.f {nb}.f] C.f', 'C.f'], [f'[{deg}.b space.f {nb}.f] F.f', 'F.f']
fea.append(f"""lookup hotter {{
  sub oven' lookup to_o2 [g.f G.f]; sub oven' lookup to_o1 [t.f T.f] w.f; sub oven' lookup to_o2 [t.f T.f] h.f; sub oven' lookup to_o3 [f.f F.f];
  sub oven' lookup to_o1 one.o {dg(0, 5)}; sub oven' lookup to_o2 one.o {dg(5, 10)}; {' '.join(f"sub oven' lookup to_o{3 if h == 'hi' else 2} two.o {dg(2, 10) if h == 'hi' else dg(0, 2)} {Do} {c};" for h in ('hi', 'lo') for c in (deg + '.b C.f', 'C.f', f'[space.f {nb}.f space.b {nb}.b] {deg}.b C.f', f'[space.f {nb}.f] C.f'))}
  sub oven' lookup to_o1 two.o; sub oven' lookup to_o2 three.o; sub oven' lookup to_o3 {dg(4, 10)};
  {' '.join(f"sub thermo' lookup to_t1 {dD} {dD} {x}; " for x in FD)}
  {' '.join(f"sub thermo' lookup to_t4 {dD} {dD} {dD} {x}; " for x in CD)}
  sub thermo' lookup to_t1 {dD} {deg}.b;
  sub thermo' lookup to_t4 {dg(2, 10)} {dD} {dD};
  sub thermo' lookup to_t1 [one.o one.i] {dg(0, 2)} {dD}; sub thermo' lookup to_t2 [one.o one.i] {dg(2, 4)} {dD}; sub thermo' lookup to_t3 [one.o one.i] {dg(4, 6)} {dD}; sub thermo' lookup to_t4 [one.o one.i] {dg(6, 10)} {dD};
  sub thermo' lookup to_t1 {dg(0, 5)}; sub thermo' lookup to_t2 {dg(5, 6)}; sub thermo' lookup to_t3 {dg(6, 7)}; sub thermo' lookup to_t4 {dg(7, 10)};
}} hotter;
feature ss02 {{ lookup signs; lookup units; lookup unsign; lookup counts; lookup fills; lookup night_; lookup said_long; lookup said_kit; lookup everyhour; lookup waits; lookup hotter; }} ss02;
feature ss03 {{ lookup parts; }} ss03;""")
g4_ = lambda x, o: f"sub [g.f G.f]' lookup {put(o, before=('g.f', 'G.f'), gap=False)} {x} {dg(1, 10)};"
fea.append(f"lookup gas {{ {g4_('a.f s.f ' + gaps('f'), 'oven2')} {g4_('M.f', 'oven2')} }} gas;\nfeature ss01 {{ lookup gas; }} ss01;")
fea = [x.replace('lookup said_hot {\n', f'lookup said_hot {{\n  ignore sub h.f o.f t.f {gaps("f")} b.f\' r.f;\n') for x in fea]
# one thermometer for every temperature: the kinds the network mixes up look the same (the owner's call, 2026-12-23)
fea = [re.sub(r'(?<!\w)(hours\d+) gapafter', r'\1', re.sub(r'(?<!\w)(?:oven|thermo)\d?(?!\w)(?: gapafter)?', 'thermo3', x)) for x in fea]
# "1 and a half cups", "2 & 1/2 tsp", "one and three quarters hours": so far only the part has its picture, which on its own would mislead. It goes, and the whole gets one for all of it
sty = lambda g: [x for x in [g, *(f'{g}.{t}' for t in 'bth')] if x in have]
SIGN = cls(sorted({x for c in '&+' for x in styles(c)[1:-1].split()} | set(sty(hyph) + sty(dash)))); JOIN = [f"{ANYGAP} {' '.join(cls(sty(c)) for c in 'and')} {ANYGAP}", f"{ANYGAP} {SIGN} {ANYGAP}", styles('+')]
WHOLE = [(n, [sty(DIG[n])]) for n in range(1, 10)] + [(NW[w], [sty(w[0]) + sty(w[0].upper()), *(sty(c) for c in w[1:])]) for w in ONES] + [(10, [[x for d in DIG[1:] for x in sty(d)], [x for d in DIG for x in sty(d)]])]
before_ = cls(sorted({x for v in AL.values() for x in v} | {x for d in DIG for x in sty(d)} | {x for g in (hyph, dash, dot_, slash, fbar, comma) for x in sty(g)}))
LET, ANYDIG = cls(sorted(x for c in LOW + UP for x in sty(c))), cls(x for d in DIG for x in sty(d)); GEN = [ANYDIG, f'{ANYDIG} {ANYDIG}', *(' '.join([LET] * n) for n in (3, 4, 5, 6))]          # once a number carries a mark, only its length matters
PARTS = {u: cls(f'{u}{k}' for k in SHARE) for u in KIT}; CLK = {5: '[clock30]', 25: '[clock15 clock20]', 75: '[clock45 clock40]'}; CKS = 'clock15 clock20 clock30 clock40 clock45'.split()
hq = lambda n, q: f'hours{n}{q}' if f'hours{n}{q}' in set(font.getGlyphOrder()) else f'hours{min(n, 12)}'
ALLP = cls([f'{u}{k}' for u in KIT for k in SHARE] + CKS); HRS = cls(f'hours{n}' for n in range(1, 13))
fea.append('lookup drop { ' + ' '.join(f'sub {g} by spent;' for g in [*ALLP[1:-1].split(), *HRS[1:-1].split(), 'clock60', 'gapafter']) + ' } drop;')
for u in KIT: fea.append(f'lookup whole_{u} {{ ' + ' '.join(f"sub clock{n} by {' '.join([u + '1'] * n + ['part_' + u] if n < 4 else [u + '1'])} gapafter;" for n in range(1, 13)) + f' }} whole_{u};')
for q in CLK: fea.append(f'lookup whole_{q} {{ ' + ' '.join(f'sub clock{n} by {hq(n, q)};' for n in range(1, 13)) + f' }} whole_{q};')
for q in (25, 5, 75, 0): fea.append(f"lookup past{q} {{ {' '.join(f'sub hours{n} by {hq(n, q) if q else f'hours{n + 1}'};' for n in range(1, 12))} }} past{q};")
ctx = lambda W: ' '.join(cls(x) for x in W)
m0 = [f"  sub {HRS}' lookup drop {W} {j} {cls(CKS)};" for W in GEN[:2] for j in JOIN]                       # the whole hours had a clock of their own
m1 = [f"  ignore sub {before_} {cls(sorted({x for _, W in WHOLE for x in W[0]}))}';"] + [f"  sub {cls(W[0])}' lookup {put(f'clock{min(n, 12)}', before=tuple(W[0]), gap=False)} {ctx(W[1:])} {j} {ALLP};" for n, W in WHOLE for j in JOIN]          # a clock with that many minutes marks the number
MK = cls(f'clock{n}' for n in range(1, 13))
m2 = [f"  sub {MK}' lookup whole_{t} {W} {j} {c};" for W in GEN for j in JOIN for t, c in (*PARTS.items(), *CLK.items())]
m3 = [f"  sub {cls('part_' + u for u in KIT)}' lookup fill{k} gapafter {W} {j} {cls(u + k for u in KIT)};" for W in GEN for j in JOIN for k in SHARE]
HQ = cls(sorted({hq(n, q) for n in range(1, 13) for q in CLK})); m4 = [f"  sub {g} {W} {j} {ALLP}' lookup drop;" for g in (f'[gapafter {HQ[1:-1]}]',) for W in GEN for j in JOIN]; m4b = ["  sub spent gapafter' lookup drop;"]          # and the room after it
# "1 hour 45 minutes", "2 hrs and 15 min", "1h30", "an hour and a quarter", "3 hours and a half": a clock marks how far past the hour, to the nearest quarter, and moves to the front
ht = lambda ds: cls(x for d in ds for x in (f'{d}.h', f'{d}.t')); AND = f"{' '.join(cls(sty(c)) for c in 'and')} {ANYGAP}"; HU = [' '.join(cls(sty(c)) for c in w) for w in ('our', 'ours', 'hr', 'hrs')]; HB = [f"{ANYDIG} {g}{cls(sty('h'))}" for g in ('', ANYGAP + ' ')]
tail = [(q, ht([DIG[a]]), ht(DIG[b:c])) for q, L_ in ((15, ((0, 8, 10), (1, 0, 10), (2, 0, 3))), (30, ((2, 3, 10), (3, 0, 8))), (45, ((3, 8, 10), (4, 0, 10), (5, 0, 3))), (60, ((5, 3, 10),))) for a, b, c in L_]
said = [(q, ' '.join(ANYGAP if c == ' ' else cls(sty(hyph)) if c == '-' else cls(sty(c)) for c in w)) for q, w in ((30, 'a half'), (15, 'a quarter'), (45, 'three quarters'), (45, 'three-quarters'))]
BACK = [*(f'{u} {ANYGAP}{a}' for u in HU for a in ('', f' {AND}')), *(f'{b}{g}' for b in HB for g in ('', f' {ANYGAP}', f' {ANYGAP} {AND}')), f"{cls(f'{d}.h' for d in DIG[1:])} {styles(':')}"]
m5 = [f"  sub {b_} {d1}' lookup {put(f'clock{q}', before=tuple(d1[1:-1].split()), gap=False)} {d2};" for b_ in BACK for q, d1, d2 in tail]
m5 += [f"  sub {u} {ANYGAP} {AND} {w.split(']')[0]}]' lookup {put(f'clock{q}', before=tuple(w.split(']')[0][1:].split()), gap=False)} {w.split(']', 1)[1]};" for q, w in said for u in HU[:2]]
Hs = [' '.join(cls(sty(c)) for c in w) for w in ('hour', 'hours', 'hr', 'hrs', 'h')]; PASTQ = ((25, 'clock15'), (5, 'clock30'), (75, 'clock45'), (0, 'clock60')); H11 = cls(f'hours{n}' for n in range(1, 12)); m6 = []
for W, U_ in [(w, [f'{g}{h}' for h in Hs for g in ('', ANYGAP + ' ')]) for w in GEN[:2]] + [(w, [f'{ANYGAP} {h}' for h in Hs[:2]]) for w in (f'{LET} {LET}', *GEN[2:])]:
    for U in U_: m6 += [f"  sub {H11}' lookup past{q} {W} {U} {g} {c};" for g in (ANYGAP, f'{ANYGAP} {AND}', *([''] if U.endswith(Hs[-1]) and len(U) < len(Hs[2]) + len(ANYGAP) else [])) for q, c in PASTQ]
m6 += [f"  sub {H11}' lookup past{q} {ANYDIG} {styles(':')} {c};" for q, c in PASTQ]
m7 = [f"  sub {b_} {cls([c for _, c in PASTQ])}' lookup drop;" for b_ in BACK]
names_ = []
for i_, L_ in enumerate((m0, m1, m2, m3, m4, m4b, m5, m6, m7)): names_.append(f'mend{i_}'); fea.append(f'lookup mend{i_} {{\n' + '\n'.join(split(L_)) + f'\n}} mend{i_};')
fea.append('feature ss02 { ' + ' '.join(f'lookup {n};' for n in names_) + ' } ss02;')
for i_, x_ in enumerate(fea):                              # all but the shortest go through 32-bit offsets, or the table overflows
    if len(x_) > 300 and x_.startswith('lookup '): n_ = x_.split()[1]; fea[i_] = x_.replace(f'lookup {n_} {{', f'lookup {n_} useExtension {{', 1)
open(f'{out}/setting.fea', 'w').write('\n'.join(fea))
addOpenTypeFeaturesFromString(font, '\n'.join(fea), tables=['GSUB'])

# ---- the network, slotted in after number setting and before the pictures
have = set(order); styled = tuple('.' + s for s in KINDS)
chars = {g: '-' if chr(c) in '-‐‑‒–—' else ' ' if c == 0xA0 else '½' if chr(c) in reader.FRACTIONS else reader.norm(chr(c)) for c, g in sorted(font.getBestCmap().items(), reverse=True) if len(reader.norm(chr(c))) == 1}
chars |= {frac[d, t]: str(DIG.index(d)) for d in DIG for t in ('numr', 'dnom')} | {'thin': ' ', fbar: '/'}
chars |= {g + s: c for g, c in list(chars.items()) for s in styled if g + s in have}
plain = {g for g in chars if not g.endswith(styled)}
def twin(g, s): return next((g + x for x in {'b': ('.b',), 'i': ('.b',), 'f': ('.o', '.f', '.b') if g in NUM + SEP[2:3] + SEP[4:] else ('.f', '.b')}.get(s, ('.' + s, '.b')) if g + x in have), None)
gsub = font['GSUB'].table; recs = {r.FeatureTag: r.Feature for r in gsub.FeatureList.FeatureRecord}
at = max(recs['calt'].LookupListIndex)          # just before the "fresh" rule, which needs to see what the network marked
new, run, sets = reader.lookups(NET, chars, plain, twin, gid.get, at)
more, run2, sets = reader.lookups(LEVEL, chars | {g + '.f': c for g, c in chars.items() if g + '.f' in have}, plain, twin, gid.get, at + len(new), 1000, sets); new += more; run += run2
def shift(o):
    for l in o:
        for st in l.SubTable:
            st = getattr(st, 'ExtSubTable', st); found = [st]
            while found:
                x = found.pop()
                if isinstance(x, ot.SubstLookupRecord): x.LookupListIndex += len(new) * (x.LookupListIndex >= at); continue
                for v in vars(x).values() if hasattr(x, '__dict__') else ():
                    if isinstance(v, list): found += [y for y in v if hasattr(y, '__dict__')]
old = gsub.LookupList.Lookup
for l in old: [st.ensureDecompiled(recurse=True) for st in l.SubTable if hasattr(st, 'ensureDecompiled')]
shift(old)
for r in {id(r.Feature): r.Feature for r in gsub.FeatureList.FeatureRecord}.values(): r.LookupListIndex = [i + len(new) * (i >= at) for i in r.LookupListIndex]
gsub.LookupList.Lookup = old[:at] + new + old[at:]; gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)
for r in gsub.FeatureList.FeatureRecord:
    if r.FeatureTag == 'calt' and not set(run) & set(r.Feature.LookupListIndex): r.Feature.LookupListIndex = sorted(r.Feature.LookupListIndex + run); r.Feature.LookupCount = len(r.Feature.LookupListIndex)
# The pictures are on by default: calt also runs everything in ss01 and ss02, so installing the font is enough
feats = {r.FeatureTag: r.Feature for r in gsub.FeatureList.FeatureRecord}
for r in gsub.FeatureList.FeatureRecord:
    if r.FeatureTag == 'calt':
        r.Feature.LookupListIndex = sorted({*r.Feature.LookupListIndex, *feats['ss01'].LookupListIndex, *feats['ss02'].LookupListIndex}); r.Feature.LookupCount = len(r.Feature.LookupListIndex)
if 'GDEF' not in font:
    font['GDEF'] = newTable('GDEF'); font['GDEF'].table = ot.GDEF()
gd = font['GDEF'].table; gd.Version = 0x00010002
if not getattr(gd, 'GlyphClassDef', None): gd.GlyphClassDef = ot.GlyphClassDef(); gd.GlyphClassDef.classDefs = {}
for g in chars: gd.GlyphClassDef.classDefs[g] = 1          # letters: skipped while the network runs
for g in {t for g in plain for s in reader.STYLE if (t := twin(g, s))}: gd.GlyphClassDef.classDefs[g] = 1
for g in reader.names(NET) + reader.names(LEVEL, 1000): gd.GlyphClassDef.classDefs[g] = 3
def mset(x):
    c = ot.Coverage(); c.glyphs = x; return c
gd.MarkGlyphSetsDef = ot.MarkGlyphSetsDef(); gd.MarkGlyphSetsDef.MarkSetTableFormat = 1; gd.MarkGlyphSetsDef.Coverage = [mset(x) for x in sets]; gd.MarkGlyphSetsDef.MarkSetCount = len(sets)
for k in ('AttachList', 'LigCaretList', 'MarkAttachClassDef', 'VarStore'):
    if not hasattr(gd, k): setattr(gd, k, None)

def name(f, style):
    n = f['name']
    for i in (16, 17, 21, 22, 25): n.removeNames(nameID=i)
    for i, v in {1: FAMILY + ('' if style == 'Regular' else ' ' + style), 2: 'Regular', 3: f'{FILE}-{style}-{VERSION}', 4: f'{FAMILY} {style}', 5: f'Version {VERSION}',
                 6: f'{FILE}-{style}', 16: FAMILY, 17: style, 10: 'A font for recipes. ' + CREDIT}.items():
        n.setName(v, i, 3, 1, 0x409)
    n.names = [r for r in n.names if r.platformID == 3]
name(font, 'Regular'); name(bold, 'SemiBold')
bold['OS/2'].usWeightClass = 600; font['OS/2'].usWeightClass = 400
for f, s in ((font, 'Regular'), (bold, 'SemiBold')):
    for t in ('STAT', 'DSIG', 'MVAR', 'HVAR', 'avar'):
        if t in f: del f[t]
    f['post'].formatType = 3.0
    f.flavor = None; f.save(f'{out}/{FILE}-{s}.ttf'); f.flavor = 'woff2'; f.save(f'{out}/{FILE}-{s}.woff2')
open(f'{out}/{FILE}-Regular.ttf.names', 'w').write('\n'.join(order))
print(len(order), 'glyphs', len(new), 'network lookups')
