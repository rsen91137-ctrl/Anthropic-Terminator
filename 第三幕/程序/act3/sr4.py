# cleans and enlarges a few soft frames (Real-ESRGAN general x4, light denoise). job: folder crop(x,y,w,h) network size(w,h) output width frames
import torch,cv2,numpy as np,os,time
from torch import nn
torch.set_num_threads(1); os.nice(8)
class Net(nn.Module):
    def __init__(s,n=32,f=64,up=4):
        super().__init__(); b=[nn.Conv2d(3,f,3,1,1),nn.PReLU(f)]
        for _ in range(n): b+=[nn.Conv2d(f,f,3,1,1),nn.PReLU(f)]
        b+=[nn.Conv2d(f,3*up*up,3,1,1)]; s.body=nn.ModuleList(b); s.up=nn.PixelShuffle(up)
    def forward(s,x):
        o=x
        for l in s.body: o=l(o)
        return s.up(o)+nn.functional.interpolate(x,scale_factor=4,mode='nearest')
A=torch.load('../sr/general-x4v3.pth',map_location='cpu',weights_only=True)['params']; B=torch.load('../sr/general-wdn-x4v3.pth',map_location='cpu',weights_only=True)['params']; dn=.7; net=Net(); net.load_state_dict({k:A[k]*dn+B[k]*(1-dn) for k in A}); net.eval()
J=[('t3',(8,64,624,352),(624,352),1920,range(18,36,2))]
t=time.time()
for d,(x,y,w,h),(a,b),ow,fr in J:
    o=f'ex/{d}_sr{ow}'; os.makedirs(o,exist_ok=True)
    for k in fr:
        if os.path.exists(f'{o}/{k:03d}.jpg'): continue
        im=cv2.imread(f'ex/{d}/{k:03d}.jpg')[y:y+h,x:x+w]; im=cv2.resize(im,(a,b),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32)/255
        with torch.inference_mode(): r=net(torch.from_numpy(im.transpose(2,0,1).copy())[None])[0].clamp(0,1).numpy().transpose(1,2,0)[:,:,::-1]
        cv2.imwrite(f'{o}/{k:03d}.jpg',cv2.resize((r*255+.5).astype(np.uint8),(ow,round(ow*b/a)),interpolation=cv2.INTER_AREA),[1,96]); print(d,k,round(time.time()-t,1),flush=True)
