#!/usr/bin/env python3
"""Lay the Terminator 2 Main Title under acts 1-3 (0:00:00-0:52:00) in whole bars. The music itself is not in this repository.
usage: python3 铺配乐.py music.wav START        START = second at which the first bar of the melody begins in that file
writes 配乐_前三幕.wav next to where it is run (48 kHz, float). Needs numpy, scipy, ffmpeg."""
import sys,subprocess,numpy as np
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
SR=48000;FR=SR//24;BAR=48*FR;SPEED=1.05625;T0=2.1125                      # one bar of the recording lasts 2.1125 s; 5.625 % faster makes it exactly 2 s (48 frames), pitch goes up with it
# bar on the timeline <- bar of the music, counted from the first bar of the melody (0); negative = intro before it
PLAN=[-3,-2,-1,0,1,2,3,4,   5,6,7,0,1,2,4,5,6,   7,-2,-1,0,1,2,None,4,5]
STOPS=[(376,384),(664,672),(808,816),(1240,1248)]                          # frames of complete silence
BREAK=(1088,1100)                                                          # 0:45:08 the breaker is pulled: the music runs down like a tape
MUFFLE=(672,720)                                                           # 0:28:00-0:30:00 behind the closed door
def load(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar','44100','-f','f32le','-'],capture_output=True).stdout
    r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(round(44100*SPEED)),'-ac','2','-i','-','-af',f'aresample={SR}:resampler=soxr:precision=28','-f','f32le','-'],input=r,capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).T.astype(np.float64)
def filt(x,f,kind,o=4): return sosfiltfilt(butter(o,f,kind,fs=SR,output='sos'),x,axis=1)
def lay(src,start):
    n=len(PLAN)*BAR;pad=SR;out=np.zeros((2,n+2*pad));p0=(start/SPEED)*SR;pre=int(.006*SR);xf=int(.012*SR)
    i=0
    while i<len(PLAN):                                                     # runs of consecutive bars are copied in one piece; only the joins are faded
        if PLAN[i] is None: i+=1;continue
        j=i
        while j+1<len(PLAN) and PLAN[j+1]==PLAN[j]+1: j+=1
        a=int(round(p0+PLAN[i]*BAR))-pre;L=(j+1-i)*BAR+pre+xf;s=np.zeros((2,L));u,v=max(0,a),min(src.shape[1],a+L);s[:,u-a:v-a]=src[:,u:v]
        s[:,:pre]*=np.sin(np.linspace(0,np.pi/2,pre))**2;s[:,-xf:]*=np.cos(np.linspace(0,np.pi/2,xf))**2;o=pad+i*BAR-pre;out[:,o:o+L]+=s;i=j+1
    return out[:,pad:pad+n]
def hits(m):                                                               # 0:04:00-0:05:00, black: the low end drops out, two extra metal hits from the same bar complete a pulse of six
    a=96*FR;b=121*FR-int(.030*SR);seg=m[:,a-SR//4:b+SR//4].copy();hp=filt(seg,230,'high')*.80;w=np.ones(seg.shape[1]);r=int(.02*SR);k=SR//4
    env=np.zeros(seg.shape[1]);env[k:-k]=1;env[k-r:k]=np.linspace(0,1,r);env[-k:-k+r]=np.linspace(1,0,r);m[:,a-SR//4:b+SR//4]=seg*(1-env)+hp*env
    h0=int(round(121.0*FR));c=filt(m[:,h0-int(.010*SR):h0+int(.30*SR)],500,'high',2);c*=np.exp(-np.arange(c.shape[1])/SR*7);c[:,:200]*=np.linspace(0,1,200)
    for f,g in ((106.0,.62),(113.6,.78)): o=int(f*FR)-int(.010*SR);m[:,o:o+c.shape[1]]+=c*g
    return m
def tape(m,a,b):                                                           # speed falls to zero between two frames, top end closes with it
    s,e=a*FR,b*FR;n=e-s;t=np.arange(n)/n;pos=s+np.cumsum((1-t)**1.35);k=np.arange(m.shape[1]);r=np.stack([np.interp(pos,k,c) for c in m]);lo=filt(np.pad(r,((0,0),(SR//10,SR//10)),mode='edge'),900,'low')[:,SR//10:-(SR//10)]
    m[:,s:e]=(r*(1-t)+lo*t)*(1-t**6);m[:,e:]=m[:,e:];return m
def tails(m,cuts):                                                         # each full stop keeps a very short, quiet room tail, otherwise it sounds like a fault
    rng=np.random.default_rng(3);L=int(.42*SR);ir=rng.standard_normal((2,L))*np.exp(-np.arange(L)/SR*13);ir=np.stack([sosfilt(butter(2,[180,5000],'band',fs=SR,output='sos'),c) for c in ir]);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
    for a in cuts:
        s=a*FR;q=m[:,s-int(.18*SR):s].copy();q[:,:400]*=np.linspace(0,1,400);w=np.stack([fftconvolve(q[c],ir[c]) for c in (0,1)])[:,q.shape[1]:];w=w[:,:8*FR];w=w*np.linspace(1,0,w.shape[1])**1.5;m[:,s-240:s]*=np.linspace(1,0,240);m[:,s:s+w.shape[1]]+=w*.16
    return m
def ring(m,f):                                                             # 0:36:00 is the only join the piece does not have itself: the last note of the phrase rings on over it
    rng=np.random.default_rng(5);L=int(2.2*SR);t=np.arange(L)/SR;ir=np.stack([sosfilt(butter(2,[220,3800],'band',fs=SR,output='sos'),rng.standard_normal(L)*np.exp(-t*3.4)*np.minimum(1,t/.012)) for _ in (0,1)]);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
    e=f*FR;q=filt(m[:,e-int(.55*SR):e],180,'high',2);n=q.shape[1];q*=np.linspace(0,1,n)**.7;w=np.stack([fftconvolve(q[c],ir[c]) for c in (0,1)])[:,n:];lv=np.sqrt((m[:,e-n:e]**2).mean())/np.sqrt((w[:,:int(.2*SR)]**2).mean());m[:,e:e+w.shape[1]]+=w*lv*.50;return m
def build(path,start):
    m=lay(load(path),start);m=ring(m,864);m=hits(m)
    a,b=(k*FR for k in MUFFLE);q=m[:,a-SR//2:b+SR//2];lo=filt(q,400,'low')*1.35;k=144;w=np.zeros(q.shape[1]);w[SR//2:-SR//2]=1;w[SR//2:SR//2+k]=np.linspace(0,1,k);w[-SR//2-k:-SR//2]=np.linspace(1,0,k);q[:,SR//2:SR//2+k]*=0;m[:,a-SR//2:b+SR//2]=q*(1-w)+lo*w          # opens on the exact frame the lock turns
    for s,e in STOPS: m[:,s*FR:e*FR]=0
    m=tape(m,*BREAK);m[:,BREAK[1]*FR:1152*FR]=0
    return tails(m,[s for s,_ in STOPS])
if __name__=='__main__':
    from scipy.io import wavfile
    m=build(sys.argv[1],float(sys.argv[2]));wavfile.write('配乐_前三幕.wav',SR,m.T.astype(np.float32));print('%.3f s, peak %.2f'%(m.shape[1]/SR,np.abs(m).max()))
