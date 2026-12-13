"""Group full-TU C variants by exact x86 instruction encodings at the oracle VA.

JSON spec: tu, function, optional va, slots (name -> {match, choices}).
Each match marks one unique verbatim source span. Choices map family names
to replacements. Optional markers are two unique instruction regexes
(fullmatch on Capstone text, both excluded). See research/wcctrace1/palette.json.
"""
import argparse
import itertools
import json
import os
from pathlib import Path
import re
import tempfile

import capstone
import gate
import semdiff
import symbols
from common import scratch


def variants(source, slots):
    spans = []
    for key, slot in slots.items():
        marker = slot['match']
        if not marker or source.count(marker) != 1 or not slot['choices']:
            raise ValueError(f'{key}: expected one source match and nonempty choices')
        start = source.index(marker)
        spans.append((start, start+len(marker), key))
    spans.sort()
    if any(a[1] > b[0] for a, b in zip(spans, spans[1:])):
        raise ValueError('overlapping slots')
    for labels in itertools.product(*(slot['choices'] for slot in slots.values())):
        choice = dict(zip(slots, labels))
        text = source
        for start, end, key in reversed(spans):
            text = text[:start] + slots[key]['choices'][choice[key]] + text[end:]
        yield choice, text


def shape(data, base, markers=None, unknown=()):
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    md.skipdata = True
    ins = list(md.disasm(data, base))
    if markers:
        start, stop = markers
        def locate(pattern):
            matches = [i for i, x in enumerate(ins)
                       if re.fullmatch(pattern, (x.mnemonic+' '+x.op_str).strip())]
            if len(matches) != 1:
                raise ValueError(f'{len(matches)} matches for {pattern}')
            return matches[0]
        lo, hi = locate(start), locate(stop)
        if hi <= lo:
            raise ValueError('markers out of order')
        ins = ins[lo+1:hi]
    missing = set(unknown)
    return tuple(' '.join((''.join('??' if x.address-base+i in missing else f'{b:02x}'
                                   for i, b in enumerate(x.bytes)),
                           x.mnemonic, x.op_str)).rstrip() for x in ins)


def collect(spec):
    tu, name = spec['tu'], spec['function']
    src = gate.tu_path(tu)
    source = src.read_text(encoding='latin-1')
    state = symbols.ledger()
    ctx = gate.context(state)
    at = {name: int(spec['va'], 16)} if 'va' in spec else {}
    groups, failures = {}, []
    markers = spec.get('markers')
    original = None
    with tempfile.TemporaryDirectory(dir=scratch()) as work:
        path = Path(work)/src.name
        for choice, text in variants(source, spec['slots']):
            path.write_text(text, encoding='latin-1', newline='\n')
            try:
                rows, _ = semdiff.rebuild(path, tu, state, ctx, at)
                r = next((v for v in rows if v['name'] == name), None)
                if not r or 'want' not in r:
                    raise ValueError('missing public or placement')
                va = r['va']
                if original is None:
                    original = shape(ctx[0].read_va(va, ctx[1][va]['size']), va, markers)
                d = r.get('diagnostic', r)
                skip = va-r['diff_base']
                key = shape(d['got'][skip:], va, markers, (i-skip for i in d['unknown']))
                groups.setdefault(key, []).append(dict(choice=choice, status=r['status']))
            except ValueError as exc:
                failures.append(dict(choice=choice, error=str(exc)))
    if original is None:
        raise ValueError(f'no reference shape: {failures}')
    return dict(function=name, failures=failures, reachable=original in groups,
                groups=[dict(variants=v, instructions=k) for k, v in groups.items() if k != original]
                + [dict(original=True, variants=groups.get(original, []), instructions=original)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('spec', type=Path)
    parser.add_argument('--scratch', default='build/wt1')
    args = parser.parse_args()
    os.environ['MDK_SCRATCH'] = args.scratch
    print(json.dumps(collect(json.loads(args.spec.read_text())), indent=2))
