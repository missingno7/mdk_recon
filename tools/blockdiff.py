"""Diagnostic only. Compare reachable x86 blocks of a full-TU OMF public with a PE inventory entry.

python -B tools/blockdiff.py 440bc8 build/vm/new.obj --tu src/main/tr_alcmd.c --public tcmd_alien_ --first 1 --previous build/vm/old.obj --json build/vm/change.json

The largest relocated jump table is the primary dispatch. Supply the actual lowest
case on each side (default 0, or 1 for 440bc8). No acceptance or proof semantics.
"""
import argparse
from collections import defaultdict, deque
from dataclasses import dataclass
import json
from pathlib import Path
import re
import struct

import capstone
from capstone import x86

import compare
import funcmap
import pe
import symbols


@dataclass
class Image:
    data: bytes
    base: int
    start: int
    end: int
    refs: dict                 # address -> resolved target, None if unknown
    tables: dict               # address -> sequence of internal targets

    def read(self, pc, n):
        return self.data[pc-self.base:min(pc+n, self.end)-self.base]


def oracle(img, va, entry):
    lo = va-entry.get('leading_table', 0)
    end = va+entry['size']
    refs = {a: img.u32_va(a) for a in img.reloc_sites() if lo <= a < end}
    ranges = list(entry.get('switch_ranges', []))
    if lo < va:
        ranges.append((lo, va))
    tables = {a: tuple(refs[p] for p in range(a, b, 4)) for a, b in ranges}
    return Image(img.read_va(lo, end-lo), lo, va, end, refs, tables)


def candidate(mod, public, comparison=None):
    """Discover tables independently, including leading tables displaced by changed case counts."""
    [(si, lo)] = [(i, o) for n, i, o, _ in mod.publics if n == public and compare.code(mod.segments[i])]
    seg = mod.segments[si]
    hi = min((o for _, i, o, _ in mod.publics if i == si and o > lo), default=seg.size)
    refs, local = {}, {}
    for f in mod.fixups:
        if f.seg != si or f.off >= hi:
            continue
        if f.size() != 4 or f.off in refs:
            raise ValueError('unsupported or duplicate fixup')
        raw = struct.unpack_from('<I', seg.data, f.off)[0]
        method, target = f.target
        off = (raw + (0 if method & 4 else f.disp)) & 0xffffffff
        if not f.self_rel and method & 3 == 0 and target == si:
            local[f.off] = off
        refs[f.off] = None
        if comparison and lo <= f.off and f.off not in local:
            refs[f.off] = comparison.resolve(f, raw, (si, lo))
    tables = {}
    for p in sorted(local):
        if not lo <= local[p] < hi or lo <= local.get(p-4, -1) < hi:
            continue
        cells = []
        while lo <= local.get(p+4*len(cells), -1) < hi:
            cells.append(local[p+4*len(cells)])
        if len(cells) >= 2:
            tables[p] = tuple(cells)
    for p, off in local.items():
        if off in tables:
            refs[p] = off
    return Image(bytes(seg.data), 0, lo, hi, refs, tables)


@dataclass
class Block:
    code: bytes
    tokens: tuple
    edges: dict
    addresses: tuple
    unknown: int


def signature(ins, image, branch, dispatch):
    """Mask branch displacement and FIXUPP fields only. Keep known targets and operand positions."""
    raw = bytearray(ins.bytes)
    fields = []
    unknown = 0
    for i in range(len(raw)):
        addr = ins.address+i
        if addr in image.refs:
            if i+4 > len(raw):
                raise ValueError(f'split fixup at {addr:x}')
            val = image.refs[addr]
            if dispatch and i == ins.disp_offset:
                val = 'table'
            elif val is None:
                unknown += 1
            fields.append((i, val))
            raw[i:i+4] = bytes(4)
    if branch and ins.imm_size:
        raw[ins.imm_offset:ins.imm_offset+ins.imm_size] = bytes(ins.imm_size)
    if ins.mnemonic == 'call' and ins.imm_size and not fields:
        fields.append((ins.imm_offset, ins.operands[0].imm & 0xffffffff))
        raw[ins.imm_offset:ins.imm_offset+ins.imm_size] = bytes(ins.imm_size)
    return (bytes(raw), tuple(fields)), unknown


class Graph:
    def __init__(self, image, first=0):
        self.image = image
        self.first = first
        md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
        md.detail = True
        todo = [image.start]
        leaders = {image.start}
        tables = {p+j for p, cells in image.tables.items() for j in range(4*len(cells))}
        seen, covered, self.switches = {}, set(), {}
        while todo:
            pc = todo.pop()
            if pc in seen:
                continue
            if not image.start <= pc < image.end:
                raise ValueError(f'edge outside public at {pc:x}')
            ins = next(md.disasm(image.read(pc, 15), pc, count=1), None)
            if ins is None:
                raise ValueError(f'cannot decode {pc:x}')
            after = pc+ins.size
            for addr in range(pc, after):
                if addr in covered or addr in tables:
                    raise ValueError(f'overlapping code/table at {addr:x}')
                covered.add(addr)
            branch = ins.group(capstone.CS_GRP_JUMP) or ins.mnemonic.startswith('loop')
            ends = branch or ins.group(capstone.CS_GRP_RET)
            edges = {}
            if branch:
                op = ins.operands[0]
                if op.type == x86.X86_OP_IMM:
                    if pc+ins.imm_offset in image.refs:
                        raise ValueError(f'unsupported relocated branch at {pc:x}')
                    edges['jump' if ins.mnemonic == 'jmp' else 'taken'] = op.imm & 0xffffffff
                    if ins.mnemonic != 'jmp':
                        edges['fall'] = after
                else:
                    table = image.refs.get(pc+ins.disp_offset)
                    if table not in image.tables:
                        raise ValueError(f'unknown indirect jump at {pc:x}')
                    self.switches[pc] = table
                    edges = dict(enumerate(image.tables[table]))
                leaders.update(edges.values())
                todo.extend(edges.values())
            elif not ends:
                todo.append(after)
            token, unknown = signature(ins, image, branch, pc in self.switches)
            seen[pc] = (after, ends, edges, token, unknown)

        self.blocks = {}
        self.dispatch = None
        if self.switches:
            largest = max(len(image.tables[p]) for p in self.switches.values())
            mains = [pc for pc, p in self.switches.items() if len(image.tables[p]) == largest]
            if len(mains) != 1:
                raise ValueError('ambiguous primary switch')
            self.dispatch = mains[0]
        self.cases = {}
        for start in sorted(leaders):
            pc = start
            addresses, tokens, missing = [], [], 0
            while True:
                addresses.append(pc)
                after, ends, edges, tok, unknown = seen[pc]
                tokens.append(tok)
                missing += unknown
                if ends:
                    if pc == self.dispatch:
                        edges = self.cases = {i+first: v for i, v in edges.items()}
                        self.dispatch_block = start
                    break
                if after in leaders:
                    edges = {'next': after}
                    break
                pc = after
            self.blocks[start] = Block(image.read(start, after-start), tuple(tokens), edges,
                                       tuple(addresses), missing)
        self.owners = defaultdict(set)
        for label, root in self.cases.items():
            queue = [root]
            while queue:
                a = queue.pop()
                if label in self.owners[a]:
                    continue
                self.owners[a].add(label)
                if a != self.dispatch_block:
                    queue.extend(self.blocks[a].edges.values())


def align(left, right):
    """Walk both graphs from entry and labeled cases. A contradictory join has no unique partner."""
    pairs = {(left.image.start, right.image.start)}
    pairs.update((left.cases[i], right.cases[i]) for i in left.cases.keys() & right.cases.keys())
    queue = deque(pairs)
    forward, reverse = defaultdict(set), defaultdict(set)
    roots = set(left.cases.values()), set(right.cases.values())
    def labels(g):
        labels = defaultdict(set)
        for i, t in g.cases.items():
            labels[t].add(i)
        return labels
    ol, cl = labels(left), labels(right)
    while queue:
        a, b = queue.popleft()
        forward[a].add(b)
        reverse[b].add(a)
        u, v = left.blocks[a].edges, right.blocks[b].edges
        if len(pairs) > 20*(len(left.blocks)+len(right.blocks)):
            raise ValueError('divergent graphs, too many ambiguous paths')
        if a == getattr(left, 'dispatch_block', None) or b == getattr(right, 'dispatch_block', None):
            continue  # cases seeded separately, never walk a shifted top-level table
        if (a in roots[0] or b in roots[1]) and ol[a] != cl[b]:
            continue  # e.g. many unwritten cases sharing a default handler
        for edge in u.keys() & v.keys():
            nxt = u[edge], v[edge]
            if nxt not in pairs:
                pairs.add(nxt)
                queue.append(nxt)
    unique = {a: b for a, b in pairs if len(forward[a]) == len(reverse[b]) == 1 and ol[a] == cl[b]}
    return unique, forward


def shape(block):
    """Secondary signal only. Discard addresses, EBP homes and branch width, retain registers."""
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    out = []
    for raw, fields in block.tokens:
        _, _, mnemonic, operands = next(md.disasm_lite(raw, 0))
        if mnemonic.startswith(('j', 'loop')) and '[' not in operands:
            operands = ''
        operands = re.sub(r'ebp - (?:0x[0-9a-f]+|[0-9]+)', 'ebp - SLOT', operands)
        out.append((mnemonic, operands, len(fields)))
    return out


def diff(left, right):
    unique, proposed = align(left, right)
    rows = []
    for a, block in left.blocks.items():
        b = unique.get(a)
        row = dict(oracle=a, candidate=b, cases=sorted(left.owners[a]), size=len(block.code))
        if b is None:
            reason = 'ambiguous' if proposed[a] else 'unpaired'
            row['options'] = sorted(proposed[a])
        else:
            other = right.blocks[b]
            row['candidate_size'] = len(other.code)
            if (block.edges.keys() != other.edges.keys() or
                    any(unique.get(dst) != other.edges[k] for k, dst in block.edges.items())):
                reason = 'flow'
            elif block.unknown or other.unknown:
                reason = 'unknown-reference'
            elif block.tokens != other.tokens:
                reason = 'instructions'
            else:
                reason = 'matched'
            row['same_shape'] = reason == 'matched' or (reason != 'flow' and shape(block) == shape(other))
        rows.append(dict(row, result=reason))
    return rows, sorted(right.blocks.keys()-set(unique.values()))


def summary(left, right, previous=None):
    rows, extra = diff(left, right)
    now = {r['oracle'] for r in rows if r['result'] == 'matched'}
    counts = defaultdict(int)
    for r in rows:
        counts[r['result']] += 1
    data = dict(diagnostic_only=True, oracle_blocks=len(rows), candidate_blocks=len(right.blocks),
                matched=len(now), unmatched=len(rows)-len(now), reasons=dict(counts),
                same_shape=sum(r.get('same_shape', False) for r in rows),
                extra_or_ambiguous=len(extra))
    if previous is not None:
        before = {r['oracle'] for r in diff(left, previous)[0] if r['result'] == 'matched'}
        data.update(gained=sorted(now-before), lost=sorted(before-now))
    return dict(summary=data, blocks=rows, extra_or_ambiguous=extra,
                oracle_cases=left.cases, candidate_cases=right.cases)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('va', type=lambda s: int(s, 16))
    parser.add_argument('obj', type=Path)
    parser.add_argument('--tu', required=True, help='e.g. src/main/state_scale.c')
    parser.add_argument('--public', required=True, help='exact OMF name including decoration')
    parser.add_argument('--first', type=int, help='lowest oracle switch case')
    parser.add_argument('--candidate-first', type=int, help='lowest candidate case, applies to both objects')
    parser.add_argument('--previous', type=Path)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    img = pe.load()
    funcs = funcmap.inventory(img)
    db = symbols.bindings(img, funcs)
    first = int(args.va == 0x440bc8) if args.first is None else args.first
    left = Graph(oracle(img, args.va, funcs[args.va]), first)

    def read(path):
        mod = compare.object_module(path)
        ctx = compare.Comparison(mod, img, funcs, db, {args.public: args.va}, args.tu)
        return Graph(candidate(mod, args.public, ctx),
                     first if args.candidate_first is None else args.candidate_first)

    result = summary(left, read(args.obj), read(args.previous) if args.previous else None)
    if args.json:
        args.json.write_text(json.dumps(result, indent=1)+'\n')
    print(json.dumps({k: len(v) if isinstance(v, list) else v for k, v in result['summary'].items()}))


if __name__ == '__main__':
    main()
