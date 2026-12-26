# single pieces that can be used in any editing program: python3 layers4.py clips i/n | stills | glass | word | light      (3_出片.sh is not needed first, 1 and 2 are)
import sys; import b4; from b4 import *
O=D+'work/图层/'; what=sys.argv[1]
def pad(im): f=np.zeros((H,W,im.shape[2]),F32); f[BAR:BAR+VH]=np.clip(im,0,1); return f
def wr(p,im,full=False): os.makedirs(os.path.dirname(O+p),exist_ok=True); cv2.imwrite(O+p,np.round(np.clip(im if full else pad(im),0,1)*255).astype(np.uint8),[1,95] if p.endswith('jpg') else [16,4])
def plain(c,a,add=None):                                                     # colour that is already multiplied by its coverage (+ light on top) -> plain colour and alpha, the way editing programs want it
    if add is not None: l=np.clip(add.max(2,keepdims=True),0,1); c=c+add; a=a+(1-a)*l
    return np.dstack([np.where(a>1e-3,c/np.maximum(a,1e-3),0),a])
CL={'01_2028倒带回2023':(0,8),'02_承诺亮起来':(48,96),'03_红点落在暂上':(108,120),'04_第一枪_暂碎':(121,128),'05_第二枪_停碎':(129,136),'06_钢板合上_变红':(136,168),'07_2028红灯扫过钢板':(240,252),'08_伸手喊停':(252,264),'09_1951拉电闸_已调色':(264,272),'10_机房灭灯':(272,288),'11_电闸空拉三下_已调色':(360,368),'12_灯亮回来':(376,384),'13_从机器中间冲过去':(396,408),'14_2028滚成2029':(416,424)}
if what=='clips':                                                            # home-made shots only, no film frame in any of them
    i,n=(int(x) for x in sys.argv[2].split('/')); J=[(k,t,a) for k,(a,b) in CL.items() for t in range(a,b)]
    for k,t,a in J[i::n]: wr(f'c/{k}/{t-a:03d}.jpg',pic4(t))
if what=='stills':
    b4.hit=lambda im,*a,**k:im                                               # no shake
    for n,t,keys in (('钢板_承诺',95,1.),('钢板_近景',119,1.),('钢板_合死',152,0.)):
        s=steel(t,band=.6,star=.6); wr(n+'_字灭.png',s)
        wr(n+('_字和键都亮.png' if keys else '_白字.png'),screen(s,*lamps(t,ALL(1.),keys,keys)))
        if not keys: wr(n+'_红字.png',screen(s*.72,*lamps(t,ALL(.52),0,0,HOT,.74,(1.7,.7),2.2)))
    wr('钢板_近景_只剩停键.png',screen(steel(127,band=.6,star=.6),*lamps(127,ALL(1.),0.,1.))); wr('钢板_近景_空槽.png',screen(steel(135,band=.6,star=.6),*lamps(135,ALL(1.),0,0))); wr('钢板_合死_红灯.png',alarm(243))
    for s in ('2023.07','2023.09','2026.02'): m=ltag(s); wr(f'角标_{s}.png',np.dstack([np.ones((H,W,3),F32)*F32(RED[::-1]),m]),True)
    for i,(a,s) in enumerate(SUB): m=subtitle(a); g=np.clip(m+blur(np.repeat(m[...,None],3,2),10,2)[...,0]*.25*(1-m),0,1); wr(f'字幕_{i+1}_{s}.png',np.dstack([np.ones((H,W,3),F32),g]),True)
if what=='glass':                                                            # the keys flying apart, sparks included, nothing behind them
    for a,i,n in ((120,0,'碎玻璃_第一枪'),(128,1,'碎玻璃_第二枪')):
        for q in range(1,8): t=a+q; c,al=glass(t,.55+.52*[0,1.5,.75,.33,.12,.04,0,0][q]); x,y=KEY(t,i); wr(f'm/{n}/{q-1:03d}.png',plain(c,al,sparks(np.zeros((VH,W,3),F32),q-1,x,y,150,5+i,58,.25,12,size=2.6)))
    b4.hit=lambda im,*a,**k:im; Z=np.zeros((VH,W,3),F32)
    for t in range(108,120):                                                 # the laser spot: its light over black, then how much of the picture behind it stays
        b4.screen=lambda *a:Z; c=aim(t); b4.screen=lambda *a:Z+1; wr(f'm/红点瞄准/{t-108:03d}.png',plain(c,np.clip(1-(aim(t)-c).mean(2,keepdims=True),0,1)))
if what=='word':                                                             # the big character: a frame to look through, then its pieces; put your own film shot underneath
    m=bigstop(); e=np.clip(cv2.dilate(m,np.ones((7,7)))-m,0,1)[...,None]*.9; m3=m[...,None]; a=m3*.34+(1-m3)*.88; c=m3*.34*F32((.05,.04,.62))+(1-m3)*.88*F32((.012,.008,.03)); wr('停_字框_中间透明.png',plain(c*(1-e)+e*F32((.90,.92,1.)),a*(1-e)+e))
    yy=np.linspace(1.15,.55,VH,dtype=F32)[:,None,None]; top=np.ones((VH,W,3),F32)*F32((.06,.05,.46))*yy; top=top+np.clip(cv2.dilate(m,np.ones((7,7)))-m,0,1)[...,None]*.8
    for q,p in enumerate([.4,2.2,3.6,4.7,5.6,6.5,7.5,8.7,10.1,11.7,13.5,15.5]):
        z=np.zeros((VH,W,3),F32); c=smash(top,z,p); al=np.clip(1-(smash(top,z+1,p)-c).mean(2,keepdims=True),0,1); wr(f'm/停_碎开/{q:03d}.png',plain(c,al,sparks(z.copy(),q,985,430,120,77,52,.2,10,size=2.4,col=((.3,.3,1.),(.9,.9,1.)))))
if what=='light':                                                            # light on black: blend mode "screen"
    for t in range(168,240): a,b,n=[g for g in GEN if g[0]<=t<g[1]][0][:3]; q=t-a; wr(f'l/绿字_CLAUDE_5到800/{t-168:03d}.png',green('CLAUDE '+(n or str(ROLL[t])),96,690,15.,1.45 if q==0 or 216<=t<232 else 1.12 if q==1 else 1.))
