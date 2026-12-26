"""Compare AI-writing detectors on held-out pilot authors. Uses abstracts only, no citation outcomes."""
import gzip,json,re,glob,csv,numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import CountVectorizer
W={r['word'] for r in csv.DictReader(open('part_b/excess_words.csv',encoding='utf-8')) if r['type']=='style'}
D={}
for f in glob.glob('part_b/cache/*.gz'):
    for w in json.loads(gzip.decompress(open(f,'rb').read()))['results']:
        if w.get('abstract_inverted_index') and 'publication_date' in w:
            n=sum(map(len,w['abstract_inverted_index'].values()))
            if 60<=n<=500: D[w['id']]=(w['publication_year'],' '.join(w['abstract_inverted_index']).lower(),n,w['authorships'][0]['author'].get('id') or '')
V=list(D.values()); y=np.array([v[0] for v in V]); ln=np.log([v[2] for v in V])
half=np.array([int(re.sub(r'\D','',v[3]) or 0)%2 for v in V])
X=CountVectorizer(vocabulary=sorted(W),binary=True,token_pattern=r"[a-z]+").transform([v[1] for v in V]).astype(float)
print(len(V),'abstracts',len(W),'style words',{int(k):int((y==k).sum()) for k in np.unique(y)})
words=np.array(sorted(W)); res=[]
for tr in(0,1):
    a=(half==tr)&((y<=2021)|(y>=2024)); m=LogisticRegression(C=.05,max_iter=500,class_weight='balanced').fit(X[a],(y[a]>=2024))
    s=m.decision_function(X); L=np.c_[np.ones(len(ln)),ln]; pre=(half==tr)&(y<=2021); s=s-L@np.linalg.lstsq(L[pre],s[pre],rcond=None)[0]
    te=half!=tr; res.append((s,te))
    if tr==0: print('top',words[np.argsort(-m.coef_[0])[:25]])
s=np.where(half==1,res[0][0],res[1][0])   # every abstract scored by the model that did not see its first author
for q in(95,98,99):
    c=np.percentile(s[y<=2021],q); print(f'cut at {100-q}% false positives:',{int(k):round(100*(s[y==k]>c).mean(),1) for k in range(2018,2027)})
