# sound for the ending: effects, one line of the original and two lines read by a computer voice, no music.
# work/t2se_vocals.wav comes from 分离人声.py and is not in the repository; work/v_will.wav and work/v_think.wav come from 念白.py
import numpy as np
import os; os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('work',exist_ok=True); A='../../第一幕/程序/'; B='../../第三幕/程序/audio5.py'
src=open(A+'audio.py').read(); src=src[:src.index('DR=Bus();SF=Bus()')].replace('N=384*FR','N=456*FR'); exec(src); SF=Bus(); VO=Bus(); a=SF.add
s5=open(B).read(); exec(s5[s5.index('def whoosh'):s5.index('# ---- bar 1')])
sin=lambda q,t:np.sin(2*np.pi*q*t)
# 0-35 everything runs backwards: every piece ends in the crack it began with
d=35/24;t=t_(d);fq=1900+800*np.sin(2*np.pi*5.3*t)+520*np.sign(np.sin(2*np.pi*19*t))+1500*t/d;a(bp(np.sin(2*np.pi*np.cumsum(fq)/SR)+ns(d)*.4,900,7600)*env(d,.02,.01)*(.65+.35*np.sign(np.sin(2*np.pi*31*t)))*.15,0,wet=.05)
for f0,n in ((0,10),(10,5),(15,8),(23,8),(31,5)): d=n/24;t=t_(d);a(np.tanh(2.4*bp(ns(d),40,2600))*(t/d)**2.8*.62,f0,wet=.12); a(clang(.8,1.4,.16,1.5),f0+n-.2,.6,wet=.1)
thud(36,1.25,.42); d=.6;t=t_(d); a((sin(55,t)+.4*sin(110.6,t))*np.exp(-t*5)*.22,36,wet=.4)
# seven facts, one every half bar; each is thrown at the camera, typed out, and marked
for i,f in enumerate((48,72,96,120,144,168,192)):
    g=.80+.07*i; whoosh(f-4,5/24,.62,300,8000,2.2,(-.4,.4)[i%2]); thud(f,g,.62-.03*i); a(boom(1.1*g,130,34,.7),f,.9); a(bp(ns(.05),1500,11000)*np.exp(-t_(.05)*60)*.30,f)
    for k in range(5): key(f+.6+k*.75,.60+.2*rng.random())
    tone(f+5,1000*2**(i*2/12),.06,.11,-.1); tone(f+6.2,1500*2**(i*2/12),.07,.10,.1)
d=168/24;t=t_(d);a((sin(36.7,t)+.6*sin(55,t)+.3*sin(73.6,t))*(.15+.85*(t/d)**1.5)*env(d,.1,.02)*.20,48)
# 216-262 the camera flies back
d=46/24;t=t_(d);a(bp(ns(d),120,6500)*np.sin(np.pi*(t/d)**.8)**1.4*.50,216,wet=.25); p=2*np.pi*np.cumsum(170*2**(-2.0*t/d))/SR; a(np.tanh(1.6*(np.sin(p)+.5*np.sin(2.01*p)))*np.sin(np.pi*(t/d)**.7)*.26,216,wet=.2)
for i in range(60): f=217+44*(i/60)**.9; tone(f,1200+1900*rng.random(),.018,.05,rng.random()*1.6-.8)
# 264 the eyes
a(boom(2.2,110,22,1.8),264,1.35); a(clang(1.5,.6,2.2,.42),264,.9,wet=.9); d=46/24;t=t_(d);p=2*np.pi*np.cumsum(46+36*(1-np.exp(-t*13)))/SR;a(np.tanh(1.7*(np.sin(p)+.55*np.sin(2.01*p)+.30*np.sign(np.sin(3*p))))*np.exp(-t*.9)*env(d,.004,.3)*.24,264,wet=.2)
for f,g in ((264,1.2),(265.6,.9),(267.2,.8)): zap(f,g,.08)
# 300-336 the skull comes apart: sand that rises, turns round and slams into the first name
for i in range(520): q=36*rng.random()**.8; a(bp(ns(.010),1700+4200*rng.random(),13000)*np.exp(-t_(.010)*380)*(.05+.17*(q/36)**1.5),300+q*.985,pan=rng.random()*1.8-.9,wet=.2)
d=36/24;t=t_(d);a(bp(ns(d),260,5200)*(t/d)**2.6*env(d,.05,.012)*.55,300,wet=.2); p=2*np.pi*np.cumsum(48+150*(t/d)**3)/SR; a(np.sin(p)*(t/d)**2*env(d,.05,.012)*.22,300)
a(boom(1.8,120,26,1.1),336,1.2); thud(336,1.25,.5); a(clang(1.0,.9,1.2,.6),336,.55,wet=.6)
# 352-371 single letters flip too early: a small electric tick for every one
for f,n in ((352,1),(355,2),(358,1),(360,2),(362,1),(364,3),(366,2),(367,1),(368,3),(370,3),(371,3)): zap(f,.30+.10*n,.035); tone(f,1700+260*((f*7)%5),.022,.07,((f*3)%7)/4-.75)
# 372-383 every place spins, then nothing for two frames
for k in range(22): f=372+k*.44; tone(f,900+90*k+500*rng.random(),.014,.085,rng.random()*1.4-.7); a(bp(ns(.006),2500,12000)*np.exp(-t_(.006)*500)*.25,f,pan=rng.random()-.5)
d=9.6/24;t=t_(d);a(bp(ns(d),500,8000)*(t/d)**2*env(d,.01,.004)*.42,372,wet=.05)
# 384 the second name
a(boom(2.4,112,20,1.9),384,1.4); thud(384,1.4,.55); a(clang(1.6,.5,2.4,.36),384,.95,wet=.9); d=26/24;t=t_(d);p=2*np.pi*np.cumsum(41+30*(1-np.exp(-t*12)))/SR;a(np.tanh(1.8*(np.sin(p)+.55*np.sin(2.01*p)+.30*np.sign(np.sin(3*p))))*np.exp(-t*1.3)*env(d,.004,.25)*.26,384,wet=.2)
for f in (391,397,401): zap(f,.8,.06)
for j in range(6): a(bp(ns(.014),1500,9000)*np.exp(-t_(.014)*300)*.24,403+j*.9,pan=-.6+.2*j,wet=.4)
# one point of light: a very low hum. 444 it goes out
d=(444-406)/24;t=t_(d);a((sin(55,t)+.35*sin(110,t)+.12*sin(220.6,t))*env(d,.5,.01)*.055,406)
a(bp(ns(.014),1800,9000)*np.exp(-t_(.014)*300)*.30,444,wet=.5); a(boom(.45,90,36,.25),444,.6)
# "The future is not set." - the original, over the skull
from math import gcd; from scipy.signal import resample_poly; from scipy.ndimage import maximum_filter1d as mf,uniform_filter1d as uf
def level(s,q=.30): e=np.sqrt(np.convolve(s**2,np.ones(1200)/1200,'same'))+1e-5; s=s*(np.maximum(e,.02)/.20)**(-q); return s/np.abs(s).max()
def ends(s,u=.012,v=.04): n=len(s); return s*np.minimum(1,np.minimum(np.arange(n)/(u*SR),(n-np.arange(n))/(v*SR)))
if os.path.exists('work/t2se_vocals.wav'):
    sr,v=wavfile.read('work/t2se_vocals.wav'); v=v.astype(float)/32768; s=v[int((127.50-122)*sr):int((129.12-122)*sr)].mean(1); k=gcd(SR,sr); s=level(ends(bp(resample_poly(s,SR//k,sr//k),90,None),.015,.07)); VO.add(s*.80,276-.08*24,1.,wet=.16)
else: print('没有 work/t2se_vocals.wav，这次不带那句原声；先运行 python3 分离人声.py')
# "But will Anthropic / become the next / Skynet?" and "Worth thinking about." - a machine reads them
def machine(s):                                                              # small speaker, a metal tube, a trace of a ring modulator
    s=bp(s,85,7800); t=np.arange(len(s))/SR; o=np.tanh(1.7*s)/1.2+.20*s*np.sin(2*np.pi*61*t)
    for ms,g in ((3.1,.34),(6.7,-.20),(11.3,.13)): k=int(ms*SR/1000); o[k:]+=g*s[:-k]
    return o
if os.path.exists('work/v_will.wav'):
    def cut(p,a_,b_): sr,v=wavfile.read(p); v=v.astype(float)/32768; return resample_poly(v[int(a_*sr):int(b_*sr)],SR,sr)
    for p,a_,b_,f in (('work/v_will.wav',.26,1.26,329.2),('work/v_will.wav',1.26,2.07,357),('work/v_will.wav',2.07,3.05,383.2),('work/v_think.wav',.22,1.62,411)): VO.add(level(ends(machine(cut(p,a_,b_))),.25)*(.86 if f<400 else .74),f,1.,wet=.20)
else: print('没有 work/v_will.wav，这次没有机器念白；先运行 python3 念白.py')
Y_=SF.out()[:,:N]*.80; V=VO.out()[:,:N]; duck=1-.35*np.clip(uf(mf(np.abs(V).max(0),int(.05*SR)),int(.03*SR))/.35,0,1)
g=np.ones(N); g[452*FR:]=0; g[447*FR:452*FR]=np.linspace(1,0,5*FR)**2; Y_=Y_*g*duck; V=V*g
src2=open(A+'audio.py').read(); exec(src2[src2.index('from scipy.ndimage import maximum_filter1d'):src2.index('import sys')])
Z=master(Y_+V,.74); wr('work/成片声音.wav',Z); wr('work/只有音效.wav',master(Y_,.74))
print(' | '.join('%d %.0f'%(k+1,20*np.log10(np.sqrt((Z[:,k*48*FR:(k+1)*48*FR]**2).mean())+1e-9)) for k in range(9)))
q=np.sqrt(np.array([(V[:,k*FR:(k+1)*FR]**2).mean() for k in range(456)])); np.save('work/env.npy',np.clip(q/np.percentile(q[q>.01],90),0,1.15))   # the picture follows the loudness of the voice
_,L2=wavfile.read('../../第四幕/声音/第四幕_只有音效.wav') if os.path.exists('../../第四幕/声音/第四幕_只有音效.wav') else (0,np.zeros((624*FR,2))); L2=L2.astype(float).T/32768; wr('work/教程版声音.wav',np.concatenate([L2[:,600*FR:624*FR],Z],1))      # one second of act four leads in
