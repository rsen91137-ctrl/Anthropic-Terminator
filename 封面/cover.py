# the cover: python3 cover.py witness.png skull.png out_folder. Two pictures side by side, only cropped, enlarged (no AI on a face) and graded
import sys,os,cv2,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/../第一幕/程序'); F=np.float32; W,H=1920,1080
d,k,o=sys.argv[1:4]; os.makedirs(o,exist_ok=True); yy,xx=np.mgrid[0:H,0:W].astype(F)
rd=lambda p:cv2.imread(p).astype(F)/255
def put(im,s,x,y,cx,cy,q=cv2.INTER_LANCZOS4): return cv2.warpAffine(im,F([[s,0,cx-x*s],[0,s,cy-y*s]]),(W,H),flags=q,borderMode=cv2.BORDER_REPLICATE)
A=rd(d); A=cv2.bilateralFilter(A,5,.05,1.6); A=np.clip(put(A,3.35,644,212,520,488),0,1); A=np.clip(A+(A-cv2.GaussianBlur(A,(0,0),2.2))*.35,0,1)          # the witness, 2023
g=A.mean(2,keepdims=True); A=g+(A-g)*.62; A=np.clip((A-.03)*1.10,0,1)**1.18; A=A*F([1.0,.98,1.0]); A=A*(1-.90*np.clip((xx-760)/200,0,1)*np.clip((yy-420)/200,0,1))[...,None]; A*=np.clip(1.10-(np.hypot((xx-520)/760,(yy-470)/760))**3*.9,0,1)[...,None]
B=rd(k); B=np.clip(put(B,1.18,995,530,1395,520),0,1); B=np.clip(B+(B-cv2.GaussianBlur(B,(0,0),2.4))*.5,0,1); g=B.mean(2,keepdims=True); r=np.clip(B[...,2:]-np.maximum(B[...,:1],B[...,1:2])*1.1,0,1); B=(g+(B-g)*.55)*1.12+r*F([0,.02,.9])
gl=cv2.GaussianBlur(r[...,0],(0,0),9)*1.3+cv2.GaussianBlur(r[...,0],(0,0),44)*2.6; B=B+gl[...,None]*F([.02,.03,1.])
D=(xx-958)+(yy-540)*.17; m=np.clip(D+.5,0,1)[...,None]; I=A*(1-m)+B*m; ln=np.abs(D)                                                                             # the cut, and the light in it
I=I*np.clip(ln/16,.0,1)[...,None]**.6+(np.exp(-(ln/3.2)**2)*1.2)[...,None]*F([.35,.42,1.])+(np.exp(-ln/26)*.55+np.exp(-ln/120)*.16)[...,None]*F([.02,.03,1.])
I+=np.random.default_rng(3).standard_normal((H,W,1)).astype(F)*.016; I=np.clip(I,0,1)
cv2.imwrite(o+'/封面_无字.jpg',I*255,[1,95])
from glyphs import line,LAT                                                   # the steel lettering of the film's second sign
S=2;s=1.02;q,pos,w=line('SAFETY FIRST',s*S,LAT,9); w=w/S; x0=960-w/2; y0=938; M=np.zeros((H*S,W*S),F); a=int(round((x0-2*s)*S)); b=int(round((y0-2*s)*S)); M[b:b+q.shape[0],a:a+q.shape[1]]=q[:H*S-b,:W*S-a]
u=cv2.distanceTransform((M>.5).astype(np.uint8),cv2.DIST_L2,5)/S; u=cv2.GaussianBlur(u,(0,0),1); nx=-cv2.Sobel(u,cv2.CV_32F,1,0,ksize=3)*S/8; ny=-cv2.Sobel(u,cv2.CV_32F,0,1,ksize=3)*S/8; n=np.sqrt(nx*nx+ny*ny)+1e-3; e=np.clip(1-u/6.5,0,1)*(M>.02)
Yv=np.clip((np.arange(H*S)/S-y0)/(100*s),0,1)[:,None]*np.ones((1,W*S)); f=np.interp(Yv,[0,.34,.52,.565,.62,1],[1.,.78,.56,.26,.38,.74]).astype(F); br=cv2.GaussianBlur(np.random.default_rng(1).standard_normal((H*S,W*S//8)).astype(F),(0,0),sigmaX=26,sigmaY=.8); br=cv2.resize(br/br.std(),(W*S,H*S)); f=f*(1+.10*br)
col=lambda t:np.stack([np.interp(t,[0,.25,.6,1.],q) for q in ([.30,.66,.95,1.0],[.08,.34,.72,1.0],[.03,.20,.52,.97])],-1).astype(F); T=col(np.clip(f*(1-e)+np.clip(.46+.8*(-nx/n*.45-ny/n*.85),.03,1.3)*e,0,1))
T=cv2.resize(T,(W,H),interpolation=cv2.INTER_AREA); M=cv2.resize(M,(W,H),interpolation=cv2.INTER_AREA); J=I*(1-.80*np.clip((yy-820)/180,0,1))[...,None]; sh=cv2.GaussianBlur(M,(0,0),14)[...,None]; J=J*(1-.8*np.clip(sh*1.6,0,1)); J=J*(1-M[...,None])+T*M[...,None]+cv2.GaussianBlur(M,(0,0),30)[...,None]*F([.30,.14,.05])*.35
cv2.imwrite(o+'/封面.jpg',np.clip(J,0,1)*255,[1,95])
