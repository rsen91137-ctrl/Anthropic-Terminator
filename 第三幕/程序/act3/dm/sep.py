import torch,numpy as np,subprocess,sys,time
from scipy.io import wavfile
torch.set_num_threads(3)
from demucs.pretrained import get_model
from demucs.apply import apply_model
t=time.time(); m=get_model('htdemucs_ft' if len(sys.argv)>1 else 'htdemucs'); m.eval(); print('model',time.time()-t,m.sources if hasattr(m,'sources') else '')
y=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss','50','-t','26','-i','../../film/src/t1_35.mp4','-vn','-ac','2','-ar','44100','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).T.copy()
x=torch.from_numpy(y)[None]; r=x.mean(1,keepdim=True); mu,sd=r.mean(),r.std(); 
with torch.no_grad(): o=apply_model(m,(x-mu)/sd,shifts=1,split=True,overlap=.25)[0]*sd+mu
for i,n in enumerate(m.sources): wavfile.write(f't1_{n}.wav',44100,(np.clip(o[i].numpy().T,-1,1)*32767).astype(np.int16)); print(n,float(o[i].abs().max()))
print('done',time.time()-t)
