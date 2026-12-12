import sys; sys.path.insert(0,'tools')
from glyphs import *; from marks import *
SP='/tmp/claude-0/s/832397333887/scratchpad/'
pairs = {'EX':5,'XP':6,'PL':10,'LO':3,'OZ':6,'ZA':3}
def word(o,z=None,track=4,pr=pairs):
    g={'E':E(),'X':X(),'P':P(),'L':L(),'O':o,'Z':z or Z(),'A':A()}
    return build("EXPLOZA",g,pr,track)
def wsvg(p,t,h): return f'<svg height="{h}" viewBox="-2 -10 {t+4} 120">{svg_word(p,t)}</svg>'
def msvg(d,vb,h,rule="nonzero"): return f'<svg height="{h}" viewBox="{vb}"><path fill-rule="{rule}" d="{d}"/></svg>'
rows=[]
for gap,sl,cut in [(5,7,50),(5,8,44),(6,9,42)]:
    o=O_horizon(gap,sl,cut=cut); p,t=word(o,pr={**pairs,'LO':2,'OZ':4})
    rows.append((f"A horizon O gap {gap} slide {sl} cut {cut}", wsvg(p,t,80), msvg(o.d,"-6 -6 124 112",110)))
z=Z_glide(); p,t=word(O(0),z,5)
rows.append(("C Z glide", wsvg(p,t,80), msvg(z.d,"-20 -20 104 140",110)))
html='<html><body style="margin:40px;font:14px sans-serif">'+''.join(f'<p>{n}</p><div style="display:flex;gap:60px;align-items:center">{m}{w}</div><div style="display:flex;gap:16px;align-items:center;margin:16px 0 34px">{m.replace("height=\"110\"","height=\"32\"")}{m.replace("height=\"110\"","height=\"24\"")}{w.replace("height=\"80\"","height=\"22\"")}<span style="width:30px"></span>{w.replace("height=\"80\"","height=\"14\"")}</div>' for n,w,m in rows)+'</body></html>'
open(SP+'r5.html','w').write(html)
