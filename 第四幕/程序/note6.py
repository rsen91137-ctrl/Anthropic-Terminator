# the finished frames with timecode, beat blocks and shot names in the black bars. python3 note6.py frames out part/parts      act four; the ending calls main() with its own list
import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))+'/../../第三幕/程序']; import b4; from b4 import *; from b2 import SRCCOL,wid; import cv2
SRCCOL=dict(SRCCOL,真文件=(1,1,1)); fl=lambda x:x.replace('“','「').replace('”','」')
def notes(im,t,SH,MUS,OFF,PRE):                                               # t<0: the last second of the act before, to show the join
    g=t+OFF; a=[x for x in SH if x[0]<=t][-1] if t>=0 else (0,0,'黑场' if PRE[1] and t>=-PRE[1] else '自制',PRE[0]+'最后 1 秒','从这里接上'); mu=[x for x in MUS if x[0]<=t][-1] if t>=0 else (0,PRE[0],1); a=[fl(x) if isinstance(x,str) else x for x in a]
    im=ink(im,mask(lambda d:d.text((60,42),f'{g//1440}:{g//24%60:02d}:{g%24:02d}',font=font('P',42),fill=255,anchor='lm')),(1,1,1)); im=ink(im,mask(lambda d:put(d,290,43,'配乐：'+fl(mu[1]) if t>=0 else fl(mu[1]),'S',30)),RED if mu[2] else (.66,.65,.62)); b=t%48; x=1330
    for q,w in ((0,12),(12,12),(24,8),(32,8),(40,8)): ww=w*11.2-8; ag=b-q; hh=40 if 0<=ag<3 else 24; col=(1,1,1) if 0<=ag<3 else RED if 0<=ag<w else (.48,.16,.12) if ag>=0 else (.17,.17,.16); cv2.rectangle(im,(int(x),int(42-hh/2)),(int(x+ww),int(42+hh/2)),tuple(col[::-1]),-1); x+=w*11.2
    w=wid(a[2],'S',36); im=ink(im,mask(lambda d:put(d,60,102,a[2],'S',36)),SRCCOL[a[2]]); w2=wid(a[3],'S',36); im=ink(im,mask(lambda d:put(d,60+w+24,102,a[3],'S',36)),(.95,.94,.90)); return ink(im,mask(lambda d:put(d,60+w+w2+58,102,a[4],'s',32)),(.70,.69,.66))
def main(SH,MUS,OFF,PRE,N,lead,F_,O,part):                                    # lead(k): the k-th of the 24 frames before the act
    os.makedirs(O,exist_ok=True); i,n=(int(x) for x in part.split('/'))
    for k in range(i,N+24,n): im=lead(k) if k<24 else cv2.imread(f'{F_}/{k-24:04d}.jpg'); cv2.imwrite(f'{O}/{k:04d}.jpg',(np.clip(notes(im.astype(F32)/255,k-24,SH,MUS,OFF,PRE),0,1)*255).astype(np.uint8),[1,92])
def tail(p,n):                                                               # the last second of a finished film
    c=cv2.VideoCapture(p); L=[]
    while True:
        ok,x=c.read()
        if not ok: break
        L=(L+[x])[-24:]
    return lambda k:L[k]
if __name__=='__main__': from shots6 import SH,MUS; main(SH,MUS,1248,('第三幕',8),624,tail(R+'第三幕/第三幕_成片.mp4',432),*sys.argv[1:4])
