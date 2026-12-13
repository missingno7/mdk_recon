"""Scan all eligible C extents for operand differences after register renaming.

Uses try.py's gate and show.diff alignment. Offsets and targets are diagnostic,
including those resolved by the comparator on unequal extents. Never scores.
"""
import argparse
import csv
import difflib
import os
import sys
from functools import lru_cache

import capstone as cs
from capstone import x86

import cc
import gate
import show
import symbols
from common import ROOT

COLUMNS = 'va tu name status kind oracle_va candidate_va operand expected actual oracle candidate'.split()


@lru_cache(None)
def placements():
    """Historical addresses only for diagnostics, keyed by TU and current spelling."""
    by_tu = {}
    with (ROOT/'research/evidence1/matrix.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r['section'] == 'unmatched' and r['kind'] == 'function':
                names = by_tu.setdefault(r['tu'], {})
                for n in (r['name'], r['source_identifier']+'_', r['mac_name']+'_'):
                    names[n] = int(r['va'], 16)
    return by_tu


def rebuild(src, tu, state, ctx, at=None):
    entry = state['tus'].get(tu, {})
    profile = entry.get('profile', cc.default_profile(tu))
    mod, stamp = gate.compile_checked(src, tu, profile)
    data = {n: int(v, 16) for n, v in entry.get('data_map', {}).items()}
    cmp = gate.GateComparison(mod, *ctx, at or {}, tu, False, data, 'data_version' not in entry)
    hints = placements().get(tu, {})
    extra = {n: hints[n] for n, va in cmp.placed.items()
             if va is None and n in hints and hints[n] not in cmp.placed.values()}
    if extra:
        cmp = gate.GateComparison(mod, *ctx, {**(at or {}), **extra}, tu, False, data,
                                  'data_version' not in entry)
    rows = list(cmp.reports())
    for r in rows:
        if r['name'] in extra:
            r['diagnostic_address'] = True
        if not r.get('raw'):
            continue
        # try.py leaves unequal extents raw. Resolve fields independently for
        # decoding, retaining the actual gate status, extent and oracle bytes.
        si, lo, _ = cmp.publics[r['name']]
        start = lo - (r['va'] - r['diff_base'])
        d = cmp.evaluate(si, start, lo + r['size'], r['diff_base'], public=lo)
        r['diagnostic'] = {k: d[k] for k in ('got', 'unknown', 'resolved', 'fields')}
    return rows, stamp


def aligned(left, right, base):
    a, b = ([x[0] for x in show.instructions(buf, base)] for buf in (left, right))
    md = cs.Cs(cs.CS_ARCH_X86, cs.CS_MODE_32)
    md.detail = md.skipdata = True
    l, r = (list(md.disasm(buf, base)) for buf in (left, right))
    for tag, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag in ('equal', 'replace'):
            for x, y in zip(l[i:j], r[k:m]):
                if x.id and y.id and x.mnemonic == y.mnemonic:
                    yield x, y


def differences(row, sites=()):
    base = row.get('diff_base', row['va'])
    d = row.get('diagnostic', row)
    unknown, fields = (set(d.get(key, ())) for key in ('unknown', 'fields'))
    skip = row['va'] - base
    for a, b in aligned(row['want'][skip:], d['got'][skip:], row['va']):
        if any(lo <= a.address < hi for lo, hi in row.get('embedded_data', ())):
            continue
        if a.group(cs.CS_GRP_JUMP):
            continue
        for i, (x, y) in enumerate(zip(a.operands, b.operands)):
            if x.type != y.type or x.type not in (x86.X86_OP_MEM, x86.X86_OP_IMM):
                continue
            mem = x.type == x86.X86_OP_MEM
            off = 'disp_offset' if mem else 'imm_offset'
            site = b.address - base + getattr(b, off)
            if getattr(b, off) and site in unknown:
                continue
            va = a.address + getattr(a, off)
            absolute = (getattr(a, off) and va in sites or getattr(b, off) and site in fields)
            if mem:
                expected, actual = x.mem.disp, y.mem.disp
                stack = (x86.X86_REG_ESP, x86.X86_REG_EBP)
                if absolute or not (x.mem.base or x.mem.index or y.mem.base or y.mem.index):
                    kind = 'global'
                elif any(reg in stack for reg in (x.mem.base, x.mem.index, y.mem.base, y.mem.index)):
                    kind = 'stack'
                else:
                    kind = 'field'
            else:
                expected, actual = x.imm, y.imm
                kind = 'call' if a.mnemonic == 'call' else 'global' if absolute else 'immediate'
            if expected != actual:
                yield dict(kind=kind, oracle_va=f'{a.address:08x}', candidate_va=f'{b.address:08x}',
                           operand=i, expected=hex(expected), actual=hex(actual),
                           oracle=a.mnemonic+' '+a.op_str, candidate=b.mnemonic+' '+b.op_str)


def scan():
    state = symbols.ledger()
    ctx = gate.context(state)
    sites = ctx[0].reloc_sites()
    left = {va for va, f in ctx[1].items() if f['kind'] == 'function' and f['eligible']}
    for path in sorted((ROOT/'src').rglob('*.c')):
        tu = path.relative_to(ROOT).as_posix()
        rows, _ = rebuild(path, tu, state, ctx)
        for r in rows:
            va = r['va']
            if va not in left:
                if va is None:
                    print('unplaced', tu, r['name'], file=sys.stderr)
                continue
            left.remove(va)
            if r['status'] == 'STRICT':
                continue
            info = dict(va=f'{va:08x}', tu=tu, name=r['name'], status=r['status'])
            for change in list(differences(r, sites)) or [dict(kind='none')]:
                yield dict(info, **change)
    for va in sorted(left):
        yield dict(va=f'{va:08x}', status='UNRESOLVED', kind='no_candidate')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scratch', default='build/wt1')
    parser.add_argument('-o', '--out', type=argparse.FileType('w', encoding='utf-8'), default=sys.stdout)
    args = parser.parse_args()
    os.environ['MDK_SCRATCH'] = args.scratch
    writer = csv.DictWriter(args.out, COLUMNS, lineterminator='\n')
    writer.writeheader()
    writer.writerows(scan())
