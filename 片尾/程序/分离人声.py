# takes the music out from under the one line of the special edition trailer: pip install demucs, then run it once -> work/t2se_vocals.wav
import torch,numpy as np,subprocess,os,time
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from scipy.io import wavfile
torch.set_num_threads(3)
from demucs.pretrained import get_model
from demucs.apply import apply_model
t=time.time(); m=get_model('htdemucs'); m.eval(); print('model',time.time()-t,m.sources if hasattr(m,'sources') else '')
y=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss','122','-t','14','-i','work/src/t2_se.mp4','-vn','-ac','2','-ar','44100','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).T.copy()
x=torch.from_numpy(y)[None]; r=x.mean(1,keepdim=True); mu,sd=r.mean(),r.std(); 
with torch.no_grad(): o=apply_model(m,(x-mu)/sd,shifts=1,split=True,overlap=.25)[0]*sd+mu
i=m.sources.index('vocals'); wavfile.write('work/t2se_vocals.wav',44100,(np.clip(o[i].numpy().T,-1,1)*32767).astype(np.int16))
print('done',time.time()-t)
