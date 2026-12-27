# the cue sheet for whoever lays the music, and a click track: python3 卡点表.py -> 卡点表.md, 节拍导轨.wav
import sys,re,os,numpy as np; H=os.path.dirname(os.path.abspath(__file__))+'/'; R=H+'../'; sys.path[:0]=[R+p for p in ('第二幕/程序','第三幕/程序','第四幕/程序','片尾/程序')]
import shots3,shots5,shots6,shots7
tc=lambda g:f'{g//1440}:{g//24%60:02d}:{g%24:02d}'
A=[]
for l in open(R+'第一幕/README.md'):
    m=re.match(r'\| ((?:0:\d\d:\d\d、?)+) \| ([^|]+) \| ([^|]*) \|',l)
    if m:
        for x in m[1].split('、'): a,b,c=map(int,x.split(':')); A.append((a*1440+b*24+c,m[2].strip()))
A.sort(); A=[('第一幕',f,p) for f,p in A]
for n,o,s in (('第二幕',384,shots3.SH),('第三幕',816,shots5.SH),('第四幕',1248,shots6.SH),('片尾',1872,shots7.SH)): A+=[(n,o+x[0],x[3]) for x in s]
M1=[(0,'低音铺底，还没有节拍',0),(48,'鼓进来：长长短短短',0),(96,'鼓停，让给三排字',1),(144,'主题进来',0),(376,'全静',1)]
M=[('第一幕',a,w,r) for a,w,r in M1]
for n,o,m in (('第二幕',384,shots3.MUS),('第三幕',816,shots5.MUS),('第四幕',1248,shots6.MUS),('片尾',1872,shots7.MUS)): M+=[(n,o+a,w,r) for a,w,r in m]
E=[x[1] for x in M[1:]]+[2328]; hit={0:'第 1 下，最重',12:'第 2 下',24:'第 3 下',32:'第 4 下',40:'第 5 下'}
BIG={106:'ANTHROP\\C 急停',144:'进 2026',672:'门关上',960:'《时代》标题',1152:'STOP',1464:'回车：以后不用再问',1488:'井盖滑开',1632:'冲击波到，全片最重',1680:'灰里走出来',1812:'LESS 灭掉',1824:'红眼睁开',1908:'撞停在 2026',2136:'头骨红眼亮',2208:'灰砸成 ANTHROP\\C',2256:'SKYNET?'}
D='''# 配乐卡点表

全片 1:37:00，2328 帧，后面 3 秒声明卡没有声音。时间写成 分:秒:帧，24 帧一秒。

- 一小节 2 秒，48 帧，从 0:00:00 一直排到 1:37:00，中间不断、不错位。换算成速度是 120 BPM，4/4 拍。
- 每小节五下：第 0、12、24、32、40 帧，就是 Main Title 的“长、长、短短短”。除了少数几处，切点都落在这五下。
- [节拍导轨.wav](%E8%8A%82%E6%8B%8D%E5%AF%BC%E8%BD%A8.wav) 每一下响一声，小节头最响。拖进时间线从 0 开始对，配完静音就行。
- 合并版里只有音效、原声和两句机器念白。标“全静”的地方，音效也是真的没有声音，配乐别盖过去。

## 音乐大结构

| 从 | 到 | 长度 | 哪一幕 | 音乐做什么 |
| --- | --- | --- | --- | --- |
'''+'\n'.join(f'| {tc(a)} | {tc(e)} | {(e-a)/24:.2f} 秒 | {n} | {"**"+w+"**" if r else w} |' for (n,a,w,r),e in zip(M,E))+'''

## 最该砸中的地方

| 时间 | 第几帧 | 画面 |
| --- | --- | --- |
'''+'\n'.join(f'| {tc(f)} | {f} | {w} |' for f,w in sorted(BIG.items()))+'''

## 每一个切点

| 时间 | 秒 | 第几帧 | 小节 | 落在 | 画面 |
| --- | --- | --- | --- | --- | --- |
'''
last=None
for n,f,p in A:
    if n!=last: D+=f'| | | | | | **{n}** |\n'; last=n
    D+=f'| {tc(f)} | {f/24:.3f} | {f} | {f//48+1} | {hit.get(f%48,"不在鼓点上")} | {p} |\n'
open(H+'卡点表.md','w').write(D); off=[(tc(f),p) for n,f,p in A if f%48 not in hit]; print(len(A),'cuts; off the beat:',off); print('order ok',all(a[1]<b[1] for a,b in zip(A,A[1:])),all(a[1]<b[1] for a,b in zip(M,M[1:])),'BIG on a cut or known hit',[tc(f) for f in BIG if f not in {x[1] for x in A}])
from scipy.io import wavfile; SR=48000; y=np.zeros(97*SR); g={0:(.8,1500),12:(.45,1000),24:(.5,1000),32:(.42,1000),40:(.42,1000)}
for b in range(49):
    for k,(v,q) in g.items():
        if b*48+k>=2328: continue
        t=np.arange(int(.045*SR))/SR; i=(b*48+k)*2000; y[i:i+len(t)]+=v*np.sin(2*np.pi*q*t)*np.exp(-t*90)
wavfile.write(H+'节拍导轨.wav',SR,(y*32767).astype(np.int16))
