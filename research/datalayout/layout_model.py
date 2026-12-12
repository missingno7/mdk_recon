"""Predict WCC386 11.0 NT data offsets for a stream of sized declaration events."""
# Baseline rules from kegg_recon@40d1a4d docs/compiler-notes.md,
# tools/bssorder.py, and rayman_recon docs/COMPILER.md. Re-tested here for NT.
def bucket(name):
    h = 0
    for i, c in enumerate(name.encode('ascii')):
        h = 16*h+c
        if i >= 2:
            h ^= h >> 12
        h &= 4095
    return h % 241

def group(idx):
    return (idx+20)//25

def rank(size):
    return (5 if size%8==0 else 4 if size%4==0 else 3 if size%2==0 and size>2
            else 2 if size==2 else 1 if size>1 else 0)

def key(name,size,index):
    return -rank(size), -group(index), bucket(name), -index


def align_up(offset, alignment):
    return (offset+alignment-1)//alignment*alignment

def literal(d):
    encoding='utf-16le' if d.get('wide') else 'latin1'
    return (d.get('value',d['name'])+'\0').encode(encoding)

def layout(events, first=0):
    """Return lists in segment order, including indexes and padding via offsets.
    Sizes are bytes after packing. Supply align for arrays and aggregates.
    See REPORT.md for event syntax and limits. _TEXT is the data prefix only.
    """
    idx = first
    seen = {}
    definitions = {}
    pools = [[], [], [], [], []]  # tentative, initialized, locals, init strings, code pool
    for raw in events:
        d = dict(raw)
        kind = d.get('kind','bss')
        if kind == 'skip':
            idx += d.get('count',1)
            continue
        name = d['name']
        if kind in ('string','fp'):
            if kind=='string':
                d.setdefault('size',len(literal(d)))
                d['align'] = 4
            else:
                d['align'] = d['size']
            pools[3 if d.get('init') else 4].append(d)
            continue
        if kind not in ('extern','bss','data','const','zero_const','const2'):
            raise ValueError(kind)
        if name not in seen:
            seen[name] = idx
            idx += 1
        if kind=='extern':
            continue
        d['index'] = seen[name]
        d['kind'] = kind
        size = d['size']
        if size <= 0:
            raise ValueError(size)
        d.setdefault('align',size if size in (1,2,4,8) else 1)
        if name in definitions:
            if kind in ('bss','zero_const'):
                continue
            if definitions[name]['kind'] in ('data','const','const2'):
                raise ValueError('duplicate definition: '+name)
        definitions[name] = d
        if kind in ('data','const','const2'):
            pools[1].append(d)
        elif d.get('local'):
            pools[2].append(d)
        else:
            pools[0].append(d)
    pools[0].sort(key=lambda d:key(d['name'],d['size'],d['index']))
    out = {s:[] for s in ('_BSS','_DATA','_TEXT','CONST','CONST2')}
    strings = set()
    for stage, pool in enumerate(pools):
        for d in pool:
            if stage<3 and definitions[d['name']] is not d:
                continue
            if stage>=3:
                seg = 'CONST'
                if d.get('kind')=='string':
                    value = literal(d)
                    if value in strings:
                        continue
                    strings.add(value)
            elif d['kind']=='const2':
                seg = 'CONST2'
            elif d['kind'] in ('const','zero_const'):
                seg = '_TEXT'
            else:
                seg = '_DATA' if stage==1 else '_BSS'
            items = out[seg]
            end = extent(items)
            d['offset'] = align_up(end,d['align'])
            items.append(d)
    return out

def extent(items):
    return items[-1]['offset']+items[-1]['size'] if items else 0

def segment_alignments(events, segments):
    """Predicted SEGDEF alignment in bytes for ordinary segments when present.
    skip events can describe non-emitting declarations with bss_align.
    """
    out = dict(_TEXT=16, CONST=4, CONST2=4, _DATA=4, _BSS=4)
    if any(d.get('bss_align',1)>4 for d in events):
        out['_BSS']=16
    for s in ('_BSS','_DATA'):
        if any(d['align']>4 for d in segments[s]):
            out[s]=16
    return out

if __name__=='__main__':
    import sys,json
    request=json.load(open(sys.argv[1]))
    print(json.dumps(layout(request) if isinstance(request,list) else layout(**request),indent=2))

