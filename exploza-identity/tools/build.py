"""Builds every EXPLOZA vector master and the presentation page. Run: python3 tools/build.py"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from glyphs import *
from marks import *
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG = os.path.join(ROOT, 'svg')

PINE, CLAY, PAPER, MIST, INK = '#12352E', '#E08A62', '#F5F0E6', '#DCE5DF', '#141414'

# ---------- final lettering ----------
FINAL_O = dict(gap=5, slide=8, cut=44, rx=48.5, ry=51.5)
PAIRS = {'EX': 5, 'XP': 6, 'PL': 10, 'LO': 2, 'OZ': 4, 'ZA': 3}
TRACK = 4

def glyphset(o):
    return {'E': E(), 'X': X(), 'P': P(), 'L': L(), 'O': o, 'Z': Z(), 'A': A()}

def word_parts(o=None, pairs=PAIRS, track=TRACK):
    o = o or O_horizon(**FINAL_O)
    return build("EXPLOZA", glyphset(o), pairs, track)

def word_paths(parts, fill=None, o_top_fill=None):
    out = []
    for x, g in parts:
        if o_top_fill and g.d.count('M') == 2 and 'A' in g.d and g.rule == 'nonzero' and g is parts[4][1]:
            top, bot = g.d.split(' Z', 1)
            out.append(f'<path transform="translate({f(x)},0)" fill="{o_top_fill}" d="{top} Z"/>')
            out.append(f'<path transform="translate({f(x)},0)" d="{bot.strip()}"/>')
        else:
            out.append(f'<path transform="translate({f(x)},0)" fill-rule="{g.rule}" d="{g.d}"/>')
    return "".join(out)

# ---------- TRAVELS descriptor (Inter SemiBold, SIL OFL, outlined) ----------
_font = TTFont('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf')
_gs = _font.getGlyphSet(); _cmap = _font.getBestCmap()
_cap = _font['OS/2'].sCapHeight

def outlined(text, cap_h, tracking_em=0.0):
    """Return (svg path d, width) for text whose cap height is cap_h units, baseline at y=cap_h."""
    s = cap_h / _cap
    x = 0; ds = []
    upm = _font['head'].unitsPerEm
    for i, ch in enumerate(text):
        gname = _cmap[ord(ch)]
        pen = SVGPathPen(_gs)
        tp = TransformPen(pen, (s, 0, 0, -s, x, cap_h))
        _gs[gname].draw(tp)
        ds.append(pen.getCommands())
        x += _gs[gname].width * s
        if i < len(text) - 1:
            x += tracking_em * upm * s
    return " ".join(ds), x

# ---------- svg helpers ----------
def svg_doc(inner, vb, w=None, h=None, fill=None, title="EXPLOZA"):
    size = (f' width="{w}"' if w else '') + (f' height="{h}"' if h else '')
    fl = f' fill="{fill}"' if fill else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"{size}{fl} role="img" aria-label="{title}">'
            f'<title>{title}</title>{inner}</svg>')

def save(name, content):
    with open(os.path.join(SVG, name), 'w') as fh:
        fh.write(content + "\n")

parts, TW = word_parts()
CS = 50  # clear space = half the cap height (the height of the O's lower half, near enough)

def wordmark(fill=PINE, top=None, pad=0):
    return svg_doc(word_paths(parts, o_top_fill=top), f"{-pad} {-pad - 2} {TW + 2*pad} {104 + 2*pad}", fill=fill)

# primary + variants
save('exploza-wordmark-pine.svg', wordmark(PINE))
save('exploza-wordmark-black.svg', wordmark('#000000'))
save('exploza-wordmark-white.svg', wordmark('#FFFFFF'))
save('exploza-wordmark-color.svg', wordmark(PINE, top=CLAY))
save('exploza-wordmark-clearspace.svg', wordmark(PINE, pad=CS))

# compact mark: the O on its own
MO = O_horizon(**FINAL_O)
mark_vb = f"-2 -2 {MO.width + 4} 104"
def mark_svg(fill=PINE, top=None):
    if top:
        t, b = MO.d.split(' Z', 1)
        inner = f'<path fill="{top}" d="{t} Z"/><path d="{b.strip()}"/>'
    else:
        inner = f'<path d="{MO.d}"/>'
    return svg_doc(inner, mark_vb, fill=fill, title="EXPLOZA mark")
save('exploza-mark-pine.svg', mark_svg(PINE))
save('exploza-mark-black.svg', mark_svg('#000000'))
save('exploza-mark-white.svg', mark_svg('#FFFFFF'))
save('exploza-mark-color.svg', mark_svg(PINE, CLAY))

def tile(bg=PINE, fg=PAPER, top=None, size=512, radius=0, scale=0.52):
    mw = MO.width; s = size * scale / mw
    tx = (size - mw * s) / 2; ty = (size - 100 * s) / 2
    if top:
        t, b = MO.d.split(' Z', 1)
        m = f'<path fill="{top}" d="{t} Z"/><path fill="{fg}" d="{b.strip()}"/>'
    else:
        m = f'<path fill="{fg}" d="{MO.d}"/>'
    return svg_doc(f'<rect width="{size}" height="{size}" rx="{radius}" fill="{bg}"/>'
                   f'<g transform="translate({f(tx)},{f(ty)}) scale({f(s)})">{m}</g>',
                   f"0 0 {size} {size}", title="EXPLOZA app icon")
save('exploza-app-icon.svg', tile())
save('exploza-app-icon-color.svg', tile(top=CLAY))
save('exploza-avatar.svg', tile(scale=0.46))
# small-size cut of the mark (24-32 px and below): wider gap, longer slide, heavier ring
MO_S = O_horizon(gap=11, slide=13, cut=44, rx=48.5, ry=51.5, wall=W_STEM + 9, hwall=W_H + 8)
def tile_small(bg=PINE, fg=PAPER, size=64, scale=0.66):
    mw = MO_S.width; s = size * scale / mw
    tx = (size - mw * s) / 2; ty = (size - 100 * s) / 2
    return svg_doc(f'<rect width="{size}" height="{size}" fill="{bg}"/>'
                   f'<g transform="translate({f(tx)},{f(ty)}) scale({f(s)})"><path fill="{fg}" d="{MO_S.d}"/></g>',
                   f"0 0 {size} {size}", title="EXPLOZA small icon")
save('exploza-icon-small.svg', tile_small())
save('exploza-mark-small-pine.svg', svg_doc(f'<path d="{MO_S.d}"/>', f"-2 -2 {MO_S.width + 4} 104", fill=PINE, title="EXPLOZA mark small"))

# TRAVELS lockups
TR_CAP = 22
tr_d, tr_w = outlined("TRAVELS", TR_CAP, tracking_em=0.42)
def stacked(fill=PINE, top=None):
    gap = 30
    x = (TW - tr_w) / 2
    inner = word_paths(parts, o_top_fill=top) + f'<path transform="translate({f(x)},{100 + gap})" d="{tr_d}"/>'
    return svg_doc(inner, f"-2 -4 {TW + 4} {100 + gap + TR_CAP + 8}", fill=fill, title="EXPLOZA Travels")
def horizontal(fill=PINE, top=None):
    trc = 30
    d2, w2 = outlined("TRAVELS", trc, tracking_em=0.30)
    rule_x = TW + 40
    inner = (word_paths(parts, o_top_fill=top) + f'<rect x="{f(rule_x)}" y="10" width="3" height="80"/>'
             f'<path transform="translate({f(rule_x + 40)},{50 - trc/2})" d="{d2}"/>')
    return svg_doc(inner, f"-2 -4 {rule_x + 40 + w2 + 4} 108", fill=fill, title="EXPLOZA Travels")
save('exploza-travels-stacked-pine.svg', stacked())
save('exploza-travels-stacked-white.svg', stacked('#FFFFFF'))
save('exploza-travels-horizontal-pine.svg', horizontal())

# ---------- concept sheets (round-one comparables) ----------
pb, tb = word_parts(O(0), {'EX': 5, 'XP': 6, 'PL': 10, 'LO': 3, 'OZ': 6, 'ZA': 3}, 7)
def concept_a():
    return wordmark('#000000')
def concept_b():
    s = 1.0
    inner = (f'<path fill-rule="evenodd" d="{mark_window()}"/>'
             f'<g transform="translate(150,22) scale(0.56)">{word_paths(pb)}</g>')
    return svg_doc(inner, f"-4 -4 {150 + tb*0.56 + 8} 108", fill='#000000', title="Concept B")
def mark_corner(L=100, t=36, Ro=60):
    xa = L - Ro; Ri = Ro - t
    return (f"M0,0 H{f(xa)} A{f(Ro)},{f(Ro)} 0 0 1 {f(L)},{f(Ro)} V100 H{f(L - t)} V{f(Ro)} "
            f"A{f(Ri)},{f(Ri)} 0 0 0 {f(xa)},{f(t)} H0 Z")
def concept_c():
    inner = (f'<path d="{mark_corner()}"/>'
             f'<g transform="translate(150,22) scale(0.56)">{word_paths(pb)}</g>')
    return svg_doc(inner, f"-4 -4 {150 + tb*0.56 + 8} 108", fill='#000000', title="Concept C")
save('concept-a-forward-o.svg', concept_a())
save('concept-b-overlap-window.svg', concept_b())
save('concept-c-the-corner.svg', concept_c())
save('concept-b-mark.svg', svg_doc(f'<path fill-rule="evenodd" d="{mark_window()}"/>', "-4 -4 108 108", fill='#000000'))
save('concept-c-mark.svg', svg_doc(f'<path d="{mark_corner()}"/>', "-4 -4 108 108", fill='#000000'))

# expose for the page builder
import json
json.dump({'TW': TW, 'markW': MO.width}, open(os.path.join(ROOT, 'tools', 'metrics.json'), 'w'))
print("built", len(os.listdir(SVG)), "svg files; wordmark width", round(TW, 1))
