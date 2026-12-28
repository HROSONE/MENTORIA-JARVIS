# hy.py host fn_nome saida frente costas esquerda direita passos semente
import sys,json,time,uuid,requests
h,fn,sai=sys.argv[1:4]; V=sys.argv[4:8]; passos=int(sys.argv[8]); sem=int(sys.argv[9]); oct_=int(sys.argv[10]) if len(sys.argv)>10 else 380
B=f'https://{h}.hf.space'; s=requests.Session(); s.headers['User-Agent']='Mozilla/5.0 (compatible; media-search/1.0)'
cfg=s.get(B+'/config',timeout=30).json(); i=next(k for k,d in enumerate(cfg['dependencies']) if d.get('api_name')==fn); C={c['id']:c for c in cfg['components']}
def up(f):
    if f=='-': return None
    r=s.post(B+'/upload',files={'files':(f.split('/')[-1],open(f,'rb'),'image/png')},timeout=60); r.raise_for_status(); p=r.json()[0]; return dict(path=p,url=f'{B}/file={p}',orig_name=f.split('/')[-1],meta={'_type':'gradio.FileData'})
unica=(sys.argv[11] if len(sys.argv)>11 else '-'); im=[up(f) for f in V]; u0=up(unica); prim=C[cfg['dependencies'][i]['inputs'][0]]['type']
data=[None if prim=='state' else '',u0,*im,passos,5.0,sem,oct_,True,8000,False]; ses=uuid.uuid4().hex[:11]
r=s.post(B+'/queue/join',json=dict(data=data,fn_index=cfg['dependencies'][i].get('id',i),session_hash=ses,event_data=None,trigger_id=None),timeout=60); print(r.status_code,r.text[:200])
t0=time.time()
with s.get(B+'/queue/data',params=dict(session_hash=ses),stream=True,timeout=600) as r:
    for l in r.iter_lines():
        if not l.startswith(b'data:'): continue
        m=json.loads(l[5:]); k=m.get('msg'); 
        if k in('estimation','process_starts','process_completed'): print(round(time.time()-t0),k,str(m.get('output') or m.get('rank'))[:700],flush=True)
        if k=='process_completed':
            def acha(o):
                if isinstance(o,dict):
                    if o.get('url') or o.get('path'): yield o
                    for v in o.values(): yield from acha(v)
                elif isinstance(o,list):
                    for v in o: yield from acha(v)
            for n,o in enumerate(acha(m.get('output'))):
                u=o.get('url') or f"{B}/file={o['path']}"; e=u.split('.')[-1].split('?')[0][:5]
                if e in('glb','obj','ply'): open(f'{sai}_{n}.{e}','wb').write(s.get(u,timeout=120).content); print('BAIXOU',f'{sai}_{n}.{e}')
            break
        if k=='close_stream': break
