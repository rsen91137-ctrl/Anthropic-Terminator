# photosensitivity check on the finished frames: how much of the picture flips between light and dark, and how often within any one second
import cv2,numpy as np,sys
D=sys.argv[1]; s0=int(sys.argv[2]); n=int(sys.argv[3]); from concurrent.futures import ThreadPoolExecutor as T
def f(i): a=cv2.imread(f'{D}/{i+s0:04d}.jpg'); a=cv2.resize(a,(160,90),interpolation=cv2.INTER_AREA).astype(np.float32)/255; l=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); y=l@np.float32([.0722,.7152,.2126]); b,g,r=l[...,0],l[...,1],l[...,2]; s=r+g+b+1e-6; return y,(r/s>=.8)*np.clip(r-g-b,0,None)*320
with T(4) as p: X=list(p.map(f,range(n)))
Y=np.stack([x[0] for x in X]); R=np.stack([x[1] for x in X])
def flips(V,thr,dark=None):                                      # opposing changes of at least thr, per cell
    last=V[0].copy(); d=np.zeros(V.shape[1:],int); out=np.zeros(V.shape,int)
    for k in range(1,len(V)):
        up=(V[k]-last>=thr)&((last<dark) if dark else True); dn=(last-V[k]>=thr)&((V[k]<dark) if dark else True)
        u=up&(d!=1); w=dn&(d!=-1); out[k]=u|w; d[u]=1; d[w]=-1
        last=np.where(u|w,V[k],np.where(d==1,np.maximum(last,V[k]),np.where(d==-1,np.minimum(last,V[k]),last)))
    return out
for name,V,thr,dark in (('brightness',Y,.10,.80),('red',R,20,None)):
    F=flips(V,thr,dark); best=(0,0)
    for a in range(0,n-24+1): c=F[a:a+24].sum(0); area=(c>6).mean(); best=max(best,(area,a))          # more than three pairs in one second
    t=best[1]+s0+816; print(f'{name}: worst second has {best[0]*100:.1f}% of the picture flashing more than 3 times (limit 25%), at {t//1440}:{t//24%60:02d}:{t%24:02d}')
