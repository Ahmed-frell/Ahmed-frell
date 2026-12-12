import sys; sys.path.insert(0,'tools')
from glyphs import *; from marks import *
SP='/tmp/claude-0/s/832397333887/scratchpad/'
pairs = {'EX':5,'XP':6,'PL':10,'LO':3,'OZ':6,'ZA':3}
def word(e=0,track=4):
    g={'E':E(),'X':X(),'P':P(),'L':L(),'O':O(e),'Z':Z(),'A':A()}
    return build("EXPLOZA",g,pairs,track)
def wsvg(p,t,h): return f'<svg height="{h}" viewBox="-2 -4 {t+4} 108">{svg_word(p,t)}</svg>'
def msvg(d,vb,h,rule="nonzero"): return f'<svg height="{h}" viewBox="{vb}"><path fill-rule="{rule}" d="{d}"/></svg>'
pa,ta=word(7); pb,tb=word(0,7)
mA=O(7); mB=mark_shift(); mC=mark_turn()
rows=[("A Signature — turning O", wsvg(pa,ta,80), msvg(mA.d,"-2 -4 108 108",110,"evenodd")),
      ("B Change of View — shifted disc", wsvg(pb,tb,64), msvg(mB,"-2 -12 104 124",110)),
      ("C The Turn — one stepped band", wsvg(pb,tb,64), msvg(mC,"-4 -20 108 108",110))]
html='<html><body style="margin:40px;font:14px sans-serif">'+''.join(f'<p>{n}</p><div style="display:flex;gap:60px;align-items:center;margin-bottom:40px">{m}{w}</div><div style="display:flex;gap:16px;align-items:center;margin-bottom:40px">{m.replace("height=\"110\"","height=\"32\"")}{m.replace("height=\"110\"","height=\"24\"")}{m.replace("height=\"110\"","height=\"16\"")}</div>' for n,w,m in rows)+'</body></html>'
open(SP+'r2.html','w').write(html)
