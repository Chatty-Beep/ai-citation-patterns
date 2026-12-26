"""UNPLANNED check, added after the 2021 placebo failed for reference age.
Allows adopters their own straight-line trend (fitted on untreated papers only), and shows the adopter gap year by year."""
import numpy as np,pandas as pd
d0,_=pd.read_pickle('part_b/prepared.pkl'); d0['ad']=(d0.g<9999).astype(float)
def prep(d,m):
    d=d.dropna(subset=[m]).copy()
    for _ in range(3):
        d=d[d.author.isin(d[d.treat==0].author)]; c=d.dom.astype(str)+'_'+d.year.astype(str); d=d[c.isin(c[d.treat==0])]
    return d
def solve(X,y,a,n,w,rows):
    cnt=np.bincount(a[rows],minlength=n); mean=lambda v:np.bincount(a[rows],v[rows],n)/np.maximum(cnt,1)
    Xb=np.column_stack([mean(X[:,j]) for j in range(X.shape[1])]); yb=mean(y); Z=(X-Xb[a])[rows]; r=(y-yb[a])[rows]
    def f(w): W=w[a[rows]]; return np.linalg.lstsq(Z.T@(Z*W[:,None]),Z.T@(r*W),rcond=1e-10)[0]
    return f,Xb,yb
def run(m,trend,draws=1000):
    d=prep(d0,m); a,_=pd.factorize(d.author); n=a.max()+1; y=d[m].to_numpy(float)
    X=pd.get_dummies(d.dom.astype(str)+'_'+d.year.astype(str)).to_numpy(float)
    if trend: X=np.c_[X,d.ad*(d.year-2020)]
    u=(d.treat==0).to_numpy(); f,Xb,yb=solve(X,y,a,n,None,u); t=~u; nt=np.bincount(a[t],minlength=n)
    def est(w):
        b=f(w); gap=(y-yb[a])-((X-Xb[a])@b); g=np.bincount(a[t],gap[t],n); q=(nt>0)&(w>0); return np.average(g[q]/nt[q],weights=w[q]),b[-1]
    e=est(np.ones(n)); rng=np.random.default_rng(1); B=np.array([est(rng.multinomial(n,np.ones(n)/n).astype(float)) for _ in range(draws)])
    lo,hi=np.percentile(B,[2.5,97.5],axis=0); s=f'{m:5s} trend={trend} effect {e[0]:+.2f} [{lo[0]:+.2f},{hi[0]:+.2f}]'
    print(s+(f'  adopters\' own drift per year {e[1]:+.3f} [{lo[1]:+.3f},{hi[1]:+.3f}]' if trend else ''),flush=True)
def event(m,draws=500):
    d=d0.dropna(subset=[m]); a,_=pd.factorize(d.author); n=a.max()+1; y=d[m].to_numpy(float); Y=[z for z in range(2018,2027) if z!=2020]
    X=np.c_[pd.get_dummies(d.dom.astype(str)+'_'+d.year.astype(str)).to_numpy(float),np.column_stack([d.ad*(d.year==z) for z in Y])]
    f,_,_=solve(X,y,a,n,None,np.ones(len(y),bool)); e=f(np.ones(n))[-8:]; rng=np.random.default_rng(1)
    s=np.array([f(rng.multinomial(n,np.ones(n)/n).astype(float))[-8:] for _ in range(draws)]).std(0)
    print(m,'adopter gap vs 2020:',{z:f'{v:+.2f}±{1.96*q:.2f}' for z,v,q in zip(Y,e,s)},flush=True)
import sys
m=sys.argv[1]; run(m,False,200); run(m,True); event(m)
