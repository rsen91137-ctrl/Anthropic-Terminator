import cv2,numpy as np,sys
from look import *
def glass(n,ex=1.): 
    a=raw(n); c=np.maximum(a[...,[2,1,0]],0)*ex; al=np.clip(a[...,3:],0,1); return 1-np.exp(-1.5*c),al
out=[]
for g,sl,k1,k2 in (('G121','122',0,1),('G124','122',0,1),('G131','122',0,.0)):
    s,y=steel('S'+sl,1,.6,0,.62); C_,K_=lamps('L'+sl,.6,k1,k2); im=np.clip(put(s,C_,K_),0,1); c,al=glass(g,1.6); print(g,al.max(),c.max(),np.percentile(c[al[...,0]>.5],[5,50,95]) if (al>.5).any() else None); im=im*(1-al)+c; out.append(cv2.resize(np.clip(im,0,1),(1280,535)))
s,y=steel('S141',1,.6,0,.62); out.append(cv2.resize(s,(1280,535)))
cv2.imwrite('sheet.jpg',(np.vstack([np.hstack(out[:2]),np.hstack(out[2:])])*255).astype(np.uint8),[1,90])
