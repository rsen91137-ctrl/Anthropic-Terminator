# the three words of the machine view on their own, transparent: python3 layer6.py out_folder   frames 528-575 -> 0000.png ...
import sys; import a4; from a4 import *; o=sys.argv[1]; os.makedirs(o,exist_ok=True)
for t in range(528,576):
    z=np.zeros((VH,W,3),F32); a=np.clip(hud(z,t),0,1); b=np.clip(hud(z+1,t),0,1); al=np.clip(1-(b-a).min(2),0,1); c=a/np.maximum(al,1e-3)[...,None]; q=np.zeros((H,W,4),F32); q[BAR:BAR+VH,:,:3]=np.clip(c,0,1); q[BAR:BAR+VH,:,3]=al*(al>.012); cv2.imwrite(f'{o}/{t-528:04d}.png',(q*255+.5).astype(np.uint8))
