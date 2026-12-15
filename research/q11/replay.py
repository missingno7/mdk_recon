import sys,os,json
from pathlib import Path
sys.path.insert(0,'tools')
import objcert,cc,common
os.environ['MDK_SCRATCH']='build/r6q11'
print('default',len(str(common.INFRA/'cc'/'c00000000')),'lane',len(str(common.scratch()/'cc'/'c00000000')),flush=True)
state,catalog,funcs,strict,normalized=objcert.replay()
report=dict(tus=len(state['tus']),strict=len(strict),size=sum(funcs[v]['size'] for v in strict),normalized=len(normalized),
    ledger=strict.audit['ledger_sha256'],catalog=strict.audit['catalog_sha256'],certificates=strict.certificates,
    rows={f'{v:08x}':[strict.rows[v][0],funcs[v]['size']] for v in sorted(strict)})
print({k:v for k,v in report.items() if k!='rows'})
Path('research/q11/canonical.json').write_text(json.dumps(report,indent=1))
