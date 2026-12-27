# the ending, the program to run: python3 e.py folder 0,1,2 -> finished frames. t is the frame inside the ending, 0 = 1:18:00 = frame 1872 of the film, 456 frames
# work/ex/skull.png: 1991 teaser, 0:36.2, one frame. work/film/0000.jpg ...: the finished frames of acts one to four (0-1871), needed only for the rewind 0-35
import sys,os,math
DE=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path[:0]=[DE+'../../第三幕/程序']
import b4,b2,b5; from b4 import *; from b5 import runs,drawn,L
FACTS=[('2022','TRAINED ON GITHUB CODE','用 GitHub 上的代码训练'),('2024','MILLIONS OF BOOKS DESTROYED','销毁数百万本书'),('2026','SAFETY PLEDGE DROPPED','放弃核心安全承诺'),('2026','USED FOR OPERATIONAL PLANNING','用于作战规划'),('2026','8,100 REPOS TAKEN DOWN','8,100 个仓库被下架'),('2026','PRETRAINING RESEARCH BLOCKED','拦截预训练研究'),('2026','INTERNAL MODELS EXEMPT','自己的内部模型除外'),('2026','INSIDE CLASSIFIED NETWORKS','')]          # the eighth only stands in the wall of text; act four has shown it
AT=[48,72,96,120,144,168,192]; OUT=216                                   # first frame of every fact; at OUT the camera pulls back
K=12; X0,PW=330,1260; RHT=9; ROWS=89                                         # the sheet of text: K times the size of the last picture, it covers x 330-1590; a row is 9 pixels high there
POS=[(1010,26),(700,60),(1085,50),(690,33),(1040,71),(735,20),(800,79)]              # where each fact stands on the sheet: left edge, row
FC=ImageFont.truetype(D+'fonts/barlow-condensed-latin-800-normal.woff2',int(RHT*K*1.02)); SP=26
wd=lambda s:FC.getlength(s)
@lru_cache(None)
def sheet():
    g=np.random.default_rng(12); o=np.zeros((ROWS*RHT*K,PW*K),np.uint8); box=[]
    for r in range(ROWS):
        i=Image.new('L',(PW*K,RHT*K),0); d=ImageDraw.Draw(i); base=int(RHT*K*.86); h=[(j,p) for j,p in enumerate(POS) if p[1]==r]
        def put_(x,j): y,s,_=FACTS[j]; d.text((x,base),y,font=FC,fill=255,anchor='ls'); x2=x+wd(y)+SP; d.text((x2,base),s,font=FC,fill=255,anchor='ls'); return x2,x2+wd(s)
        wj=lambda j:wd(FACTS[j][0])+SP+wd(FACTS[j][1])
        if h:
            j,p=h[0]; x=(p[0]-X0)*K; x2,x3=put_(x,j); box.append((j,x,x2,x3,r)); l=x-SP*2.4; q=x3+SP*2.4
            while l>0: k=int(g.integers(8)); l-=wj(k); put_(l,k); l-=SP*2.4
        else: q=-g.random()*1500
        while q<PW*K: k=int(g.integers(8)); q=put_(q,k)[1]+SP*2.4
        o[r*RHT*K:(r+1)*RHT*K]=np.asarray(i)
    P=[o]
    for _ in range(4): P.append(cv2.resize(P[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return P,{b[0]:b[1:] for b in box}
AXIS,SY0,SK,CY=967,571,.72,417; EYE=(960+(1171-AXIS)*SK,CY+(464-SY0)*SK)              # the lit half of the skull is mirrored, weaker, so that the whole face can be read
@lru_cache(None)
def skull():
    im=cv2.imread(DE+'work/ex/skull.png').astype(F32)/255; M=F32([[SK,0,960-AXIS*SK],[0,SK,CY-SY0*SK]]); f=lambda a:cv2.warpAffine(a,M,(W,VH),flags=cv2.INTER_AREA); a=f(im); b=a[:,::-1]*1.; b=np.roll(b,1,1)
    x=np.arange(W,dtype=F32)[None,:,None]; k=np.clip((x-945)/30,0,1); o=a*k+np.maximum(a*1.0,b*.62)*(1-k); red=np.clip(o[...,2]-np.maximum(o[...,0],o[...,1])*1.1,0,1); m=o.mean(2); m=np.clip((m-.02)/.80,0,1)**.62
    yy,xx=np.mgrid[0:VH,0:W].astype(F32); e=0; q=np.sqrt(np.clip(1-((xx-960)/300)**2-((yy-335)/292)**2,0,1)); edge=np.clip((1-((xx-960)/318)**2-((yy-335)/300)**2)*9,0,1); edge=np.where(yy<250,edge,1); m=np.maximum(m*edge,(.40+.16*np.clip((xx-900)/260,0,1))*q**.8*np.clip((292-yy)/90,0,1))       # the film leaves the top of the head black; a plain dome closes it
    for ex in (EYE[0],1920-EYE[0]): e=np.maximum(e,np.clip(1.5-np.hypot(xx-ex,yy-EYE[1])/18,0,1))
    return m*(1-np.clip(e,0,1)),np.clip(e,0,1)                                   # brightness of the metal, and the two eyes
def cam(t):                                                                  # u,v,zoom,yaw,pitch,roll
    box=sheet()[1]; A=[(-9,5,-.8),(9,-4,.6),(-6,-5,.9),(8,4,-.7),(-9,3,.5),(7,-5,-.6),(-7,4,.8),(8,-3,-.4)]
    def st(i,q): x,x2,x3,r=box[i]; w=(x3-x)/K; z=min(11.6,1580/w)*(1+.0022*q); return np.array([X0+(x+x3)/2/K,(r+.52)*RHT,z,*A[i]])
    if t<OUT:
        i=max(j for j,a in enumerate(AT) if t>=a); q=t-AT[i]; now=st(i,q)
        if i==0 or q>=5: return now,0.
        e=out((q+1)/6.,2.3); p=st(i-1,(AT[i]-AT[i-1])+q); r=p*(1-e)+now*e; r[2]=math.exp(math.log(p[2])*(1-e)+math.log(now[2])*e)*(1-.30*math.sin(math.pi*e)); return r,1-e
    e=io(lin(t,OUT,262)); p=st(6,24+(t-OUT)); e2=min(1,e*1.0); z=math.exp(math.log(p[2])*(1-e)+math.log(1.)*e); g=(1/z-1/p[2])/(1-1/p[2])             # equal steps in log zoom; the aim drifts with the width of the view
    r=p*(1-g)+np.array([960,401,1.,0,0,0])*g; r[2]=z*(1+.0004*max(0,t-262)); return r,0.
def cloudof(t,eye=1.):                                                       # eye: how much of the two red eyes is left
    (u,v,z,ya,pi,ro),mv=cam(t); P,box=sheet(); H_,_=L.pose(u,v,z,yaw=ya,pitch=pi,roll=ro); lv=0
    while lv<4 and K/2**lv>z*1.35: lv+=1
    s=K/2**lv; T=H_@np.array([[1/s,0,X0],[0,1/s,0],[0,0,1.]]); sub=2 if z<2.2 else 1                                                           # rendered twice as large when the letters get tiny
    w=cv2.warpPerspective(P[lv],np.diag([sub,sub,1.])@T,(W*sub,VH*sub),flags=cv2.INTER_LINEAR); w=(cv2.resize(w,(W,VH),interpolation=cv2.INTER_AREA) if sub>1 else w).astype(F32)/255
    m,e=skull(); f=lambda a:cv2.warpPerspective(a,H_,(W,VH),flags=cv2.INTER_LINEAR); m,e=f(m),f(e)
    pull=lin(t,OUT,258); g=mix(.34,1.25,pull**1.3); fl=mix(.055,.030,pull)                                                                    # how strongly the skull shows; a trace of all other text
    lit=1. if t>=264 else 0.; ek=lit*([1.9,.25,1.4,.55,1.2][t-264] if 264<=t<269 else 1.); base=(m*g+fl*(1-e))[...,None]*F32((1.,.93,.86)); ey=e[...,None]*F32((.10,.12,1.))*(ek*1.5+.10)*eye
    hy=np.zeros((VH,W),F32); hs=np.zeros((VH,W),F32); hf=1.
    for i,a in enumerate(AT):
        if t<a: continue
        q=t-a; cur=(i==6 or t<AT[i+1]); k=1. if cur else max(0,1-(t-AT[i+1])/5.); k=max(k,.42 if t<OUT else .42*(1-pull)); k=k*(1-lin(t,OUT+6,OUT+34)) if i==6 else k
        if k<=0: continue
        x,x2,x3,r=box[i]; y0,y1=r*RHT+.2,(r+1)*RHT-.2; n=min(1.,(q+1)/4.) if cur else 1.
        def rect(a_,b_): c=cv2.perspectiveTransform(np.array([[[X0+a_/K,y0],[X0+b_/K,y0],[X0+b_/K,y1],[X0+a_/K,y1]]],np.float64),H_)[0]; o=np.zeros((VH,W),np.uint8); cv2.fillPoly(o,[np.round(np.clip(c,-9e3,9e3)*16).astype(np.int32)],255,cv2.LINE_AA,4); return o.astype(F32)/255
        hy=np.maximum(hy,rect(x-6,x2-SP/2)*k); hs=np.maximum(hs,rect(x2-SP/2,x2+(x3-x2)*n+8)*k)
        if cur: hf=[1.5,1.25,1.1][q] if q<3 else 1.
    h=np.clip(hy+hs,0,1)[...,None]; col=(base+ey)*(1-h)+hy[...,None]*F32(RED)[::-1]*1.05*hf+hs[...,None]*F32((.93,.97,.98))*hf
    o=w[...,None]*col
    if mv>.02 and t<OUT: n=1+2*int(20*mv); o=cv2.blur(o,(n,max(1,n//3|1)))
    gl=o*np.clip(h+e[...,None]*ek,0,1); o=o+blur(gl,9,2)*.45+blur(gl,46,5)*.75; o=o+blur(o*(1-h),14,3)*mix(0,.35,pull); return o
# 300-455: the wall of facts blows away as dust, the dust becomes a name, the name turns into another one, a question mark stays, then only its dot
ENV=np.load(DE+'work/env.npy') if os.path.exists(DE+'work/env.npy') else np.zeros(456)       # loudness of the voice for every frame, from audio7.py
WHITE,RD=F32((.90,.965,.98)),F32((.05,.09,.98)); A0,S0='ANTHROP\\C','SKYNET?'; PXL=158; SPC=13; FM=font('M',PXL); JOB=[0,1,2,3,4,5,None,6,None]; BASE=401+PXL*.36             # which letter of the first name becomes which letter of the second
def slots(w): L_=[FM.getlength(c) for c in w]; x=960-(sum(L_)+SPC*(len(w)-1))/2; o=[]; [(o.append(x+l/2),x:=x+l+SPC) for l in L_]; return o
XA,XS=slots(A0),slots(S0)
@lru_cache(400)
def glyph(c): return mask(lambda d:d.text((150,BASE-250),c,font=FM,fill=255,anchor='ms'),(320,300))
def hook():                                                                  # the question mark: the hook, and where its dot stands
    n,l,st,ce=cv2.connectedComponentsWithStats((glyph('?')>.3).astype(np.uint8)); k=max(range(1,n),key=lambda i:ce[i][1]); m=glyph('?')*(cv2.dilate((l==k).astype(np.uint8),np.ones((5,5)))==0); return m,(XS[6]-150+ce[k][0],250+ce[k][1])
HOOK,DOT=hook()
def stamp(o,g,x,col,a=1.,dy=0.): m=cv2.warpAffine(g,F32([[1,0,x-150],[0,1,250+dy]]),(W,VH),flags=cv2.INTER_LINEAR); return np.maximum(o,m[...,None]*col*a)
@lru_cache(None)
def dust():                                                                  # small tiles of the wall, 6 x 9 pixels, about one letter each, and where every tile has to land
    g=np.random.default_rng(31); f=cloudof(300,0.).mean(2); Q=[(x,y) for y in range(0,VH-9,9) for x in range(330,1590,6)]; Q=np.array([q for q in Q if f[q[1]:q[1]+9,q[0]:q[0]+6].mean()>.045]); pa=np.stack([f[y:y+9,x:x+6] for x,y in Q]); n=len(Q)
    m=np.zeros((VH,W,3),F32)
    for c,x in zip(A0,XA): m=stamp(m,glyph(c),x,F32((1,1,1)))
    ys,xs=np.where(m[...,0]>.6); k=g.integers(0,len(xs),n); T=np.stack([xs[k]-3.,ys[k]-4.5],1); a=np.argsort(Q[:,0]+g.normal(0,60,n)); b=np.argsort(T[:,0]); E_=np.zeros((n,2)); E_[a]=T[b]
    c=Q-np.array([960.,380.]); no=cv2.resize(g.standard_normal((9,14)).astype(F32),(W,VH),interpolation=cv2.INTER_CUBIC)[Q[:,1],Q[:,0]]; t0=300+15*np.clip(1-np.hypot(c[:,0]/330,c[:,1]/330),0,1)+4*g.random(n); an=np.arctan2(c[:,1],c[:,0])+no*.9+.5
    return Q.astype(float),pa,E_,np.clip(t0,300,321),np.stack([np.cos(an),np.sin(an)*.55],1)*(60+150*g.random(n))[:,None],g.random(n)
def fly(t):
    Q,pa,E_,t0,sw,sh=dust(); o=np.zeros(VH*W); yy,xx=np.mgrid[0:9,0:6]; S_=(0,.33,.66) if t>302 else (0,)
    for s_ in S_:
        a=np.clip((t+s_-t0)/(336-t0),0,1); k=a**3.2; q=Q*(1-k)[:,None]+E_*k[:,None]+sw*(np.sin(np.pi*a**.85)**1.25)[:,None]; keep=sh>-1; br=(1+1.1*np.sin(np.pi*a)*sh)/len(S_)*np.clip(q[:,1]/70,0,1)*np.clip((VH-9-q[:,1])/70,0,1)
        ix=np.floor(q).astype(int); fr=q-ix
        for dx in (0,1):
            for dy in (0,1):
                w=((fr[:,0] if dx else 1-fr[:,0])*(fr[:,1] if dy else 1-fr[:,1])*br)[:,None,None]*pa; X=ix[:,0,None,None]+xx+dx; Y=ix[:,1,None,None]+yy+dy; ok=(X>=0)&(X<W)&(Y>=0)&(Y<VH); o+=np.bincount((Y*W+X)[ok],w[ok],VH*W)
    o=np.minimum(o.reshape(VH,W),1.25).astype(F32)[...,None]*F32((1.,.93,.86)); return o+blur(o,16,4)*.35
def motes(t):                                                                # a few tiles never land; they hang in the air behind the words
    g=np.random.default_rng(77); n=170; q=np.stack([g.random(n)*W,g.random(n)*VH],1)+np.stack([g.normal(10,9,n),g.normal(-7,6,n)],1)*(t-336)/24*1.6; o=np.zeros((VH,W),F32); b=.05+.17*g.random(n)
    for (x,y),k in zip(q,b): cv2.rectangle(o,(int(x*8),int(y*8)),(int(x*8)+20,int(y*8)+36),float(k),-1,cv2.LINE_AA,3)
    return cv2.GaussianBlur(o,(0,0),1.1)[...,None]*F32((1.,.93,.86))*lin(t,322,340)*(1-lin(t,402,409))
SCR='ABCDEFGHKLMNOPRSTUVXYZ023456789#%/='
FLIP={352:(3,),355:(5,1),358:(0,),360:(4,7),362:(2,),364:(1,5,3),366:(0,4),367:(7,),368:(2,3,5),370:(0,1,4),371:(3,7,2)}; BACK={391:1.,392:.8,397:1.,401:.9}                  # single letters that show the other name too early; frames where the first name comes back
def words(t):
    o=np.zeros((VH,W,3),F32); v=float(ENV[min(t,455)]); lvl=.80+.45*v; g=np.random.default_rng(t*13+1)
    if t<372 or t in BACK:
        for i,c in enumerate(A0):
            f=t in FLIP and i in FLIP[t] and JOB[i] is not None; c2=S0[JOB[i]] if f else c; o=stamp(o,glyph(c2),XA[i],RD if f or c=='\\' else WHITE,lvl*BACK.get(t,1.)*(1.15 if f else 1.))
    elif t<384:                                                              # every place spins through letters while the places slide together
        e=io(lin(t,371,382)); k=[1,.95,.9,.85,.8,.7,.6,.5,.38,.25,.1,0][t-372]
        for i in range(9):
            j=JOB[i]
            if j is None: o=stamp(o,glyph(SCR[g.integers(35)]),XA[i],WHITE,k*(1-lin(t,372,378)),dy=(t-372)**2*1.1); continue
            o=stamp(o,glyph(SCR[g.integers(35)]),mix(XA[i],XS[j],e),WHITE*(1-e)+RD*e,k,dy=float(g.normal(0,5)))
    else:
        for j,c in enumerate(S0):
            off=403+j*.9; a=1. if t<off else [.25,.6,.12][int(t-off)] if t-off<3 else 0.
            if a>0: o=stamp(o,HOOK if c=='?' else glyph(c),XS[j],RD*1.0,a*(.92+.4*v)*(1.35 if t<386 else 1.))
    if t in FLIP or t in BACK or 372<=t<384:                                 # torn rows and slipped colour
        for _ in range(4): y=int(g.integers(300,480)); h=int(g.integers(6,34)); o[y:y+h]=np.roll(o[y:y+h],int(g.normal(0,26)),1)
        o=np.dstack([np.roll(o[...,0],5,1),o[...,1],np.roll(o[...,2],-5,1)])
    o=o+blur(o,8,2)*.40+blur(o,60,6)*(.55+.9*v); z=1+.00055*(t-336)
    return cv2.warpAffine(o,F32([[z,0,960*(1-z)],[0,z,401*(1-z)]]),(W,VH),flags=cv2.INTER_LINEAR) if z>1 else o
def dot(t):                                                                  # one red point: out of the eye socket, into the backslash; later it is the dot of the question mark, moves to the middle, speaks, and goes out
    if t<384: p=inn(lin(t,306,336),2.2); x,y=mix(EYE[0],XA[7],p),mix(EYE[1],401,p)-70*math.sin(math.pi*p); r=mix(20,9,p); a=lin(t,299,302)*(1-lin(t,335,339))
    else: p=io(lin(t,408,424)); z=1+.00055*(min(t,408)-336); x,y=mix(960+(DOT[0]-960)*z,960,p),mix(401+(DOT[1]-401)*z,401,p); r=mix(11,13,p); a=1-lin(t,443,447)
    v=float(ENV[min(t,455)]) if t>=408 else 0; b=.62+.95*v if t>=408 else .8; r=r*(1+.38*v); yy,xx=np.mgrid[0:VH,0:W].astype(F32); d=np.hypot(xx-x,yy-y)
    k=np.clip(r+.5-d,0,1)*a; q=(np.exp(-(d/(r*1.7))**2)*.75+np.exp(-(d/(r*3.4))**2)*.42+np.exp(-(d/(r*10))**2)*.22)*b; q=(1-np.exp(-1.15*q))*a      # the glow bends over instead of clipping, so it never turns into a flat disc
    return k[...,None]*F32((.10+.42*v,.13+.46*v,1.))+(np.exp(-(d/(r*1.1))**2)*(.30+.25*v)*a)[...,None]*F32((.35,.40,.55))+q[...,None]*F32((.03,.04,1.))
RW=[(1626,10,-4.6),(1512,5,-2.2),(1055,8,-9),(498,8,-7),(141,5,-7)]             # film frame it starts from, how many frames here, step: the cloud sinks back, the rockets go back into the ground, 800 counts down, the gun is lowered and the book is whole again, the sign burns again
def rewind(t):
    a=0
    for f0,n,st in RW:
        if t<a+n: q=t-a; f=int(round(f0+st*q)); break
        a+=n
    im=rd(DE+f'work/film/{f:04d}.jpg')[BAR:BAR+VH]; g=im.mean(2,keepdims=True); im=(g+(im-g)*.55)*.62; im=im*F32((1.05,1.,.95)); return tape(im,t)
def year(t):                                                                 # 36-47: now
    q=t-36; f=font('M',200); w=mask(lambda d:d.text((960,401),'2026',font=f,fill=255,anchor='mm'),(VH,W)); k=[1.25,1.1,1,1,1,1,1,1,1,.7,.4,.15][q]; o=w[...,None]*F32((.93,.96,1.))*k; return hit(o+blur(o,30,4)*.25,t,36,.05,5,8,.004,ex=0)
def pic(t):
    if t<36: return rewind(t)
    if t<48: return year(t)
    if t<300: o=grain(cloudof(t),t,.007); return hit(o,t,264,.012,4,6,.002,ex=0) if t>=264 else o
    if t<336: o=fly(t)+cloudof(t,1-lin(t,300,304))*(1-lin(t,299,301))+dot(t)+motes(t); return grain(o,t,.007)
    if t<412: o=words(t)+motes(t)+(dot(t) if t<339 or (t>=384 and t not in BACK) else 0); o=o*(1.5 if t==336 else 1.2 if t==337 else 1.); o=hit(hit(o,t,336,.07,6,12,.004,ex=0),t,384,.09,6,16,.005,ex=0); return grain(o,t,.007)
    return grain(dot(t),t,.006) if t<447 else np.zeros((VH,W,3),F32)
SUB=[(a,b if i<6 else OUT+14,FACTS[i][2]) for i,(a,b) in enumerate(zip(AT,AT[1:]+[OUT]))]+[(270,324,'未来还没有定论'),(328,404,'但是 Anthropic 究竟会不会成为下一个天网'),(410,443,'值得深思')]
def full(t):
    im=np.zeros((H,W,3),F32); im[BAR:BAR+VH]=np.clip(pic(t),0,1)
    if t<36: im=ink(im,ltag('2029' if t<15 else '2028' if t<23 else '2027' if t<31 else '2026',(rnd(t*7)-.5)*30),RED)
    for a,b,s in SUB:
        if a<=t<b: P,w=runs(s,54); im=ink(im,drawn(P,960-w/2,54),(.96,.95,.92),min(1.,(t-a+1)/(2. if a<240 else 6.))*min(1.,(b-t)/(1. if a<240 else 6.)))
    return im
if __name__=='__main__':
    o=sys.argv[1]; os.makedirs(o,exist_ok=True); kind=sys.argv[3] if len(sys.argv)>3 else 'full'
    for k in [int(x) for x in sys.argv[2].split(',')]: cv2.imwrite(f'{o}/{k:04d}.jpg',(np.clip(full(k) if kind=='full' else pic(k),0,1)*255).astype(np.uint8),[1,94])
