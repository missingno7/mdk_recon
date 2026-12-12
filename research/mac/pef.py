"""MDK PowerPC PEF and resource fork readers. Addresses relative to section starts."""
from pathlib import Path
import sys
import re
import json
from collections import Counter, defaultdict
sys.path.insert(0, str(Path(__file__).resolve().parent))
from disc import OUT, CD, sha, table, take, unpack

UPDATE = Path('extracted/mac/update/MDK_1.0.1_Update/MacMDK 1.0.1')
OEM = CD/'45_MacMDK'


def unpack_data(blob, expected):
    assert 0 < expected < 2**24
    pos = 0
    data = bytearray()

    def read(n):
        nonlocal pos
        b = take(blob, pos, n)
        pos += n
        return b

    def count():
        x = 0
        for _ in range(5):
            n = read(1)[0]
            x = x*128 + (n & 127)
            if n < 128:
                return x
        raise ValueError('count too long')

    while pos < len(blob):
        op, n = divmod(read(1)[0], 32)
        n = n or count()
        left = expected-len(data)
        assert 0 < n <= left
        if op == 0:
            data.extend(bytes(n))
        elif op == 1:
            data.extend(read(n))
        elif op == 2:
            reps = count()+1
            assert reps*n <= left
            data.extend(read(n)*reps)
        elif op in (3,4):
            width, reps = count(), count()
            assert n+(width+n)*reps <= left
            block = read(n) if op == 3 else bytes(n)
            data.extend(block)
            for _ in range(reps):
                data.extend(read(width))
                data.extend(block)
        else:
            raise ValueError(op)
    assert len(data) == expected
    return bytes(data)


def loader(b, data, code, total):
    main, mo, init, io, term, to, nl, ni, nr, ro, so, ho, hp, ne = unpack('iIiIiI8I', b, 0)
    assert (main,init,term,nr,ne)==(1,-1,-1,1,0) and ho+4*(1<<hp)==len(b)
    def string(off):
        assert so <= so+off < ho
        return b[so+off:b.index(0,so+off,ho)].decode('ascii')
    libraries, imports = [], []
    for i in range(nl):
        name,old,cur,n,first,opts = unpack('5IB',b,56+24*i)
        assert first==len(imports) and n <= ni
        libraries.append(dict(name=string(name), oldest=old, current=cur, count=n, options=opts))
        for k in range(first,first+n):
            entry, = unpack('I', b, 56+24*nl+4*k)
            imports.append([k,string(name),entry>>24,string(entry&0xffffff)])
    assert len(imports)==ni
    sec,_,nw,first = unpack('HHII',b,56+24*nl+4*ni)
    assert sec==1 and ro+first+nw*2<=so
    stream = unpack(f'{nw}H',b,ro+first)
    loc = imp = i = 0
    fix = {}
    while i<nw:
        index = i
        op = stream[i]
        i += 1
        def emit(target):
            nonlocal loc,imp
            val, = unpack('I',data,loc)
            assert loc not in fix
            sym = ''
            if target == 'import':
                sym = imports[imp][3]
                imp += 1
            else:
                assert val <= (len(code) if target == 'code' else total), (index,loc,val,target)
            fix[loc] = (target,val,sym,index,f'{op:04x}')
            loc += 4
        if op<0x4000:
            loc += (op>>6)*4
            for _ in range(op&63):
                emit('data')
        elif op<0x4c00:
            kind = (op-0x4000)>>9
            for _ in range((op&511)+1):
                for target in [('code',),('data',),('code','data',None),
                               ('code','data'),('data',None),('import',)][kind]:
                    if target:
                        emit(target)
                    else:
                        loc += 4
        elif op>>12==8:
            loc += (op&4095)+1
        elif op>>10==40:
            loc = (op&1023)*65536+stream[i]
            i += 1
        else:
            raise ValueError(hex(op))
    assert imp==ni and fix[mo][0]=='code' and fix[mo+4][0]=='data'
    summary = dict(libraries=libraries, exports=[], main_vector=mo, main_code=fix[mo][1],
                   toc=fix[mo+4][1], relocation_section=sec, stream=[f'{w:04x}' for w in stream],
                   fixes=Counter(v[0] for v in fix.values()))
    return summary, imports, fix


def read_pef(path):
    b = path.read_bytes()
    sig,ver,stamp,_,_,_,ns,inst,_ = unpack('12s5IHHI',b,0)
    assert (sig,ver,ns,inst)==(b'Joy!peffpwpc',1,3,2)
    sections, raw = [], []
    for i in range(ns):
        name,base,total,n,size,off,kind,share,align,_ = unpack('i5I4B',b,40+28*i)
        assert kind==[0,2,4][i] and name==-1 and base==0
        sections.append(dict(index=i,kind=kind,total=total,initialized=n,packed=size,offset=off,
                             sharing=share,alignment_power=align))
        raw.append(take(b,off,size))
    code,packed,ld = raw
    data = unpack_data(packed,sections[1]['initialized'])
    summary,imports,fix = loader(ld,data,code,sections[1]['total'])
    summary.update(file=str(path),sha256=sha(b),stamp=stamp,sections=sections,
                   code_sha256=sha(code),data_initialized_sha256=sha(data))
    return summary,imports,fix,code,data


def resources(path):
    b = path.read_bytes()
    if b.startswith(b'\0\5\x16\7'):  # AppleDouble from unar
        n, = unpack('H',b,24)
        (off,size), = [(o,s) for k,o,s in (unpack('III',b,26+i*12) for i in range(n)) if k==2]
        b = take(b,off,size)
    d,m,ds,ms = unpack('4I',b,0)
    dat,mp = take(b,d,ds),take(b,m,ms)
    t,names = unpack('HH',mp,24)
    for i in range(unpack('H',mp,t)[0]+1):
        ty,num,off = unpack('4sHH',mp,t+2+8*i)
        for j in range(num+1):
            rid,no,attr = unpack('hHI',mp,t+off+12*j)
            name = '' if no==65535 else take(mp,names+no+1,mp[names+no]).decode('mac_roman')
            p = attr & 0xffffff
            payload = take(dat,p+4,unpack('I',dat,p)[0])
            desc = ''
            if ty==b'vers':
                k = payload[6]+7
                desc = take(payload,k+1,payload[k]).decode('mac_roman')
            if ty==b'cfrg':
                k = 32
                for _ in range(unpack('I',payload,28)[0]):
                    length, = unpack('H',payload,k+40)
                    entry = take(payload,k,length)
                    desc += '%s %s offset=%d length=%d ' % (entry[:4].decode('ascii'),
                        take(entry,43,entry[42]).decode('mac_roman'),*unpack('II',entry,24))
                    k += length
                assert k==len(payload)
            yield path.name,ty.decode('mac_roman'),rid,name,attr>>24,len(payload),sha(payload),desc


def demangle(raw):
    name,tag,s = raw[1:].partition('__F')
    if not tag:
        return name,'',[]
    types = []
    pos = 0
    basic = dict(v='void',i='int',s='short',l='long',c='char',f='float',d='double',e='...')
    def parse():
        nonlocal pos
        ch = s[pos]
        pos += 1
        if ch in basic:
            return basic[ch]
        if ch in 'PR' and s[pos]=='F':
            pos += 1
            args = []
            while s[pos]!='_':
                args.append(parse())
            pos += 1
            return parse()+' ('+('*' if ch=='P' else '&')+')('+', '.join(args)+')'
        if ch in 'PR':
            return parse()+(' *' if ch=='P' else ' &')
        if ch in 'UCS':
            return {'U':'unsigned ','S':'signed ','C':'const '}[ch]+parse()
        if ch.isdigit():
            start = pos-1
            while s[pos].isdigit():
                pos += 1
            length = int(s[start:pos])
            label = s[pos:pos+length]
            assert len(label)==length and length
            pos += length
            types.append(label)
            return label
        raise ValueError((raw,s[pos-1:]))
    params = []
    while pos<len(s):
        params.append(parse())
    return name,', '.join(params),types


def trace(code):
    rows, gaps, refs = [], [], defaultdict(list)
    last = 0
    for p in range(0,len(code)-17,4):
        if code[p:p+7] != b'\0'*5+b'\x09\x20':
            continue
        assert code[p+7] in (0x40,0x41) and code[p+10:p+12]==b'\0\0'
        size,n = unpack('IH',code,p+12)
        start = p-size
        raw = take(code,p+18,n).decode('ascii')
        assert size>0 and start%4==0 and last<=start and re.fullmatch(r'\.\w+',raw)
        if last<start:
            gaps.append((last,start,start-last,raw))
        last = (p+18+n+3)&~3
        name,params,types = demangle(raw)
        for label in types:
            refs[label].append(name)
        rows.append((start,size,raw,name,params))
    gaps.append((last,len(code),len(code)-last,''))
    assert code.count(b'__F')==sum('__F' in r[2] for r in rows)
    return rows,gaps,refs


def run():
    metadata, rs, comparisons = {}, [], defaultdict(dict)
    for key,path in [('update',UPDATE),('cd',OEM)]:
        summary,imports,fix,code,data = read_pef(path)
        rows,gaps,refs = trace(code)
        summary.update(count=len(rows),code_bytes=sum(r[1] for r in rows),types=len(refs),
                       resource_file_sha256=sha(Path(str(path)+'.rsrc').read_bytes()))
        metadata[key] = summary
        print(key,summary['count'],summary['code_bytes'],summary['types'],summary['fixes'],summary['toc'])
        prefix = '' if key=='update' else 'cd_'
        table(prefix+'functions.csv','addr size mangled name params',
              ((f'{p:08x}',*r) for p,*r in rows))
        table(prefix+'tracebacks.csv','start end_exclusive table_end_aligned flags name_length name',
              ((f'{p:08x}',f'{p+n:08x}',f'{(p+n+18+len(m)+3)&~3:08x}',
                code[p+n+4:p+n+12].hex(),len(m),m) for p,n,m,*_ in rows))
        table(prefix+'gaps.csv','start end size next_name',((f'{s:08x}',f'{e:08x}',n,label) for s,e,n,label in gaps))
        table(prefix+'imports.csv','index library class_byte name',imports)
        table(prefix+'relocations.csv','data_offset target addend symbol word_index opcode',
              ((f'{p:08x}',ty,f'{v:08x}',*r) for p,(ty,v,*r) in sorted(fix.items())))
        if key=='update':
            table('types.csv','type occurrences distinct_names functions',
                  ((t,len(names),len(set(names)),' '.join(dict.fromkeys(names))) for t,names in sorted(refs.items())))
        for p,n,m,*_ in rows:
            comparisons[m].setdefault(key,[]).append((f'{p:08x}',sha(code[p:p+n])))
    for path in [Path(str(UPDATE)+'.rsrc'),*sorted(CD.glob('*.rsrc'))]:
        rs.extend(resources(path))
    table('resources.csv','file type id name attributes size sha256 description',rs)
    print([r[-1] for r in rs if r[-1]])
    diff = []
    for m,c in sorted(comparisons.items()):
        a,b = c.get('update',[]),c.get('cd',[])
        status = ('CD only' if not a else 'update only' if not b else
                  'equal bytes' if [x[1] for x in a]==[x[1] for x in b] else 'different bytes')
        diff.append([m,status,*(' '.join(t[i] for t in group) for group in (a,b) for i in (0,1))])
    table('compare.csv','mangled status update_addr update_sha256 cd_addr cd_sha256',diff)
    print(Counter(r[1] for r in diff))
    (OUT/'pef.json').write_text(json.dumps(metadata,indent=2)+'\n')


if __name__ == '__main__':
    run()
