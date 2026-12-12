import sys; sys.path.insert(0,'tools')
from glyphs import *
pairs = {'EX':5,'XP':6,'PL':10,'LO':3,'OZ':6,'ZA':3}
def word(o_ecc=0.0, z=None):
    g = {'E':E(),'X':X(),'P':P(),'L':L(),'O':O(o_ecc),'Z':z or Z(),'A':A()}
    return build("EXPLOZA", g, pairs, tracking=4)
def wsvg(parts,total,fill='#111',h=100):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -4 {total+4} 108" fill="{fill}">{svg_word(parts,total)}</svg>'
out=[]
for e in [0,4,7,10]:
    p,t=word(e); out.append((f"O eccentric {e}", wsvg(p,t)))
html='<html><body style="margin:40px;background:#fff;font:14px sans-serif">'+''.join(f'<p>{n}</p><div style="height:90px">{s.replace("<svg ","<svg height=90 ")}</div><div style="height:28px;margin:8px 0 30px">{s.replace("<svg ","<svg height=28 ")}</div>' for n,s in out)+'</body></html>'
open('/tmp/claude-0/s/832397333887/scratchpad/r1.html','w').write(html)
