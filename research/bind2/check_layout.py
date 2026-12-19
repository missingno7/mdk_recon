from pools import dest,probe
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
with ThreadPoolExecutor(5) as pool:
    variants=Counter((sz,tuple(layout)) for sz,layout in pool.map(probe,[dest/'gamevars.c']*40))
    print('gamevars research model, 40 fresh compiles, BSS size, alignment code and PUBDEFs',variants)
    assert len(variants)==1
