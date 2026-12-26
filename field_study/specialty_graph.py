"""Build the four-discipline graph and per-paper data from frozen responses."""
from expand import sources,base,short,topic
from graph import dump
from collections import Counter
import statistics as st, json, gzip, re
from pathlib import Path
def build():
    raw=sources()
    assert len(raw)==len({a['id'] for a in raw})==3200
    counts=Counter(topic(a,'subfield') for a in raw)
    targets=base()
    ids=json.load(open('extra/ids.json'))
    assert set(ids)=={short(x) for a in raw for x in a['referenced_works']}-targets.keys()
    for i in range(0,len(ids),200):
        with gzip.open(f'extra/{i}.json.gz') as f:
            items=json.load(f)
        assert set(short(b['id']) for b in items)<=set(ids[i:i+200])
        for b in items:
            assert short(b['id']) not in targets
            targets[short(b['id'])]=b
    data=[]
    links=[]
    for a in raw:
        s=topic(a,'subfield')
        f=topic(a,'field')
        y=a['publication_year']
        src=(a['primary_location'] or {}).get('source') or {}
        p=dict(id=short(a['id']),doi=a.get('doi'),year=y,parent=f,specialty=s,name=a['primary_topic']['subfield']['display_name'],
               selected=int(counts[s]>=90),journal=int(src.get('type')=='journal'),source=short(src.get('id','')),
               covid=int(bool(re.search(r'covid|sars[- ]?cov|coronavirus',a['title'] or '',re.I))))
        ages=[]
        taxa=Counter()
        n=0
        for ref in a['referenced_works']:
            b=targets.get(short(ref),{})
            t=topic(b,'subfield')
            g=topic(b,'field')
            v=b.get('publication_year')
            age=y-v if v and 1500<=v<=y else None
            if age is not None:ages.append(age)
            group=''
            if t and g:
                group='same' if t==s else ('within' if f==g else 'cross')
                taxa[group]+=1
            links.append(dict(citing=p['id'],cited=short(ref),matched=int(bool(b)),year=v,parent=g,specialty=t,age=age,relation=group))
            n+=1
        m=sum(taxa.values())
        p.update(degree=n,dated=len(ages),classified=m,coverage=100*m/n,age_coverage=100*len(ages)/n,
                 age=st.mean(ages) if ages else None,median=st.median(ages) if ages else None,
                 old=100*sum(x>=10 for x in ages)/len(ages) if ages else None,
                 capped=st.mean(min(x,50) for x in ages) if ages else None,
                 cross=100*taxa['cross']/m if m else None,within=100*taxa['within']/m if m else None,
                 outside=100*(m-taxa['same'])/m if m else None)
        data.append(p)
    assert len(links)==len({(e['citing'],e['cited']) for e in links})==101070
    dump('specialty_papers',data)
    dump('specialty_edges',links)
    print('articles / selected / links / matched / dated / classified',len(data),sum(p['selected'] for p in data),len(links),sum(e['matched'] for e in links),sum(p['dated'] for p in data),sum(p['classified'] for p in data))
if __name__=='__main__':build()
