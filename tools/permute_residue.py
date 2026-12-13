"""Instruction diagnostics only. None of these labels confer proof."""
from collections import Counter
import difflib
import re
import capstone
import parked

ALIASES = {}
for r in 'abcd':
    for n, form in enumerate(('e'+r+'x',r+'x',r+'l',r+'h')):
        ALIASES[form] = ('e'+r+'x',n)
for r in ('si','di'):
    ALIASES['e'+r], ALIASES[r] = ('e'+r,0), ('e'+r,1)
REG = re.compile(r'\b('+'|'.join(ALIASES)+r')\b')
HOME = re.compile(r'\b(e[bs]p) ([+-]) (0x[\da-f]+|\d+)\b')


def residue(row):
    if row['status']=='STRICT':
        return dict(kind='strict')
    if 'want' not in row:
        return dict(kind='unplaced')
    left,right = row['want'],parked.masked(row)
    fields = set(row.get('fields',()))
    if len(left)==len(right) and all(a==b or i in fields for i,(a,b) in enumerate(zip(left,right))):
        return dict(kind='relocation',status=row['status'])
    prefix = row['va']-row.get('diff_base',row['va'])
    md = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    md.detail = md.skipdata = True
    want,got = (list(md.disasm(data[prefix:],prefix)) for data in (left,right))
    a,b = ([i.mnemonic for i in seq] for seq in (want,got))
    result = dict(kind='insert/delete',length_delta=len(right)-len(left))
    first = next(((x,y) for x,y in zip(want,got) if x.bytes!=y.bytes),None)
    if first:
        x,y = first
        result.update(offset=y.address,expected=x.mnemonic+' '+x.op_str,actual=y.mnemonic+' '+y.op_str)
    if a!=b:
        result['aligned'] = sum(m.size for m in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks())
        if Counter(a)==Counter(b):
            result['kind']='reorder'
            if first and x.mnemonic==y.mnemonic and bool(HOME.search(x.op_str))!=bool(HOME.search(y.op_str)):
                result.update(kind='stack/register',reordered=True)
                result['register']=dict(offset=y.address,actual=y.op_str,expected=x.op_str)
            result['pure']=Counter((i.mnemonic,i.op_str) for i in want)==Counter((i.mnemonic,i.op_str) for i in got)
        return result
    mapping,reverse,homes,back = {},{},{},{}
    valid = shape = one_home = True
    changed = False
    for x,y in zip(want,got):
        if not x.id or not y.id:
            valid = False
            continue
        def bind(src,dst):
            u,p = ALIASES[src]
            v,q = ALIASES[dst]
            return p==q and mapping.setdefault(u,v)==v and reverse.setdefault(v,u)==u
        for reg in y.regs_read+y.regs_write:
            name = y.reg_name(reg)
            if name in ALIASES:
                valid &= bind(name,name)
        for src,dst in zip(REG.findall(y.op_str),REG.findall(x.op_str)):
            if src!=dst:
                changed=True
                result.setdefault('register',dict(offset=y.address,actual=src,expected=dst))
            valid &= bind(src,dst)
        for src,dst in zip(HOME.finditer(y.op_str),HOME.finditer(x.op_str)):
            s,t = src[0],dst[0]
            one_home &= homes.setdefault(s,t)==t and back.setdefault(t,s)==s
            if s!=t:
                result.setdefault('home',dict(offset=y.address,actual=s,expected=t))
        def skeleton(i):
            return REG.sub('%',HOME.sub(r'\1 SLOT',i.op_str))
        shape &= skeleton(x)==skeleton(y)
        if x.bytes!=y.bytes and x.op_str==y.op_str:
            valid = False
    if 'home' in result and shape:
        result.update(kind='stack-home',permutation=one_home and set(homes)==set(homes.values()),
                      mixed=changed,homes={k:v for k,v in homes.items() if k!=v})
    elif (shape and valid and changed and not prefix and not row.get('missing')
          and not row.get('unknown') and not row.get('raw')):
        result.update(kind='effective match',registers={k:v for k,v in mapping.items() if k!=v})
    elif shape and changed:
        result['kind']='register'
    elif Counter(i.op_str for i in want)==Counter(i.op_str for i in got):
        result['kind']='reorder'
    else:
        result['kind']='operand'
    return result
