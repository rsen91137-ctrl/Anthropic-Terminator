import numpy as np, cv2, os, sys, math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree
cv2.setNumThreads(1)
W,H,BAR,VH=1920,1080,139,802
B=os.path.dirname(os.path.abspath(__file__))+'/'; INTER=B+'fonts/Inter-Bold.otf'; E=B+'work/ex/'; R=B+'../../'; FT=R+'第一幕/程序/fonts/'
cl=lambda x,a=0.,b=1.:min(b,max(a,x)); lin=lambda t,a,b:cl((t-a)/(b-a)); mix=lambda a,b,k:a+(b-a)*k
out=lambda x,n=3:1-(1-cl(x))**n; inn=lambda x,n=3:cl(x)**n; io=lambda x:(lambda x:x*x*(3-2*x))(cl(x))
dec=lambda t,a,d,n=2:0. if t<a or t>=a+d else (1-(t-a)/d)**n
def rnd(n): s=math.sin(n*127.1+311.7)*43758.5453; return s-math.floor(s)
F32=np.float32
def rd(p): return cv2.imread(p).astype(F32)/255
# ---------- sources
@lru_cache(None)
def cnt(d): return len(os.listdir(E+d))
@lru_cache(24)
def src(d,k): return rd(f'{E}{d}/{k:03d}.jpg')
def film(d,k,s,x0,y0):
    im=src(d,int(cl(round(k),1,cnt(d)))); return cv2.warpAffine(im,F32([[s,0,-x0*s],[0,s,-y0*s]]),(W,VH),flags=cv2.INTER_LINEAR if s<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
@lru_cache(None)
def clip(n,a,m):                                        # m frames of a repository clip, from frame a
    c=cv2.VideoCapture(R+'素材/镜头/'+n+'.mp4'); r=[]
    for i in range(a+m):
        ok,f=c.read()
        if not ok: break
        if i>=a: r.append(f)
    return r
def dev(n,a,m,i): f=clip(n,a,m); return f[min(int(i),len(f)-1)].astype(F32)/255
@lru_cache(None)
def page(n): return rd(B+n+'.png')
@lru_cache(None)
def plate():
    z=np.load(B+'plate.npz'); return z['img'].astype(F32),z['S'].astype(F32),int(z['seam'])
@lru_cache(None)
def hall0(): return rd(R+'第一幕/画面/机房_2026.jpg')
# ---------- camera hit: zoom, shake, colour split
def post(im,z=1.,cx=960,cy=401,dx=0.,dy=0.,ca=0.,ex=0.):
    if ca>1e-4:
        o=[cv2.warpAffine(im[...,c],F32([[z*(1+q),0,cx-cx*z*(1+q)+dx],[0,z*(1+q),cy-cy*z*(1+q)+dy]]),(W,VH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT) for c,q in ((0,-ca),(1,0),(2,ca))]; im=np.dstack(o)
    elif z!=1 or dx or dy: im=cv2.warpAffine(im,F32([[z,0,cx-cx*z+dx],[0,z,cy-cy*z+dy]]),(W,VH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return im*(1+ex) if ex else im
def hit(im,t,a,z=.12,n=7,px=14,ca=.005,cx=960,cy=401,ex=.25,base=1.):
    k=dec(t,a,n+2,1.6); s=lambda q:1 if rnd(q)>.5 else -1
    return post(im,base+z*dec(t,a,n),cx,cy,px*k*s(t*3.1+a)*(.6+.4*rnd(t+a)),px*k*s(t*5.7+a)*(.6+.4*rnd(t*2+a)),ca*dec(t,a,6,1),ex*dec(t,a,5))
def zoomblur(im,cx,cy,a,n=9):
    if a<=0: return im
    r=np.zeros_like(im)
    for i in range(n):
        z=1+a*i/(n-1); r+=cv2.warpAffine(im,F32([[z,0,cx-cx*z],[0,z,cy-cy*z]]),(W,VH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return r/n
def blur(im,s,d=1):
    if d>1: q=cv2.resize(im,None,fx=1/d,fy=1/d,interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q,(0,0),s/d),(im.shape[1],im.shape[0]),interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(im,(0,0),s)
# ---------- the wall of repositories
GR=[F32(c)[::-1]/255 for c in ((14,68,41),(0,109,50),(38,166,65),(57,211,83))]; OFF=F32((26,22,18))/255; EDGE=F32((44,38,32))/255
PX=34.
PH=[('开发者/2014_黑客松全景',0,1),('开发者/2007_Linus_2秒',10,1),('开发者/1975_礼堂_2秒',6,1),('开发者/2014_会场_2秒',4,1),('开发者/2014_两人_2秒',8,1),('开发者/1975_围着机器的一群人',2,1),('开发者/2014_满屋子人',0,1)]
@lru_cache(None)
def photo(i,big=False):
    f=dev(*PH[i],0)
    if big: return f
    x={1:760,2:700}.get(i,420); return cv2.resize(f[:,x:x+1080],(300,300),interpolation=cv2.INTER_AREA)
def lev(i,j): r=rnd(i*17.3+j*91.7+3); return 0 if r<.14 else 1 if r<.40 else 2 if r<.74 else 3
def person(im,fx,fy,h,refl=True):
    m=np.zeros((VH,W),F32); u=h/100.
    P=lambda pts:cv2.fillPoly(m,[np.round(np.array([(fx+x*u,fy-y*u) for x,y in pts])*16).astype(np.int32)],1.,cv2.LINE_AA,4)
    cv2.circle(m,(int(fx),int(fy-92.5*u)),int(7.2*u),1.,-1,cv2.LINE_AA); P([(-4,88),(4,88),(5,82),(14,79),(17,74),(18,58),(17,45),(13.5,45),(13.5,60),(12.5,68),(12,48),(11,24),(9.5,3),(12,0),(3,0),(2.5,22),(0,44),(-2.5,22),(-3,0),(-12,0),(-9.5,3),(-11,24),(-12,48),(-12.5,68),(-13.5,60),(-13.5,45),(-17,45),(-18,58),(-17,74),(-14,79),(-5,82)])
    m=cv2.GaussianBlur(m,(0,0),.8); im=im*(1-m[...,None])+F32((.012,.016,.010))*m[...,None]
    if refl:
        r=np.zeros_like(m); n=min(int(VH-fy),int(h)); r[int(fy):int(fy)+n]=m[int(fy)-n:int(fy)][::-1]; r=cv2.GaussianBlur(r,(0,0),3)*.75; im=im*(1-r[...,None])
    return im
def wall(t,Z=1.,hw=99,pop=(),man=True,label=None):
    dr=io(lin(math.log(Z),math.log(1.6),math.log(24))); CX0,CY0=mix(979.,960.,dr),mix(251.,401.,dr)
    p=PX*Z; c=28.*Z; im=np.zeros((VH,W,3),F32); lit=np.zeros((VH,W,3),F32); fy=CY0+10.62*p
    i0,i1=math.floor((-CX0-c)/p),math.ceil((W-CX0+c)/p); j0,j1=max(-8,math.floor((-CY0-c)/p)),min(10,math.ceil((VH-CY0+c)/p))
    ph=lin(math.log(Z),math.log(1.25),math.log(3.6))
    for j in range(j0,j1+1):
        for i in range(i0,i1+1):
            x0,y0=CX0+i*p-c/2,CY0+j*p-c/2
            if x0>W or y0>VH or x0+c<0 or y0+c<0: continue
            on=abs(i)<=hw and (i,j) not in pop; col=GR[lev(i,j)]*(1+.10*math.sin(t*.5+i*1.7+j*2.9)); edge=abs(i)-hw
            q=[np.array([[x0,y0],[x0+c,y0],[x0+c,y0+c],[x0,y0+c]])*16]; q=[np.round(q[0]).astype(np.int32)]
            if not on:
                cv2.fillPoly(im,q,OFF.tolist(),cv2.LINE_AA,4)
                if 0<edge<=1.01 and label=='hot': cv2.fillPoly(lit,q,(.35,.6,.4),cv2.LINE_AA,4)
                continue
            if ph>0:
                k=0 if (i,j)==(0,0) else 2 if (i,j)==(-1,0) else 1 if (i,j)==(1,0) else int(rnd(i*3.3+j*7.9+1)*7); big=(i,j)==(0,0) and c>330
                P=photo(k,big); mm=max(1,min(1,802/c)*1920/1080) if big else 1; s=c*mm/P.shape[1]; ox,oy=((c-P.shape[1]*s)/2,(c-P.shape[0]*s)/2) if big else (0,0); X0,Y0,X1,Y1=max(0,int(x0)),max(0,int(y0)),min(W,int(math.ceil(x0+c))),min(VH,int(math.ceil(y0+c)))
                if X1<=X0 or Y1<=Y0: continue
                T=cv2.warpAffine(P,F32([[s,0,x0+ox-X0],[0,s,y0+oy-Y0]]),(X1-X0,Y1-Y0),flags=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
                g=T.mean(2,keepdims=True)*F32((.55,1.45,.55))*1.0; a=0 if (i,j)==(0,0) and Z>12 else mix(.55,.12,lin(Z,4,40)); T=T*(1-a)+g*a; im[Y0:Y1,X0:X1]=T*ph+col*(1-ph); lit[Y0:Y1,X0:X1]+=col*(1-ph)*.9
            else:
                cv2.fillPoly(im,q,col.tolist(),cv2.LINE_AA,4); cv2.fillPoly(lit,q,col.tolist(),cv2.LINE_AA,4)
    for i,j in pop:                                          # cells that have just been shot out
        if (i,j,'s') : x,y=CX0+i*p,CY0+j*p; cv2.circle(lit,(int(x),int(y)),int(9*Z),(.75,1.,.85),-1,cv2.LINE_AA)
    im=im+blur(lit,16,4)*.20+blur(lit,80,8)*.30
    if fy<VH:
        f=int(round(fy)); n=VH-f; r=im[f-n:f][::-1].copy(); r=cv2.GaussianBlur(r,(0,0),sigmaX=2.5,sigmaY=9); a=np.linspace(.42,.10,n,dtype=F32)[:,None,None]
        st=(cv2.GaussianBlur(np.random.default_rng(3).standard_normal((n,W)).astype(F32),(0,0),sigmaX=60,sigmaY=.8)); st=st/st.std(); im[f:]=r*a*(1+.22*st[...,None]); im[f:f+2]*=.4
    if man: im=person(im,CX0,CY0+13.6*p,188*Z)
    return im
# ---------- glass
@lru_cache(None)
def shards():
    g=np.random.default_rng(11); ip=np.array([860.,330.]); a=g.random(120)*6.283; r=40+1150*g.random(120)**1.5; pts=np.c_[ip[0]+np.cos(a)*r,ip[1]+np.sin(a)*r*.75]; pts=np.r_[pts,np.c_[g.random(46)*W,g.random(46)*VH]]
    yy,xx=np.mgrid[0:VH,0:W]; lab=cKDTree(pts).query(np.c_[xx.ravel(),yy.ravel()])[1].reshape(VH,W); r=[]
    for k in range(len(pts)):
        m=(lab==k)
        if m.sum()<60: continue
        ys,xs=np.where(m); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; mm=m[y0:y1,x0:x1].astype(F32); e=mm-cv2.erode(mm,np.ones((3,3)),borderType=cv2.BORDER_CONSTANT,borderValue=0); c=np.array([xs.mean(),ys.mean()]); d=c-ip; n=np.linalg.norm(d)+1
        r.append(dict(b=(y0,y1,x0,x1),m=mm,e=e,c=c,d=d/n,v=24+7600/(n+110)*(.7+.6*g.random()),w=(g.random()-.5)*.11,zv=.012+.085*g.random()**2,gl=g.random()))
    ed=(cv2.dilate(lab.astype(F32),np.ones((2,2)))!=lab.astype(F32)).astype(F32); return r,ed,ip
def shatter(top,back,p):
    S,ed,ip=shards()
    if p<=0: return np.clip(top+ed[...,None]*F32((1,1,1))*.9,0,1.3)
    im=back*mix(.25,1,lin(p,1,7))
    for s in sorted(S,key=lambda s:s['zv']):
        y0,y1,x0,x1=s['b']; z=1+s['zv']*p*1.6; a=s['w']*p*1.7; c=s['c']+s['d']*s['v']*p*(1+.02*p)+np.array([0,.55*p*p]); ca,sa=math.cos(a)*z,math.sin(a)*z; sq=max(.18,abs(math.cos(a*3.1+s['gl']*p*.22)))
        cx,cy=s['c'][0]-x0,s['c'][1]-y0; M=np.array([[ca*sq,-sa],[sa*sq,ca]]); q=np.array([[0,0],[x1-x0,0],[x1-x0,y1-y0],[0,y1-y0]])-[cx,cy]; q=q@M.T+c; X0,Y0=np.floor(q.min(0)).astype(int); X1,Y1=np.ceil(q.max(0)).astype(int); X0,Y0,X1,Y1=max(0,X0),max(0,Y0),min(W,X1),min(VH,Y1)
        if X1-X0<2 or Y1-Y0<2: continue
        A=F32([[M[0,0],M[0,1],c[0]-X0-M[0,0]*cx-M[0,1]*cy],[M[1,0],M[1,1],c[1]-Y0-M[1,0]*cx-M[1,1]*cy]]); wz=(X1-X0,Y1-Y0)
        m=cv2.warpAffine(s['m'],A,wz)[...,None]; tx=cv2.warpAffine(top[y0:y1,x0:x1],A,wz,borderMode=cv2.BORDER_REPLICATE); e=cv2.warpAffine(s['e'],A,wz)[...,None]; lum=.60+.9*sq*s['gl']+(2.6*max(0,1-abs(p-2-s['gl']*9)/1.6) if s['gl']*7%1<.45 else 0); al=1-lin(p,8,13)
        im[Y0:Y1,X0:X1]=im[Y0:Y1,X0:X1]*(1-m*al)+(tx*lum+F32((.16,.20,.17))*(1-sq)*1.6+F32((.10,.16,.11))*max(0,lum-1.2))*m*al+e*F32((.75,.95,.80))*.55*al
    return im
# ---------- doors
def doors(bg,gap,dim=1.,off=0):
    P,S,xs=plate(); g=max(0,int(round(gap/2))); im=bg.copy(); gl,gr=xs-g,xs+g
    if g>0:
        sh=np.ones(W,F32); xx=np.arange(W); sh=1-.75*np.exp(-np.clip(np.minimum(xx-gl,gr-xx),0,None)/ (10+.10*g)); im*=sh[None,:,None]
        sp=blur(bg,60,8)[:, max(0,gl):min(W,gr)].mean(1,keepdims=True) if gr>gl else 0
    L=np.zeros_like(P); Rr=np.zeros_like(P)
    if gl>0: im[:,:gl]=P[:,xs-gl:xs]*dim
    if gr<W: im[:,gr:]=P[:,xs:xs+W-gr]*dim
    if g>0:
        for x,sg in ((gl,-1),(gr,1)):                         # light from inside catches the faces, then the thickness of the plate
            n=150; a=np.exp(-np.arange(n)/46.)
            for k in range(n):
                X=x+sg*k-(1 if sg<0 else 0)
                if 0<=X<W: im[:,X]+=sp[:,0]*a[k]*.42
            e=int(min(20,g*.30))
            for k in range(e):
                X=x-sg*k-(1 if sg<0 else 0)
                if 0<=X<W: im[:,X]=F32((.62,.50,.42))*(.18+.55*(k/max(1,e))**1.5+.35*(k==0))+sp[:,0]*.35
    return im
def hall(t,s=.80,vx=1058,vy=372,exp=1.35):
    im=cv2.warpAffine(hall0(),F32([[s,0,vx-1373*s],[0,s,vy-753*s]]),(W,VH),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT); return im*exp
def slash(k,dim=.45):
    P,S,xs=plate(); s=S[...,None]; core=blur(S,3)[...,None]; col=F32((.05,.07,1.)); im=P*dim*(1-.75*s*min(1,k)); g=blur(S,16,2)[...,None]*.95+blur(S,60,6)[...,None]*.95+blur(S,170,12)[...,None]*1.1
    return im+(s*F32((.16,.20,1.))*1.05+core*F32((.10,.10,.35))*.5+g*col*.62)*k+g*P*F32((.1,.15,1.6))*.9*k
# ---------- fence
KN=[((893,145),0,0),((1063,335),1,0),((715,325),0,1),((880,520),1,1),((1240,535),2,0),((535,515),0,2),((1063,730),2,1),((707,720),1,2),((355,705),0,3),((1415,740),3,0),((545,130),-1,1),((1232,140),1,-1),((1408,345),2,-1),((1590,540),3,-1),((1775,745),4,-1),((175,505),-1,3)]
A_=np.array([[i,j,1] for _,i,j in KN],float); SOL=np.linalg.lstsq(A_,np.array([p for p,_,_ in KN],float),rcond=None)[0]
def lattice(im,k,al):                                         # k 0: upright empty GitHub cells, k 1: exactly on the wire fence of the film frame
    a,b,o=SOL; la,ta=np.hypot(*a),math.atan2(a[1],a[0]); lb,tb=np.hypot(*b),math.atan2(b[1],b[0]); e=io(k); p0=150.
    A=mix(p0,la,e)*np.array([math.cos(ta*e),math.sin(ta*e)]); th=mix(math.pi/2,tb,e); Bv=mix(p0,lb,e)*np.array([math.cos(th),math.sin(th)]); O=mix(np.array([960-p0*.5,401-p0*.5]),o,e)
    m=np.zeros((VH,W),F32); f=np.zeros((VH,W),F32); hs=mix(.41,.49,e)
    for i in range(-15,16):
        for j in range(-15,16):
            c=O+(i+.5)*A+(j+.5)*Bv
            if not(-300<c[0]<W+300 and -300<c[1]<VH+300): continue
            q=np.array([c-hs*A-hs*Bv,c+hs*A-hs*Bv,c+hs*A+hs*Bv,c-hs*A+hs*Bv]); q=np.round(q*16).astype(np.int32); cv2.fillPoly(f,[q],1.,cv2.LINE_AA,4); cv2.polylines(m,[q],True,1.,int(mix(5,9,e)),cv2.LINE_AA,4)
    m=np.clip(m,0,1)[...,None]; f=f[...,None]; col=mix(F32((.30,.27,.22)),F32((.86,.83,.84)),e); im=im*(1-.55*f*(1-e)*al)+OFF*2.0*f*(1-e)*al*.8
    return im*(1-m*al)+col*m*al
# ---------- lettering
@lru_cache(None)
def font(n,s): return ImageFont.truetype(FT+{'M':'michroma-latin-400-normal','S':'noto-sans-sc-chinese-simplified-900-normal','s':'noto-sans-sc-chinese-simplified-500-normal','P':'ibm-plex-mono-latin-700-normal'}[n]+'.woff2',s)
import re
@lru_cache(None)
def lat(s,b): 
    f=ImageFont.truetype(INTER,s); 
    try: f.set_variation_by_axes([min(32,max(14,s)),800 if b else 500])
    except Exception: pass
    return f
RUN=re.compile(r'[\x20-\x7e]+|[^\x20-\x7e]+')
def wid(s,k,px): return sum((lat(px,k=='S') if ord(r[0])<127 else font(k,px)).getlength(r) for r in RUN.findall(s))
def put(d,x,y,s,k,px,al='l'):
    x-= {'l':0,'m':.5,'r':1}[al]*wid(s,k,px)
    for r in RUN.findall(s):
        f=lat(px,k=='S') if ord(r[0])<127 else font(k,px); d.text((x,y+px*.36),r,font=f,fill=255,anchor='ls'); x+=f.getlength(r)
def mask(fn,shape=(H,W)): i=Image.new('L',(shape[1],shape[0]),0); fn(ImageDraw.Draw(i)); return np.asarray(i,F32)/255
def ink(im,m,col,a=1.): return im*(1-m[...,None]*a)+F32(col)[::-1]*m[...,None]*a
def roll(im,a,b,p,cy=401,px=270,col=(1,.957,.933)):
    f=font('M',px); w=f.getlength('0')*1.04; x0=960-1.5*w; e=out(p,2.4); hh=px*1.25
    def go(d):
        for i,ch in enumerate('202'): d.text((x0+i*w,cy),ch,font=f,fill=255,anchor='mm')
    m=mask(go,(VH,W)); q=mask(lambda d:[d.text((x0+3*w,cy-e*hh),str(a),font=f,fill=255,anchor='mm'),d.text((x0+3*w,cy+(1-e)*hh),str(b),font=f,fill=255,anchor='mm')],(VH,W)); q[:int(cy-px*.62)]=0; q[int(cy+px*.62):]=0
    return ink(im,np.maximum(m,q),col)
def redfield():
    yy,xx=np.mgrid[0:VH,0:W]; v=1-.45*(((xx-960)/1100)**2+((yy-401)/620)**2); return F32((2,3,92))/255*v[...,None].astype(F32)
# ---------- the act: t is the frame inside the act, 0 = 0:16:00
S4=1920/2500
GAP=[(192,1500),(204,1160),(216,1130),(224,960),(232,930),(238,760),(252,760),(255,705),(264,705),(267,650),(272,650),(275,600),(280,600),(282,545),(288,0)]
def gap(t):
    for (a,x),(b,y) in zip(GAP,GAP[1:]):
        if t<b: k=(t-a)/(b-a); return mix(x,y,inn(k,2.1) if b==288 else out(k,2.2))
    return 0
def pic(t):
    if t<12: return hit(through(crop(dev('开发者/1975_礼堂_2秒',4,12,t))*1.15,'1975',t,3,10),t,0,.04,6,16,.006)
    if t<24: return hit(through(linus(t-12)*1.7+.035,'2007',t-12,3,10),t,12,.04,6,12,.005)
    if t<32: return hit(through(crop(dev('开发者/2014_黑客松全景',0,8,t-24)),'2014',t-24,2,7),t,24,.04,5,12,.005)
    if t<48:
        zz=lambda t:math.exp(mix(math.log(68.6),math.log(5.2),lin(t,31,40)**1.35)) if t<39.7 else math.exp(mix(math.log(5.2),0,out(lin(t,39.7,47),2.0)))
        v=abs(math.log(zz(t+.5)/zz(t-.5))) if t>32 else 0; N=1 if v<.004 else 3 if v<.02 else 15; Q=np.zeros((VH,W,3),F32)      # full-shutter motion blur while the camera is fast
        for o in np.linspace(-.5,.5,N) if N>1 else (0,): z=zz(t+o); Q+=wall(t,z,man=z<1.9)
        return hit(Q/N,t,40,0,1,9,.004,ex=0)
    if t<60: return lockframe(hit(page('repo'),t,48,.12,7,14,.005),t)
    if t<72: return hit(film('pistol',t-60+1,S4,70,300),t,60,.06,5,6,.003,ex=.1)
    if t<88: return hit(shatter(page('repo'),page('dm'),t-72),t,72,.10,8,24,.007,ex=.35)
    if t<96: return hit(wall(t,1,29 if t<88 else mix(29,22,lin(t,87,93)),label='hot'),t,88,.05,5,12,.004,ex=0)
    if t<108: return hit(film('mini',t-96+1,1920/2420,80,400),t,96,.06,6,10 if t<104 else 0,.003,ex=.1) if t<104 else hit(film('mini',t-96+1,1920/2420,80,400),t,104,.03,4,16,.005,ex=.1)
    if t<120: h=mix(22,16,lin(t,107,112)) if t<114 else mix(16,11,lin(t,113,118)); return hit(hit(wall(t,1.03,h,POP(t,16,26),label='hot'),t,108,.05,5,14,.004,ex=0),t,114,.03,4,9,.003,ex=0)
    if t<128: k=t-120+1; return hit(film('barrel',k,1920/2480,60,330 if k<7 else 420),t,120,.07,6,8,.004,ex=.1)
    if t<136: return hit(wall(t,1.07,mix(11,5,lin(t,127,133)),POP(t,9,16),label='hot'),t,128,.06,5,18,.005,ex=0)
    if t<144: return hit(wall(t,1.12,mix(5,0,lin(t,135,142)),label='hot'),t,136,.06,5,12,.004,ex=0)
    if t<156:
        L=page('last'); g=(L[...,1:2]*(L[...,1:2]>.45)*(np.arange(VH)[:,None,None]<430)); im=L+(blur(np.repeat(g,3,2),40,4)*.22+blur(np.repeat(g,3,2),150,8)*.75)*F32((.28,1.,.36)); z=mix(.10,1,out(lin(t,143,150),3)); return cv2.warpAffine(im,F32([[z,0,979-979*z],[0,z,251-251*z]]),(W,VH),flags=cv2.INTER_LINEAR) if z<1 else im
    if t<168: return hit(film('port',1+(t-156)*.5,4/3,0,392),t,156,.05,5,8,.004,ex=.1)
    if t<176: k=8+(t-168)*1.62; return film('port',k,4/3,0,mix(392,156,lin(t,168,171)))
    if t<184: return np.clip(film('port',21+(t-176)*1.25,4/3,0,156)-.15,0,1)*1.18
    if t<192:
        im=page('dm'); q=t-183; m=np.zeros((VH,W),F32); hgt=mix(23,420,inn(q/8,1.7)); wd=mix(31,6,lin(q,0,6)); cx=mix(988.5,1058,io(q/7)); cv2.ellipse(m,(int(cx*16),int(400*16)),(int(wd*16),int(hgt*16)),0,0,360,1.,-1,cv2.LINE_AA,4); m=m[...,None]; base=np.zeros_like(im); return base+m*F32((1,.98,.95))+blur(np.repeat(m,3,2),30,4)*F32((1,.85,.7))*1.0
    if 204<=t<216: return hit(film('mold',t-204+1,1.555,1,330)*1.12,t,204,.05,5,8,.003,ex=.1)
    if 224<=t<232: return hit(film('mold',t-224+15,1.555,1,330)*1.12,t,224,.05,5,10,.003,ex=.1)
    if t<240: a=192 if t<204 else 216 if t<224 else 232; return hit(doors(hall(t,.80+.0011*(t-192)),gap(t)),t,a,.04 if a>192 else .10,6,12,.004,cx=1058,ex=.12)
    if t<288:
        a=[x for x in (240,252,264,272,280) if t>=x][-1]; return hit(doors(film('face',t-240,1.45,149,177)*1.05,gap(t)),t,a,.03 if a==240 else .012,5,9 if a>240 else 6,.002,cx=1058,ex=0)
    if t<300: return dust(hit(plate()[0]*1.0,t,288,.09,8,24,.007,cx=1058,ex=.30),t-288)
    if t<312:
        k=lin(t,300,309); bg=plate()[0]*mix(.55,0,lin(t,299,304)); f=soft(film('fence',3,4/3,0,60)); v=io(lin(t,303,310)); return lattice(bg*(1-v)+f*v,k,1-lin(t,308,312))
    if t<336: return hit(soft(film('fence',3+(t-312)*20/23,4/3,0,60)),t,312,.05,6,5,.0,ex=0,base=1+.0012*(t-312))
    if t<348: return hit(film('wheel',t-336+1,1.352,0,280)*1.15,t,336,.07,6,9,.003,ex=.1)
    if t<384: return hit(film('term',TS+(t-348),1.352,0,270)*1.25,t,368,.05,5,7,.003,ex=0)
    if t<408:
        k=1.15 if t in (384,) else .35 if t==385 else 1.+.35*dec(t,386,8); im=slash(k); z=math.exp(mix(0,math.log(26),inn(lin(t,392,407),2.4))); im=post(im,z,1233-(1233-1233)*0,401); im=zoomblur(im,1233,401,.10*lin(t,398,407))*mix(1,.42,lin(t,395,404)); r=redfield(); m=inn(lin(t,398,407),1.2); im=im*(1-m)+r*m; return hit(im,t,384,.05,6,14,.004,ex=0)
    if t<424: return hit(roll(redfield(),7,8,lin(t,415,419)),t,416,0,1,10,0,ex=0)
    return np.zeros((VH,W,3),F32)
def crop(f): return f[BAR:BAR+VH]
def linus(q):                                                # 110 %, slid sideways so that the face stays inside the left stroke of the second 0
    d=[88,66,40,28,14,2,0,0,0,0,0,0][int(q)]; return cv2.warpAffine(crop(dev('开发者/2007_Linus_2秒',4,12,q)),F32([[1.1,0,-96+d],[0,1.1,-28]]),(W,VH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
@lru_cache(None)
def ymask(s):
    f=ImageFont.truetype(B+'fonts/anton-latin-400-normal.woff2',860); i=Image.new('L',(W*2,VH*2),0); ImageDraw.Draw(i).text((W,VH),s,font=f,fill=255,anchor='mm'); a=np.asarray(i); ys,xs=np.where(a>128); k=(1760/(xs.max()-xs.min()),690/(ys.max()-ys.min())); cx,cy=(xs.max()+xs.min())/2,(ys.max()+ys.min())/2
    m=cv2.warpAffine(a,F32([[k[0],0,W/2-cx*k[0]],[0,k[1],VH/2-cy*k[1]]]),(W,VH),flags=cv2.INTER_AREA); d=cv2.distanceTransform((m>128).astype(np.uint8),cv2.DIST_L2,5); xx=np.arange(W); d=d*np.exp(-((xx-960)/420.)**2)[None]; y,x=np.unravel_index(d.argmax(),d.shape); return m.astype(F32)/255,x,y
def through(im,s,q,a,b):                                      # q frames after the cut; from a to b the camera flies through the digits
    m,x,y=ymask(s); z=math.exp(math.log(26)*inn(lin(q,a,b),2.2))*(1+.10*dec(q,0,4)); 
    if q>=b: return im
    M=F32([[z,0,mix(x,960,lin(q,a,b))-x*z],[0,z,mix(y,401,lin(q,a,b))-y*z]]) if q>a else F32([[z,0,960-960*z],[0,z,401-401*z]])
    q_=cv2.warpAffine(m,M,(W,VH),flags=cv2.INTER_LINEAR); e=np.clip(cv2.dilate(q_,np.ones((7,7)))-q_,0,1); return im*q_[...,None]+e[...,None]*F32((.80,.86,.88))*.75
def soft(f): g=f.mean(2,keepdims=True); return np.clip((f*.72+g*.28)*F32((1.02,.97,.92))*.92,0,1)
def POP(t,h,n):                                              # cells knocked out at random inside the part that is still lit
    return tuple({(int((rnd(t//2*7.7+k*3.3)-.5)*2*h),int(rnd(t//2*5.1+k*9.1)*17)-7) for k in range(n)})
def dust(im,p):
    g=np.random.default_rng(5); n=170; y=g.random(n)*VH; vx=(g.random(n)-.5)*46; vy=g.random(n)*9-3; r=1+g.random(n)*3; m=np.zeros((VH,W),F32)
    for i in range(n): cv2.circle(m,(int(1058+vx[i]*p*(1-.03*p)),int(y[i]+vy[i]*p+.5*p*p)),int(r[i]),float(.7*(1-lin(p,3,12))),-1,cv2.LINE_AA)
    s=np.exp(-np.abs(np.arange(W)-1058)/ (3+4*p))*max(0,1-p/4)*1.4; return im+m[...,None]*F32((.9,.85,.8))+(s[None,:,None]*F32((1,.8,.6))).astype(F32)
def lockframe(im,t):
    if t<50: return im
    z=mix(1.8,1,out((t-50)/4)); cx,cy,w,h=338,158,306*z,51*z; m=np.zeros((VH,W),F32)
    for sx in (-1,1):
        for sy in (-1,1):
            x,y=cx+sx*w,cy+sy*h
            for q in ((x,y,x-sx*46,y),(x,y,x,y-sy*46)): cv2.line(m,(int(q[0]),int(q[1])),(int(q[2]),int(q[3])),1.,8,cv2.LINE_AA)
    m*=lin(t,49,52); return ink(im,m,(1,.29,.20))
TS=1
TY=H-70; RED=(1,.29,.204)
CNT=[(40,8100,8100),(88,8100,6204),(108,6204,4530),(114,4530,3118),(128,3118,1402),(136,1402,1),(168,1,0)]
def count(t):
    if t<41 or t>=176: return None
    a,x,y=[c for c in CNT if t>=c[0]][-1]; k=lin(t,a-1,a+(6 if y!=1 else 7))
    if x==y or k>=1: return y
    v=int(mix(x,y,k)); return v if v<20 else v//10*10+int(rnd(t*3.3)*10)
from shots3 import SH, MUS
@lru_cache(None)
def act1(): 
    c=cv2.VideoCapture(R+'第一幕/第一幕_成片.mp4'); c.set(cv2.CAP_PROP_POS_FRAMES,360); return [c.read()[1] for _ in range(24)]
def full(t,note=False):
    if t<0: im=act1()[t+24].astype(F32)/255; return notes(im,t) if note else im
    im=np.zeros((H,W,3),F32); im[BAR:BAR+VH]=np.clip(pic(t),0,1)
    if 32<=t<402: im=ink(im,tag('2027'),RED,1-lin(t,398,402)) if t>=36 else ink(im,mask(lambda d:d.text((198+(rnd(t*7)-.5)*26,TY),'2027',font=font('M',50),fill=255,anchor='mm')),RED)
    n=count(t)
    if n is not None: im=ink(im,cnt_(f'{n:,}'),(1,1,1) if n>1 else RED)
    if 336<=t<384: im=ink(ink(im,line_(0),(1,1,1),lin(t,335,338)),line_(1),(.66,.64,.60),lin(t,335,338))
    return notes(im,t) if note else im
@lru_cache(64)
def tag(s): return mask(lambda d:d.text((198,TY),s,font=font('M',50),fill=255,anchor='mm'))
@lru_cache(4)
def cnt_(s): return mask(lambda d:(d.text((1800,TY),s,font=font('M',50),fill=255,anchor='rm'),d.text((1800-font('M',50).getlength(s)-24,TY+3),'REPOS',font=font('M',27),fill=255,anchor='rm')))
@lru_cache(4)
def line_(k): return mask(lambda d:d.text((960,996),'内部研究模型，没有这些限制。',font=font('S',54),fill=255,anchor='mm') if k==0 else put(d,960,1048,'Anthropic，2026.12.18','s',28,'m'))
SRCCOL={'原片':RED,'自制':(.36,.86,.45),'合成':(1,.80,.35),'档案':(1,1,1),'黑场':(.66,.65,.62)}
def notes(im,t):
    g=t+384; a=[x for x in SH if x[0]<=t][-1] if t>=0 else (0,0,'黑场','第一幕最后 1 秒','从这里接上'); mu=[x for x in MUS if x[0]<=t][-1] if t>=0 else (0,'',0)
    im=ink(im,mask(lambda d:d.text((60,42),f'0:{g//24:02d}:{g%24:02d}',font=font('P',42),fill=255,anchor='lm')),(1,1,1))
    im=ink(im,mask(lambda d:put(d,290,43,mu[1],'S',30)),RED if mu[2] else (.66,.65,.62))
    b=t%48; x=1330
    for q,w in ((0,12),(12,12),(24,8),(32,8),(40,8)):
        ww=w*11.2-8; ag=b-q; on=ag>=0; hh=40 if 0<=ag<3 else 24; col=(1,1,1) if 0<=ag<3 else RED if 0<=ag<w else (.48,.16,.12) if on else (.17,.17,.16); cv2.rectangle(im,(int(x),int(42-hh/2)),(int(x+ww),int(42+hh/2)),tuple(col[::-1]),-1); x+=w*11.2
    w=wid(a[2],'S',36); im=ink(im,mask(lambda d:put(d,60,102,a[2],'S',36)),SRCCOL[a[2]])
    w2=wid(a[3],'S',36); im=ink(im,mask(lambda d:put(d,60+w+24,102,a[3],'S',36)),(.95,.94,.90))
    return ink(im,mask(lambda d:put(d,60+w+w2+58,102,a[4],'s',32)),(.70,.69,.66))
def tone(im): return np.clip(im,0,1)**1.0
if __name__=='__main__':
    ks=[int(x) for x in sys.argv[2].split(',')]; os.makedirs(B+sys.argv[1],exist_ok=True)
    md=sys.argv[3] if len(sys.argv)>3 else 'pic'
    for k in ks: cv2.imwrite(f'{B}{sys.argv[1]}/{k+24 if md=="note" and len(sys.argv)>4 else k:04d}.jpg',(np.clip(pic(k) if md=='pic' else full(k,md=='note'),0,1)*255).astype(np.uint8),[1,94])
