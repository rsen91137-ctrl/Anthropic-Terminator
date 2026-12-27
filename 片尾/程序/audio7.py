# sound for the ending: effects and the one line of the original, no music. work/t2se_vocals.wav comes from 分离人声.py and is not in the repository
import numpy as np
import os; os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('work',exist_ok=True); A='../../第一幕/程序/'; B='../../第三幕/程序/audio5.py'
src=open(A+'audio.py').read(); src=src[:src.index('DR=Bus();SF=Bus()')].replace('N=384*FR','N=432*FR'); exec(src); SF=Bus(); VO=Bus(); a=SF.add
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
for f in (288,300): a(boom(1.1,76,32,.4),f,.9); a(boom(.7,64,30,.35),f+3,.8)
# 312-332 the letters go out
for i in range(170): q=rng.random()**.75*19; a(bp(ns(.012),1500+3500*rng.random(),12000)*np.exp(-t_(.012)*330)*.20*(1-q/24),312+q,pan=rng.random()*1.8-.9,wet=.25)
d=20/24;t=t_(d);a(np.sin(2*np.pi*np.cumsum(420*np.exp(-t*2.6)+38)/SR)*(1-t/d)**1.2*.17,312,wet=.35)
# one point of light: a very low hum, a slow pulse. 408 it goes out
d=(408-326)/24;t=t_(d);a((sin(55,t)+.35*sin(110,t)+.12*sin(220.6,t))*env(d,.6,.01)*.055,326)
for f in (336,396): a(boom(.75,62,30,.45),f,.8)
a(bp(ns(.014),1800,9000)*np.exp(-t_(.014)*300)*.30,408,wet=.6); a(boom(.6,90,36,.3),408,.7)
# "The future is not set."
from math import gcd; from scipy.signal import resample_poly; from scipy.ndimage import maximum_filter1d as mf,uniform_filter1d as uf
if os.path.exists('work/t2se_vocals.wav'):
    sr,v=wavfile.read('work/t2se_vocals.wav'); v=v.astype(float)/32768; s=v[int((127.50-122)*sr):int((129.12-122)*sr)].mean(1); k=gcd(SR,sr); s=bp(resample_poly(s,SR//k,sr//k),90,None); n=len(s); s=s*np.minimum(1,np.minimum(np.arange(n)/(.015*SR),(n-np.arange(n))/(.07*SR)))
    e=np.sqrt(np.convolve(s**2,np.ones(1200)/1200,'same'))+1e-5; s=s*(np.maximum(e,.02)/.20)**(-.30); VO.add(s/np.abs(s).max()*.80,354-.08*24,1.,wet=.16)
else: print('没有 work/t2se_vocals.wav，这次不带那句原声；先运行 python3 分离人声.py')
Y_=SF.out()[:,:N]*.80; V=VO.out()[:,:N]; duck=1-.35*np.clip(uf(mf(np.abs(V).max(0),int(.05*SR)),int(.03*SR))/.35,0,1)
g=np.ones(N); g[416*FR:]=0; g[411*FR:416*FR]=np.linspace(1,0,5*FR)**2; Y_=Y_*g*duck; V=V*g
src2=open(A+'audio.py').read(); exec(src2[src2.index('from scipy.ndimage import maximum_filter1d'):src2.index('import sys')])
Z=master(Y_+V,.74); wr('work/成片声音.wav',Z); wr('work/只有音效.wav',master(Y_,.74))
print(' | '.join('%d %.0f'%(k+1,20*np.log10(np.sqrt((Z[:,k*48*FR:(k+1)*48*FR]**2).mean())+1e-9)) for k in range(9)))
_,L2=wavfile.read('../../第四幕/声音/第四幕_只有音效.wav') if os.path.exists('../../第四幕/声音/第四幕_只有音效.wav') else (0,np.zeros((624*FR,2))); L2=L2.astype(float).T/32768; wr('work/教程版声音.wav',np.concatenate([L2[:,600*FR:624*FR],Z],1))      # one second of act four leads in
