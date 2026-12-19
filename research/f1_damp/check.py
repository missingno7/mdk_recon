"""Recheck slots.csv against the PC instructions and the two near TUs. No gate decisions."""
import csv, collections
from pathlib import Path
import slots

def location(values):
    return '/'.join('-%x' % -v for v in sorted(values,reverse=True))

def compare(path):
    body = path.read_text('latin1').split('void DAMP_ControlSnowBoard(void)\n')[1].split('\n}',1)[0] + '\n}'
    assert slots.full_text(body).encode('latin1') == path.read_bytes(), 'TU changed, rebase first'
    r, got, work = slots.run(path)
    original = slots.original()
    a, b = slots.dis(original), slots.dis(got)
    assert [(pc, ins) for pc,ins,d in a] == [(pc, ins) for pc,ins,d in b]
    frame = {}
    seen = collections.Counter()
    diff = set()
    for (pc,ins,src),(_,_,dst) in zip(a,b):
        if src is None or src == -0x14: continue  # lea esp in the two epilogues
        base = slots.base_of(src)
        other = dst - src + base
        frame.setdefault(base, set()).add(other)
        seen[pc] += 1
        if src != dst: diff.add(pc)
    md=slots.capstone.Cs(slots.capstone.CS_ARCH_X86,slots.capstone.CS_MODE_32)
    md.detail=True
    offsets={i.address+i.disp_offset for i in md.disasm(original,0) if i.address in diff}
    # All displacement changes in these TUs fit in the low byte.
    assert offsets == {i for i,(x,y) in enumerate(zip(original,got)) if x!=y}
    print(path.name,len(got),'bytes, local frame',hex(r['frame']),len(seen),'EBP accesses,',len(diff),'different, first byte',hex(min(offsets)))
    print(' '.join(f'{-k:02x}->'+location(v) for k,v in sorted(frame.items(),reverse=True) if {k}!=v))
    return frame,seen

if __name__=='__main__':
    root=Path('candidates/f1_damp/near')
    table=Path(__file__).with_name('slots.csv')
    rows=list(csv.DictReader(table.open()))
    for suffix,column in [('', 'near_ebp'),('_ps1','ps1_probe_ebp')]:
        frame,seen=compare(root/('0046ac4c'+suffix+'.c'))
        found=collections.Counter()
        for row in rows:
            k=int(row['ebp'],16)
            value=location(frame.get(k,()))
            if column in row:assert row[column]==value,(row,column,value)
            for x in row['accesses'].split(): found[int(x[:-1],16)]+=1
        print('missing',seen-found,'excess',found-seen)
        assert found==seen



