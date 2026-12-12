"""Isolated NT Watcom probes, run from the project root with python -B."""
from pathlib import Path
import os, sys, json, subprocess, hashlib
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import omf
WORK = ROOT/'build/dl'
WORK.mkdir(parents=True, exist_ok=True)
WC = Path('C:/tools/watcom-11.0')
FLAGS = '-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi'.split()
ENV = dict(SYSTEMROOT=os.environ['SYSTEMROOT'], WATCOM=str(WC), TMP=str(WORK), TEMP=str(WORK),
           INCLUDE=';'.join(str(WC/d) for d in ['h','h/nt']), PATH=str(WC/'binnt'))
def run(tool, args):
    p = subprocess.run([str(WC/'binnt'/tool), *args], env=ENV, cwd=WORK, capture_output=True, timeout=60)
    if p.returncode:
        raise RuntimeError((args,p.returncode,p.stdout,p.stderr))
    return (p.stdout+p.stderr).decode('latin1')
def cc(src, flags=(), path='t.c', obj='t.obj'):
    f = WORK/path
    f.parent.mkdir(exist_ok=True,parents=True)
    f.write_bytes(src if isinstance(src,bytes) else src.encode('ascii'))
    out = WORK/obj
    out.unlink(missing_ok=True)
    run('wcc386.exe', [*FLAGS,*flags,str(Path(path)),'-fo='+obj])
    m, = omf.load(out)
    assert not m.unsupported
    return m
def dump(m):
    for i,s in enumerate(m.segments[1:],1):
        if s.size:
            print(s.name,s.align,s.size,bytes(s.data[:180]) if s.name!='_BSS' else '')
            print(' '.join('%s@%s'%(n,o) for n,j,o,l in m.publics if j==i))
def bss(m):
    return [n[1:] for n,j,o,l in m.publics if m.segments[j].name=='_BSS']
def save(name, value):
    (HERE/name).write_text(json.dumps(value,indent=2)+'\n')

