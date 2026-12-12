"""Cross-check inverse search with exhaustive forward enumeration on small inputs."""
from itertools import permutations
import random,collections
from probe import save
from layout_model import key
from solve import solve

def run():
    rng=random.Random(241)
    results=collections.Counter()
    for i in range(240):
        n=rng.randrange(2,8)
        sizes=[rng.choice([1,2,4,4,4,6,8,12,16,24]) for _ in range(n)]
        names=['chunks','nblits','lime','z','abc','bubuv','d'][:n]
        slots=sorted(rng.sample(range(36),n))
        def offsets(src):
            out={}
            end=0
            for j in sorted(range(n),key=lambda j:key(names[j],sizes[j],slots[src.index(j)])):
                out[j]=end
                end+=sizes[j]
            return out
        obs=offsets(rng.sample(range(n),n))
        if i%2:
            a,b=rng.sample(range(n),2)
            obs[a],obs[b]=obs[b],obs[a]
        if i%3==0:
            del obs[rng.randrange(n)]
        def valid(src):
            order=offsets(src)
            return all(order[k]==v for k,v in obs.items())
        feasible=any(valid(p) for p in permutations(range(n)))
        items=[dict(name=names[j],size=sizes[j],**({'offset':obs[j]} if j in obs else {})) for j in range(n)]
        result=solve(items,slots=slots)
        results[result['status']]+=1
        assert feasible==(result['status']=='fixed_names'),(i,result)
        if feasible:
            assert valid([names.index(name) for name in result['source']])
    print(results)
    save('inverse_tests.json',dict(seed=241,tests=240,outcomes=results))
if __name__=='__main__':
    run()

