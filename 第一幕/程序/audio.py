import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
# drums + effects for act 1, all synthesised here; one bar = 48 frames, hits on 0/12/24/32/40
SR=48000;FR=SR//24;N=384*FR;rng=np.random.default_rng(7)
def bp(x,lo,hi,o=2):
    if lo and hi: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif hi: s=butter(o,hi,'low',fs=SR,output='sos')
    else: s=butter(o,lo,'high',fs=SR,output='sos')
    return sosfilt(s,x)
t_=lambda d:np.arange(int(d*SR))/SR
ns=lambda d:rng.standard_normal(int(d*SR))
def swp(f0,f1,d,k=6.):  # exponential pitch drop
    t=t_(d);f=f1+(f0-f1)*np.exp(-t*k/d);return np.sin(2*np.pi*np.cumsum(f)/SR)
IRn=int(1.7*SR);ir=np.stack([rng.standard_normal(IRn)*np.exp(-np.arange(IRn)/SR*3.6) for _ in range(2)]);ir=np.stack([bp(c,180,6500) for c in ir]);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
class Bus:
    def __init__(s): s.d=np.zeros((2,N+3*SR));s.w=np.zeros((2,N+3*SR))
    def add(s,x,f,g=1.,pan=0.,wet=.0):
        i=int(round(f*FR));pan=float(np.clip(pan,-1,1));x=np.asarray(x);x=np.stack([x*np.sqrt(.5*(1-pan)),x*np.sqrt(.5*(1+pan))])*1.41 if x.ndim==1 else x
        n=min(x.shape[1],s.d.shape[1]-i);s.d[:,i:i+n]+=x[:,:n]*g;s.w[:,i:i+n]+=x[:,:n]*g*wet
    def out(s): return s.d+np.stack([fftconvolve(s.w[c],ir[c])[:s.w.shape[1]] for c in (0,1)])
def clang(v=1.,bright=1.,d=1.1,base=1.):
    t=t_(d);x=np.zeros_like(t)
    for f,a,k in ((183,1.,5.),(291,.85,6),(437,.75,7.5),(612,.6,9),(958,.5,11),(1377,.42*bright,13),(2110,.34*bright,17),(3320,.22*bright,22),(4870,.13*bright,30)): x+=a*np.sin(2*np.pi*f*base*t+rng.random()*6)*np.exp(-t*k)
    x+=bp(ns(d),1800,9000)*np.exp(-t*55)*1.4*bright;return x*v*.20
def boom(v=1.,f0=110,f1=40,d=.75):
    t=t_(d);return np.tanh(1.8*swp(f0,f1,d,9)*np.exp(-t*4.6))*v*.8
def env(d,a,r):
    t=t_(d);return np.minimum(1,t/a)*np.minimum(1,(d-t)/r)
DR=Bus();SF=Bus()
# ------------ drum guide, long long short short short, one bar = 48 frames
for b in range(1,8):
    if b==2: continue
    for k,v,br in ((0,1.,.9),(12,.78,.7),(24,.80,.8),(32,.92,1.15),(40,1.,1.35)):
        f=b*48+k
        if f>=376: continue
        DR.add(boom(v),f,.80,wet=.05);DR.add(clang(v,br),f,.95,wet=.34)
    if b>=3:
        for k in range(0,48,4):
            f=b*48+k
            if f<376: DR.add(bp(ns(.05),3500,11000)*np.exp(-t_(.05)*110),f,.05+.012*(b-3),pan=(-.3 if k%8 else .3))
# ------------ effects
d=2.05;t=t_(d);SF.add((np.sin(2*np.pi*36.7*t)+.6*np.sin(2*np.pi*55*t+.4*np.sin(2*np.pi*.7*t))+.25*np.sin(2*np.pi*73.6*t))*env(d,.05,.05)*.16,0)
w=bp(ns(d),160,900)*env(d,.4,.1)*(.6+.4*np.sin(2*np.pi*.6*t));SF.add(w*.10,0,wet=.3)
SF.add(clang(1.1,.6,1.8,.62),0,1.1,wet=.6);SF.add(boom(1.,80,32,1.2),0,.8)
def zap(f,p=0.,g=1.,top=2600,d=.24):
    t=t_(d);SF.add((np.sin(2*np.pi*np.cumsum(380+top*np.exp(-t*15))/SR)+.35*bp(ns(d),1500,7000)*np.exp(-t*30))*np.exp(-t*15)*.17*g,f,pan=p,wet=.4)
for f,p,g in ((1,-.5,1.),(3,.6,.8),(6,.4,.7),(9,.7,.9),(12,-.2,1.3),(14,.3,1.1),(17,-.6,.7)): zap(f,p,g)
x=bp(ns(1.),40,420)*np.exp(-t_(1.)*3.2);SF.add(x*.55,2,pan=.5,wet=.3);SF.add(boom(.9,70,30,.7),12,.55)
d=1.;t=t_(d);q=t/d;SF.add(np.sin(2*np.pi*np.cumsum(34+26*q**2.2)/SR)*(.25+.75*q**1.6)*env(d,.10,.01)*.42,24);SF.add(bp(ns(d),120,900)*q**2.6*.34,24,wet=.25)
for k in range(9): SF.add(bp(ns(.02),900,4200)*np.exp(-t_(.02)*220)*.20*(k/9),24+24*(k/9)**.62,1.,pan=rng.random()-.5,wet=.35)   # grit falling, faster and faster
d=6/24;t=t_(d);SF.add(bp(ns(d),300,2600)*(t/d)**2.2*.55,42)                                                         # foot falls
for i in range(26):                                                                                               # bone crunch
    a=rng.random()**1.7*.26;q=.012+.03*rng.random();SF.add(bp(ns(q),500+2200*rng.random(),7500)*np.exp(-t_(q)*130)*(.95-a*2.2),48+a*24,1.,pan=rng.random()*1.2-.6,wet=.10)
SF.add(boom(1.3,140,30,1.3),48,1.0,wet=.05)
# rewind: earlier sound backwards at double speed + squeal
pre=(DR.out()+SF.out())[:, :60*FR];rv=pre[:,::-1];idx=np.arange(0,rv.shape[1]-1,60*FR/(36*FR));rv=np.stack([np.interp(idx,np.arange(rv.shape[1]),c) for c in rv]);SF.add(rv[:,:36*FR]*.55,60)
d=36/24;t=t_(d);fq=1500+700*np.sin(2*np.pi*5.3*t)+420*np.sign(np.sin(2*np.pi*19*t));sq=bp(np.sin(2*np.pi*np.cumsum(fq)/SR)+.8*ns(d)*.5,900,5200)*env(d,.02,.01)*(.65+.35*np.sign(np.sin(2*np.pi*31*t)));SF.add(sq*.13,60,wet=.05)
for f in (60,72,80,88): SF.add(clang(.8,1.4,.25,1.9),f,.55,wet=.08);SF.add(boom(.7,160,60,.2),f,.5)
SF.add(boom(1.,120,30,.35),96,.9)
# 0:04:00 black, three rows: the red name flies in and stops dead, light runs over the steel, the question comes on, the sign loses its power
d=8/24;t=t_(d);x=ns(d);y=np.zeros_like(x);B=8
for i in range(B):                                                                                                 # coming closer: noise that opens up, louder and louder
    a=int(i*len(x)/B);e=int(min(len(x),(i+1.3)*len(x)/B));y[a:e]+=bp(x[a:e],90,420*2**(i*.52))*np.minimum(1,np.minimum(np.arange(e-a)/300,(e-a-np.arange(e-a))/300))
SF.add(y*(t/d)**2.2*.62,98,wet=.12)
SF.add(boom(1.6,120,27,1.3),106,1.05);SF.add(clang(1.2,.75,1.6,.5),106,.55,wet=.5)
d=1.2;t=t_(d);x=bp(ns(d),3200,14000)*np.minimum(1,t/.10)*np.exp(-np.maximum(0,t-.10)*13)*.22                      # light over steel: a long bright ring
for f,a,k in ((2310,.24,4.),(3470,.22,5.),(4985,.17,6.5),(7240,.11,9.)): x+=a*np.sin(2*np.pi*f*t+rng.random()*6)*np.minimum(1,t/.05)*np.exp(-t*k)*.24
SF.add(np.stack([x*np.linspace(1.1,.3,len(x)),x*np.linspace(.5,1.1,len(x))]),113,.55,wet=.5)
def bzz(f,d,g):                                                                                                    # bad contact: mains buzz, cut up
    t=t_(d);n=len(t);cut=np.repeat(rng.random(n//600+1)>.38,600)[:n];SF.add(bp(np.sign(np.sin(2*np.pi*100*t))*(.6+.4*rng.random(n))+.5*ns(d)[:n],1400,8500)*cut*env(d,.002,.02)*g,f,wet=.12)
SF.add(boom(.8,86,38,.45),121,.62)
for f,d,g in ((121,3/24,.10),(129,4/24,.14),(136,3/24,.14),(142,2/24,.10)): bzz(f,d,g)
d=.9;t=t_(d);SF.add((np.sin(2*np.pi*np.cumsum(38+150*np.exp(-t*4.2))/SR)+.35*np.sign(np.sin(2*np.pi*np.cumsum(30+70*np.exp(-t*4.2))/SR)))*np.exp(-t*3.4)*.30,136,wet=.25)      # power goes
d=13/24;t=t_(d);SF.add(bp(ns(d),900,9500)*(t/d)**3.2*.42,131,wet=.1)                                                 # reverse cymbal into 0:06:00
SF.add(boom(1.2,90,30,1.1),144,.9);SF.add(clang(1.,1.,1.6,.75),144,.5,wet=.5)
d=1.;t=t_(d);SF.add(bp(ns(d),120,700)*env(d,.1,.3)*.05,144)                                                           # city air
d=1.5;t=t_(d);SF.add(boom(1.5,75,24,1.5),168,1.1);x=ns(d);y=np.zeros_like(x);B=12
for i in range(B):                                                                                                # shock wave: noise whose top end closes
    a=int(i*len(x)/B);z=int(min(len(x),(i+1.35)*len(x)/B));hi=7000*(1-i/B)**2+260;seg=bp(x[a:z],60,hi)*np.minimum(1,np.minimum(np.arange(z-a)/800,(z-a-np.arange(z-a))/800));y[a:z]+=seg
SF.add(y*np.exp(-t*2.6)*.62,168,wet=.2)
zap(173,.5,1.5,3000,.2)
x=bp(ns(1.1),35,900)*np.exp(-t_(1.1)*3.4);SF.add(x*.75,176,wet=.2);SF.add(boom(1.3,100,28,1.),176,.9);SF.add(boom(1.,120,36,.5),184,.8)
for f,p in ():                                                                  # laser fire
    d=.22;t=t_(d);SF.add(np.sin(2*np.pi*np.cumsum(420+2600*np.exp(-t*16))/SR)*np.exp(-t*17)*.16,f,pan=p,wet=.35)
d=1.;t=t_(d);SF.add((np.sin(2*np.pi*120*t)+.5*np.sin(2*np.pi*240*t))*env(d,.02,.02)*.045,192)                           # server hum
x=ns(d);y=np.zeros_like(x);B=16
for i in range(B):
    a=int(i*len(x)/B);z=int(min(len(x),(i+1.3)*len(x)/B));c=250*np.exp(i/B*3.1);y[a:z]+=bp(x[a:z],c*.6,min(c*1.9,20000))*np.minimum(1,np.minimum(np.arange(z-a)/500,(z-a-np.arange(z-a))/500))
SF.add(y*(t/d)**2.4*.60,192)
SF.add(clang(1.3,.8,1.8,.55),216,.95,wet=.6);SF.add(boom(1.2,110,34,.9),216,.9)
for f,g in ((224,1.35),):
    d=.33;t=t_(d);SF.add((np.sin(2*np.pi*np.cumsum(170+560*(1-np.exp(-t*20)))/SR)+.4*np.sign(np.sin(2*np.pi*100*t)))*np.exp(-t*8)*.13*g,f,wet=.3)
for i in range(150):                                                                                              # welding sparks on the drum
    a=rng.random()**1.35*8.;SF.add(bp(ns(.012),2600+3000*rng.random(),15000)*np.exp(-t_(.012)*380)*(.55-.045*a),232+a,1.,pan=rng.random()*1.6-1.1,wet=.12)
d=8/24;t=t_(d);SF.add(bp(ns(d),1800,9000)*(.6+.4*np.sign(np.sin(2*np.pi*100*t)))*env(d,.004,.03)*.16,232,pan=-.4)
for i in range(46):                                                                                               # keys
    f=240+i*.52;SF.add(bp(ns(.018),1500+1500*rng.random(),8000)*np.exp(-t_(.018)*300)*(.30+.25*rng.random()),f,1.,pan=rng.random()*.8-.4,wet=.03)
d=16/24;t=t_(d);SF.add(np.sin(2*np.pi*np.cumsum(2300-1500*t/d)/SR)*(.6+.4*np.sign(np.sin(2*np.pi*48*t)))*env(d,.01,.03)*.085,264,wet=.2);SF.add(bp(ns(d),2500,9000)*env(d,.02,.05)*.05,264)
for f,q in ((280,1250),(283,1870)): SF.add(np.sin(2*np.pi*q*t_(.10))*env(.10,.004,.05)*.17,f,wet=.12)
d=12/24;c=np.zeros((2,int(d*SR)))                                                                                   # applause
for i in range(560):
    a=int(rng.random()*(c.shape[1]-900));q=bp(ns(.012),700+900*rng.random(),5200)*np.exp(-t_(.012)*260);p=rng.random();c[0,a:a+len(q)]+=q*p;c[1,a:a+len(q)]+=q*(1-p)
t=t_(d);SF.add(c*(np.minimum(1,t/.18)*np.minimum(1,(d-t)/.02))*.17,288,wet=.25)
d=12/24;t=t_(d);SF.add((bp(ns(d),30,240)*2.4+bp(ns(d),300,1800)*.35)*env(d,.03,.10)*.34,300,wet=.1);SF.add(boom(1.,90,34,.6),300,.7)
d=5/24;t=t_(d);SF.add(bp(ns(d),260,3400)*np.sin(np.pi*t/d)**1.5*.62,320,pan=.3,wet=.15);SF.add(bp(np.sign(np.sin(2*np.pi*np.cumsum(420-190*t/d)/SR)),300,2600)*env(d,.01,.03)*.075,320,pan=.2,wet=.2)   # head turn
d=3/24;t=t_(d);SF.add(bp(ns(d),500,6000)*(t/d)**2*.55,325,pan=-.4);SF.add(clang(1.5,1.2,1.4,.5),328,1.1,wet=.5);SF.add(boom(1.4,130,30,.8),328,1.)
d=.42;t=t_(d);SF.add((np.sin(2*np.pi*np.cumsum(95+520*(1-np.exp(-t*13)))/SR)+.5*np.sign(np.sin(2*np.pi*60*t)))*np.exp(-t*4.5)*.20,332,pan=.15,wet=.3)   # eye on
SF.add(boom(1.1,85,30,.7),348,.8)
d=24/24;t=t_(d);SF.add((np.sin(2*np.pi*np.cumsum(55*2**(2.2*(t/d)**1.6))/SR)+.5*np.sin(2*np.pi*np.cumsum(82.5*2**(2.2*(t/d)**1.6))/SR))*(t/d)**1.5*.26,336);SF.add(bp(ns(d),400,8000)*(t/d)**3*.40,336)
SF.add(boom(1.3,70,26,.9),360,1.);SF.add(clang(1.2,1.5,.35,1.4),368,.9,wet=.2);SF.add(boom(1.2,150,40,.4),368,1.)
def fin(x,g=1.):
    x=x[:,:N].copy();e=376*FR;x[:,e:]=0;x[:,e-60:e]*=np.linspace(1,0,60);x[:,96*FR+int(.36*SR):96*FR+int(.36*SR)+1]*=1
    return x*g
D,S=fin(DR.out()),fin(SF.out())
D[:,96*FR:144*FR]*=np.exp(-np.arange(48*FR)/SR*60)                       # music really stops at 0:04:00
S[:,96*FR:104*FR]*=1
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from scipy.signal import resample_poly
def master(x,gain,ceil=.84):                                               # gain, then a look-ahead limiter: 4 ms ahead, soft release
    x=x*gain;n=int(.004*SR)
    env=np.abs(resample_poly(x,4,1,axis=1)).reshape(2,-1,4).max((0,2))      # peaks between samples count too
    g=np.minimum(1,ceil/np.maximum(maximum_filter1d(env,2*n+1),1e-9))
    r=np.exp(-1/(.055*SR));o=np.empty_like(g);c=1.
    for k,v in enumerate(g): c=v if v<c else v+(c-v)*r;o[k]=c
    o=np.minimum(uniform_filter1d(o,n),1.);y=x*o;return np.clip(y,-ceil,ceil)
def wr(n,x): wavfile.write(n,SR,(x.T*32767).astype(np.int16));print(n,'peak %.2f'%np.abs(x).max())
import sys
import os;os.makedirs('work/aud',exist_ok=True)
gm,gs,gd=(float(v) for v in sys.argv[1:4]) if len(sys.argv)>3 else (.695,.70,.74)
wr('work/aud/mix.wav',master(D*.80+S*.85,gm));wr('work/aud/sfx.wav',master(S*.85,gs));wr('work/aud/drums.wav',master(D*.80,gd))
