import sys, math; sys.path.insert(0,'tools')
from glyphs import *

def mark_turning_o(e=8):
    """Concept A compact mark: the EXPLOZA O on its own."""
    g = O(e); return g

def mark_shift(gap=7, shift=18, r=50):
    """Concept B: a disc split vertically; right half slides down. The slit is the opening."""
    cx, cy = r, r
    lx = cx - gap/2; rx = cx + gap/2
    # left half: arc from top of chord to bottom
    def half(side, dy, xc):
        h = math.sqrt(r*r - (xc-cx)**2)
        top = (xc, cy - h + dy); bot = (xc, cy + h + dy)
        sweep = 0 if side=='L' else 1
        return f"M{f(top[0])},{f(top[1])} A{r},{r} 0 0 {sweep} {f(bot[0])},{f(bot[1])} Z"
    return half('L', -shift/2, lx) + half('R', shift/2, rx)

def mark_turn(L=100, band=36, step=30, slope=1.0):
    """Concept C: a broad band that makes one purposeful step down mid-way."""
    run = step/ slope  # horizontal length of the jog for top and bottom edges
    x1 = L/2 - run/2 - 4; x2 = x1 + run + 8
    pts = [(0,0),(x1,0),(x2,step),(L,step),(L,step+band),(x2- (0),step+band)]
    # bottom edge mirrors the top edge jog, shifted so the band keeps its thickness on the diagonal
    pts = [(0,0),(x1+band*0.35,0),(x2+band*0.35,step),(L,step),(L,step+band),(x2-band*0.35,step+band),(x1-band*0.35,band),(0,band)]
    return poly(pts)

def rrect(x, y, w, h, r):
    return (f"M{f(x+r)},{f(y)} H{f(x+w-r)} A{f(r)},{f(r)} 0 0 1 {f(x+w)},{f(y+r)} V{f(y+h-r)} "
            f"A{f(r)},{f(r)} 0 0 1 {f(x+w-r)},{f(y+h)} H{f(x+r)} A{f(r)},{f(r)} 0 0 1 {f(x)},{f(y+h-r)} "
            f"V{f(y+r)} A{f(r)},{f(r)} 0 0 1 {f(x+r)},{f(y)} Z")

def mark_window(s=70, off=30, r=26):
    """Concept B: two equal rounded squares, offset on the diagonal. Where they overlap, the form opens (even-odd)."""
    return rrect(0, off, s, s, r) + rrect(off, 0, s, s, r)

def mark_turn2(R=100, t=40):
    """Concept C: one broad quarter-turn. Flat base on the left, rising flat end at the top right."""
    ro, ri = R, R - t
    # quarter annulus: centre at (0, R) ... turning from horizontal (bottom-left) to vertical (top-right)
    cx, cy = 0, 0
    return (f"M0,{f(ro)} A{f(ro)},{f(ro)} 0 0 0 {f(ro)},0 H{f(ri)} A{f(ri)},{f(ri)} 0 0 1 0,{f(ri)} Z")

def mark_bend(t=34, H=100, ang=32, upper=50, lower=50):
    """Concept C: a broad upright band that bends forward once at mid-height.
    Lower half stands vertical (footing); upper half leans forward (the turn). Outer joint rounded."""
    a = math.radians(ang)
    jx, jy = t / 2, H - lower           # joint centre
    lower_r = rect(0, jy, t, lower)
    ux, uy = math.sin(a), -math.cos(a)  # direction of the upper segment
    px, py = -uy, ux                    # perpendicular
    ex, ey = jx + ux * upper, jy + uy * upper
    pts = [(jx + px * t/2, jy + py * t/2), (ex + px * t/2, ey + py * t/2),
           (ex - px * t/2, ey - py * t/2), (jx - px * t/2, jy - py * t/2)]
    r = t / 2
    circ = f"M{f(jx - r)},{f(jy)} A{f(r)},{f(r)} 0 1 0 {f(jx + r)},{f(jy)} A{f(r)},{f(r)} 0 1 0 {f(jx - r)},{f(jy)} Z"
    return lower_r + poly(pts) + circ
