# Chinese lettering drawn the way the film's own computer screen draws its letters: one beam, vertical phosphor dots
import numpy as np,cv2
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
F32=np.float32; W,VH=1920,802
import os; FP=os.path.dirname(os.path.abspath(__file__))+'/fonts/'
import glob
@lru_cache(None)
def fnt(): 
    for f in glob.glob(FP+'*400-normal.woff2'):
        F=ImageFont.truetype(f,12); i=Image.new('L',(12,14),0); ImageDraw.Draw(i).text((0,1),'我',font=F,fill=255)
        if 'extra' in f and (np.asarray(i)>128).sum()>20: return F
@lru_cache(None)
def bits(ch):
    i=Image.new('L',(12,12),0); d=ImageDraw.Draw(i); d.fontmode='1'; d.text((0,0),ch,font=fnt(),fill=255); return (np.asarray(i)>128).astype(F32)
RAMP=np.array([[0,.0,.0,.0],[.25,.10,.24,.21],[.5,.24,.55,.44],[.75,.45,.90,.64],[1.,.62,1.,.60],[1.3,.80,1.,.66]],F32)          # beam strength -> R,G,B measured on the film frames
def crt(s,x,y,row=7.65,col=5.45,gx=8.2,amp=None,glow=1.):
    """s: text, x: left edge, y: middle of the line; row/col: dot pitch; gx: width of one font pixel; amp: brightness per character"""
    n=len(s); w=int(12*gx*n+80); h=int(12*row+80); S=4; B=np.zeros((h,w),F32); amp=amp or [1.]*n
    for k,ch in enumerate(s):
        b=bits(ch); hb=np.zeros_like(b); hb[:,:-1]+=b[:,:-1]*b[:,1:]; hb[:,1:]+=b[:,1:]*b[:,:-1]; hb=np.minimum(hb,1)            # part of a horizontal stroke: the beam dwells, brighter and yellower
        for j in range(12):
            for i in range(12):
                if b[j,i]:
                    x0=40+(k*12+i)*gx; y0=40+j*row; v=amp[k]*(.90+.24*hb[j,i]); cv2.rectangle(B,(int(round(x0-gx*.10)),int(round(y0))),(int(round(x0+gx*1.10))-1,int(round(y0+row))-1),0,-1) if 0 else None
                    a,b_=int(round(x0-gx*.12)),int(round(x0+gx*1.12)); c,d=int(round(y0)),int(round(y0+row)); B[c:d,a:b_]=np.maximum(B[c:d,a:b_],v)
    nx,ny=int(w/col)+1,int(h/row)+1; X=np.arange(w,dtype=F32); Y=np.arange(h,dtype=F32); off=(40%row)
    cx=np.floor(X/col); cy=np.floor((Y-off)/row); A=np.zeros((ny+2,nx+1),F32); ix=np.clip(cx,0,nx).astype(int); iy=np.clip(cy+1,0,ny+1).astype(int); C=np.zeros_like(A); IY,IX=np.meshgrid(iy,ix,indexing='ij'); np.add.at(A,(IY,IX),B); np.add.at(C,(IY,IX),1); A/=np.maximum(C,1)
    a=A[IY,IX]; dx=(X-(cx+.5)*col)/col; dy=((Y-off)-(cy+.5)*row)/row; sx=.17+.17*a; sy=.22+.26*a; I=a*np.exp(-.5*((dx[None]/sx)**2+(dy[:,None]/sy)**2)).astype(F32)*1.18
    rgb=np.dstack([np.interp(I,RAMP[:,0],RAMP[:,q]) for q in (3,2,1)]).astype(F32)
    im=np.zeros((VH,W,3),F32); x0,y0=int(round(x-40)),int(round(y-h/2)); xa,ya=max(0,x0),max(0,y0); xb,yb=min(W,x0+w),min(VH,y0+h)
    if xb>xa and yb>ya: im[ya:yb,xa:xb]=rgb[ya-y0:yb-y0,xa-x0:xb-x0]
    im=cv2.GaussianBlur(im,(0,0),max(.5,col*.085)); lo=cv2.resize(im,(W//4,VH//4),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(lo,(0,0),row*.45)*.24+cv2.GaussianBlur(lo,(0,0),row*1.8)*.13; return im+cv2.resize(g,(W,VH))*glow*F32((.55,1.,.55))
L1,L2='我们内部的研究模型','没有这些限制'
def inside(t,filmf):                                             # t 348-367 wide, 368-383 near
    if t<368:
        q=(t-349)/1.9; n=int(np.clip(np.floor(q)+1,0,len(L1))); amp=[1.]*n
        if n: 
            for k,v in ((1,.42),(2,.72)):
                if n>=k and q<len(L1)+k-1: amp[-k]=v if k==1 else max(v,.72)
        return filmf(t)+(crt(L1[:n],70,731,amp=amp) if n else 0)
    im=filmf(t).copy(); im[418:]=0; q=t-368; return im+crt(L2,960-6*12*18.4/2,586,row=16.9,col=12.04,gx=18.4,amp=[1.28 if q==0 else 1.12 if q==1 else 1.]*6,glow=1.5 if q==0 else 1.)
