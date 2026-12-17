"""stable.py: does a source file compile to the same object every time?

  python -B tools/stable.py TU [FILE.c] [--runs 120] [--jobs 8]

WCC386 11.0 reads stale heap memory in a few places (D42), so the code of a function can depend on the addresses of the heap and change
from run to run, also in a function that nobody edited. Run this on every changed file before publication. Prints one line per variant of
the object and the functions that differ. Exit 1 when the file is not stable. A stable file is no proof of a match, that is the gate's work."""
import argparse,collections,hashlib,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import gate
from common import load_json

def functions(m):
    text={i:bytes(s.data) for i,s in enumerate(m.segments) if s and s.name=='_TEXT'}
    for i,data in text.items():
        ps=sorted((x[2],x[0]) for x in m.publics if x[1]==i)
        for (o,n),e in zip(ps,[o for o,_ in ps[1:]]+[len(data)]):
            yield n,(hashlib.sha256(data[o:e]).hexdigest()[:8],e-o)

def whole(m):
    return hashlib.sha256(b''.join(bytes(s.data) for s in m.segments if s and getattr(s,'data',None))).hexdigest()[:12]

def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('tu'); p.add_argument('file',nargs='?'); p.add_argument('--runs',type=int,default=120); p.add_argument('--jobs',type=int,default=8); a=p.parse_args()
    profile=load_json('recovery.json')['tus'][a.tu].get('profile'); src=Path(a.file or a.tu)
    with ThreadPoolExecutor(a.jobs) as ex: ms=list(ex.map(lambda _:gate.compile_checked(src,a.tu,profile)[0],range(a.runs)))
    all_=collections.Counter(map(whole,ms)); seen=collections.defaultdict(collections.Counter)
    for m in ms:
        for n,v in functions(m): seen[n][v]+=1
    print(f'{src}: {a.runs} runs, {len(all_)} variant(s)',dict(all_))
    for n,c in seen.items():
        if len(c)>1: print('  ',n,', '.join(f'{k} x {h} ({s} bytes)' for (h,s),k in c.most_common()))
    return len(all_)>1
if __name__=='__main__': sys.exit(main())
