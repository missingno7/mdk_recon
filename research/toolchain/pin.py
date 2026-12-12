"""Describe the local tools used, or verify an existing proposal."""
from run import *
import capstone
def load(name):return json.loads((out/name).read_text())
def manifest():
    installs={}
    for v,r in roots.items():
        names=['binnt/wcc386.exe','binnt/wpp386.exe','binnt/wccd386.dll','binnt/wppd386.dll',
               'binnt/wlink.exe','binnt/wlink.dll','binnt/wlink.lnk','binnt/wasm.exe','binb/wlsystem.lnk',
               'binw/wlsystem.lnk','binb/wcc386.exe','binb/wpp386.exe','binw/wcc386.exe','binw/wpp386.exe',
               'binw/wasm.exe','lib386/nt/nt.lib','lib386/nt/kernel32.lib','lib386/nt/ddraw.lib',
               'lib386/nt/dsound.lib','provenance.txt','readme.txt']
        files={f:sha(r/f) for f in names if (r/f).is_file()}
        for entry in load('libraries.json'):
            if entry['version']==v:
                files[Path(entry['path']).relative_to(r).as_posix().lower()]=entry['sha256']
        installs[v]=dict(root=str(r),sha256=files)
        if v not in ('10.5','11.0/Updates','open1.4'):
            installs[v]['C_banner']=invoke(v,'wcc386',[])[1].splitlines()[0].strip()
    supplement=[tools/'dx5sdk'/s for s in ['lib/ddraw.lib','lib/dinput.lib','lib/dsound.lib','include/ddraw.h','include/dinput.h','include/dsound.h','include/d3d.h']]
    a=load('assembler.json')
    supplement+=[Path(e['path']) for e in a['controls']]+[Path(a['runner']),scratch/'omf.py']
    return dict(status='Research proposal only. Historical executable hashes and flags are not independently proven.',
        candidate=dict(install='11.0',compiler='binnt/wcc386.exe',compiler_pass='binnt/wccd386.dll',
            flags=default.split(),abi='register',packing='leave unset pending layout evidence',scope='framed game code only',
            linker='binnt/wlink.exe',linker_pass='binnt/wlink.dll',link_controls='system nt_win option stack=80000',
            runtime=['lib386/nt/clib3r.lib','lib386/math387r.lib','lib386/nt/emu387.lib'],
            assembler='MDK95 only, sample ties TASM32 4.0/5.0 and MASM 5.10A',
            unproven=['-bm','-zp','explicit -s vs implied','explicit -fp3 vs default','exact import libraries','other module profiles'],
            cwd=str(scratch),environment=env('11.0'),runner='native Win32, stdin closed'),
        oracles={n:v['sha256'] for n,v in load('images.json').items()},
        installs=installs,additional_sha256={str(p):sha(p) for p in supplement},
        analysis_versions=dict(python=sys.version,pefile=pefile.__version__,capstone=capstone.__version__))
def verify():
    m=load('toolchain.json')
    for v,r in m['installs'].items():
        for path,h in r['sha256'].items():assert sha(Path(r['root'])/path)==h,(v,path)
    for path,h in m['additional_sha256'].items():assert sha(Path(path))==h,path
    assert {n:sha(Path('assets/gog')/(n+'.EXE')) for n,*_ in images()}==m['oracles']
    assert m['candidate']['flags']==default.split()
    rows=[json.loads(line) for line in (out/'probes.jsonl').read_text().splitlines()]
    assert len(rows)==len(list(configs()))*10+4
    pin=[r for r in rows if r['version']=='11.0' and r['compiler']=='wcc386' and r['flags']==default and r['probe'] in ranges]
    assert len(pin)==9 and all(r['bytes_equal_with_provisional_bindings'] for r in pin)
    assert sum(r['result']=='STRICT' for r in pin)==4
    assert all(r['equal_headers']==(r['version']=='11.0') for r in load('link.json') if 'version' in r)
    assert all(v['headers']==load('link.json')[0]['headers'] for v in load('images.json').values())
    assert len([r for r in load('counts.json') if r['version']=='11.0' and r['lib']=='clib3r.lib' and r['exact_sites']==166 and r['release_only']==116])==3
    print('Verified',len(rows),'probe records, 9 selected functions, 3 oracles, linker controls and',sum(len(t['sha256']) for t in m['installs'].values())+len(m['additional_sha256']),'file hash entries.')
if __name__=='__main__':
    if '--write' in sys.argv:save('toolchain.json',manifest())
    verify()
