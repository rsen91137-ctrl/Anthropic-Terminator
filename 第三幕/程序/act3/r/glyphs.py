# outlines of the characters as polygons (1 em = 1 unit, y up, origin at the left of the cell and the middle line), plus the face pictures of the two keys
import cv2,numpy as np,json,sys,glob,os
from PIL import Image,ImageDraw,ImageFont
FT=[p for p in glob.glob(os.path.dirname(os.path.abspath(__file__))+'/../../**/noto-sans-sc-chinese-simplified-900-normal.woff2',recursive=True)][0]
S=1000; f=ImageFont.truetype(FT,S); G={}
for ch in '安全跟不上，就训练':
    w=int(f.getlength(ch)); im=Image.new('L',(w+200,1900),0); ImageDraw.Draw(im).text((100,200),ch,font=f,fill=255); a=np.array(im); a=cv2.resize(a,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    c,h=cv2.findContours((a>127).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); P=[]
    for q in c:
        if cv2.contourArea(q)<60: continue
        q=cv2.approxPolyDP(q,2.2,True)[:,0,:].astype(float)/2
        if len(q)>=3: P.append([[round((x-100)/S,4),round(-(y-200)/S,4)] for x,y in q])
    ys=[y for q in P for _,y in q]; G[ch]=dict(w=w/S,p=P,y=(min(ys),max(ys)),x=(min(x for q in P for x,_ in q),max(x for q in P for x,_ in q))); print(ch,G[ch]['w'],G[ch]['x'],G[ch]['y'],len(P),sum(map(len,P)))
mid=(G['安']['y'][0]+G['安']['y'][1])/2; print('middle line',mid)
for g in G.values(): g['p']=[[[x,round(y-mid,4)] for x,y in q] for q in g['p']]
json.dump(G,open('glyphs.json','w'),ensure_ascii=False)
# faces of the two amber keys: 1.5 x 4.2 units at 400 px per unit. R = how much light comes through, G = height, B = character mask
W,H=600,1680; k=400*1.2
for n,ch in (('K1','暂'),('K2','停')):
    im=Image.new('L',(W*2,H*2),0); F2=ImageFont.truetype(FT,int(k*2)); d=ImageDraw.Draw(im); w=F2.getlength(ch); d.text((W-w/2,H+mid*k*2*1.0),ch,font=F2,fill=255); g=np.array(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); X=(xx/W-.5)*2; Y=(yy/H-.5)*2
    bulb=.62*np.exp(-((X/.95)**2+((Y)/.62)**2)*.9)+.30*np.exp(-((X/.8)**2+((np.abs(Y)-.62)/.30)**2))+.22     # two lamps behind a moulded lens
    p=40.; rib=np.abs(((xx+p/2)%p)/p-.5)*2; ri2=np.abs(((yy+p/2)%p)/p-.5)*2; lens=1-.30*np.maximum(rib,ri2)**6-.10*(rib*ri2)
    edge=np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy)); rim=np.clip(edge/26,0,1)**.7
    T=bulb*lens*(.35+.65*rim)*(1-.985*g); out=np.dstack([g,g*.5+lens*.12,T])                                 # BGR for imwrite
    cv2.imwrite(n+'.png',(np.clip(out,0,1)*65535).astype(np.uint16)); cv2.imwrite(n+'_v.jpg',(np.clip(T,0,1)*255).astype(np.uint8))
