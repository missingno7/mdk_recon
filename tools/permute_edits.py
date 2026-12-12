"""Reviewable, local edits on a deliberately small subset of C.

Offsets always refer to the unpreprocessed source. Refuse ambiguous bodies.
These are hypotheses for review, not a C equivalence checker.
"""
import itertools
import re
from dataclasses import dataclass

import gate

ID = r'[A-Za-z_]\w*'
ACCESS = ID + r'(?:(?:\.|->)\w+|\[\w+\])*'
DECL = re.compile(r'(?P<type>(?:unsigned |signed )?\w+) +(?P<items>\**\w+(?:\[\w+\])*(?:, *\**\w+(?:\[\w+\])*)*);$')
ASSIGN = re.compile(r'(' + ACCESS + r') = (.+);$')
LOOP = re.compile(r'for *\((\w+) = (\d+); \1 (<|!=) ([\w +\-]+); (?:\1\+\+|\+\+\1)\)')
MACRO = re.compile(r'^#define +(\w+)\(([^)\n]*)\) +((?:[^\n]*\\\n)*[^\n]*)', re.M)


def clean(text):
    return gate.TOKENS.sub(lambda m: re.sub(r'[^\n]', ' ', m[0]), text)


def finish(text, start):
    depth = 0
    for i in range(start, len(text)):
        depth += (text[i] == '{') - (text[i] == '}')
        if not depth:
            return i + 1
    raise ValueError('unbalanced braces')


def bounds(src, name):
    masked = clean(src)
    matches = list(re.finditer(r'\b' + re.escape(name) + r'\s*\([^;{}()]*\)\s*\{', masked))
    if len(matches) != 1:
        raise ValueError('need one ordinary definition of ' + name)
    a = matches[0].end() - 1
    b = finish(masked, a)
    if re.search(r'(?m)^\s*#|\bvolatile\b', masked[a:b]):
        raise ValueError('conditional/directive or volatile body')
    return a, b


@dataclass(frozen=True)
class Edit:
    label: str
    start: int
    end: int
    replacement: str
    names: tuple = ()

    def apply(self, src):
        return src[:self.start] + self.replacement + src[self.end:]


def bare(item):
    return re.search(ID, item)[0]


def decl(s):
    m = DECL.fullmatch(s)
    if m and m[1] not in ('return', 'goto', 'case', 'else', 'static', 'const', 'register', 'struct'):
        return m[1], re.split(', *', m[2])


def pure(s):
    return not re.search(r'\+\+|--|\w\s*\(|[=,;?:]|\bvolatile\b', s)


def references(s):
    return set(re.findall(ID, s))


def rename(s, table):
    def sub(m):
        return table.get(m[0], m[0])
    return re.sub(r'(?<![.>])\b\w+\b', sub, s)


def declarations(body, base, lines):
    for i, (off, pad, s) in enumerate(lines):
        d = decl(s)
        if not d:
            continue
        typ, items = d
        names = tuple(map(bare, items))
        for j,k in itertools.combinations(range(len(items)), 2):
            new = items.copy()
            new[j], new[k] = new[k], new[j]
            yield Edit('declarators', off, off+len(s), typ+' '+', '.join(new)+';', (names[j], names[k]))
        if len(items) > 1:
            yield Edit('split declarations', off, off+len(s), ('\n'+pad).join(typ+' '+v+';' for v in items))
        for other, ind, t in lines[i+1:]:
            td = decl(t)
            if ind != pad or not td:
                break
            if references(s) & set(map(bare, td[1])) or references(t) & set(names):
                continue
            mid = body[off-base+len(s):other-base]
            yield Edit('declaration order', off, other+len(t), t+mid+s, names+tuple(map(bare,td[1])))
        if typ not in ('int','unsigned','float','double','long') or any(not v.isidentifier() for v in items):
            continue
        tail = body[off-base+len(s):]
        if len(pad) != 4 or clean(tail) != tail or 'pair' in references(body):
            continue
        for x,y in zip(items,items[1:]):
            if any(not re.search(r'\b'+n+r'\b',tail) or re.search(r'\b\w+ +'+n+r'\b *[;=]',tail) for n in (x,y)):
                continue
            rest = [v for v in items if v not in (x,y)]
            head = (typ+' '+', '.join(rest)+';\n'+pad if rest else '')
            fields = f'struct {{ {typ} {x}, {y}; }} pair;'
            yield Edit('group '+x+' '+y, off, base+len(body),
                       head+fields+rename(tail,{x:'pair.'+x,y:'pair.'+y}))


def schedule(lines, text, base):
    """Move a simple assignment through a contiguous run of independent stores."""
    for i, (a, ind, line) in enumerate(lines):
        left = ASSIGN.fullmatch(line)
        if not left or not pure(left[2]):
            continue
        if i and re.match(r'(?:if|while|for)\s*\(|else\b|do\b',lines[i-1][2]) and not lines[i-1][2].endswith(('{',';')):
            continue
        for b,pad,s in lines[i+1:i+13]:
            right = ASSIGN.fullmatch(s)
            if pad!=ind or not right or not pure(right[2]):
                break
            # A store to a member of an array does not reassign the base.
            def array_head(pointer,store):
                return (re.fullmatch(r'\w+\[\w+\]\.\w+',store[1])
                        and pointer[2]==bare(store[1]) and store[2]=='NULL'
                        and pointer[1].isidentifier() and pointer[1]!=pointer[2])
            if ((bare(left[1]) in references(s) and not array_head(right,left))
                    or (bare(right[1]) in references(line) and not array_head(left,right))):
                break
            if '->' in s+line or ('[' in s+line and (left[1].split('[')[0] == right[1].split('[')[0])):
                break
            gap = text[a-base+len(line):b-base]
            if not gap.strip(' \t\n\\') and left[2]==right[2] and left[2].isdigit():
                yield Edit('chain stores', a, b+len(s), left[1]+' = '+s)
            first = re.match(r'[ \t\\]*\n[ \t]*',gap)
            if first:
                yield Edit('statement order',a,b+len(s),gap[first.end():]+s+first[0]+line)


def loops(body,base,lines,src):
    for i,(off,pad,s) in enumerate(lines[:-1]):
        m = LOOP.match(s)
        if not m or s[m.end():] not in ('',' {'):
            continue
        if i and len(lines[i-1][1])<len(pad) and not lines[i-1][2].endswith('{'):
            continue
        var,start,op,limit = m.groups()
        stop = off+m.end()
        if limit.isdigit() or re.fullmatch(r'[A-Z_]\w*(?: - \d+)?',limit):
            n = limit.split()[0]
            value = re.search(r'^#define +'+n+r' +(\d+) *$',src,re.M)
            if n.isdigit() or value:
                count = int(n if n.isdigit() else value[1]) - (int(limit.split()[-1]) if ' - ' in limit else 0)
                if count >= int(start):
                    yield Edit('counted bound',off,stop,m[0].replace(' '+op+' ',' '+('!=' if op=='<' else '<')+' '))
                    if op=='<' and limit.endswith(' - 1'):
                        yield Edit('lookahead',off,stop,m[0].replace(var+' < '+limit,var+' + 1 < '+n))
                    if count<32767:
                        d = re.search(r'(?m)^ +int '+var+r';',body[:off-base])
                        if d and var not in references(body[:d.start()]):
                            for typ in ('unsigned','short'):
                                yield Edit('counter type',base+d.start(),base+d.end(),d[0].replace('int ',typ+' '))
        if s.endswith('{'):
            end = base+finish(clean(body),stop+1-base)
            inner = body[stop+2-base:end-1-base].strip('\n').rstrip()
        else:
            p,indent,line = lines[i+1]
            if not line.endswith(';') or len(indent)<=len(pad) or not ASSIGN.fullmatch(line):
                continue
            inner = indent+line
            end = p+len(line)
            yield Edit('loop scope',off,end,m[0]+' {\n'+inner+'\n'+pad+'}')
        if re.search(r'\b(?:continue|goto|break)\b',inner) or re.search(r'\b'+var+r'\s*(?:[+*/-]?=(?!=)|\+\+|--)',inner):
            continue
        cond = f'{var} {op} {limit}'
        begin = f'{var} = {start};\n{pad}'
        block = '{\n'+inner+'\n'+pad+'    ++'+var+';\n'+pad+'}'
        yield Edit('while',off,end,begin+'while ('+cond+') '+block)
        yield Edit('guarded do',off,end,begin+'if ('+cond+') do '+block+' while ('+cond+');')
        link = re.fullmatch(r'\s*(\w+)\['+var+r'\]([.\w\[\]]+) = &(\1)\['+var+r' \+ 1\];',inner)
        if link:
            arr,member,_ = link.groups()
            if limit in inner:
                continue
            rest = body[end-base:]
            if rest.lstrip().startswith(arr+'['+limit+']'):
                pos = base+body.index(arr+'['+limit+']',end-base)+len(arr)+1
                yield Edit('terminal index',pos,pos+len(limit),var)
            if start=='0' and limit.endswith(' - 1') and var not in references(rest):
                stmt = inner.strip().replace('['+var+']','['+var+' - 1]').replace('['+var+' + 1]','['+var+']')
                yield Edit('successor counter',off,end,f'for ({var} = 1; {var} {op} {limit[:-4]}; ++{var})\n'+pad+'    '+stmt)
            typ = re.search(r'\b(\w+) +\*'+arr+r'\b',src)
            if not typ or {'current','next'} & references(body):
                continue
            unit = pad+'    '
            for order in (('current','next'),('next','current'),('current',),('next',)):
                values = {'current':f'&{arr}[{var}]','next':f'&{arr}[{var} + 1]'}
                steps = [typ[1]+' *'+k+' = '+values[k]+';' for k in order]
                lhs = 'current->'+member[1:] if 'current' in order else arr+'['+var+']'+member
                rhs = 'next' if 'next' in order else values['next']
                steps.append(lhs+' = '+rhs+';')
                yield Edit('link pointers',off,end,m[0]+' {\n'+unit+('\n'+unit).join(steps)+'\n'+pad+'}')
            if limit in inner or var in references(body[end-base:]):
                continue
            if 'successor' not in references(body) and start=='0':
                for init,step in [(f'{var} = 0, successor = 1',f'++{var}, ++successor'),
                                  (f'successor = 1, {var} = 0',f'++successor, ++{var}')]:
                    loop = f'for ({init}; {cond}; {step})'
                    store = f'{arr}[{var}]{member} = &{arr}[successor];'
                    yield Edit('parallel counters',off,end,'{\n'+unit+'int successor;\n'+unit+
                               loop+'\n'+unit+'    '+store+'\n'+pad+'}')
                for start_ptr in (f'&{arr}[1]',arr+' + 1'):
                    for step in (f'++{var}, ++next',f'++next, ++{var}'):
                        head = f'{typ[1]} *next = {start_ptr};'
                        loop = f'for ({var} = 0; {cond}; {step})'
                        store = f'{arr}[{var}]{member} = next;'
                        yield Edit('successor cursor',off,end,'{\n'+unit+head+'\n'+unit+
                                   loop+'\n'+unit+'    '+store+'\n'+pad+'}')
            yield Edit('cursor',off,end,'{\n'+unit+typ[1]+' *current = '+arr+' + '+start+';\n'+unit+
                       m[0][:-1]+', ++current)\n'+unit+'    current->'+member[1:]+' = current + 1;\n'+pad+'}')


def line_info(text,base):
    pos = base
    for line,mask in zip(text.splitlines(True),clean(text).splitlines(True)):
        pad = line[:len(line)-len(line.lstrip(' \t'))]
        yield pos+len(pad), pad, line.strip().removesuffix('\\').rstrip() if line==mask else ''
        pos += len(line)


def expressions(text, base, lines, src):
    floats = set()
    for m in re.finditer(r'\b(?:double|float) +('+ID+r'(?:, *'+ID+r')*) *(?=[=;,\)])',clean(src)):
        floats.update(re.split(', *',m[1]))
    for i,(off,pad,s) in enumerate(lines):
        if not s:
            continue
        end = off+len(s)
        for m in re.finditer(r'(?P<op><=|>=|==|!=|<|>|=) (?P<x>0(?:\.0)?)(?=[;) ])',s):
            if not (references(s[:m.start()]) & floats or m[2]=='0.0'):
                continue
            yield Edit('real zero',off+m.start(2),off+m.end(2),'0' if m[2]=='0.0' else '0.0')
        for m in re.finditer(r'(?<![.>\w])('+ACCESS+r'|\d+) (==|!=|<=|>=|<|>|\+|\*|\||&) ('+ACCESS+r'|\d+)(?=;|\)|$)',s):
            if not re.search(r'(?:^|[=(]|return) *$',s[:m.start()]) or m[1]==m[3]:
                continue
            op = {'>':'<','<':'>','>=':'<=','<=':'>='}.get(m[2],m[2])
            yield Edit('operand order',off+m.start(),off+m.end(),f'{m[3]} {op} {m[1]}')
        if decl(s):
            continue
        for m in re.finditer(r'(?<![.>\w])(&?)('+ID+r')\[([\w +\-]+)\]',s):
            if s[m.end():].startswith(('->','++','--')) or not pure(m[3]):
                continue
            if not m[1] and re.match(r'\s*(?:\[|\.)',s[m.end():]):
                if s[m.end():].startswith('.'):
                    yield Edit('pointer member',off+m.start(),off+m.end()+1,f'({m[2]} + ({m[3]}))->')
                continue
            if m[1] and s[m.end():].startswith(('[','.','->')):
                continue
            yield Edit('pointer',off+m.start(),off+m.end(),('' if m[1] else '*')+f'({m[2]} + ({m[3]}))')
        for m in re.finditer(r'(?<!\w)(\w+) \+ (\w+)(?=[,;)])',s):
            if re.search(r'\*'+m[1]+r'\b',text) and s[:m.start()].rstrip().endswith(('=',',','(')):
                yield Edit('index',off+m.start(),off+m.end(),f'&{m[1]}[{m[2]}]')
        m = re.fullmatch(r'(\+\+|--)(\w+);|(\w+)(\+\+|--);',s)
        if m:
            yield Edit('increment',off,end,(m[2]+m[1] if m[1] else m[4]+m[3])+';')
        chain = re.fullmatch(r'('+ACCESS+r') = ('+ACCESS+r') = (.+);',s)
        if chain and pure(chain[3]) and i and len(lines[i-1][1])>=len(pad):
            yield Edit('split stores',off,end,chain[2]+' = '+chain[3]+';\n'+pad+chain[1]+' = '+chain[2]+';')
            if chain[3].isdigit():
                yield Edit('chain order',off,end,chain[2]+' = '+chain[1]+' = '+chain[3]+';')
        m = re.fullmatch(r'if \((.*)\) \{',s)
        if m:
            cond = m[1]
            mask = clean(text)
            then = finish(mask, end-base-1)
            if text[then:then+7]==' else {':
                other = finish(mask,then+6)
                yield Edit('invert arms',off,base+other,'if (!('+cond+')) '+text[then+6:other]+' else '+text[end-base-1:then])
        m = re.fullmatch(r'memcpy\(&(\w+), &(\w+), sizeof\(\1\)\);',s)
        if m:
            yield Edit('struct assignment',off,end,m[1]+' = '+m[2]+';')
        m = re.fullmatch(r'('+ACCESS+r') = ('+ACCESS+r');',s)
        if (m and (m[1].endswith('.pos') or m[2].endswith(('.pos','->pos'))) and 'Point3D' in src
                and i and lines[i-1][2].endswith((';','{','}'))):
            fields = [m[1]+'.'+f+' = '+m[2]+'.'+f+';' for f in 'xyz']
            yield Edit('point fields',off,end,('\n'+pad).join(fields))
        # Also recognize a field-wise copy of a simple complete typedef in
        # this TU. Do not combine just a prefix of a larger aggregate.
        pair = re.fullmatch(r'(\w+)\.(\w+) = (\w+)\.\2;',s)
        if pair:
            for record in re.finditer(r'typedef struct(?: \w+)?\s*\{\s*'
                                      r'(?:int|float|double|long) +(\w+(?:, *\w+)+);\s*\} +(\w+);',src):
                fields = re.split(', *',record[1])
                if fields[0]!=pair[2] or i+len(fields)>len(lines):
                    continue
                if not all(re.search(r'\b'+record[2]+r' +(?:\w+, *)*'+n+r'\b',src)
                           for n in (pair[1],pair[3])):
                    continue
                last = lines[i+len(fields)-1]
                group = '\n'.join(f'{pair[1]}.{f} = {pair[3]}.{f};' for f in fields)
                if text[off-base:last[0]+len(last[2])-base]==group.replace('\n','\n'+pad):
                    yield Edit('combine fields',off,last[0]+len(last[2]),pair[1]+' = '+pair[3]+';')
        m = re.fullmatch(r'(\w+) ([+*-])= (\w+);',s)
        if m:
            yield Edit('expanded update',off,end,f'{m[1]} = {m[1]} {m[2]} {m[3]};')


def catalogue(src,name):
    a,b = bounds(src,name)
    body = src[a:b]
    lines = list(line_info(body,a))
    yield from declarations(body,a,lines)
    yield from loops(body,a,lines,src)
    yield from pressure(body,a,lines,src)
    yield from loop_indices(body,a)
    yield from coordinates(body,a)
    yield from helpers(src,body,a)
    yield from schedule(lines,body,a)
    yield from expressions(body,a,lines,src)
    for m in MACRO.finditer(src[:a]):
        if not re.search(r'\b'+m[1]+r'\s*\(',body) or '##' in m[3]:
            continue
        part = m[3]
        ml = list(line_info(part,m.start(3)))
        for e in pressure(part,m.start(3),ml,src):
            if '\n' not in e.replacement or e.label=='split macro capture':
                yield e
        for edit in schedule(ml,part,m.start(3)):
            yield edit
        for edit in expressions(part,m.start(3),ml,src):
            if '\n' not in edit.replacement:
                yield edit

def pressure(body,base,lines,src):
    """Shorten or extend live ranges around local values and indirect loads."""
    names = references(body)
    for i,(off,pad,s) in enumerate(lines):
        end = off+len(s)
        if i and len(lines[i-1][1]) < len(pad) and not lines[i-1][2].endswith('{'):
            continue
        m = re.fullmatch(r'\*(\w+) = (\w+\(\)) - \*\1;',s)
        if m and 'elapsed' not in names and re.search(r'\bint +\*'+m[1]+r'\b',src):
            for steps in [[f'int elapsed = {m[2]};', f'*{m[1]} = elapsed - *{m[1]};'],
                          [f'int *elapsed = {m[1]};', f'*elapsed = {m[2]} - *elapsed;'],
                          [f'int elapsed = *{m[1]};', f'*{m[1]} = {m[2]} - elapsed;']]:
                inner = '\n'+pad+'    '
                yield Edit('capture timer',off,end,'{'+inner+inner.join(steps)+'\n'+pad+'}')
        m = re.fullmatch(r'(\w+) = (\w+) = (\w+\[\w+\]);',s)
        if m and s.endswith(';') and '\\' in body:
            for x,y in [(m[1],m[2]),(m[2],m[1])]:
                yield Edit('split macro capture',off,end,f'{x} = {m[3]}; \\\n{pad}{y} = {x};')
        m = re.fullmatch(r'(\w+)\[(\w+)\](\.\w+\[\d+\]) = &(\1)\[\2 \+ 1\];',s)
        if m:
            arr,j,field,_=m.groups()
            yield Edit('relative link',off,end,f'{arr}[{j}]{field} = &{arr}[{j}] + 1;')
            yield Edit('pointer offset',off,end,f'{arr}[{j}]{field} = {arr} + {j} + 1;')
        m = re.fullmatch(r'(\w+) (\w+) = ([\w.>+-]+);',s)
        if m and i+1<len(lines) and m[1] in ('int','unsigned','long'):
            p,ind,t=lines[i+1]
            if ind==pad and ASSIGN.fullmatch(t) and t.endswith(' = '+m[2]+';') and len(re.findall(r'\b'+m[2]+r'\b',body))==2:
                yield Edit('inline local',off,p+len(t),t[:-len(m[2])-1]+'('+m[1]+')('+m[3]+');')
        m = re.fullmatch(r'(\w+) = ([\w.>+ -]+);',s)
        if m and 'value' not in names and pure(m[2]) and re.search(ID,m[2]):
            t = re.search(r'\b(int|float|long|unsigned) +(?:\w+, *)*'+m[1]+r'\s*[,;]',src)
            if t:
                yield Edit('capture value',off,end,'{\n'+pad+'    '+t[1]+' value = '+m[2]+';\n'+pad+
                           '    '+m[1]+' = value;\n'+pad+'}')
        for m in re.finditer(r'\((float|double|int|long)\)\((\w+) ([+*-]) (\d+)\)',s):
            yield Edit('cast operand',off+m.start(),off+m.end(),f'(({m[1]}){m[2]} {m[3]} {m[4]})')
        if i and i+1<len(lines) and s.startswith('if (') and s.endswith(')') and lines[i-1][2].endswith((';','{','}')):
            p,ind,t=lines[i+1]
            if len(ind)>len(pad) and t.endswith(';') and not t.startswith(('if','while','for')):
                yield Edit('if scope',off,p+len(t),s+' {\n'+ind+t+'\n'+pad+'}')


def helpers(src,body,start):
    """Single-return scalar helper. Preserve parameter and result conversions."""
    scalar = r'int|unsigned|long|float|double'
    pattern = (r'(?m)^static +__inline +('+scalar+r') +(\w+)\(([^()\n]*)\)\s*'
               r'\{\s*return +([^;{}\n]+);\s*\}')
    for m in re.finditer(pattern,src[:start]):
        params = [re.fullmatch(r'('+scalar+r') +(\w+)',p.strip()) for p in m[3].split(',')]
        if not all(params) or not re.search(r'\b'+m[2]+r'\s*\(',body):
            continue
        if not pure(m[4]) or clean(m[4])!=m[4]:
            continue
        table = {p[2]:f'(({p[1]})({p[2]}))' for p in params}
        if references(m[4])-table.keys() or any(len(re.findall(r'\b'+k+r'\b',m[4]))!=1 for k in table):
            continue
        macro = f'#define {m[2]}({", ".join(table)}) (({m[1]})({rename(m[4],table)}))'
        yield Edit('inline to macro',m.start(),m.end(),macro)
    for m in MACRO.finditer(src[:start]):
        # Infer only plain int arguments, used once, at a single call site.
        if len(re.findall(r'\b'+m[1]+r'\b',clean(src)))!=2:
            continue
        params = re.split(r', *',m[2])
        expr = m[3]
        if (not all(p.isidentifier() for p in params) or references(expr)!=set(params)
                or not re.fullmatch(r'[\w ()+*/-]+',expr) or not pure(expr)
                or any(len(re.findall(r'\b'+p+r'\b',expr))!=1 for p in params)):
            continue
        call = re.search(r'\b'+m[1]+r'\((\w+(?:, *\w+)*)\)',clean(body))
        if not call:
            continue
        args = re.split(r', *',call[1])
        if len(args)!=len(params) or not all(re.search(r'\bint +(?:\w+, *)*'+v+r'\b',body[:call.start()]) for v in args):
            continue
        signature = ', '.join('int '+p for p in params)
        replacement = f'static __inline int {m[1]}({signature})\n{{\n    return {expr};\n}}'
        yield Edit('macro to inline',m.start(),m.end(),replacement)


def coordinates(body,base):
    """Combine adjacent coordinate scalars and interleave other declaration groups."""
    if clean(body)!=body:
        return
    m = re.match(r'\{\n((?:    (?:int|float|double) +\w+(?:, *\w+)*;\n){1,6})',body)
    if not m:
        return
    groups = [decl(s.strip()) for s in m[1].splitlines()]
    tail = body[m.end():]
    for i,(typ,items) in enumerate(groups):
        for x,y in zip(items,items[1:]):
            if not (x.endswith('x') and x[:-1]+'y'==y and len(x)>1):
                continue
            if 'target' in references(body) or not {x,y}<=references(tail):
                continue
            if any(re.search(r'\b\w+ +'+n+r'\b *[;=]',tail) for n in (x,y)):
                continue
            pair = f'struct {{ {typ} x, y; }} target;'
            rest = [v for v in items if v not in (x,y)]
            block = [typ+' '+', '.join(rest)+';'] if rest else []
            remaining = []
            for j,(other,vs) in enumerate(groups):
                if i!=j:
                    remaining.extend((other,vs[k:k+2]) for k in range(0,len(vs),2))
            if len(remaining)>5:
                continue
            arrangements = [remaining]
            # Keep x/y together but rotate related scalar groups. Adjacent
            # declarations need not correspond to adjacent uses.
            if remaining and all(t==remaining[0][0] for t,v in remaining):
                other = remaining[0][0]
                vs = [n for t,part in remaining for n in part]
                for j in range(2,len(vs)-1,2):
                    rotated = vs[:j]+vs[j+1:]+vs[j:j+1]
                    arrangements.append([(other,rotated[k:k+2]) for k in range(0,len(vs),2)])
            for arrangement in arrangements:
                for cut in range(len(arrangement)+1):
                    outside = [t+' '+', '.join(v)+';' for t,v in arrangement]
                    head = outside[:cut]+block+[pair]+outside[cut:]
                    yield Edit('coordinate pair',base+m.start(1),base+len(body),
                               ''.join('    '+s+'\n' for s in head)+rename(tail,{x:'target.x',y:'target.y'}))


def loop_indices(body,base):
    """Split reused indices between two consecutive loop nests.

    A second form also lifts simple block locals while leaving their
    initializations at the original execution points.
    """
    loops = list(re.finditer(r'(?m)^    for \((\w+) = .*?;.*?;.*?\) \{',body))
    if len(loops)!=2 or loops[0][1]!=loops[1][1] or clean(body)!=body:
        return
    first,second = loops
    end = finish(body,second.end()-1)
    if body[end:].strip()!='}':
        return
    a,b = body[first.start():second.start()],body[second.start():end]
    indices = re.findall(r'\bfor \((\w+) = ',b)
    if len(set(indices))!=len(indices) or len(indices)>3:
        return
    names = {k:k+'2' for k in indices}
    if set(names.values()) & references(body) or not set(indices)<=references(a):
        return
    header = body[:first.start()]
    if not all(re.search(r'\bint [^;]*\b'+k+r'\b[^;]*;',header) for k in indices):
        return
    if re.search(r'\b(?:goto|static|const)\b',a+b):
        return
    changed = rename(b,names)
    extra = '    int '+', '.join(names.values())+';\n'
    yield Edit('separate loops',base+2,base+end,extra+header[2:]+a+changed)
    head = re.fullmatch(r'\{\n    int (\w+) = ([\w.>\-]+), (\w+(?:, \w+)*);\n'
                        r'(    \w+ +\w+(?:\[\w+\])+;\n)(.*)',header,re.S)
    if not head or set(head[3].split(', '))!=set(names):
        return
    lifted = []
    def move(m):
        typ,n,rhs=m.groups()
        lifted.append((typ,n))
        return f'        {n} = {rhs};\n' if rhs else ''
    nested = re.sub(r'(?m)^        (\w+) (\w+)(?: = ([^;]+))?;\n',move,a+changed)
    if any(t in ('return','goto','break','continue','struct') for t,n in lifted):
        return
    if not lifted or len(set(n for _,n in lifted))!=len(lifted):
        return
    if any(n in references(header) for _,n in lifted):
        return
    locals_ = [f'    {t} {n};\n' for t,n in lifted]
    counters = [f'    int {n};\n' for n in indices]
    tail = f'    int {head[1]};\n'+extra+'\n    '+head[1]+' = '+head[2]+';\n'+head[5]+nested
    # Keep one nest's variables together in reverse lexical order, then
    # place the buffer between the two nests' declarations.
    inner = [f'    {t} {n};\n' for t,n in lifted if n in references(a)]
    outer = [s for s in locals_ if s not in inner]
    for split in range(len(inner)+1):
        order = list(reversed(inner[split:]))+list(reversed(counters))+[head[4]]+inner[:split]
        for at in (0,1):
            suffix = tail.splitlines(True)
            suffix[at:at] = outer
            yield Edit('separate loops by nest',base+2,base+end,''.join(order+suffix))
    for order in (locals_+counters, counters+locals_,list(reversed(locals_+counters))):
        for k in range(len(order)+1):
            replacement = ''.join(order[:k])+head[4]+''.join(order[k:])+tail
            yield Edit('separate loops and lift locals',base+2,base+end,replacement)
