# act three, second cut. Everything that is not listed here comes unchanged from b4.
import sys,os,math
D5=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path[:0]=[D5,D5+'../b']
import b4; from b4 import *; import lcd as L
CAP=D5+'cap/'
HL={'v1.0':(408.9,258.1,140.1,27.),'v2.0':(571.9,259.1,127.8,22.),'v2.1':(554.,258.5,122.2,22.),'v2.2':(554.,258.5,122.2,22.)}                  # where the found words are in each capture
def wob(t,a,s): return a*(math.sin(t*.31+s)*.6+math.sin(t*.73+s*2.1)*.3+math.sin(t*1.57+s*3.7)*.16)                                          # a hand holds the camera
def lens(p,box,u,v,mag,yaw,pitch,roll,focus,t,seed,**k):
    H,M=L.pose(u+wob(t,.55,seed),v+wob(t,.42,seed+5),mag,yaw=yaw+wob(t,.22,seed+9),pitch=pitch+wob(t,.18,seed+2),roll=roll+wob(t,.10,seed+4)); fl=1+.018*math.sin(t*2.1)
    return L.film(L.shoot(CAP+p,box,H,M,focus,flick=fl,**k),t,.021)
def typing(t):                                                               # 48-59: somebody searches the real file; one key a frame
    q=t-48; n=min(14,[3,4,5,6,7,8,9,10,11,12,13,14][q]); im=lens(f'e_type_{n:02d}.png',(-110,-10,420,240),150,100,5.3*(1+.0045*q),9,-27,-1.2,(110,54),t,1.,dof=.62,expo=.56); return hit(im,t,48,.05,6,9,.004,ex=.06)
def page(v,t,post=None,expo=.52):                                            # 60-127: one camera move; the found words never move, the file behind them changes
    x,y,w,h=HL[v]; q=t-60; W0=mix(735,860,io(q/68.)); u,vv=x+w/2,y+h/2; B=(int(u)-330,int(vv)-140,int(u)+330,int(vv)+140)
    return lens(f'ew_{v}.png',B,u,vv,W0/w,mix(-27,-9,q/68.),mix(6.5,3.5,q/68.),mix(1.4,-.3,q/68.),(u,vv),t,2.,dof=mix(.62,.45,q/68.),expo=expo,post=post)
def flip(t):                                                                 # 60-95: 1.0, 2.0, 2.1, 2.2; on the first frame the panel has only redrawn its upper part
    k=[x for x in ((60,'v1.0'),(72,'v2.0'),(80,'v2.1'),(88,'v2.2')) if t>=x[0]]; a,v=k[-1]; im=page(v,t)
    if t==a and len(k)>1: o=page(k[-2][1],t); m=np.clip((np.arange(VH)-{72:430,80:300,88:520}[t])/6+.5,0,1)[:,None,None].astype(F32); im=im*(1-m)+o*m*.93
    return hit(im,t,a,.045 if t<72 else .03,5,8 if t<72 else 6,.003,ex=.05)
def aim(t):                                                                  # 108-119: the red spot comes in from the right and stops on the words
    x,y,w,h=HL['v2.2']; q=out(lin(t,107,116),2.6); j=1.7 if t<117 else .5; u=mix(x+w/2+190,x+w/2+4,q)+(rnd(t*3.1)-.5)*j; v=mix(y+h/2+34,y+h/2-1,q)+(rnd(t*5.3)-.5)*j; return hit(page('v2.2',t,L.spot(u,v,1.,t,1.15),mix(.52,.42,lin(t,107,113))),t,108,.02,4,4,.002,ex=0)
def gun(t): q=t-120; return hit(fire([18,21,24][q]),t,120,.06,5,14,.006,ex=.1)         # 120-122
def chips(im,q,cx,cy,n=150,seed=4):                                          # what flies off a broken panel: dust and small splinters, each lit differently, no star in the middle
    g=np.random.default_rng(seed); m=np.zeros((VH,W,3),F32); al=np.zeros((VH,W),F32); a=g.random(n)*6.283; r0=6+46*g.random(n)**.7; v=10+92*g.random(n)**2.1; z=g.random(n); br=.18+.95*g.random(n)**2.4; vy0=-9*g.random(n); ph=g.random(n)*6.283; om=1.2+2.6*g.random(n)
    at=lambda i,u:(cx+math.cos(a[i])*(r0[i]+v[i]*(1-.86**u)/.15),cy+math.sin(a[i])*(r0[i]*.8+v[i]*.72*(1-.86**u)/.15)+vy0[i]*u+1.5*u*u)
    for i in range(n):
        if q>2+3.5*z[i]+3: continue
        u0,u1=q+.08,q+.52; p,e=at(i,u0),at(i,u1); f=br[i]*(.25+.75*abs(math.cos(ph[i]+om[i]*q)))
        if i%9: cv2.line(m,(int(p[0]*16),int(p[1]*16)),(int(e[0]*16),int(e[1]*16)),(f*1.0,f*.98,f*.95),1 if i%4 else 2,cv2.LINE_AA,4)
        else:                                                                # a larger splinter, darker than the panel behind it, one bright edge
            k=5+11*z[i]; w_=ph[i]+om[i]*q*.8; T=[(k*math.cos(w_+x)*(.6+.8*g.random()),k*.7*math.sin(w_+x)*(.6+.8*g.random())) for x in (0,2.0,4.1)]
            for s_ in range(4): c=at(i,u0+(u1-u0)*s_/3.); b_=np.zeros((VH,W),np.uint8); y0=int(max(0,c[1]-40)); cv2.fillPoly(b_,[np.int32([(c[0]+x,c[1]+y) for x,y in T])],255,cv2.LINE_AA); al=np.maximum(al,b_.astype(F32)/255*.30*(s_+1)/2.2)
            cv2.line(m,(int((e[0]+T[0][0])*16),int((e[1]+T[0][1])*16)),(int((e[0]+T[1][0])*16),int((e[1]+T[1][1])*16)),(f,f,f),1,cv2.LINE_AA,4)
    al=np.clip(al,0,.62)[...,None]; return im*(1-al)+al*F32((.13,.12,.11))+cv2.GaussianBlur(m,(0,0),.8)+blur(m,7,2)*.25
def broken(t):                                                               # 123-127: the panel is hit where the words were
    x,y,w,h=HL['v2.2']; q=t-123; im=page('v2.2',t,L.shotup(x+w/2-2,y+h/2,q),.50); cx,cy=960,401; im=im+[.55,.10,0,0,0][q]*np.exp(-(((np.mgrid[0:VH,0:W].astype(F32)-np.array([cy,cx],F32)[:,None,None])**2).sum(0))/(2*230**2))[...,None]*F32((.75,.90,1.))
    im=chips(im,q,cx,cy); return hit(im,t,123,.10,6,30,.0025,ex=.12)
def nothing(t):                                                              # 128-143: the 2026 file. The same search: the box turns red; at 136 the focus drops to the message
    q=t-128; e=io(lin(t,134,140)); im=lens('e_v3.0.png',(-110,-10,470,250),mix(150,126,e),mix(100,103,e),mix(5.3,6.15,e)*(1+.0035*q),mix(9,5,e),mix(-27,-17,e),mix(-1.2,-.5,e),(mix(110,91,e),mix(54,148,e)),t,1.,dof=mix(.62,.95,e),expo=mix(.56,.70,e)); return hit(im,t,128 if t<136 else 136,.05 if t<136 else .02,5,12 if t<136 else 5,.004,ex=.06 if t<136 else 0)
def headline(t):                                                             # 144-167: the real page
    q=t-144; e=out(q/23.,1.7); im=lens('time_s.png',(-150,-20,590,320),mix(214,208,e),mix(96,128,e),mix(3.75,4.55,e),mix(11,5,e),mix(-20,-10,e),mix(-1.6,-.3,e),(200,158),t,3.,dof=.55,expo=.55); return hit(im,t,144,.12,7,24,.008,ex=.12)
@lru_cache(None)
def cleaned(k):                                                              # dirt and scratches sit on one film frame only: where a frame disagrees with both neighbours, take the neighbours
    a,b,c=[src('brow',i) for i in (k-1,k,k+1)]; lo,hi=np.minimum(a,c),np.maximum(a,c); d=np.maximum(lo-b,b-hi).max(2); m=(d>.050).astype(np.uint8); m=cv2.dilate(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)),np.ones((5,5),np.uint8)); m=cv2.GaussianBlur(m.astype(F32),(0,0),1.6)[...,None]; return b*(1-m)+(a+c)/2*m
def brow(t): q=t-240; s=1.10*(1+.0045*q); x0,y0=880-878/s,262-233/s; im=cv2.warpAffine(cleaned(4+q),F32([[s,0,-x0*s],[0,s,-y0*s]]),(W,VH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); return hit(np.clip(im,0,1)*1.06,t,240,.08,6,14,.005,ex=.12)                    # 240-251: 2028, the same red spot
def axe(t):                                                                  # 252-263: the man who built it takes an axe to it (T2, special edition trailer). Swing, the processor, and on 260 it goes up
    q=t-252; k=min(q,9)
    if q<6: s=1.226*(1+.006*q); x0,y0=1748-W/s,mix(150,216,q/5.)
    else: s=1.226*(1+.006*(q-6)) if q<8 else 1.226*(1.012+.030*(q-8)); x0,y0=max(166.,min(1748-W/s,900-960/s)),max(4.,392-401/s-14)
    im=shot('axe',k,s,x0,y0); im=np.clip((im-.055)*1.17,0,None); g=im.mean(2,keepdims=True); im=g+(im-g)*1.12
    if q>=8: im=im*[1.,1.08,.88,.62][q-8]; im=zoomblur(im,(900-x0)*s,(388-y0)*s,[0,0,.035,.09][q-8],9)
    return hit(im,t,252,.05,5,10,.004,ex=.08) if q<6 else hit(im,t,258,.03,2,8,.003,ex=0) if q<8 else hit(im,t,260,.09,5,36,.007,ex=.14)
if os.path.exists(D5+'door5.py'): from door5 import door
def pic5(t):
    if 48<=t<60: return typing(t)
    if 60<=t<96: return flip(t)
    if 108<=t<120: return aim(t)
    if 120<=t<123: return gun(t)
    if 123<=t<128: return broken(t)
    if 128<=t<144: return nothing(t)
    if 144<=t<168: return headline(t)
    if 168<=t<240: from count5 import count5; return count5(t)
    if 240<=t<252: return brow(t)
    if 252<=t<264: return axe(t)
    if 336<=t<360: return door(t)
    if 376<=t<384: from army5 import lightson5; return lightson5(t)
    if 396<=t<408: from army5 import rush5; return rush5(t)
    return pic4(t)
TAGS5=[(12,48,'2023.07'),(48,72,'2023.09'),(72,80,'2024.10'),(80,88,'2025.03'),(88,128,'2025.05'),(128,168,'2026.02'),(240,416,'2028')]
SUB5=[(60,96,'安全跟不上，我们承诺暂停训练'),(144,168,'Anthropic 放弃核心安全承诺')]; VOICE=[(289,'它'),(295,'它绝对'),(317,'它绝对不会'),(336,'它绝对不会停')]                # subtitles stand in the lower black bar, in line with the date
SY=1010
def runs(s,px,tr=1.10):                                                         # Chinese in the heavy face, Latin in Inter; one baseline
    x=0; P=[]
    for ch in s: f=font('S',px) if ord(ch)>126 else b4.lat(px,True); P.append((x,ch,f)); x+=f.getlength(ch)*(tr if ord(ch)>126 else 1.015)
    return P,x
def drawn(P,x0,px): return mask(lambda d:[d.text((x0+x,SY+px*.36),c,font=f,fill=255,anchor='ls') for x,c,f in P])
def words5(im,t,px=54):
    for a,b,s in SUB5:
        if a<=t<b: P,w=runs(s,px); im=ink(im,drawn(P,960-w/2,px),(.96,.95,.92),min(1.,(t-a+1)/2.)*(1. if t<b-1 else .6))
    v=[x for a,x in VOICE if t>=a]
    if v and t<360:
        P,_=runs(v[-1],px); _,w=runs(VOICE[-1][1],px); im=ink(im,drawn([p for p in P if p[1]!='停'],960-w/2,px),(.96,.95,.92))
        if v[-1][-1]=='停': im=ink(im,drawn(P[-1:],960-w/2,px),RED)
    return im
def full5(t):
    im=np.zeros((H,W,3),F32); im[BAR:BAR+VH]=np.clip(pic5(t),0,1)
    for a,b,s in TAGS5:
        if a<=t<b and not 288<=t<336: im=ink(im,ltag(s,(rnd(t*7)-.5)*26 if t<a+4 else 0),RED,1. if t<b-3 or b!=416 else (b-t)/4.)
    return words5(im,t)
if __name__=='__main__':
    o=sys.argv[1]; os.makedirs(o,exist_ok=True); kind=sys.argv[3] if len(sys.argv)>3 else 'full'
    for k in [int(x) for x in sys.argv[2].split(',')]: cv2.imwrite(f'{o}/{k:04d}.jpg',(np.clip(full5(k) if kind=='full' else pic5(k),0,1)*255).astype(np.uint8),[1,94])
