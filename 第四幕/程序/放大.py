# cleans and enlarges the shots taken from the old 640 x 480 trailer of the third film (Real-ESRGAN general x4, half denoise): machines, maps, clouds only. Never used on a real face
# python3 放大.py [part number] [number of parts]      weights: work/weights/, download addresses in the README of act one
import torch,cv2,numpy as np,os,sys,time,glob
from torch import nn
torch.set_num_threads(1); cv2.setNumThreads(1); os.chdir(os.path.dirname(os.path.abspath(__file__)))
class Net(nn.Module):
    def __init__(s,n=32,f=64,up=4):
        super().__init__(); b=[nn.Conv2d(3,f,3,1,1),nn.PReLU(f)]
        for _ in range(n): b+=[nn.Conv2d(f,f,3,1,1),nn.PReLU(f)]
        b+=[nn.Conv2d(f,3*up*up,3,1,1)]; s.body=nn.ModuleList(b); s.up=nn.PixelShuffle(up)
    def forward(s,x):
        o=x
        for l in s.body: o=l(o)
        return s.up(o)+nn.functional.interpolate(x,scale_factor=4,mode='nearest')
A=torch.load('work/weights/realesr-general-x4v3.pth',map_location='cpu',weights_only=True)['params']; B=torch.load('work/weights/realesr-general-wdn-x4v3.pth',map_location='cpu',weights_only=True)['params']; dn=.5
net=Net(); net.load_state_dict({k:A[k]*dn+B[k]*(1-dn) for k in A}); net.eval()
X,Y,CW,CH=3,64,630,350                                                         # the picture inside the 4:3 frame
D=dict(mush=range(0,36),city=range(0,26),emerge=range(2,50),fire=range(42,60),hk=range(19,38),swarm=range(11,27),army=range(0,12),truck=range(0,26),map=range(0,13),traj=range(0,11),mon=range(0,10))
J=[(d,k) for d in (sys.argv[3].split(',') if len(sys.argv)>3 else D) for k in D[d]]; p,n=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,1); t=time.time()
for i,(d,k) in enumerate(J[p::n]):
    o=f'work/ex/{d}_big/{k:03d}.jpg'; os.makedirs(os.path.dirname(o),exist_ok=True)
    if os.path.exists(o) or not os.path.exists(f'work/ex/{d}/{k:03d}.jpg'): continue
    im=cv2.imread(f'work/ex/{d}/{k:03d}.jpg')[Y:Y+CH,X:X+CW].astype(np.float32)/255; im=np.clip((im-.088)/.905,0,1)[:,:,::-1]      # the trailer's black is grey
    with torch.inference_mode(): r=net(torch.from_numpy(im.transpose(2,0,1).copy())[None])[0].clamp(0,1).numpy().transpose(1,2,0)[:,:,::-1]
    cv2.imwrite(o,cv2.resize((r*255+.5).astype(np.uint8),(1920,1067),interpolation=cv2.INTER_AREA),[1,96])
    if i%10==0: print(d,k,round(time.time()-t,1),flush=True)
