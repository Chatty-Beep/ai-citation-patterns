"""Part B analysis, following PLAN.md. `python analyse.py test` checks the estimator on simulated data."""
import gzip,json,glob,re,csv,sys,numpy as np,pandas as pd
from math import erfc,sqrt
def impute(d,m,g='dom',extra=None,draws=1000,seed=1,by=None):
    """d: author, year, treat (0/1), outcome m. Effects fitted on untreated rows; returns mean author-level gap."""
    d=d.dropna(subset=[m]).copy()
    for _ in range(3):
        d=d[d.author.isin(d[d.treat==0].author)]; cell=d[g].astype(str)+'_'+d.year.astype(str)
        d=d[cell.isin(cell[d.treat==0])]
    a,_=pd.factorize(d.author); c,_=pd.factorize(d[g].astype(str)+'_'+d.year.astype(str)); y=d[m].to_numpy(float); u=(d.treat==0).to_numpy()
    e=pd.factorize(d[extra])[0] if extra else np.zeros(len(d),int); na,nc,ne=a.max()+1,c.max()+1,e.max()+1
    sel=~u if by is None else (~u)&by(d).to_numpy(); nt=np.bincount(a[sel],minlength=na)
    def fit(w):
        W=w[a]*u; A=np.zeros(na);G=np.zeros(nc);E=np.zeros(ne); sa=np.bincount(a,W,na);sc=np.bincount(c,W,nc);se=np.bincount(e,W,ne)
        dv=lambda x,z:np.divide(x,z,out=np.zeros_like(x),where=z>0)
        for k in range(200):
            G0=G; A=dv(np.bincount(a,W*(y-G[c]-E[e]),na),sa); G=dv(np.bincount(c,W*(y-A[a]-E[e]),nc),sc)
            if extra: E=dv(np.bincount(e,W*(y-A[a]-G[c]),ne),se)
            if np.abs(G-G0).max()<1e-3: break
        r=np.bincount(a[sel],(y-A[a]-G[c]-E[e])[sel],na); q=(nt>0)&(w>0); return np.average(r[q]/nt[q],weights=w[q])
    est=fit(np.ones(na)); rng=np.random.default_rng(seed); b=np.array([fit(rng.multinomial(na,np.ones(na)/na).astype(float)) for _ in range(draws)])
    return dict(est=est,lo=np.percentile(b,2.5),hi=np.percentile(b,97.5),se=b.std(),p=erfc(abs(est/b.std())/sqrt(2)),adopters=int((nt>0).sum()),controls=int(na-(np.bincount(a,~u)>0).sum()))
if sys.argv[1:]==['test']:
    r=np.random.default_rng(0)
    for eff in(0,-.5):
        rows=[]
        for i in range(2500):
            ad=r.random()<.4; g=r.integers(2023,2026) if ad else 9999; mu=r.normal(12-(1.5 if ad else 0),3); dom=r.integers(4)
            for y in range(2018,2027):
                if r.random()<.6: t=int(y>=g); rows.append((i,y,dom,t,mu-.12*(y-2018)*(1+dom/4)+eff*t+r.normal(0,4)))
        print('true effect',eff,{k:round(v,3) for k,v in impute(pd.DataFrame(rows,columns=['author','year','dom','treat','y']),'y',draws=200).items()})
    sys.exit()
# Stages: `prep` builds the data; `run I N` runs every N-th check from I; `merge` combines. Same seeds and draws however it is split.
if sys.argv[1:]==['prep']:
    from sklearn.linear_model import LogisticRegression
    from sklearn.feature_extraction.text import CountVectorizer
    W=sorted({r['word'] for r in csv.DictReader(open('part_b/excess_words.csv',encoding='utf-8')) if r['type']=='style'}); cv=CountVectorizer(vocabulary=W,binary=True,token_pattern='[a-z]+')
    D={}
    for f in glob.glob('part_b/cache/*.gz'):
        for w in json.loads(gzip.decompress(open(f,'rb').read()))['results']:
            if w.get('abstract_inverted_index') and 'publication_date' in w: D[w['id']]=(w['publication_year'],w['abstract_inverted_index'])
    nw=lambda x:sum(map(len,x.values())); D=[v for v in D.values() if 60<=nw(v[1])<=500 and (v[0]<=2021 or v[0]>=2024)]
    clf=LogisticRegression(C=.05,max_iter=500,class_weight='balanced').fit(cv.transform([' '.join(v[1]).lower() for v in D]),[v[0]>=2024 for v in D])
    P=pd.DataFrame(json.load(gzip.open('part_b/panel.json.gz'))); ab=json.load(gzip.open('part_b/abstracts.json.gz')); M=json.load(gzip.open('part_b/refs.json.gz'))
    ids=[k for k,v in ab.items() if 60<=nw(v)<=500]; yr=P.drop_duplicates('work').set_index('work').year; y=yr[ids].to_numpy(); ln=np.log([nw(ab[k]) for k in ids])
    s=clf.decision_function(cv.transform([' '.join(ab[k]).lower() for k in ids])); X=np.c_[np.ones(len(ln)),ln]; s=s-X@np.linalg.lstsq(X[y<=2021],s[y<=2021],rcond=None)[0]; S=pd.Series(s,ids)
    def outcomes(r):
        g=[M[x] for x in r.refs if x in M]; age=[r.year-v[0] for v in g if v[0] and 1500<=v[0]<=r.year]; k=[v[1] for v in g if v[1]]; pc=[v[3] for v in g if v[3] is not None]
        return pd.Series(dict(age=np.mean(age) if len(age)>=4 else np.nan,old=100*np.mean(np.array(age)>=10) if len(age)>=4 else np.nan,cross=100*np.mean([z!=r.field for z in k]) if len(k)>=4 and r.field else np.nan,
          book=100*np.mean([v[2] in('book','book-chapter') for v in g]) if len(g)>=4 else np.nan,pct=100*np.mean(pc) if len(pc)>=4 else np.nan))
    Q=P[P.refs.notna()].copy(); Q[['age','old','cross','book','pct']]=Q.apply(outcomes,axis=1); Q['dom']=Q.domain
    def panel(q):
        cut=np.percentile(s[y<=2021],100-q); fl=P[P.work.map(S)>cut]; bad=set(fl[fl.year<=2022].author); g=fl[(fl.year>=2023)].groupby('author').year.min()
        d=Q[~Q.author.isin(bad)].copy(); d['g']=d.author.map(g).fillna(9999); d['treat']=(d.year>=d.g).astype(int)
        print(f'{q}% cut: flagged by year',{int(k):round(100*(s[y==k]>cut).mean(),1) for k in range(2018,2027)},'authors',d.author.nunique(),'adopters',d[d.g<9999].author.nunique(),'dropped',len(bad),flush=True); return d
    d=panel(1); d2=panel(2); d.drop(columns='refs').to_csv('part_b/papers.csv.gz',index=False)
    print(d.assign(ad=d.g<9999,post=d.year>=2023).groupby(['ad','post'])[['age','cross','old','book','pct']].mean().round(2))
    pd.to_pickle((d,d2),'part_b/prepared.pkl'); sys.exit()
if sys.argv[1]=='run':
    d,d2=pd.read_pickle('part_b/prepared.pkl'); I,N=map(int,sys.argv[2:4]); T=[]
    pl=d[d.year<=2022].assign(treat=lambda z:((z.g<9999)&(z.year>=2021)).astype(int))
    for m in('age','cross','old','book','pct'): T+=[('main',m,d,{}),('placebo 2021',m,pl,{})]
    for m in('age','cross'):
        T+=[('field-year',m,d,dict(g='field',draws=300)),('2% cut',m,d2,dict(draws=300)),('own-field effects',m,d,dict(extra='field',draws=300)),('first/last author',m,d[d.pos!='middle'],dict(draws=300))]
        T+=[(f'effect in {t}',m,d,dict(by=lambda z,t=t:z.year==t,draws=300)) for t in(2023,2024,2025,2026)]
    for j,(n,m,x,k) in enumerate(T):
        if j%N==I: json.dump(dict(j=j,spec=n,outcome=m,**{a:float(b) for a,b in impute(x,m,**k).items()}),open(f'part_b/parts/{j:02d}.json','w')); print(j,n,m,flush=True)
    sys.exit()
R=pd.DataFrame([json.load(open(f)) for f in sorted(glob.glob('part_b/parts/*.json'))]); assert list(R.j)==list(range(26)),'missing checks'
i=R[(R.spec=='main')&R.outcome.isin(['age','cross'])].sort_values('p').index; R.loc[i,'p_holm']=np.minimum(1,np.maximum.accumulate(R.p[i].to_numpy()*[2,1])); R=R.drop(columns='j'); R.to_csv('part_b/results.csv',index=False); print(R.round(3).to_string())
