import numpy as np,re
import os; os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('work',exist_ok=True); A='../../第一幕/程序/'; src=open(A+'audio.py').read(); src=src[:src.index('DR=Bus();SF=Bus()')].replace('N=384*FR','N=432*FR'); exec(src)
DR=Bus();SF=Bus(); a=SF.add
for b in range(9):
    for k,v,br in ((0,1.,.9),(12,.78,.7),(24,.80,.8),(32,.92,1.15),(40,1.,1.35)):
        f=b*48+k
        if f>=424 or 280<=f<288: continue
        DR.add(boom(v),f,.80,wet=.05);DR.add(clang(v,br),f,.95,wet=.34)
    for k in range(0,48,4):
        f=b*48+k
        if f<424 and not 280<=f<288: DR.add(bp(ns(.05),3500,11000)*np.exp(-t_(.05)*110),f,.07,pan=(-.3 if k%8 else .3))
def whoosh(f,d,g=.4,lo=300,hi=5000,k=2.4,pan=0.): t=t_(d);a(bp(ns(d),lo,hi)*(t/d)**k,f,g,pan=pan,wet=.15)
def thud(f,g=1.,base=.6): a(boom(1.1*g,95,30,.8),f,.9);a(clang(1.*g,.7,1.2,base),f,.7,wet=.45)
def clunk(f,g=1.):                                                                       # a big breaker thrown, the light hums out
    a(clang(1.1*g,1.2,.35,.8),f,.9,wet=.5);a(boom(1.*g,150,45,.3),f,.8);d=.45;t=t_(d);a(np.sin(2*np.pi*np.cumsum(240*np.exp(-t*3.2)+40)/SR)*np.exp(-t*6)*.22*g,f,wet=.3)
def glass(f,n=90,d=.9,g=1.):
    a(bp(ns(.25),1800,14000)*np.exp(-t_(.25)*22)*.75*g,f,wet=.2)
    for i in range(n):
        q=rng.random()**1.8*d;fr=2200+7000*rng.random();a(np.sin(2*np.pi*fr*t_(.12))*np.exp(-t_(.12)*(28+40*rng.random()))*.085*g*(1-q/d*.7),f+q*24,pan=rng.random()*1.8-.9,wet=.25)
def shot(f,g=1.): a(np.tanh(3*bp(ns(.35),60,9000)*np.exp(-t_(.35)*20))*.85*g,f,wet=.45);a(boom(1.5*g,190,38,.6),f,1.)
def tone(f,q,d=.09,g=.15,pan=0.): a(np.sin(2*np.pi*q*t_(d))*env(d,.004,.04)*g,f,pan=pan,wet=.12)
# bar 1  through the years, then all the way out
for f in (0,12,24): thud(f,.8)
for f in (3,15,26): whoosh(f,7/24 if f<20 else 5/24,.55)
d=.9;t=t_(d);a(bp(ns(d),250,1400)*env(d,.05,.3)*(.7+.3*np.sin(2*np.pi*7*t))*.10,0)          # murmur
whoosh(32,8/24,.75,200,9000,1.6);thud(40,1.);d=8/24;t=t_(d);a((np.sin(2*np.pi*110*t)+np.sin(2*np.pi*165*t)+np.sin(2*np.pi*220*t))*env(d,.05,.05)*.05,40,wet=.4)
# bar 2  everything goes in
def suck(f,n,g=.6,lo=120,hi=7000):                                                       # air pulled through a gate: rises, then is cut off
    d=n/24;t=t_(d);k=t/d;a(bp(ns(d),lo,hi)*(.25+.75*k**1.6)*np.minimum(1,(1-k)*18)*g,f,wet=.25);a(np.sin(2*np.pi*np.cumsum(52+90*k**2)/SR)*(.3+.7*k)*np.minimum(1,(1-k)*18)*g*.55,f,wet=.1)
suck(48,12,.75);thud(48,.9,.6)
for i in range(70): q=rng.random()**.8*10.5; fr=1800+5200*rng.random(); a(np.sin(2*np.pi*fr*t_(.05))*np.exp(-t_(.05)*90)*.055,48+q,pan=rng.random()*1.8-.9,wet=.2)     # single squares ticking past
a(clang(1.3,.8,.7,.55),60,1.,wet=.35);a(boom(1.4,140,40,.5),60,1.)                                                                                                   # the knife comes down
d=8/24;t=t_(d);a(bp(ns(d),1800,12000)*env(d,.03,.10)*(.55+.45*np.sin(2*np.pi*26*t))*.42,63,wet=.15);a(clang(.9,1.3,.25,1.1),70,.7,wet=.25)
suck(72,8,.8,200,9000);d=8/24;t=t_(d);a(bp(ns(d),900,6000)*(np.abs(np.sin(2*np.pi*17*t))**3)*.34,72,wet=.2);thud(72,.7,.8)                                              # paper
d=8/24;t=t_(d);k=t/d;w_=2*np.pi*np.cumsum(70+520*k**2.2)/SR;a((np.sin(w_)+.5*np.sin(2*w_)+.3*np.sign(np.sin(w_*.5)))*(.25+.75*k)*.22,80,wet=.3)                          # light climbs
a(bp(ns(.5),1500,14000)*np.exp(-t_(.5)*9)*.55,88,wet=.4);a(boom(1.5,120,34,.8),88,1.);d=8/24;t=t_(d);a((np.sin(2*np.pi*118*t)+.4*np.sin(2*np.pi*236*t)+.25*np.sign(np.sin(2*np.pi*59*t)))*env(d,.01,.05)*.20,88,wet=.3)
# bar 3  their own code: hands off
tone(96,900,.05);[tone(f,q,.05,.16) for f,q in ((98,1250),(102,1870))]
for i,f in enumerate((108,111)): a(clang(.5,1.6,.12,2.2),f,.5,wet=.1)
whoosh(112,4/24,.35);shot(116,1.);thud(120,.8,.9);glass(120)
d=4/24;t=t_(d);a((np.sign(np.sin(2*np.pi*np.cumsum(40+130*(t/d)**2)/SR))*.4+bp(ns(d),500,4000)*.6)*(t/d)*.24,128)
for i in range(8): shot(131.4+i*.58,.42)
clunk(136,1.2);glass(136,60,.6,.7)
for i,f in enumerate((138,139.5,141,142.5)): clunk(f,.45+.05*i)
# bar 4  the last one
tone(144,1320,.5,.10);whoosh(144,6/24,.25)
tone(156,1250,.08,.2);tone(158,1870,.08,.16)
d=5/24;t=t_(d);a(bp(ns(d),900,12000)*(.6+.4*np.sign(np.sin(2*np.pi*70*t)))*env(d,.003,.03)*.34,168)
d=4/24;t=t_(d);a(np.sin(2*np.pi*np.cumsum(5200*np.exp(-t*16)+180)/SR)*np.exp(-t*7)*.34,173);a(bp(ns(.03),2000,9000)*np.exp(-t_(.03)*160)*.6,176);tone(176,2100,.25,.05)
whoosh(182,10/24,.5,120,6000,2.)
# bar 5  the gate; the sentence strikes, sticks, strikes again
FG=Bus()                                                                                 # close to the ear: never muffled
def zap(f,g=1.,d=.07): t=t_(d);FG.add((np.sign(np.sin(2*np.pi*100*t))*.5+bp(ns(d),1500,9000)*.8)*np.exp(-t*26)*.34*g,f,wet=.18);FG.add(bp(ns(.012),2500,12000)*np.exp(-t_(.012)*260)*.7*g,f)
def hum(f,n,g=1.): d=n/24;t=t_(d);FG.add((np.sign(np.sin(2*np.pi*100*t))*.35+np.sin(2*np.pi*200*t)*.5+.25*np.sin(2*np.pi*1200*t))*env(d,.004,.01)*.050*g,f)
def motor(f,d,q=62,g=1.): t=t_(d);a((np.sign(np.sin(2*np.pi*np.cumsum(q+18*t/d)/SR))*.25+bp(ns(d),90,900)*.8)*env(d,.03,.03)*.30*g,f,wet=.3)
for f,d in ((192,8),(204,12),(216,6),(224,8),(232,5)): motor(f,d/24,62 if f not in(204,224) else 84)
for f in (192,216,236): thud(f,.9,.5)
for f in (204,224): a(bp(ns(.4),2500,12000)*np.exp(-t_(.4)*7)*.22,f,wet=.2)
import sys; sys.path.insert(0,'.'); from b3 import lamp
pr=0.
for f in range(192,312):                                                                 # every time the letters come back, a tube strikes
    L,R_=lamp(f); v=max(L+R_); n=sum(1 for x in L+R_ if x>.3)
    if 204<=f<216 or 224<=f<232: pr=0.; continue
    if v>.55 and pr<=.45: zap(f,.55+.35*min(1.6,v)*(1.25 if f in(290,293) else .8))
    if v>.55: hum(f,1.02,.5+.05*n)
    pr=v
# bar 6  the gap
d=40/24;t=t_(d);a((np.sin(2*np.pi*41*t)+.6*np.sin(2*np.pi*61.5*t))*env(d,.2,.02)*.20,240)
for f in (252,264,272): motor(f,3/24,70,.8);a(clang(1.,1.,.35,.6),f+2,.8,wet=.4)
d=4/24;t=t_(d);a((np.sin(2*np.pi*np.cumsum(95+520*(1-np.exp(-t*20)))/SR))*env(d,.01,.02)*.26,284,wet=.2)
whoosh(282,6/24,.7,60,3000,2.2)
# shut
a(boom(2.2,120,22,1.8),288,1.35);a(clang(2.2,.9,2.4,.42),288,1.2,wet=.9);a(bp(ns(.6),40,700)*np.exp(-t_(.6)*6)*1.0,288,wet=.5)
# bar 8  inside: calm, one key after the other, nothing flickers
for i in range(9): a(clang(.55,1.8,.10,1.7+.1*(i%2)),336+i*1.25,.6,pan=.1,wet=.15)
thud(347,.7,.7)
for i in range(19): tone(348+i*.75,1700 if i%3 else 1420,.03,.05,-.3)
for i in range(9): tone(349+i*1.9,980,.05,.17,.1);a(bp(ns(.02),700,3000)*np.exp(-t_(.02)*180)*.35,349+i*1.9)
thud(368,1.05,.9);tone(368,740,.16,.18);tone(368,1110,.16,.10)
# bar 9  red
d=1.;t=t_(d);a((np.sign(np.sin(2*np.pi*50*t))*.35+np.sin(2*np.pi*100*t))*env(d,.004,.05)*.12*(.6+.4*(t/d)),384);thud(384,1.1,.5);a(bp(ns(.12),1500,12000)*np.exp(-t_(.12)*30)*.4,384)
d=16/24;t=t_(d);a((np.sin(2*np.pi*np.cumsum(55*2**(2.2*(t/d)**1.6))/SR)+.5*np.sin(2*np.pi*np.cumsum(82.5*2**(2.2*(t/d)**1.6))/SR))*(t/d)**1.5*.30,392);whoosh(392,16/24,.45,400,8000,3.)
a(boom(1.3,70,26,.9),408,1.);a(clang(1.2,1.5,.35,1.4),416,.9,wet=.2);a(boom(1.2,150,40,.4),416,1.)
import sys; SFX='sfx' in sys.argv; X=(0 if SFX else DR.out()[:, :N]*.62)+SF.out()[:, :N]*.80
lo=np.stack([bp(bp(c,None,400),None,400) for c in X])*np.interp(np.arange(N),[288*FR,291*FR,300*FR,336*FR],[1.25,1.1,.62,.62])                                # behind the door
i0,i1=int(289.5*FR),336*FR; w=np.zeros(N); w[i0:i1]=1; r=int(.03*SR); w[i0-r:i0]=np.linspace(0,1,r); w[i1:i1+240]=np.linspace(1,0,240); X=X*(1-w)+lo*w+FG.out()[:, :N]*.80
g=np.ones(N); g[424*FR:]=0; g[424*FR-60:424*FR]=np.linspace(1,0,60); X=X*g
src2=open(A+'audio.py').read(); exec(src2[src2.index('from scipy.ndimage import maximum_filter1d'):src2.index('import sys')])
Y=master(X,.74); wr('work/'+('只有音效' if SFX else '鼓加音效')+'.wav',Y)
for k in range(9): s=Y[:,k*48*FR:(k+1)*48*FR]; print(k+1,'%.1f dB'%(20*np.log10(np.sqrt((s**2).mean())+1e-9)),end=' | ')

