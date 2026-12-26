from analyse import *
def joint():
    rng=np.random.default_rng(541)
    draws=np.array([[float(r[str(f)]) for f in ids] for r in rows('exposure/bootstrap')])
    n=len(draws)
    h=np.argsort(-draws,axis=1,kind='stable').argsort(axis=1)<7
    w=(2*h-1)/7
    stats=[]
    for k in ['age','cross','old','domain']:
        diff=delta(panel(k))
        resampled=np.zeros((n,len(ids)))
        for i,f in enumerate(ids):
            for y,t in zip(years,[-.2]*5+[0,.5,.5]):
                if t:
                    a=np.array([float(p[k]) if p[k] else np.nan for p in cells[f,y]])
                    resampled[:,i]+=t*np.nanmean(rng.choice(a,(n,len(a))),axis=1)
        x=search-search.mean()
        for label,value,center in [
            ('survey',w@diff,contrast(diff,hi)),
            ('survey_and_articles',(w*resampled).sum(1),contrast(diff,hi)),
            ('continuous_per_5pp',5*resampled@x/(x@x),5*diff@x/(x@x))]:
            stats.append(dict(outcome=k,method=label,estimate=center,**dict(zip(['low','median','high'],np.percentile(value,[2.5,50,97.5])))))
    dump('uncertainty',stats)
if __name__=='__main__':joint()
