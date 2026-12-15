"""Create the review diff and test it in a copy of tools only. No copy of src or config."""
from pathlib import Path
import difflib,shutil,sys,os,json
B=Path('build/r6q11').resolve()
R=Path('research/q11')
tools=B/'tools'
tools.mkdir(parents=True,exist_ok=True)
for path in Path('tools').glob('*.py'):
    shutil.copyfile(path,tools/path.name)
def edit(file,old,new):
    p=tools/file
    s=p.read_text(encoding='utf-8')
    assert s.count(old)==1,old
    p.write_text(s.replace(old,new),encoding='utf-8')
edit('common.py','Path(__file__).resolve().parent.parent','Path(__file__).resolve().parents[3]')
edit('common.py','INFRA = BUILD / "infra"','INFRA = BUILD / "r6q11"')
edit('idata.py','BUILD_DIR = BUILD / "idata1"','BUILD_DIR = BUILD / "r6q11"')
edit('cc.py','    work = scratch() / "cc"', '''    # Q11. The WC11 backend allocates absolute source paths before codegen.
    # Keep compiler-private paths independent of the output scratch directory.
    pinned = (inst or prof["install"]) == "wc110" and tool == "wcc386"
    work = scratch(INFRA if pinned else None) / "cc"''')
edit('cc.py','        td = Path(td)','''        td = Path(td)
        if pinned and (len(str(td)) != 42 or not str(td).isascii()):
            raise ValueError("Q11 requires a 42-byte ASCII compiler cwd. Check checkout path and temp naming.")''')
name='tools/cc.py'
(R/'cc.diff').write_bytes(''.join(difflib.unified_diff(Path(name).read_bytes().decode().splitlines(True),
        (tools/'cc.py').read_bytes().decode().splitlines(True),'a/'+name,'b/'+name)).encode())
if '--verify' in sys.argv:
    sys.path.insert(0,str(tools))
    os.environ['MDK_SCRATCH']=str(B/'nest')
    import verify,common
    assert Path(verify.__file__).parent==tools and common.ROOT==Path.cwd()
    state,_,funcs,strict,norm,cov=verify.replay()
    rows={f'{v:08x}':[strict.rows[v][0],funcs[v]['size']] for v in sorted(strict)}
    ref=json.loads((R/'canonical.json').read_text())
    assert rows==ref['rows']
    report=dict(tus=len(state['tus']),strict=len(strict),size=sum(funcs[v]['size'] for v in strict),normalized=len(norm),
        ledger=strict.audit['ledger_sha256'],catalog=strict.audit['catalog_sha256'],certificates=cov['certificates'],
        same_rows=True,scratch=str(common.scratch()),private=str(common.INFRA/'cc'),patch=common.sha256_file(R/'cc.diff'))
    print(report)
    (R/'pinned.json').write_text(json.dumps(report,indent=1)+'\n')
