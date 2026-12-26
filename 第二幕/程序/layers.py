# single pieces that can be used in any editing program: home-made shots, the gate with a see-through gap, the green lines, stills
import sys; from b3 import *; import b3
O=B+'work/图层/'; what=sys.argv[1]
def pad(im): f=np.zeros((H,W,im.shape[2]),F32); f[BAR:BAR+VH]=np.clip(im,0,1); return f
def wr(p,im,q=95): os.makedirs(os.path.dirname(p),exist_ok=True); cv2.imwrite(p,np.round(im*255).astype(np.uint8),[1,q] if p.endswith('jpg') else [16,4])
CL={'01_GitHub墙':(32,48),'02_墙被吸进门':(48,60),'03_代码和书页灌进门':(72,80),'04_你的仓库':(96,108),'05_仓库页打碎':(120,128),'06_墙熄灯':(136,144),'07_最后一格':(144,156),'08_白点拉成竖光':(184,192),'09_门关_远景一':(192,204),'10_门关_远景二':(216,224),'11_门关_远景三':(232,240),'12_门关死':(288,312),'13_反斜杠亮红':(384,408)}
if what=='clips':
    a,b=int(sys.argv[2]),int(sys.argv[3])
    for n,(x,y) in list(CL.items())[a:b]:
        for t in range(x,y): wr(f'{O}c/{n}/{t-x:03d}.jpg',pad(pic3(t)))
if what=='gate':                                                         # colour is already multiplied by the coverage
    for t in range(240+int(sys.argv[2]),288,3):
        g=gap_close(t); X,A=ren(f'k{round(g)}'); v=(gap_close(t+.5)-gap_close(t-.5))/2; X=lean(X,v,g/2,SEAM); A=lean(A,v,g/2,SEAM) if abs(v)>=6 else A
        T=textlight('close',t,g); X=X*.70; X=X if T is None else X+T; D=develop(X,1.0,t,bloom=.5)*A; xx=np.arange(W); d=np.clip(np.minimum(xx-(SEAM-g/2),(SEAM+g/2)-xx),0,None); sh=(.80*np.exp(-d/(8+.10*g)))[None,:,None].astype(F32)
        if t>=284: s=np.exp(-np.clip(np.abs(xx-SEAM)-g/2,0,None)/120.)[None,:,None].astype(F32); D=D+D*s*F32((.05,.08,1.3))*lin(t,283,287)
        al=A+(1-A)*sh; f=pad(np.dstack([np.where(al>1e-3,D/np.maximum(al,1e-3),0),al])); wr(f'{O}gate/{t-240:03d}.png',f)
if what=='green':
    for t in range(348,384):
        z=lambda t:np.zeros((VH,W,3),F32); wr(f'{O}green/{t-348:03d}.png',pad(inside(t,z)))
if what=='stills':
    X=ren('shut1')[0]; T=ren('ctext')[0]
    wr(O+'门_关死_字亮.png',pad(develop(X+T,1.02,0,star=.35,grain=0))); wr(O+'门_关死_字灭.png',pad(develop(X,1.02,0,star=.35,grain=0))); wr(O+'门_反斜杠亮红.png',pad(slash3(389)))
    H_=ren('h192')[0]; wr(O+'门_开着_远景.png',pad(develop(H_,1.15,0,grain=0)))
