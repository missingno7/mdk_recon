"""Reproduce the retail dispatch map, frame census and exact repeated instruction templates."""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import capstone
from capstone import x86

sys.path.insert(0, 'tools')
import blockdiff as bd

OUT = Path('research/vm')
VA = 0x440bc8
img = bd.pe.load()
entry = bd.funcmap.inventory(img)[VA]
g = bd.Graph(bd.oracle(img, VA, entry), 1)
md = capstone.Cs(3, 4)
md.detail = True
caps = Path('build/vm/capsule.md').read_text(encoding='utf8')
names = {int(a, 16): n for n, a in re.findall(r'(\w+)@([\da-f]+)/', caps.split('### 00440bc8')[1].split('push F')[0])}
mac = {int(r['pc_va'], 16): r for r in csv.DictReader(open('research/mac/pc_names.csv'))}
hints = {
    1:'commit cursor to cmdptr', 2:'configure and play path', 3:'resolve animation and clear flags bit 3',
    4:'give order with position and direction', 5:'conditional float update at 57391c',
    6:'set command 6', 8:'read signed angle and wrap', 9:'clear script, depth and timer then return',
    10:'string test', 11:'rank byte', 12:'random state jump', 13:'global test and clear 57eac0',
    14:'visibility test', 15:'set command 15', 16:'destroy alien', 17:'animation test',
    18:'per-depth timer test', 19:'animation pause sentinel ff00', 20:'clear path',
    21:'path pause with -2 index substitution', 22:'hit test and clear', 23:'flag and tilt control',
    24:'sound frame minus one and sound name', 25:'death sound string', 26:'hit sound string',
    27:'test global 573aec', 29:'spawn by name', 31:'named part mask', 32:'named part mask',
    33:'path index test', 34:'test commander and update command', 35:'toggle mask 4',
    36:'toggle mask 2', 37:'test status mask 2', 38:'float comparison', 39:'planar push',
    40:'change heading', 42:'named hit test', 43:'set movement target', 44:'test command idle',
    45:'3D distance test', 47:'random test', 48:'random test', 49:'commander and command change',
    50:'set max speed', 51:'set acceleration', 52:'set deceleration', 53:'set speed',
    54:'distance comparison', 55:'set ground inertia', 56:'destroy alien', 57:'visibility test',
    58:'set frame speed', 59:'resolve animation and set flags bit 3', 60:'face XY target',
    61:'spawn at object center', 62:'angle test', 63:'inverse toggle mask 10h',
    64:'pause and save resume cursor', 65:'store script variable', 66:'add to script variable',
    67:'compare script variable', 68:'set flag bit', 69:'clear flag bit', 70:'toggle flag bit',
    71:'flag test', 72:'flag test', 73:'report rank byte', 74:'named attachment',
    75:'clear command', 76:'set nullable death state', 77:'format diagnostic with position',
    78:'set movement target', 79:'set XYZ position', 80:'set velocity vector',
    81:'planar velocity from variable', 82:'set air inertia', 83:'change scale',
    84:'set floor offset', 85:'configure extension fields', 87:'facing test',
    88:'command 88 or stop', 89:'sound lookup and playback mode', 90:'texture frame',
    91:'set path speed', 92:'animation frame test', 93:'position and velocity update',
    94:'weighted state jump', 95:'weighted gosub', 96:'multi-float test', 97:'toggle flag and clear tilt',
    98:'BSP visibility', 99:'arena indexed byte and dword', 101:'compute heading and pitch',
    102:'test null path', 103:'multi-float test', 104:'randomized heading and pitch',
    105:'turn to target', 106:'extension float +302', 107:'ambient sound',
    108:'bounding box overlap test', 111:'ID from low word of dword', 112:'arena lookup and flash',
    114:'test self against 573b84', 116:'OR flag mask', 117:'clear flag mask',
    118:'animation pause minus one', 119:'named comparison', 120:'set vertical angle',
    121:'BSP intersection test', 122:'compute vertical angle', 123:'arena comparison',
    124:'set path angle', 125:'reset gosub depth', 126:'compute vertical angle',
    127:'float comparison', 128:'replace wound chunk', 129:'choose part removal helper',
    132:'random chunk effect', 133:'texture frame', 134:'change tilt',
    136:'random slime effect', 149:'door lookup and spawn', 150:'resolve extension animation',
    151:'named extension fields', 152:'replace upper bits at +312', 153:'extension float +30e',
    154:'wait on animation and retry', 155:'variable timer test', 157:'named position and velocity',
    158:'touch damage', 159:'spawn blit at transformed point', 160:'integer conversion and comparison',
    161:'choose blit or alien spawn', 162:'arena indexed signed word', 163:'float comparison',
    164:'path and extension setup', 165:'test global 573c24', 166:'BSP intersection test',
    167:'randomized movement target', 169:'extension float +326', 170:'direction to velocity',
    171:'test self against 573c30', 173:'arena lookup and script reset', 174:'float comparison',
    175:'float comparison', 176:'test mask 4 at +14a', 177:'set hit range',
    180:'position update', 181:'command and movement setup', 182:'variable-indexed state',
    183:'variable-indexed state', 184:'area damage and destroy', 185:'float comparison',
    186:'derive frame speed from speed', 187:'randomized velocity', 188:'planar distance test',
    189:'solve trajectory', 191:'position comparison', 193:'named direction to target',
    194:'BSP visibility modes', 195:'compare hit type', 196:'extension float +462',
    198:'path extension and flags', 199:'set path left offset', 200:'position and push test',
    201:'planar push', 202:'store signed byte to 574304', 205:'hit color byte',
    206:'spawn on path', 207:'turn and test', 208:'named part hit test',
    209:'self and global test', 210:'set touch scale', 211:'zero velocity',
    212:'test hit type -3', 213:'distance comparison', 214:'angle comparison',
    215:'convert variable to integer', 216:'add variable delta scaled by frame time',
    217:'conditional add to 573c4c', 218:'set vertical angle', 222:'float comparison',
    224:'slide movement', 225:'test global 573c10', 226:'position and extension update',
    227:'movement and collision probes', 228:'named buddy by distance', 230:'spawn with heading',
    231:'command and stuck test', 232:'byte compared with 5742dc', 233:'sound playing test',
    234:'angle test', 235:'turn to target', 237:'multi-float test', 238:'float comparison',
    239:'six-float limit box', 240:'conditional global float from byte', 241:'float comparison',
    242:'configure line fields', 243:'point visibility test', 244:'set or add float at 573bd4',
    246:'turn to target', 248:'player motion and sound', 249:'string test',
    250:'named test with nested switch', 251:'dummy and decoy control', 252:'random gosub',
    253:'return from gosub'
}
slots = {0x70:'alien', 0xa8:'script cursor', 0xb0:'op', 0x74:'opcount', 0xf0:'switch index',
         0x2c:'enemy', 0x28:'arena', 0x20:'state_cmd', 0xb8:'state_ptr', 0xb4:'statee_ptr',
         0x90:'vtype', 0x8c:'vnum', 0x7c:'fptr', 0x44:'vptr', 0x24:'whoname', 0x60:'fval',
         0x40:'xval', 0x3c:'yval', 0x38:'zval', 0x910:'message buffer base',
         0x23c:'shared scratch including x87', 0x2f0:'shared scratch including address-taken data',
         0xbc:'dptr', 0x88:'option / ival'}


def write(name, rows):
    with (OUT/name).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def hx(a):
    return f'{a:08x}'


def classify(i, calls, counts, nested, string):
    if i in (7, 30, 141):
        return 'default', 'unknown opcode diagnostic'
    if i == 4:
        return 'string', 'name and state decode for give_order'
    if i == 49:
        return 'test-state', 'decode state and conditional state change in loop'
    if counts['set']:
        if counts['get']:
            return ('compare-state' if 'opcompare' in calls else 'test-state',
                    'decode state then predicate and state/else expansion' +
                    (' with inner switch' if nested else ''))
        return 'state', 'select or force state then expand state change'
    if nested:
        return 'nested', 'inner switch'
    if 'get_var_ptr' in calls:
        if i in (65, 66, 216):
            return 'variable', 'lookup lvalue then update'
        return 'var-or-float', 'tag 3 literal or indexed variable'
    if 'get_flag_ptr' in calls:
        return 'bit', 'indexed bit operation'
    if string:
        return 'string', 'length-prefixed name then operation'
    if i in (35, 36, 63, 97, 116, 117):
        return 'bit', 'mask update'
    if not calls:
        return 'field', 'inline field or global operation'
    if len(calls) == 1:
        return 'call', 'decode arguments and call'
    return 'compound', 'multiple calls and inline operations'


def run():
    frames, cases, blocks = defaultdict(list), defaultdict(list), []
    touched = set()
    for a, b in g.blocks.items():
        owners = g.owners[a]
        i = next(iter(owners)) if len(owners) == 1 else None
        ins = list(md.disasm(b.code, a))
        touched.update(range(a, a+len(b.code)))
        if i:
            cases[i].extend(zip(ins, b.tokens, strict=True))
        blocks.append(dict(va=hx(a), size=len(b.code), case=i or 'common',
                           edges=' '.join(f'{k}:{hx(v)}' for k,v in b.edges.items())))
        for k in ins:
            for op in k.operands:
                if op.type == x86.X86_OP_MEM and op.mem.base == x86.X86_REG_EBP:
                    frames[-op.mem.disp].append((k.address, k.mnemonic, i, op.size))
    write('blocks.csv', blocks)
    first_use = defaultdict(list)
    for d, v in frames.items():
        if d > 0xf0:
            first_use[v[0][2]].append(d)
    order = sorted(first_use, key=lambda i: g.cases[i] if i else g.image.end)
    assert all(max(first_use[a]) < min(first_use[b]) for a,b in zip(order,order[1:]))
    write('frame_order.csv', [dict(case=i or 'default',target=hx(g.cases[i] if i else 0x45a0f7),
                                   nearest=f'-0x{min(first_use[i]):x}', deepest=f'-0x{max(first_use[i]):x}',
                                   offsets=len(first_use[i]),
                                   shared_later=' '.join(f'-0x{d:x}' for d in first_use[i]
                                                         if len({r[2] for r in frames[d]})>1))
                              for i in order])
    write('frame.csv', [dict(ebp=f'-0x{d:x}', refs=len(v), cases=len({i for _,_,i,_ in v if i}),
                             first=hx(v[0][0]), last=hx(v[-1][0]), widths=' '.join(map(str,sorted({w for *_,w in v}))),
                             lea=sum(m=='lea' for _,m,_,_ in v), hypothesis=slots.get(d,''))
                        for d,v in sorted(frames.items())])
    patterns = {label: [tok for _,tok in cases[13][a:b]]
                for label,a,b in [('get',0,34),('set',39,117),('else',119,157)]}
    rows, repeats = [], []
    for i, t in g.cases.items():
        default = t == 0x45a0f7
        seq = cases[i] if not default else [(k,None) for k in md.disasm(g.blocks[t].code, t)]
        ins, tokens = zip(*seq)
        assert ins[0].address == t
        counts = Counter()
        for label, pat in patterns.items():
            n = len(pat)
            for j in range(len(ins)-n+1):
                if tokens[j:j+n] == tuple(pat) and ins[j+n-1].address+ins[j+n-1].size-ins[j].address == sum(x.size for x in ins[j:j+n]):
                    counts[label] += 1
                    repeats.append(dict(case=i, template=label, start=hx(ins[j].address),
                                        size=sum(x.size for x in ins[j:j+n]), instructions=n))
        calls, lits, fields, evidence = [], [], [], []
        for k in ins:
            if k.mnemonic == 'call':
                dst = k.operands[0].imm
                name = names.get(dst,hx(dst))
                if dst in mac:
                    r = mac[dst]
                    name = r['mac_name']
                    evidence.append(f"{hx(dst)} Mac {name}/{r['confidence']}")
                else:
                    evidence.append(f'{hx(dst)} capsule {name}')
                calls.append(name)
            for p in range(k.address,k.address+k.size):
                addr = g.image.refs.get(p,0)
                if 0x496c14 <= addr < 0x497154:
                    raw = img.read_va(addr, 96).split(b'\0')[0]
                    if len(raw)>=3 and all(32<=c<127 or c in (10,13) for c in raw):
                        lits.append(raw.decode().strip())
            for op in k.operands:
                if (op.type == x86.X86_OP_MEM and op.mem.base and op.mem.base != x86.X86_REG_EBP
                        and op.mem.disp and (op.access & capstone.CS_AC_WRITE or k.mnemonic.startswith(('fst','fist')))):
                    fields.append(f'{k.mnemonic}+{op.mem.disp:x}')
        nested = [hx(g.switches[k.address]) for k in ins if k.address in g.switches]
        string = sum(k.op_str=='dword ptr [ebp - 0xa8], eax' and k.mnemonic=='add'
                     and ins[j-1].mnemonic=='inc' and ins[j-2].op_str=='eax, 0xff'
                     for j,k in enumerate(ins) if j>=2)
        group, construct = classify(i, calls, counts, nested, string)
        op = hints.get(i) or ('unknown opcode' if default else ' / '.join(dict.fromkeys(calls)))
        assert op, i
        if fields:
            evidence.append('stores ' + ' '.join(dict.fromkeys(fields)))
        if lits:
            evidence.append('PC strings ' + ' | '.join(dict.fromkeys(lits)))
        if not evidence:
            evidence.append('PC '+', '.join(k.mnemonic+' '+k.op_str for k in ins[-5:-1]))
        exits = {v for a,b in g.blocks.items() if g.owners[a]=={i} or (default and a==t)
                 for v in b.edges.values() if len(g.owners[v])!=1}
        rows.append(dict(case=i,target_va=hx(t),size=sum(k.size for k in ins),idiom_class=group,
                         likely_source_construct=construct,semantic_hint=op,evidence=' | '.join(dict.fromkeys(evidence)),
                         shared_default=int(default),nested_tables=' '.join(nested),exits=' '.join(map(hx,sorted(exits))),
                         get_state=counts['get'],set_state=counts['set'],else_state=counts['else'],string_skips=string,
                         cursor_inc=sum(k.mnemonic=='inc' and k.op_str=='dword ptr [ebp - 0xa8]' for k in ins),
                         cursor_plus4=sum(k.mnemonic=='add' and k.op_str=='dword ptr [ebp - 0xa8], 4' for k in ins)))
    write('cases.csv', rows)
    spans = sorted((int(r['start'],16),r['size']) for r in repeats)
    assert all(a+n<=b for (a,n),(b,_) in zip(spans,spans[1:]))
    write('templates.csv', repeats)
    detail = {}
    for key in sorted({r['idiom_class'] for r in rows}):
        rr = [r for r in rows if r['idiom_class']==key]
        detail[key] = dict(slots=len(rr), unique_code=sum(dict((r['target_va'], r['size']) for r in rr).values()))
    gaps = set(range(VA,g.image.end))-touched
    for p, cells in g.image.tables.items():
        gaps.difference_update(range(p,p+4*len(cells)))
    meta = dict(va=hx(VA),extent=entry['size'],blocks=len(blocks),code=len(touched),
                instructions=sum(len(b.tokens) for b in g.blocks.values()),
                string_skips=sum(r['string_skips'] for r in rows),
                private=sum(r['size'] for r in rows if not r['shared_default']),
                frame_offsets=len(frames),frame_refs=sum(map(len,frames.values())),
                gaps=list(map(hx,sorted(gaps))),dispatch={hx(p):len(cells) for p,cells in g.image.tables.items()},
                classes=detail,templates={k:dict(n=sum(r['template']==k for r in repeats),
                    bytes=sum(r['size'] for r in repeats if r['template']==k)) for k in patterns},
                exits=dict(Counter(r['exits'] for r in rows)))
    assert meta['private']+sum(b['size'] for b in blocks if b['case']=='common') == len(touched)
    assert len(touched)+len(gaps)+4*sum(meta['dispatch'].values()) == entry['size']
    (OUT/'map.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(meta)


if __name__ == '__main__':
    run()
