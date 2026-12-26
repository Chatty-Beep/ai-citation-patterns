"""Rebuild independent field exposure estimates from the Nature supplement."""
from pathlib import Path
import csv, hashlib, io
from urllib.request import urlopen
import openpyxl

folder = Path(__file__).resolve().parent
url = "https://www.nature.com/magazine-assets/d41586-023-02980-0/26089528"
file = folder / 'nature.xlsx'
data = file.read_bytes() if file.exists() else urlopen(url, timeout=60).read()
assert hashlib.sha256(data).hexdigest() == 'c61a926d2f9ae0da5bea081cdd740c7bf726ea527ff7dfc3164aa375486fdbc0'
headers, *rows = openpyxl.load_workbook(io.BytesIO(data),read_only=True).active.values
assert len(rows) == len({r[0] for r in rows}) == 1659
mapping = {11:114,12:127,13:115,16:117,17:122,19:118,20:119,22:120,
           23:121,26:123,27:116,31:124,32:125,33:126}
assert all('Which best describes your research field' in headers[i] for i in mapping.values())
tasks = dict(search=(58,),review=(57,),either=(57,58),writing=(49,))
def hits(group,indices):
    return sum(any(r[j] for j in indices) for r in group)
assert hits(rows,(58,)) == 233 and hits(rows,(57,)) == 241
with (folder/'nature.csv').open('w',newline='',encoding='utf-8') as f:
    out=csv.writer(f)
    out.writerow(['field_id','n',*[k+'_pct' for k in tasks],*[k+'_n' for k in tasks],
                  'single_n','single_search_pct','nondeveloper_n','nondeveloper_search_pct',
                  'survey_field'])
    for field,i in mapping.items():
        group = [r for r in rows if r[i]]
        single = [r for r in group if sum(map(bool,r[114:129]))==1]
        nondev = [r for r in group if r[2]=='No']
        counts = [hits(group,js) for js in tasks.values()]
        out.writerow([field,len(group),*[round(c*100/len(group),6) for c in counts],*counts,
                      len(single),round(hits(single,(58,))*100/len(single),6),
                      len(nondev),round(hits(nondev,(58,))*100/len(nondev),6),
                      headers[i].split(':')[0]])

# One draw resamples people across all fields together to retain their overlaps.
import numpy as np
rng = np.random.default_rng(20261216)
flags = np.array([[bool(r[i]) for i in mapping.values()] for r in rows],dtype=float)
search = np.array([bool(r[58]) for r in rows],dtype=float)[:,None]
groups=[]
with (folder/'bootstrap.csv').open('w',newline='',encoding='utf-8') as f:
    out=csv.writer(f)
    out.writerow(list(mapping))
    for _ in range(20):
        w=rng.multinomial(len(rows),np.full(len(rows),1/len(rows)),size=100)
        den=w@flags
        assert np.all(den>0)
        scores=100*(w@(flags*search))/den
        out.writerows(scores.round(8))
        groups.append(scores)
scores=np.vstack(groups)
rank=np.argsort(-scores,axis=1,kind='stable').argsort(axis=1)
with (folder/'search_uncertainty.csv').open('w',newline='',encoding='utf-8') as f:
    out=csv.writer(f)
    out.writerow(['field_id','p025_pct','p975_pct','fraction_in_top_half'])
    out.writerows(zip(mapping,*np.percentile(scores,[2.5,97.5],axis=0).round(3),
                      (rank<7).mean(axis=0)))

