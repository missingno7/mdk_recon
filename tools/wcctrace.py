"""Observe a pinned Watcom 11.0 C compiler, then replay allocation with regalloc1.

Run under 64-bit Windows Python. Debug only fresh scratch copies of the
compiler. Hardware execution breakpoints, no writes to the compiler image.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

import cc
import gate
import semdiff
import symbols
from common import ROOT, scratch

sys.path.insert(0, str(ROOT/'research'))
from regalloc1 import model
from stackslots import trace

REGS = dict(zip([0x1000003, 0x80000c0, 0x4000030, 0x200000c, 0x10000100, 0x20000200,
                 1024, 2048, 3, 192, 48, 12, 256, 512, 2, 1, 128, 64, 32, 16, 8, 4, 0],
                'eax edx ecx ebx esi edi ebp esp ax dx cx bx si di al ah dl dh cl ch bl bh none'.split()))


def reg(r):
    return REGS.get(r, hex(r))


def watch(mode, target):
    base = model.observer(mode)

    class Watch(base):
        def source_name(self, h):
            # SymGet (18580), SymAccess (183e8), resident segment (9930).
            # A symbol handle is a 16-bit index. Never page in a disk buffer.
            if not h or h >= 65536:
                return None
            try:
                if h == self.u(self.base+0x9c836) & 65535:
                    entry = self.base+0x9b630
                elif h < self.u(self.base+0x9c7f4):
                    entry = self.u(self.u(self.base+0x9c7f0)+4*h)
                else:
                    segment = self.base+0x9a110+8*(h//400)
                    if not self.u(segment+4) & 4:
                        return None
                    entry = self.u(segment)+1024*(h//25 % 16)+40*(h % 25)
                name = self.read(self.u(entry), 96).split(b'\0', 1)[0]
                if re.fullmatch(rb'[A-Za-z_]\w{0,94}', name):
                    return name.decode('ascii')
            except OSError:
                return None

        def run(self, cmd, cwd, env, **kwargs):
            origin = Path(cmd[0]).parent
            for name, sha in [('wcc386.exe', trace.EXE), ('wccd386.dll', trace.DLL)]:
                copied = Path(cwd)/name
                shutil.copyfile(origin/name, copied)
                if trace.digest(copied) != sha:
                    raise ValueError('copy mismatch')
            # Both traced and plain builds run in the same private cc directory.
            cmd = [str(Path(cwd)/'wcc386.exe'), *cmd[1:]]
            return super().run(cmd, cwd, env, **kwargs)

        def hit(self, c):
            pc = c.Eip-self.base
            if target is not None and len(self.rows) != target and pc not in (0x6dd82, 0x555e4, 0x5562e):
                return
            super().hit(c)
            if mode == 'reg' and pc == 0x70915:
                p = c.Edi
                name = self.u(p+8)
                first, last = self.u(p+56), self.u(p+60)
                self.current.update(id=p, first=self.u(first+56), last=self.u(last+56),
                                    line=self.u(first+62) & 65535, end_line=self.u(last+62) & 65535,
                                    symbol=self.u(name+20) if self.u(name+4) & 255 == 2 else None)
                self.current['source'] = self.source_name(self.current['symbol'])
            elif mode == 'rover' and pc == 0x7dfd0:
                choices = self.part[-1]['choices']
                if 0 in choices:
                    del choices[choices.index(0):]
    return Watch


def collect(src, rel, name, folder, modes):
    # trace.observe owns the checked cc.compile_one invocation, WOW64 event
    # loop, timeout/child cleanup and same-path byte-for-byte OMF control.
    original = trace.Trace
    out = {}
    meta = {}
    target = None
    try:
        for mode in modes:
            trace.Trace = original
            trace.Trace = watch(mode, target)
            data = trace.observe(src, folder, rel)
            code = model.disassembly(folder/'plain.obj')
            names = [n for o, n in data['publics']]
            if name not in names or len(names) != len(data['passes']):
                raise ValueError(f'cannot join {mode} passes to {names}')
            if target is None:
                target = names.index(name)
                meta = {k: v for k, v in data.items() if k != 'passes'}
                meta['controls'] = {}
                baseline = code
            elif any(data[k] != meta[k] for k in ('sha256', 'publics')) or baseline != code:
                raise ValueError('inconsistent compiler runs')
            meta['controls'][mode] = data['omf']
            out[mode] = data['passes'][target]['events']
    finally:
        trace.Trace = original
    return meta, out


def replay(events):
    leaves, rover = events['reg'], events['rover']
    saved = {c['saved'] for c in events['cost'] if isinstance(c, dict)}
    if len(saved) > 1:
        raise ValueError('inconsistent save masks')
    for leaf in leaves:
        leaf['saved'] = next(iter(saved), 0)
    inputs = [{k: v for k, v in leaf.items()
               if k not in ('actual','given','exclude','predicted','eligible','top')}
              for leaf in leaves]
    requests = [dict(choices=r['choices'], exclude=r['exclude']) for r in rover]
    predicted = model.predict(dict(leaves=inputs, rover=requests))
    for leaf, (_, winner) in zip(leaves, predicted['registers'], strict=True):
        leaf['predicted'] = winner
        leaf['eligible'] = [r for r in leaf['choices']
                            if not r & leaf['exclude'] and str(r) not in leaf['greed']]
        leaf['top'] = [r for r in leaf['eligible'] if winner and
                       model.affinity(leaf,r) == model.affinity(leaf,winner)]
    cursors, starts = {}, []
    for r, winner in zip(rover, predicted['scratch'], strict=True):
        key = tuple(r['choices'])
        starts.append((cursors.get(key, 0), r['index']))
        if winner:
            cursors[key] = key.index(winner)
        r['predicted'] = winner
        r['next'] = r['choices'].index(r['actual']) if r['actual'] else r['index']
    def score(pairs):
        items = [a == b for a, b in pairs]
        return [sum(items), len(items)]
    result = dict(colours=score((r['predicted'], r['actual']) for r in leaves),
                  interference=score((model.interference(r) | r['reserved'], r['exclude']) for r in leaves),
                  scratch=score((r['predicted'], r['actual']) for r in rover),
                  rotation=score(starts))
    if 'weight' in events:
        groups = [s for s in events['sort'] if isinstance(s, dict)]
        ranks, priorities = [], []
        for before, group in zip(model.priorities(events['weight']), groups, strict=True):
            for x, y in zip(before, group['before'], strict=True):
                if x['name'] != y['name']:
                    raise ValueError('priority run alignment failed')
                x['id'] = y['id']
                priorities.append((x['savings'], y['savings']))
            ranks.append(([v['id'] for v in model.rank(before)], group['actual']))
        result.update(savings=score(priorities), orders=score(ranks))
    if 'sched' in events:
        result['scheduler'] = score((model.schedule(s['ready']), s['actual'])
                                    for b in events['sched'] for s in b)
    return result


def annotate(anchor, events):
    """Keep ambiguous inverse mappings explicit, even when only one name matches."""
    if not anchor or anchor['kind'] != 'register':
        return anchor
    old, new = (next(k for k, v in REGS.items() if v == anchor[key]) for key in ('old','new'))
    candidates = ((i,r) for i,r in enumerate(events['reg'])
                  if r['actual'] == old and new in r['choices'])
    for desc, (index, leaf) in zip(anchor['leaves'], candidates, strict=True):
        desc.update(decision=index, id=leaf['id'], source=leaf['source'])
        if desc['busy']:
            reason = 'excluded'
        elif new not in leaf['eligible']:
            reason = 'greed'
        elif new not in leaf['top']:
            reason = 'affinity'
        elif (leaf['given'] & old) == old and (leaf['given'] & new) != new:
            reason = 'reuse'
        else:
            reason = 'order'
        desc['reason'] = reason
    return anchor


def capture(src, function, tu=None, full=False):
    if not tu and src.resolve().is_relative_to(ROOT/'src'):
        tu = src.resolve().relative_to(ROOT).as_posix()
    if cc.default_profile(tu or '') != 'base':
        raise ValueError('only the base profile is supported')
    rel = tu.removeprefix('src/') if tu else src.name
    modes = ['sort','reg','rover','cost'] + (['weight','sched'] if full else [])
    with tempfile.TemporaryDirectory(dir=scratch()) as work:
        meta, events = collect(src, rel, function, Path(work), modes)
    result = dict(function=function, tu=tu, meta=meta, events=events,
                  validation=replay(events), anchor=None)
    if tu:
        state = symbols.ledger()
        rows, stamp = semdiff.rebuild(src, tu, state, gate.context(state))
        r = next(x for x in rows if x['name'] == function)
        result.update(status=r['status'], size=r['size'], va=r['va'])
        if stamp['source_sha256'] != meta['sha256']:
            raise ValueError('source changed')
        if 'want' in r:
            d = dict(r, **r.get('diagnostic', {}))
            skip = r['va'] - r['diff_base']
            anchor = model.trace_first(dict(got=d['got'][skip:], want=d['want'][skip:],
                unknown=[i-skip for i in d['unknown']]), events['reg'], events['rover'])
            result['anchor'] = annotate(anchor, events)
    return result


def display(data):
    print(data['function'], data.get('status', 'control'), data['validation'])
    for i, leaf in enumerate(data['events']['reg']):
        candidates = ' '.join(reg(r)+('!' if r & leaf['exclude'] else 'X' if str(r) in leaf['greed']
                              else f"={model.affinity(leaf,r)}") for r in leaf['choices'])
        print(f"{i:3} {leaf['id']:08x} {leaf['name']} {leaf['source'] or '-'} IR {leaf['first']}..{leaf['last']} "
              f"save {leaf['savings']} given {leaf['given']:08x} [{candidates}] "
              f"-> {reg(leaf['actual'])} model {reg(leaf['predicted'])}")
    for i, r in enumerate(data['events']['rover']):
        print(f"scratch {i} IR {r['ins']} {r['operands']} start {r['index']} "
              f"{list(map(reg, r['choices']))} exclude {r['exclude']:08x} "
              f"-> {reg(r['actual'])} next {r['next']} model {reg(r['predicted'])}")
    print('First aligned difference (possible owners)', json.dumps(data['anchor']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('src', type=Path)
    parser.add_argument('function', help='exact decorated OMF public')
    parser.add_argument('--tu', help='canonical src/... path for a variant')
    parser.add_argument('--out', type=Path)
    parser.add_argument('--full', action='store_true', help='replay savings, order and scheduler too')
    parser.add_argument('--scratch', default='build/wt1')
    args = parser.parse_args()
    os.environ['MDK_SCRATCH'] = args.scratch
    data = capture(args.src, args.function, args.tu, args.full)
    if args.out:
        args.out.write_text(json.dumps(data, separators=(',', ':'))+'\n')
    display(data)
