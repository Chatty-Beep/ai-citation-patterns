import requests,random,time,gzip,json,threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
fields=[11,12,13,14,16,17,19,20,22,23,25,26,27,31,32,33]
cache=Path('cache')
cache.mkdir(exist_ok=True)
local=threading.local()
def get(pair):
    name,params=pair
    path=cache/(name+'.json.gz')
    if path.exists():
        with gzip.open(path) as f:return json.load(f)
    if not hasattr(local,'s'): local.s=requests.Session()
    for i in range(6):
        try:
            r=local.s.get('https://api.openalex.org/works',params=dict(per_page=100,**params),timeout=45)
            if r.status_code==429 and int(r.headers.get('X-RateLimit-Remaining',1))<=0:raise RuntimeError('budget')
            r.raise_for_status()
            data=r.json()['results']
            with gzip.open(path.with_suffix('.tmp'),'wt') as f:json.dump(data,f)
            path.with_suffix('.tmp').replace(path)
            print(name,len(data),r.headers.get('X-RateLimit-Remaining'),flush=True)
            time.sleep(.55)
            return data
        except (requests.RequestException,ValueError) as e:
            print(name,str(e)[:90],flush=True)
            time.sleep(2**i)
    raise RuntimeError(name)
def sample(a):
    refs=sorted(set(a['referenced_works']))
    return random.Random(a['id']).sample(refs,min(len(refs),5))
def main():
    jobs=[(f'p{y}_{f}',dict(filter=f'publication_year:{y},type:article,has_references:true,primary_topic.field.id:{f}',select='id,doi,publication_year,primary_topic,referenced_works,primary_location,title',sample=100,seed=16621+y*100+f)) for y in range(2018,2026) for f in fields]
    with ThreadPoolExecutor(4) as pool:
        papers=[a for page in pool.map(get,jobs) for a in page]
        ids=sorted({x.split('/')[-1] for a in papers for x in sample(a)})
        print('Totals',len(papers),len(ids),flush=True)
        import hashlib
        batches=[]
        for i in range(0,len(ids),100):
            values='|'.join(ids[i:i+100])
            batches.append(('r'+hashlib.sha256(values.encode()).hexdigest()[:16],dict(filter='openalex:'+values,select='id,publication_year,primary_topic')))
        Path('batches.json').write_text(json.dumps(batches))
        list(pool.map(get,batches))
if __name__=='__main__':main()
