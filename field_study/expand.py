"""Expand just the four selected disciplines to all linked references."""
from singles import one
from graph import read,short,topic
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,gzip,time,random
parents=[20,26,17,31]
def sources():
    return [a for f in parents for y in range(2018,2026) for a in read(f'p{y}_{f}')]
def base():
    return {short(b['id']):b for n,_ in json.load(open('batches.json')) for b in read(n)}
def main():
    missing=sorted({short(r) for a in sources() for r in a['referenced_works']}-base().keys())
    random.Random(7449).shuffle(missing)
    Path('extra').mkdir(exist_ok=True)
    Path('extra/ids.json').write_text(json.dumps(missing))
    print(len(missing),flush=True)
    with ThreadPoolExecutor(6) as pool:
        for i in range(0,len(missing),200):
            path=Path(f'extra/{i}.json.gz')
            if path.exists():continue
            tasks=[]
            for w in missing[i:i+200]:
                tasks.append(pool.submit(one,w))
                time.sleep(.118)
            batch=[t.result() for t in tasks if t.result()]
            with gzip.open(path.with_suffix('.part'),'wt') as fp:json.dump(batch,fp)
            path.with_suffix('.part').replace(path)
            print(i,len(batch),flush=True)
if __name__=='__main__':main()
