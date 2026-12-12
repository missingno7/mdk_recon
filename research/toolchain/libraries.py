"""Run from root. Uses an unmodified scratch copy of cyberstorm_recon/tools/omf.py."""
from pathlib import Path
import json, sys, hashlib, re, functools, bisect
import pefile,struct
out=Path('research/toolchain')
scratch=Path('build/tc').resolve()
sys.path.insert(0,str(scratch))
import omf
tools=Path('C:/tools')
versions='9.5a-nt 9.5b 9.5c-nt 10.0 10.0a 10.5 10.5-pck 10.6 11.0 11.0/Updates open1.4'.split()
roots={v:tools/('watcom-'+v if v!='open1.4' else 'openwatcom-1.4/watcom') for v in versions}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,data): (out/name).write_text(json.dumps(data,indent=1)+'\n')
def images():
    hashes={e['path'].lower():e['sha256'] for e in json.loads(Path('config/asset_hashes.json').read_text())}
    for name in ['MDKD3D','MDK95','MDK3DFX']:
        p=Path('assets/gog')/(name+'.EXE')
        assert sha(p)==hashes[p.as_posix().lower()]
        pe=pefile.PE(str(p))
        s=pe.sections[0]
        assert s.Name.rstrip(b'\0')==b'AUTO'
        base=pe.OPTIONAL_HEADER.ImageBase
        yield name,pe,s.get_data(),base+s.VirtualAddress,sorted(base+e.rva for b in pe.DIRECTORY_ENTRY_BASERELOC for e in b.entries if e.type==3)

# Longest-anchor strategy from cyberstorm libscan, require complete initialized
# coverage, only off32 fields, unique placement and exact PE HIGHLOW site set.
@functools.lru_cache(None)
def search(pat,fx):
    mask=bytearray(b'\1'*len(pat))
    for pos,rel in fx: mask[pos:pos+4]=bytes(4)
    runs=[(m.start(),m.end()) for m in re.finditer(b'\1+',mask)]
    a,b=max(runs,key=lambda r:r[1]-r[0],default=(0,0))
    if b-a<8:return None
    absolute=[i for i,rel in fx if not rel]
    result={}
    for name,pe,code,base,sites in targets:
        hits=[]
        k=code.find(pat[a:b])
        while k>=0:
            i=k-a
            if 0<=i<=len(code)-len(pat) and all(code[i+l:i+h]==pat[l:h] for l,h in runs):
                va=base+i
                if sites[bisect.bisect_left(sites,va):bisect.bisect_left(sites,va+len(pat))]==[va+j for j in absolute]:
                    hits.append(va)
            k=code.find(pat[a:b],k+1)
        result[name]=hits
    return result

def scan(path):
    if path.suffix.lower()=='.obj':
        d=path.read_bytes()
        assert d[:2]==b'L\x01' and d[20:25]==b'.text' and struct.unpack_from('<H',d,52)[0]==0
        size,pos=struct.unpack_from('<II',d,36)
        found=search(d[pos:pos+size],())
        return dict(modules=1,code=1,eligible=1,format='COFF'),[dict(image=n,module='chkstk',va=hex(h[0]),size=size,fields=0,publics={}) for n,h in found.items() if len(h)==1]
    modules=omf.load(path)
    stats=dict(modules=len(modules),code=0,eligible=0,multiple_segments=0,ambiguous=0)
    hits=[]
    for m in modules:
        segs=[(i,s) for i,s in enumerate(m.segments) if s and s.cls.upper()=='CODE' and s.size]
        if not segs: continue
        stats['code']+=1
        if len(segs)>1:
            stats['multiple_segments']+=1
            continue
        i,s=segs[0]
        fs=[f for f in m.fixups if f.seg==i]
        if not all(s.covered) or len(s.data)!=s.size or any(f.size()!=4 or f.off+4>s.size for f in fs): continue
        fx=tuple(sorted((f.off,f.self_rel) for f in fs))
        r=search(bytes(s.data),fx)
        if r is None:continue
        stats['eligible']+=1
        for name,addr in r.items():
            if len(addr)>1:stats['ambiguous']+=1
            if len(addr)==1:
                hits.append(dict(image=name,module=m.name,va=hex(addr[0]),size=s.size,fields=len(fs),
                        publics={n:hex(addr[0]+o) for n,si,o,_ in m.publics if si==i}))
    return stats,hits

if __name__=='__main__':
    targets=list(images())
    libs=[]; hits=[];cache={}
    for v,root in roots.items():
        print(v,flush=True)
        for folder in [root/'lib386/nt',root/'lib386']:
            for path in sorted(folder.glob('*')):
                if not re.fullmatch(r'((clib|plib(mt)?|math(87)?)3[rs]|math387[rs]|(no)?emu387)\.lib|chkstk\.obj',path.name,re.I): continue
                key=sha(path)
                lib=path.name.lower()
                if folder.name.lower()=='nt' and lib.startswith('plib'):lib='nt/'+lib
                entry=dict(version=v,lib=lib,path=str(path),sha256=key)
                libs.append(entry)
                try:
                    if key not in cache:cache[key]=scan(path)
                    stats,rows=cache[key]
                    entry.update(stats)
                    hits.extend(dict(version=v,lib=entry['lib'],**r) for r in rows)
                except Exception as e:
                    entry['error']=repr(e)
                    print(path,e,flush=True)
    save('libraries.json',libs)
    def identity(r):return r['image'],r['va'],r['size']
    def release(v):return v.split('/')[0].removesuffix('-pck')
    owners={}
    for r in hits:owners.setdefault(identity(r),set()).add(release(r['version']))
    for r in hits:
        r['exclusive']=len(owners[identity(r)])==1
        r['contained_in_other_release']=any(t['image']==r['image'] and t['size']>r['size'] and
            int(t['va'],16)<=int(r['va'],16) and int(t['va'],16)+t['size']>=int(r['va'],16)+r['size']
            and release(t['version'])!=release(r['version']) for t in hits) if r['exclusive'] else False
    with (out/'members.jsonl').open('w') as stream:
        for r in hits:print(json.dumps(r,separators=(',',':')),file=stream)
    counts=[]
    for e in libs:
        for name,*_ in targets:
            h=[r for r in hits if (r['version'],r['lib'],r['image'])==(e['version'],e['lib'],name)]
            counts.append(dict(image=name,version=e['version'],lib=e['lib'],exact_sites=len(h),release_only=sum(r['exclusive'] for r in h),
                               distinct_extents=len({identity(r) for r in h}),exclusive_extents=len({identity(r) for r in h if r['exclusive']}),
                               no_fixups=sum(not r['fields'] for r in h)))
    save('counts.json',counts)
    for r in counts:
        if r['image']=='MDKD3D' and r['exact_sites']:print(r)
