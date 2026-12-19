import sys,json,collections
sys.path.insert(0,'tools')
import pe,symbols
img=pe.load()
catalog=collections.defaultdict(list)
for n,r in symbols.load().items(): catalog[int(r['va'],16)].append(n)
sites=collections.defaultdict(list)
for v,k in img.relocs():
    if k==3: sites[img.u32_va(v)].append(v)
for a,b in zip(sys.argv[1::2],sys.argv[2::2]):
    for v in sorted(sites.keys()|catalog.keys()):
        if int(a,16)<=v<int(b,16): print('%06x'%v,','.join(catalog[v]),len(sites[v]),' '.join('%x'%u for u in sites[v][:4]))
