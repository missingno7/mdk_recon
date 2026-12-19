from pathlib import Path
import sys,subprocess
for name in sys.argv[1:]:
    src=Path('src')/('movie' if name.startswith('mve') else 'main')/(name+'.c')
    copy=Path('candidates/bind1')/(name+'.c')
    out=Path('build/bind1')/(name+'.log')
    with out.open('w') as stream:
        for params in [['tools/keep.py','gate',src,'--file',copy],['tools/promote.py',copy,'--tu',src],['-B','tools/stable.py',src,copy,'--runs','40']]:
            cmd=[sys.executable,*[Path(x).as_posix() if isinstance(x,Path) else x for x in params]]
            print(*cmd,file=stream,flush=True)
            test=subprocess.run(cmd,stdout=stream,stderr=subprocess.STDOUT)
            print('exit',test.returncode,file=stream,flush=True)

    print(out.read_text()[:1400],flush=True)
