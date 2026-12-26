# brushed steel as one picture: R tone, G roughness, B height. 20 x 10 units, tiles
import numpy as np,cv2
r=np.random.default_rng(4); h,w=2560,5120; F=np.float32
def wrapblur(n,sx,sy):
    k=int(max(3*sx,3*sy,2)); k=min(k,h-1); m=cv2.copyMakeBorder(n,k,k,k,k,cv2.BORDER_WRAP); m=cv2.GaussianBlur(m,(0,0),sigmaX=max(sx,.01),sigmaY=max(sy,.01)); m=m[k:-k,k:-k]; return m/m.std()
N=lambda:r.standard_normal((h,w)).astype(F)
f1=wrapblur(N(),150,.55); f2=wrapblur(N(),420,1.1); f3=wrapblur(N(),60,.5); mid=wrapblur(N(),700,7); bl=wrapblur(cv2.resize(r.standard_normal((h//40,w//40)).astype(F),(w,h),interpolation=cv2.INTER_CUBIC),90,40); bl2=wrapblur(cv2.resize(r.standard_normal((h//12,w//12)).astype(F),(w,h),interpolation=cv2.INTER_CUBIC),22,12)
sc=np.zeros((h,w),F)                                                # single deeper scratches
for i in range(420):
    x,y=r.integers(0,w),r.integers(0,h); L=int(r.integers(60,900)); a=r.random()*.8+.2; cv2.line(sc,(int(x),int(y)),(int(x+L),int(y+r.normal(0,2))),float(a*(1 if r.random()>.35 else -1)),1,cv2.LINE_AA)
for i in range(60):
    x,y=r.integers(0,w),r.integers(0,h); L=r.integers(20,160); an=r.random()*6.28; cv2.line(sc,(int(x),int(y)),(int(x+L*np.cos(an)),int(y+L*np.sin(an))),float(.5*r.random()+.2),1,cv2.LINE_AA)
st=.5*f1+.55*f2+.35*f3
tone=1+.030*st+.020*mid+.012*bl+.010*bl2+.10*sc; rough=.014*st+.010*bl+.008*bl2-.02*sc; hgt=.5+.10*(.6*f1+.6*f3)+.08*sc
im=np.dstack([np.clip(hgt,0,1),np.clip(.5+rough*2,0,1),np.clip(tone*.5,0,1)]); cv2.imwrite('steel.png',(im*65535).astype(np.uint16)); print(tone.std(),rough.std())
