"""Consistency checks for published evidence. Run at repository root with python -I -B."""
import json
from pathlib import Path
import re
import sys
import struct
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from disc import TOAST, CD, sha, OUT
from pef import UPDATE, OEM, demangle, unpack_data, trace, read_pef
from features import readcsv


def csv(name):
    return readcsv(OUT/(name+'.csv'))


def reject(fn,*args):
    try:
        fn(*args)
    except (ValueError, AssertionError, IndexError, struct.error):
        return
    raise AssertionError('malformed input accepted')


def check():
    if not __debug__:
        raise RuntimeError('Assertions required')
    assert unpack_data(b'\x22ab\x42\x01xy\x02',8)==b'abxyxy\0\0'
    reject(unpack_data,b'\x23ab',3)
    reject(unpack_data,b'\x42\x7fxy',8)
    assert demangle('.cb__FPFii_v')[1]=='void (*)(int, int)'
    reject(demangle,'.bad__FP10abc')
    assert sha(TOAST.read_bytes())=='a7de1fac8928d584e5cad7143d7760252e18676981e9afd0946a508fe155b028'
    assert sum(r['type']!='folder' for r in csv('volume'))==120
    for r in csv('volume'):
        if r['extracted_as']:
            for kind,suffix in [('data',''),('resource','.rsrc')]:
                if int(r[kind+'_size']):
                    f = CD/(r['extracted_as']+suffix)
                    assert f.resolve().parent==CD.resolve() and sha(f.read_bytes())==r[kind+'_sha256']
    meta = json.loads((OUT/'pef.json').read_bytes())
    for key,prefix,path in [('update','',UPDATE),('cd','cd_',OEM)]:
        summary,imports,fix,code,data = read_pef(path)
        assert meta[key]['sha256']==summary['sha256']
        assert meta[key]['resource_file_sha256']==sha(Path(str(path)+'.rsrc').read_bytes())
        assert len(fix)==len(csv(prefix+'relocations'))==1797
        assert len(imports)==173
        rows,gaps,types = trace(code)
        # Broader check, ignoring the exact observed language and flags.
        markers = [i for i in range(0,len(code)-18,4) if not any(code[i:i+5])
                   and code[i+6]&32 and code[i+7]&64]
        assert markers==[p+n for p,n,*_ in rows]
        assert len(rows)==len(csv(prefix+'functions'))==889
        assert len(types)==41
        assert len(code)==(sum(n+((len(m)+21)&~3) for p,n,m,*_ in rows)+sum(g[2] for g in gaps))
        assert [r['mangled'] for r in csv(prefix+'functions')]==[r[2] for r in rows]
        assert all(int(r['end_exclusive'],16)==p+n for r,(p,n,*_) in zip(csv(prefix+'tracebacks'),rows,strict=True))
        damaged = bytearray(code)
        struct.pack_into('>I',damaged,markers[0]+12,0xffffffff)
        reject(trace,damaged)
        print(key,len(markers),'tracebacks, code section accounted for, damaged offset rejected')
    assert Counter(r['status'] for r in csv('compare'))=={'equal bytes':885,'different bytes':3}
    assert [r['mangled'] for r in csv('functions')]==[r['mangled'] for r in csv('cd_functions')]
    assert not any(r['type']=='CODE' for r in csv('resources'))
    summary = json.loads((OUT/'summary.json').read_bytes())
    inv = {r['va'] for r in json.loads(Path('config/functions.json').read_bytes())['functions']}
    pairs = csv('pc_names')
    assert len({r['pc_va'] for r in pairs})==len(pairs)==summary['mapped']
    assert Counter(r['confidence'] for r in pairs)==summary['confidence']
    source = {r['addr']:r for r in csv('functions')}
    keys = set()
    for r in pairs:
        va = r['pc_va']
        offset = re.match(r'Mac \+([0-9a-f]{8})',r['evidence'])[1]
        assert offset not in keys and va in inv
        keys.add(offset)
        m = source[offset]
        assert r['mac_name']==m['name'] and r['signature']==m['name']+'('+(m['params'] or '?')+')'
    db = {r['pc_va']:r['name'] for r in csv('db_snapshot')}
    assert {(r['pc_va'],r['db_name'],r['mac_name']) for r in csv('conflicts')}=={
        (r['pc_va'],db[r['pc_va']],r['mac_name']) for r in pairs if r['pc_va'] in db and db[r['pc_va']]!=r['mac_name']}
    assert sum(int(r['mapped']) for r in csv('tu_compare'))==len(pairs)
    for r in csv('inputs'):
        if sha(Path(r['file']).read_bytes())!=r['sha256']:
            if r['file']=='config/symbols.json':
                print('Live symbols changed since snapshot. Regenerate to refresh the comparison.')
            else:
                raise ValueError('input changed: '+r['file'])
    print('OK',len(pairs),'one-to-one PC proposals,',len(csv('conflicts')),'spelling differences')


if __name__=='__main__':
    check()
