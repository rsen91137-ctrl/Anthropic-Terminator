# the face for the cover: multi-frame super-resolution by back-projection. It looks for the fine picture that, seen through every frame's motion, blur and pixel grid,
# gives back the thirteen frames that were really filmed. No learned model, nothing on the face is painted or invented
#   python3 face.py frames_folder birefnet_lite.onnx face.npz        frames_folder: 264.png ... 276.png = frames 264-276 of segment 00369 of the stream of the Senate hearing of 25 July 2023 (270 is a key frame)
#   the matte comes from BiRefNet lite (MIT), it only cuts the head out of the room
import sys,cv2,numpy as np,onnxruntime as ort
d,mo,out=sys.argv[1:4]; F=np.float32; REF,N=270,range(264,277); x0,x1,y0,y1=360,900,20,470; Z,PSF,ITER=3,1.6,7; CX=200      # reference frame, frames, crop, enlargement, blur of the camera, rounds, left edge of the square for the matte
AXIS=dict(g=[569,608,13.4,.96],k=.812)                                          # in the enlarged crop: axis of the face at eye height (x, y), its lean in degrees; its size on the cover; size of the skull against it
rd=lambda n:cv2.imread(d+'/%d.png'%n); L={n:rd(n)[y0:y1,x0:x1].astype(F)/255 for n in N}; h,w=L[REF].shape[:2]; H,W=h*Z,w*Z
up=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC); dn=lambda a:cv2.resize(cv2.GaussianBlur(a,(0,0),PSF),(w,h),interpolation=cv2.INTER_AREA)
g=lambda a:np.uint8(np.clip(cv2.cvtColor(cv2.GaussianBlur(a,(0,0),1.6),cv2.COLOR_BGR2GRAY),0,1)*255); dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); yy,xx=np.mgrid[0:H,0:W].astype(F)
rm=lambda a,f:cv2.remap(a,xx+f[...,0],yy+f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); R=up(L[REF]); fl,wn={},{}; acc=wt=0
for n in N:
    I=up(L[n]); z=np.zeros((H,W,2),F); a,b=(z,z) if n==REF else [cv2.GaussianBlur(dis.calc(g(p),g(q),None),(0,0),3.5) for p,q in ((R,I),(I,R))]
    J=rm(I,a); e=cv2.GaussianBlur(np.abs(J-R).mean(2),(0,0),3); k=np.exp(-(e/.022)**2)[...,None]*(1.6 if n==REF else 1); fl[n],wn[n]=(a,b),k; acc=acc+J*k; wt=wt+k      # where a frame shows something else (the mouth moves) it does not count
X=acc/wt
for _ in range(ITER):
    U=0
    for n in N: a,b=fl[n]; U=U+rm(up(L[n]-dn(rm(X,b))),a)*wn[n]
    X=X+1.15*U/wt; X=X*.72+.28*cv2.bilateralFilter(np.clip(X,0,1).astype(F),5,.028,1.6)                                                  # the filter keeps noise and block edges from growing
q=cv2.GaussianBlur(acc/wt,(0,0),2.5).mean(2); q=np.hypot(cv2.Sobel(q,cv2.CV_32F,1,0),cv2.Sobel(q,cv2.CV_32F,0,1))/8; q=cv2.GaussianBlur(np.clip((q-.0022)/.0065,0,1),(0,0),3)[...,None]; b=acc/wt; b=.45*b+.55*cv2.bilateralFilter(b.astype(F),11,.030,5); X=X*(.22+.78*q)+b*(.78-.78*q)      # the finer picture where there is an outline (gradient), the calm average on skin: the blocks of the stream stay out
def along(X,n,sg):                                                        # smooth along the outlines, never across: takes the stairs of the video blocks off hair, rims and collar
    y=cv2.GaussianBlur(X,(0,0),1.6).mean(2); gx,gy=cv2.Sobel(y,cv2.CV_32F,1,0),cv2.Sobel(y,cv2.CV_32F,0,1); E,Q,M=[cv2.GaussianBlur(v,(0,0),4.) for v in (gx*gx,gy*gy,gx*gy)]; t=.5*np.arctan2(2*M,E-Q)+np.pi/2; co=((E-Q)**2+4*M*M)**.5/(E+Q+1e-5); tx,ty=np.cos(t),np.sin(t)
    S,W_=X.copy(),1.
    for sd in (1,-1):
        px,py,ux,uy=xx.copy(),yy.copy(),tx*sd,ty*sd
        for i in range(1,n+1):
            px+=ux; py+=uy; vx,vy=[cv2.remap(v,px,py,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for v in (tx,ty)]; s=np.where(vx*ux+vy*uy<0,-1.,1.).astype(F); ux,uy=vx*s,vy*s; q=float(np.exp(-i*i/(2*sg*sg))); S=S+cv2.remap(X,px,py,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*q; W_+=q
    m=np.clip((co-.25)/.45,0,1)[...,None]; return X*(1-m)+S/W_*m
B0=np.clip(acc/wt,0,1).astype(F); X=along(.65*B0+.35*np.clip(X,0,1).astype(F),4,2.)                  # mostly the calm average, a third of the finer picture: more than that starts to look painted
d_=X-cv2.GaussianBlur(X,(0,0),2.2); lo,hi=cv2.erode(X,np.ones((5,5))),cv2.dilate(X,np.ones((5,5))); X=np.clip(X+d_*1.25,lo-.015,hi+.015)      # crisp again, without halos
c=rd(REF)[0:720,CX:CX+720]; x=cv2.resize(c,(1024,1024),interpolation=cv2.INTER_CUBIC)[...,::-1].astype(F)/255; x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(F); m=ort.InferenceSession(mo); o=m.run(None,{m.get_inputs()[0].name:x})[-1][0,0]; o=1/(1+np.exp(-o)) if o.min()<0 or o.max()>1 else o
al=np.zeros((720,1280),F); al[:,CX:CX+720]=cv2.resize(o,(720,720),interpolation=cv2.INTER_AREA); al=cv2.resize(al[y0:y1,x0:x1],(W,H),interpolation=cv2.INTER_CUBIC)
np.savez(out,im=np.uint8(np.clip(X,0,1)*255+.5),al=np.uint8(np.clip(al,0,1)*255),**AXIS)
