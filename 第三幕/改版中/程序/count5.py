# act three, 168-239: every model bolts one more part onto the machine; the line at the bottom left is the brand's own: orange star, white serif letters
# star: simple-icons (CC0), drawn to a mask by star_png.js; letters: Source Serif 4 (OFL)
import sys,os,math
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))+'/../b']
import b4; from b4 import *
M5=os.path.dirname(os.path.abspath(__file__))+'/mark/'
WGT=os.environ.get('WGT','600')
WHITE=F32((.961,.976,.980)); ORANGE=F32((.341,.467,.851))                    # FAF9F5 and D97757, the official pair
NAME={168:'3',176:'4.6',184:'5',192:'5.5',204:'5.6',232:'800'}
ROLL5=dict(zip(range(216,232),'6 8 12 20 35 61 98 148 208 275 347 423 502 583 662 739'.split()))
RED8=F32((.10,.11,1.)); EYES=[((608,300),(747,272)),((611,301),(752,271)),((614,300),(755,270)),((614,296),(763,272)),((615,297),(771,276)),((618,299),(778,277)),((623,301),(791,281)),((634,303),(813,287))]   # at 800 the star, the number and the eyes turn red on the same frame
CUTS=sorted(NAME)+[240]; PX,X0,BASE=150,98,734                                # letter size, left edge, baseline (picture area is 802 high)
RX,RY,RW,RH=0,470,1500,332                                                    # the label lives in this window; drawn twice as large, then halved
@lru_cache(None)
def star_(): return cv2.imread(M5+'star.png',-1)[...,3].astype(F32)/255
@lru_cache(None)
def face(px): return ImageFont.truetype(M5+f'source-serif-4-latin-{WGT}-normal.woff2',px)
CAP=-face(PX*2).getbbox('O',anchor='ls')[1]/2.*.975; SD=CAP*1.30; TX=X0+SD+CAP*.27; NX=TX+face(PX*2).getlength('Opus ')/2
def half(a): return cv2.resize(a,(RW,RH),interpolation=cv2.INTER_AREA)
def star(ang,k,smear=0.):                                                    # turned by ang degrees, k times its size, smeared along the turn
    n=1 if smear<.5 else 7; o=0; c=(X0+SD/2-RX)*2,(BASE-CAP/2-RY)*2; s=SD*2*k/1200
    for j in range(n):
        A=cv2.getRotationMatrix2D((600,600),-(ang-smear*(j/(n-1) if n>1 else 0)),s); A[0,2]+=c[0]-600; A[1,2]+=c[1]-600; o=o+cv2.warpAffine(cv2.GaussianBlur(star_(),(0,0),1.6),A,(RW*2,RH*2),flags=cv2.INTER_AREA)
    return half(o/n)
@lru_cache(256)
def word(s,x,dy=0.,k=1.):
    f=face(int(round(PX*2*k))); i=Image.new('L',(RW*2,RH*2),0); ImageDraw.Draw(i).text(((x-RX)*2,(BASE+dy-RY)*2),s,font=f,fill=255,anchor='ls'); return half(np.asarray(i).astype(F32)/255)
def streak(a,h):                                                             # smeared downwards, like a counter wheel
    n=int(h)|1; ker=np.ones((n,1),F32)/n; return cv2.filter2D(a,-1,ker)
def spin(t):                                                                 # angle of the star: a push at every cut, faster and faster while the counter runs, stopped by 800
    a=[c for c in CUTS if c<=t][-1]; q=t-a
    if t<216: return -34*(1-out(min(1,(q+1)/5.),2.2))+1.1*(t-168),(16,7,3)[q] if q<3 else 0.
    v=[7+1.15*j for j in range(16)]
    if t<232: return 1.1*48+sum(v[:t-215]),v[t-216]*.75
    return 1.1*48+sum(v)+22*out(min(1,(q+1)/4.),2.4),(14,6,2)[q] if q<3 else 0.
def label(t):
    a=[c for c in CUTS if c<=t][-1]; q=t-a; roll=216<=t<232; big=a in (168,232)
    k=1+(.20 if big else .15)*max(0,1-q/3.)**1.6 if not (roll and t>216) else 1+.05*((t-216)/15.)
    ang,sm=spin(t); st=star(ang,k,sm); tx=word('Opus',TX)
    if not roll: kn=1+(.10 if big else .06)*max(0,1-q/2.)**1.4; nu=word(NAME[a],NX,0.,round(kn,3)); nu=streak(nu,15)*.45+nu*.62 if q==0 else nu
    else:
        n=ROLL5[t]; p=ROLL5.get(t-1,'5.6'); m=ROLL5.get(t+1,'800'); main=word(n,NX); g=np.maximum(streak(word(p,NX,-74),41),streak(word(m,NX,74),41))
        yy=np.arange(RH,dtype=F32)+RY; w=np.exp(-.5*((yy-(BASE-CAP/2))/74.)**2)[:,None]; nu=np.maximum(streak(main,13)*.40+main*.66,g*.55*w)
    return st,tx,np.clip(nu,0,1),q,big,roll
def full(m): o=np.zeros((VH,W),F32); o[RY:RY+RH,RX:RX+RW]=cv2.GaussianBlur(m,(0,0),.7); return o
def eyes(im,q):                                                              # both eyes flare with the star
    e=[1.9,1.45,1.15,1.,1.,1.,1.05,1.12][q]; yy,xx=np.mgrid[0:VH,0:W].astype(F32); g=0
    for (x,y),z in zip(EYES[q],(.78,1.)):
        r2=(xx-x)**2+(yy-y)**2; g=g+(np.exp(-r2/(2*(8*z)**2))[...,None]*F32((.62,.60,1.))*.95+np.exp(-r2/(2*(24*z)**2))[...,None]*F32((.07,.06,1.))*.62+np.exp(-r2/(2*(80*z)**2))[...,None]*F32((.05,.04,1.))*.15)*z
    return screen(im,np.clip(g*e,0,1))
def count5(t):
    a,b,n,d,kf,s,x0,y0=[g for g in GEN if g[0]<=t<g[1]][0]; q=t-a; s=s*(1+.004*q); im=shot(d,kf(q),s,x0,y0)*1.10
    im=grain(im+(im-blur(im,2.2))*.7,t,.030)*F32((1.04,.98,.92)) if d=='t3' else im
    st,tx,nu,q,big,roll=label(t); S,T,N=full(st),full(tx),full(nu); A=np.maximum(np.maximum(S,T),N); red=t>=232
    if red: im=eyes(np.clip(im,0,1),q)
    yy,xx=np.mgrid[0:VH,0:W].astype(F32); corner=np.clip((yy-430)/330,0,1)**1.3*np.clip(1-(xx-820)/620,0,1); im=im*(1-(.66 if red else .58)*corner)[...,None]; im=im*(1-.45*np.clip(blur(A,20,4)*2.2,0,1))[...,None]
    fl=1.40 if q==0 else 1.16 if q==1 else 1.08 if roll else 1.; hot=(.62,.22)[q] if red and q<2 else 0.; cs=(RED8 if red else ORANGE); cs=cs*(1-hot)+hot; cn=cs if red else WHITE   # on the landing frame it is white-hot, then it cools to red
    M=np.maximum(S,N) if red else S; halo=blur(M,120,8)*(3.4 if q==0 else 2.0 if q==1 else 1.2 if roll or red else .8); lc=F32((.2,.2,3.4)) if red else F32((.5,1.1,3.2)); im=im*(1+halo[...,None]*lc)+halo[...,None]*cs*.05    # its light falls on the metal next to it
    fw=.97 if fl==1. else min(1.12,.97*fl); im=im*(1-S[...,None])*(1-T[...,None])*(1-N[...,None])
    c=S[...,None]*cs*min(fl,1.25); c2=T[...,None]*WHITE*fw; c3=N[...,None]*cn*(fw if not red else min(fl,1.25)); im=im+c+c2+c3
    g=c+c2*.55+c3*(.55 if not red else 1.); im=im+(blur(g,7,2)*.22+blur(g,34,4)*(.52 if red else .36))*(1-.88*A)[...,None]
    return hit(im,t,a,.07 if a in(168,192,232) else .045,5,12 if a in(168,192,232) else 8,.004,ex=.14)
if __name__=='__main__':
    o=sys.argv[1]; os.makedirs(o,exist_ok=True)
    for k in [int(x) for x in sys.argv[2].split(',')]: cv2.imwrite(f'{o}/{k:04d}.jpg',(np.clip(count5(k),0,1)*255).astype(np.uint8),[1,94])
