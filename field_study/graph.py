"""Offline graph construction. Run from this directory."""
import csv,gzip,json,re,statistics as st
from pathlib import Path
from collect import sample,fields
def dump(name,rows):
    with open(name+'.csv','w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
def read(n):
    with gzip.open('cache/'+n+'.json.gz') as f:return json.load(f)
def short(s):return s.split('/')[-1]
def topic(a,level):
    return short(((a.get('primary_topic') or {}).get(level) or {}).get('id',''))
def build():
    lookup={a['id']:a for n,_ in json.load(open('batches.json')) for a in read(n)}
    papers,edges=[],[]
    for y in range(2018,2026):
        for f in fields:
            page=read(f'p{y}_{f}')
            assert len(page)==100
            for a in page:
                assert a['publication_year']==y and int(topic(a,'field'))==f
                loc=a['primary_location'] or {}
                src=loc.get('source') or {}
                p=dict(id=short(a['id']),year=y,field_id=f,field=a['primary_topic']['field']['display_name'],
                       journal=int(src.get('type')=='journal'),source=short(src.get('id','')),
                       covid=int(bool(re.search(r'covid|sars[- ]?cov|coronavirus',a['title'] or '',re.I))),
                       degree=len(set(a['referenced_works'])))
                values={k:[] for k in ['age','old','cross','domain','capped']}
                refs=sample(a)
                for x in refs:
                    b=lookup.get(x,{})
                    year=b.get('publication_year')
                    field=topic(b,'field')
                    domain=topic(b,'domain')
                    edges.append(dict(citing=p['id'],cited=short(x),matched=int(bool(b)),year=year,field=field,domain=domain))
                    if year and 1500<=year<=y:
                        age=y-year
                        values['age'].append(age)
                        values['old'].append(100*(age>=10))
                        values['capped'].append(min(age,50))
                    if field:values['cross'].append(100*(field!=str(f)))
                    if domain:values['domain'].append(100*(domain!=topic(a,'domain')))
                p.update(draws=len(refs),dated=len(values['age']),classified=len(values['cross']))
                p.update({k:st.mean(v) if v else None for k,v in values.items()})
                papers.append(p)
    assert len({p['id'] for p in papers})==12800
    dump('papers',papers)
    dump('edges',edges)
    print(len(edges),sum(e['matched'] for e in edges),sum(p['dated'] for p in papers),sum(p['classified'] for p in papers))
if __name__=='__main__':build()
