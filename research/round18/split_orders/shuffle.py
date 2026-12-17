from banks import *
from solve import *
import random
def mix(c,rng):
    a,e,decl=O.declarations(c)
    rng.shuffle(decl)
    p=c.index('    enum {')
    return c[:a]+c[e:p]+''.join('    '+t+' '+n+';\n' for t,n in decl)+c[p:]
def trials(i,count):
    rng=random.Random(i)
    m,b=local(sideinit(side(mac)),game(seed(pre(body))),i)
    c=prep(deliver(m,b))
    return [(f'{i}-{j}',mix(c,rng)) for j in range(count)]
if __name__=='__main__':
    vs=[]
    for i in [0,1,72,48,8,16,9]:vs+=trials(i,36)
    run(vs,'mix')

