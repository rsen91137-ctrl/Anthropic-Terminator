# the two lines read by a computer voice -> work/v_will.wav, work/v_think.wav. Kokoro-82M (Apache-2.0), stock voice am_onyx; it imitates no actor
# pip install onnxruntime scipy numpy; from https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX put onnx/model.onnx, tokenizer.json and voices/am_onyx.bin into work/tts/
import json,os,numpy as np,onnxruntime as ort; from scipy.io import wavfile
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/work'); T='tts/'; V=json.load(open(T+'tokenizer.json'))['model']['vocab']; m=ort.InferenceSession(T+'model.onnx'); st=np.fromfile(T+'am_onyx.bin',np.float32).reshape(-1,1,256)
for n,p in (('v_will','bˌʌt wˈɪl ænθɹˈɑpɪk… bəkˈʌm ðə nˈɛkst… skˈInˌɛt?'),('v_think','wˈɜɹθ θˈɪŋkɪŋ əbˈWt.')):          # But will Anthropic become the next Skynet? / Worth thinking about.
    ids=[V[c] for c in p]; a=m.run(None,{'input_ids':np.array([[0,*ids,0]],np.int64),'style':st[len(ids)],'speed':np.array([.92],np.float32)})[0].ravel(); wavfile.write(n+'.wav',24000,(a/np.abs(a).max()*.8*32767).astype(np.int16)); print(n,'%.2f s'%(len(a)/24000))
