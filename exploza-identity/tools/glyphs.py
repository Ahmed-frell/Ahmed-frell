"""EXPLOZA custom lettering. Cap height 100 units, baseline y=100, SVG coordinates.
Every glyph is a closed outline (fill-rule evenodd for counters, nonzero where strokes overlap)."""
import math

W_STEM = 17.0   # vertical stems
W_H = 15.0      # horizontals (optically thinner)
W_D = 16.0      # diagonals (perpendicular thickness)

def f(n): return f"{n:.2f}".rstrip('0').rstrip('.')

def poly(pts):
    return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts) + " Z"

def rect(x, y, w, h):
    return poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])

def diag(xt, yt, xb, yb, d=W_D):
    """Parallelogram stroke whose centre-line runs from (xt,yt) to (xb,yb), with horizontal top/bottom edges."""
    dx, dy = xb - xt, yb - yt
    s = abs(dy) / math.hypot(dx, dy)
    t = d / s  # horizontal width of the stroke
    return poly([(xt - t / 2, yt), (xt + t / 2, yt), (xb + t / 2, yb), (xb - t / 2, yb)]), t

class G:
    def __init__(self, d, width, rule="nonzero"):
        self.d, self.width, self.rule = d, width, rule

def E():
    w = 58
    d = rect(0, 0, W_STEM, 100) + rect(0, 0, w, W_H) + rect(0, 43, w - 5, W_H) + rect(0, 100 - W_H, w + 1, W_H)
    return G(d, w + 1)

def L():
    w = 54
    return G(rect(0, 0, W_STEM, 100) + rect(0, 100 - W_H, w, W_H), w)

def P(bowl_w=64, bowl_h=59):
    r = bowl_h / 2
    sx = bowl_w - r
    ri = (bowl_h - 2 * W_H) / 2
    # right wall thickness = bowl_w - (sx + ri) ; keep close to stem weight
    outer = f"M0,0 H{f(sx)} A{f(r)},{f(r)} 0 0 1 {f(sx)},{f(bowl_h)} H{f(W_STEM)} V100 H0 Z"
    inner = f"M{f(W_STEM)},{f(W_H)} H{f(sx)} A{f(ri)},{f(ri)} 0 0 1 {f(sx)},{f(bowl_h - W_H)} H{f(W_STEM)} Z"
    return G(outer + inner, bowl_w, "evenodd")

def ellipse(cx, cy, rx, ry, sweep=1):
    return (f"M{f(cx - rx)},{f(cy)} A{f(rx)},{f(ry)} 0 1 {sweep} {f(cx + rx)},{f(cy)} "
            f"A{f(rx)},{f(ry)} 0 1 {sweep} {f(cx - rx)},{f(cy)} Z")

def O(eccentric=0.0, rx=52, ry=51.5):
    """eccentric: how far the counter moves right (units). 0 = symmetric O.
    Vertical walls: left = W + e, right = W - e. Top/bottom walls stay at W_H+1."""
    wall = W_STEM + 2.0           # round strokes need a little more weight than straights
    cx, cy = rx, 50
    irx = rx - wall
    iry = ry - (W_H + 1.5)
    d = ellipse(cx, cy, rx, ry) + ellipse(cx + eccentric, cy, irx, iry)
    return G(d, 2 * rx, "evenodd")

def Z(w=62):
    top = rect(2, 0, w - 4, W_H)
    bot = rect(0, 100 - W_H, w, W_H)
    # diagonal: centre-line from near top-right to near bottom-left, edges flush with bar ends
    _, t = diag(0, W_H, 1, 100 - W_H)
    s, t = diag(w - 2 - t / 2 - 0.5, W_H - 0.01, t / 2 + 0.5, 100 - W_H + 0.01)
    # iterate once for accurate t at true slope
    s, t2 = diag(w - 2 - t / 2, W_H - 0.01, t / 2, 100 - W_H + 0.01)
    s, _ = diag(w - 2 - t2 / 2, W_H - 0.01, t2 / 2, 100 - W_H + 0.01)
    return G(top + bot + s, w)

def X(top_w=64, bot_w=70):
    off = (bot_w - top_w) / 2
    # estimate t
    _, t = diag(0, 0, top_w, 100)
    s1, t = diag(off + t / 2, 0, bot_w - t / 2, 100)
    s2, _ = diag(off + top_w - t / 2, 0, t / 2, 100)
    return G(s1 + s2, bot_w)

def A(w=76, apex=17, bar_y=63):
    cx = w / 2
    _, t = diag(cx - apex / 2, 0, 0, 100)
    l, t = diag(cx - apex / 2 + t / 2, 0, t / 2, 100)
    r, _ = diag(cx + apex / 2 - t / 2, 0, w - t / 2, 100)
    # crossbar spans between inner edges, buried in legs
    def x_left_outer(y):  # outer-left edge of left leg at y
        x0, x1 = cx - apex / 2, 0
        return x0 + (x1 - x0) * y / 100
    # bar ends are buried inside the legs: start at the outer edge measured at the bar's TOP plus half a stroke
    xl = x_left_outer(bar_y) + t * 0.5
    bar = rect(xl, bar_y, w - 2 * xl, W_H - 0.5)
    return G(l + r + bar, w)

# side bearings (left, right) in units, tuned by eye on renders
def build(word, glyphs, pairs, tracking=0.0):
    """pairs: dict 'EX' -> gap between advance boxes."""
    x = 0
    parts = []
    for i, ch in enumerate(word):
        g = glyphs[ch]
        parts.append((x, g))
        x += g.width
        if i < len(word) - 1:
            x += pairs.get(word[i:i + 2], 8) + tracking
    return parts, x

def svg_word(parts, total, fill="#111", scale=1.0, pad=0, extra="", height=100):
    out = []
    for x, g in parts:
        out.append(f'<path transform="translate({f(x)},0)" fill-rule="{g.rule}" d="{g.d}"/>')
    return "\n".join(out)

def O_shift(gap=5.0, shift=9.0, rx=52, ry=51.5, wall=None, hwall=None):
    """The EXPLOZA O: a ring cut vertically; the right half drops by `shift`, the left rises by the same.
    Total shift = 2*shift/2 split symmetrically so the letter keeps its optical centre."""
    wall = wall or (W_STEM + 2.0)
    hwall = hwall or (W_H + 1.5)
    cx, cy = rx, 50
    irx, iry = rx - wall, ry - hwall
    dx = gap / 2
    yo = ry * math.sqrt(1 - (dx / rx) ** 2)
    yi = iry * math.sqrt(1 - (dx / irx) ** 2)
    def half(sign, dy):
        x = cx + sign * dx
        sw = 0 if sign < 0 else 1   # outer arc direction
        si = 1 - sw
        return (f"M{f(x)},{f(cy - yo + dy)} A{f(rx)},{f(ry)} 0 0 {sw} {f(x)},{f(cy + yo + dy)} "
                f"L{f(x)},{f(cy + yi + dy)} A{f(irx)},{f(iry)} 0 0 {si} {f(x)},{f(cy - yi + dy)} Z")
    return G(half(-1, -shift / 2) + half(1, shift / 2), 2 * rx, "nonzero")

def O_horizon(gap=5.0, slide=9.0, rx=52, ry=51.5, wall=None, hwall=None, cut=50.0):
    """The EXPLOZA O, final idea: the ring is cut on a horizontal line and the upper half slides
    forward (to the right) by `slide`. The lower half stays put, so the letter keeps its footing.
    `cut` is the y of the cut line (50 = optical middle)."""
    wall = wall or (W_STEM + 2.0)
    hwall = hwall or (W_H + 1.5)
    cx, cy = rx, 50
    irx, iry = rx - wall, ry - hwall
    g = gap / 2
    def xo(y): return rx * math.sqrt(max(0, 1 - ((y - cy) / ry) ** 2))
    def xi(y): return irx * math.sqrt(max(0, 1 - ((y - cy) / iry) ** 2))
    yt, yb = cut - g, cut + g
    s = slide
    top = (f"M{f(cx - xo(yt) + s)},{f(yt)} A{f(rx)},{f(ry)} 0 0 1 {f(cx + xo(yt) + s)},{f(yt)} "
           f"L{f(cx + xi(yt) + s)},{f(yt)} A{f(irx)},{f(iry)} 0 0 0 {f(cx - xi(yt) + s)},{f(yt)} Z")
    bot = (f"M{f(cx - xo(yb))},{f(yb)} A{f(rx)},{f(ry)} 0 0 0 {f(cx + xo(yb))},{f(yb)} "
           f"L{f(cx + xi(yb))},{f(yb)} A{f(irx)},{f(iry)} 0 0 1 {f(cx - xi(yb))},{f(yb)} Z")
    return G(top + bot, 2 * rx + s, "nonzero")

def Z_turn(w=64, k=0.62):
    """Concept C: a Z whose diagonal is a single smooth turn (one cubic band) instead of a straight stroke."""
    h = W_H
    t = 19.0  # horizontal thickness of the turning stroke
    # centre-line from (w - t/2, h) to (t/2, 100-h); control points pull it into a long S
    x0, y0, x3, y3 = w - t/2 - 1, h, t/2 + 1, 100 - h
    c1 = (x0, y0 + (y3 - y0) * k)
    c2 = (x3, y3 - (y3 - y0) * k)
    d = rect(2, 0, w - 4, h) + rect(0, 100 - h, w, h)
    d += (f"M{f(x0 - t/2)},{f(y0 - .01)} H{f(x0 + t/2)} C{f(c1[0] + t/2)},{f(c1[1])} {f(c2[0] + t/2)},{f(c2[1])} {f(x3 + t/2)},{f(y3 + .01)} "
          f"H{f(x3 - t/2)} C{f(c2[0] - t/2)},{f(c2[1])} {f(c1[0] - t/2)},{f(c1[1])} {f(x0 - t/2)},{f(y0 - .01)} Z")
    return G(d, w)

def Z_glide(w=66, R=34):
    """Concept C: the Z's diagonal runs straight from the top, then turns into the baseline on one broad radius.
    Top-right corner stays sharp so the letter can't be read as a 2."""
    h = W_H
    t = 18.0
    # outer edge of the stroke (lower-right side) and inner edge (upper-left side)
    x0 = w - 2  # top-right
    # straight diagonal centre from (x0 - t/2, h) towards bottom-left, ending tangent into baseline bar
    # build as polygon+arc: diagonal band then bottom bar with a filled fillet
    d = rect(2, 0, w - 4, h) + rect(0, 100 - h, w, h)
    band, tt = diag(x0 - 10, h - .01, 10, 100 - h + .01, 17)
    d += band
    # fillet: fill the inner corner between diagonal (right side) and bottom bar with a concave arc
    # inner corner point where right edge of band meets top of bottom bar
    xr = 10 + tt / 2
    d += f"M{f(xr - 2)},{f(100 - h)} L{f(xr + R * 0.62)},{f(100 - h - R * 0.85)} Q{f(xr + 2)},{f(100 - h - 2)} {f(xr + R * 1.15)},{f(100 - h)} Z"
    return G(d, w)
