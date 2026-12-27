# a real monitor filmed through a macro lens: every screen pixel is three thin lamps behind glass, the lens has a shallow focus
import numpy as np,cv2,math
from functools import lru_cache
F32=np.float32; W,VH=1920,802; K=9
def lin(a): a=a.astype(F32)/255; return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(F32)
@lru_cache(None)
def cell():                                                                   # one screen pixel: red, green, blue stripe, dark grid around them (BGR)
    c=np.zeros((K,K,3),F32)
    for ch,x in ((2,0),(1,3),(0,6)): c[:,x:x+3,ch]=F32([.42,1.,.62])
    v=np.ones(K,F32); v[0]=.10; v[-1]=.55; c*=v[:,None,None]; return c/c.mean((0,1),keepdims=True)
@lru_cache(12)
def tex(path,x0,y0,x1,y1):
    im=cv2.imread(path); h,w=im.shape[:2]; im=cv2.copyMakeBorder(im,400,400,400,400,cv2.BORDER_REPLICATE)[y0+400:y1+400,x0+400:x1+400]; L=lin(im)*.985+F32([.0042,.0034,.0030])       # the backlight never closes completely
    L=np.repeat(np.repeat(L,K,0),K,1); c=np.tile(cell(),(y1-y0,x1-x0,1)); return L*c
def pose(u,v,mag,yaw=0.,pitch=0.,roll=0.,dist=2.1,sx=0.,sy=0.):               # camera aimed at screen point (u,v); mag: picture pixels per screen pixel at that point; sx,sy: where that point lands in the picture
    y,p,r=[math.radians(a) for a in (yaw,pitch,roll)]; D=dist*W/mag; f=mag*D
    Ry=np.array([[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]]); Rx=np.array([[1,0,0],[0,math.cos(p),-math.sin(p)],[0,math.sin(p),math.cos(p)]]); Rz=np.array([[math.cos(r),-math.sin(r),0],[math.sin(r),math.cos(r),0],[0,0,1]]); R=Rz@Rx@Ry
    M=np.column_stack([R[:,0],R[:,1],-R[:,0]*u-R[:,1]*v+np.array([0,0,D])]); Kc=np.array([[f,0,W/2+sx],[0,f,VH/2+sy],[0,0,1.]]); return Kc@M,M          # screen plane -> picture, screen plane -> camera
def at(H,u,v): q=H@np.array([u,v,1.]); return q[0]/q[2],q[1]/q[2]
@lru_cache(None)
def disc(r):
    n=int(math.ceil(r))+1; yy,xx=np.mgrid[-n:n+1,-n:n+1].astype(F32); d=np.sqrt(xx*xx+yy*yy); k=np.clip(r+.5-d,0,1)*(1+.35*np.clip(d/max(r,1e-3),0,1)**3); return k/k.sum()
RAD=(0.,1.2,2.5,4.5,8.,13.,20.,30.)
def bokeh(im,r):
    if r<=.05: return im
    if r<6: return cv2.filter2D(im,-1,disc(r),borderType=cv2.BORDER_REFLECT)
    s=2 if r<14 else 4; q=cv2.resize(im,(W//s,VH//s),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.filter2D(q,-1,disc(r/s),borderType=cv2.BORDER_REFLECT),(W,VH),interpolation=cv2.INTER_LINEAR)
@lru_cache(None)
def dirt():                                                                   # dust, two hairs and a finger mark on the glass, in screen coordinates (4 samples a pixel)
    g=np.random.default_rng(11); s=4; h,w=460*s,720*s; d=np.zeros((h,w),F32)
    for _ in range(520):
        x,y=g.integers(0,w),g.integers(0,h); r=g.random()**4*3.2+.5; cv2.circle(d,(int(x),int(y)),max(1,int(r)),float(.10+.5*g.random()**2),-1,cv2.LINE_AA)
    for _ in range(9):
        p=np.cumsum(np.r_[[[g.integers(0,w),g.integers(0,h)]],np.stack([np.cos(a:=np.cumsum(g.normal(0,.22,24))+g.random()*6.3),np.sin(a)],1)*7],0); cv2.polylines(d,[p.astype(np.int32)],False,.34,1,cv2.LINE_AA)
    d=cv2.GaussianBlur(d,(0,0),.9); n=cv2.resize(g.random((14,22)).astype(F32),(w,h),interpolation=cv2.INTER_CUBIC); n=np.clip(n*1.6-.75,0,1); return d,n
def shoot(path,box,H,M,focus,dof=1.,expo=.62,white=(1.12,1.,.86),glare=.010,seed=0,defocus=0.,rad=False,sat=1.35,con=.55):
    x0,y0,x1,y1=box; T=np.array([[1/K,0,x0],[0,1/K,y0],[0,0,1.]]); S=np.diag([2.,2.,1.]); im=cv2.warpPerspective(tex(path,x0,y0,x1,y1),S@H@T,(W*2,VH*2),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); im=cv2.resize(im,(W,VH),interpolation=cv2.INTER_AREA)
    yy,xx=np.mgrid[0:VH,0:W].astype(F32); I=np.linalg.inv(H); q=I[2,0]*xx+I[2,1]*yy+I[2,2]; u=(I[0,0]*xx+I[0,1]*yy+I[0,2])/q; v=(I[1,0]*xx+I[1,1]*yy+I[1,2])/q; z=M[2,0]*u+M[2,1]*v+M[2,2]; zf=M[2]@np.array([focus[0],focus[1],1.]); r=np.abs(z-zf)/z*150*dof+defocus
    d,n=dirt(); A=np.array([[.25,0,-20],[0,.25,-20],[0,0,1.]]); du=cv2.warpPerspective(d,H@A,(W,VH),flags=cv2.INTER_AREA); sm=cv2.warpPerspective(n,H@A,(W,VH),flags=cv2.INTER_LINEAR)
    lit=cv2.GaussianBlur(cv2.resize(im,(W//8,VH//8),interpolation=cv2.INTER_AREA),(0,0),9); lit=cv2.resize(lit,(W,VH)); im=im*(1-du[...,None]*.40)+lit*(du[...,None]*.30+sm[...,None]*.045)
    B=[bokeh(im,x) for x in RAD]; o=np.zeros_like(im); R=np.clip(r,0,RAD[-1]-1e-3)
    for a in range(len(RAD)-1):
        m=(R>=RAD[a])&(R<RAD[a+1])
        if m.any(): w=((R-RAD[a])/(RAD[a+1]-RAD[a]))[m][:,None]; o[m]=B[a][m]*(1-w)+B[a+1][m]*w
    o=cv2.GaussianBlur(o,(0,0),.62)                                             # lens and sensor never resolve a perfect edge
    dx,dy=(xx-960)/960,(yy-401)/960; g=np.exp(-(((dx-.45)/.55)**2+((dy+.30)/.20)**2))+.6*np.exp(-(((dx+.65)/.25)**2+((dy-.1)/.5)**2)); o=o+(g*glare)[...,None]*F32([1.,.82,.62])           # the dark room mirrored in the glass
    s=cv2.resize(o,(W//4,VH//4),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(s,(0,0),4)*.075+cv2.GaussianBlur(s,(0,0),16)*.06+cv2.GaussianBlur(s,(0,0),50)*.05; o=o*.86+cv2.resize(b,(W,VH))
    o=o*F32(white)*expo*(1-.52*np.clip(dx*dx+dy*dy*2.6,0,1.5))[...,None]; o=1-np.exp(-o*1.55); g_=o.mean(2,keepdims=True); o=np.clip(g_+(o-g_)*sat,0,1)**(1/2.2); o=np.clip((o-.105)/.88,0,1); o=o*(1-con)+con*(o*o*(3-2*o))                                # film-like curve
    k=.0011                                                                    # a trace of colour fringing towards the edges
    for c,sg in ((2,1),(0,-1)): o[...,c]=cv2.warpAffine(o[...,c],F32([[1+sg*k,0,-sg*k*960],[0,1+sg*k,-sg*k*401]]),(W,VH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return (o,r) if rad else o
def film(o,seed,a=.020):
    n=np.random.default_rng(int(seed)).standard_normal((VH,W,3)).astype(F32); n=n*.35+n.mean(2,keepdims=True)*1.1; n=cv2.GaussianBlur(n,(0,0),.75); return np.clip(o+n/n.std()*a*(.55+.6*np.sqrt(np.clip(o.mean(2,keepdims=True),0,1))),0,1)
if __name__=='__main__':
    H,M=pose(196,112,4.55,yaw=9,pitch=-30,roll=-1.2); cv2.imwrite('l_1.jpg',np.uint8(film(shoot('cap/n_v3.0.png',(-160,-20,560,300),H,M,(150,54),dof=.8,expo=.60),1)*255),[1,93])
    H,M=pose(480,101,5.4,yaw=-32,pitch=5,roll=1.); cv2.imwrite('l_3.jpg',np.uint8(film(shoot('cap/n_v1.0.png',(200,-20,790,260),H,M,(480,101),dof=.55,expo=.60),3)*255),[1,93])
    H,M=pose(208,112,4.3,yaw=8,pitch=-16,roll=-.8); cv2.imwrite('l_4.jpg',np.uint8(film(shoot('cap/time_s.png',(-150,-20,600,330),H,M,(200,158),dof=.7,expo=.60),4)*255),[1,93])
