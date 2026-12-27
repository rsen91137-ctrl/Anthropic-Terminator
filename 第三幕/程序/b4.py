# act three: shots that are film, archive or number work. t is the frame inside the act, 0 = 0:34:00 = frame 816 of the film, 432 frames
# b5.py is the program to run; it takes everything from here that it does not replace
import sys,os,math
D=os.path.dirname(os.path.abspath(__file__))+'/'
sys.path[:0]=[D+'../../第二幕/程序']                    # act two's tools: film frames, impacts, year digits, colours
import b2; from b2 import *
cv2.setNumThreads(int(os.environ.get("CVT","4")))
b2.E=D+'work/ex/'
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
def doc(im,t):                                                               # hearing room: calmer colour, deeper shadow, a little grain so that it sits next to the film
    g=im.mean(2,keepdims=True); im=im*.80+g*.20; im=im*F32((1.02,.97,.94)); return grain(np.clip(im,0,1)**1.12*1.06*vig(.42),t,.012)
def screen(*L):
    o=1.
    for x in L: o=o*(1-np.clip(x,0,1))
    return 1-o
def sparks(im,q,x,y,n=90,seed=1,v=46,up=.2,life=11,spread=6.283,ang=0.,size=2.2,col=((.25,.62,1.),(.72,.92,1.)),grav=1.1,line=0.):
    if q<0 or q>life+4: return im
    g=np.random.default_rng(seed); m=np.zeros((VH,W,3),F32); a=ang+(g.random(n)-.5)*spread; s=v*(g.random(n)**1.6*.95+.12); lf=life*(.45+.6*g.random(n)); y0=y+(g.random(n)-.5)*line; c=g.random(n); th=g.random(n)
    f=lambda q,i:(x+math.cos(a[i])*s[i]*(1-.93**q)/.07,y0[i]+math.sin(a[i])*s[i]*(1-.93**q)/.07-up*s[i]*q*.12+grav*.5*q*q)
    for i in range(n):
        e=q+.55
        if e>=lf[i]: continue
        p0,p1=f(max(0,e-.95),i),f(e,i); k=(1-e/lf[i])**.7; b=[(col[0][j]*(1-c[i]*k)+col[1][j]*c[i]*k)*k*1.5 for j in range(3)]; cv2.line(m,tuple(int(round(z*16)) for z in p0),tuple(int(round(z*16)) for z in p1),b,max(1,int(round(size*(.5+th[i])))),cv2.LINE_AA,4)
    return im+m+blur(m,9,2)*.8+blur(m,40,5)*.6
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
# ---------- 168-239: one more part of the machine for every model: first frame, end, name, film, which film frame, size, crop. count5.py draws them
GEN=[(168,176,'3','asm1',lambda q:7+q*1.6,1.38,262,170),(176,184,'4.6','asm2',lambda q:6+q*3.4,1.38,262,110),(184,192,'5','asm3',lambda q:16+q*1.9,1.38,262,230),(192,204,'5.5','asm4',lambda q:24+q*2.0,1.38,262,150),(204,216,'5.6','asm5',lambda q:22+q*2.6,1.38,262,160),(216,224,None,'asm6',lambda q:37+q*1.6,1.38,262,330),(224,232,None,'asm7',lambda q:48+q*1.3,1.38,262,190),(232,240,'800','t3',lambda q:18+2*q,3.10,12,66)]
# ---------- 2028
def shot_(im,s,x0,y0,mode=cv2.BORDER_REFLECT): return cv2.warpAffine(im,F32([[s,0,-x0*s],[0,s,-y0*s]]),(W,VH),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderMode=mode)
def switch(k,s=1.55,x=760,y=470,red=.0):
    im=shot('switch',k,s,x-960/s,y-401/s); g=im.mean(2,keepdims=True); im=im*.62+g*.38*F32((1.12,1.,.88)); return np.clip(im,0,1)**1.15*1.18*vig(.5)
def pull(t):                                                                 # 264-271: the contact closes at 268, a small arc; the lights start to go at 272
    q=t-264; im=switch([0,0,1,2,4,4,5,6][q],1.45*(1+.004*q),705,430); x,y=960+(914-705)*1.45,401+(479-430)*1.45
    if q>=4: a=[1.,.35,.7,.15][q-4]; yy,xx=np.mgrid[0:VH,0:W].astype(F32); r2=(xx-x)**2+(yy-y)**2; im=im+(np.exp(-r2/(2*11**2))*1.6+np.exp(-r2/(2*80**2))*.45)[...,None]*F32((1.,.82,.62))*a; im=sparks(im,q-4,x,y,46,12,30,.15,7,size=1.8,col=((1.,.72,.45),(1.,.95,.9)))
    return hit(grain(im,t),t,264,.08,6,18,.006,ex=.10)
VX,VY=1373,753                                                               # vanishing point of the corridor picture
@lru_cache(None)
def rad(fs,soft):                                                                 # how near every pixel of the corridor is (1/depth), and which pixels are floor
    yy,xx=np.mgrid[0:1536,0:2720].astype(F32); dx=np.abs(xx-VX); fl=np.clip(((yy-VY)/fs-dx)/soft+.5,0,1); r=np.maximum(np.maximum(dx,(VY-yy)/1.12),1.)/1360; rf=np.maximum((yy-VY)/.57,1.)/1360; return r,rf,fl
def corridor(n,s,lit,x=960,y=380):                                           # lit: brightness of the zones, from the far end to the near end; light spills a little into the next zone, the floor mirrors lamps that hang further away
    im=pic1(n); r,rf,fl=rad(.57,14); ed=[0,.085,.20,.45,9.]; u=np.linspace(.0005,2.4,4096,dtype=F32); L=np.zeros_like(u); P=L*0
    for (a,b),v in zip(zip(ed,ed[1:]),lit):
        on=1/(1+np.exp(np.clip((u-b)/(.004+b*.025),-60,60))); on=on-(1/(1+np.exp(np.clip((u-a)/(.004+a*.025),-60,60))) if a>0 else 0); sp=np.where(u<a,.42*np.exp(-np.clip(a/u-1,0,50)/.20),0)+np.where(u>b,.42*np.exp(-np.clip(1-b/u,0,1)/.13),0); L=L+on*v; P=np.maximum(P,sp*v)
    L=np.maximum(L,P); f=lambda r:np.interp(r,u,L).astype(F32); g=f(r)*(1-fl)+(f(rf)*.30+f(rf*.27)*.70)*fl
    return shot_(im*g[...,None],s,VX-x/s,VY-y/s)
def lightsout(t):                                                            # 272-287: the rows go dark from the far end towards us
    q=t-272; k=q//4; r=q%4; f=lambda i:1. if i>k else ([1.6,.30,.8,.0][r] if i==k else 0.); im=corridor('机房_2026.jpg',.78*(1+.006*q),[f(i) for i in range(4)])*1.45; return hit(grain(im,t),t,272+4*k,.03,4,8,.003,ex=0)
def eyes(t):                                                                 # 288-335: black; one red point; the skull comes out of the dark
    q=t-288; s=1.12*(1+.0032*q); u=q/47*7.; k=min(6,int(u)); f=u-k; DX=[0,2,4,5,6,8,10,16]; mv=lambda i:cv2.warpAffine(src('skull',i),F32([[1,0,-DX[i]],[0,1,0]]),(1920,1080),borderMode=cv2.BORDER_CONSTANT); im=mv(k)*(1-f)+mv(k+1)*f
    r=np.clip((im[...,2]-np.maximum(im[...,0],im[...,1])*1.05)*2.4,0,1); r=cv2.GaussianBlur(r,(0,0),2.); met=im*(1-r[...,None]); on1=0 if q<10 else [1.3,.2,1.1,.5][q-10] if q<14 else 1.; on2=0 if q<22 else [1.3,.15,1.2,.5][q-22] if q<26 else 1.; gx=np.where(np.arange(1920)[None]<965,on1,on2).astype(F32)[...,None]
    rise=lin(q,25,46)**1.6; red=im[...,2:3]*F32((.09,.07,1.))*(1-rise)+im*rise; o=red*r[...,None]*gx*1.5+met*rise*1.12; o=shot_(o,s,962-960/s,470-392/s,cv2.BORDER_CONSTANT); rr=np.clip(o[...,2]-np.maximum(o[...,0],o[...,1]),0,1)[...,None]*F32((.08,.06,1.)); o=o+blur(rr,16,3)*1.0+blur(rr,70,8)*1.3; return grain(o,t,.008)
def again(t):                                                                # 360-367: the switch again, three times, nothing
    q=t-360; j,k=((0,[0,2,4]),(1,[0,2,4]),(2,[1,4]))[0 if q<3 else 1 if q<6 else 2]; r=q-j*3; return hit(grain(switch(k[r],1.60+.42*j,745+75*j,440+18*j)*.80,t),t,360+j*3,.08,3,22,.007,ex=0)
def liquid(t): q=t-368; s=1.0+.010*q; return hit(np.clip(shot('t1000_big',3+q,s,960-960/s,0)*.96,0,1.2),t,368,.07,5,14,.005,ex=.05)
def smokeman(t): q=t-384; s=.86*(1+.010*q); return hit(shot('smoke',18+q*2.1,s,1130-960/s,1130-430/s-95*io(q/11.))*1.08,t,384,.07,6,12,.004,ex=.15)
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
    if 96<=t<108: return laser(t)
    if 264<=t<272: return pull(t)
    if 272<=t<288: return lightsout(t)
    if 288<=t<336: return eyes(t)
    if 360<=t<368: return again(t)
    if 368<=t<376: return liquid(t)
    if 384<=t<396: return smokeman(t)
    if 408<=t<416: return face(t)
    if 416<=t<424: return hit(roll(redfield(),8,9,lin(t,417,421)),t,416,0,1,10,0,ex=0)
    return np.zeros((VH,W,3),F32)
def ltag(s,dx=0): return mask(lambda d:d.text((104+dx,TY),s,font=font('M',50),fill=255,anchor='lm'))
