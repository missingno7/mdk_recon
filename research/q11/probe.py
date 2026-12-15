"""Run from repo root with python -B."""
from pathlib import Path
import sys, os, json, shutil, hashlib, subprocess, csv
from contextlib import contextmanager
sys.path.insert(0,'tools')
import cc,compare,wcctrace as wt
from wcctrace import trace
R=Path('research/q11')
B=Path('build/r6q11').resolve()
C=Path('candidates/r6q11')
setup='share/setupob.c'
alcmd='main/tr_alcmd.c'
cursor=C/'setupob.c'
def cwd(n,letter='q'):
    d=B/(letter*(n-len(str(B))-1))
    assert n==len(str(d))
    d.mkdir(exist_ok=True,parents=True)
    return d
def sha(data):
    return hashlib.sha256(data).hexdigest()
def save(p,data):
    p.write_text(json.dumps(data,indent=1)+'\n')
def text(mod):
    return bytes(next(s for s in mod.segments if s and s.name=='_TEXT').data)
def command(d,rel=setup,src=cursor,profile='base',temp=B,fo='unit.obj',flags=(),extra=None,inc=None):
    item=cc.profile(profile)
    ent,base=cc.install('wc110') if not hasattr(command,'install') else command.install
    command.install=ent,base
    inc=inc or [Path('src',rel).resolve().parent,*(base / p for p in ent['include']),Path('src/include').resolve()]
    env=dict(SYSTEMROOT=os.environ.get('SYSTEMROOT',r'C:\Windows'),WATCOM=str(base),
             INCLUDE=';'.join(map(str,inc)),PATH=str(base/'BINNT'),TMP=str(temp),TEMP=str(temp))
    if extra:env.update(extra)
    dest=d/rel
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,dest)
    return [str(base/ent['tools']['wcc386']),*item['flags'],*flags,rel.replace('/','\\'),'-fo='+fo],env
@contextmanager
def directory(n):
    from types import SimpleNamespace
    @contextmanager
    def td(**_):
        yield cwd(n)
    old=cc.tempfile
    cc.tempfile=SimpleNamespace(TemporaryDirectory=td)
    try:yield
    finally:cc.tempfile=old
def reg(n):
    with directory(n):
        meta,events=wt.collect(cursor,setup,'setup_one_ob_',B,['sort','reg','rover','cost','weight','sched'])
    val=wt.replay(events)
    print(n,meta['publics'],val)
    (B/f'reg{n}.json').write_text(json.dumps(events))
    shutil.copyfile(B/'plain.obj',B/f'reg{n}.obj')
    save(R/f'reg{n}.json',dict(meta=meta,validation=val))
if __name__=='__main__':
    for n in [40,42]:reg(n)
