# Lettering drawn by hand after the two official title cards, no font file involved (height of every letter = 100 units):
#   RED84  the tall red block capitals of the 1984 title, pressed together    LAT  the wide brushed-steel capitals of the 1991 title (JUDGMENT DAY)
import numpy as np,cv2
R=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
# each letter: width, solid pieces, holes, round corners (x, y, radius, which corner)
V,B=29,22
LAT={
'A':(120,[[(0,100),(0,0),(50,0),(120,100),(85,100),(70.5,79),(V,79),(V,100)]],[[(V,59),(56.7,59),(34,26.5),(V,26.5)]],[(0,0,27,'tl')]),
'N':(132,[[(0,100),(0,0),(46,0),(103,80),(103,0),(132,0),(132,100),(84,100),(V,23),(V,100)]],[],[(0,0,27,'tl'),(132,100,27,'br')]),
'T':(122,[R(0,0,122,23),R(46.5,0,75.5,100)],[],[]),
'H':(126,[R(0,0,V,100),R(97,0,126,100),R(0,39,126,61)],[],[]),
'R':(128,[R(0,0,V,100),R(0,0,122,63),[(88,60),(117,60),(128,100),(98,100)]],[R(V,B,94,42)],[(122,0,25,'tr'),(122,63,13,'br')]),
'O':(126,[R(0,0,126,100)],[R(V,B,97,78)],[(0,0,28,'tl'),(126,0,28,'tr'),(126,100,28,'br'),(0,100,28,'bl')]),
'P':(122,[R(0,0,V,100),R(0,0,122,67)],[R(V,B,93,45)],[(122,0,25,'tr'),(122,67,25,'br')]),
'\\':(80,[[(0,0),(32,0),(80,100),(48,100)]],[],[]),
'C':(120,[R(0,0,120,100)],[R(V,B,130,78)],[(0,0,28,'tl'),(0,100,28,'bl')]),
'S':(122,[R(0,0,122,61),R(0,39,122,100)],[R(V,B,130,39),R(-10,61,93,78)],[(0,0,26,'tl'),(0,61,20,'bl'),(122,39,20,'tr'),(122,100,26,'br')]),
'F':(104,[R(0,0,104,B),R(0,0,V,100),R(0,42,100,63)],[],[(0,0,27,'tl')]),
'E':(106,[R(0,0,106,100)],[R(V,21,120,40),R(V,60,120,79)],[(0,0,27,'tl'),(0,100,27,'bl')]),
'Y':(126,[R(0,0,V,64),R(0,42,126,64),R(97,0,126,100),R(38,79,126,100)],[],[(0,64,24,'bl'),(126,100,27,'br')]),
'I':(V,[R(0,0,V,100)],[],[])}
KERN={'AT':-14,'P\\':-3,'\\C':-1,'FE':1,'TY':0,'FI':1}
RED84={                                                   # 1984: stems 26, slits 4, corners cut at 45 degrees, letters pressed together
'A':(62.5,[[(13.4,0),(48.2,0),(62.5,100),(36.2,100),(34.6,81),(27.1,81),(25.4,100),(0,100)]],[[(30.4,37),(33.4,61.5),(27.4,61.5)]]),
'N':(56.4,[[(0,0),(21,0),(30.4,29.6),(30.6,29.6),(31,0),(56.4,0),(56.4,100),(36.6,100),(26,67),(25.8,67),(25.6,100),(0,100)]],[]),
'T':(50.3,[R(0,0,50.3,19.5),R(11.3,0,38.1,100)],[]),
'H':(56.8,[R(0,0,26.3,100),R(30.5,0,56.8,100),R(20,39,40,59.5)],[]),
'R':(55.2,[[(0,0),(39.9,0),(55.2,13.6),(55.2,38.7),(44,49.6),(55.2,60),(55.2,100),(29.4,100),(29.4,60),(25.3,60),(25.3,100),(0,100)]],[R(25.3,19.5,29.4,40)]),
'O':(56.7,[[(13.8,0),(42.9,0),(56.7,12.8),(56.7,87.4),(42.9,100),(13.8,100),(0,87.4),(0,12.8)]],[R(26.2,19.5,30.5,80.5)]),
'P':(55.2,[[(0,0),(39.9,0),(55.2,13.6),(55.2,46),(41,59.5),(25.3,59.5),(25.3,100),(0,100)]],[R(25.3,19.5,29.4,40)]),
'\\':(52,[[(0,0),(25.4,0),(52,100),(26.6,100)]],[]),
'C':(56.7,[[(13.8,0),(42.9,0),(56.7,12.8),(56.7,37.5),(30.5,37.5),(30.5,19.5),(26.2,19.5),(26.2,80.5),(30.5,80.5),(30.5,62.5),(56.7,62.5),(56.7,87.4),(42.9,100),(13.8,100),(0,87.4),(0,12.8)]],[])}
KERN84={'AN':-6.4,'TH':-12.2,'P\\':-3.6,'\\C':-3.3}
def glyph(g,s,tab):                                     # one letter as a mask, s pixels per unit, drawn 4x and averaged
    k=4;w,sol,hol=tab[g][:3];rnd=tab[g][3] if len(tab[g])>3 else [];q=int(np.ceil((w+4)*s*k)),int(np.ceil(104*s*k));m=np.zeros((q[1],q[0]),np.uint8)
    P=lambda p:np.round((np.array(p,float)+2)*s*k*16).astype(np.int32)
    for p in sol: cv2.fillPoly(m,[P(p)],255,cv2.LINE_8,4)
    for x,y,r,c in rnd:                                 # round an outer corner: clear its square, put the quarter disc back
        sx=1 if 'l' in c else -1;sy=1 if 't' in c else -1;a=np.zeros_like(m);cv2.fillPoly(a,[P(R(min(x,x+sx*r),min(y,y+sy*r),max(x,x+sx*r),max(y,y+sy*r)))],255,cv2.LINE_8,4)
        d=np.zeros_like(m);c0=((np.array([x+sx*r,y+sy*r])+2)*s*k*16).astype(int);cv2.circle(d,tuple(int(v) for v in c0),int(r*s*k*16),255,-1,cv2.LINE_8,4);m[(a>0)&(d==0)]=0
    for p in hol: cv2.fillPoly(m,[P(p)],0,cv2.LINE_8,4)
    if tab is LAT: m=((cv2.GaussianBlur(m.astype(np.float32),(0,0),1.9*s*k)>127)*255).astype(np.uint8)      # slightly soft corners, like cut metal
    m=cv2.resize(m,(q[0]//k,q[1]//k),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    return m,w
def line(text,s,tab,gap,space=58):                       # -> mask, list of (letter, x0, x1) in pixels, height
    x=0;out=[];put=[]
    for i,c in enumerate(text):
        if c==' ': x+=space;continue
        if i and text[i-1]!=' ': x+=gap+(KERN if tab is LAT else KERN84).get(text[i-1]+c,0)
        m,w=glyph(c,s,tab);out.append((c,x*s,(x+w)*s));put.append((m,x));x+=w
    W=int(np.ceil((x+4)*s))+2;H=int(np.ceil(104*s))+2;M=np.zeros((H,W),np.float32);sep=[]
    for m,x0 in put:
        a=int(round(x0*s));h,w=m.shape;w=min(w,W-a);h=min(h,H);M[:h,a:a+w]=np.maximum(M[:h,a:a+w],m[:h,:w])
    return M,out,x*s
if __name__=='__main__':
    import sys
    a,_,w1=line('ANTHROP\\C',4.4,RED84,3.7);b,_,w2=line('SAFETY FIRST',1.66,LAT,9);print([round(v) for v in (w1,w2)],'per unit of height',w1/440,w2/166)
    W=max(a.shape[1],b.shape[1])+80;o=np.zeros((a.shape[0]+b.shape[0]+140,W),np.float32);y=30
    for m in (a,b): x=(W-m.shape[1])//2;o[y:y+m.shape[0],x:x+m.shape[1]]=m;y+=m.shape[0]+60
    cv2.imwrite(sys.argv[1],(o*255).astype(np.uint8))
