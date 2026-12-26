# the line as light behind letters cut in steel: linear colour + coverage, 200 px per em
import numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont
FT='../../../第一幕/程序/fonts/'; S=200; CJ=ImageFont.truetype(FT+'noto-sans-sc-chinese-simplified-900-normal.woff2',S); LA=ImageFont.truetype('../fonts/Inter-Bold.otf',int(S*1.05))
def make(name,s,ls=.05,pad=40):
    x=pad; pos=[]
    for ch in s:
        if ch==' ': x+=.17*S; continue
        f=LA if ord(ch)<127 else CJ; pos.append((x,ch,f)); x+=f.getlength(ch)+(ls if ord(ch)>127 else ls*.3)*S
    w=int(x-ls*S+pad); h=int(1.5*S); i=Image.new('L',(w,h),0); d=ImageDraw.Draw(i)
    for X,ch,f in pos: d.text((X,1.12*S),ch,font=f,fill=255,anchor='ls')
    m=np.asarray(i,np.float32)/255; sh=lambda dx,dy:cv2.warpAffine(m,np.float32([[1,0,dx],[0,1,dy]]),(w,h))
    # recessed look: the upper and right rims throw a shadow into the letter, the lower and left rims catch light
    ins=np.clip(m-np.minimum(m,sh(-5,7)),0,1); core=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))),(0,0),3); lum=m*(.62+.5*core)*(1-.72*cv2.GaussianBlur(ins,(0,0),1.2))
    rim=np.clip(cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))-m,0,1); lit=np.clip(sh(-4,5)-m,0,1)*rim; dark=rim*(1-lit)
    a=np.clip(m+rim*.92,0,1); rgb=lum[...,None]*np.float32([.80,.91,1.])*1.0+(lit*.34)[...,None]*np.float32([.75,.88,1.])+(dark*.012)[...,None]
    np.save(f'text_{name}.npy',np.dstack([rgb,a])[::-1].astype(np.float32)); print(name,w/S,h/S); return w/S,h/S
make('L',sys.argv[1]); make('R',sys.argv[2])
