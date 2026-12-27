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
@lru_cache(2)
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
def shoot(path,box,H,M,focus,dof=1.,expo=.62,white=(1.12,1.,.86),glare=.010,seed=0,defocus=0.,rad=False,sat=1.35,con=.55,post=None,vg=.52,flick=1.):
    x0,y0,x1,y1=box; T=np.array([[1/K,0,x0],[0,1/K,y0],[0,0,1.]]); S=np.diag([2.,2.,1.]); im=cv2.warpPerspective(tex(path,x0,y0,x1,y1),S@H@T,(W*2,VH*2),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); im=cv2.resize(im,(W,VH),interpolation=cv2.INTER_AREA)
    yy,xx=np.mgrid[0:VH,0:W].astype(F32); I=np.linalg.inv(H); q=I[2,0]*xx+I[2,1]*yy+I[2,2]; u=(I[0,0]*xx+I[0,1]*yy+I[0,2])/q; v=(I[1,0]*xx+I[1,1]*yy+I[1,2])/q; z=M[2,0]*u+M[2,1]*v+M[2,2]; zf=M[2]@np.array([focus[0],focus[1],1.]); r=np.abs(z-zf)/z*150*dof+defocus
    d,n=dirt(); A=np.array([[.25,0,-20],[0,.25,-20],[0,0,1.]]); du=cv2.warpPerspective(d,H@A,(W,VH),flags=cv2.INTER_AREA); sm=cv2.warpPerspective(n,H@A,(W,VH),flags=cv2.INTER_LINEAR)
    if post is not None: im=post(im,H,S)
    lit=cv2.GaussianBlur(cv2.resize(im,(W//8,VH//8),interpolation=cv2.INTER_AREA),(0,0),9); lit=cv2.resize(lit,(W,VH)); im=im*(1-du[...,None]*.40)+lit*(du[...,None]*.30+sm[...,None]*.045)
    B=[bokeh(im,x) for x in RAD]; o=np.zeros_like(im); R=np.clip(r,0,RAD[-1]-1e-3)
    for a in range(len(RAD)-1):
        m=(R>=RAD[a])&(R<RAD[a+1])
        if m.any(): w=((R-RAD[a])/(RAD[a+1]-RAD[a]))[m][:,None]; o[m]=B[a][m]*(1-w)+B[a+1][m]*w
    o=cv2.GaussianBlur(o,(0,0),.62)                                             # lens and sensor never resolve a perfect edge
    dx,dy=(xx-960)/960,(yy-401)/960; g=np.exp(-(((dx-.45)/.55)**2+((dy+.30)/.20)**2))+.6*np.exp(-(((dx+.65)/.25)**2+((dy-.1)/.5)**2)); o=o+(g*glare)[...,None]*F32([1.,.82,.62])           # the dark room mirrored in the glass
    s=cv2.resize(o,(W//4,VH//4),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(s,(0,0),4)*.075+cv2.GaussianBlur(s,(0,0),16)*.06+cv2.GaussianBlur(s,(0,0),50)*.05; o=o*.86+cv2.resize(b,(W,VH))
    o=o*F32(white)*(expo*flick)*(1-vg*np.clip(dx*dx+dy*dy*2.6,0,1.5))[...,None]; o=1-np.exp(-o*1.55); g_=o.mean(2,keepdims=True); o=np.clip(g_+(o-g_)*sat,0,1)**(1/2.2); o=np.clip((o-.105)/.88,0,1); o=o*(1-con)+con*(o*o*(3-2*o))                                # film-like curve
    for c,k in ((2,.0022),(1,.0011)): o[...,c]=cv2.warpAffine(o[...,c],F32([[1+k,0,-k*960],[0,1+k,-k*401]]),(W,VH),flags=cv2.INTER_LINEAR)      # a trace of colour fringing towards the edges
    return (o,r) if rad else o
def film(o,seed,a=.020):
    n=np.random.default_rng(int(seed)).standard_normal((VH,W,3)).astype(F32); n=n*.35+n.mean(2,keepdims=True)*1.1; n=cv2.GaussianBlur(n,(0,0),.75); return np.clip(o+n/n.std()*a*(.55+.6*np.sqrt(np.clip(o.mean(2,keepdims=True),0,1))),0,1)

# ---------- things on the glass, in screen coordinates
def spot(u,v,k=1.,seed=0,size=1.):                                             # laser on the panel: white-hot core, speckle, and the faint cross of side spots that the pixel grid throws
    def f(im,H,S):
        yy,xx=np.mgrid[0:VH,0:W].astype(F32); x,y=at(H,u,v); g=np.random.default_rng(int(seed)); sp=cv2.resize(g.random((VH//3+1,W//3+1)).astype(F32),(W,VH)); sp=.45+1.1*sp; r2=(xx-x)**2+(yy-y)**2; s=size
        core=np.exp(-r2/(2*(11*s)**2)); halo=np.exp(-r2/(2*(34*s)**2))*.80+np.exp(-r2/(2*(105*s)**2))*.26; o=core*1.5+halo*sp
        for i in (1,2,3,4):
            for ax,ay in ((1,0),(-1,0),(0,1),(0,-1)): q=(xx-x-ax*i*46*s)**2+(yy-y-ay*i*46*s)**2; o=o+np.exp(-q/(2*(6.5*s)**2))*(.42/i**1.25)*sp
        a=np.clip(o*k,0,1)[...,None]; return im*(1-a*.93)+a*F32((.010,.006,1.25))+np.clip(core*k*1.3-.25,0,1)[...,None]*F32((.55,.50,1.2))
    return f
@lru_cache(4)
def wound(seed=5,n=19):                                                        # a bullet has gone through the panel: hole, crushed glass, cracks, leaked crystal, dead columns. 5 samples a screen pixel, 360 x 200 pixels around the hole
    g=np.random.default_rng(seed); s=5; w,h=520*s,300*s; cx,cy=w//2,h//2; yy,xx=np.mgrid[0:h,0:w].astype(F32); dx,dy=(xx-cx)/s,(yy-cy)/s; r=np.sqrt(dx*dx+dy*dy)+1e-3; th=np.arctan2(dy,dx)
    N=sum(cv2.resize(g.random((int(6*2**k),int(10*2**k))).astype(F32),(w,h),interpolation=cv2.INTER_CUBIC)*.5**k for k in range(5)); N=(N-N.mean())/N.std(); star=sum(g.normal()*np.cos(j*th+6.28*g.random())/j**.75 for j in range(1,8)).astype(F32); N2=sum(cv2.resize(g.random((int(3*2**k),int(5*2**k))).astype(F32),(w,h),interpolation=cv2.INTER_CUBIC)*.62**k for k in range(5)); N2=(N2-N2.mean())/N2.std()
    wx,wy=[cv2.resize(g.normal(0,1,(9*k,15*k)).astype(F32),(w,h),interpolation=cv2.INTER_CUBIC) for k in (1,1)]; vx,vy=[cv2.resize(g.normal(0,1,(34,60)).astype(F32),(w,h),interpolation=cv2.INTER_CUBIC) for _ in (0,1)]; X_,Y_=dx+wx*7+vx*2.2,dy+wy*6+vy*2.0        # the leak: one pool round the hole, a few small ones that ran along the cracks, ragged where they meet
    q_=sum(a*a/((X_-x)**2/(e*e)+(Y_-y)**2*(e*e)+3.) for x,y,a,e in ((3,2,17,1.15),(-23,9,9.5,1.3),(24,-13,7.5,.9),(-7,27,7.,.8),(47,7,5.2,1.5),(-51,-9,4.2,1.2),(13,-39,3.6,.8),(66,25,2.6,1.1),(-31,-30,2.8,1.),(-72,14,2.2,1.4)))
    ink=np.clip((q_-1.)/.34,0,1)**.7; ink=ink*(.93+.07*np.clip(N2,-1,1)); rim=np.clip((q_-.62)/.38,0,1)*(1-ink)*np.clip(.65+.35*N,0,1)
    A=np.sort((np.arange(n)+g.random(n)*.75)/n*2*math.pi-math.pi); C=np.zeros((h,w),F32); P=[]
    for a in A:                                                                # radial cracks
        q=np.array([cx,cy],float)+np.array([math.cos(a),math.sin(a)])*4*s; pts=[q.copy()]; b=a; L=(70+230*g.random()**1.3)*s; d=0
        while d<L: st=(9+13*g.random())*s; b=a+(b-a)*.6+g.normal(0,.10); q=q+np.array([math.cos(b),math.sin(b)])*st; pts.append(q.copy()); d+=st
        m=len(pts); dr=lambda p,q,a,w_: cv2.line(C,tuple(int(v*16) for v in p),tuple(int(v*16) for v in q),float(a),w_,cv2.LINE_AA,4)
        for i in range(m-1):
            dr(pts[i],pts[i+1],(1.-.7*i/m)*(.35+.75*g.random()),2 if i<3 else 1)
            if i>0 and g.random()<.34:                                          # a fork
                f=b+(1 if g.random()<.5 else -1)*(.28+.35*g.random()); p=pts[i+1].copy()
                for j in range(int(g.integers(2,6))): st=(6+11*g.random())*s; f+=g.normal(0,.12); e=p+np.array([math.cos(f),math.sin(f)])*st; dr(p,e,(.75-.12*j)*(.3+.7*g.random()),1); p=e
    for R_ in (11,20,33,52,80,118):                                            # and the arcs between them
        for i in range(n):
            if g.random()<(.8 if R_<40 else .38):
                p=[]
                for a in (A[i],A[(i+1)%n]+(2*math.pi if i==n-1 else 0)): rr=R_*s*(.86+.28*g.random()); p.append((cx+math.cos(a)*rr,cy+math.sin(a)*rr))
                cv2.line(C,tuple(int(v*16) for v in p[0]),tuple(int(v*16) for v in p[1]),float(.75-.4*R_/118),2 if R_<30 else 1,cv2.LINE_AA,4)
    k=np.searchsorted(A,th.ravel()).reshape(th.shape)%n; ring=np.digitize(r,(20,52,118)); off=g.normal(0,1.,(4,n,2)).astype(F32); O=off[ring,k]*np.clip(1.6-r/170,0,1.6)[...,None]     # every splinter of glass shifts the picture a little
    crush=np.clip(1.25-r/13,0,1)*(g.random((h//2,w//2)).astype(F32).repeat(2,0).repeat(2,1)>.45); hole=np.clip((5.2+1.6*star-r)*1.5,0,1)
    col=np.zeros((h,w,3),F32); ca=np.zeros((h,w),F32)
    for i in range(15):
        x=int(round(cx/s+g.normal(0,44)))*s; c=F32([(1,.05,.05),(.05,1,.05),(.05,.05,1),(1,1,.05),(1,.05,1),(.05,1,1),(1,1,1),(0,0,0)][int(g.integers(0,8))]); u0,u1=(0,h) if g.random()<.6 else ((0,cy) if g.random()<.5 else (cy,h)); col[u0:u1,x:x+s]=c*(.6+.5*g.random()); ca[u0:u1,x:x+s]=.93
    return dict(s=s,w=w,h=h,ink=ink,rim=rim,crack=C,off=O,crush=crush.astype(F32),hole=hole,col=col,ca=ca)
def shotup(u,v,q=0,seed=5):                                                    # q: frames since the bullet
    def f(im,H,S):
        D=wound(seed); s=D['s']; A=np.array([[1/s,0,u-D['w']/2/s],[0,1/s,v-D['h']/2/s],[0,0,1.]]); w=lambda x,i=cv2.INTER_LINEAR:cv2.warpPerspective(x,(H@A).astype(np.float64),(W,VH),flags=i)
        O=w(D['off']); yy,xx=np.mgrid[0:VH,0:W].astype(F32); im=cv2.remap(im,xx+O[...,0]*7,yy+O[...,1]*7,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); g=[.62,.86,.95,1.][min(q,3)]
        ink=np.clip(w(D['ink'])*1.0,0,1)**(1/g); ca=w(D['ca'],cv2.INTER_AREA)[...,None]; im=im*(1-ca)+w(D['col'],cv2.INTER_AREA)*.55*ca; im=im*(1-ink[...,None]*.985)+(w(D['rim'])*.16)[...,None]*F32((1.,.22,.55))
        c=w(D['crack']); lo=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(W//8,VH//8),interpolation=cv2.INTER_AREA),(0,0),11),(W,VH)); im=im*(1-.60*np.roll(np.roll(c,2,0),2,1)[...,None])+c[...,None]*(lo*.80+.045); cr=w(D['crush']); im=im+(cr*(.16+.30*max(0.,1-q/2.)))[...,None]*F32((1.,.97,.95)); ho=w(D['hole'])[...,None]; return im*(1-ho)+ho*F32((.004,.003,.003))
    return f
