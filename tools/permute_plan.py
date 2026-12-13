"""Deterministic local declaration orders and reviewable source products."""
import itertools
import re
from collections import Counter
from permute_edits import Edit, ID, bare, clean, bounds, line_info, references

TYPE = r'(?:(?:unsigned|signed|long|short|const) +)*(?:(?:struct|union|enum) +)?'+ID
DECL = re.compile('('+TYPE+r') +(.+);')
ITEM = re.compile(r'\** *('+ID+r')(?:\[(?:\d+|[A-Z_]\w*)\])*(?:\s*=\s*(.+))?$')


def parse(line):
    m = DECL.fullmatch(line)
    if not m or m[1].split()[0] in ('return','goto','case','else','static','typedef','register','break','continue'):
        return
    depth = 0
    start = 0
    items = []
    text = m[2]+','
    for i,c in enumerate(text):
        if c in '([{':
            depth+=1
        if c in ')]}':
            depth-=1
        if depth<0:
            return
        if c==',' and depth==0:
            item = text[start:i].strip()
            part = ITEM.fullmatch(item)
            if not part:
                return
            items.append((m[1],item,part[1],part[2]))
            start = i+1
    if depth==0:
        return items


def groups(src,name):
    a,b = bounds(src,name)
    block = []
    for off,pad,s in line_info(src[a:b],a):
        items = parse(s)
        if block and (not items or pad!=indent or src[end:off]!='\n'+pad):
            yield start,end,indent,block
            block = []
        if items:
            if not block:
                start,indent = off,pad
            block.extend(items)
            end = off+len(s)
    if block:
        yield start,end,indent,block


def render(items,pad):
    lines = []
    prev = None
    for typ,item,_,_ in items:
        if prev==typ and '=' not in item and '=' not in lines[-1]:
            lines[-1]+=', '+item
        else:
            lines.append(typ+' '+item)
        prev = typ
    return (';\n'+pad).join(lines)+';'


def implicated(items,tail,info):
    # Weak source hints only. Prefer exact matching widths, first uses and
    # address-taken locals. A register definition often owns a call result.
    op = info.get('actual','')+' '+info.get('expected','')
    if not ('home' in info or 'register' in info or info.get('offset') is not None):
        return []
    def hint(item):
        typ,decl,name,init = item
        use = re.search(r'\b'+name+r'\b',tail)
        score = 0
        if 'qword' in op and typ in ('double','float'):
            score+=6
        if 'dword' in op and (decl.startswith('*') or typ in ('int','long','DWORD','LONG')):
            score+=2
        if 'home' in info and re.search(r'&\s*'+name+r'\b',tail):
            score+=2
        if init and 'register' in info:
            score+=2
        return -score,use.start() if use else len(tail)
    return [v[2] for v in sorted(items,key=hint)[:2]]


def orders(src,name,info):
    stop = bounds(src,name)[1]
    ranked = []
    for start,end,pad,items in groups(src,name):
        n = len(items)
        names = [x[2] for x in items]
        if n<2 or len(set(names))!=n:
            continue
        hints = implicated(items,clean(src[end:stop]),info)
        # Keep initializer order and both directions of every name dependency
        # (including references to an outer name shadowed by a later local).
        edges = []
        for i,j in itertools.combinations(range(n),2):
            x,y = items[i],items[j]
            if ((x[3] and y[3]) or x[2] in references(y[0]+' '+y[1])
                    or y[2] in references(x[0]+' '+x[1])):
                edges.append((i,j))
        base = tuple(range(n))
        seen = {base}
        for k in range(max(1,n-4)):
            for sub in itertools.permutations(base[k:k+5]):
                order = base[:k]+sub+base[k+5:]
                if order in seen:
                    continue
                seen.add(order)
                if any(order.index(i)>order.index(j) for i,j in edges):
                    continue
                moved = [i for i in base if i!=order[i]]
                hits = sum(names[i] in hints for i in moved)
                tied = len(moved)==2 and items[moved[0]][0]==items[moved[1]][0]
                adjacent = len(moved)==2 and moved[1]==moved[0]+1
                # A switch across an initializer is a cheap lifetime probe.
                crosses = adjacent and any(items[i][3] for i in moved)
                key = (not (crosses and hits),not (tied and hits),not hits,len(moved),-hits,not adjacent,
                       -min(moved),start)
                text = render([items[i] for i in order],pad)
                edit = Edit('enumerate declarations',start,end,text,tuple(names[i] for i in order))
                ranked.append((key,edit,hints))
    return [(e,h) for _,e,h in sorted(ranked,key=lambda t:t[0])]


BAD = re.compile(r'\b('+ID+r')\s*=\s*\1\s*;|\^\s*0(?:[uUlL]*)\b|\(\s*0\s*,|\bif\s*\(\s*1\s*\)')


def plausible(before,after):
    return not (Counter(m[0] for m in BAD.finditer(clean(after))) -
                Counter(m[0] for m in BAD.finditer(clean(before))))


def weight(kind,label):
    if kind in ('effective match','register','stack/register'):
        if any(s in label for s in ('type','capture','temporary','expression','copy','scope','declar')):
            return 7
    if kind=='stack-home' and any(s in label for s in ('scope','declar','group','capture')):
        return 7
    if kind=='reorder' and ('order' in label or 'swap' in label):
        return 8
    if kind=='insert/delete' and any(s in label for s in ('loop','while','invert','guard','scope','helper')):
        return 6
    return 1


class Choices:
    """All coordinates refer to one exact, immutable, LF-normalized input."""
    def __init__(self,src,digest,data,protected):
        self.src = src
        if digest not in data:
            raise ValueError('choice baseline hash mismatch')
        plan = data[digest]
        if set(plan)-{'protected','spans','forbid'}:
            raise ValueError('unknown choice property')
        if not set(plan.get('protected',[]))<=set(protected):
            raise ValueError('required peer is not baseline STRICT')
        self.sites = {}
        for name,span in plan['spans'].items():
            old = span['text']
            start = src.find(old)
            if not old or start<0 or src.find(old,start+1)>=0:
                raise ValueError('missing or ambiguous span '+name)
            end = start+len(old)
            if any(start<b and a<end for a,b,_ in self.sites.values()):
                raise ValueError('overlapping spans')
            opts = span['alternatives']
            if not opts or not all(isinstance(v,str) for v in opts):
                raise ValueError('expected replacement strings')
            self.sites[name]=(start,end,opts)
        self.forbid = plan.get('forbid',[])
        for term in self.forbid:
            if not term or any(k not in self.sites or type(v)!=int or not 0<=v<=len(self.sites[k][2])
                               for k,v in term.items()) or not any(term.values()):
                raise ValueError('invalid forbidden combination')

    def allowed(self,factors):
        return not any(all(factors.get(k,0)==v for k,v in term.items()) for term in self.forbid)

    def products(self,cap):
        for size in range(1,len(self.sites)+1):
            for keys in itertools.combinations(self.sites,size):
                for values in itertools.product(*(range(1,len(self.sites[k][2])+1) for k in keys)):
                    factors = dict(zip(keys,values))
                    if self.allowed(factors):
                        yield self.edits(factors)
                        cap-=1
                        if not cap:
                            return

    def edits(self,factors):
        edits = []
        for key,v in factors.items():
            a,b,opts = self.sites[key]
            edits.append(Edit('choice '+key,a,b,opts[v-1],(key,v)))
        return sorted(edits,key=lambda e:-e.start)
