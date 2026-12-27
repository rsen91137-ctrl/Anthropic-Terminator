# the cover, 4:3: one head, two pictures, cut by the backslash of ANTHROP\C.   python3 cover.py face.npz skull.png room.jpg out_folder
#   left   the machine of the 1991 teaser, turned over left to right, in a server room on fire
#   right  the witness as he was filmed (face.py), in front of the white screen of the launch event in act one, the whole starburst in view; nothing on the face is drawn or generated
import sys,os,cv2,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); F=np.float32; W,H=1600,1200; yy,xx=np.mgrid[0:H,0:W].astype(F)
sys.path.append(HERE+'/../第一幕/程序')
from glyphs import line,RED84
fn,kn,rn,o=sys.argv[1:5]; MK=HERE+'/../第三幕/程序/mark/star.png'; os.makedirs(o,exist_ok=True)
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s); lin=lambda x,a,b:np.clip((x-a)/(b-a),0,1); sm=lambda x,a,b:lin(x,a,b)**2*(3-2*lin(x,a,b)); C3=lambda b,g,r:F([b,g,r])
def big(a,s): d=8; q=cv2.resize(a,(W//d,H//d),interpolation=cv2.INTER_AREA); return cv2.resize(G(q,s/d),(W,H),interpolation=cv2.INTER_CUBIC)
def fbm(seed,x,y,oc=6):                                                         # soft cloud noise at the given coordinates
    r=np.random.default_rng(seed); s=np.zeros(x.shape,F); a=.5
    for i in range(oc): n=r.standard_normal((64,64)).astype(F); n=G(np.tile(n,(3,3)),.8)[64:128,64:128]; n/=n.std(); s+=a*cv2.remap(np.tile(n,(2,2)),F((x*2**i+i*9.7)%64),F((y*2**i+i*5.3)%64),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP); a*=.52
    return s
XS,EY,K=655.,572.,.215; SY=1/np.hypot(1,K); D=(xx-XS-(yy-EY)*K)*SY; TH=np.degrees(np.arctan(K))      # the cut leans like the backslash
wd=1.6+20.5*(np.clip(yy-(EY-418),0,None)/1080)**1.25                                                         # half its width: a blade, thin above, as wide as the letter below
# ---- the room
rm=cv2.imread(rn).astype(F)/255; s=.92; rm=cv2.warpAffine(rm,F([[s,0,XS-20-1373*s],[0,s,EY+52-753*s]]),(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT); lu=rm.mean(2); led=np.clip(rm.max(2)-rm.min(2)-.12,0,1)*lin(np.abs(xx-XS),130,360)
far=np.hypot((xx-XS)/1.25,yy-EY-52); soft=lambda a,q:G(a,q)
R=soft(lu,2.); BR=(R*1.15)[...,None]*C3(.13,.15,1.35)+(soft(led,2.)*2.4+big(led,12)*4.2)[...,None]*C3(.05,.10,1.)
wx=fbm(3,xx/300,yy/300); wy=fbm(5,xx/300,yy/300); smk=fbm(7,xx/330+wx*.55,yy/260+wy*.55-.3); smk=sm(smk,-.7,1.5); det=fbm(11,xx/95+wx*.8,yy/80+wy*.8,5); smk=np.clip(smk*(1+.22*det),0,1.4)
fire=np.exp(-((yy-H-40)/500)**2)*(.55+.45*sm(W-xx,1050,1900))+.55*np.exp(-(far/470)**1.6)
BR=BR*(1-.62*np.clip(smk,0,1))[...,None]+(smk*(.10+.95*fire))[...,None]*C3(.030,.105,.88)+(smk**2.2*fire**2*.85)[...,None]*C3(.02,.32,.75)
# ---- the starburst: a lit sign behind the head, orange on his side, burning red on the other; it lights the racks and shows in the floor
STAR=(266.,1303.,318.)                                                          # size and place of the star on the white screen: all of it in view, beside the head
q=cv2.imread(MK,-1)[...,3].astype(F)/255; SX,SYc,SR=XS-4,EY-34,520.; h0,w0=q.shape; f=2*SR/w0; q=cv2.GaussianBlur(q,(0,0),.6)
st=lambda c=(SX,SYc),k=1.,an=6.:(lambda A:cv2.warpAffine(q,F(A+np.array([[0,0,c[0]-w0/2],[0,0,c[1]-h0/2]])),(W,H),flags=cv2.INTER_AREA if f*k<1 else cv2.INTER_CUBIC))(cv2.getRotationMatrix2D((w0/2,h0/2),an,f*k))
T=np.clip(st(),0,1); T1=G(T,2.6); dt=cv2.distanceTransform(np.uint8(T>.5),cv2.DIST_L2,5); rim=np.exp(-dt/5.)*T1; tube=np.clip(dt/26,0,1)
gx=cv2.Sobel(G(dt,2.),cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(G(dt,2.),cv2.CV_32F,0,1,ksize=3)/8; bev=np.clip(-.5*gx-.8*gy,-1,1)*np.exp(-dt/9.)                       # a cast front with a chamfer
ray=np.zeros((H//4,W//4),F); t4=cv2.resize(T,(W//4,H//4),interpolation=cv2.INTER_AREA)
for i in range(40): k=1+i*.030; ray+=cv2.warpAffine(t4,F([[k,0,SX/4*(1-k)],[0,k,SYc/4*(1-k)]]),(W//4,H//4),flags=cv2.INTER_LINEAR)*(1-i/40)**1.6
ray=cv2.resize(G(ray/ray.max(),1.2),(W,H),interpolation=cv2.INTER_CUBIC); grit=1+.10*fbm(51,xx/40,yy/40,5)+.05*fbm(53,xx/300,yy/7,4)
def lit(b0,hot,edge,air,p):                                                     # face, bright middle, chamfer, light in the air
    e=T1*grit; return (e*(.70+.30*tube))[...,None]*b0+(e*tube**2*.35)[...,None]*hot+(np.clip(bev,0,1)*.16*T1)[...,None]*edge-(np.clip(-bev,0,1)*.16*T1)[...,None]*b0,((ray*.50*p+big(T,26)*.34+big(T,90)*.40))[...,None]*air
fl=cv2.flip(T,0); fl=cv2.warpAffine(fl,F([[1,0,0],[0,.55,EY+142]]),(W,H)); fl=cv2.GaussianBlur(fl,(0,0),sigmaX=5,sigmaY=26)*sm(yy,EY+222,EY+382)*lin(860-np.abs(xx-XS),0,320)
#   his side: a white screen lit from behind, the star printed on it
q_=np.hypot((xx-XS-120)/1080,(yy-EY+20)/900); q_=np.clip(1.02-.26*q_**2.2,0,1)*(1+.006*fbm(61,xx/210,yy/210,4)); SR2,CXS,CYS=(np.array(STAR) if STAR else (SR,SX,SYc)); TS=G(np.clip(st((CXS,CYS),SR2/SR,0. if STAR else 6.),0,1),1.1)[...,None]
BL=q_[...,None]*C3(.925,.955,.975); BL=BL*(1-TS)+(q_*(1+.018*fbm(63,xx/60,yy/60,4)))[...,None]*C3(.275,.445,.885)*TS
RD=C3(.025,.035,.62); fa,ai=lit(RD,C3(.01,.10,.30),C3(.10,.26,.85),C3(.012,.030,.62),.8); th=np.clip(1.02-.75*smk*sm(yy,EY-358,EY+342),.18,1); BR=BR*.92; BR=BR*(1-(T1*th)[...,None])+fa*(T1**.2*th)[...,None]+ai*(1-.55*T1)[...,None]+(fl*.35)[...,None]*RD
BR=.80*np.tanh(BR/.80)
# ---- the witness
z=np.load(fn); A0=z['im'].astype(F)/255; a0=z['al'].astype(F)/255; mid,ey,ang,SD=[float(v) for v in z['g']]          # axis of the face at eye height, eye height, its lean in degrees, enlargement
def place(im,x,y,rot,s,q=cv2.INTER_LANCZOS4,bm=cv2.BORDER_REPLICATE): M=cv2.getRotationMatrix2D((x,y),rot,s); M[0,2]+=XS-x; M[1,2]+=EY-y; return cv2.warpAffine(im,F(M),(W,H),flags=q,borderMode=bm)
A=np.clip(place(A0,mid,ey,TH-ang,SD),0,1); a=np.clip(place(a0,mid,ey,TH-ang,SD,cv2.INTER_CUBIC),0,1); a=sm(G(a,1.6),.56,.97)
Y=cv2.cvtColor(A,cv2.COLOR_BGR2YCrCb); Y[...,1:]=np.dstack([G(Y[...,1],3.5),G(Y[...,2],3.5)]); l=Y[...,0]; l=l+(l-G(l,6))*.16+(l-big(l,60))*.08; l=np.where(l>.62,.62+.30*np.tanh((l-.62)/.34),l); Y[...,0]=np.clip(l,0,1); A=np.clip(cv2.cvtColor(Y,cv2.COLOR_YCrCb2BGR),0,1)
g=A.mean(2,keepdims=True); A=g+(A-g)*.72; A=np.clip((A-.02)*1.17,0,1)**1.08; A=A*(1-.10*np.exp(-(A.mean(2,keepdims=True)/.10)**2)); w_=(1-np.clip(g,0,1))[...,None] if g.ndim==2 else 1-np.clip(g,0,1); A=A*(C3(1.05,1.0,.97)+w_*C3(.16,.02,-.10))
A*=(1-.20*sm(D,170,420)*sm(yy,EY-218,EY+142))[...,None]                                                       # falls off towards the ear
# ---- the machine
K0=cv2.imread(kn)[:,::-1].astype(F)/255; SK,kx,ky=SD*float(z['k']),1919-985,463; B=np.clip(place(K0,kx,ky,TH,SK,bm=cv2.BORDER_CONSTANT),0,1); r=np.clip(B[...,2]-np.maximum(B[...,0],B[...,1])*1.1,0,1); g=B.mean(2); B=g[...,None]+(B-g[...,None])*.55; B=np.clip(B,0,1)**.88*1.12; B=B+(B-G(B,2.6))*.45
u=np.linspace(0,1,40); top=[(985+392*np.sin(t*np.pi/2)**.92,212-172*np.cos(t*np.pi/2)**.9) for t in u]; P=np.array(top+[(1392,300),(1404,420),(1408,560),(1402,680),(1396,760),(1392,900),(1384,1010),(1360,1300),(985,1300)],np.float64); P[:,0]=1919-P[:,0]
b=np.zeros((1400,1920),np.uint8); cv2.fillPoly(b,[np.round(P*16).astype(np.int32)],255,cv2.LINE_AA,4); b=b.astype(F)/255*(1-lin(np.arange(1400,dtype=F)[:,None],985,1110)); b=np.clip(place(b,kx,ky,TH,SK,cv2.INTER_LINEAR,cv2.BORDER_CONSTANT),0,1); b=np.maximum(G(b,1.8),lin(g,.10,.28)*(D<0))
ky0,kx0=np.mgrid[0:1400,0:1920].astype(F); dm=np.sqrt(np.clip(1-((kx0-kx)/392)**2-((ky0-330)/292)**2,0,1))*lin(ky0,330,160); dm=np.clip(place(dm,kx,ky,TH,SK,cv2.INTER_LINEAR,cv2.BORDER_CONSTANT),0,1)
B=B+(.13*dm**1.3)[...,None]*C3(1.15,1.0,.95)                                                              # the teaser leaves the top of the skull black: a plain dome closes it
# ---- two pictures side by side; light of the cut on both
foot=1-sm(yy,EY+382,EY+567)
wr=np.clip(G(1-a,9)*a*1.7,0,1)*(1-sm(yy,EY+330,EY+470)); A*=(1-.80*sm(yy,EY+330,EY+500))[...,None]; I0=BL*(1-a[...,None])*C3(1,1,1)+A*a[...,None]; I0=I0*(1-.30*wr[...,None])+BL*(.30*wr)[...,None]                     # a little of the white screen wraps round the edge
I_=BR*(1-.62*np.clip(big(b,40)*1.5,0,1)*(1-b))[...,None]; BR=np.where((D<=0)[...,None],I_,BR); eR=np.clip(G(1-b,6)*b*2.4,0,1)*foot; I1=BR*(1-b[...,None])+B*b[...,None]+(eR*.85)[...,None]*C3(.05,.16,1.); gl=G(r,7)*1.5+big(r,34)*3.4+big(r,120)*3.; I1=I1+(gl*(D<0))[...,None]*C3(.02,.04,1.)
I=np.where((D<0)[...,None],I1,I0); ln=np.maximum(np.abs(D)-wd,0)
fig=np.where(D<0,b,a); I=I*(1+(np.where(D<0,np.exp(-ln/30)*1.7+np.exp(-ln/110)*.6,np.exp(-ln/15)*1.5+np.exp(-ln/60)*.22)*np.where(D<0,.18+.82*fig,fig))[...,None]*C3(-.15,-.05,1.))                                 # red light falling on what is there
I*=np.where(D<0,1-.92*sm(yy,EY+312,EY+487),1)[...,None]; I*=np.where(D<0,1-.70*sm(np.hypot((xx-XS)/1180,(yy-EY-52)/760),.5,1.15),1)[...,None]
# ---- embers in the burning half, sparks thrown off by the cut
rg=np.random.default_rng(21)
def streaks(n,fun,S=2):
    m=np.zeros((H*S,W*S,3),F)
    for _ in range(n):
        p,c,t=fun(); p=np.array(p)*S
        for i in range(len(p)-1): f=(i+1)/(len(p)-1); cv2.line(m,tuple(np.round(p[i]*16).astype(int).tolist()),tuple(np.round(p[i+1]*16).astype(int).tolist()),[float(v*f**1.4) for v in c],max(1,int(round(t*S))),cv2.LINE_AA,4)
    return cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA)
def ember():
    y=H*rg.random()**.75; x=XS-90+(y-EY)*K-rg.random()**.8*(XS-60); q=rg.random(); an=-2.04+rg.normal(0,.5); l=2+q**4*26; h=rg.random(); w=rg.random()**2*.9+.1
    return [(x+l*t*np.cos(an)+3*np.sin(t*3+h*6)*q,y+l*t*np.sin(an)) for t in np.linspace(0,1,6)],(w*(.05+.4*h**3),w*(.22+.55*h),w*1.3),.7+q**5*2.6
def spark():
    y0=rg.random()**.85*860+30+EY-418; x0=XS+(y0-EY)*K; sd=-1; v=rg.gamma(2.,95); an=rg.normal(.05,.55); vx,vy=sd*v*np.cos(an),v*np.sin(an)-60; T=.35+rg.random()*.75; t0=rg.random()*T*.75; h=rg.random(); w=.35+.9*rg.random()
    return [(x0+vx*t,y0+vy*t+150*t*t) for t in np.linspace(t0,min(T,t0+.14+.10*h),8)],(w*(.10+.55*h**2),w*(.42+.45*h),w*1.35),.6+rg.random()**3*1.5
E1=streaks(520,ember); E1*=(D<0)[...,None]; I+=E1*1.2*(1-.75*b*(D<0))[...,None]+cv2.merge([big(E1[...,i],14) for i in range(3)])*2.2*(D<0)[...,None]
E2=streaks(190,spark); E2*=(D<wd)[...,None]*(1-.45*b)[...,None]; I+=E2*1.3+G(E2,3)*1.2*(D<wd)[...,None]+cv2.merge([big(E2[...,i],18) for i in range(3)])*2.4*(D<0)[...,None]
blob=np.zeros((H,W),F)                                                          # a few embers close to the lens, out of focus
for _ in range(16): x,y,q=XS-330-rg.random()*620,120+rg.random()*900,4+rg.random()**2*15; blob=np.maximum(blob,(np.hypot(xx-x,yy-y)<q)*(.10+.22*rg.random()))
I+=G(blob,1.6)[...,None]*C3(.05,.30,1.)*.8
# ---- the backslash, red-hot
u=np.abs(D)/wd; body=lin(wd-np.abs(D),-.6,.9); hot=np.exp(-(u*1.55)**2); rip=1+.10*fbm(31,xx/60,yy/22,4); hot=np.clip(hot*rip,0,1); top=lin(yy,H,0)
CUT=(.55+.45*hot)[...,None]*C3(.045,.055,.98)+(hot**2*(.40+.75*top))[...,None]*C3(.30,.55,.35)+(hot**5*(.15+.75*top))[...,None]*C3(.75,.5,.1)
I=I*(1-body[...,None])+CUT*body[...,None]; q=(np.exp(-ln/7)*.62+np.exp(-ln/30)*.30+np.exp(-ln/110)*.13)*(D<0)*(1-body); I+=q[...,None]*C3(.03,.055,1.); q=(np.exp(-ln/6)*.74+np.exp(-ln/26)*.24)*(D>=0)*(1-body); I=I*(1-q[...,None])+q[...,None]*C3(.03,.055,.98)     # on white the glow has to cover, light alone would not show
def finish(I): n=np.random.default_rng(8).standard_normal((H,W)).astype(F); n=n*.6+G(n,.9)*1.1; l=np.clip(I.mean(2),0,1); return np.clip(I+(n*(.012+.030*np.sqrt(l)*(1-l)))[...,None],0,1)
sv=lambda n,I:cv2.imwrite(o+'/'+n,np.uint8(finish(I)*255+.5),[1,96]); sv('封面_无字.jpg',I)
# ---- ANTHROP \ C: the name closes on the cut itself
S=2; s=1.66; y0=EY+432; J=I.copy(); M=np.zeros((H*S,W*S),F); xc=lambda y:XS+(y-EY)*K; yb=y0+50*s; hw=float(np.interp(yb,yy[:,0],wd[:,0]))/SY
q,_,w=line('ANTHROP',s*S,RED84,3.7); x1=xc(y0+34*s)-hw-9*s*.55; a1=int(round((x1-w/S-2*s)*S)); b1=int(round((y0-2*s)*S)); M[b1:b1+q.shape[0],a1:a1+q.shape[1]]=q; q,_,w=line('C',s*S,RED84,3.7); a1=int(round((xc(y0+72*s)+hw+5*s*.55-2*s)*S)); M[b1:b1+q.shape[0],a1:a1+q.shape[1]]=np.maximum(M[b1:b1+q.shape[0],a1:a1+q.shape[1]],q)
M=cv2.resize(M,(W,H),interpolation=cv2.INTER_AREA); keep=np.abs(D)>wd-.5; M=M*keep; v=lin(yy,y0,y0+100*s); wear=1-.07*sm(fbm(41,xx/26,yy/9,5),.5,1.6)
for nm,ink in (('红字',(.80+.20*(1-v))[...,None]*C3(.055,.06,.93)),('白字',np.interp(v,[0,.45,.55,1],[.96,.84,.72,.90]).astype(F)[...,None]*C3(1.,.97,.95))):
    J=I*(1-.80*np.clip(big(M,16)*1.7,0,1)*(np.abs(D)>wd))[...,None]; J=J*(1-M[...,None])+ink*wear[...,None]*M[...,None]+(big(M,26)*(1-M)*(.30 if nm=='红字' else .0))[...,None]*C3(.02,.03,1.); sv('封面_%s.jpg'%nm,J)
