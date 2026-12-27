# the finished frames with timecode, beat blocks and shot names in the black bars
import sys; D5=__import__("os").path.dirname(__import__("os").path.abspath(__file__))+"/"; sys.path[:0]=[D5,D5+"../b"]; from b4 import *; from shots5 import SH,MUS; from b2 import SRCCOL,wid; SRCCOL=dict(SRCCOL,真文件=(1,1,1))
def notes(im,t):                                                             # t<0: the last second of act two, to show the join
    g=t+816; a=[x for x in SH if x[0]<=t][-1] if t>=0 else (0,0,'黑场' if t>=-8 else '自制','第二幕最后 1 秒','从这里接上'); mu=[x for x in MUS if x[0]<=t][-1] if t>=0 else (0,'全静' if t>=-8 else '第二幕',1)
    a=tuple(x.replace('“','「').replace('”','」') if isinstance(x,str) else x for x in a)
    im=ink(im,mask(lambda d:d.text((60,42),f'0:{g//24:02d}:{g%24:02d}',font=font('P',42),fill=255,anchor='lm')),(1,1,1)); im=ink(im,mask(lambda d:put(d,290,43,mu[1],'S',30)),RED if mu[2] else (.66,.65,.62)); b=t%48; x=1330
    for q,w in ((0,12),(12,12),(24,8),(32,8),(40,8)): ww=w*11.2-8; ag=b-q; hh=40 if 0<=ag<3 else 24; col=(1,1,1) if 0<=ag<3 else RED if 0<=ag<w else (.48,.16,.12) if ag>=0 else (.17,.17,.16); cv2.rectangle(im,(int(x),int(42-hh/2)),(int(x+ww),int(42+hh/2)),tuple(col[::-1]),-1); x+=w*11.2
    w=wid(a[2],'S',36); im=ink(im,mask(lambda d:put(d,60,102,a[2],'S',36)),SRCCOL[a[2]]); w2=wid(a[3],'S',36); im=ink(im,mask(lambda d:put(d,60+w+24,102,a[3],'S',36)),(.95,.94,.90)); return ink(im,mask(lambda d:put(d,60+w+w2+58,102,a[4],'s',32)),(.70,.69,.66))
if __name__=='__main__':
    F_,O=sys.argv[1:3]; os.makedirs(O,exist_ok=True); i,n=(int(x) for x in sys.argv[3].split('/'))
    for k in range(i,456,n):
        p=f'{D5}../b/lead/{k:04d}.jpg' if k<24 else f'{F_}/{k-24:04d}.jpg'
        if os.path.exists(p) and not os.path.exists(f'{O}/{k:04d}.jpg'): cv2.imwrite(f'{O}/{k:04d}.jpg',(np.clip(notes(cv2.imread(p).astype(F32)/255,k-24),0,1)*255).astype(np.uint8),[1,92])
