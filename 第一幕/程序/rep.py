"""Replicate client with a hard spending cap. Every paid call is written to the ledger before it is sent."""
import json,os,sys,time,fcntl,urllib.request,urllib.error,base64,mimetypes
CAP=float(os.environ.get('REPLICATE_CAP','0.80')); D=os.path.dirname(os.path.abspath(__file__))+'/work/gen'; [os.makedirs(f'{D}/{x}',exist_ok=True) for x in ('img','vid','log')]; LED=D+'/ledger.jsonl'; API='https://api.replicate.com/v1'
def spent():
    if not os.path.exists(LED): return 0.
    rows={}
    for l in open(LED,encoding='utf-8'):
        r=json.loads(l); rows[r['key']]=r
    return round(sum(r['usd'] for r in rows.values()),4)
def book(key,usd,**k):
    with open(D+'/ledger.lock','w') as lk:
        fcntl.flock(lk,fcntl.LOCK_EX); s=spent()
        new=not any(json.loads(l)['key']==key for l in open(LED,encoding='utf-8')) if os.path.exists(LED) else True
        if new and s+usd>CAP+1e-9: raise SystemExit(f'STOP: {key} costs {usd:.4f}, already {s:.4f}, cap {CAP}')
        with open(LED,'a',encoding='utf-8') as f: f.write(json.dumps(dict(key=key,usd=usd,t=int(time.time()),**k),ensure_ascii=False)+'\n')
def call(method,url,body=None,headers=None,tries=8):
    h={'Content-Type':'application/json','User-Agent':'research-script/1.0'}; h.update(headers or {}); k=os.environ.get('REPLICATE_API_TOKEN')
    if k: h['Authorization']='Bearer '+k      # never write the token into a file
    for i in range(tries):
        try:
            r=urllib.request.urlopen(urllib.request.Request(url,data=None if body is None else json.dumps(body).encode(),headers=h,method=method),timeout=70); return r.status,json.loads(r.read() or b'{}')
        except urllib.error.HTTPError as e:
            t=e.read().decode(errors='replace')
            if e.code==429 and i<tries-1:
                w=int(e.headers.get('retry-after') or 0) or 10; time.sleep(min(w,30)+1); continue
            return e.code,{'error':t[:600]}
def uri(p): return f"data:{mimetypes.guess_type(p)[0]};base64,"+base64.b64encode(open(p,'rb').read()).decode()
def run(key,model,inp,usd,ext):
    out=f"{D}/{'vid' if ext=='mp4' else 'img'}/{key}.{ext}"
    book(key,usd,model=model,state='sent'); st,r=call('POST',f'{API}/models/{model}/predictions',{'input':inp})
    if st not in (200,201,202): book(key,0.,model=model,state=f'rejected {st}'); print(key,'REJECTED',st,r.get('error')); return None
    t0=time.time()
    while r.get('status') not in ('succeeded','failed','canceled') and time.time()-t0<560: time.sleep(4); st2,q=call('GET',r['urls']['get']); r=q if st2==200 else r
    if r.get('status')!='succeeded': book(key,usd,model=model,state=r.get('status'),id=r.get('id')); print(key,r.get('status'),str(r.get('error'))[:300]); return None
    o=r['output']; o=o if isinstance(o,list) else [o]; json.dump(dict(id=r['id'],model=model,output=o,metrics=r.get('metrics'),input={k:(v if not str(v).startswith('data:') and 'data:' not in str(v)[:40] else '<file>') for k,v in inp.items()}),open(f'{D}/log/{key}.json','w'),ensure_ascii=False,indent=1)
    for i,u in enumerate(o):
        p=out if i==0 else out.replace('.'+ext,f'_{i}.{ext}'); open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-script/1.0'}),timeout=120).read())
    book(key,usd,model=model,state='ok',id=r['id']); print(key,'ok %.0fs'%(time.time()-t0),os.path.getsize(out),'| total $%.4f'%spent()); return out
if __name__=='__main__': print('spent',spent())
