import sys,subprocess,numpy as np,cv2
# strip.py file start end step(frames at 24) out cols width
f,a,b,st,out,cols,w=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),sys.argv[5],int(sys.argv[6]),int(sys.argv[7])
p=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().split(',')[:2]; W,H=int(p[0]),int(p[1]); h=round(w*H/W/2)*2
r=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-i',f,'-t',str(b-a),'-vf',f'fps=24,scale={w}:{h}','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
F=np.frombuffer(r,np.uint8).reshape(-1,h,w,3)[::st].copy(); L=[]
for k,i in enumerate(F): cv2.putText(i,'%.2f'%(a+k*st/24),(6,18),0,.55,(0,255,255),1,cv2.LINE_AA); L.append(i)
while len(L)%cols: L.append(np.zeros_like(L[0]))
cv2.imwrite(out,np.vstack([np.hstack(L[k:k+cols]) for k in range(0,len(L),cols)]),[1,88]); print(out,len(F),W,H)
