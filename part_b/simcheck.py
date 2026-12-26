import sys,numpy as np,pandas as pd; sys.argv=['x','none']
src=open('part_b/analyse.py',encoding='utf-8').read().split("if sys.argv[1:]")[0]; exec(src)
for eff in(0,-.5):
    E=[];hit=[]
    for sd in range(25):
        r=np.random.default_rng(sd+100); n=2500; ad=r.random(n)<.4; g=np.where(ad,r.integers(2023,2026,n),9999); mu=r.normal(12-1.5*ad,3); dom=r.integers(0,4,n)
        i=np.repeat(np.arange(n),9); y=np.tile(np.arange(2018,2027),n); k=r.random(len(i))<.6; i,y=i[k],y[k]; t=(y>=g[i]).astype(int)
        d=pd.DataFrame(dict(author=i,year=y,dom=dom[i],treat=t,y=mu[i]-.12*(y-2018)*(1+dom[i]/4)+eff*t+r.normal(0,4,len(i)))); o=impute(d,'y',draws=60,seed=sd); E.append(o['est']);hit.append(abs(o['est']-eff)<1.96*o['se'])
    print('true',eff,'mean estimate',round(np.mean(E),3),'+/-',round(np.std(E)/5,3),'spread',round(np.std(E),3),'95% interval covers',np.mean(hit))
