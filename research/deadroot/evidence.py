"""Static decoding only. Run from repository root with -I -B."""
import sys,site,re,hashlib,struct,collections,csv,json
from pathlib import Path
sys.path.extend(['tools','research/demo','research/mac',site.getusersitepackages()])
import images,pef,capstone as cs,psxsym,symbols,pe
out=Path('research/deadroot')
def save(n,d): (out/(n+'.json')).write_text(json.dumps(d,indent=1))
def read(n):return json.loads(Path('research',n+'.json').read_text())
def check(p,h):
    b=Path(p).read_bytes()
    assert hashlib.sha256(b).hexdigest()==h
    return b
def table(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def replay():
    for name in ['ports','scan']:
        path=Path('research/deadtests',name+'.py')
        script=path.read_text().replace('out=Path("research/deadtests")','out=Path("research/deadroot")').replace("out=Path('research/deadtests')","out=Path('research/deadroot')")
        assert script!=path.read_text()
        exec(compile(script,str(path),'exec'),{})
    for p in ['ports.json','scope.json','pc.csv']:
        print('same as prior',p,(out/p).read_bytes()==Path('research/deadtests',p).read_bytes())
def demo():
    meta=read('demo/executables')[images.demo.as_posix()]
    check(images.demo,meta['sha256'])
    lo,code,base,data,fix=images.load(images.demo)
    md=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_32)
    def decode(a,b):
        idx={p:(n,m,v) for p,n,m,v in md.disasm_lite(code[a-lo:b-lo],a)}
        assert sum(t[0] for t in idx.values())==b-a
        return idx
    def listing(idx):return {hex(p):(m+' '+v).strip() for p,(n,m,v) in idx.items()}
    def string(a):
        s=data[a-base:a-base+256].split(b'\0')[0]
        if re.fullmatch(rb'[\r\n\t -~]{2,}',s):return s.decode()
    ins=decode(0x47f6c,0x4df3d)
    def trace(i):
        p=0x48000
        path={}
        while p<0x485f8:
            assert 0x48000<=p and p not in path
            path[p]=ins[p]
            n,m,v=ins[p]
            if m=='cmp':
                assert v.startswith('dword ptr [ebp - 0xb0], ')
                t=int(v.split(', ')[1],0)
                p+=n
            else:
                p=int(v,0) if {'jb':i<t,'je':i==t,'jbe':i<=t,'jmp':True}[m] else p+n
        assert p in ins
        return p,listing(path)
    targets=collections.defaultdict(list)
    for i in range(256):targets[trace(i)[0]].append(i)
    assert {56,186}<=set(targets[0x4ded1])
    print('demo targets',len(targets),'default',len(targets[0x4ded1]), 'nondefault',[(v,hex(a)) for a,v in sorted(targets.items()) if a!=0x4ded1])
    # Reachable blocks ignoring callee internals, stopping at the next fetch or return.
    def reach(p):
        seen=set()
        todo=[p]
        while todo:
            p=todo.pop()
            if p==0x47fea or p in seen:continue
            seen.add(p)
            n,m,v=ins[p]
            if m.startswith('j'):todo.append(int(v,0))
            if m not in ('jmp','ret'):todo.append(p+n)
        return seen
    paths={a:reach(a) for a in targets}
    def who(p):return sorted(i for a in targets if p in paths[a] for i in targets[a])
    def window(p,b=6,e=5):
        j=list(ins).index(p)
        return listing(dict(list(ins.items())[j-b:j+e+1]))
    lookup={int(row['demo_address'],0):row for row in table('research/demo2/correspondence.csv')}
    calls=[]
    for p,(n,m,v) in ins.items():
        if m=='call' and int(v,0) in (0x15690,0x5068f,0x47b20,0x50ae9):
            calls.append(dict(site=hex(p),target=v,name=lookup.get(int(v,0),{}).get('function'),ops=who(p),window=window(p,10)))
    print('calls',[(c['site'],c['target'],c['ops'][:6]) for c in calls])
    patterns=r'%[-+0-9.]*l?d|alien|cmd|op|debug|assert|error'
    strings={hex(a):s for a in set(fix.values()) if base<=a<base+len(data) and (s:=string(a))}
    xrefs=[dict(site=hex(p),target=hex(a),value=strings[hex(a)]) for p,a in sorted(fix.items()) if hex(a) in strings and 0x47f6c<=p<0x4df3d]
    search={k:v for k,v in strings.items() if re.search(patterns,v,re.I)}
    # Include non-relocated strings for discovery, even coincidental ASCII.
    raw={hex(base+t):v for t,v in images.strings(data).items() if re.search(patterns,v,re.I)}
    context={hex(p):dict(ops=who(p),window=window(p,7,9)) for p,(n,m,v) in ins.items() if m.startswith('fdiv') or re.search(r'\bword ptr',v) or '0xfde8' in v or '0xfde7' in v}
    print('other forms',[(k,v['ops'][:6]) for k,v in context.items()])
    save('demo',dict(sha256=meta['sha256'],targets={hex(a):v for a,v in sorted(targets.items())},
        paths={i:trace(i)[1] for i in (56,186)},common=listing({a:ins[a] for a in sorted(paths[0x4ded1])}),
        calls=calls,nearby=context,hp_set=listing(decode(0x48c64,0x48c97)),
        debug=listing(decode(0x15690,0x156e7)),debug_strings={hex(a):string(a) for a in (0x86250,0x86254,0x86260)},
        interpreter_xrefs=xrefs,search=search,raw_search=raw,
        diagnostic_candidates=[x for x in table('research/demo/MDKDEMO.xref.csv') if re.search(patterns,x['string'],re.I)],
        correspondence=[lookup[a] for a in (0x47f6c,0x15690,0x5068f,0x47b20)]))
if __name__=='__main__':
    replay()
    demo()


