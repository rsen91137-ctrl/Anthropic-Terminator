"""Cleans the soft DVD-trailer frames with Real-ESRGAN (runs on the CPU, about 2.5 s a frame, 72 frames). Optional: without it plates.py falls back to a plain filter."""
import torch,cv2,numpy as np,os,sys,time
from torch import nn
torch.set_num_threads(4)
class Net(nn.Module):
    def __init__(s,n=32,f=64,up=4):
        super().__init__(); b=[nn.Conv2d(3,f,3,1,1),nn.PReLU(f)]
        for _ in range(n): b+=[nn.Conv2d(f,f,3,1,1),nn.PReLU(f)]
        b+=[nn.Conv2d(f,3*up*up,3,1,1)]; s.body=nn.ModuleList(b); s.up=nn.PixelShuffle(up)
    def forward(s,x):
        o=x
        for l in s.body: o=l(o)
        return s.up(o)+nn.functional.interpolate(x,scale_factor=4,mode='nearest')
A=torch.load('work/weights/realesr-general-x4v3.pth',map_location='cpu',weights_only=True)['params']; B=torch.load('work/weights/realesr-general-wdn-x4v3.pth',map_location='cpu',weights_only=True)['params']
dn=.75; net=Net(); net.load_state_dict({k:A[k]*dn+B[k]*(1-dn) for k in A}); net.eval()
def up(im,w,h,ow,oh):
    x=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32)/255
    with torch.inference_mode(): y=net(torch.from_numpy(x.transpose(2,0,1).copy())[None])[0].clamp(0,1).numpy().transpose(1,2,0)[:,:,::-1]
    return cv2.resize((y*255+.5).astype(np.uint8),(ow,oh),interpolation=cv2.INTER_AREA)
jobs=[('a',i) for i in list(range(9,24,2))+list(range(69,120,2))]+[('c',i) for i in list(range(4,33,2))+list(range(36,57,2))+list(range(102,125,2))]
sel=sys.argv[1:]; t=time.time(); n=0
for c,i in jobs:
    p=f'work/sr/{c}/{i:04d}.jpg'; s=f'work/dvd/{c}/{i:04d}.jpg'
    if sel and f'{c}{i}' not in sel: continue
    if not os.path.exists(s) or (os.path.exists(p) and not sel): continue
    os.makedirs(f'work/sr/{c}',exist_ok=True); im=cv2.imread(s)[:,240:1680]; cv2.imwrite(p,up(im,640,480,2160,1620),[1,96]); n+=1
print(n,round(time.time()-t,1),'s')
