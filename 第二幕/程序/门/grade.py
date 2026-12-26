import cv2,numpy as np,sys
F=np.float32
def load(n,w=1920,h=802):
    a=np.load(f'out/{n}.npy').astype(F); a=a[...,[2,1,0,3]].copy()
    if a.shape[1]!=w: a=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)
    return a[...,:3],np.clip(a[...,3:],0,1)
def blur(i,sx,sy=None,d=1):
    q=cv2.resize(i,None,fx=1/d,fy=1/d,interpolation=cv2.INTER_AREA) if d>1 else i; q=cv2.GaussianBlur(q,(0,0),sx/d,sigmaY=(sy or sx)/d); return cv2.resize(q,(i.shape[1],i.shape[0]),interpolation=cv2.INTER_LINEAR) if d>1 else q
# print film look of the 1991 plate: indigo shadows, grey-blue middle, pale cyan highlights
K=F([0,.04,.12,.20,.28,.36,.44,.52,.60,.68,.76,.84,.92,1.0]); COL=F([[.045,.012,.010],[.086,.031,.028],[.245,.127,.109],[.357,.205,.171],[.423,.272,.215],[.506,.365,.287],[.580,.452,.353],[.640,.535,.430],[.707,.623,.507],[.772,.707,.586],[.830,.786,.664],[.881,.845,.745],[.931,.907,.840],[.990,.985,.955]])      # B,G,R measured on the film's own plate
def film(x,exp=1.,sat=0.):                                     # scene light -> film: shoulder curve, then the colour of the print by brightness
    y=np.maximum(x*exp,0)@F([.09,.62,.29]); t=1-np.exp(-1.25*y**.92); t=np.clip(t/(1-np.exp(-1.25*3.2)),0,1); g=np.dstack([np.interp(t,K,COL[:,c]) for c in range(3)]).astype(F)
    if sat>0: c=x/(x.max(2,keepdims=True)+1e-5); g=g*(1-sat)+(g.max(2,keepdims=True)*c)*sat
    return g
def glints(y,thr,n=7,L=44):                                   # small four-point stars on the hottest corners, as in the plate
    s=np.zeros(y.shape,F); q=blur(y,1.2); 
    for k in range(n):
        _,v,_,(x,yy)=cv2.minMaxLoc(q)
        if v<thr: break
        a=min(1.,(v-thr)/thr+.35); cv2.circle(q,(x,yy),60,0,-1); m=np.zeros(y.shape,F)
        for an,ln in ((38,1.),(142,.75),(218,.85),(322,.7),(90,.55),(270,.55)):
            dx,dy=np.cos(np.radians(an)),-np.sin(np.radians(an))
            for r in range(int(L*ln)): 
                X,Y=int(x+dx*r),int(yy+dy*r)
                if 0<=X<y.shape[1] and 0<=Y<y.shape[0]: m[Y,X]=max(m[Y,X],(1-r/(L*ln))**2.2*a)
        s+=blur(m,.9)*1.6; cv2.circle(s,(x,yy),1,1.,-1)
    return s
def finish(g,y=None,bloom=.5,star=None,seed=0,grain=.011,soft=.95):
    if y is not None:
        h=np.clip(y-1.15,0,4); g=g+(blur(h,5)*.42+blur(h,22,None,2)*.30+blur(h,70,None,6)*.22)[...,None]*F([1.,.96,.88])*bloom
    if star is not None: g=g+star[...,None]*F([1.,.98,.92])*.85
    g=blur(g,soft); r=np.random.default_rng(seed); n=r.standard_normal((g.shape[0],g.shape[1],3)).astype(F); n=blur(n,.75); n=n/n.std()*grain; n=n*.55+n.mean(2,keepdims=True)*.9; g=g+n*(.55+.9*np.clip(g,0,1)*(1-np.clip(g,0,1))*2)
    yy,xx=np.mgrid[0:g.shape[0],0:g.shape[1]].astype(F); v=1-.30*(((xx/g.shape[1]-.5)*2)**2*.6+((yy/g.shape[0]-.5)*2)**2*.4); return np.clip(g*v[...,None],0,1)
if __name__=='__main__':
    for n in sys.argv[2:]:
        x,a=load(n); y=x@F([.09,.62,.29]); print(n,'light percentiles',np.percentile(y,[2,25,50,75,95,99.5]).round(3)); g=film(x,float(sys.argv[1])); cv2.imwrite(f'out/{n}.jpg',finish(g,y*float(sys.argv[1]),star=glints(y*float(sys.argv[1]),3.2,3))*255,[1,93])
