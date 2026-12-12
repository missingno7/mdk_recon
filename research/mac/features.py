"""Static cross-ISA features from named PPC bodies and canonical PC functions."""
import bisect
from collections import Counter, defaultdict
import csv
import json
import math
from pathlib import Path
import re
import struct
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pef import UPDATE, read_pef, trace, unpack, sha, table, OUT


def readcsv(path):
    with open(path,encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def literal(data,off):
    m = re.compile(rb'[\x20-\x7e]{4,200}\0').match(data,off)
    if m:
        return m[0][:-1].decode('ascii')


def constant(x):
    if 0.00001 < abs(x) < 1e8 and math.isfinite(x) and abs(x) not in (0.5,1,2,4,10,100):
        return f'{x:.6g}'


class Graph:
    def __init__(self):
        self.calls = defaultdict(list)
        self.parents = defaultdict(set)
        self.strings = defaultdict(set)
        self.floats = defaultdict(set)
        self.size = {}
        self.addr = {}
        self.evidence = []

    def add(self,i,site,op,value):
        if value is None:
            return
        if op=='call':
            self.calls[i].append(value)
            self.parents[value].add(i)
            value = self.addr[value]
        elif op=='string':
            self.strings[i].add(value)
        else:
            self.floats[i].add(value)
        self.evidence.append((self.addr[i],f'{site:08x}',op,value))


def ppc():
    meta,_,_,code,data = read_pef(UPDATE)
    rows,_,_ = trace(code)
    g = Graph()
    by_addr = {}
    for i,(p,n,*_) in enumerate(rows):
        by_addr[p] = i
        g.addr[i] = f'{p:08x}'
        g.size[i] = n
    for i,(p,n,*_) in enumerate(rows):
        for j in range(p,p+n,4):
            w, = unpack('I',code,j)
            op = w>>26
            if op==18 and w&3==1:
                disp = ((w&0x3fffffc)^0x2000000)-0x2000000
                g.add(i,j,'call',by_addr.get(j+disp))
            if (w>>16)&31==2:
                off = meta['toc'] + ((w&65535)^32768)-32768
                if op==14 and 0<=off<len(data):
                    g.add(i,j,'string',literal(data,off))
                if op in (48,50) and 0<=off<=len(data)-8:
                    g.add(i,j,'fp',constant(unpack('f' if op==48 else 'd',data,off)[0]))
    return rows,g


def x86():
    inv = json.loads(Path('config/functions.json').read_bytes())
    pc = Path('assets/gog/MDKD3D.EXE').read_bytes()
    assert sha(pc)==inv['sha256']
    pe, = struct.unpack_from('<I',pc,60)
    assert pc[pe:pe+4]==b'PE\0\0'
    base, = struct.unpack_from('<I',pc,pe+52)
    header = pe+24+struct.unpack_from('<H',pc,pe+20)[0]
    sections = {}
    for k in range(struct.unpack_from('<H',pc,pe+6)[0]):
        name,vs,rva,n,pos = struct.unpack_from('<8s4I',pc,header+40*k)
        if pos:
            sections[name.rstrip(b'\0')] = (base+rva,pc[pos:pos+n])
    text,code = sections[b'AUTO']
    dg,data = sections[b'DGROUP']
    tus = {f['va']:f['tu_name'] for f in readcsv('research/tumap/functions.csv')}
    funcs = [f for f in inv['functions'] if f['kind'] in ('function','asm-candidate')]
    assert set(tus)=={f['va'] for f in funcs}
    g = Graph()
    starts = [int(f['va'],16) for f in funcs]
    ends = [int(f['code_end'],16) for f in funcs]
    assert starts==sorted(starts)
    calls = defaultdict(list)
    for i,f in enumerate(funcs):
        g.addr[i] = f['va']
        g.size[i] = f['size']
        for site in f['callers']:
            x = int(site,16)
            j = bisect.bisect_right(starts,x)-1
            if j<0 or x+5>ends[j]:
                continue
            assert code[x-text]==232 and x+5+struct.unpack_from('<i',code,x-text+1)[0]==starts[i]
            calls[j].append((x,i))
    # Only use PC absolute operands backed by PE HIGHLOW relocation sites.
    _,rel = sections[b'.reloc']
    k = 0
    while k+8<=len(rel):
        page,length = struct.unpack_from('<II',rel,k)
        if not length:
            break
        assert 8<=length<=len(rel)-k and length%2==0
        for word, in struct.iter_unpack('<H',rel[k+8:k+length]):
            if word>>12!=3:
                continue
            x = base+page+(word&4095)
            i = bisect.bisect_right(starts,x)-1
            if i<0 or x+4>ends[i]:
                continue
            v, = struct.unpack_from('<I',code,x-text)
            off = v-dg
            if not 0<=off<len(data):
                continue
            op,mod = code[x-text-2:x-text]
            if op in (0xd8,0xd9,0xdc,0xdd) and mod&0xc7==5:
                if off<=len(data)-8:
                    g.add(i,x,'fp',constant(struct.unpack_from('<f' if op<0xdc else '<d',data,off)[0]))
            else:
                g.add(i,x,'string',literal(data,off))
        k += length
    for i,edges in calls.items():
        for site,target in sorted(edges):
            g.add(i,site,'call',target)
    return [tus[f['va']] for f in funcs],g


SYMBOLS = Path('config/symbols.json').read_bytes()


def inputs():
    rows,mac = ppc()
    tus,pc = x86()
    index = {v:k for k,v in pc.addr.items()}
    ps = {index[r['pc_va']]:r for r in readcsv('research/crosswalk/names.csv')}
    psy = json.loads(Path('research/ps1/functions.json').read_bytes())
    sym = defaultdict(set)
    for r in psy:
        sym[r['name']].add(r['source_file'].split('\\')[-1])
    for r in ps.values():
        assert r['ps1_file'].split('\\')[-1] in sym[r['ps1_name_mangled']]
    db = defaultdict(list)
    for name,r in json.loads(SYMBOLS)['symbols'].items():
        if r['kind']=='func' and r['va'] in index:
            db[index[r['va']]].append((name,r['status']))
    return rows,mac,tus,pc,ps,sym,db


if __name__=='__main__':
    rows,mac,tus,pc,ps,sym,db = inputs()
    for g in [mac,pc]:
        print(len(g.addr),Counter(x[2] for x in g.evidence))
