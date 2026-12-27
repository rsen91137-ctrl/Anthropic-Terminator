# the face for the cover: neighbouring frames of the same look, lined up by optical flow on a grid three times as fine, averaged: less noise, more true detail. Nothing is painted, no AI touches the face
#   python3 face.py frames_folder birefnet_lite.onnx face.npz        frames_folder: 264.png ... 276.png = frames 264-276 of segment 00369 of the stream of the Senate hearing of 25 July 2023
#   the matte comes from BiRefNet lite (MIT), it only cuts the head out of the room
import sys,cv2,numpy as np,onnxruntime as ort
d,mo,out=sys.argv[1:4]; F=np.float32; REF,N=270,range(264,277); x0,x1,y0,y1=360,760,20,470; Z=3; CX=200      # reference frame, frames, crop, enlargement, left edge of the square for the matte
AXIS=dict(g=[569,608,13.4,.96],k=.812)                                          # in the enlarged crop: axis of the face at eye height (x, y), its lean in degrees; its size on the cover; size of the skull against it
rd=lambda n:cv2.imread(d+'/%d.png'%n); up=lambda n:np.clip(cv2.resize(rd(n)[y0:y1,x0:x1].astype(F)/255,None,fx=Z,fy=Z,interpolation=cv2.INTER_LANCZOS4),0,1)
gr=lambda a:np.uint8(cv2.cvtColor(cv2.GaussianBlur(a,(0,0),1.6),cv2.COLOR_BGR2GRAY)*255); R=up(REF); h,w=R.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(F); dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); acc=R.copy(); wt=np.ones((h,w,1),F)
for n in N:
    if n==REF: continue
    I=up(n); f=cv2.GaussianBlur(dis.calc(gr(R),gr(I),None),(0,0),4); I=cv2.remap(I,xx+f[...,0],yy+f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); e=cv2.GaussianBlur(np.abs(I-R).mean(2),(0,0),3); k=np.exp(-(e/.030)**2)[...,None]; acc+=I*k; wt+=k       # where a frame shows something else (the mouth moves) it does not count
A=acc/wt; A=np.clip(A+(A-cv2.GaussianBlur(A,(0,0),2.))*.7,0,1)
c=rd(REF)[0:720,CX:CX+720]; x=cv2.resize(c,(1024,1024),interpolation=cv2.INTER_CUBIC)[...,::-1].astype(F)/255; x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(F); m=ort.InferenceSession(mo); o=m.run(None,{m.get_inputs()[0].name:x})[-1][0,0]; o=1/(1+np.exp(-o)) if o.min()<0 or o.max()>1 else o
al=np.zeros((720,1280),F); al[:,CX:CX+720]=cv2.resize(o,(720,720),interpolation=cv2.INTER_AREA); al=cv2.resize(al[y0:y1,x0:x1],(w,h),interpolation=cv2.INTER_CUBIC)
np.savez(out,im=np.uint8(A*255+.5),al=np.uint8(np.clip(al,0,1)*255),**AXIS)
