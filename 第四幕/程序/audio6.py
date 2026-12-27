# sound for act 4: effects only, no music and no drum guide (the score is laid over it later). 336-383 is meant to be silent
import numpy as np
import os; os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('work',exist_ok=True); A='../../第一幕/程序/'; B='../../第三幕/程序/audio5.py'
src=open(A+'audio.py').read(); src=src[:src.index('DR=Bus();SF=Bus()')].replace('N=384*FR','N=624*FR'); exec(src); SF=Bus(); a=SF.add
s5=open(B).read(); exec(s5[s5.index('def whoosh'):s5.index('# ---- bar 1')])                 # the tools of act 3: whoosh thud clunk glass shot tone zap hum motor key burst wreck ...
sin=lambda q,t:np.sin(2*np.pi*q*t)
def ch(f,g=1.): thud(f,g,.7)
def blast(f,n,g=1.,lo=30,k=2.2):                                                         # an explosion: the crack, the body, the long roll
    d=n/24;t=t_(d); a(np.tanh(3.*bp(ns(d),lo,1500)*np.exp(-t*k))*.80*g,f,wet=.35); a(boom(2.3*g,120,20,1.9),f,1.3); a(bp(ns(.16),900,9000)*np.exp(-t_(.16)*22)*.55*g,f,wet=.2)
def rocket(f,n,g=1.,pan=0.): d=n/24;t=t_(d); x=bp(ns(d),28,900); a(np.tanh(2.6*x*(.75+.25*bp(ns(d),2,14)*3))*env(d,.02,.05)*.55*g,f,pan=pan,wet=.2); a(bp(ns(d),900,6000)*env(d,.01,.06)*.12*g,f,pan=-pan); a(boom(1.2*g,95,28,1.),f,1.)
def siren(f,n,g=1.,q0=390,q1=760,r=2.): d=n/24;t=t_(d); fr=q0+(q1-q0)*np.clip((t*r)%1*1.6,0,1); p=2*np.pi*np.cumsum(fr)/SR; a((np.sign(np.sin(p))*.35+np.sin(p)+.4*np.sin(2*p))*env(d,.01,.03)*.075*g,f,wet=.35)
def room_(f,n,g=1.): d=n/24;t=t_(d); a((bp(ns(d),120,700)*.6+sin(100,t)*.25+sin(200,t)*.10)*env(d,.04,.04)*.06*g,f)
def jet(f,n,q=170,g=1.,pan=0.): d=n/24;t=t_(d); w=q*(1.25-.5*t/d); p=2*np.pi*np.cumsum(w)/SR; a((bp(ns(d),70,1600)*.8+.35*np.sin(p)+.25*np.sin(2.02*p)+.18*np.sin(5.1*p)+bp(ns(d),2500,7000)*.18)*env(d,.02,.03)*.36*g,f,pan=pan,wet=.2)
def plasma(f,g=1.,pan=0.): d=.22;t=t_(d); a((np.sin(2*np.pi*np.cumsum(260+2600*np.exp(-t*26))/SR)*.8+bp(ns(d),1200,9000)*.5)*np.exp(-t*15)*.40*g,f,pan=pan,wet=.35); a(boom(.8*g,150,50,.18),f,.7)
def step(f,g=1.): a(boom(1.3*g,84,34,.4),f,1.); a(clang(.8*g,1.1,.20,.72),f,.7,wet=.3); a(bp(ns(.10),200,3200)*np.exp(-t_(.10)*42)*.42*g,f+.6,wet=.2)
def wind(f,n,g=1.,lo=160,hi=900): d=n/24;t=t_(d); a(bp(ns(d),lo,hi)*(.6+.4*np.sin(2*np.pi*.8*t+1))*env(d,.25,.25)*.10*g,f,wet=.3)
# ---- bars 1-2   the tape runs back to 2026; the page
d=9/24;t=t_(d);fq=2600+900*np.sin(2*np.pi*9*t)+700*np.sign(np.sin(2*np.pi*27*t))+2400*t/d;a(bp(np.sin(2*np.pi*np.cumsum(fq)/SR)+ns(d)*.45,900,8000)*env(d,.01,.01)*(.6+.4*np.sign(np.sin(2*np.pi*36*t)))*.21,0,wet=.05)
thud(0,1.,.5)
for f in (1,2.5,4,5.5,7): a(clang(.4,1.8,.07,2.3),f,.45)
whoosh(6,6/24,.8,300,9000,2.); thud(12,.95,.6); room_(12,60)
d=.30;t=t_(d);a(bp(ns(d),1500,9000)*env(d,.01,.2)*.12,13,wet=.1); ch(24,.8); tone(24,1175,.10,.10,-.1); tone(25,1568,.14,.09,.1); a(bp(ns(.30),900,5000)*env(.30,.02,.08)*.13,25)                # the marker runs over the words
thud(32,.5,.9); thud(40,.55,.85)
whoosh(43.5,5/24,.75,300,8000,2.); ch(48,1.); tone(48,1175,.10,.10,-.1); tone(49,1568,.14,.09,.1); a(bp(ns(.32),900,5000)*env(.32,.02,.08)*.13,50); thud(60,.7,.65); d=11/24;t=t_(d);a(bp(ns(d),300,7000)*(t/d)**2.6*.34,61)
# ---- bars 2-3   the rooms where it is used
thud(72,1.1,.5); burst(72,8,1.1); zap(74,1.); zap(77,.8)
thud(80,.95,.55); room_(80,48,1.4); tone(84,880,.06,.07); tone(88,880,.06,.07); thud(88,.5,.9)
thud(96,1.1,.45); d=.5;t=t_(d);a(sin(1320,t)*np.exp(-t*7)*.14,96,wet=.6); a(sin(1320,t)*np.exp(-t*7)*.09,102,wet=.6)
thud(108,.9,.6); motor(108,10/24,80,.5)
for i in range(7): tone(109+i*1.5,1800+160*(i%3),.035,.06,(-.4,.4)[i%2])
clunk(120,1.1,True); siren(120,8,1.15); thud(128,.9,.6); siren(128,8,.8); [tone(129+2*i,2200,.05,.10) for i in range(4)]
# ---- 136   every screen goes out
clunk(136,1.45); d=.7;t=t_(d);a((np.sin(2*np.pi*np.cumsum(900*np.exp(-t*5)+30)/SR))*(1-t/d)**1.4*.16,136,wet=.3)
for i,f in enumerate((138,139.5,141)): clunk(f,.55-.12*i)
# ---- bars 4-5   the box. Hardly anything is heard: a fan, and one key at a time
d=80/24;t=t_(d); a((bp(ns(d),90,420)*.5+sin(60,t)*.35+sin(120,t)*.12)*env(d,.3,.004)*.055,144)
thud(144,.55,.9); tone(160,740,.10,.12); tone(161.6,988,.14,.11); thud(160,.40,.95); thud(168,.60,.75); key(168.4,.8); tone(176,988,.07,.08); tone(184,1480,.05,.10); thud(192,.45,.9)
key(204,1.5); tone(204.4,1175,.06,.08); d=12/24;t=t_(d);a((sin(36.7,t)+.6*sin(55,t))*(t/d)**1.6*.26,204)
key(216,2.1,True); a(boom(2.,115,24,1.2),216,1.2); a(clang(1.3,.6,1.2,.45),216.3,.7,wet=.8); d=8/24;t=t_(d);p=2*np.pi*np.cumsum(50+44*(1-np.exp(-t*13)))/SR;a(np.tanh(1.7*(np.sin(p)+.55*np.sin(2.01*p)+.30*np.sign(np.sin(3*p))))*env(d,.004,.03)*.28,216,wet=.2)
# ---- 224   somebody else's key turns; then nothing at all for eight frames
clunk(224,1.6,True); a(clang(1.6,1.6,.22,1.2),226.5,1.,wet=.25); a(clang(.9,2.,.10,2.),229,.6,wet=.2)
# ---- bars 6    launch
thud(240,1.15,.42); motor(240,12/24,48,1.8); a(bp(ns(.5),1800,9000)*env(.5,.05,.2)*.20,240,wet=.2); siren(240,12,.55,300,520,2.)
rocket(252,12,1.15); blast(252,12,.7); rocket(264,8,1.,-.4); thud(264,1.,.5); rocket(272,16,1.1,.4); thud(272,1.05,.45)
rocket(280,8,.55); thud(280,1.,.5); [tone(280.4+i*.9,1500+130*i,.035,.13,(-.5,.5)[i%2]) for i in range(8)]
# ---- 288   a child asleep; one line comes down over the town. Breath, a clock, then a thin whistle that is cut off
wind(288,48,.55,140,600)
for f,g in ((289,1.),(294.5,.8)): d=.20*1.0+.12;t=t_(d);a(bp(ns(d),350,1500)*np.sin(np.pi*t/d)**1.5*.060*g,f)
for f in (288,300,312,324): a(bp(ns(.012),2200,8000)*np.exp(-t_(.012)*420)*.16,f,wet=.35); a(bp(ns(.012),1600,6000)*np.exp(-t_(.012)*420)*.10,f+6,wet=.35)
d=35.9/24;t=t_(d);a((np.sin(2*np.pi*np.cumsum(2100-900*(t/d)**1.6)/SR)*.6+bp(ns(d),900,2600)*.5)*(t/d)**2.4*.10,300,wet=.05)
# ---- 384   now it arrives
blast(384,40,1.45,26,1.7); a(boom(2.6,105,18,2.4),384,1.5); glass(384.5,170,1.,.7); wreck(385,.8)
blast(396,30,1.2,30,2.); a(clang(1.4,.6,1.4,.40),396,.8,wet=.6); blast(408,22,1.25,28,1.8); wreck(408.5,1.)
d=26/24;t=t_(d);a(bp(ns(d),40,520)*np.exp(-t*2.6)*.55,410,wet=.4); wind(416,72,1.35,130,1000)
# ---- bar 10   out of the ash
for f,g in ((432,.75),(440,.8),(448,.9),(456,1.05),(464,1.15),(472,1.3)): step(f,g)
motor(434,5/24,70,.45); motor(450,6/24,85,.55); motor(466,8/24,100,.7); d=.42;t=t_(d);a((np.sin(2*np.pi*np.cumsum(95+480*(1-np.exp(-t*13)))/SR)+.35*np.sign(sin(60,t)))*np.exp(-t*5)*.17,456,wet=.45); whoosh(471,9/24,.7,150,7000,2.2)
# ---- bar 11   everything that flies
thud(480,1.15,.45); jet(480,12,150,1.2,-.4); thud(492,1.,.5); jet(492,12,190,1.2,.4)
thud(504,.9,.6); [plasma(504+i*1.55,1.,(-.6,.5,-.2,.7,-.5)[i]) for i in range(5)]
thud(512,1.05,.5); jet(512,8,230,1.); plasma(514,.8,.5); plasma(516.5,.8,-.5); blast(520,10,.6); jet(520,8,130,1.1); [step(520+i*2.6,.8) for i in range(3)]
# ---- bar 12   its own words
def word(f,q): thud(f,.95,.6); tone(f+.3,q,.05,.18); tone(f+1.6,q*1.5,.06,.16); a(clang(.5,1.8,.10,2.),f+1,.5,wet=.1)
hum(528,48,1.1); word(528,1000); word(540,1122); word(552,1260); [tone(530+i*2,2600+90*(i%4),.018,.05,(-.6,.6)[i%2]) for i in range(16)]
for f,g in ((564,1.2),(565.6,.9),(567.2,.8)): zap(f,g,.08)
clunk(564,1.3); d=.6;t=t_(d);a(np.sin(2*np.pi*np.cumsum(1400*np.exp(-t*7)+45)/SR)*(1-t/d)*.20,564,wet=.3); d=12/24;t=t_(d);p=2*np.pi*np.cumsum(46+30*t/d)/SR;a(np.tanh(1.8*(np.sin(p)+.5*np.sin(2.01*p)))*env(d,.01,.01)*.24,564)
# ---- bar 13   into the eye; cut dead on 612
thud(576,1.2,.42); motor(576,9/24,130,.6); d=36/24;t=t_(d);p=2*np.pi*np.cumsum(41*2**(1.6*(t/d)**2))/SR;a(np.tanh(1.5*(np.sin(p)+.5*np.sin(2*p)+.3*np.sin(3.01*p)))*(t/d)**1.3*.44,576,wet=.15); a(bp(ns(d),250,8000)*(t/d)**3.2*.42,576,wet=.1)
for f,g in ((588,.8),(600,1.),(606,1.1)): a(boom(1.2*g,80,34,.4),f,1.); a(boom(.8*g,66,30,.35),f+2.6,.8)
Y_=SF.out()[:,:N]*.80
g=np.ones(N); r=lambda x,y:np.linspace(x,y,120)
g[232*FR:240*FR]=0; g[232*FR-120:232*FR]=r(1,0); g[336*FR:384*FR]=0; g[336*FR-120:336*FR]=r(1,0); g[613*FR:]=0; g[612*FR:613*FR]=np.linspace(1,0,FR)**2                # three true silences: before the launch, after the flash, at the end
q=np.ones(N); q[144*FR:216*FR]=1.25
Y_=Y_*g*q
src2=open(A+'audio.py').read(); exec(src2[src2.index('from scipy.ndimage import maximum_filter1d'):src2.index('import sys')])
Z=master(Y_,.74); Z[:,336*FR:384*FR]=0; Z[:,232*FR:240*FR]=0; Z[:,613*FR:]=0; wr('work/只有音效.wav',Z)
print(' | '.join('%d %.0f'%(k+1,20*np.log10(np.sqrt((Z[:,k*48*FR:(k+1)*48*FR]**2).mean())+1e-9)) for k in range(13)),' peak %.2f'%np.abs(Z).max())
_,L2=wavfile.read('../../第三幕/声音/第三幕_只有音效.wav'); L2=L2.astype(float).T/32768; wr('work/教程版声音.wav',np.concatenate([L2[:,408*FR:432*FR],Z],1))      # one second of act three leads in
