# act two, version 2: the code goes in, the gate shuts, the sentence closes with it
from b2 import *
import b2
sys.path.insert(0,B+'门'); import grade as G
from gaps import gap_hall,gap_close,push
from crt import inside
RD=B+'门/out/'; SEAM=1058; FP=1745.5
@lru_cache(10)
def ren(n):
    a=np.load(RD+n+'.npy').astype(F32)[...,[2,1,0,3]]
    if a.shape[1]!=W: a=cv2.resize(a,(W,VH),interpolation=cv2.INTER_CUBIC)
    return np.maximum(a[...,:3],0),np.clip(a[...,3:],0,1)
LUM=F32([.09,.62,.29])
def develop(X,exp,seed,star=0.,bloom=.5,grain=.011,vig=True):          # scene light -> the film's own steel colours, bloom, grain
    y=X@LUM*exp; g=G.film(X,exp); return G.finish(g,y,bloom=bloom,star=G.glints(y,2.6,3,44)*star if star>0 else None,seed=seed,grain=grain)
# ---------- the sentence on the doors: every character has its own switch
S_L,S_R='从下一代 Opus 模型开始','我们将拦截预训练研究'
@lru_cache(None)
def toks(side):
    s=S_L if side=='L' else S_R; S=200; pad=40; ls=.05; CJ=ImageFont.truetype(FT+'noto-sans-sc-chinese-simplified-900-normal.woff2',S); LA=ImageFont.truetype(INTER,int(S*1.05)); x=pad; r=[]
    for ch in s:
        if ch==' ': x+=.17*S; continue
        a=ord(ch)<127; w=(LA if a else CJ).getlength(ch)
        if a and r and r[-1][2]: r[-1][1]=x+w
        else: r.append([x,x+w,a])
        x+=w+(ls*.3 if a else ls)*S
    w_=int(x-ls*S+pad); k=.56/200; x0=-.17-w_*k+pad*k if side=='L' else .17-pad*k; return [(x0+a*k,x0+b*k) for a,b,_ in r]
def gmap(side,g,u,cx):                                                  # gains of the characters -> gain for every column; u px per unit, cx the seam
    T=toks(side); e=[(T[k][1]+T[k+1][0])/2 for k in range(len(T)-1)]; xs=cx+np.array([-99]+e+[99])*u; m=np.zeros(W,F32); X=np.arange(W)
    for k in range(len(T)): m[(X>=xs[k])&(X<xs[k+1])]=g[k]
    return cv2.GaussianBlur(m[None],(0,0),1.6)[0]
A9,A10=9,10
def seq(*q): return q
HALLFX={194:(4,0,1.3),195:(4,0,.22),197:(4,0,1.2),198:(4,0,1.),200:(4,0,1.15),201:(5,0,1.),202:(5,0,.30),203:(4,0,1.),
 217:(4,0,1.2),218:(4,0,.18),219:(5,0,1.15),220:(7,0,1.),221:(5,0,.45),222:(9,0,1.05),223:(9,0,.9),
 232:(4,0,.35),234:(9,0,1.25),235:(9,0,.28),236:(9,3,1.),237:(9,0,1.05),238:(9,3,1.),239:(9,3,.8)}
TEAR={198:(16,1),220:(-12,2),237:(20,3),243:(14,4),258:(-18,5),269:(16,6),277:(-22,7),284:(26,8),291:(0,9),304:(-20,10),305:(12,11)}
def lamp(t):                                                            # brightness of each character, left and right half
    n,m,v=0,0,0.
    if t<240: n,m,v=HALLFX.get(t,(0,0,0.))
    elif t<288:
        a,k=[(a,k) for a,k in ((240,3),(252,5),(264,8),(272,10),(280,10)) if t>=a][-1]; old={240:0,252:3,264:5,272:8,280:10}[a]; q=t-a; v=[.15,1.3,.10,1.25,1.,.5][q] if q<6 else 1.; n=9; m=old if q in(1,7) else k
        if t>=282: v={282:1.,283:.2,284:1.2,285:.15,286:1.3,287:.0}[t]
    elif t<312:
        q=t-288; v={0:0,1:0,2:1.75,3:.08,4:.08,5:1.3,6:.30,7:1.15}.get(q,1.); n,m=9,10
    L=[v*(1 if k<n else 0) for k in range(9)]; R_=[v*(1 if k<m else 0) for k in range(10)]
    if v>.6:
        nz=lambda k:(1+.07*(rnd(t*1.9+k*7.7)-.5))
        L=[x*nz(k)*(.12 if t<296 and rnd(t*3.7+k*11.3)<.07 else 1) for k,x in enumerate(L)]; R_=[x*nz(k+20)*(.12 if t<296 and rnd(t*5.3+k*13.1)<.07 else 1) for k,x in enumerate(R_)]
        for a,f in ((300,.1),(301,1.25),(302,.12),(303,1.)):
            if t==a: R_[3]*=f; R_[4]*=f
    return L,R_
def textlight(view,t,g,p=0.):
    L,R_=lamp(t)
    if max(L+R_)<=0: return None
    if view=='close': T=ren('ctext')[0]; u,cx,sh=100.,SEAM,g/2
    else: T=ren('htext')[0]; u,cx,sh=FP/24,960,g/200*FP/24
    o=np.zeros_like(T); im1=T*gmap('L',L,u,cx)[None,:,None]; im1[:,cx:]=0; im2=T*gmap('R',R_,u,cx)[None,:,None]; im2[:,:cx]=0; z=24/(24-p) if view!='close' else 1.
    for im,s in ((im1,-sh),(im2,sh)): o+=cv2.warpAffine(im,F32([[z,0,cx+s*z-cx*z],[0,z,401-401*z]]),(W,VH),flags=cv2.INTER_LINEAR)
    if view!='close': J=10.6*FP/(24-p-1.55); X=np.abs(np.arange(W)-960); o*=np.clip((J-X)/4,0,1)[None,:,None].astype(F32)
    if t in TEAR:                                                       # one frame of torn signal
        d,sd=TEAR[t]; r=np.random.default_rng(sd); y0,y1=(618,722) if view=='close' else (430,560); y=y0; q=o.copy()
        while y<y1: h=int(r.integers(7,22)); q[y:y+h]=np.roll(o[y:y+h],int(d*r.normal(0,1.3)),1); y+=h
        o=np.dstack([np.roll(q[...,0],5,1),q[...,1],np.roll(q[...,2],-5,1)])
    return o
# ---------- a person in front of the gate
@lru_cache(4)
def manmask(fx,fy,h): o=person(np.ones((VH,W,3),F32),fx,fy,h,refl=False)[...,1]; return np.clip(1-(o-.016)/(1-.016),0,1)
def man(im,p,light=1.):
    k=FP/(17.6-p); fx,fy,h=960+.19*k,401+3.15*k,188*17.6/(17.6-p); m=manmask(round(fx,1),round(fy,1),round(h,1)); e=np.clip(m-cv2.erode(m,np.ones((3,3))),0,1); e=e*.75+cv2.GaussianBlur(e,(0,0),1.2)*.5
    im=im*(1-m[...,None])+F32((.030,.016,.013))*m[...,None]+(e*light)[...,None]*F32((.62,.52,.44))*.55
    r=np.zeros_like(m); f=int(fy); n=min(VH-f,int(h)); r[f:f+n]=m[f-n:f][::-1]; r=cv2.GaussianBlur(r,(0,0),2.5)*np.linspace(.8,.35,VH,dtype=F32)[:,None]; return im*(1-r[...,None]*.8)
# ---------- the code pours into the gate
@lru_cache(None)
def cells(): return [(979+i*34.,251+j*34.,lev(i,j),math.hypot(979+i*34-960,(251+j*34-401)*1.4),rnd(i*5.1+j*2.7+9),rnd(i*1.7-j*3.9+4),rnd(i*9.1+j*6.3)) for i in range(-29,29) for j in range(-7,11)]
@lru_cache(None)
def parts():
    g=np.random.default_rng(8); r=[]
    for k in range(1150): r.append(((g.random()-.5)*15,max(-4.0,-1.0+(g.random()-.5)*7.6),g.random(),int(g.integers(0,4)),g.random(),g.random(),g.random(),g.random()<.30))
    return r
def quad(X,Y,Z,hx,hy,a,b,c,cam):
    ca,sa,cb,sb,cc,sc=math.cos(a),math.sin(a),math.cos(b),math.sin(b),math.cos(c),math.sin(c); q=[]
    for x,y in ((-hx,-hy),(hx,-hy),(hx,hy),(-hx,hy)):
        x1,y1=x*cc-y*sc,x*sc+y*cc; z1=y1*sa; y1*=ca; x2=x1*cb+z1*sb; z2=-x1*sb+z1*cb; s=FP/max(.35,cam-(Z+z2)); q.append((960+(X+x2)*s,401-(Y+y1+1.2)*s))
    return np.array(q),abs(ca*cb)
Z0=5.; KW=FP/(24-Z0)                                                      # the wall of squares stands behind the person, 5 units in front of the gate
def cellat(c,q):
    px,py,l,d,r1,r2,r3=c; s=q-(.1+4.4*(d/1100)**.9+r1*.8); X0,Y0=(px-960)/KW,-(py-401)/KW-1.2
    if s<=0: return Z0,X0,Y0,0.,0.,0.,s
    k=inn(lin(s,0,4.0),1.7); z=mix(Z0,.7,k) if s<4 else .7-(4.2*(s-4)+1.7*(s-4)**2)
    return z,mix(X0,3.5*math.tanh(X0/6.)+(r2-.5)*.7,k),mix(Y0,-.9+2.5*math.tanh((Y0+1.)/2.6),k),(r1-.5)*s*1.3,(r2-.5)*s*1.5,(r3-.5)*s*1.1,s
def partat(c,s):
    X0,Y0,u,l,r1,r2,r3,pg=c; z=8.6-(.85*s+.36*s*s); k=io(lin(8.6-z,0,8.0)); return z,mix(X0*.8,3.5*math.tanh(X0/4.4)+(r2-.5)*.8,k),mix(Y0,-.9+2.4*math.tanh((Y0+1.)/2.2),k),(r1-.5)*(s+3)*.95,(r2-.5)*(s+3)*.9,(r3-.5)*(s+3)*.7,s
def flow(t,cam,g,N=20):
    """layers from far to near (inside the gate / before it / in front of the person) and the floor reflection, each colour + coverage, through an open shutter"""
    L=[np.zeros((VH,W,4),F32) for _ in range(4)]; tmp=[np.zeros((VH,W,4),F32) for _ in range(4)]; P_=15.
    for o in (np.arange(N)+.5)/N-.5:
        o=o*.68; it=[]; used=[False]*4
        if t<60:
            for c in cells():
                q=cellat(c,t-48+o)
                if q[0]>-75: it.append((q,c[2],0,1.))
        else:
            for c in parts():
                s_=((t-72)+c[2]*P_)%P_+o; q=partat(c,max(0,s_))
                if q[0]>-75: it.append((q,c[3],c[7],lin(s_,.2,2.2)))
        it.sort(key=lambda a:a[0][0])
        for (z,X,Y,a,b,c,s_),l,pg,vis in it:
            if cam-z<1.2 or vis<=0: continue
            h=(.185,.25) if pg else (14/KW,14/KW) if t<60 else (.10,.10); q,nz=quad(X,Y,z,*h,a,b,c,cam)
            if q[:,0].max()<0 or q[:,0].min()>W: continue
            f=math.exp(-max(0,-z-3)/20.); mv=lin(s_,0,2.5); base=np.array((.97,.95,.90)) if pg else GR[l]*(1.+.5*mv)+.02*mv; v=((.62+.38*nz)*f if s_>0 else 1.)*vis; col=tuple(float(x)*v for x in base)+(vis,)
            w=0 if z<-.3 else 1 if z<6.4 else 2; used[w]=True
            if q[:,1].min()<VH and q[:,1].max()>0:
                cv2.fillPoly(tmp[w],[np.round(q*16).astype(np.int32)],col,cv2.LINE_AA,4)
                if pg and np.linalg.norm(q[3]-q[0])>26:                 # lines of print on the page
                    for m_ in (.18,.30,.42,.54,.66,.78):
                        A_=q[0]*(1-m_)+q[3]*m_; B_=q[1]*(1-m_)+q[2]*m_; p0=A_*.86+B_*.14; p1=A_*.14+B_*.86; cv2.line(tmp[w],tuple(np.round(p0*16).astype(int).tolist()),tuple(np.round(p1*16).astype(int).tolist()),tuple(x*.62 for x in col[:3])+(vis,),max(1,int(np.linalg.norm(q[3]-q[0])*.035)),cv2.LINE_AA,4)
            if z<9:
                q2=quad(X,2*-4.35-Y,z,*h,-a,b,-c,cam)[0]
                if q2[:,1].min()<VH: cv2.fillPoly(tmp[3],[np.round(q2*16).astype(np.int32)],col,cv2.LINE_AA,4); used[3]=True
        for a_,b_,u_ in zip(L,tmp,used):
            if u_: a_+=b_*(1/N); b_[:]=0
    e=g/200*FP/cam; X=np.abs(np.arange(W)-960.); L[0]*=np.clip((e-X)/2,0,1)[None,:,None].astype(F32); return L
def feed(t):
    a=t<60; p=0. if a else 7.5; cam=24-p; base=develop(ren('feedA' if a else 'feedB')[0],1.15,t,bloom=.45); F_,M,N_,R_=flow(t,cam,900)
    over=lambda im,l:im*(1-np.clip(l[...,3:],0,1))+l[...,:3]
    yf=int(401+3.15*FP/(cam+1.1)); r=cv2.GaussianBlur(R_,(0,0),sigmaX=3.,sigmaY=11); r[:yf]=0; im=base*(1-.35*np.clip(r[...,3:],0,1))+r[...,:3]*.42
    im=over(over(im,F_),M); lit=(F_+M+N_)[...,:3]; s1=blur(lit,20,4); s2=blur(lit,110,10); im=im+s1*.20+s2*(.10+.8*base)
    if a: im=man(im,p,1.)
    im=over(im,N_); z=1+(.004*(t-48) if a else .010*(t-72)); return hit(im,t,48 if a else 72,.0 if a else .05,0 if a else 6,9,.0 if a else .004,ex=0,base=z)
# ---------- gate, seen from outside
def lean(X,v,edge,cx):                                                  # shutter smear of the two leaves
    n=int(round(abs(v)*.55))
    if n<3: return X
    k=np.ones((1,n|1),F32)/(n|1); Q=cv2.filter2D(X,-1,k,borderType=cv2.BORDER_REPLICATE).reshape(X.shape); xx=np.abs(np.arange(W)-cx); m=np.clip((xx-(edge-n*.6))/2,0,1)[None,:,None].astype(F32); return Q*m+X*(1-m)
def gate(t):
    g,p=gap_hall(t),push(t); X=ren(f'h{t}')[0]; u=FP/(24-p)/200; X=lean(X,(gap_hall(t+.5)-gap_hall(t-.5))*u,g*u,960); T=textlight('hall',t,g,p); X=X if T is None else X+T
    im=man(develop(X,1.15,t,bloom=.5),p,1.); a=192 if t<204 else 216 if t<224 else 232; return hit(im,t,a,.045 if a>192 else .07,6,12,.004,cx=960,ex=.10)
def close(t):
    g=gap_close(t); X,A=ren(f'k{round(g)}'); v=(gap_close(t+.5)-gap_close(t-.5))/2; X=lean(X,v,g/2,SEAM); A=lean(A,v,g/2,SEAM) if A.ndim==3 and abs(v)>=6 else A; A=A if A.ndim==3 else A[...,None]
    T=textlight('close',t,g); X=X*.70; X=X if T is None else X+T; D=develop(X,1.0,t,bloom=.5); bg=film('face',t-240,1.45,149,177)*1.05; xx=np.arange(W); d=np.clip(np.minimum(xx-(SEAM-g/2),(SEAM+g/2)-xx),0,None); bg=bg*(1-.80*np.exp(-d/(8+.10*g)))[None,:,None].astype(F32)
    im=D*A+bg*(1-A)
    if t>=284: q=lin(t,283,287); s=np.exp(-np.clip(np.abs(xx-SEAM)-g/2,0,None)/120.)[None,:,None].astype(F32); im=im+D*A*s*F32((.05,.08,1.3))*q
    a=[x for x in (240,252,264,272,280) if t>=x][-1]; return hit(im,t,a,.03 if a==240 else .012,5,9 if a>240 else 6,.002,cx=SEAM,ex=0)
def shut(t):
    q=t-288; b=lin(q,0,23)*2; A,Bv,Cv=(ren(f'shut{k}')[0] for k in (0,1,2)); X=A*(1-b)+Bv*b if b<=1 else Bv*(2-b)+Cv*(b-1); X=X*(.80+.55*dec(q,0,8,1.6)); T=textlight('close',t,0); X=X if T is None else X+T
    im=develop(X,1.02,t,star=.35+.65*math.exp(-((q-9)/5.)**2),bloom=.55); return hit(dust(im,q),t,288,.08,8,24,.006,cx=SEAM,ex=.16,base=1+.0011*q)
def slash3(t):
    k=1.15 if t==384 else .35 if t==385 else 1.+.35*dec(t,386,8); base=develop(ren('shut1')[0]*.34,1.0,t,bloom=.3); s=np.clip(ren('cred')[0].mean(2)/3.,0,1.4); core=blur(np.minimum(s,1),2.2); g=blur(s,12,2)*1.0+blur(s,46,6)*1.1+blur(s,140,12)*1.25; col=F32((.05,.07,1.)); s=np.minimum(s,1)[...,None]
    im=base*(1-.8*s*min(1,k))+(s*F32((.16,.20,1.))*1.05+core[...,None]*F32((.10,.10,.35))*.5+g[...,None]*col*.62)*k+g[...,None]*base*F32((.1,.15,1.9))*k
    z=math.exp(mix(0,math.log(26),inn(lin(t,392,407),2.4))); cx,cy=1198,309; m_=lin(t,392,404); im=post(im,z,cx,cy,dx=(960-cx)*0*m_); im=zoomblur(im,cx,cy,.10*lin(t,398,407))*mix(1,.42,lin(t,395,404)); m=inn(lin(t,398,407),1.2); im=im*(1-m)+redfield()*m; return hit(im,t,384,.05,6,14,.004,ex=0)
# ---------- 1947: the knife comes down on the books
BK=[24,25,27,29,30,32,34,35,37,39,40,42]
def book(t):
    im=film('book',BK[t-60],3.0,0,158); im=blur(im,.8); y=im.mean(2); c=np.clip((y-.05)/.80,0,1)**1.05; X=np.dstack([c*1.42]*3)**1.32; g=G.film(X.astype(F32),1.0); im=g*.76+np.dstack([c*.98,c*.97,c])*.18; return G.finish(im.astype(F32),None,seed=t,grain=.014,soft=.6)
def scan(t):
    k=8+(t-80)*2.5 if t<88 else 28+(t-88); a,b=film('scan',int(k),1.352,250,62),film('scan',min(35,int(k)+1),1.352,250,62); f=k-int(k); return (a*(1-f)+b*f)*1.12
TF=lambda t:film('term',1+(t-348),1.352,0,270)*1.25
def pic3(t):
    if t<48: return b2.pic(t)
    if t<60 or 72<=t<80: return feed(t)
    if t<72: return hit(book(t),t,60,.07,4,8,.0,ex=0)
    if t<96: return hit(hit(scan(t),t,80,.05,5,6,.003,ex=.05),t,88,.04,5,8,.004,ex=.10)
    if t<108: return lockframe(hit(page('repo'),t,96,.12,7,14,.005),t-48)
    if t<120: return hit(film('pistol',t-108+1,S4,70,300),t,108,.06,5,6,.003,ex=.1)
    if t<128: return hit(shatter(page('repo'),page('dm'),(t-120)*1.75),t,120,.10,8,24,.007,ex=.30)
    if t<136: return hit(film('mini',t-128+5,1920/2420,80,400),t,128,.06,6,14,.005,ex=.1)
    if t<144: return hit(wall(t,1.06,mix(29,0,out(lin(t,135,142.6),1.5)),POP(t,20,10) if t<141 else (),label='hot'),t,136,.06,5,16,.004,ex=0)
    if t<192: return b2.pic(t)
    if 204<=t<216 or 224<=t<232: im=b2.pic(t); y=im@F32([.10,.60,.30]); return y[...,None]+(im-y[...,None])*.68     # the film's blue, brought down to the steel of the gate
    if t<240: return gate(t)
    if t<288: return close(t)
    if t<312: return shut(t)
    if t<348: return b2.pic(t)
    if t<384: return hit(inside(t,TF),t,368,.05,5,7,.003,ex=0) if t>=368 else inside(t,TF)
    if t<408: return slash3(t)
    return b2.pic(t)
CNT3=[(96,8100,8100),(120,8100,5870),(128,5870,3118),(136,3118,1),(168,1,0)]
def count3(t):
    if t<97 or t>=176: return None
    a,x,y=[c for c in CNT3 if t>=c[0]][-1]; k=lin(t,a-1,a+7)
    if x==y or k>=1: return y
    v=int(mix(x,y,k)); return v if v<20 else v//10*10+int(rnd(t*3.3)*10)
@lru_cache(8)
def cap(main,sub,y1=996,y2=1048): return (mask(lambda d:put(d,960,y1,main,'S',54,'m')) if main else None,mask(lambda d:put(d,960,y2,sub,'s',28,'m')))
def label(im,main,sub,k,y2=1048):
    a,b=cap(main,sub,996,y2); im=ink(im,a,(1,1,1),k) if a is not None else im; return ink(im,b,(.66,.64,.60),k)
import shots3; b2.SH,b2.MUS=shots3.SH,shots3.MUS
def full3(t,note=False):
    if t<0: im=act1()[t+24].astype(F32)/255; return notes(im,t) if note else im
    im=np.zeros((H,W,3),F32); im[BAR:BAR+VH]=np.clip(pic3(t),0,1)
    if 32<=t<402: im=ink(im,tag('2027'),RED,1-lin(t,398,402)) if t>=36 else ink(im,mask(lambda d:d.text((198+(rnd(t*7)-.5)*26,TY),'2027',font=font('M',50),fill=255,anchor='mm')),RED)
    n=count3(t)
    if n is not None: im=ink(im,cnt_(f'{n:,}'),(1,1,1) if n>1 else RED)
    return notes(im,t) if note else im
if __name__=='__main__':
    md=sys.argv[3] if len(sys.argv)>3 else 'pic'; os.makedirs(B+'work/'+sys.argv[1],exist_ok=True)
    for k in [int(x) for x in sys.argv[2].split(',')]: cv2.imwrite(f'{B}work/{sys.argv[1]}/{k if md=="pic" else k+24:04d}.jpg',(np.clip(pic3(k) if md=='pic' else full3(k,md=='note'),0,1)*255).astype(np.uint8),[1,94])
