"""Specialty panels and stratified inference. All rates in percentage points."""
import numpy as np, csv,itertools
from collections import defaultdict
from graph import dump
from expand import parents
def readcsv(n):
    with open(n+'.csv',encoding='utf8') as f:return list(csv.DictReader(f))
data=readcsv('specialty_papers')
ex={int(r['id'].split('/')[-1]):r for r in readcsv('specialty_exposure')}
ids=sorted({int(p['specialty']) for p in data if p['selected']=='1'},key=lambda s:(parents.index(s//100),s))
assert len(ids)==15
groups=[np.flatnonzero(np.array(ids)//100==f) for f in parents]
years=list(range(2018,2026))
metrics=['age','cross','outside','within','median','old','capped','degree','coverage','age_coverage']
cells=defaultdict(list)
for p in data:cells[int(p['specialty']),int(p['year'])].append(p)
def attr(k):return np.array([float(ex[s]['style8_'+k]) for s in ids])
x=attr('excess_pp')
def weights(z):
    a=np.zeros(len(z))
    for g in groups:
        o=g[np.argsort(z[g])]
        k=len(g)//2
        a[o[:k]]=-.25/k
        a[o[-k:]]=.25/k
    return a
w=weights(x)
def centered(z):
    a=z.copy()
    for g in groups:a[g]-=a[g].mean()
    return a
xc=centered(x)
def permute(z):
    return np.array([sum(t,()) for t in itertools.product(*[sorted(set(itertools.permutations(z[g]))) for g in groups])])
def arrays(k,keep):
    return [[np.array([float(p[k]) for p in cells[s,y] if p[k] and keep(p)]) for y in years] for s in ids]
def all_rows(p):return True
def panel(k,keep=all_rows):
    return np.array([[a.mean() if len(a) else np.nan for a in line] for line in arrays(k,keep)])
def change(m,pre=(0,1,2,3,4),post=(6,7)):return m[:,post].mean(1)-m[:,pre].mean(1)
def bootstrap(k):
    rng=np.random.default_rng(314159)
    b=np.zeros((5000,len(ids)))
    for i,line in enumerate(arrays(k,all_rows)):
        for a,t in zip(line,[-.2]*5+[0,.5,.5]):
            if t:b[:,i]+=t*rng.choice(a,(len(b),len(a))).mean(1)
    return b
def bounds(v):return np.percentile(v,[2.5,97.5])
def run():
    wp=permute(w)
    xp=permute(xc)
    assert len(wp)==1296 and len(xp)==82944
    results=[]
    changes=[]
    tables={k:panel(k) for k in metrics}
    assert all(np.isfinite(m).all() for m in tables.values())
    assert np.allclose(tables['outside'],tables['cross']+tables['within'])
    for i,s in enumerate(ids):
        for j,y in enumerate(years):
            c=cells[s,y]
            changes.append(dict(specialty=s,name=c[0]['name'],parent=s//100,year=y,articles=len(c),links=sum(int(p['degree']) for p in c),
                                n_age=sum(bool(p['age']) for p in c),n_cross=sum(bool(p['cross']) for p in c),
                                **{k:m[i,j] for k,m in tables.items()}))
    dump('specialty_year',changes)
    detail=[dict(specialty=s,name=cells[s,2018][0]['name'],parent=s//100,n=sum(len(cells[s,y]) for y in years),
                 marker_pp=x[i],group='higher' if w[i]>0 else 'lower' if w[i]<0 else 'middle') for i,s in enumerate(ids)]
    by_parent=[]
    for k,m in tables.items():
        d=change(m)
        b=bootstrap(k)
        for i,r in enumerate(detail):
            r[k+'_pre']=m[i,:5].mean()
            r[k+'_post']=m[i,6:].mean()
            r[k]=d[i]
            r[k+'_lo'],r[k+'_hi']=bounds(b[:,i])
        for f,g in zip(parents,groups):
            by_parent.append(dict(parent=f,outcome=k,mean=d[g].mean(),higher=4*w[g].clip(min=0)@d[g],lower=-4*w[g].clip(max=0)@d[g],gap=4*w[g]@d[g]))
        def add(test,z,weight=w,draws=None,perms=None):
            value=weight@z
            lo,up=bounds(draws@weight) if draws is not None else ('','')
            results.append(dict(outcome=k,test=test,estimate=value,low=lo,high=up,
                permutation_p=np.mean(abs(perms@z)>=abs(value)-1e-10) if perms is not None else ''))
        pooled=np.concatenate([np.full(len(g),.25/len(g)) for g in groups])
        add('overall',d,pooled,b)
        add('higher',d,w.clip(min=0),b)
        add('lower',d,-w.clip(max=0),b)
        add('gap',d,w,b,wp)
        add('slope',d,xc/(xc@xc),b,xp/(xc@xc))
        z=centered(attr('pretrend_pp'))
        adjusted=xc-z*(z@xc)/(z@z)
        add('slope_adjusted',d,adjusted/(adjusted@adjusted),b)
        add('ratio',d,weights(attr('ratio')))
        add('placebo',change(m,(0,1),(3,4)))
        add('no_pandemic_baseline',change(m,(0,1)))
        add('early',change(m,post=(5,6,7)))
        add('late',change(m,post=(7,)))
        add('trend',d-4.5*m[:,:5]@np.arange(-2,3)/10)
        for label,keep in [('journal',lambda p:p['journal']=='1'),('noncovid',lambda p:p['covid']=='0'),('coverage90',lambda p:min(float(p['age_coverage']),float(p['coverage']))>=90)]:
            add(label,change(panel(k,keep)))
        for f,g in zip(parents,groups):
            wg=w.copy()
            wg[g]=0
            add('without_'+str(f),d,wg*4/3)
        for j,y in enumerate(years):add(str(y),m[:,j]-m[:,:5].mean(1))
    dump('specialty_results',results)
    dump('specialties',detail)
    dump('by_discipline',by_parent)
    for r in results:
        if r['test'] in ('overall','gap','placebo','slope') and r['outcome'] in metrics[:3]:print(r['outcome'],r['test'],*[round(v,3) for v in list(r.values())[2:] if v!=''])
if __name__=='__main__':run()
