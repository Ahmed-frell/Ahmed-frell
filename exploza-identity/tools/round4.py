import sys; sys.path.insert(0,'tools')
from glyphs import *; from marks import *
SP='/tmp/claude-0/s/832397333887/scratchpad/'
pairs = {'EX':5,'XP':6,'PL':10,'LO':3,'OZ':6,'ZA':3}
def word(o,z=None,track=4):
    g={'E':E(),'X':X(),'P':P(),'L':L(),'O':o,'Z':z or Z(),'A':A()}
    return build("EXPLOZA",g,pairs,track)
def wsvg(p,t,h): return f'<svg height="{h}" viewBox="-2 -10 {t+4} 120">{svg_word(p,t)}</svg>'
def msvg(d,vb,h,rule="nonzero"): return f'<svg height="{h}" viewBox="{vb}"><path fill-rule="{rule}" d="{d}"/></svg>'
rows=[]
for gap,sl in [(5,8),(6,12),(7,16)]:
    o=O_horizon(gap,sl); p,t=word(o)
    rows.append((f"A horizon O gap {gap} slide {sl}", wsvg(p,t,80), msvg(o.d,"-6 -6 124 112",110)))
for k in [0.55,0.75]:
    z=Z_turn(k=k); p,t=word(O(0),z,5)
    rows.append((f"C Z turn k{k}", wsvg(p,t,80), msvg(z.d,"-20 -20 104 140",110)))
html='<html><body style="margin:40px;font:14px sans-serif">'+''.join(f'<p>{n}</p><div style="display:flex;gap:60px;align-items:center">{m}{w}</div><div style="display:flex;gap:16px;align-items:center;margin:16px 0 34px">{m.replace("height=\"110\"","height=\"32\"")}{m.replace("height=\"110\"","height=\"24\"")}{w.replace("height=\"80\"","height=\"22\"")}</div>' for n,w,m in rows)+'</body></html>'
open(SP+'r4.html','w').write(html)
