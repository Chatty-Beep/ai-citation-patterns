"""Fill missing batches with OpenAlex's zero-credit single-work lookups."""
from collect import *
def one(w):
    if not hasattr(local,'s'):local.s=requests.Session()
    for i in range(6):
        try:
            r=local.s.get('https://api.openalex.org/works/'+w,params={'select':'id,primary_topic,publication_year'},timeout=25)
            if r.headers.get('X-RateLimit-Cost-USD','0') not in ('0','0.0'):raise RuntimeError('check costs')
            if r.status_code in (404,410):return None
            if r.status_code==429 and "requests_per_second" in r.text: time.sleep(2+i); continue
            if r.status_code==429:raise RuntimeError(r.text[:350])
            r.raise_for_status()
            a=r.json()
            return a if a['id'].endswith('/'+w) else None
        except (requests.RequestException,ValueError):
            time.sleep(2**i)
    raise RuntimeError(w)
if __name__=='__main__':
    with ThreadPoolExecutor(6) as pool:
        for name,params in reversed(json.load(open('batches.json'))):
            path=cache/(name+'.json.gz')
            if path.exists():continue
            tasks=[]
            for w in params['filter'].split(':')[1].split('|'):
                tasks.append(pool.submit(one,w))
                time.sleep(.116)
                if len(tasks)==1:tasks[0].result()
            data=[t.result() for t in tasks if t.result()]
            with gzip.open(path.with_suffix('.part'),'wt') as f:json.dump(data,f)
            path.with_suffix('.part').replace(path)
            print(name,len(data),flush=True)

