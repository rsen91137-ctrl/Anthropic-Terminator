# the same frames with timecode, beat blocks and shot names in the black bar
import sys; from b3 import *; os.makedirs(B+'work/n',exist_ok=True)
for k in range(int(sys.argv[1]),456,4):
    if os.path.exists(f'{B}work/c/{k:04d}.jpg') and not os.path.exists(f'{B}work/n/{k:04d}.jpg'): im=cv2.imread(f'{B}work/c/{k:04d}.jpg').astype(F32)/255; cv2.imwrite(f'{B}work/n/{k:04d}.jpg',(np.clip(notes(im,k-24),0,1)*255).astype(np.uint8),[1,94])
