# 336-359: STOP in red on the glass of the police station door (1984 trailer). He drives through it.
import os,math
from b4 import *
from scipy.spatial import cKDTree
D5=os.path.dirname(os.path.abspath(__file__))+'/'
STATIC=[[(1012,312),(1187,262),(1197,597),(1007,624)],[(1259,242),(1480,181),(1515,550),(1274,583)]]                                            # the four corners of the glass, left and right leaf, while nothing has happened yet
KEYQ={17:STATIC,18:[[(1012,311),(1190,267),(1177,582),(1005,615)],[(1262,240),(1485,180),(1510,549),(1255,567)]],20:[[(990,320),(1175,262),(1140,562),(960,597)],[(1249,245),(1477,187),(1494,525),(1230,550)]],22:[[(975,322),(1167,262),(1110,545),(915,590)],[(1245,252),(1477,184),(1487,505),(1207,500)]]}
def quad(k):                                                                 # corners at film frame k (may lie between two frames)
    K=sorted(KEYQ)
    if k<=17: return F32(STATIC)
    a=max(x for x in K[:-1] if x<=k) if k<22 else 20; b=K[K.index(a)+1]; f=(k-a)/(b-a); return F32(KEYQ[a])*(1-f)+F32(KEYQ[b])*f
TW,TH=600,920
@lru_cache(None)
def paint(side):                                                             # vinyl letters on one pane: slightly worn edges, scratches, pinholes
    f=ImageFont.truetype(D5+'fonts/barlow-condensed-latin-800-normal.woff2',760); s='ST' if side==0 else 'OP'; g=np.random.default_rng(3+side); o=np.zeros((TH,TW),F32); hh=.57*TH; cw=.405*TW
    for i,ch in enumerate(s):
        im=Image.new('L',(1100,1100),0); ImageDraw.Draw(im).text((550,550),ch,font=f,fill=255,anchor='mm'); a=np.asarray(im); ys,xs=np.where(a>128); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; a=cv2.resize(a,(int(cw),int(hh)),interpolation=cv2.INTER_AREA).astype(F32)/255; x=int(TW*(.075+i*.445)); y=int(TH*.215); o[y:y+a.shape[0],x:x+a.shape[1]]=a
    n=cv2.resize(g.random((14,150)).astype(F32),(TW,TH),interpolation=cv2.INTER_CUBIC)*.45+cv2.resize(g.random((9,7)).astype(F32),(TW,TH),interpolation=cv2.INTER_CUBIC)*.35+cv2.resize(g.random((460,300)).astype(F32),(TW,TH),interpolation=cv2.INTER_LINEAR)*.20; e=cv2.GaussianBlur(o,(0,0),2.2); o=np.clip((e-.5+(n-.5)*.16)*3.2+.5,0,1)
    w=np.ones((TH,TW),F32)
    for _ in range(26): x,y=g.integers(0,TW),g.integers(0,TH); a=g.normal(-.9,.5); l=g.integers(20,150); cv2.line(w,(int(x),int(y)),(int(x+math.cos(a)*l),int(y+math.sin(a)*l)),float(.45+.4*g.random()),1,cv2.LINE_AA)
    for _ in range(60): cv2.circle(w,(int(g.integers(0,TW)),int(g.integers(0,TH))),int(g.integers(1,4)),float(.3+.5*g.random()),-1,cv2.LINE_AA)
    return o*w,np.clip(.86+(n-.5)*.42,0,1.2)
@lru_cache(None)
def oldmask():                                                               # the lettering that was on the glass, found from the frames in which nothing moves
    m=np.stack([src('door',k)[...,:].max(2) for k in range(0,17,2)]).min(0); d=m-cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((13,13),np.uint8)); r=np.zeros(m.shape,np.uint8); cv2.fillPoly(r,[np.int32([(1284,352),(1420,298),(1496,322),(1496,418),(1284,458)]),np.int32([(1016,400),(1110,370),(1188,392),(1188,472),(1016,506)])],1); return cv2.dilate(((d>.030)&(r>0)).astype(np.uint8),np.ones((5,5),np.uint8))
def plate(k):                                                                # film frame k without the old lettering
    k=int(round(k)); im=src('door',k)
    if k>21: return im
    m=oldmask()
    if k>17:
        q=quad(k); o=np.zeros_like(m)
        for i in (0,1): b=np.zeros_like(m); cv2.fillConvexPoly(b,np.int32(np.round(F32(STATIC[i]))),1); o|=cv2.warpPerspective(m*b,cv2.getPerspectiveTransform(F32(STATIC[i]),F32(q[i])),(1920,1080),flags=cv2.INTER_NEAREST)
        m=cv2.dilate(o,np.ones((5,5),np.uint8))
    y0,y1,x0,x1=230,530,960,1540; c=cv2.inpaint(np.uint8(np.clip(im[y0:y1,x0:x1],0,1)*255),m[y0:y1,x0:x1],5,cv2.INPAINT_TELEA).astype(F32)/255; im=im.copy(); mm=cv2.GaussianBlur(m[y0:y1,x0:x1].astype(F32),(0,0),1.)[...,None]; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-mm)+c*mm; return im
def view(t):                                                                 # crop: scale and upper left corner
    s=mix(1.98,2.26,io(lin(t,334,349))); s*=1+.002*max(0,t-349); cx,cy=1262,mix(414,404,lin(t,336,348)); return s,cx-960/s,cy-401/s
def frame(k,v): s,x0,y0=v; im=plate(k); im=cv2.warpAffine(im,F32([[s,0,-x0*s],[0,s,-y0*s]]),(W,VH),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE); im=np.clip(im,0,1); return im**.86*1.10
def pane(tex,q,v,soft=0): s,x0,y0=v; q=(F32(q)-F32([x0,y0]))*s; o=cv2.warpPerspective(tex,cv2.getPerspectiveTransform(F32([(0,0),(TW,0),(TW,TH),(0,TH)]),F32(q)),(W,VH),flags=cv2.INTER_AREA); return o
AMB=F32((.040,.034,.47)); THR=F32((.050,.150,1.20))                              # painted red in the light of the room; red with the car's lights behind it
@lru_cache(None)
def smear():                                                                 # the glass is not clean: what the wiper left, seen only where light comes through
    g=np.random.default_rng(8); a=cv2.resize(g.random((10,34)).astype(F32),(W+400,VH+400),interpolation=cv2.INTER_CUBIC)*.5+cv2.resize(g.random((26,240)).astype(F32),(W+400,VH+400),interpolation=cv2.INTER_CUBIC)*.5; M=cv2.getRotationMatrix2D((W/2+200,VH/2+200),-24,1.15); a=cv2.warpAffine(a,M,(W+400,VH+400),borderMode=cv2.BORDER_REFLECT)[200:200+VH,200:200+W]; return np.clip((a-.30)*1.9,.12,1.25)
def lights(t,v):                                                             # two headlamps come nearer behind the glass: (what is seen of them, how strongly they shine through the letters)
    e=lin(t,335,347.5); s,x0,y0=v; z=math.exp(mix(0,math.log(4.6),e**1.6)); cx=(mix(1386,1318,e)-x0)*s; cy=(mix(420,486,e)-y0)*s; yy,xx=np.mgrid[0:VH,0:W].astype(F32); o=0; k=0
    for sg in (-1,1):
        r2=(xx-cx-sg*25*z*s)**2+((yy-cy+sg*5*z*s))**2; R_=6.*z*s; r=np.sqrt(r2); o=o+np.clip((R_-r)/(R_*.22)+.5,0,1)*1.3+np.exp(-r2/(2*(R_*1.9)**2))*.50+(np.exp(-r2/(2*(R_*4.6)**2))*.30)*smear(); k=k+np.exp(-r2/(2*(R_*2.1)**2))*1.1+np.exp(-r2/(2*(R_*5.5)**2))*.42
    st=np.exp(-((yy-cy)/(3.2*s))**2)*np.exp(-np.abs(xx-cx)/(110*s*(.4+e)))*.34; g=mix(.60,1.05,e); return (o+st)*g,np.clip(k*g,0,1.6)
def glazed(t,k,v,light=1.):                                                  # the door with the word on it
    im=frame(k,v); q=quad(k); one=np.ones((TH,TW),F32); G_=np.zeros((VH,W),F32); A=G_.copy(); T=G_.copy()
    for i in (0,1): a,n=paint(i); G_=np.maximum(G_,pane(one,q[i],v)); A=A+pane(a,q[i],v); T=T+pane(a*n,q[i],v)
    A=cv2.GaussianBlur(np.clip(A,0,1),(0,0),1.65); T=cv2.GaussianBlur(T,(0,0),1.65); O_,K_=lights(t,v); O_=O_*light*G_; K_=K_*light*G_; b=cv2.GaussianBlur(im.mean(2),(0,0),5.); im=im+O_[...,None]*F32((1.,.93,.80))
    yy=np.linspace(1.12,.80,VH,dtype=F32)[:,None]; tn=np.clip(T/np.maximum(A,1e-3),0,1.3); thr=K_*.95+np.clip(b-.10,0,1)*.62; ink_=AMB*(tn*yy)[...,None]+THR*(thr*(.45+.55*tn))[...,None]+(np.clip(thr-.75,0,1)*.55)[...,None]*F32((.45,.70,.25)); ed=np.clip(cv2.GaussianBlur(A,(0,0),3.)-A,0,1)*A*thr*1.4
    return im*(1-A[...,None])+ink_*A[...,None]+ed[...,None]*F32((.3,.5,1.)),A,G_,O_
def approach(t):                                                             # 336-347: film at normal speed, the word lights up from behind
    q=t-336; v=view(t); im,A,G_,L_=glazed(t,6+q,v); bl=blur(np.repeat((L_)[...,None],3,2)*F32((1.,.92,.80))+(im*A[...,None])*.55,46,6); im=im+bl*(.14+.22*lin(t,336,347)); sh=mix(.6,4.5,lin(t,338,347)**2); im=cv2.warpAffine(im,F32([[1,0,(rnd(t*3.3)-.5)*sh],[0,1,(rnd(t*7.1)-.5)*sh]]),(W,VH),borderMode=cv2.BORDER_REPLICATE)
    return hit(grain(im,t,.013),t,336,.16,7,26,.009,ex=.34)
# ---------- the glass goes
IMP=(1236,590)                                                               # where the bumper meets the door, film coordinates
@lru_cache(None)
def splinters():
    v=view(348); s,x0,y0=v; o,A,G_,_=glazed(348,18,v,0.); g=np.random.default_rng(12); ip=np.array([(IMP[0]-x0)*s,(IMP[1]-y0)*s]); n=58; a=np.linspace(-math.pi-.12,.12,n+1)+g.normal(0,.016,n+1); B=np.array([0,60,130,215,320,450,600,780,990,1250,1600.]); Rr=B[None]*(1+g.normal(0,.075,(n+1,len(B)))); lab=np.full((VH,W),-1,np.int32); c=0
    P=lambda j,i:(ip[0]+math.cos(a[j])*Rr[j,i],ip[1]+math.sin(a[j])*Rr[j,i]); fill=lambda p,c:cv2.fillPoly(lab,[np.int32(np.round(np.array(p)*16))],int(c),lineType=cv2.LINE_8,shift=4)
    for j in range(n):
        i=0
        while i<len(B)-1:
            e_=i+(2 if g.random()<.42 and i<len(B)-2 else 1); q0=[P(j,i),P(j+1,i),P(j+1,e_),P(j,e_)]
            if g.random()<.5 and i>1:
                d_=g.random()<.5
                for tri in (((0,1,2),(0,2,3)) if d_ else ((0,1,3),(1,2,3))): fill([q0[x] for x in tri],c); c+=1
            else: fill(q0,c); c+=1
            i=e_
    q=quad(18); half=np.zeros((VH,W),np.int32)
    for i in (0,1): m=pane(np.ones((TH,TW),F32),q[i],v)>.5; half[m]=i+1
    lab=lab*2+half-1; lab[half==0]=-1; S_=[]; red=A
    for k in np.unique(lab):
        if k<0: continue
        c=(lab==k).astype(np.uint8); nn,LL,SS,_=cv2.connectedComponentsWithStats(c)
        for j in range(1,nn):
            if SS[j,4]<90: continue
            X,Y,w_,h_=SS[j,:4]; X0,Y0,X1,Y1=max(0,X-6),max(0,Y-6),min(W,X+w_+6),min(VH,Y+h_+6); m=(LL[Y0:Y1,X0:X1]==j).astype(F32); ys,xs=np.where(m>0); m2=cv2.GaussianBlur(m,(0,0),.7); m=np.clip((m2-.5)*2.2+.5,0,1); inn_=np.clip((cv2.GaussianBlur(m,(0,0),1.3)-.80)*4+.5,0,1); ce=np.array([xs.mean()+X0,ys.mean()+Y0]); d=ce-ip; q_=np.linalg.norm(d)+1; ax=g.normal(0,1,3); ax[2]*=.6; ax/=np.linalg.norm(ax)
            gx,gy=cv2.Sobel(m2,cv2.CV_32F,1,0,ksize=3),cv2.Sobel(m2,cv2.CV_32F,0,1,ksize=3); la_=g.normal(-2.2,.9); bv=np.clip(-(gx*math.cos(la_)+gy*math.sin(la_))/(np.sqrt(gx*gx+gy*gy).max()+1e-6),0,1)**1.6; S_.append(dict(b=(Y0,Y1,X0,X1),m=m,e=np.clip(m-inn_,0,1)*bv.astype(F32),bend=g.normal(0,8,2),r=red[Y0:Y1,X0:X1],c=ce,d=d/q_,q=q_,v=17+9800/(q_+240)*(.45+.95*g.random()),z=22+125*g.random()**1.6,w=(.05+.30*g.random()**1.5)*(1 if g.random()>.5 else -1),ax=ax,g=g.random(),t0=min(1.7,q_/520.)*(.6+.5*g.random())))
    return S_,lab,A,G_
def cracks(lab):
    e=np.zeros((VH,W),F32); d=(lab[1:]!=lab[:-1]); e[1:][d]=1; d=(lab[:,1:]!=lab[:,:-1]); e[:,1:][d]=1; e[lab<0]=0; return cv2.GaussianBlur(e,(0,0),.75)*1.35
def shade(ang,k,cx,cy,sz): return lambda y0,y1,x0,x1:np.clip(1+k*(((np.arange(x0,x1,dtype=F32)[None]-cx)*math.cos(ang)+(np.arange(y0,y1,dtype=F32)[:,None]-cy)*math.sin(ang))/sz),.35,1.7)[...,None]
def rot(ax,a): x,y,z=ax; K_=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)+math.sin(a)*K_+(1-math.cos(a))*K_@K_
FO=1500.
def streak(L,dx,dy):                                                         # short line kernel: closes the gaps between the moments of one exposure
    n=int(L)|1; k=np.zeros((n,n),F32); c=n//2; q=math.hypot(dx,dy)+1e-6; cv2.line(k,(int(round(c-dx/q*c)),int(round(c-dy/q*c))),(int(round(c+dx/q*c)),int(round(c+dy/q*c))),1.,1,cv2.LINE_AA); return k/k.sum()
def fly(im,p,shut=.50):                                                      # p: frames since the bumper touched the door
    S_,*_=splinters(); bg=im.copy(); C=np.zeros((VH,W,3),F32); Al=np.zeros((VH,W),F32); H_=np.array([.35,-.45,.82]); H_/=np.linalg.norm(H_)
    def place(s,u):
        y0,y1,x0,x1=s['b']; u=max(0.,u); drag=(1-.955**u)/.046; R_=rot(s['ax'],s['w']*u); P=np.array([s['c'][0]-960+s['d'][0]*s['v']*drag-13.*u,s['c'][1]-401+s['d'][1]*s['v']*drag*.9-5.*u+.8*u*u,s['z']*u]); co=np.array([[x0-s['c'][0],y0-s['c'][1],0],[x1-s['c'][0],y0-s['c'][1],0],[x1-s['c'][0],y1-s['c'][1],0],[x0-s['c'][0],y1-s['c'][1],0]],float)@R_.T+P
        if co[:,2].max()>FO*.86: return None
        k=FO/(FO-co[:,2]); return F32(np.c_[960+co[:,0]*k,401+co[:,1]*k]),R_[:,2],P[2]
    for s in sorted(S_,key=lambda s:s['z']):
        y0,y1,x0,x1=s['b']; h,w=y1-y0,x1-x0; a,b=place(s,p-shut/2-s['t0']),place(s,p+shut/2-s['t0'])
        if a is None or b is None: continue
        mv=b[0].mean(0)-a[0].mean(0); far=float(np.linalg.norm(b[0]-a[0],axis=1).max()); sub=int(np.clip(far/7,3,11)); Ps=[a]+[place(s,p+shut*(i/(sub-1)-.5)-s['t0']) for i in range(1,sub-1)]+[b]
        if any(x is None for x in Ps): continue
        allp=np.concatenate([x[0] for x in Ps]); X0,Y0=np.floor(allp.min(0)-6).astype(int); X1,Y1=np.ceil(allp.max(0)+6).astype(int); X0,Y0,X1,Y1=max(0,X0),max(0,Y0),min(W,X1),min(VH,Y1)
        if X1-X0<3 or Y1-Y0<3: continue
        sz=(X1-X0,Y1-Y0); r=np.zeros(sz[::-1],F32); m=r.copy(); e=r.copy(); c0=F32([(0,0),(w,0),(w,h),(0,h)])
        for q,nr,z in Ps: M=cv2.getPerspectiveTransform(c0,q-F32([X0,Y0])); m+=cv2.warpPerspective(s['m'],M,sz,flags=cv2.INTER_LINEAR); r+=cv2.warpPerspective(s['r']*s['m'],M,sz,flags=cv2.INTER_LINEAR); e+=cv2.warpPerspective(s['e'],M,sz,flags=cv2.INTER_LINEAR)
        m/=sub; r/=sub; e/=sub; st=far/sub
        if st>2.2: k=streak(st*1.25,*mv); m,r,e=[cv2.filter2D(x,-1,k) for x in (m,r,e)]
        nr=Ps[sub//2][1]; nz=abs(nr[2]); qc=Ps[sub//2][0]; s['sh']=shade(s['g']*40,.45,*qc.mean(0),max(30.,float(np.ptp(qc,axis=0).max()))/2); sp=max(0.,abs(float(nr@H_)))**30*s['g']; cl=np.clip(m-r,0,1); la=.20+1.02*nz*(.18+.82*s['g'])
        ox,oy=[int(np.clip(v,-24,24)) for v in s['bend']]; Yb=np.clip(np.arange(Y0,Y1)+oy,0,VH-1); Xb=np.clip(np.arange(X0,X1)+ox,0,W-1); back=bg[Yb][:,Xb]                    # what a clear piece shows: the picture behind it, moved aside
        c=r[...,None]*((AMB*1.5+THR*.20)*la+F32((.28,.30,.50))*sp)*s['sh'](Y0,Y1,X0,X1)+cl[...,None]*(back*.90+F32((.034,.030,.024))+F32((.85,.80,.72))*sp*.55)+e[...,None]*(r[...,None]*F32((.10,.12,.55))+(1-np.clip(r,0,1))[...,None]*F32((.80,.76,.66)))*(.30+1.0*s['g'])
        aa=np.clip(m*.98,0,1); zb=Ps[sub//2][2]/FO*5.5
        if zb>.8: c=cv2.GaussianBlur(c,(0,0),zb); aa=cv2.GaussianBlur(aa,(0,0),zb)
        sl=(slice(Y0,Y1),slice(X0,X1)); C[sl]=C[sl]*(1-aa[...,None])+c; Al[sl]=1-(1-Al[sl])*(1-aa)
    return im*(1-Al[...,None])+C
@lru_cache(None)
def bits():
    g=np.random.default_rng(31); n=900; _,lab,A,G_=splinters(); ys,xs=np.where(lab>=0); k=g.integers(0,len(ys),n); x,y=xs[k].astype(float),ys[k].astype(float); v=view(348); ip=np.array([(IMP[0]-v[1])*v[0],(IMP[1]-v[2])*v[0]]); d=np.c_[x,y]-ip; q=np.linalg.norm(d,axis=1)+1; sp=(14+15000/(q+260))*(.35+1.3*g.random(n)); a=g.normal(0,.5,n); d=d/q[:,None]; vx=(d[:,0]*np.cos(a)-d[:,1]*np.sin(a))*sp-14; vy=(d[:,0]*np.sin(a)+d[:,1]*np.cos(a))*sp-6
    return np.c_[x,y,vx,vy,20+150*g.random(n)**2,.5+2.6*g.random(n)**3,g.random(n)*6.3,.3+1.4*g.random(n),A[y.astype(int),x.astype(int)],np.minimum(1.6,q/520.)*(.5+.6*g.random(n))]
def crumbs(im,p):                                                            # a thousand crumbs of glass, each a short streak, flashing as it turns
    if p<=0: return im
    m=np.zeros((VH,W,3),F32)
    for x,y,vx,vy,vz,r,ph,om,red,t0 in bits():
        o=[]
        for u in (p-.28-t0,p+.28-t0):
            u=max(u,0.); dg=(1-.955**u)/.046; X=x-960+vx*dg; Y=y-401+vy*dg+.8*u*u; Z=vz*u; k=FO/max(FO-Z,150.); o.append((960+X*k,401+Y*k,k))
        if p-t0<=0 or not (-50<o[1][0]<W+50 and -50<o[1][1]<VH+50): continue
        L_=.10+1.1*max(0.,math.cos(ph+om*p*2.2))**9; c=F32((.10,.09,.85)) if red>.5 else F32((1.,.95,.85)); cv2.line(m,(int(o[0][0]*16),int(o[0][1]*16)),(int(o[1][0]*16),int(o[1][1]*16)),tuple(float(z) for z in c*L_*.85),max(1,int(round(r*o[1][2]*.8))),cv2.LINE_AA,4)
    return im+cv2.GaussianBlur(m,(0,0),.9)+blur(m,9,2)*.35
def crash(t):                                                                # 348-359
    q=t-348; k=[18,19,21,23,25,27,29,30,32,33,35,37][q]; v=view(t); p=[.0,.9,2.0,3.2,4.4,5.6,6.8,8.0,9.2,10.4,11.6,12.8][q]; s,x0,y0=v; ip=((IMP[0]-x0)*s,(IMP[1]-y0)*s)
    if q==0:
        im,A,G_,_=glazed(347.4,18,v,1.); _,lab,*_=splinters(); im=im+(cracks(lab)*(.30+.6*cv2.GaussianBlur(im.mean(2),(0,0),9)))[...,None]*F32((1.,.98,.95))
    else: im=fly(frame(k,v)*1.12,p)
    if q<3: im=im+[.34,.20,.07][q]*np.exp(-(((np.mgrid[0:VH,0:W].astype(F32)-np.array([ip[1]-70,ip[0]],F32)[:,None,None])**2).sum(0))/(2*330**2))[...,None]*F32((1.,.95,.85))
    im=crumbs(im,p)
    return hit(grain(im,t,.012),t,348,.13,9,38,.010,ex=.30)
def door(t): return approach(t) if t<348 else crash(t)
