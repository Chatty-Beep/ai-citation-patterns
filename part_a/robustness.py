"""Exploratory checks, chosen after seeing the main result."""
import pandas as pd, numpy as np, glob, gzip, json
rng=np.random.default_rng(7)
L0=pd.read_csv("part_a/lists.csv.gz").merge(pd.read_csv("part_a/meta.csv.gz"),on='corpus_id'); L0=L0[L0.year.between(1500,2025)]
q=pd.read_parquet("part_a/raw/optin_queries_anonymized.parquet").drop_duplicates('thread_id').set_index('thread_id')['query']
dated=set(q[q.str.contains(r'\b(?:19|20)\d\d\b|recent|latest|newest|state[- ]of[- ]the[- ]art|last \w+ years|past \w+ years',case=False,regex=True,na=False)].index)
def spread(f):
    f=f.dropna().to_numpy()
    return np.nan if len(f)<5 else 100*(1-np.unique(rng.choice(f,5,replace=False),return_counts=True)[1].max()/5)
def tab(L,ref=lambda k:2025):
    o={}
    for k in('pf','sqa','human'):
        d=L[L.kind==k]; g=d.assign(age=ref(k)-d.year).groupby('list'); t=g.agg(n=('age','size'),age=('age','mean')); t['spread']=g.field.apply(spread)
        t['field']=g.field.agg(lambda x:x.mode().iloc[0] if x.notna().any() else None); o[k]=t[(t.n>=5)&t.field.notna()]
    return o
def gap(a,h,m):
    a=a.dropna(subset=[m]);h=h.dropna(subset=[m]); ok=[f for f in a.field.unique() if (a.field==f).sum()>=20 and (h.field==f).sum()>=20]; N=a.field.isin(ok).sum();e=0;b=np.zeros(1000)
    for f in ok:
        x,y=a[a.field==f][m].to_numpy(),h[h.field==f][m].to_numpy(); w=len(x)/N; e+=w*(x.mean()-y.mean()); b+=w*(rng.choice(x,(1000,len(x))).mean(1)-rng.choice(y,(1000,len(y))).mean(1))
    return f"{e:+.2f} [{np.percentile(b,2.5):+.2f}, {np.percentile(b,97.5):+.2f}]"
def show(n,T): print(f"{n:42s}",*[f"{k} {m}: {gap(T[k],T['human'],m)}" for k in('sqa','pf') for m in('age','spread')],sep=' | ')
show("main",tab(L0))
show("human lists dated one year earlier",tab(L0,lambda k:2024 if k=='human' else 2025))
show("only papers from 2022 or before",tab(L0[L0.year<=2022]))
show("only papers 2023 or before, both sides",tab(L0[L0.year<=2023]))
show("drop queries asking for dates/recent work",tab(L0[~L0.list.isin(dated)]))
print("dated queries share",{k:round(L0[L0.kind==k].drop_duplicates('list').list.isin(dated).mean(),3) for k in('pf','sqa')})
# are the human papers with S2 reference lists typical?  use OpenAlex values for all of them
m={}
for f in glob.glob("field_study/cache/p2025_*.json.gz"):
    d=json.loads(gzip.open(f).read()); d=d.get('results',d) if isinstance(d,dict) else d
    for x in d:
        if x.get('doi'): m[x['id'].rsplit('/',1)[-1]]=x['doi'].split('doi.org/')[1]
p=pd.read_csv("field_study/papers.csv"); p=p[p.year==2025].assign(doi=lambda d:d.id.map(m)).dropna(subset=['doi']); p['has']=p.doi.isin(set(tab(L0)['human'].index))
print(p.groupby('has')[['age','old','cross']].mean().round(2),p.has.sum()); d=p.assign(a=p.age-p.groupby('field').age.transform('mean')); g=d.groupby('has').a.agg(['mean','sem']); print("within field\n",g.round(2))
C=L0[L0.kind.isin(['pf','sqa','human'])]; print(C.groupby('kind').cites.describe(percentiles=[.1,.5,.9]).round(0)); print("uncited share",C.assign(z=C.cites==0).groupby('kind').z.mean().round(3).to_dict())
