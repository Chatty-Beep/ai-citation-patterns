"""Collect the Part B panel. Cached and resumable. Computes no outcomes."""
import gzip,hashlib,json,random,sys,time,glob,threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests
H=Path(__file__).parent; C=H/'panel_cache'; C.mkdir(exist_ok=True); KEY=(H/'openalex_key.txt').read_text(encoding='utf-8-sig').strip()
N=7000; SEED=20270101; loc=threading.local(); stat={'calls':0}
def get(sel,**p):
    p['select']=sel; f=C/(hashlib.sha1(json.dumps(p,sort_keys=True).encode()).hexdigest()+'.gz')
    if f.exists(): return json.loads(gzip.decompress(f.read_bytes()))
    if not hasattr(loc,'s'): loc.s=requests.Session()
    for k in range(8):
        try: r=loc.s.get('https://api.openalex.org/works',params={**p,'api_key':KEY},timeout=60)
        except requests.RequestException: time.sleep(2**k); continue
        if r.status_code==200:
            t=f.with_suffix('.tmp'+str(threading.get_ident())); t.write_bytes(gzip.compress(r.content,5)); t.replace(f); stat['calls']+=1; stat['left']=r.headers.get('X-RateLimit-Remaining'); return r.json()
        if r.status_code==429 and float(r.headers.get('X-RateLimit-Remaining-USD') or 1)<.0001: raise SystemExit('allowance used up; rerun after reset')
        if r.status_code not in(429,500,502,503,504): raise SystemExit(f'HTTP {r.status_code}')
        time.sleep(min(3*2**k,60))
    raise SystemExit('kept failing')
s=lambda u:(u or '').rsplit('/',1)[-1]; ch=lambda x,n:[x[i:i+n] for i in range(0,len(x),n)]
base='type:article,has_abstract:true,has_references:true,language:en'
pilot=set()
for f in glob.glob(str(H/'cache'/'*.gz')):
    for w in json.loads(gzip.decompress(open(f,'rb').read()))['results']:
        if set(w)=={'id','authorships'}: pilot|={s(a['author'].get('id')) for a in w['authorships']}
pool=ThreadPoolExecutor(8); A=set(); k=0
while len(A)<N+200:
    for d in pool.map(lambda j:get('id,authorships',filter='publication_year:2018-2021,'+base,sample=100,seed=SEED+j,**{'per-page':100}),range(k,k+8)):
        for w in d['results']: A|={s(a['author'].get('id')) for a in w['authorships'] if a['author_position']=='first' and a['author'].get('id')}
    k+=8; A-=pilot
A=sorted(A); random.Random(SEED).shuffle(A); A=A[:N]; want=set(A); print('candidates',len(A),stat,flush=True)
F='id,publication_year,publication_date,primary_topic,referenced_works,abstract_inverted_index,authorships'; P={}
stack=[(g,y) for g in ch(A,22) for y in range(2018,2027)]
while stack:
    J,stack=stack,[]
    for (g,y),d in zip(J,pool.map(lambda q:get(F,filter=f"authorships.author.id:{'|'.join(q[0])},publication_year:{q[1]},"+base,**{'per-page':100}),J)):
        if d['meta']['count']>100 and len(g)>1: h=len(g)//2; stack+=[(g[:h],y),(g[h:],y)]; continue
        for w in d['results']:
            n=len(w['authorships'])
            if n>25 or len(w['referenced_works'])<5: continue
            for a in w['authorships']:
                i=s(a['author'].get('id'))
                if i in want: P.setdefault(i,{})[s(w['id'])]=(w,a['author_position'])
print('histories done',len(P),stat,flush=True)
out=[];ab={}
for i in sorted(P):
    ws=P[i]; pre=sum(w['publication_year']<=2022 for w,_ in ws.values())
    if pre<3 or len(ws)-pre<3 or len(ws)>90: continue
    by={}
    for k2,(w,pos) in sorted(ws.items()):
        by.setdefault(w['publication_year'],[]).append(k2); ab[k2]=w['abstract_inverted_index']
    for y,ks in by.items():
        pick=set(random.Random(i+str(y)).sample(ks,min(2,len(ks))))
        for k2 in ks:
            w,pos=ws[k2]; t=w.get('primary_topic') or {}
            out.append(dict(author=i,work=k2,year=y,date=w['publication_date'],pos=pos,field=s((t.get('field') or {}).get('id')),domain=s((t.get('domain') or {}).get('id')),
              refs=random.Random(k2).sample(sorted({s(r) for r in w['referenced_works']}),min(20,len(set(w['referenced_works'])))) if k2 in pick else None))
gzip.open(H/'panel.json.gz','wt').write(json.dumps(out)); gzip.open(H/'abstracts.json.gz','wt').write(json.dumps(ab))
R=sorted({r for o in out if o['refs'] for r in o['refs']}); print('usable authors',len({o['author'] for o in out}),'papers',len(out),'with refs',sum(o['refs'] is not None for o in out),'unique refs',len(R),'calls needed',len(R)//100,flush=True)
M={}
for n,d in enumerate(pool.map(lambda g:get('id,publication_year,type,primary_topic,citation_normalized_percentile',filter='ids.openalex:'+'|'.join(g),**{'per-page':100}),ch(R,100))):
    for w in d['results']: M[s(w['id'])]=(w['publication_year'],s(((w.get('primary_topic') or {}).get('field') or {}).get('id')),w.get('type'),(w.get('citation_normalized_percentile') or {}).get('value'))
    if n%500==0: print('ref batch',n,stat,flush=True)
gzip.open(H/'refs.json.gz','wt').write(json.dumps(M)); print('DONE refs',len(M),stat,flush=True)
