import numpy as np
import os; os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('work',exist_ok=True); A='../../第一幕/程序/'; src=open(A+'audio.py').read(); src=src[:src.index('DR=Bus();SF=Bus()')].replace('N=384*FR','N=432*FR'); exec(src)
DR=Bus();SF=Bus();VO=Bus(); a=SF.add
# ---- drum guide; bar 7 is empty: exactly one bar, so the music track never has to be moved
for b in range(9):
    if b==6: continue
    for k,v,br in ((0,1.,.9),(12,.78,.7),(24,.80,.8),(32,.92,1.15),(40,1.,1.35)):
        f=b*48+k
        if f>=424 or 272<=f<288: continue
        q=.62 if f==336 else 1.
        DR.add(boom(v),f,.80,wet=.05);DR.add(clang(v,br),f,.95*q,wet=.34)
    for k in range(0,48,4):
        f=b*48+k
        if f<424 and not 272<=f<288 and not 336<=f<348: DR.add(bp(ns(.05),3500,11000)*np.exp(-t_(.05)*110),f,.07,pan=(-.3 if k%8 else .3))
def whoosh(f,d,g=.4,lo=300,hi=5000,k=2.4,pan=0.): t=t_(d);a(bp(ns(d),lo,hi)*(t/d)**k,f,g,pan=pan,wet=.15)
def thud(f,g=1.,base=.6): a(boom(1.1*g,95,30,.8),f,.9);a(clang(1.*g,.7,1.2,base),f,.7,wet=.45)
def clunk(f,g=1.,up=False):                                                             # a big breaker thrown: the light hums out (or in)
    a(clang(1.1*g,1.2,.35,.8),f,.9,wet=.5);a(boom(1.*g,150,45,.3),f,.8);d=.45;t=t_(d);fr=(120+260*(1-np.exp(-t*9))) if up else 240*np.exp(-t*3.2)+40;a(np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*6)*.22*g,f,wet=.3)
def glass(f,n=90,d=.9,g=1.):
    a(bp(ns(.25),1800,14000)*np.exp(-t_(.25)*22)*.75*g,f,wet=.2)
    for i in range(n): q=rng.random()**1.8*d;fr=2200+7000*rng.random();a(np.sin(2*np.pi*fr*t_(.12))*np.exp(-t_(.12)*(28+40*rng.random()))*.085*g*(1-q/d*.7),f+q*24,pan=rng.random()*1.8-.9,wet=.25)
def shot(f,g=1.): a(np.tanh(3*bp(ns(.35),60,9000)*np.exp(-t_(.35)*20))*.85*g,f,wet=.45);a(boom(1.5*g,190,38,.6),f,1.)
def tone(f,q,d=.09,g=.15,pan=0.): a(np.sin(2*np.pi*q*t_(d))*env(d,.004,.04)*g,f,pan=pan,wet=.12)
def zap(f,g=1.,d=.07): t=t_(d);a((np.sign(np.sin(2*np.pi*100*t))*.5+bp(ns(d),1500,9000)*.8)*np.exp(-t*26)*.34*g,f,wet=.18);a(bp(ns(.012),2500,12000)*np.exp(-t_(.012)*260)*.7*g,f)
def hum(f,n,g=1.): d=n/24;t=t_(d);a((np.sign(np.sin(2*np.pi*100*t))*.35+np.sin(2*np.pi*200*t)*.5+.25*np.sin(2*np.pi*1200*t))*env(d,.01,.03)*.042*g,f)
def motor(f,d,q=62,g=1.): t=t_(d);a((np.sign(np.sin(2*np.pi*np.cumsum(q+18*t/d)/SR))*.25+bp(ns(d),90,900)*.8)*env(d,.03,.03)*.30*g,f,wet=.3)
def weld(f,n,g=1.):
    d=n/24;t=t_(d);a(bp(ns(d),1800,9000)*(.6+.4*np.sign(np.sin(2*np.pi*100*t)))*env(d,.004,.03)*.13*g,f,pan=-.4)
    for i in range(int(n*7)): q=rng.random()*n;a(bp(ns(.012),2600+3000*rng.random(),15000)*np.exp(-t_(.012)*380)*.34*g,f+q,1.,pan=rng.random()*1.6-.8,wet=.12)
def snap(f,g=1.,pan=0.): a(bp(ns(.016),1200,9000)*np.exp(-t_(.016)*260)*.55*g,f,pan=pan,wet=.2);a(bp(ns(.02),900,6000)*np.exp(-t_(.02)*220)*.4*g,f+1.3,pan=pan,wet=.2)   # press camera
def key(f,g=1.,big=False):                                                          # one key of a keyboard: the cap, the plate, the way back up
    p=rng.random()*.5-.25; a(bp(ns(.010),1800,9000)*np.exp(-t_(.010)*420)*.50*g,f,pan=p,wet=.10); a(bp(ns(.03),180,900)*np.exp(-t_(.03)*130)*(.75 if big else .42)*g,f,pan=p,wet=.10); a(bp(ns(.008),2500,11000)*np.exp(-t_(.008)*500)*.22*g,f+.7,pan=p)
def flap(f,g=1.):                                                                       # the next file drops into place
    a(bp(ns(.05),500,6000)*np.exp(-t_(.05)*70)*.50*g,f,wet=.2); a(boom(.8*g,170,60,.16),f,.8); a(clang(.5*g,1.9,.09,2.),f,.5,wet=.15); a(bp(ns(.03),1500,9000)*np.exp(-t_(.03)*120)*.28*g,f-.9)
def beam(f,n,g=1.): d=n/24;t=t_(d);a((np.sin(2*np.pi*1870*t)*(.6+.4*np.sin(2*np.pi*31*t))+.6*np.sin(2*np.pi*2805*t)*(.5+.5*np.sin(2*np.pi*47*t))+1.6*np.sin(2*np.pi*93.5*t))*env(d,.02,.03)*.030*g,f,wet=.25)
def burst(f,n,g=1.): d=n/24;t=t_(d);h=np.repeat(rng.random(int(d*60)+2),SR//60)[:len(t)];a((bp(ns(d),700,12000)*(.35+.65*h)+.35*np.sign(np.sin(2*np.pi*60*t)))*env(d,.002,.01)*.30*g,f,wet=.05)
def engine(f,n,q0,q1,g=1.):                                                             # an old eight-cylinder coming closer
    d=n/24;t=t_(d);q=q0*(q1/q0)**((t/d)**1.2);ph=2*np.pi*np.cumsum(q*(1+.012*np.sin(2*np.pi*13*t)))/SR;x=sum(np.sin(k*ph+k*k*.7)/k**.75*(1.25 if k in (2,4) else 1.) for k in range(1,15));x=np.tanh(x*.9)+bp(ns(d),120,1800)*.55*(.6+.4*np.sin(ph*2));a(x*(.08+.92*(t/d)**2.3)*env(d,.03,.004)*.34*g,f,wet=.12)
def tyres(f,n,g=1.):
    d=n/24;t=t_(d);x=0
    for q in (830,1130,1490): x=x+np.sin(2*np.pi*np.cumsum(q*(1+.05*np.sin(2*np.pi*(17+q/200)*t)+.10*t/d))/SR)
    a((x*.35+bp(ns(d),900,4200)*.5)*(t/d)**.8*env(d,.02,.004)*.15*g,f,pan=.25,wet=.2)
def wreck(f,g=1.):                                                                       # doors, frame and glass at once, then the pieces come down
    a(np.tanh(2.6*bp(ns(.8),50,2600)*np.exp(-t_(.8)*6.5))*.75*g,f,wet=.25); a(boom(2.*g,125,26,1.1),f,1.15)
    for q,z in ((0,1.),(1.4,.7),(3.1,.55),(5.2,.4)): a(clang(1.*g*z,.8+.4*rng.random(),.35,.6+.6*rng.random()),f+q,.55,pan=rng.random()*1.2-.6,wet=.3)
    for _ in range(16): q=.8+10*rng.random(); a(bp(ns(.04),200,2600)*np.exp(-t_(.04)*90)*.45*g*(1-q/13),f+q,pan=rng.random()*1.6-.8,wet=.2)
# ---- bar 1  2028, and the tape runs back to 2023
thud(0,1.15,.5);a(bp(ns(.12),1500,12000)*np.exp(-t_(.12)*30)*.4,0)
d=8/24;t=t_(d);fq=2600+900*np.sin(2*np.pi*9*t)+700*np.sign(np.sin(2*np.pi*27*t))+2400*t/d;a(bp(np.sin(2*np.pi*np.cumsum(fq)/SR)+ns(d)*.45,900,8000)*env(d,.01,.01)*(.6+.4*np.sign(np.sin(2*np.pi*36*t)))*.21,1,wet=.05)
for f in (2,3,4,5,6,7): a(clang(.4,1.8,.07,2.3),f,.45)
whoosh(7,5/24,.75,300,9000,2.);thud(12,.75,.7)
d=1.5;t=t_(d);a(bp(ns(d),250,1400)*env(d,.05,.25)*(.7+.3*np.sin(2*np.pi*7*t))*.085,12)                                   # murmur of the room
for f,p in ((14,-.6),(17.5,.5),(19,.7),(22,-.4),(25,.6),(27,-.7),(28.5,.3),(30.5,-.2)): snap(f,.55,p)
thud(24,.6,.8);thud(32,1.,.5);thud(40,1.05,.42);motor(40,7/24,120,.55);tone(40,1870,.05,.10)
# ---- bar 2  a search in the real file: typed, found, and found again in every later version
thud(48,.9,.5);d=12/24;t=t_(d);a((bp(ns(d),150,900)*.5+np.sin(2*np.pi*120*t)*.25)*env(d,.03,.03)*.05,48)
for i,f in enumerate((48.2,49,50.1,51,52.3,53,54.1,54.9,56,57,58)): key(f,.75+.35*rng.random())
key(59.1,1.35,True);thud(60,.75,.7);tone(60,1175,.10,.10,-.1);tone(60.8,1568,.14,.09,.1);hum(60,36,.55)
for f,g in ((72,1.),(80,1.05),(88,1.15)): flap(f,g);tone(f,1175,.07,.085,-.1);tone(f+.8,1568,.10,.08,.1)
# ---- bar 3  he takes aim, the red spot finds the words, fire
d=24/24;t=t_(d);a((np.sin(2*np.pi*np.cumsum(520+900*(t/d)**2)/SR)*.6+np.sin(2*np.pi*np.cumsum(523+905*(t/d)**2)/SR)*.6)*env(d,.12,.01)*.060,96,wet=.3)
motor(96,8/24,150,.5);a(clang(.6,1.7,.10,2.),97,.55,wet=.1);a(clang(.6,1.5,.12,1.7),99,.55,wet=.1)
beam(108,12,1.6);tone(114.5,2350,.05,.20);tone(116.5,2350,.05,.20);tone(118.2,2350,.05,.20)
shot(120,1.1);shot(121.05,.85);shot(122.05,.95);shot(123,1.2);glass(123,150,.8,1.05);a(bp(ns(.18),900,9000)*np.exp(-t_(.18)*16)*.55,123.3,wet=.15);zap(124.2,.8);zap(126,.55)
# ---- 2026: the same search, nothing there
a(boom(1.2,120,48,.35),128,.9);d=.17;t=t_(d);a((np.sign(np.sin(2*np.pi*196*t))*.4+np.sin(2*np.pi*196*t))*env(d,.003,.05)*.16,128,wet=.12);d=.28;t=t_(d);a((np.sign(np.sin(2*np.pi*147*t))*.4+np.sin(2*np.pi*147*t))*env(d,.003,.12)*.17,131.2,wet=.15)
hum(128,16,.45);motor(134,5/24,230,.30);a(clang(.5,2.1,.08,2.2),139.6,.5,wet=.1);thud(136,.45,.9)
# ---- bar 4  the headline
a(boom(2.2,120,22,1.8),144,1.35);a(clang(1.5,.7,2.2,.42),144,.95,wet=.9);a(bp(ns(.6),40,700)*np.exp(-t_(.6)*6)*1.0,144,wet=.5);snap(144.4,.9,.2)
d=18/24;t=t_(d);a((np.sign(np.sin(2*np.pi*50*t))*.4+np.sin(2*np.pi*75*t)+.4*np.sin(2*np.pi*106*t))*env(d,.12,.03)*.13,150,wet=.2)
# ---- bars 4-5  one generation per hit
def gen(f,n,q=1250): thud(f,.55,.75);tone(f+.4,q,.05,.16);tone(f+1.7,q*1.5,.05,.14);a(clang(.6,1.5,.16,1.6),f+n*.5,.5,wet=.15)
for i,(f,n) in enumerate(((168,8),(176,8),(184,8),(192,12),(204,12))): gen(f,n,1000*2**(i*2/12))
weld(168,8,1.2);motor(176,8/24,90,.8);d=8/24;t=t_(d);a((np.sign(np.sin(2*np.pi*np.cumsum(180+260*t/d)/SR))*.4+bp(ns(d),900,5000)*.5)*env(d,.02,.02)*.20,184,wet=.2);weld(192,12,1.);motor(204,12/24,110,.8)
thud(216,.8,.6);weld(217,7,.8)
for i in range(30): f=216+16*(i/30)**.92;tone(f,1300+48*i,.028,.17,(-.4,.4)[i%2])
whoosh(217,15/24,.62,300,9000,2.4);thud(232,1.25,.45);a(bp(ns(.12),1500,12000)*np.exp(-t_(.12)*30)*.45,232);tone(232,2000,.22,.12);motor(232,8/24,140,.6)
d=9/24;t=t_(d);p=2*np.pi*np.cumsum(46+36*(1-np.exp(-t*13)))/SR;a(np.tanh(1.7*(np.sin(p)+.55*np.sin(2.01*p)+.30*np.sign(np.sin(3*p))))*env(d,.004,.06)*.26,232,wet=.2)   # the star, the number and the eyes turn red: a low switch-on
# ---- bar 6  2028: the spot is on a forehead; the man who built it takes an axe to it; a hand, the switch, the lights go one row after another
thud(240,1.,.5);beam(240,12,1.8);tone(240.5,2350,.05,.16)
for f,g in ((243,1.),(245.2,.7),(249,1.1),(251.2,.8)): a(boom(.9*g,72,40,.22),f,.8)
thud(252,.75,.7);whoosh(252.5,6/24,.62,250,5200,2.2)
a(np.tanh(2.2*bp(ns(.30),120,5200)*np.exp(-t_(.30)*17))*.70,258.2,wet=.2);a(clang(1.3,1.3,.35,.75),258.2,.8,wet=.25);a(boom(1.2,150,44,.30),258.2,.9)
a(boom(1.9,130,30,.8),260,1.15);a(np.tanh(2.4*bp(ns(.5),90,7000)*np.exp(-t_(.5)*8))*.62,260,wet=.3);glass(260,110,.55,.75);zap(260,1.3,.10);zap(261.4,1.1,.09);zap(262.8,.8,.08)
d=8/24;t=t_(d);a((np.sin(2*np.pi*100*t)+.5*np.sin(2*np.pi*200*t)+.2*np.sin(2*np.pi*400*t))*env(d,.05,.05)*.05,264)
clunk(264,1.35);a(clang(1.3,1.5,.2,1.25),268,.9,wet=.3);zap(268,1.1);zap(270,.6)
for i,f in enumerate((272,276,280,284)): clunk(f,1.15-.17*i)
d=16/24;t=t_(d);a((np.sin(2*np.pi*np.cumsum(120*np.exp(-t*2.3))/SR)+.5*np.sin(2*np.pi*np.cumsum(240*np.exp(-t*2.3))/SR))*(1-t/d)**.8*.22,272,wet=.2)
# ---- bar 7  nothing. then it wakes up
def eye(f,q,g=1.): d=.42;t=t_(d);a((np.sin(2*np.pi*np.cumsum(95+q*(1-np.exp(-t*13)))/SR)+.35*np.sign(np.sin(2*np.pi*60*t)))*np.exp(-t*5)*.15*g,f,wet=.45)
eye(298,420,.85);eye(310,520,1.);d=36/24;t=t_(d);a((np.sin(2*np.pi*36.7*t)+.6*np.sin(2*np.pi*55*t))*(t/d)**1.5*env(d,.05,.004)*.26,300)
d=10/24;t=t_(d);a(bp(ns(d),900,9500)*(t/d)**3.2*.30,326,wet=.1)
# ---- bar 8  the word, and he walks through it
a(boom(2.1,110,24,1.3),336,1.25);a(clang(1.6,.6,1.8,.42),336.4,.62,wet=.8);a(bp(ns(.10),1500,9000)*np.exp(-t_(.10)*36)*.28,336)
engine(334,14,52,118,1.);tyres(343,5,1.05);wreck(348,1.);glass(348,260,1.05,.95)
for f,g in ((360,1.),(363,1.05),(366,1.15)): a(clang(1.1*g,1.3,.16,1.0),f,.95,wet=.18);a(boom(.9*g,150,50,.18),f,.7)       # thrown three times, nothing
d=8/24;t=t_(d);a(np.sin(2*np.pi*np.cumsum(300+900*np.abs(np.sin(2*np.pi*6*t)))/SR)*env(d,.02,.03)*.07,368,wet=.5)
for i in range(5): a(clang(.55,1.7,.12,1.9),368+i*1.65,.55,pan=(-.3,.3)[i%2],wet=.2)
for i,f in enumerate((376,378,380,382)): clunk(f,.75+.13*i,True)
# ---- bar 9  all of them
thud(384,1.05,.5);d=12/24;t=t_(d);a(bp(ns(d),1200,9000)*np.exp(-t*5)*.30,384,wet=.25);motor(385,9/24,70,.8)
for f in (388,392.5): thud(f,.6,.7)
whoosh(394,13/24,.75,120,7000,1.8);d=12/24;t=t_(d);a((np.sin(2*np.pi*np.cumsum(55*2**(1.8*(t/d)**1.5))/SR)+.5*np.sin(2*np.pi*np.cumsum(82.5*2**(1.8*(t/d)**1.5))/SR))*(t/d)**1.2*.30,396)
thud(408,1.1,.5);d=.5;t=t_(d);a(np.tanh(2*(np.sin(2*np.pi*55*t)+np.sin(2*np.pi*82.4*t)+np.sin(2*np.pi*110.6*t)))*np.exp(-t*4)*.20,408,wet=.4);whoosh(410,6/24,.6,400,9000,2.6)
a(boom(1.3,150,34,.6),416,1.);a(clang(1.2,1.5,.35,1.4),420,.9,wet=.2)
# ---- the original voice, 1984 trailer: "And it absolutely will not | stop"; the vowel of "stop" sits on 336
VOICE=os.path.exists('work/t1_vocals.wav'); sr,v=wavfile.read('work/t1_vocals.wav') if VOICE else (44100,np.zeros((44100*26,2),np.int16)); from math import gcd
if not VOICE: print('没有 work/t1_vocals.wav，这次不带那句原声；先运行 python3 分离人声.py')
v=v.astype(float)/(32768 if v.dtype==np.int16 else 2**31 if v.dtype==np.int32 else 1.)
if v.ndim==1: v=np.stack([v,v],1)
from scipy.signal import resample_poly
def cut(x0,x1,fi=.012,fo=.05):
    s=v[int((x0-50)*sr):int((x1-50)*sr)].mean(1); g_=gcd(SR,sr); s=resample_poly(s,SR//g_,sr//g_); n=len(s); w=np.minimum(1,np.minimum(np.arange(n)/(fi*SR),(n-np.arange(n))/(fo*SR))); s=bp(s,95,None)*w; e=np.sqrt(np.convolve(s**2,np.ones(1200)/1200,'same'))+1e-5; s=s*(np.maximum(e,.02)/.20)**(-.35); return s
line=cut(64.98,67.34); VO.add(line/max(np.abs(line).max(),1e-9)*.80,336+(64.98-67.045)*24,1.,wet=.10)
X=DR.out()[:,:N]*.62; Y_=SF.out()[:,:N]*.80; V=VO.out()[:,:N]
e=np.abs(V).max(0); from scipy.ndimage import maximum_filter1d as mf,uniform_filter1d as uf
duck=1-.42*np.clip(uf(mf(e,int(.05*SR)),int(.03*SR))/.35,0,1); X=X*duck; Y_=Y_*duck
g=np.ones(N); g[424*FR:]=0; g[424*FR-60:424*FR]=np.linspace(1,0,60)
q=np.ones(N); q[288*FR:]=1; tail=np.interp(np.arange(N),[287.5*FR,288*FR,293*FR],[1,1,0]); q[288*FR:298*FR]=tail[288*FR:298*FR]                 # the last hum is gone within five frames: real silence before the eye
X=X*g*q; Y_=Y_*g*q; V=V*g
src2=open(A+'audio.py').read(); exec(src2[src2.index('from scipy.ndimage import maximum_filter1d'):src2.index('import sys')])
Z=master(X+Y_+V,.74); wr('work/成片声音.wav',Z)
for n,x in (('鼓加音效',X+Y_),('只有音效',Y_)): wr('work/'+n+'.wav',master(x,.74))                # without the voice
for k in range(9): s=Z[:,k*48*FR:(k+1)*48*FR]; print(k+1,'%.1f dB'%(20*np.log10(np.sqrt((s**2).mean())+1e-9)),end=' | ')
print(); print('silence 292-297: %.1f dB'%(20*np.log10(np.sqrt((Z[:,293*FR:297*FR]**2).mean())+1e-9)),' 424-432 peak',np.abs(Z[:,424*FR:]).max())
_,L2=wavfile.read('../../第二幕/声音/第二幕_鼓加音效.wav'); L2=L2.astype(float).T/32768; wr('work/教程版声音.wav',np.concatenate([L2[:,408*FR:432*FR],Z],1))      # one second of act two leads in
