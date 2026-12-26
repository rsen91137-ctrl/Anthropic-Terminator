import sys,subprocess,numpy as np
from scipy.io import wavfile
f=sys.argv[1] if len(sys.argv)>1 else 'work/第一幕_成片.mp4'
raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-vf','crop=1920:802:0:139,scale=240:100','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
v=np.frombuffer(raw,np.uint8).reshape(-1,100,240,3).astype(np.float32)/255; print('frames',len(v))
lin=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4); L=lin@np.array([.2126,.7152,.0722],np.float32)
h=np.stack([np.histogramdd(x.reshape(-1,3),bins=(6,6,6),range=[(0,1)]*3)[0].ravel()/24000 for x in v]); d=np.abs(np.diff(h,axis=0)).sum(1); g=np.abs(np.diff(v,axis=0)).mean((1,2,3))
want=[24,48,72,80,88,96,144,184,192,216,224,232,240,288,300,312,320,336,360,376]
print('cuts: planned -> strongest change within 3 frames'); print([(w,int(w-3+np.argmax(g[w-4:w+3]))) for w in want])
# flashes: opposing changes of >=10% relative luminance (darker state <0.8) over >=25% of the picture, any 24-frame window
ch=np.zeros(len(L)); 
for i in range(1,len(L)):
    df=L[i]-L[i-1]; dk=np.minimum(L[i],L[i-1])<.8; ch[i]=1 if ((df>.10)&dk).mean()>.25 else -1 if ((df<-.10)&dk).mean()>.25 else 0
worst=0
for a in range(len(L)-24):
    s=[x for x in ch[a:a+24] if x]; n=sum(1 for p,q in zip(s,s[1:]) if p!=q); worst=max(worst,(n+1)//2)
print('worst flashes per second',worst,[(i,int(c)) for i,c in enumerate(ch) if c])
red=((v[...,0]-v[...,1]-v[...,2])*320>20)&(v[...,0]/np.maximum(v.sum(3),1e-3)>=.8); r=red.mean((1,2)); rc=[(i,round(float(r[i]-r[i-1]),2)) for i in range(1,len(r)) if abs(r[i]-r[i-1])>.25]; print('saturated red area jumps',rc)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-vn','-ac','1','-ar','48000','work/dec.wav']); sr,a=wavfile.read('work/dec.wav'); a=a/32768; _,m=wavfile.read('work/aud/mix.wav'); m=m.mean(1)/32768
n=16*48000; from scipy.signal import correlate; c=correlate(a[:n],m[:n],'full',method='fft'); print('audio offset ms',(np.argmax(c)-n+1)/48,' silent 15.70-16.0:',np.abs(a[int(15.70*sr):16*sr]).max().round(4),' length s',len(a)/sr)
one=[(i,round(float(np.abs(v[i]-v[i-1]).mean()),3),round(float(np.abs(v[i+1]-v[i-1]).mean()),3)) for i in range(1,len(v)-1) if min(np.abs(v[i]-v[i-1]).mean(),np.abs(v[i]-v[i+1]).mean())>.035 and np.abs(v[i+1]-v[i-1]).mean()<.6*min(np.abs(v[i]-v[i-1]).mean(),np.abs(v[i]-v[i+1]).mean())]
print('single-frame glitches',one)
