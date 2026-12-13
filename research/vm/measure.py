"""Count changed existing case bodies in synthetic objects. Never use as an oracle."""
from collections import defaultdict
import csv
import re
import sys
import capstone
from skeleton import OUT, COUNTS
import blockdiff as bd


def scan(stem):
    mod = bd.compare.object_module(OUT/(stem+'.obj'))
    g = bd.Graph(bd.candidate(mod, 'step_'), 1)
    md = capstone.Cs(3, 4)
    frame = next((int(k.op_str.split(', ')[1], 0) for k in md.disasm(g.blocks[g.image.start].code, 0)
                  if k.mnemonic == 'sub' and k.op_str.startswith('esp, ')), 0)
    cases = defaultdict(list)
    for a, b in g.blocks.items():
        if len(g.owners[a]) != 1:
            continue
        i = next(iter(g.owners[a]))
        for ins, tok in zip(md.disasm(b.code, a), b.tokens, strict=True):
            masked = next(md.disasm(tok[0], ins.address))
            text = masked.mnemonic+' '+masked.op_str
            if ins.mnemonic.startswith('j') or ins.mnemonic == 'call':
                text = ins.mnemonic
            cases[i].append((tok[0], text, re.sub(r'ebp - 0x[0-9a-f]+', 'ebp - SLOT', text)))
    assert len(cases) == len(g.cases)
    return g, cases, frame


def pair(prefix, n, repeat):
    def name(i):
        return f'{prefix}{i}x{repeat}'
    a, left, x = scan(name(n))
    b, right, y = scan(name(n+1))
    assert len(left) == n and len(right) == n+1
    def changed(index):
        return sum([t[index] for t in items] != [t[index] for t in right[i]] for i, items in left.items())
    return dict(before=name(n), after=name(n+1), n=n, span_before=a.image.end-a.image.start,
                span_after=b.image.end-b.image.start, frame_before=x, frame_after=y,
                table_before=a.switches[a.dispatch]-a.image.start,
                table_after=b.switches[b.dispatch]-b.image.start,
                moved=sum(a.cases[i]-a.image.start != b.cases[i]-b.image.start for i in left),
                encoded_changed=changed(0), operands_changed=changed(1), ignoring_homes_changed=changed(2))


if __name__ == '__main__':
    rows = [pair(p, n, 1) for p in 'bd' for n in COUNTS[::2]] + [pair(p, 252, 5) for p in 'bd']
    with open('research/vm/probes.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
