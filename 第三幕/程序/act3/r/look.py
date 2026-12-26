# develop the coded passes: steel through the film curve, lamps in their own colours
import cv2,numpy as np,sys,os
D=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,D+'../../act2/r'); import grade as G
F=np.float32
COLD=F([1.,.90,.74]); AMB=F([.02,.36,1.])                                       # B,G,R
def raw(n,w=1920,h=802):
    a=np.load(D+f'out/{n}.npy').astype(F)
    return cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC) if a.shape[1]!=w else a
def steel(n,base=1.,band=1.,flash=0.,exp=1.,seed=0,star=1.,grain=.011):
    a=raw(n); y=np.maximum(a[...,0]*base+a[...,1]*band+a[...,2]*flash,0)*exp; X=np.repeat(y[...,None],3,2); g=G.film(X,1.); return G.finish(g,y,bloom=.5,star=G.glints(y,2.6,3,44)*star if star else None,seed=seed,grain=grain),y
def soft(x): return 1-np.exp(-1.6*np.maximum(x,0))
def lamps(n,cold=1.,k1=1.,k2=1.,kexp=1.):
    a=np.maximum(raw(n),0); c=a[...,2]*cold; k=a[...,0]*k1+a[...,1]*k2
    c=c+G.blur(np.clip(c-.4,0,4),7)*.35+G.blur(np.clip(c-.4,0,4),30,None,3)*.20; k=k+G.blur(np.clip(k-.4,0,4),12,None,2)*.28+G.blur(np.clip(k-.4,0,4),60,None,6)*.22
    C_=soft(c[...,None]*COLD*F([1.25,1.15,1.]));                                  # cold white: hot core goes white
    kk=k[...,None]*kexp; K_=1-np.exp(-1.5*kk*F([.045,.42,1.35])); return C_,K_
def put(s,C_,K_): return 1-(1-np.clip(s,0,1))*(1-np.clip(C_,0,1))*(1-np.clip(K_,0,1))
if __name__=='__main__':
    t=sys.argv[1]; kw=dict(x.split('=') for x in sys.argv[2:]); f=lambda k,d: float(kw.get(k,d))
    s,y=steel('S'+t,f('base',1),f('band',1),f('flash',0),f('exp',.62)); print('steel percentiles',np.percentile(y,[2,25,50,75,95,99.5]).round(3)); C_,K_=lamps('L'+t,f('cold',1),f('k1',1),f('k2',1),f('kexp',1)); cv2.imwrite(D+f'look_{t}{kw.get("tag","")}.jpg',(np.clip(put(s,C_,K_),0,1)*255).astype(np.uint8),[1,93])
