import cv2,numpy as np,sys,glob
# rows: name:step
rows=[]; W=240
for a in sys.argv[2:]:
    n,st=a.split(':')[:2]; st=int(st); off=int(a.split(':')[2]) if a.count(':')>1 else 0; f=sorted(glob.glob(f'ex/{n}/*.jpg'))[off::st][:16]; r=[]
    for p in f:
        i=cv2.imread(p); i=cv2.resize(i,(W,int(W*i.shape[0]/i.shape[1]))); i=cv2.copyMakeBorder(i,0,max(0,136-i.shape[0]),0,0,cv2.BORDER_CONSTANT)[:136]; cv2.putText(i,n[:6]+' '+p[-7:-4],(4,14),0,.45,(0,255,255),1,cv2.LINE_AA); r.append(i)
    while len(r)<16: r.append(np.zeros((136,W,3),np.uint8))
    rows.append(np.vstack([np.hstack(r[:8]),np.hstack(r[8:])]))
cv2.imwrite(sys.argv[1],np.vstack(rows),[1,86])
