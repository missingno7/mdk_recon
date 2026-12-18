"""A blind start for an open function: the unit without its body, the original code, and a try that counts.

  python tools/blind.py make VA LANE [--tries 30] [--draft]   writes build/blind/LANE/VA/, the folder of one worker
                                                       (--draft adds the present body, for a worker told to simplify it first)
  python tools/blind.py asm                             in that folder: the original instructions with the names they refer to
  python tools/blind.py try BODY.c                      in that folder: compile the body in its unit, score it, count the try
  python tools/blind.py left                            in that folder: tries left
  python tools/blind.py audit LANE [--sessions DIR]     paths that the workers of LANE named outside their folder

Measured on past fixes in ai_decomp (docs/research.md, "Start over or go on"): after many rounds on a function, a model that never sees
the earlier body matches about twice as often as one that goes on from it. Here the earlier body exists in src/, in git and in
build/best, so the folder holds a copy of src/ in which this body is empty, and the audit reads the worker's commands afterwards.
A result whose audit names a forbidden path is void. Every scored text is kept in attempts.jsonl with its score. Diagnostic only:
nothing here accepts a match.
"""
import argparse
import collections
import datetime
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
FORBID = re.compile(r'(?i)(?<![\w/\\])(?:src[/\\]|build[/\\](?!blind)|candidates|research[/\\]|recovery\.json|docs[/\\]|\.git\b|git\s+(?:log|show|diff|blame|grep|cat-file|archive)|packet\.py|best_bodies|attempts\.jsonl\.)')


def task():
    p = Path('task.json')
    if not p.exists():
        raise SystemExit('run this from the folder that blind.py make wrote')
    return json.loads(p.read_text('utf-8'))


def unit(tu, path, name, va):
    os.chdir(ROOT)
    import bsearch as B
    B.start((tu, str(path), name, va))
    return B


def sym_listing(u, code, refs):
    """Instructions of code (relocation fields zero) with names for fields that refer to something."""
    import capstone
    import bisect
    names = {}
    for n, v in u.names.items():
        names.setdefault(v, n.strip('_'))
    order = sorted(names)

    def name(v):
        if v is None:
            return '?'
        if isinstance(v, bytes):
            return 'const:'+v[:8].hex()
        if u.va <= v < u.va+u.size:
            return f'+{v-u.va:x}'
        i = bisect.bisect(order, v)-1
        if i >= 0 and 0 <= v-order[i] < 0x400:
            return names[order[i]]+(f'+{v-order[i]:x}' if v > order[i] else '')
        return f'{v:x}'
    out = []
    for i in capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32).disasm(code, u.va):
        off = i.address-u.va
        fields = [k for k in range(off, off+i.size) if k in refs]
        t = f'{i.mnemonic} {i.op_str}'.strip()
        t = re.sub(r'(dword|qword|word|byte) ptr ', lambda k: k[1][0]+' ', t)
        if fields:
            t += '   ; '+', '.join(name(refs[k]) for k in fields)
        out.append((off, i.mnemonic, t))
    return out


def facts(rows):
    """Calls, referenced names and immediate constants, as a multiset."""
    c = collections.Counter()
    for _, m, t in rows:
        if ';' in t:
            for n in t.split(';', 1)[1].split(','):
                c[('call ' if m == 'call' else 'ref ')+n.strip()] += 1
        for k in re.findall(r'(?<![\w+\-\[])(0x[0-9a-f]+|\d+)(?![\w\]])', t.split(';')[0]):
            if m not in ('call', 'jmp') and not m.startswith('j') and int(k, 0) > 8:
                c['const '+k] += 1
    return c


def strip_private(text, body):
    """Remove macros that only this body uses: an earlier draft wrote them, so they are part of the draft."""
    gone = []
    for m in list(re.finditer(r'(?m)^[ \t]*#[ \t]*define[ \t]+(\w+)(?:.*\\\n)*.*\n?', text)):
        n = m[1]
        if re.search(r'\b'+n+r'\b', body) and not re.search(r'\b'+n+r'\b', text.replace(m[0], '')):
            gone.append(n)
    for n in gone:
        text = re.sub(r'(?m)^[ \t]*#[ \t]*define[ \t]+'+n+r'\b(?:.*\\\n)*.*\n?', '', text)
    return text, gone


def make(a):
    va = f'{int(a.va, 16):08x}'
    os.chdir(ROOT)
    tu, name = a.tu, a.name
    if not (tu and name):
        e = next((r for r in json.loads(Path('build/best/index.json').read_text()) if r['va'] == va), None)
        if not e:
            raise SystemExit('give --tu and --name: the function is not in build/best/index.json')
        tu, name = e['tu'], e['name']
    B = unit(tu, ROOT/tu, name, int(va, 16))
    u = B.UNIT
    out = ROOT/'build/blind'/a.lane/va
    if out.exists():
        raise SystemExit(f'{out} exists')
    (out/'tree').mkdir(parents=True)
    private = []
    for p in sorted((ROOT/'src').rglob('*')):
        if p.is_file() and p.suffix.lower() in ('.c', '.h', '.asm', '.inc'):
            q = out/'tree'/p.relative_to(ROOT)
            q.parent.mkdir(parents=True, exist_ok=True)
            if p.resolve() == u.path:
                body = u.src[u.h+len(u.head):u.b]
                text = u.src[:u.h]+u.head+'{\n    /* the body of this function is what you write */\n}'+u.src[u.b:]
                text, private = strip_private(text, body)
                q.write_text(text, 'latin1', newline='\n')
            else:
                shutil.copyfile(p, q)
    lines = body.count('\n')
    import packet
    ps1 = packet.ps1(u.name)
    code = packet.code(u)
    head = u.head.strip()
    (out/'original.txt').write_text(
        f'{va} {u.name} in {tu}, {u.size} bytes, {len(code)} instructions\n{head}\n\n'
        + (f'PS1 version of this function (names and types are original, the PS1 body may differ):\n{ps1}\n\n' if ps1 else '')
        + 'Original code (d/q/w/b = operand size; +N = offset inside this function)\n'+'\n'.join(code)+'\n', 'utf-8')
    (out/'task.json').write_text(json.dumps(dict(va=va, tu=tu, name=u.name, head=head, tries=a.tries, line_sensitive='__LINE__' in u.src,
                                                 body_lines=lines, private_macros_removed=len(private), made=datetime.datetime.now().isoformat(timespec='seconds')), indent=1), 'utf-8')
    (out/'attempts.jsonl').write_text('', 'utf-8')
    if a.draft:
        macros = [m[0] for m in re.finditer(r'(?m)^[ \t]*#[ \t]*define[ \t]+(\w+)(?:.*\\\n)*.*\n?', u.src) if m[1] in private]
        (out/'draft.txt').write_text(''.join(macros)+('\n' if macros else '')+head+'\n'+body+'\n', 'latin1', newline='\n')
    print(out)


def splice(t, text):
    text = text.replace('\r\n', '\n').strip()
    if not (text.startswith('{') and text.endswith('}')):
        raise SystemExit('the file must hold only the body, from { to }')
    path = ROOT/t['tu']
    src = path.read_bytes().decode('latin1').replace('\r\n', '\n')
    if t['line_sensitive']:
        n = text.count('\n')
        if n > t['body_lines']:
            raise SystemExit(f'this file passes __LINE__: the body may have at most {t["body_lines"]+1} lines, yours has {n+1}')
        text = text[:-1].rstrip(' \t')+'\n'*(t['body_lines']-n)+'}' if n < t['body_lines'] else text
    return text, src


def attempt(a, count=True):
    t = task()
    here = Path.cwd()
    log = here/'attempts.jsonl'
    done = [json.loads(x) for x in log.read_text('utf-8').splitlines() if x.strip()]
    used = sum(1 for x in done if x.get('score') is not None)
    if count and used >= t['tries']:
        raise SystemExit(f'all {t["tries"]} tries are used')
    text, src = splice(t, Path(a.body).read_text('latin1'))
    tmp = ROOT/'build/blind/.tmp'/here.name
    tmp.mkdir(parents=True, exist_ok=True)
    full = tmp/Path(t['tu']).name
    os.chdir(ROOT)
    import bsearch as B
    u = B.Unit(t['tu'], ROOT/t['tu'], t['name'], int(t['va'], 16))
    full.write_text(src[:u.h]+u.head+text+src[u.b:], 'latin1', newline='\n')
    B = unit(t['tu'], full, t['name'], int(t['va'], 16))
    u = B.UNIT
    r = B.compile_batch([text], code=True).get(0)
    os.chdir(here)
    if not r:
        print('does not compile in its unit (not counted). Check names and types against tree/.')
        with log.open('a', encoding='utf-8') as fh:
            fh.write(json.dumps(dict(at=datetime.datetime.now().isoformat(timespec='seconds'), score=None, text=text))+'\n')
        return
    key = r[0]
    got, refs = B.CODE[key], dict(B.NAMES.get(key, ()))
    want = sym_listing(u, u.want, u.goal)
    have = sym_listing(u, got, refs)
    fw, fh_ = facts(want), facts(have)
    with log.open('a', encoding='utf-8') as fh:
        fh.write(json.dumps(dict(at=datetime.datetime.now().isoformat(timespec='seconds'), score=r[2], bytes=r[3], size=r[1], text=text))+'\n')
    exact = r[2] == 0
    print(f'{"EXACT" if exact else "score "+str(r[2])}: differing bytes {r[3]}, size {r[1]}/{u.size}, try {used+1} of {t["tries"]}'
          + ('  (score 0 is exact with references checked; the project gate still has to prove it)' if exact else ''))
    miss, extra = fw-fh_, fh_-fw
    if miss or extra:
        print('facts that differ (calls, names, constants): only in the original: '+', '.join(f'{k} x{v}' for k, v in sorted(miss.items()))[:900]
              + ' | only in yours: '+', '.join(f'{k} x{v}' for k, v in sorted(extra.items()))[:900])
    if not exact:
        import difflib
        a_, b_ = [x[2] for x in want], [x[2] for x in have]
        shown = 0
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a_, b_, autojunk=False).get_opcodes():
            if op == 'equal':
                continue
            print(f'-- original +{want[i1][0]:x} .. | yours')
            for k in range(max(i2-i1, j2-j1)):
                print(f'  {a_[i1+k] if i1+k < i2 else "":48} | {b_[j1+k] if j1+k < j2 else ""}')
                shown += 1
            if shown > a.lines:
                print('... more differences')
                break


def left(_):
    t = task()
    done = [json.loads(x) for x in Path('attempts.jsonl').read_text('utf-8').splitlines() if x.strip()]
    used = sum(1 for x in done if x.get('score') is not None)
    best = min((x['score'] for x in done if x.get('score') is not None), default=None)
    print(f'{t["tries"]-used} of {t["tries"]} tries left; best score {best}')


def asm(_):
    print(Path('original.txt').read_text('utf-8'))


def audit(a):
    lane = ROOT/'build/blind'/a.lane
    sessions = Path(a.sessions or Path.home()/'.codex/sessions')
    folders = {p.parent.resolve().as_posix().lower() for p in lane.glob('*/task.json')}
    bad, seen = collections.defaultdict(list), 0
    for f in sessions.rglob('rollout-*.jsonl'):
        if f.stat().st_mtime < lane.stat().st_ctime:
            continue
        text = f.read_text('utf-8', 'replace')
        mine = [d for d in folders if d in text.replace('\\\\', '/').replace('\\', '/').lower()]
        if not mine:
            continue
        seen += 1
        calls = 0
        for line in text.splitlines():
            try:
                x = json.loads(line)
            except ValueError:
                continue
            p = x.get('payload') or {}
            if p.get('type') not in ('function_call', 'local_shell_call', 'custom_tool_call'):
                continue
            cmd = json.dumps(p.get('arguments') or p.get('action') or p.get('input') or '')
            calls += 1
            for m in FORBID.finditer(cmd.replace('\\\\', '/').replace('/tree/src', '/tree/SRC')):
                bad[f.name].append(cmd[max(0, m.start()-80):m.end()+80])
    for k, v in bad.items():
        print(k, len(v))
        for x in v[:5]:
            print('   ', x)
    print(f'{seen} sessions read', 'clean' if not bad else 'VOID: forbidden paths named')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    m = sub.add_parser('make')
    m.add_argument('va')
    m.add_argument('lane')
    m.add_argument('--tries', type=int, default=30)
    m.add_argument('--tu')
    m.add_argument('--name')
    m.add_argument('--draft', action='store_true', help='also write draft.txt: the present body and its private macros (the simplify start)')
    t = sub.add_parser('try')
    t.add_argument('body')
    t.add_argument('--lines', type=int, default=60)
    sub.add_parser('left')
    sub.add_parser('asm')
    d = sub.add_parser('audit')
    d.add_argument('lane')
    d.add_argument('--sessions')
    a = ap.parse_args()
    dict(make=make, try_=None, left=left, asm=asm, audit=audit).get(a.cmd, attempt)(a)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
