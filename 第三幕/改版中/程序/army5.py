# the corridor full of machines, from the moving picture made for act one, treated as film: 376-383 the lights come back by themselves, 396-407 straight down between them
import os
from b4 import *
A5=os.path.dirname(os.path.abspath(__file__))+'/army/'                            # frames of 第一幕/画面/视频/机房_2029.mp4, 1344 x 768
CX,CY=672.,378.                                                                  # vanishing point
@lru_cache(8)
def fr(k): return cv2.imread(f'{A5}{int(k):03d}.png').astype(F32)/255
def at(k):                                                                       # any moment between two frames
    k=min(max(k,1.),107.); a=int(k); f=k-a; return fr(a) if f<.02 or a>=107 else fr(a)*(1-f)+fr(a+1)*f
@lru_cache(None)
def near():                                                                      # 1/depth of every pixel, 1 at the left and right edge
    yy,xx=np.mgrid[0:768,0:1344].astype(F32); dx=np.abs(xx-CX); fl=np.clip(((yy-CY)/.93-dx)/40+.5,0,1); r=np.maximum(np.maximum(dx,(CY-yy)/1.05),1.)/CX; rf=np.maximum((yy-CY)/.60,1.)/CX; return r,rf,fl
def lit(im,z):                                                                   # four zones, from the far end to the near end; the wet floor mirrors them
    r,rf,fl=near(); ed=[0,.085,.20,.45,9.]; u=np.linspace(.0005,2.4,4096,dtype=F32); L=np.zeros_like(u); P=L*0
    for (a,b),v in zip(zip(ed,ed[1:]),z):
        on=1/(1+np.exp(np.clip((u-b)/(.004+b*.025),-60,60))); on=on-(1/(1+np.exp(np.clip((u-a)/(.004+a*.025),-60,60))) if a>0 else 0); sp=np.where(u<a,.42*np.exp(-np.clip(a/u-1,0,50)/.20),0)+np.where(u>b,.42*np.exp(-np.clip(1-b/u,0,1)/.13),0); L=L+on*v; P=np.maximum(P,sp*v)
    L=np.maximum(L,P); f=lambda q:np.interp(q,u,L).astype(F32); g=f(r)*(1-fl)+(f(rf)*.30+f(rf*.27)*.70)*fl; return im*g[...,None]
DISC={n:(lambda k:k/k.sum())(cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)).astype(F32)) for n in (5,9,15,21)}
@lru_cache(None)
def lamp():                                                                      # where the long lamp hangs, and its mirror image on the floor
    yy,xx=np.mgrid[0:768,0:1344].astype(F32); dx=np.abs(xx-CX); up=np.clip(((CY-yy)*.096+2-dx)/4+.5,0,1)*(yy<CY); dn=np.clip(((yy-CY)*.050+5-dx)/8+.5,0,1)*(yy>=CY); return np.maximum(up,dn)[...,None]
def red(im):                                                                     # the lamp in the source flickers between red and white: hold it at red. The eyes: two points of light, not a red ball around the skull
    v=im.max(2,keepdims=True); m=lamp()*np.clip((cv2.GaussianBlur(v,(0,0),2.)[...,None]-.22)/.25,0,1); im=im*(1-m)+v*F32((.45,.43,1.))*m
    n=im[...,:2].max(2,keepdims=True); core=np.clip((im[...,2:3]-.80)/.12,0,1)*np.clip((n-.18)/.14,0,1); e=np.clip((im[...,2:3]-n-.12)/.2,0,1)*(1-m)*(1-core); o=im.copy(); o[...,2:3]=im[...,2:3]*(1-.62*e)+n*1.1*.62*e; return o
def film(im,fog=1.):                                                             # a drawing has equal, hard detail everywhere; a lens does not
    im=red(im)
    b=cv2.GaussianBlur(im,(0,0),7.); im=b+(im-b)*.72; r=near()[0]; g=im.mean(2,keepdims=True); eye=np.clip((im[...,2:3]-im[...,:2].max(2,keepdims=True)-.22)*3,0,1)
    im=im*(1-.35*(1-eye))+g*.35*(1-eye)*F32((1.55,1.05,.62))                       # metal picks up the cold light, only lamps and eyes stay red
    v=im**2.2; o=v.copy(); d=np.clip((r-.30)/.70,0,1)                              # in focus a few metres away; what stands close is soft
    for n,a in ((5,.10),(9,.34),(15,.62),(21,.88)): m=np.clip((d-a+.14)/.28,0,1)[...,None]; o=o*(1-m)+cv2.filter2D(v,-1,DISC[n])*m
    h=np.clip(o-.10,0,1); o=o+cv2.GaussianBlur(h*F32((.30,.38,1.)),(0,0),9)*.36+cv2.GaussianBlur(h,(0,0),34)*.30                                  # halation, glow
    o=o+(np.exp(-r/.16)*.020*fog)[...,None]*F32((.55,.50,1.)); return np.clip(o,0,None)**(1/2.2)
def put_(im,s,x=960,y=392): return cv2.warpAffine(im,F32([[s,0,x-CX*s],[0,s,y-CY*s]]),(W,VH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def lightson5(t):
    q=t-376; f=lambda i:0. if q<i*2 else [1.75,.75][q-i*2] if q-i*2<2 else 1.; im=film(lit(at(62+q*.9),[f(i) for i in range(4)])); im=put_(im,1.47*(1+.006*q),y=392+(rnd(t*3.7)-.5)*2)*1.22*vig(.35); return hit(grain(im,t,.016),t,376,.05,5,12,.003,ex=0)
def rush5(t):
    q=t-396; p=lambda x:64+42*max(0.,x/11.4)**1.25; k=[p(q+j/6-.25) for j in range(5)]; im=film(lit(sum(at(x) for x in k)/5,[1,1,1,1]),1+.6*q/11); z=math.exp(mix(0,math.log(2.1),inn((q+.3)/11.3,1.5))); im=put_(im,1.47*z,960+(rnd(t*2.3)-.5)*(2+q*.8),392+(rnd(t*5.9)-.5)*(2+q*.8))*1.26*vig(.35); im=zoomblur(im,960,392,.012+.13*(q/11)**1.5,24); return hit(grain(im,t,.016),t,396,.05,5,10,.003,ex=.08)
