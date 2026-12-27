#!/usr/bin/env python3
"""Mix acts 1-3: the music leads, the effects sit under it, the voices from the film stay clear.
usage: python3 混音.py 配乐_前三幕.wav [voice.wav] [out.wav]      voice.wav = the original voices of act 3 (18 s); they are not in this repository
The three effect tracks come from ../第*幕/声音/. Writes 48 kHz 24 bit, about -14 LUFS, true peak below -1 dB. Needs numpy, scipy, ffmpeg."""
import sys,os,re,subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfiltfilt
HERE=os.path.dirname(os.path.abspath(__file__));SR=48000;FR=SR//24;N=1248*FR
FX=[('第一幕/声音/第一幕_只有音效.wav',0,384),('第二幕/声音/第二幕_只有音效.wav',384,432),('第三幕/声音/第三幕_只有音效.wav',816,432)]
# effects against the music, in dB, from this frame on (ramps of two frames)
RIDE=[(0,-7),(96,-4.5),(121,-6),(144,-7),(670,-4),(700,-7),(934,-5),(966,-7),(1088,-2.5),(1152,-7),(1172,-6.5)]
VOICE=2.5                                                                  # dB
YIELD=[(1151.5,1162,-10.)]                                                  # 0:48:00 "stop": music and effects give way between 350 and 4500 Hz
def rd(p):
    sr,x=wavfile.read(p);assert sr==SR,p;x=x.astype(np.float64)/({np.dtype('int16'):2**15,np.dtype('int32'):2**31}.get(x.dtype,1));return x.T
curve=lambda pts:np.interp(np.arange(N)/FR,*zip(*[q for i,(f,d) in enumerate(pts) for q in ([(f,d)] if i==0 else [(f-1,pts[i-1][1]),(f+1,d)])]))
def main(music,voice=None,out='前三幕_混音.wav'):
    M=rd(music)[:,:N];S=np.zeros((2,N));V=np.zeros((2,N))
    for p,a,n in FX: x=rd(os.path.join(HERE,'..',p))[:,:n*FR];S[:,a*FR:a*FR+x.shape[1]]+=x
    if voice and voice!='-': x=rd(voice)[:,:432*FR];V[:,816*FR:816*FR+x.shape[1]]=x*10**(VOICE/20)
    S=sosfiltfilt(butter(2,38,'high',fs=SR,output='sos'),S,axis=1)*10**(curve(RIDE)/20);B=M+S
    for a,b,d in YIELD:
        w=np.interp(np.arange(N)/FR,[a-1,a,b,b+5],[0,1,1,0]);i,j=int((a-24)*FR),int((b+30)*FR);mid=sosfiltfilt(butter(2,[350,4500],'band',fs=SR,output='sos'),B[:,i:j],axis=1);B[:,i:j]-=mid*w[i:j]*(1-10**(d/20))
    X=B+V;T=out+'.f32';lufs=lambda x:float(re.findall(r'I:\s*(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-hide_banner','-nostats','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','ebur128','-f','null','-'],input=x.T.astype(np.float32).tobytes(),capture_output=True).stderr.decode())[-1])
    g=1.
    for _ in range(3): g*=10**((-14-lufs(np.clip(X*g,-1.6,1.6)))/20)
    r=subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','aresample=192000:resampler=soxr,alimiter=limit=0.84:attack=3:release=70:level=disabled:latency=1,aresample=48000:resampler=soxr','-c:a','pcm_s24le',out],input=(X*g).T.astype(np.float32).tobytes(),capture_output=True);assert not r.returncode,r.stderr.decode()
    e=lambda z:(z**2).sum();print('gain %.2f  energy: music %.0f%%  effects %.0f%%  voice %.0f%%'%(g,*(100*e(z)/(e(M)+e(S)+e(V)) for z in (M,S,V))));return M*g,S*g,V*g
if __name__=='__main__': main(*sys.argv[1:])
