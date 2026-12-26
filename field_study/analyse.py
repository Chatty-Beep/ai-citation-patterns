import numpy as np, csv,itertools,zipfile,io
from collections import defaultdict
from graph import dump
from pathlib import Path
def rows(path):
    with open(path+'.csv',encoding='utf8') as f:return list(csv.DictReader(f))
ex={int(r['field_id']):r for r in rows('exposure/nature')}
ids=sorted(ex)
years=list(range(2018,2026))
names={}
cells=defaultdict(list)
for p in rows('papers'):
    f=int(p['field_id'])
    names[f]=p['field']
    cells[f,int(p['year'])].append(p)
def avg(v):
    return np.mean([float(a) for a in v if a!=''])
def panel(k,keep=lambda p:True):
    return np.array([[avg(p[k] for p in cells[f,y] if keep(p)) for y in years] for f in ids])
def rate(k):return np.array([float(ex[f][k+'_pct']) for f in ids])
search=rate('search')
def split(x):return np.argsort(np.argsort(x))>=len(x)//2
hi=split(search)
def delta(m,pre=(0,1,2,3,4),post=(6,7)):return m[:,post].mean(1)-m[:,pre].mean(1)
def contrast(d,h):return d[h].mean()-d[~h].mean()
def weights(n,k):
    a=np.zeros((len(list(itertools.combinations(range(n),k))),n))
    for j,c in enumerate(itertools.combinations(range(n),k)):a[j,list(c)]=1
    return a/k-(1-a)/(n-k)
def estimate(d,h):
    n=len(d)
    rng=np.random.default_rng(577)
    b=np.array([rng.choice(d[u],(20000,u.sum())).mean(1) for u in [h,~h]])
    lo,up=np.percentile(b[0]-b[1],[2.5,97.5])
    point=contrast(d,h)
    perm=weights(n,h.sum())@d
    loo=[contrast(np.delete(d,i),np.delete(h,i)) for i in range(n)]
    return dict(higher_change=d[h].mean(),lower_change=d[~h].mean(),difference=point,
                low=lo,high=up,permutation_p=np.mean(abs(perm)>=abs(point)-1e-10),
                omit_min=min(loo),omit_max=max(loo))
def arcila():
    with zipfile.ZipFile('arcila.zip') as z:
        data=list(csv.DictReader(io.StringIO(z.read('07_replication_package/data/processed/panel_monthly_extended_timevarying_2025.csv').decode())))
    return np.array([avg(r['llm_adoption_rate'] for r in data if int(r['field_id'].split('/')[-1])==f and r['year'] in ('2023','2024','2025')) for f in ids])
def run():
    out=[]
    for f in sorted(names):
        for y in years:
            c=cells[f,y]
            out.append(dict(field_id=f,field=names[f],year=y,group=('higher' if hi[ids.index(f)] else 'lower') if f in ids else 'unmapped',
                 **{k:avg(p[k] for p in c) for k in ['age','old','cross','domain','degree','journal']},
                 **{k:sum(int(p[k]) for p in c) for k in ['dated','classified','draws']},
                 n_age=sum(bool(p['age']) for p in c),n_cross=sum(bool(p['cross']) for p in c)))
    dump('field_year',out)
    res=[]
    mention=arcila()
    style={int(r["id"].split("/")[-1]):float(r["style8_excess_pp"]) for r in rows("style_snapshot")}
    style_group=split(np.array([style[f] for f in ids]))
    for k in ('age','cross','old','domain','capped','degree'):
        m=panel(k)
        d=delta(m)
        def add(test,v,h=hi):
            res.append(dict(outcome=k,test=test,**estimate(v,h)))
        add('main',d)
        add('placebo',delta(m,(0,1),(3,4)))
        add('pre_pandemic',delta(m,(0,1)))
        add('include_2023',delta(m,post=(5,6,7)))
        add('2025_only',delta(m,post=(7,)))
        add('journal',delta(panel(k,lambda p:p['journal']=='1')))
        add('no_covid_titles',delta(panel(k,lambda p:p['covid']=='0')))
        add('complete_five',delta(panel(k,lambda p:p['classified']==p['dated']=='5')))
        add('pretrend_adjusted',d-4.5*(m[:,:5]@np.arange(-2,3)/10))
        for metric in ['either','writing','review','nondeveloper_search']:
            add(metric,d,split(rate(metric)))
        add('mentions',d,split(mention))
        add('style8',d,style_group)
        mask=np.array([int(ex[f]['n'])>=100 for f in ids])
        add('large_survey_cells',d[mask],hi[mask])
        for j,y in enumerate(years):
            add(str(y),m[:,j]-m[:,:5].mean(1))
    dump('estimates',res)
    dump('fields',[dict(field_id=f,name=names[f],search=search[i],n=ex[f]['n'],higher=int(hi[i]),mention=mention[i],
        **{k:delta(panel(k))[i] for k in ['age','cross','old','domain']}) for i,f in enumerate(ids)])
    for r in res:
        if r['test']=='main':print(r['outcome'],*[round(x,3) for x in list(r.values())[2:]])
if __name__=='__main__':run()

