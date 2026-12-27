# 0:04:00-0:06:00, black, 48 frames -> work/pl/t/. Three rows, all of them in the picture, none a subtitle:
#   ANTHROP\C        lettering and entrance of the 1984 title: red, flies in from far away at a steady speed and stops dead
#   SAFETY FIRST     lettering of JUDGMENT DAY, 1991: brushed steel, a band of light runs across it
#   为了谁的安全？     small, white, quiet. Then 谁 turns red, the sign loses its power, and only the backslash stays lit
import sys,os,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from glyphs import line,LAT,RED84
cv2.setNumThreads(1);HERE=os.path.dirname(os.path.abspath(__file__))
K=2;W,H=1920,1080;Y0,Y1=139,941;HH=Y1-Y0;X=np.arange(W*K,dtype=np.float32)[None]/K;Y=(np.arange(HH*K,dtype=np.float32)/K+Y0)[:,None]      # twice the size, picture area only
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s*K)
def big(a,s):                                             # wide blur, done small
    d=8;b=cv2.resize(a,(W*K//d,HH*K//d),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(b,(0,0),s*K/d,borderType=cv2.BORDER_CONSTANT);return cv2.resize(b,(W*K,HH*K),interpolation=cv2.INTER_LINEAR)
sm=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
rnd=lambda n:(np.sin(n*127.1+311.7)*43758.5453)%1
dec=lambda f,a,d,n=2.:0. if f<a or f>=a+d else (1-(f-a)/d)**n
S1,S2=2.16,.813;T1,T2,B3=306,556,768                      # size of rows 1 and 2, their tops, base line of row 3: rows 1 and 2 come out equally wide
def row(t,s,tab,gap,top):
    m,pos,w=line(t,s*K,tab,gap);x=960-w/K/2;o=np.zeros((HH*K,W*K),np.float32);a=int(round((x-2*s)*K));b=int(round((top-2*s-Y0)*K));o[b:b+m.shape[0],a:a+m.shape[1]]=m;return o,[(c,x+p/K,x+q/K) for c,p,q in pos]
A,pa=row('ANTHROP\\C',S1,RED84,3.7,T1);S,ps=row('SAFETY FIRST',S2,LAT,9,T2)
xb=[p for p in pa if p[0]=='\\'][0];SL=.266;xm=(xb[1]+xb[2])/2;ym=T1+50*S1;D=X-xm-(Y-ym)*SL
BS=A*(np.abs(D)<25.4*S1/2+2.5)*(np.abs(Y-ym)<53*S1);A1=np.clip(A-BS,0,1)                                                       # the backslash alone, and the rest of the name
# ---- small line: Source Han Sans Heavy
FT=ImageFont.truetype(HERE+'/fonts/noto-sans-sc-chinese-simplified-900-normal.woff2',62*K);Q='为了谁的安全？';ls=7*K
def small():
    d=ImageDraw.Draw(Image.new('L',(8,8)));adv=[d.textlength(c,font=FT)+ls for c in Q];b0=FT.getbbox(Q[0]);b1=FT.getbbox(Q[-1]);ink=sum(adv[:-1])+b1[2]-b0[0];x=960*K-ink/2-b0[0];o=[]
    for c,a in zip(Q,adv): i=Image.new('L',(W*K,HH*K),0);ImageDraw.Draw(i).text((x,(B3-Y0)*K),c,font=FT,fill=255,anchor='ls');o.append(np.asarray(i,np.float32)/255);x+=a
    return o
CH=small();WHO=CH[2]
# ---- steel
def relief(m,b):                                          # bevel: which way the edge faces, and how much of an edge it is
    d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5)/K;d=G(d,.5);nx=-cv2.Sobel(d,cv2.CV_32F,1,0,ksize=3)*K/8;ny=-cv2.Sobel(d,cv2.CV_32F,0,1,ksize=3)*K/8;n=np.sqrt(nx*nx+ny*ny)+1e-3;e=(1-sm(d,b*.6,b))*(m>.02);return nx/n*e,ny/n*e,e
nx,ny,ne=relief(S,4.4)
def brush(seed,amp):                                      # long horizontal scratches of several widths
    r=np.random.default_rng(seed);o=np.zeros((HH*K,W*K),np.float32)
    for l,t,a in ((260,.5,.55),(90,.5,.35),(700,1.6,.5),(1500,5.,.35)):
        n=r.standard_normal((HH*K,W*K//8)).astype(np.float32);n=cv2.GaussianBlur(n,(0,0),sigmaX=l*K/8,sigmaY=t*K);n/=n.std();o+=a*cv2.resize(n,(W*K,HH*K),interpolation=cv2.INTER_LINEAR)
    return 1+amp*o/o.std()
PL,FA=np.clip(brush(1,.34),.15,2.4),np.clip(brush(2,.10),.55,1.5)
v=np.clip((Y-T2)/(100*S2),0,1)*np.ones_like(X)
FACE=np.interp(v,[0,.34,.52,.565,.62,1],[.93,.70,.50,.24,.34,.66]).astype(np.float32)                                         # sky, horizon, ground
COL=lambda t:np.stack([np.interp(t,[0,.25,.6,1.],q) for q in ([.30,.66,.95,1.0],[.08,.34,.72,1.0],[.03,.20,.52,.97])],-1).astype(np.float32)       # the blue of the 1991 plate, dark to white (B,G,R)
STEEL=COL(np.clip(FACE*FA,0,1));EDGE=np.clip(.46+.80*(-nx*.45-ny*.85),.03,1.3)                                                # edges lit from the upper left
RED0=np.float32([.012,.012,.87]);RED1=np.float32([.085,.10,1.]);HOT=np.float32([.42,.62,.10])
GL=[(p[1]+4,T2+4,1.) for p in ps if p[0] in 'SER']+[(p[2]-4,T2+100*S2-4,.85) for p in ps if p[0] in 'ATY']+[(p[2]-3,T2+3,.7) for p in ps if p[0] in 'FT']
def star(img,x,y,a,r):                                    # glint with one long slanted ray, as on the 1991 card
    n=int(r*4*K)//2*2+1;c=n//2;yy,xx=np.mgrid[-c:c+1,-c:c+1].astype(np.float32)/K;u=(.55*xx+yy)/np.hypot(1,.55);w=(xx-.55*yy)/np.hypot(1,.55)
    q=np.exp(-np.abs(w)*1.5)*np.exp(-np.abs(u)/(r*.55))+.55*np.exp(-np.abs(u)*1.7)*np.exp(-np.abs(w)/(r*.22))+1.1*np.exp(-(u*u+w*w)/3.);a0,b0=int(round(x*K))-c,int(round((y-Y0)*K))-c;img[b0:b0+n,a0:a0+n]+=a*q
STOP,STEELF,ASK,P1,P2,P3=106,113,121,129,136,142          # one steady pulse of 7.4 frames; the last four are the four metal hits of the Main Title
NAME={106:1.28,107:1.16,108:1.07,121:.42,122:.74,123:.60,129:1.18,130:.26,131:.80,132:.52,136:1.0,137:.10,138:.50,139:.08,142:.34,143:.10}      # how brightly the sign burns
def level(f): return NAME.get(f,(1. if f<ASK else .62 if f<P2 else .15)*(1-.05*rnd(f*9.1)))
def eye(f): return level(f) if f<ASK else 1.+.35*max(dec(f,ASK,5),dec(f,P1,5),dec(f,P2,6))+(.30*(f-P3+1) if f>=P3 else 0)
zoomed=lambda m,z,cy:cv2.warpAffine(m,np.float32([[z,0,960*K*(1-z)],[0,z,(cy-Y0)*K*(1-z)]]),(W*K,HH*K),flags=cv2.INTER_AREA if z<.6 else cv2.INTER_LINEAR)
SOFT=(G(A1,.42),G(BS,.42))
def frame(f):
    I=np.zeros((HH*K,W*K,3),np.float32)
    if f>=STOP-8:
        n=STOP-f;a,b=SOFT
        if n>0:                                           # steady approach: size = 1/(1+0.327 n), as measured on the 1984 trailer; half-frame shutter
            q=[1/(1+.327*max(0,n+t)) for t in np.linspace(-.24,.24,9)];a=sum(zoomed(SOFT[0],z,ym) for z in q)/len(q);b=sum(zoomed(SOFT[1],z,ym) for z in q)/len(q)
        l,e=level(f),eye(f);lit=a*l+b*e;w1,w2=big(lit,46),big(lit,150)
        I+=((w1*.075+w2*.150)*PL)[...,None]*RED1                                                                              # red light on the dark plate behind
        I+=G(lit,3.2)[...,None]*RED0*.20
        for m,x in ((a,l),(b,e)): c=RED0*min(x,1.)+(RED1-RED0)*np.clip((x-1)*2.4,0,1)+HOT*max(0,x-1.18)*.55;I=I*(1-m[...,None])+m[...,None]*c
        if f>=ASK: q=(e-.55);I+=(G(b,7)*.55+big(b,26)*.95+big(b,80)*1.25*PL)[...,None]*RED1*max(0,q)                           # once the sign dims the backslash is an eye
        # ---- steel row: catches the red from above, then its own band of light
        up=np.clip(-ny*.9+.10,0,1)*ne;I+=((w1*1.5+w2*2.2)*(up*1.15+.055*(1-v))*S)[...,None]*RED1*(1. if f<STEELF else .85)
        if f>=STEELF:
            u=np.clip((f-STEELF+.7)/6.,0,1);x0=960-S2*1346/2-70;pos=x0+(S2*1346+260)*(1-(1-u)**1.55);d=X-pos-(Y-T2-40)*.55;wake=sm(-d,-24,90);band=np.exp(-(d/64)**2)*1.7*(1-u)**.45
            pw=1. if f<ASK else {121:.40,122:.70,129:.85,130:.24,136:.60,137:.08,138:.34}.get(f,.55 if f<P2 else .13);dr=.34*np.exp(-((X-(420+(f-STEELF)*34)-(Y-T2)*.55)/110)**2) if f>STEELF+5 else 0.
            L=wake*(.88+band+dr)*pw;face=STEEL*L[...,None]+np.clip(L-.98,0,1.4)[...,None]*np.float32([.55,.55,.52]);ed=np.clip(EDGE*L*1.22,0,1.7)[...,None]*np.float32([1.,.92,.83]);e_=ne[...,None];I+=(face*(1-e_)+ed*e_)*S[...,None]
            I+=(PL*(band*np.exp(-((Y-T2-40)/95)**2)*.095+dr*pw*np.exp(-((Y-T2-40)/90)**2)*.06)*(1-S)*(1-A))[...,None]*np.float32([1.,.66,.42])
            g=np.zeros((HH*K,W*K),np.float32)
            for x,y,k in GL:
                t=(x-x0)/(S2*1346+260);t0=STEELF-.7+6.*(1-(1-np.clip(t,0,.985))**(1/1.55));z=max(0,1-abs(f-t0-.3)/1.9)
                if z>0: star(g,x,y,k*z*1.15,40*k+8)
            if g.max()>0: I+=(g+G(g,3)*.8)[...,None]*np.float32([1.,.96,.92])
    # ---- the question: comes on in three frames, left to right, and never flickers
    if f>=ASK:
        al=[np.clip((f-ASK+1)*1.0-i*.38,0,1) for i in range(7)];t=sum(c*a for i,(c,a) in enumerate(zip(CH,al)) if i!=2);r=np.clip((f-P1+1)/2,0,1);wc=np.float32([.90,.937,.95])
        q=WHO*al[2];I=I*(1-(t+q)[...,None])+t[...,None]*wc*.96+q[...,None]*(wc*.96*(1-r)+(RED1+HOT*.35*dec(f,P1,5))*r);h=dec(f,ASK,9,1.4)
        I+=(G(t+q*(1-r),5)*(.10+.40*h))[...,None]*np.float32([1.,.95,.9])+(G(q,5)*.55+big(q,20)*.9)[...,None]*RED1*r*(1+.8*dec(f,P1,6))
    # ---- shake, slow push, 2x -> 1x
    hit=max(dec(f,STOP,5,1.6),.45*dec(f,ASK,3,1.6),.6*dec(f,P1,4,1.6),.6*dec(f,P2,4,1.6));jx=hit*10*(1 if rnd(f*3.3)>.5 else -1);jy=hit*8*(1 if rnd(f*5.1)>.5 else -1);z=1+.038*np.clip((f-STOP)/37,0,1)
    I=cv2.warpAffine(I,np.float32([[z,0,(960*(1-z)+jx)*K],[0,z,((540-Y0)*(1-z)+jy)*K]]),(W*K,HH*K),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    I=cv2.resize(I,(W,HH),interpolation=cv2.INTER_AREA);I=np.where(I>.90,.90+.10*(1-np.exp(-(I-.90)/.10)),I)                 # soft shoulder instead of a hard clip
    o=np.zeros((H,W,3),np.uint8);o[Y0:Y1]=np.clip(I*255+np.random.default_rng(f).random(I.shape).astype(np.float32),0,255).astype(np.uint8);return o
if __name__=='__main__':
    out=sys.argv[2] if len(sys.argv)>2 else 'work/pl/t';os.makedirs(out,exist_ok=True);a=sys.argv[1] if len(sys.argv)>1 else '96-143'
    for f in [f for s in a.split(',') for f in range(int(s.split('-')[0]),int(s.split('-')[-1])+1)]: cv2.imwrite(f'{out}/{f:04d}.jpg',frame(f),[cv2.IMWRITE_JPEG_QUALITY,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    print('title',a)
