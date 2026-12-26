# act three, "stop": t is the frame inside the act, 0 = 0:34:00 = frame 816 of the film, 432 frames
import sys,os,math
D=os.path.dirname(os.path.abspath(__file__))+'/'
sys.path[:0]=[D+'钢板',D+'../../第二幕/程序/门',D+'../../第二幕/程序']                    # act two's tools: film frames, impacts, year digits, steel colours
import b2; from b2 import *; import grade as G, state as ST
cv2.setNumThreads(int(os.environ.get("CVT","4")))
b2.E=D+'work/ex/'; RD=D+'钢板/out/'
P1=R+'第一幕/画面/'
@lru_cache(None)
def pic1(n): return rd(P1+n)
def shot(d,k,s,x0,y0,flip=False,turn=False,mode=cv2.BORDER_REPLICATE):       # a film frame: s times larger, cut from (x0,y0)
    im=src(d,int(k)); im=im[:,::-1] if flip else im[::-1,::-1] if turn else im
    return cv2.warpAffine(im,F32([[s,0,-x0*s],[0,s,-y0*s]]),(W,VH),flags=cv2.INTER_LANCZOS4 if s>1.6 else cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA,borderMode=mode)
def grain(im,seed,a=.012):
    n=np.random.default_rng(int(seed)).standard_normal((VH,W)).astype(F32); n=cv2.GaussianBlur(n,(0,0),.8); return im+(n/n.std()*a)[...,None]*(.6+.8*np.clip(im.mean(2,keepdims=True),0,1))
@lru_cache(None)
def vig(a=.45): yy,xx=np.mgrid[0:VH,0:W].astype(F32); return (1-a*(((xx-960)/1150)**2+((yy-401)/640)**2)*.8)[...,None].clip(0,1)
def curve(x,k=1.18): x=np.clip(x,0,1.4); return np.clip((x-.5)*k+.5-.03,0,None)
def doc(im,t):                                                               # hearing room: calmer colour, deeper shadow, a little grain so that it sits next to the film
    g=im.mean(2,keepdims=True); im=im*.80+g*.20; im=im*F32((1.02,.97,.94)); return grain(np.clip(im,0,1)**1.12*1.06*vig(.42),t,.012)
# ---------- the promise on steel
KF=[(48,56,64,72,80,88,95),(108,119),(120,127),(128,135)]+[(k,) for k in range(136,144)]+[(144,152,160,167),(240,246,251)]
@lru_cache(10)
def rnd_(n):
    a=np.load(RD+n+'.npy').astype(F32); return np.maximum(a,0)
def basis(t):
    loc,to,wid=(np.array(x,float) if isinstance(x,tuple) else x for x in ST.camera(t)); z=loc-to; d=np.linalg.norm(z); z/=d; x=np.cross((0,1,0),z); x/=np.linalg.norm(x); return loc,x,np.cross(z,x),z,W*d/wid
def proj(t,p):
    loc,x,y,z,f=basis(t); q=np.array(p,float)-loc; dep=-(q@z); return 960+f*(q@x)/dep,401-f*(q@y)/dep
def homo(a,t,s):                                                             # picture rendered at pose a (scale s) -> pose t, exact on the steel face
    P=[(-6,3,0),(9,3,0),(9,-3,0),(-6,-3,0)]; A=F32([proj(a,p) for p in P]); B_=F32([proj(t,p) for p in P]); return (cv2.getPerspectiveTransform(A,B_)@np.diag([1/s,1/s,1.])).astype(F32)
def layer(p,t):
    ks=[g for g in KF if g[0]<=t<=g[-1]+.999][0]
    if p=='L' and ks==(240,246,251): ks=(246,)
    if len(ks)==1: q=[(ks[0],1.)]
    else:
        i=max(j for j,k in enumerate(ks) if k<=t); a=ks[i]; b=ks[min(i+1,len(ks)-1)]; w=0 if a==b else (t-a)/(b-a); q=[(a,1-w)]+([(b,w)] if w>0 else [])
    o=0
    for k,w in q:
        a=rnd_(f'{p}{k:03d}'); s=a.shape[1]/W; o=o+cv2.warpPerspective(a[...,:3],homo(k,t if len(ks)>1 or p=='L' and ks==(246,) else k,s),(W,VH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*w
    return np.maximum(o,0)
def glyphmap(t,g):                                                           # brightness of every character -> gain for every column
    X=np.arange(W); m=np.zeros(W,F32); half=ST.gap(t)/2
    for side,sg in (('L',-1),('R',1)):
        L=ST.layout(side)
        for i,(ch,x0) in enumerate(L):
            w=ST.EM*(ST.ADV.get(ch,1.)); a=ST.SX+sg*half+x0+(-.03 if ch!='，' else .075)*ST.EM; b=a+w+.06*ST.EM
            xa=proj(t,(a,0,0))[0] if i or side=='R' else -1e4; xb=proj(t,(b,0,0))[0] if i<len(L)-1 or side=='L' else 1e4; m[(X>=xa)&(X<xb)]=g.get(side+ch,0.)
    return cv2.GaussianBlur(m[None],(0,0),1.6)[0]
COLD=F32([1.,.90,.74]); HOT=F32([.10,.10,1.])
def steel(t,base=1.,band=.6,flash=0.,exp=.62,star=1.,seed=None):
    a=layer('S',t); y=(a[...,0]*base+a[...,1]*band+a[...,2]*flash)*exp; g=G.film(np.repeat(y[...,None],3,2),1.); return G.finish(g,y,bloom=.5,star=G.glints(y,2.6,3,44)*star if star else None,seed=seed if seed is not None else t,grain=.011)
def lamps(t,g,k1=0.,k2=0.,col=COLD,cold=.62,wh=(.9,.75),gl=1.):             # wh: how early and how far a red letter burns out to white; gl: size of its glow
    a=layer('L',t); c=a[...,2]*cold*glyphmap(t,g)[None]; k=a[...,0]*k1+a[...,1]*k2; h=np.clip(c-.4,0,4); hk=np.clip(k-.4,0,4)
    c=c+(G.blur(h,7)*.38+G.blur(h,30,None,3)*.24+G.blur(h,90,None,8)*.10)*gl; k=k+G.blur(hk,12,None,2)*.28+G.blur(hk,60,None,6)*.24
    w=np.clip(c-wh[0],0,1)[...,None]*wh[1] if col is HOT else 0.; C_=1-np.exp(-1.7*c[...,None]*(col*F32([1.2,1.1,1.])*(1-w)+w*F32([.75,.78,1.]))); K_=1-np.exp(-1.5*k[...,None]*F32([.045,.42,1.35])); return C_,K_
def screen(*L):
    o=1.
    for x in L: o=o*(1-np.clip(x,0,1))
    return 1-o
ON=lambda q:([1.45,.12,1.25,.35,1.1,.8]+[1.]*400)[int(q)] if q>=0 else 0.                        # an old tube coming on
T0={'L安':48,'L全':50,'L跟':52,'L不':54,'L上':56,'L，':57,'L就':60,'R训':80,'R练':82}
def words(t,v=1.): return {k:ON(t-a)*(1+.05*(rnd(t*1.9+a*7.7)-.5))*v for k,a in T0.items()}
ALL=lambda v:{k:v for k in T0}
def dot(im,x,y,k=1.,seed=0):                                                 # laser spot: white-hot core, red halo, streak along the brushing of the steel
    yy,xx=np.mgrid[0:VH,0:W].astype(F32); r2=(xx-x)**2+(yy-y)**2; core=np.exp(-r2/(2*8.5**2)); halo=np.exp(-r2/(2*27**2))*.85+np.exp(-r2/(2*85**2))*.34; st=np.exp(-((yy-y)/3.2)**2)*np.exp(-np.abs(xx-x)/95)*.55
    sp=.75+.5*np.random.default_rng(seed).random((VH//3+1,W//3+1)).astype(F32); sp=cv2.resize(sp,(W,VH)); a=np.clip((core*1.4+halo*sp+st*sp)*k,0,1)[...,None]
    return im*(1-a*.85)+a*F32((.10,.09,1.))+np.clip(core*k*1.2,0,1)[...,None]*F32((.62,.60,.35))
def sparks(im,q,x,y,n=90,seed=1,v=46,up=.2,life=11,spread=6.283,ang=0.,size=2.2,col=((.25,.62,1.),(.72,.92,1.)),grav=1.1,line=0.):
    if q<0 or q>life+4: return im
    g=np.random.default_rng(seed); m=np.zeros((VH,W,3),F32); a=ang+(g.random(n)-.5)*spread; s=v*(g.random(n)**1.6*.95+.12); lf=life*(.45+.6*g.random(n)); y0=y+(g.random(n)-.5)*line; c=g.random(n); th=g.random(n)
    f=lambda q,i:(x+math.cos(a[i])*s[i]*(1-.93**q)/.07,y0[i]+math.sin(a[i])*s[i]*(1-.93**q)/.07-up*s[i]*q*.12+grav*.5*q*q)
    for i in range(n):
        e=q+.55
        if e>=lf[i]: continue
        p0,p1=f(max(0,e-.95),i),f(e,i); k=(1-e/lf[i])**.7; b=[(col[0][j]*(1-c[i]*k)+col[1][j]*c[i]*k)*k*1.5 for j in range(3)]; cv2.line(m,tuple(int(round(z*16)) for z in p0),tuple(int(round(z*16)) for z in p1),b,max(1,int(round(size*(.5+th[i])))),cv2.LINE_AA,4)
    return im+m+blur(m,9,2)*.8+blur(m,40,5)*.6
def smoke(im,q,x,y,seed,w=420,k=.35):
    if q<0: return im
    g=np.random.default_rng(seed); n=cv2.resize(g.random((10,22)).astype(F32),(W,VH),interpolation=cv2.INTER_CUBIC)*.6+cv2.resize(g.random((28,60)).astype(F32),(W,VH),interpolation=cv2.INTER_CUBIC)*.4; yy,xx=np.mgrid[0:VH,0:W].astype(F32); s=w*(.35+.09*q); a=np.exp(-(((xx-x)/s)**2+((yy-y+q*7)/(s*.9))**2))*np.clip(n*1.7-.45,0,1)*k*max(0,1-q/15.); return im*(1-a[...,None])+a[...,None]*F32((.52,.50,.50))
def glass(t,k=1.):                                                           # k: exposure; green lifted a little so the pieces keep the amber of the keys
    a=np.load(RD+f'G{t:03d}.npy').astype(F32); a=cv2.resize(a,(W,VH),interpolation=cv2.INTER_CUBIC); return 1-np.exp(-np.maximum(a[...,[2,1,0]],0)*F32((1.3,1.5,1.))*.52*k),np.clip(a[...,3:],0,1)
KEY=lambda t,i:proj(t,(ST.SX+(-1,1)[i]*(ST.KW+ST.KG)/2,0,.32))
def promise(t):                                                              # 48-95: the sentence lights up; both keys come on together at 72
    k=ON(t-72)*(1+.02*math.sin(t*1.3)); im=steel(t,base=mix(.35,1.,out(lin(t,47,58),2)),band=.75); C_,K_=lamps(t,words(t),k,k); im=screen(im,C_,K_); a=[x for x in (48,60,72,80) if t>=x][-1]
    return hit(im,t,a,{48:.10,60:.015,72:.045,80:.015}[a],6,{48:18,60:4,72:9,80:4}[a],.005 if a in(48,72) else 0,ex=.10 if a==72 else 0)
def aim(t):                                                                  # 108-119: the red spot comes in from the right and stops on the first key
    q=out(lin(t,107,116),2.4); x1,y1=KEY(t,0); x=mix(2050,x1+6,q)+(rnd(t*3.1)-.5)*(9 if t<117 else 3); y=mix(560,y1-8,q)+(rnd(t*5.3)-.5)*(9 if t<117 else 3); im=screen(steel(t,band=.7),*lamps(t,ALL(1.),1.,1.)); return hit(dot(im,x,y,1.,t),t,108,.03,5,5,.002,ex=0)
def bang(t):                                                                 # 120-135: two shots
    a=120 if t<128 else 128; i=0 if a==120 else 1; q=t-a
    if q==0: return hit(fire(14 if i==0 else 24),t,a,.06,5,14,.006,ex=.1)
    fl=[0,1.5,.75,.33,.12,.04,0,0][q]; k2=1.+.10*(rnd(t*7.7)-.5) if i==0 else 0.; v=.6 if t==121 else 1.; im=steel(t,band=.6,flash=fl*.6); im=screen(im,*lamps(t,ALL(v),0.,k2)); x,y=KEY(t,i); im=smoke(im,q-1,x,y,31+i); c,al=glass(t,.55+.52*fl); im=im*(1-al)+c; h=np.clip(c-.72,0,1)*al; im=im+blur(h,10,2)*1.0+blur(c*al,60,6)*(.18+.12*fl)
    im=sparks(im,q-1,x,y,150,5+i,58,.25,12,size=2.6); return hit(im,t,a+1,.09,6,26,.008,cx=x,ex=.12)
def slide(t):                                                                # 136-143: the leaves run together
    im=screen(steel(t,band=.6),*lamps(t,ALL(1.),0,0)); return hit(im,t,136,.02,4,4+(t-136)*1.6,.0,ex=0)
def clash(im,q,x):                                                           # steel hits steel: the joint glows for four frames, sparks leave it to both sides
    if q<4:
        n=cv2.GaussianBlur(np.random.default_rng(77).random((VH,1)).astype(F32),(1,55),sigmaX=.1,sigmaY=9); n=(n-n.min())/(n.max()-n.min()); n=.12+1.2*n**2.2; dx=np.abs(np.arange(W,dtype=F32)-x)[None]; k=[1.,.5,.2,.07][q]
        im=im+(np.exp(-(dx/2.6)**2)*n*1.7*k)[...,None]*F32((.80,.95,1.))+(np.exp(-dx/15)*n*.42*k)[...,None]*F32((.30,.62,1.))+(np.exp(-dx/120)*.20*k)[...,None]*F32((.35,.60,1.))
    for g,a in ((9,0.),(10,math.pi)): im=sparks(im,q+1,x,401,85,g,66,.12,13,1.0,a,size=1.8,line=760)
    return im
def shut(t):                                                                 # 144-167: closed; the sentence now says the opposite; at 156 it turns red
    q=t-144; v=([0.,0.,1.5,.2,1.2,1.]+[1.]*30)[q]; red=t>=156
    if red: v={156:1.7,157:.2,158:1.1,159:.36}.get(t,.52)
    im=steel(t,base=.92*(1-.35*lin(t,154,160)),band=.65,flash=[.8,.4,.18,.07][q] if q<4 else 0); im=screen(im,*lamps(t,ALL(v),0,0,HOT if red else COLD,.74 if red else .62,(1.7,.7),2.2 if t>156 else 1.)); x=proj(t,(ST.SX,0,0))[0]
    im=smoke(clash(im,q,x),q,x,401,12,300,.25); return hit(im,t,144 if t<156 else 156,.13 if t<156 else .03,8,34 if t<156 else 6,.009 if t<156 else .003,cx=x,ex=.25 if t<156 else 0)
def alarm(t):                                                                # 240-251: 2028, red alarm light goes round, there is no pause key any more
    a=layer('S',t); q=t-240; bt=.5+.5*math.cos((q-3)/12*2*math.pi); y=(a[...,0]*.20+a[...,1]*(.25+1.1*bt))*.62; g=G.film(np.repeat(y[...,None],3,2),1.); g=G.finish(g,y,bloom=.6,seed=t); l=g@F32((.1,.55,.35)); im=l[...,None]*F32((.10,.08,1.))*1.15+np.clip(l-.55,0,1)[...,None]*F32((.5,.55,.2)); C_,K_=lamps(t,ALL(1.),0,0,HOT,.62); return hit(screen(im,C_),t,240,.06,6,14,.005,ex=.1)
# ---------- film
def fire(k): return shot('fire',k,1.20,120,150)
def years(t):                                                                # 0-7: last act's counter runs backwards; 8-11: through the digits into 2023
    if t>=8: return hit(through(dario(12),'2023',t-8,0,4),t,8,.03,4,8,.005,ex=.1)
    im=redfield().copy(); v=[8,8,7.35,6.35,5.35,4.35,3.45,3.][t]; px=270; f=font('M',px); w=f.getlength('0')*1.04; x0=960-1.5*w; hh=px*1.25; n=9 if 1<t<7 else 1; m=0
    for o in np.linspace(-.42,.42,n) if n>1 else (0,):
        u=v+o
        def go(d):
            for i,ch in enumerate('202'): d.text((x0+i*w,401),ch,font=f,fill=255,anchor='mm')
            for c in range(1,10): d.text((x0+3*w,401+(c-u)*-hh),str(c),font=f,fill=255,anchor='mm') if abs(c-u)<1.3 else None
        m=m+mask(go,(VH,W))/n
    m[:int(401-px*.62)]=0; m[int(401+px*.62):]=0; im=ink(im,m,(1,.957,.933)); im=im+blur(np.repeat(m[...,None],3,2),40,5)*F32((.05,.06,.35))
    if 0<t<8: im=tape(im,t)
    return hit(im,t,0,.10,5,20,.007,ex=.3)
def tape(im,t):                                                              # a cassette running backwards: torn bands, slipped colour
    r=np.random.default_rng(t*7+3); o=im.copy()
    for k in range(5):
        y0=int(r.integers(0,VH-90)); h=int(r.integers(14,80)); d=int(r.normal(0,46)); o[y0:y0+h]=np.roll(im[y0:y0+h],d,1)
        if k<3: yy=y0+h//2; n=(r.random((10,W))>.86).astype(F32); n=cv2.GaussianBlur(n,(0,0),sigmaX=5,sigmaY=.6)*2.2; o[max(0,yy-5):yy+5]+=n[:min(10,VH-max(0,yy-5)),:,None][:o[max(0,yy-5):yy+5].shape[0]]
    o=np.dstack([np.roll(o[...,0],7,1),o[...,1],np.roll(o[...,2],-7,1)]); o[::3]*=.86
    m=mask(lambda d:[d.polygon([(150+i*46,70),(150+i*46,118),(110+i*46,94)],fill=255) for i in (0,1)],(VH,W)); return ink(o,m,(1,1,1),.95 if t%2 else .75)
def dario(t):                                                                # 12-23: who he is: the name plate is in the shot
    k=2+(t-12); e=io(lin(t,13,20)); im=doc(shot('dario',k,1.5*(1+.012*e),0,mix(74,183,e)),t); return hit(im,t,12,.05,6,10,.004,ex=.12)
HX,HY=1400,470                                                               # the raised hand stands at the same place in all three shots
def hands(t):                                                                # 24-31: three witnesses raise their right hands
    q=t-24; s=3.05*(1+.006*q); im=doc(shot('oath',33+q*1.9,s,697-HX/s,297-HY/s),t); return hit(im,t,24,.05,5,8,.003,ex=.1) if t>=24 else im
def swear(t): q=t-32; s=1.13*(1+.004*q); return hit(np.clip(shot('swear',6+q*1.9,s,1750-HX/s,1080-HY/s,flip=True)*1.22-.012,0,1.2),t,32,.05,5,8,.003,ex=.12)
def metal(t): q=t-40; s=1.95*(1+.004*q); return hit(np.clip(shot('asm6',67+q,s,1365-51*q-HX/s,432-HY/s,turn=True)*1.18-.01,0,1.2),t,40,.06,5,10,.004,ex=.14)
def laser(t): q=t-96; s=1.24*(1+.004*q); return hit(shot('laser',3+q,s,960-960/s+5,475-401/s)*1.08,t,96,.07,6,10,.004,ex=.12)
# ---------- 168-239: one more part of the machine for every generation
GEN=[(168,176,'5','asm1',lambda q:7+q*1.6,1.38,262,170),(176,184,'6','asm2',lambda q:6+q*3.4,1.38,262,110),(184,192,'7','asm3',lambda q:16+q*1.9,1.38,262,230),(192,204,'8','asm4',lambda q:24+q*2.0,1.38,262,150),(204,216,'9','asm5',lambda q:22+q*2.6,1.38,262,160),(216,224,None,'asm6',lambda q:37+q*1.6,1.38,262,330),(224,232,None,'asm7',lambda q:48+q*1.3,1.38,262,190),(232,240,'800','t3',lambda q:18+2*q,3.10,12,66)]
ROLL={216:10,217:14,218:21,219:33,220:52,221:80,222:118,223:166,224:221,225:284,226:352,227:424,228:501,229:583,230:668,231:744}
import crt
FPX=D+'fonts/'
@lru_cache(64)
def green(s,x,y,g=15.,bright=1.):                                            # the same phosphor letters as in act two, latin
    f=[p for p in sorted(os.listdir(FPX)) if p.endswith('400-normal.woff2') and 'latin' in p and 'ext' not in p][0]; F=ImageFont.truetype(FPX+f,12); w=int(F.getlength(s))+2; i=Image.new('L',(w,14),0); d=ImageDraw.Draw(i); d.fontmode='1'; d.text((0,0),s,font=F,fill=255); b=(np.asarray(i)>128).astype(F32); ys=np.where(b.any(1))[0]; b=b[ys[0]:ys[-1]+1]
    h=b.shape[0]; row,col=g*.94,g*.66; im=np.zeros((VH,W,3),F32); yy,xx=np.mgrid[0:int(h*g*1.02+60),0:int(w*g+60)].astype(F32); u=(xx-30)/g; v=(yy-30)/(g*1.02); iu=np.floor(u).astype(int); iv=np.floor(v).astype(int); ok=(iu>=0)&(iu<w)&(iv>=0)&(iv<h); a=np.zeros_like(xx); a[ok]=b[iv[ok],iu[ok]]
    a=cv2.GaussianBlur(a,(0,0),g*.10); cx=((xx-30)/col)%1-.5; cy=((yy-30)/row*1.0)%1-.5; I=a*np.exp(-.5*((cx/.36)**2+(cy/.40)**2))*1.22*bright
    c=np.dstack([np.interp(I,crt.RAMP[:,0],crt.RAMP[:,q]) for q in (3,2,1)]).astype(F32); X,Y=int(x)-30,int(y)-c.shape[0]//2; y0,y1=max(0,Y),min(VH,Y+c.shape[0]); x0,x1=max(0,X),min(W,X+c.shape[1]); im[y0:y1,x0:x1]=c[y0-Y:y1-Y,x0-X:x1-X]; return im+blur(im,6,1)*.45*F32((.55,1.,.55))+blur(im,26,4)*.45*F32((.45,1.,.5))
def build(t):
    a,b,n,d,kf,s,x0,y0=[g for g in GEN if g[0]<=t<g[1]][0]; q=t-a; s=s*(1+.004*q); im=shot(d,kf(q),s,x0,y0)*1.10; im=grain(im+(im-blur(im,2.2))*.7,t,.030)*F32((1.04,.98,.92)) if d=='t3' else im
    if n is None: n=str(ROLL[t])
    im=im*(1-.45*np.clip((np.mgrid[0:VH,0:W][0]-520)/282,0,1)[...,None].astype(F32)); g=green('CLAUDE '+n,96,690,15.,1.45 if q==0 or 216<=t<232 else 1.12 if q==1 else 1.); dk=np.clip(blur(g.max(2),16,4)*2.6,0,1)[...,None]; im=im*(1-.62*dk)+g
    return hit(im,t,a,.07 if a in(168,192,232) else .045,5,12 if a in(168,192,232) else 8,.004,ex=.14)
GENS={g[3]:g[5] for g in GEN}
# ---------- 2028
def office(t):                                                               # 252-263: somebody holds up a hand: stop
    q=t-252; s=mix(1.42,1.66,out(q/11,1.6)); im=shot_(pic1('备用/办公室里举手喊停.jpg'),s,1855-HX/s,340-HY/s); bt=.5+.5*math.cos((q-1)/12*2*math.pi); l=im.mean(2,keepdims=True); im=im*(.62-.25*bt)+l*F32((.05,.04,1.))*(.35+.95*bt); return hit(grain(im,t),t,252,.06,6,12,.004,ex=.12)
def shot_(im,s,x0,y0,mode=cv2.BORDER_REFLECT): return cv2.warpAffine(im,F32([[s,0,-x0*s],[0,s,-y0*s]]),(W,VH),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderMode=mode)
def switch(k,s=1.55,x=760,y=470,red=.0):
    im=shot('switch',k,s,x-960/s,y-401/s); g=im.mean(2,keepdims=True); im=im*.62+g*.38*F32((1.12,1.,.88)); return np.clip(im,0,1)**1.15*1.18*vig(.5)
def pull(t):                                                                 # 264-271: the contact closes at 268, a small arc; the lights start to go at 272
    q=t-264; im=switch([0,0,1,2,4,4,5,6][q],1.45*(1+.004*q),705,430); x,y=960+(914-705)*1.45,401+(479-430)*1.45
    if q>=4: a=[1.,.35,.7,.15][q-4]; yy,xx=np.mgrid[0:VH,0:W].astype(F32); r2=(xx-x)**2+(yy-y)**2; im=im+(np.exp(-r2/(2*11**2))*1.6+np.exp(-r2/(2*80**2))*.45)[...,None]*F32((1.,.82,.62))*a; im=sparks(im,q-4,x,y,46,12,30,.15,7,size=1.8,col=((1.,.72,.45),(1.,.95,.9)))
    return hit(grain(im,t),t,264,.08,6,18,.006,ex=.10)
VX,VY=1373,753                                                               # vanishing point of both corridor pictures
@lru_cache(None)
def rad(fs,soft):                                                                 # how near every pixel of the corridor is (1/depth), and which pixels are floor
    yy,xx=np.mgrid[0:1536,0:2720].astype(F32); dx=np.abs(xx-VX); fl=np.clip(((yy-VY)/fs-dx)/soft+.5,0,1); r=np.maximum(np.maximum(dx,(VY-yy)/1.12),1.)/1360; rf=np.maximum((yy-VY)/.57,1.)/1360; return r,rf,fl
def corridor(n,s,lit,x=960,y=380):                                           # lit: brightness of the zones, from the far end to the near end; light spills a little into the next zone, the floor mirrors lamps that hang further away
    im=pic1(n); r,rf,fl=rad(*((.57,14) if '2026' in n else (.90,70))); ed=[0,.085,.20,.45,9.]; u=np.linspace(.0005,2.4,4096,dtype=F32); L=np.zeros_like(u); P=L*0
    for (a,b),v in zip(zip(ed,ed[1:]),lit):
        on=1/(1+np.exp(np.clip((u-b)/(.004+b*.025),-60,60))); on=on-(1/(1+np.exp(np.clip((u-a)/(.004+a*.025),-60,60))) if a>0 else 0); sp=np.where(u<a,.42*np.exp(-np.clip(a/u-1,0,50)/.20),0)+np.where(u>b,.42*np.exp(-np.clip(1-b/u,0,1)/.13),0); L=L+on*v; P=np.maximum(P,sp*v)
    L=np.maximum(L,P); f=lambda r:np.interp(r,u,L).astype(F32); g=f(r)*(1-fl)+(f(rf)*.30+f(rf*.27)*.70)*fl
    return shot_(im*g[...,None],s,VX-x/s,VY-y/s)
def lightsout(t):                                                            # 272-287: the rows go dark from the far end towards us
    q=t-272; k=q//4; r=q%4; f=lambda i:1. if i>k else ([1.6,.30,.8,.0][r] if i==k else 0.); im=corridor('机房_2026.jpg',.78*(1+.006*q),[f(i) for i in range(4)])*1.45; return hit(grain(im,t),t,272+4*k,.03,4,8,.003,ex=0)
SK=[(504,1027),(778,1027)]
def eyes(t):                                                                 # 288-335: black; one red point; the skull comes out of the dark
    q=t-288; s=1.12*(1+.0032*q); u=q/47*7.; k=min(6,int(u)); f=u-k; DX=[0,2,4,5,6,8,10,16]; mv=lambda i:cv2.warpAffine(src('skull',i),F32([[1,0,-DX[i]],[0,1,0]]),(1920,1080),borderMode=cv2.BORDER_CONSTANT); im=mv(k)*(1-f)+mv(k+1)*f
    r=np.clip((im[...,2]-np.maximum(im[...,0],im[...,1])*1.05)*2.4,0,1); r=cv2.GaussianBlur(r,(0,0),2.); met=im*(1-r[...,None]); on1=0 if q<10 else [1.3,.2,1.1,.5][q-10] if q<14 else 1.; on2=0 if q<22 else [1.3,.15,1.2,.5][q-22] if q<26 else 1.; gx=np.where(np.arange(1920)[None]<965,on1,on2).astype(F32)[...,None]
    rise=lin(q,25,46)**1.6; red=im[...,2:3]*F32((.09,.07,1.))*(1-rise)+im*rise; o=red*r[...,None]*gx*1.5+met*rise*1.12; o=shot_(o,s,962-960/s,470-392/s,cv2.BORDER_CONSTANT); rr=np.clip(o[...,2]-np.maximum(o[...,0],o[...,1]),0,1)[...,None]*F32((.08,.06,1.)); o=o+blur(rr,16,3)*1.0+blur(rr,70,8)*1.3; return grain(o,t,.008)
EY=[(756,460),(1167,460)]
@lru_cache(None)
def bigstop():                                                               # the character, as tall as the picture
    f=ImageFont.truetype(FT+'noto-sans-sc-chinese-simplified-900-normal.woff2',1500); i=Image.new('L',(W*2,VH*2),0); ImageDraw.Draw(i).text((W,VH),'停',font=f,fill=255,anchor='mm'); a=np.asarray(i); ys,xs=np.where(a>128); k=742/(ys.max()-ys.min()); cx,cy=(xs.max()+xs.min())/2,(ys.max()+ys.min())/2; return cv2.warpAffine(a,F32([[k*1.12,0,W/2-cx*k*1.12],[0,k,VH/2-cy*k]]),(W,VH),flags=cv2.INTER_AREA).astype(F32)/255
def walk(t): q=t-336; s=1.22*(1+.003*q); k=int(mix(12,46,q/23.)); return shot('walk',42 if k==41 else k,s,1010-960/s,mix(300,18,io(q/20.)))*1.12   # frame 41 of the print is scratched
@lru_cache(None)
def pieces():                                                                # only the character itself breaks: cells of glass, finer near the hole he makes
    g=np.random.default_rng(4); m=bigstop(); ip=np.array([985.,430.]); a=g.random(190)*6.283; r=30+620*g.random(190)**1.35; pts=np.c_[ip[0]+np.cos(a)*r,ip[1]+np.sin(a)*r*.9]; yy,xx=np.mgrid[0:VH,0:W]; lab=cKDTree(pts).query(np.c_[xx.ravel(),yy.ravel()])[1].reshape(VH,W); o=[]
    for k in range(len(pts)):
        c=(lab==k)&(m>.5)
        n,L,S,_=cv2.connectedComponentsWithStats(c.astype(np.uint8))
        for j in range(1,n):
            if S[j,4]<120: continue
            x0,y0,w,h=S[j,:4]; x0,y0,x1,y1=max(0,x0-7),max(0,y0-7),min(W,x0+w+7),min(VH,y0+h+7); mm=(L[y0:y1,x0:x1]==j).astype(F32); ys,xs=np.where(mm>0); sm=cv2.GaussianBlur(mm,(0,0),1.8); mm,inn=np.clip((sm-.5)*2.4+.5,0,1),np.clip((sm-.80)*3.4+.5,0,1); ce=np.array([xs.mean()+x0,ys.mean()+y0]); d=ce-ip; q=np.linalg.norm(d)+1; o.append(dict(b=(y0,y1,x0,x1),m=mm,e=np.clip(mm-inn,0,1),c=ce,d=d/q,v=16+5200/(q+130)*(.6+.8*g.random()),w=(g.random()-.5)*.16,z=.02+.16*g.random()**2.2,g=g.random(),f=g.random()*2-1))
    return sorted(o,key=lambda s:s['z'])
def smash(top,back,p):                                                       # slabs with a real edge: the side facing the middle of the picture is visible, the back is nearer to the vanishing point
    im=back*mix(.35,1.,lin(p,0,5)); P=[]
    for s in pieces():
        y0,y1,x0,x1=s['b']; z=1+s['z']*p; a=s['w']*p; c=s['c']+s['d']*s['v']*p*(1+.015*p)+np.array([0,.5*p*p]); sq=max(.12,abs(math.cos(s['f']*p*.42))); ca,sa=math.cos(a)*z,math.sin(a)*z; M=np.array([[ca*sq,-sa],[sa*sq,ca]]); cx,cy=s['c'][0]-x0,s['c'][1]-y0; r=c-np.array([960.,401.]); th=-r/960.*(26+20*z)*min(1,.35+p*.3)*(1.15-.5*sq); n=max(3,int(np.abs(th).max()/2.0)+2); m_=np.abs(th).max()+4
        q=(np.array([[0,0],[x1-x0,0],[x1-x0,y1-y0],[0,y1-y0]])-[cx,cy])@M.T+c; X0,Y0=np.floor(q.min(0)-m_).astype(int); X1,Y1=np.ceil(q.max(0)+m_).astype(int); X0,Y0,X1,Y1=max(0,X0),max(0,Y0),min(W,X1),min(VH,Y1)
        if X1-X0<3 or Y1-Y0<3: continue
        A=F32([[M[0,0],M[0,1],c[0]-X0-M[0,0]*cx-M[0,1]*cy],[M[1,0],M[1,1],c[1]-Y0-M[1,0]*cx-M[1,1]*cy]]); P.append((s,A,(X0,Y0,X1,Y1),th,n,sq,p,(y0,y1,x0,x1)))
    sh=np.zeros((VH//2,W//2),F32)                                              # one soft shadow for all of them
    for s,A,(X0,Y0,X1,Y1),*_ in P:
        hx,hy=int(X0+16+p*3)//2,int(Y0+24+p*4)//2; m=cv2.warpAffine(s['m'],A*F32([[.5],[.5]]),((X1-X0)//2,(Y1-Y0)//2)); y1_,x1_=min(VH//2,hy+m.shape[0]),min(W//2,hx+m.shape[1])
        if y1_>hy and x1_>hx: v=sh[hy:y1_,hx:x1_]; np.maximum(v,m[:y1_-hy,:x1_-hx],out=v)
    im=im*(1-.55*cv2.resize(cv2.GaussianBlur(sh,(0,0),4+p*.5),(W,VH)))[...,None]
    for s,A,(X0,Y0,X1,Y1),th,n,sq,p,(y0,y1,x0,x1) in P:
        wz=(X1-X0,Y1-Y0); R_=im[Y0:Y1,X0:X1]; l=.55+.45*s['g']
        for i in range(n,0,-1):                                                # the edge, from the back to the front
            B_=A.copy(); B_[:,2]+=th*i/n; m=cv2.warpAffine(s['m'],B_,wz)[...,None]; k=i/n; R_[:]=R_*(1-m)+m*F32((.16,.13,.62))*(l*(.78-.50*k))
        m=cv2.warpAffine(s['m'],A,wz)[...,None]; tx=cv2.warpAffine(top[y0:y1,x0:x1],A,wz,borderMode=cv2.BORDER_REPLICATE); e=cv2.warpAffine(s['e'],A,wz)[...,None]; gl=abs(math.cos(s['f']*p*.42+s['g']*3)); lum=.62+.75*sq*s['g']+(1.7 if gl>.985 else 0); yy=np.linspace(1.12,.86,wz[1],dtype=F32)[:,None,None]
        R_[:]=R_*(1-m)+(tx*lum*yy+F32((.07,.07,.10))*(1-sq))*m+e*F32((.70,.72,1.))*.55
    return im
def stopframe(t):                                                            # the character is a lit screen, his shadow grows on it
    m=bigstop(); e=np.clip(cv2.dilate(m,np.ones((7,7)))-m,0,1); w=walk(t); l=np.clip(w.mean(2,keepdims=True)*1.3,0,1); ins=w*1.08+(1-l)*F32((.05,.04,.40)); im=ins*m[...,None]+w*F32((.10,.08,.16))*(1-m[...,None])*.9; g=blur(ins*m[...,None],40,5); return im+g*(1-m[...,None])*.30+e[...,None]*F32((.90,.92,1.))*.9
def stop(t):                                                                 # 336-347 the word; 348-359 he walks through it
    if t<348: return hit(stopframe(t),t,336,.20,7,30,.010,ex=.4)
    q=t-348; im=smash(stopframe(347),walk(t),[.4,2.2,3.6,4.7,5.6,6.5,7.5,8.7,10.1,11.7,13.5,15.5][q]); return hit(sparks(im,q,985,430,120,77,52,.2,10,size=2.4,col=((.3,.3,1.),(.9,.9,1.))),t,348,.10,8,30,.009,ex=.3)
def again(t):                                                                # 360-367: the switch again, three times, nothing
    q=t-360; j,k=((0,[0,2,4]),(1,[0,2,4]),(2,[1,4]))[0 if q<3 else 1 if q<6 else 2]; r=q-j*3; return hit(grain(switch(k[r],1.60+.42*j,745+75*j,440+18*j)*.80,t),t,360+j*3,.08,3,22,.007,ex=0)
def liquid(t): q=t-368; s=1.0+.010*q; return hit(np.clip(shot('t1000_big',3+q,s,960-960/s,0)*.96,0,1.2),t,368,.07,5,14,.005,ex=.05)
def lightson(t):                                                             # 376-383: the lights come back by themselves; the corridor is full
    q=t-376; f=lambda i:0. if q<i*2 else [1.7,.8][q-i*2] if q-i*2<2 else 1.; im=corridor('机房_2029.jpg',.76*(1+.008*q),[f(i) for i in range(4)])*1.25; return hit(grain(im,t),t,376,.05,5,12,.004,ex=0)
def smokeman(t): q=t-384; s=.86*(1+.010*q); return hit(shot('smoke',18+q*2.1,s,1130-960/s,1130-430/s-95*io(q/11.))*1.08,t,384,.07,6,12,.004,ex=.15)
def rush(t):                                                                 # 396-407: straight down the corridor between them
    q=t-396; z=math.exp(mix(0,math.log(2.7),inn((q+.3)/11.3,1.35))); im=corridor('机房_2029.jpg',.76*z,[1,1,1,1])*1.35; im=zoomblur(im,960,380,.02+.17*(q/11)**1.3,28); return hit(grain(im,t),t,396,.05,5,10,.004,ex=.1)
def face(t):                                                                 # 408-415: the face comes off, into the eye, and the eye becomes the red field of the next year
    q=t-408; k=[1,4,7,16,28,41,52,58][q]; z=[1.51,1.52,1.54,1.57,1.64,2.10,4.4,12.][q]; fx,fy=[(960,540),(960,540),(958,536),(950,530),(908,520),(778,508),(539,496),(484,494)][q]; im=shot('morph',k,z,fx-960/z,fy-401/z)*1.03
    if q>=5: im=zoomblur(im,[0,0,0,0,0,634,814,960][q],401,[.10,.30,.45][q-5],24)
    if q==7: im=im*.32+redfield()*1.0
    return hit(im,t,408,.05,4,14,.005,ex=.12)
def pic4(t):
    if t<12: return years(t)
    if t<24: return dario(t)
    if t<32: return hands(t)
    if t<40: return swear(t)
    if t<48: return metal(t)
    if t<96: return promise(t)
    if t<108: return laser(t)
    if t<120: return aim(t)
    if t<136: return bang(t)
    if t<144: return slide(t)
    if t<168: return shut(t)
    if t<240: return build(t)
    if t<252: return alarm(t)
    if t<264: return office(t)
    if t<272: return pull(t)
    if t<288: return lightsout(t)
    if t<336: return eyes(t)
    if t<360: return stop(t)
    if t<368: return again(t)
    if t<376: return liquid(t)
    if t<384: return lightson(t)
    if t<396: return smokeman(t)
    if t<408: return rush(t)
    if t<416: return face(t)
    if t<424: return hit(roll(redfield(),8,9,lin(t,417,421)),t,416,0,1,10,0,ex=0)
    return np.zeros((VH,W,3),F32)
TAGS=[(12,48,'2023.07'),(48,96,'2023.09'),(96,168,'2026.02'),(240,416,'2028')]
SUB=[(289,'它'),(295,'它绝对'),(317,'它绝对不会')]
def ltag(s,dx=0): return mask(lambda d:d.text((104+dx,TY),s,font=font('M',50),fill=255,anchor='lm'))
def subtitle(t):
    s=[x for a,x in SUB if t>=a]
    if not s or t>=336: return None
    f=font('S',66); w=f.getlength('它绝对不会停')*1.12; x0=960-w/2
    def go(d):
        x=x0
        for ch in s[-1]: d.text((x,878),ch,font=f,fill=255,anchor='ls'); x+=f.getlength(ch)*1.12
    return mask(go)
def full4(t):
    im=np.zeros((H,W,3),F32); im[BAR:BAR+VH]=np.clip(pic4(t),0,1)
    for a,b,s in TAGS:
        if a<=t<b and not 288<=t<336: im=ink(im,ltag(s,(rnd(t*7)-.5)*26 if t<a+4 else 0),RED,1. if t<b-3 or b!=416 else (b-t)/4.)
    m=subtitle(t)
    if m is not None: im=im+blur(np.repeat(m[...,None],3,2),10,2)*.25; im=ink(im,m,(1,1,1))
    return im
if __name__=='__main__':
    o=sys.argv[1]; os.makedirs(o,exist_ok=True); kind=sys.argv[3] if len(sys.argv)>3 else 'full'
    for k in [int(x) for x in sys.argv[2].split(',')]: cv2.imwrite(f'{o}/{k:04d}.jpg',(np.clip(full4(k) if kind=='full' else pic4(k),0,1)*255).astype(np.uint8),[1,94])
