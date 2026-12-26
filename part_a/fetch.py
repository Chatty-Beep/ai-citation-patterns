"""Sample lists and fetch Semantic Scholar metadata. Cached; safe to rerun."""
import pandas as pd, numpy as np, json, gzip, glob, time, requests, hashlib
from pathlib import Path
R=Path("part_a/raw"); C=Path("part_a/cache"); C.mkdir(exist_ok=True)
S=requests.Session(); URL="https://api.semanticscholar.org/graph/v1/paper/batch"
def batch(ids,fields):
    f=C/(hashlib.sha1((fields+'|'.join(ids)).encode()).hexdigest()+'.json.gz')
    if f.exists(): return json.loads(gzip.decompress(f.read_bytes()))
    for k in range(12):
        r=S.post(URL,params={'fields':fields},json={'ids':ids},timeout=60)
        if r.status_code==200:
            f.write_bytes(gzip.compress(r.content)); time.sleep(1.1); return r.json()
        if r.status_code not in (429,500,502,503,504): raise RuntimeError(f"{r.status_code} {r.text[:200]}")
        time.sleep(min(2**k,30))
    raise RuntimeError("gave up")
rng=np.random.default_rng(20261225)
q=pd.read_parquet(R/"optin_queries_anonymized.parquet").sort_values('query_ts')
q['k']=q['query'].str.lower().str.split().str.join(' '); q=q.drop_duplicates(['tool','k']).drop_duplicates(['tool','thread_id'])
s=pd.read_parquet(R/"pf_shown_results_anonymized.parquet",columns=['thread_id','result_position','corpus_id'])
r=pd.read_parquet(R/"report_corpus_ids_anonymized.parquet").drop_duplicates()
c=pd.read_parquet(R/"s2_link_clicks_anonymized.parquet"); c=c[c.tool=='pf'][['thread_id','corpus_id']].drop_duplicates()
pf=np.sort(np.intersect1d(q[q.tool=='pf'].thread_id,s.thread_id.unique())); sq=np.sort(np.intersect1d(q[q.tool=='sqa'].thread_id,r.thread_id.unique()))
a=rng.choice(pf,2500,replace=False); b=rng.choice(sq,2500,replace=False)
ck=rng.choice(np.setdiff1d(np.intersect1d(pf,c.thread_id.unique()),a),1500,replace=False)
top=lambda t:s[s.thread_id.isin(t)].sort_values(['thread_id','result_position']).groupby('thread_id').head(20)[['thread_id','corpus_id']]
L=pd.concat([top(a).assign(kind='pf'),r[r.thread_id.isin(b)].sample(frac=1,random_state=1).groupby('thread_id').head(20).assign(kind='sqa'),
  top(ck).assign(kind='ck_shown'),c[c.thread_id.isin(ck)].assign(kind='ck_clicked')]).rename(columns={'thread_id':'list'})
dois=[]
for f in sorted(glob.glob("field_study/cache/p2025_*.json.gz")):
    d=json.loads(gzip.open(f).read()); d=d.get('results',d) if isinstance(d,dict) else d
    dois+=[x['doi'].split('doi.org/')[1] for x in d if x.get('doi')]
dois=sorted(set(dois)); print("human dois",len(dois),flush=True)
rows=[];found=0;t0=time.time()
for i in range(0,len(dois),50):
    for doi,p in zip(dois[i:i+50],batch(['DOI:'+d for d in dois[i:i+50]],'corpusId,references.corpusId')):
        refs=[x['corpusId'] for x in ((p or {}).get('references') or []) if x.get('corpusId')]
        found+=bool(refs); rows+=[(doi,int(x),'human') for x in set(refs)]
H=pd.DataFrame(rows,columns=['list','corpus_id','kind']).sort_values(['list','corpus_id']).sample(frac=1,random_state=1).groupby('list').head(20)
print("human lists with references",found,round(time.time()-t0),'s',flush=True)
L=pd.concat([L,H]); L.to_csv("part_a/lists.csv.gz",index=False)
ids=sorted(L.corpus_id.astype(int).unique()); print("papers",len(ids),flush=True); m=[]
for i in range(0,len(ids),500):
    if i%10000==0: print(i,round(time.time()-t0),'s',flush=True)
    for k,p in zip(ids[i:i+500],batch([f'CorpusId:{x}' for x in ids[i:i+500]],'year,citationCount,s2FieldsOfStudy')):
        if p:
            fs=p.get('s2FieldsOfStudy') or []; mod=[x['category'] for x in fs if x['source']=='s2-fos-model'] or [x['category'] for x in fs]
            m.append((k,p.get('year'),p.get('citationCount'),mod[0] if mod else None))
pd.DataFrame(m,columns=['corpus_id','year','cites','field']).to_csv("part_a/meta.csv.gz",index=False); print("done",len(m),round(time.time()-t0))
