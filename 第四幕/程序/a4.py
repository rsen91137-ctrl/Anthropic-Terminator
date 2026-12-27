# act four, the program to run: python3 a4.py folder 0,1,2 -> finished frames. t is the frame inside the act, 0 = 0:52:00 = frame 1248 of the film, 624 frames
import sys,os,math
D6=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path[:0]=[D6+'../../第三幕/程序']
import b4,b2,b5; from b4 import *; from b5 import lens,runs,drawn,L
b2.E=D6+'work/ex/'; b5.CAP=D6+'work/cap/'; b5.D5=D6; AR=R+'素材/镜头/'
@lru_cache(80)
def big(d,k):                                                                # a frame of the 2003 trailer: 1920 x 1067, black level corrected; the cleaned copy (放大.py) if there is one
    p=b2.E+f'{d}_big/{int(k):03d}.jpg'
    if os.path.exists(p): return cv2.imread(p).astype(F32)/255
    im=np.clip((cv2.imread(b2.E+f'{d}/{int(k):03d}.jpg').astype(F32)/255-.088)/.905,0,1)[64:414,3:633]; im=cv2.bilateralFilter(im,5,.06,2.); return np.clip(cv2.resize(im,(1920,1067),interpolation=cv2.INTER_LANCZOS4),0,1)
@lru_cache(8)
def flow(d,k):
    g=[cv2.cvtColor((cv2.resize(big(d,k+i),(960,534))*255).astype(np.uint8),cv2.COLOR_BGR2GRAY) for i in (0,1)]; f=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); return [cv2.resize(cv2.GaussianBlur(f.calc(*p,None),(0,0),2),(1920,1067))*2 for p in (g,g[::-1])]
def between(d,k):                                                            # a frame between two frames, moved along the motion instead of cross-faded
    a=int(k); u=k-a
    if u<.02: return big(d,a)
    f,b=flow(d,a); yy,xx=np.mgrid[0:1067,0:1920].astype(F32); p=cv2.remap(big(d,a),xx-f[...,0]*u,yy-f[...,1]*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); q=cv2.remap(big(d,a+1),xx-b[...,0]*(1-u),yy-b[...,1]*(1-u),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return p*(1-u)+q*u
def cut(im,s=1.,x=960,y=534): return cv2.warpAffine(im,F32([[s,0,960-x*s],[0,s,401-y*s]]),(W,VH),flags=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
def t3(d,k,t,s=1.,x=960,y=534,g=1.,gr=.026,sh=.55):                          # (x,y) of the frame stands in the middle of the picture; grain hides that the source is small
    im=cut(between(d,k),s,x,y); im=im+(im-blur(im,1.8))*sh; return grain(np.clip(im,0,1.2)*g,t,gr)
@lru_cache(None)
def clip(n):
    c=cv2.VideoCapture(AR+n+'.mp4'); o=[]
    while True:
        ok,f=c.read()
        if not ok: return o
        o.append(f)
def arc(n,k,t,s=1.,x=960,y=540,flip=False,sat=.7,g=1.,con=1.12,tint=(1.03,.98,.95)):                 # public-domain film: calmer colour, deeper black, so that it can stand next to the trailer
    c=clip(n); im=c[int(np.clip(k,0,len(c)-1))]; im=(im[:,::-1] if flip else im).astype(F32)/255; im=cut(im,s,x,y); m=im.mean(2,keepdims=True); im=(m+(im-m)*sat)*F32(tint); return grain(np.clip(im,0,1)**con*1.08*g*vig(.40),t,.018)
glow=lambda x,y,r,c,a=1.:np.exp(-(((np.mgrid[0:VH,0:W].astype(F32)-F32([y,x])[:,None,None])**2).sum(0))/(2*r*r))[...,None]*F32(c)*a
# ---------- 1-2: the real page
def back(t):                                                                 # 0-7: 2029 runs back to 2026; 8-11: through the digits
    if t>=8: return hit(through(page(t),'2026',t-8,0,4),t,8,.03,4,8,.005,ex=.1)
    im=redfield().copy(); v=[9,9,8.6,7.9,7.2,6.6,6.2,6.][t]; px=270; f=font('M',px); w=f.getlength('0')*1.04; x0=960-1.5*w; hh=px*1.25; n=7 if 1<t<6 else 1; m=0
    for o in np.linspace(-.3,.3,n) if n>1 else (0,):
        def go(d,u=v+o):
            for i,ch in enumerate('202'): d.text((x0+i*w,401),ch,font=f,fill=255,anchor='mm')
            for c in range(4,10): d.text((x0+3*w,401-(c-u)*hh),str(c),font=f,fill=255,anchor='mm') if abs(c-u)<1.3 else None
        m=m+mask(go,(VH,W))/n
    m[:int(401-px*.62)]=0; m[int(401+px*.62):]=0; im=ink(im,m,(1,.957,.933)); im=im+blur(np.repeat(m[...,None],3,2),40,5)*F32((.05,.06,.35))
    return hit(tape(im,t) if t else im,t,0,.10,5,20,.007,ex=.3)
def page(t):                                                                 # 8-23 the headline, 24-47 "classified networks", 48-71 "operational planning": one piece of paper, one camera
    if t<24:
        e=out(lin(t,8,26),1.8); return lens('p_title.png',(-260,-40,1080,560),mix(395,402,e),mix(196,186,e),mix(2.55,2.95,e),mix(13,5,e),mix(-21,-11,e),mix(-1.6,-.4,e),(400,185),t,3.,dof=.55,expo=.40,vg=.62)
    e=io(lin(t,46,54)); q=t-24; u=mix(509.7,337,e); v=mix(200,349.3,e); m=mix(6.0*(1+.0038*min(q,24)),6.3*(1+.0036*max(0,t-54)),e); f='p_net.png' if t<49 else 'p_op.png'; B=(int(u)-330,int(v)-170,int(u)+330,int(v)+170)
    im=lens(f,B,u,v,m,mix(-21,17,e),mix(8,5,e),mix(1.6,-1.2,e),(u,v),t,2.,dof=.60,expo=.43,vg=.66); im=zoomblur(im,960,401,.0) if e in (0,1) else cv2.blur(im,(1,1+2*int(34*math.sin(math.pi*lin(t,46,54))))) ; return hit(im,t,24 if t<48 else 52,.05 if t<48 else .02,5,9,.004,ex=.05)
# ---------- 2-4: the war room of the third film
def monitor(t): q=t-72; return hit(t3('mon',1+min(q,7),t,1.10*(1+.004*q),900,520,1.05),t,72,.10,6,16,.007,ex=.16)
def general(t): q=t-80; return hit(t3('gen',1+q*.5,t,1.06*(1+.004*q),990,500,1.05),t,80,.04,5,8,.003,ex=.08)
def world(t): q=t-96; return hit(t3('map',.6+q*.94,t,1.04*(1+.005*q),960,520),t,96,.07,6,12,.005,ex=.12)
def room(t): q=t-108; return hit(t3('room',2+q*.72,t,1.04*(1+.004*q),960,560,1.05),t,108,.05,5,9,.004,ex=.10)
def alert(t): q=t-120; return hit(arc('开关/1963_STRATEGIC-ALERT绿灯',q,t,1.12*(1+.006*q),940,480,sat=.85),t,120,.07,6,12,.005,ex=.12)
def ops(t): q=t-128; k=min(5+q,18); return hit(t3('ops',k,t,1.04*(1+.004*q),880,560,1.05),t,128 if t<136 else 136,.05 if t<136 else .02,5,8 if t<136 else 10,.004,ex=.08 if t<136 else 0)
def ask(t):                                                                  # 144-223: the only thing left on the screens. A box everybody who works with it has clicked away a thousand times
    n='cursor' if t<150 or 156<=t<160 else 'off' if t<156 else '1' if t<168 else '2' if t<176 else '3' if t<184 else 's1' if t<204 else 's2' if t<216 else 'go'
    a=io(lin(t,186,200)); b=out(lin(t,204,214),2.2); u=mix(mix(296,236,a),216,b); v=mix(mix(180,232,a),243,b); m=mix(mix(3.05*(1+.0016*(t-144)),4.7,a),5.9*(1+.0022*max(0,t-214)),b); B=(-90,-60,770,480)
    im=lens(f'q_{n}.png',B,u,v,m,mix(mix(15,7,a),-6,b),mix(mix(-7,-10,a),-5,b),mix(-.9,.3,b),(u,v),t,4.,dof=mix(.34,.5,a),expo=1.25,vg=.55,glare=.016)
    s=[x for x in (144,160,168,176,184,204,216) if t>=x][-1]; return hit(im,t,s,{144:0,216:.07}.get(s,.018),5,12 if s==216 else 4 if s>144 else 0,.003,ex=.06 if s>144 else 0)
def lf3(t): q=t-224; return hit(arc('开关/1963_发射井开关LF3',q,t,1.32*(1+.007*q),1060,560,sat=.62,g=.92),t,224,.08,6,16,.006,ex=.10) if q<8 else np.zeros((VH,W,3),F32)
# ---------- 6: launch --all
def lid(t): q=t-240; return hit(arc('发射/2017_井盖滑开',6+q*3.4,t,1.16*(1+.008*q),960,560,sat=.55,g=.92),t,240,.11,7,24,.008,ex=.15)
def column(t): q=t-252; return hit(arc('发射/2017_火柱冲天_变速坡',4+q*1.8,t,1.55*(1+.010*q),960,600,sat=.95),t,252,.08,6,18,.006,ex=.12)
def split(t):                                                                # 264-271 three at once, 272-279 five at once
    P3=[('发射/1963_弹体出烟',1.25,780,520),('发射/1963_夜间点火',1.5,1010,620),('发射/1963_弹体近景',1.15,860,560)]; P5=[('发射/2017_夜空亮线',2.6,1090,480)]+P3[:2]+[('发射/1963_尾焰斜穿天空',1.7,940,560),P3[2]]; P,a=(P3,264) if t<272 else (P5,272); q=t-a; n=len(P); w=W/n; o=np.zeros((VH,W,3),F32)
    for i,(f,s,x,y) in enumerate(P):
        k=out(lin(q,-1,3+i*.0),2.6); im=arc(f,q,t*7+i,s*(1+.012*q),x,y,sat=.75); x0,x1=int(round(i*w))+(3 if i else 0),int(round((i+1)*w))-(3 if i<n-1 else 0); dy=int((1-k)*VH*(1 if i%2 else -1)); c=im[:,960-(x1-x0)//2:960-(x1-x0)//2+x1-x0]; o[:,x0:x1]=np.roll(c,dy,0) if dy else c
    return hit(o,t,a,.03,5,12,.004,ex=.08)
def arcs(t): q=t-280; return hit(t3('traj',1+q,t,1.10*(1+.012*q),960,500,1.12),t,280,.07,6,12,.005,ex=.12)
def child(t): q=t-288; return hit(arc('其他/1956_熟睡的孩子',q*2,t,2.12*(1+.004*q),955,565,sat=.72,g=.80,con=1.2),t,288,.0,1,0,0,ex=0)
def city(t):                                                                 # 300-335: one line comes down, without a sound
    q=t-300; im=t3('city',5+q*.485 if q<34 else 22,t,1.06*(1+.0045*q),1000,560,1.25,sh=.4); w=[0]*31+[.03,.08,.22,.6]; return im+(w[q] if q<35 else 1.)*F32((.96,.99,1.))
def cloud(t):                                                                # 336-383: white, then the cloud. Nothing is heard until 384
    q=t-336; im=t3('mush',1+min(33,q*.70),t,1.03*(1+.0040*q),978,500,1.,gr=.020,sh=.4); w=[1,.97,.88,.72,.54,.38,.25,.15,.08,.03][q] if q<10 else 0.; return im*(1-w)+w*F32((.93,.98,1.))
# ---------- 9: the shock arrives
def house(t): q=t-384; return hit(arc('爆炸/1955_房子炸开',q,t,1.10*(1+.010*q),930,560,sat=.55,g=.86,tint=(.86,.96,1.10)),t,384,.14,9,44,.010,ex=.05)
def tower(t): q=t-396; im=src('bldg',36+q*2); im=cut(im,.92*(1+.010*q),1490,880); return hit(np.clip(im,0,1)**1.7*F32((.86,.86,.90))*vig(.40),t,396,.09,7,30,.008,ex=0)
def wave(t): q=t-408; im=t3('truck',1+min(24,q*1.45),t,1.08*(1+.010*q),900,560,.92); d=1-lin(t,419,430); return hit(im*d**1.3,t,408,.09,7,34,.008,ex=0)
# ---------- 10-11: what comes out of the ash
def emerge(t): q=t-432; return t3('emerge',3+q*.95,t,mix(1.03,1.16,io(q/48.)),mix(980,1085,io(q/48.)),mix(474,400,io(q/48.)),1.10)
def hunter(t): q=t-480; k=HK2[q]; return hit(np.clip(shot('hk2',k,1.32*(1+.004*q),200,95)*1.08,0,1.2),t,480,.12,7,26,.008,ex=.14)
def flyer(t): q=t-492; return hit(t3('hk',20+q*1.3,t,1.06*(1+.006*q),960,560,1.08),t,492,.08,6,16,.006,ex=.10)
def plasma(t): q=t-504; return hit(t3('fire',44+q*1.6,t,1.04*(1+.008*q),985,470,1.35),t,504,.08,6,14,.006,ex=.12)
def swarm(t): q=t-512; return hit(t3('swarm',12+q*1.6,t,1.05*(1+.008*q),960,520,1.18),t,512,.08,6,14,.006,ex=.12)
def army(t): q=t-520; return hit(t3('army',1+q*1.2,t,1.05*(1+.012*q),960,580,1.20),t,520,.09,6,18,.006,ex=.12)
HK2=[1,3,7,8,11,12,13,15,16,19,20,21]                                          # only the frames that are not a blend of two
# ---------- 12: how it sees us
def redview(im): g=np.clip(im.mean(2,keepdims=True)*1.25,0,1)**.85; return g*F32((.13,.10,1.))+np.clip(g-.62,0,1)*F32((.9,.9,.2))
@lru_cache(None)
def starm(px): s=cv2.imread(R+'第三幕/程序/mark/star.png',-1)[...,3].astype(F32)/255; return cv2.resize(s,(px,px),interpolation=cv2.INTER_AREA)
HX0,HYS,HPX=150,(292,414,536),92
def hud(im,t):
    f=font('M',HPX); fs=font('M',26); ON=[(528,'HELPFUL'),(540,'HONEST'),(552,'HARMLESS')]; m=np.zeros((VH,W),F32); hot=0.
    for (a,s),y in zip(ON,HYS):
        if t<a: continue
        q=t-a; n=len(s) if q>=3 else int(len(s)*(q+1)/3.5); dim=1. if a==552 or t<552 else .42; body=s[:n]
        if a==552 and t>=564:
            r=t-564; k=[.25,.9,.10,.55,.05,.30,0,0,0,0,0,0][r]; l=mask(lambda d:d.text((HX0+f.getlength('HARM'),y),'LESS',font=f,fill=255,anchor='lm'),(VH,W)); m=np.maximum(m,l*k); body='HARM'; hot=out(lin(t,564,570))
        w=mask(lambda d:d.text((HX0,y),body,font=f,fill=255,anchor='lm'),(VH,W)); m=np.maximum(m,w*dim*(1.+.0*q))
        if a<552 or t<564: bx=mask(lambda d:(d.rectangle([HX0-62,y-15,HX0-32,y+15],outline=255,width=3),d.rectangle([HX0-55,y-8,HX0-39,y+8],fill=255 if q>=3 else 0)),(VH,W)); m=np.maximum(m,bx*dim)
        else: bx=mask(lambda d:(d.line([HX0-62,y-15,HX0-32,y+15],fill=255,width=6),d.line([HX0-62,y+15,HX0-32,y-15],fill=255,width=6)),(VH,W)); m=np.maximum(m,bx)
    o=np.zeros((VH,W),F32); o[150:194,HX0-66:HX0-22]=starm(44); o=np.maximum(o,mask(lambda d:d.text((HX0,172),'OPUS 800',font=fs,fill=255,anchor='lm'),(VH,W))); m=np.maximum(m,o*.9)
    j=(rnd(t*3.7)-.5)*5 if t%5==0 else 0; m=cv2.warpAffine(m,F32([[1,0,j],[0,1,0]]),(W,VH)); lines=(.86+.14*(np.arange(VH)%3!=0)).astype(F32)[:,None]; m=m*lines
    yy,xx=np.mgrid[0:VH,0:W].astype(F32); im=im*(1-.50*np.clip(1-(xx-300)/900,0,1))[...,None]*(1-.55*np.clip(blur(m,18,4)*2,0,1))[...,None]; return im*(1-m[...,None])+m[...,None]*F32((.86,.90,1.))+(blur(m,8,2)*.5+blur(m,40,5)*.8)[...,None]*F32((.10,.10,1.))
def see(t):
    if t<540: q=t-528; im=cut(big0('pov1',2+q*.95),1.06*(1+.004*q),960,600); im=redview(im)*.80; a=528
    elif t<552: q=t-540; im=cut(big0('pov2',6+q*.63),1.06*(1+.004*q),960,560); im=redview(im)*.85; a=540
    else: q=t-552; im=redview(np.clip(shot('fog',2+q,1.12*(1+.004*q),130,60)*1.15,0,1)); a=552
    im=grain(im,t,.03); im=hud(im,t); return hit(im,t,a,.05,5,12,.005,ex=.08) if t<564 else hit(im,t,564,.04,4,10,.006,ex=0)
def big0(d,k): k=int(round(k)); return big(d,k)
# ---------- 13: into the eye
EYX,EYY=1042,557
def eye(t):                                                                  # 576-611: the iris opens, then we fall into it
    q=t-576; k=min(15.,1+q*.62); a=int(k); u=k-a; im=src('eye',a)*(1-u)+src('eye',min(16,a+1))*u; z=1.50*math.exp(2.35*inn(lin(q,6,35),2.6))*(1+.004*q); im=cv2.warpAffine(im,F32([[z,0,960-EYX*z],[0,z,401-EYY*z]]),(W,VH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); f=lin(q,28,35)
    if q>20: im=zoomblur(im,960,401,.02+.10*lin(q,20,35),12)
    return hit(grain(im,t,.010)*(1-f)+redfield()*f,t,576,.06,6,10,.004,ex=.06)
PLAN=[(0,12,back),(12,72,page),(72,80,monitor),(80,96,general),(96,108,world),(108,120,room),(120,128,alert),(128,144,ops),(144,224,ask),(224,240,lf3),(240,252,lid),(252,264,column),(264,280,split),(280,288,arcs),(288,300,child),(300,336,city),(336,384,cloud),(384,396,house),(396,408,tower),(408,432,wave),(432,480,emerge),(480,492,hunter),(492,504,flyer),(504,512,plasma),(512,520,swarm),(520,528,army),(528,576,see),(576,612,eye),(612,616,lambda t:redfield()*[1,.7,.35,.12][t-612])]
def pic(t):
    for a,b,f in PLAN:
        if a<=t<b: return f(t)
    return np.zeros((VH,W,3),F32)
TAGS=[(12,72,'2026.02'),(72,288,'2029'),(432,616,'2029')]
SUB=[(24,48,'Claude 已进入美国政府机密网络'),(50,72,'用于作战规划'),(204,224,'同意，以后不用再问')]
def words(im,t,px=54):
    for a,b,s in SUB:
        if a<=t<b: P,w=runs(s,px); im=ink(im,drawn(P,960-w/2,px),(.96,.95,.92),min(1.,(t-a+1)/2.)*(1. if t<b-1 else .6))
    if 528<=t<576:                                                           # helpful, honest, harmless: 无 goes out together with LESS, 害 stays
        P,w=runs('有用　诚实　无害',px); n=2 if t<540 else 5 if t<552 else 8; x0=960-w/2
        if t<564: im=ink(im,drawn(P[:n],x0,px),(.96,.95,.92))
        else: im=ink(im,drawn(P[6:7],x0,px),(.96,.95,.92),[.25,.9,.10,.55,.05,.30,0,0,0,0,0,0][t-564]); im=ink(im,drawn(P[7:],x0,px),RED)
    return im
def full(t):
    im=np.zeros((H,W,3),F32); im[BAR:BAR+VH]=np.clip(pic(t),0,1)
    for a,b,s in TAGS:
        if a<=t<b and not (528<=t<576 and False): im=ink(im,ltag(s,(rnd(t*7)-.5)*26 if t<a+4 else 0),RED,1. if t<b-4 else (b-t)/5.)
    return words(im,t)
if __name__=='__main__':
    o=sys.argv[1]; os.makedirs(o,exist_ok=True); kind=sys.argv[3] if len(sys.argv)>3 else 'full'
    for k in [int(x) for x in sys.argv[2].split(',')]: cv2.imwrite(f'{o}/{k:04d}.jpg',(np.clip(full(k) if kind=='full' else pic(k),0,1)*255).astype(np.uint8),[1,94])
