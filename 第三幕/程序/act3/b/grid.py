import cv2,numpy as np,sys
d,out,cols,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); K=[int(x) for x in sys.argv[5].split(',')]; I=[]
for k in K:
    i=cv2.imread(f'{d}/{k:04d}.jpg'); i=cv2.resize(i,(w,int(w*i.shape[0]/i.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(i,str(k),(6,20),0,.6,(0,255,255),1,cv2.LINE_AA); I.append(i)
while len(I)%cols: I.append(I[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(I[j:j+cols]) for j in range(0,len(I),cols)]),[1,88])
