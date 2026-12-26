"""Outlet composition and discipline-level search sensitivity."""
from specialty import *
def common(s,k):
    venues=defaultdict(lambda:[[],[]])
    for y in years:
        if y==2023:continue
        for p in cells[s,y]:
            if p['source'] and p[k]:venues[p['source']][int(y>=2024)].append(float(p[k]))
    pairs=[v for v in venues.values() if all(v)]
    diff=[np.mean(b)-np.mean(a) for a,b in pairs]
    wt=[len(a)*len(b)/(len(a)+len(b)) for a,b in pairs]
    return (len(pairs),sum(len(a)+len(b) for a,b in pairs),np.average(diff,weights=wt) if pairs else np.nan)
def run():
    survey={int(r['field_id']):float(r['search_pct']) for r in readcsv('exposure/nature')}
    rates=np.array([survey[f] for f in parents])
    h=rates>np.median(rates)
    out=[]
    rows=[]
    for k in metrics[:6]:
        info=[common(s,k) for s in ids]
        d=np.array([t[2] for t in info])
        for s,(n,count,est) in zip(ids,info):
            rows.append(dict(specialty=s,outcome=k,common_sources=n,papers=count,change=est))
        m=change(panel(k))
        overall=np.array([m[g].mean() for g in groups])
        z=overall[h].mean()-overall[~h].mean()
        perms=[p@overall for p in set(itertools.permutations(h.astype(float)-.5))]
        out.append(dict(outcome=k,matched_gap=w[w!=0]@d[w!=0],matched_n=sum(a[1] for a in info),econ_matched=d[ids.index(2003)]-d[ids.index(2002)],
                        econ_original=m[ids.index(2003)]-m[ids.index(2002)],survey_difference=z,
                        survey_p=np.mean(np.abs(perms)>=abs(z)-1e-9)))
    dump('outlet_checks',rows)
    dump('sensitivity',out)
    print(out[:2])
if __name__=='__main__':run()

