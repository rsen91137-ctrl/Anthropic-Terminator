# numbers shared by the model and the compositor. t = frame inside act three (24 a second)
import math
EM=1.20; LS=.05; SX=3.0; GAP0=4.5; KW,KH,KG=1.5,4.2,.45; BAND=2.55; BX,BY=-8.27,2.13
ADV={'，':.50}
def layout(side):                                                            # (character, left edge) in the leaf's own x, closing edge at 0
    s='安全跟不上，就' if side=='L' else '训练'; r=[]; x=0.
    for ch in s: r.append((ch,x-(.13*EM if ch=='，' else 0))); x+=(ADV.get(ch,1.)+LS)*EM
    wid=x-LS*EM; o=-.17-wid if side=='L' else .17
    return [(c,a+o) for c,a in r]
def ez(q): q=min(max(q,0.),1.); return q*q*(3-2*q)
def lerp(a,b,q): return tuple(x+(y-x)*q for x,y in zip(a,b)) if isinstance(a,tuple) else a+(b-a)*q
CLOSE={136:4.5,137:4.32,138:3.86,139:3.14,140:2.28,141:1.44,142:.72,143:.20}
def gap(t):
    if t<136: return GAP0
    if t>=144: return 0.
    a=int(t); q=t-a; return lerp(CLOSE[a],CLOSE.get(a+1,0.),q)
def camera(t):                                                               # place, target, width of the picture at the target (units)
    if t<96: q=(t-48)/47.; q=.35*q+.65*ez(q); return lerp((-3.4,-2.3,25.5),(-.6,-.45,24.2),q),lerp((.05,-.05,0.),(.15,0.,0.),q),lerp(19.6,17.7,q)
    if t<136: q=(t-108)/27.; return lerp((1.1,-1.5,17.5),(2.2,-.8,16.2),q),lerp((2.55,0.,0.),(2.95,0.,0.),q),lerp(12.2,11.2,q)
    if t<168: q=(t-136)/31.; return lerp((-1.2,-1.9,22.),(-.3,-1.1,20.5),ez(q*.9+.1)),(.0,.0,0.),lerp(15.6,14.2,q)
    q=(t-240)/11.; return lerp((-4.2,-5.2,13.5),(-3.2,-4.6,12.6),q),lerp((-.4,.1,0.),(.1,.1,0.),q),lerp(15.2,14.4,q)
def band(t):                                                                 # where the moving light stands
    if t<96: return lerp(-17.,15.,(t-48)/47.)
    if t<136: return lerp(-6.,10.,(t-108)/27.)
    if t<168: return lerp(-14.,16.,(t-138)/29.)
    return lerp(-10.,10.,(t-240)/11.)
def keys_there(t): return (t<120 , t<128)
def letters(t): return {k:1. for k in ('L安','L全','L跟','L不','L上','L，','L就','R训','R练')}
