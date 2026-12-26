import pandas as pd, numpy as np
rng=np.random.default_rng(20261225)
L=pd.read_csv("part_a/lists.csv.gz").merge(pd.read_csv("part_a/meta.csv.gz"),on='corpus_id',how='left')
print("metadata coverage\n",L.groupby('kind').year.apply(lambda x:x.notna().mean()).round(3).to_string())
L=L[L.year.between(1500,2025)].copy(); L['age']=2025-L.year; L['old']=100*(L.age>=10); L['lc']=np.log1p(L.cites)
def spread(f):
    f=f.dropna().to_numpy()
    if len(f)<5: return np.nan
    _,n=np.unique(rng.choice(f,5,replace=False),return_counts=True); return 100*(1-n.max()/5)
def lists(d):
    g=d.groupby('list'); o=g.agg(n=('age','size'),age=('age','mean'),old=('old','mean'))
    o['spread']=g.field.apply(spread); o['field']=g.field.agg(lambda x:x.mode().iloc[0] if x.notna().any() else None); return o[o.n>=5]
T={k:lists(d) for k,d in L[L.kind.isin(['pf','sqa','human'])].groupby('kind')}
for k,t in T.items(): print(k,len(t),t[['n','age','old','spread']].mean().round(2).to_dict())
def boot(a,h,m,adj):
    a=a.dropna(subset=[m,'field']);h=h.dropna(subset=[m,'field'])
    if adj:
        ok=[f for f in a.field.unique() if (a.field==f).sum()>=20 and (h.field==f).sum()>=20]; cov=a.field.isin(ok).mean(); a=a[a.field.isin(ok)]
        A=[a[a.field==f][m].to_numpy() for f in ok];H=[h[h.field==f][m].to_numpy() for f in ok]; w=np.array([len(x) for x in A])/len(a)
    else: cov=1;A=[a[m].to_numpy()];H=[h[m].to_numpy()];w=np.ones(1)
    e=sum(q*(x.mean()-y.mean()) for q,x,y in zip(w,A,H)); b=np.zeros(2000)
    for q,x,y in zip(w,A,H): b+=q*(rng.choice(x,(2000,len(x))).mean(1)-rng.choice(y,(2000,len(y))).mean(1))
    return dict(est=e,lo=np.percentile(b,2.5),hi=np.percentile(b,97.5),z=e/b.std(),field_cover=cov)
from math import erfc,sqrt
R=[]
for k in('sqa','pf'):
    for m in('age','spread','old'):
        for adj in(True,False): R.append(dict(comp=k+' - human',outcome=m,adjusted=adj,**boot(T[k],T['human'],m,adj)))
R=pd.DataFrame(R); R['p']=[erfc(abs(z)/sqrt(2)) for z in R.z]
i=R[R.adjusted&R.outcome.isin(['age','spread'])].sort_values('p').index; R.loc[i,'p_holm']=np.minimum(1,np.maximum.accumulate(R.p[i].to_numpy()*np.arange(len(i),0,-1)))
# popularity: residual from field x year cell means of the human references
H=L[L.kind=='human']; cell=H.groupby(['field','year']).lc.agg(['mean','size']).query('size>=10')['mean'].rename('cell')
D=L.join(cell,on=['field','year']).dropna(subset=['cell']); D['pop']=D.lc-D.cell
P=D.groupby(['kind','list'])['pop'].mean()
for k in('sqa','pf'):
    x,y=P[k].to_numpy(),P['human'].to_numpy(); b=rng.choice(x,(2000,len(x))).mean(1)-rng.choice(y,(2000,len(y))).mean(1)
    R.loc[len(R)]=dict(comp=k+' - human',outcome='log citations | field,year',adjusted=True,est=x.mean()-y.mean(),lo=np.percentile(b,2.5),hi=np.percentile(b,97.5),z=(x.mean()-y.mean())/b.std())
# clicked minus shown, within query
S=L[L.kind=='ck_shown'].groupby('list');K=L[L.kind=='ck_clicked'].groupby('list')
for m in('age','old'):
    d=(K[m].mean()-S[m].mean()).dropna().to_numpy(); b=rng.choice(d,(2000,len(d))).mean(1)
    R.loc[len(R)]=dict(comp=f'clicked - shown (n={len(d)})',outcome=m,adjusted=False,est=d.mean(),lo=np.percentile(b,2.5),hi=np.percentile(b,97.5),z=d.mean()/b.std())
d=(P['ck_clicked']-P['ck_shown']).dropna().to_numpy(); b=rng.choice(d,(2000,len(d))).mean(1)
R.loc[len(R)]=dict(comp=f'clicked - shown (n={len(d)})',outcome='log citations | field,year',adjusted=False,est=d.mean(),lo=np.percentile(b,2.5),hi=np.percentile(b,97.5),z=d.mean()/b.std())
R.to_csv("part_a/results.csv",index=False); print(R.round(3).to_string())
for k,t in T.items(): print(k,t.field.value_counts(normalize=True).head(6).round(2).to_dict(), 'median age of papers',L[L.kind==k].age.median())
