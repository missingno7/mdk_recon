import sys, subprocess, pathlib, json
p=pathlib.Path('build/z1')
p.mkdir(exist_ok=True,parents=True)
for t in dict.fromkeys(l.split()[2] for l in pathlib.Path('research/strict5/zero_targets.txt').read_text().splitlines()):
 src=next(pathlib.Path('src').glob('*/'+t+'.c')).as_posix()
 for scope in (False,True):
  args=[sys.executable,'-B','tools/try.py',src,'--find','--json','--scratch','build/z1']+(['--tu',src,'--segments'] if scope else [])
  r=subprocess.run(args,capture_output=True)
  name=t+('_tu' if scope else '')
  if not json.loads(r.stdout)['rows']:raise RuntimeError(r.stderr)
  (p/(name+'.json')).write_bytes(r.stdout)
  print(name,r.returncode,r.stderr[:300],flush=True)
