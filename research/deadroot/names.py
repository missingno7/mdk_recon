"""Read the symbol records, tracebacks and source trees without running any port code."""
import sys
sys.path.insert(0,'research/deadroot')
from survey import *
rx=re.compile('debug|dprintf|printf|dbg|assert|trace|show_?message|error|fatal|report_|warn|panic',re.I)
ledger=symbols.ledger()
accepted={n.rstrip('_').lower():[k,v['va']] for k,e in ledger['tus'].items() for n,v in e['functions'].items()}
def match(n):return accepted.get(n.split('__')[0].rstrip('_').lower())
records={}
for k in ['symbols','functions','globals']:
    records[k]=[dict(**{a:x[a] for a in ('name','unit','source_file','size','address','value','type') if a in x},pc=match(x['name'])) for x in sy[k] if rx.search(x['name'])]
records['pc']={k:v for k,v in accepted.items() if rx.search(k)}
for ver,path in [('update',pef.UPDATE),('cd',pef.OEM)]:
    info,imports,fix,c,d=pef.read_pef(path)
    assert info['sha256']==read('mac/pef')[ver]['sha256']
    trace,gaps,refs=pef.trace(c)
    selected={p:dict(name=name,offset=hex(p),size=n,pc=match(name),first=c[p:p+4].hex(),from_tcmd=[]) for p,n,raw,name,params in trace if rx.search(name)}
    start,size,_,_,_=next(x for x in trace if x[3]=='tcmd_alien')
    for p in range(start,start+size,4):
        w=struct.unpack_from('>I',c,p)[0]
        if w&0xfc000003==0x48000001:
            target=p+(((w&0x3fffffc)^0x2000000)-0x2000000)
            if target in selected:selected[target]['from_tcmd'].append(hex(p))
    records[ver]=dict(tracebacks=len(trace),matches=list(selected.values()),imports=[x for x in imports if rx.search(x[3])])
    print(ver,[(x['name'],bool(x['pc']),len(x['from_tcmd'])) for x in selected.values()],records[ver]['imports'])
records['neighbors']=dict(print77=code(0x8004ab54,0x8004ab74),sound89=code(0x80045afc,0x80045b30),
    targets={hex(x['address']+180):x['name'] for x in sy['functions'] if x['unit']==11},
    format_present={s:(s.encode() in b) for s in ['%s #%d sfx not found','Alien %s looped','%s:%d (%d,%d,%d,%d)','Bullet %s not found','CreateChain %s not found']})
save('symbols',records)
print('PS1',[(x['name'],bool(x['pc'])) for x in records['functions']])
source=re.compile(r'debug|dprintf|dbg|assert|trace|show_?message|log_?(?:message|debug|error)|\b(?:DPRINT|WARN|LOG|TRACE|BREAKPOINT|VERIFY)\b',re.I)
suffixes=set('.c .cpp .cxx .cc .hpp .h .hxx .hh .inc .inl .gd .asm .m .mm .s .ipp .rs'.split())
trees={}
for root in [Path('src')]+sorted(Path('refs/external').glob('mdk-*')):
    files=0
    hits=[]
    examples=[]
    for p in sorted(root.rglob('*')):
        if '.git' in p.parts or not p.is_file():continue
        rel=p.as_posix()
        if p.suffix.lower() not in suffixes and p.name!='script_opcodes.md':continue
        if root.name=='src' and p.suffix.lower() not in ('.h','.hpp','.inc','.inl','.hh','.hxx'):continue
        files+=1
        for line,s in enumerate(p.read_text(encoding='latin1').splitlines(),1):
            if re.search('anim_fps_from_speed|add_health|animfpsfromspeed|addhealth',s,re.I):examples.append((rel,line,s.strip()[:250]))
            if not source.search(s):continue
            m=re.match(r'\s*#\s*define\s+(\w+)',s)
            kind='macro' if m and source.search(m[1]) else 'guard' if re.match(r'\s*#\s*(?:if|elif)',s) else 'other'
            hits.append(dict(path=rel,line=line,kind=kind,text=s.strip()[:220],macro=m[1] if kind=='macro' else None))
    third=[x for x in hits if 'third_party/' in x['path']]
    trees[root.name]=dict(files=files,counts=collections.Counter(x['kind'] for x in hits),
        third_party_counts=collections.Counter(x['kind'] for x in third),
        third_party_macros=[(x['path'],x['line'],x['macro']) for x in third if x['macro']],
        hits=[x for x in hits if 'third_party/' not in x['path']],op_examples=examples)
    print(root,files,trees[root.name]['counts'],sorted(set(x['macro'] for x in hits if x['macro'] and 'third_party/' not in x['path']))[:40],examples[:2])
save('headers',trees)

