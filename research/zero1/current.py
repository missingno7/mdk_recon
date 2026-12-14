from pathlib import Path
import sys,os,copy,difflib
sys.path.insert(0,'tools')
os.environ['MDK_SCRATCH']='build/z1'
import gate,compare,symbols,common,promote
out=Path('research/zero1')
p=Path('build/z1')
st=symbols.ledger()
ctx=gate.context(st)
changes=common.load_json(out/'amend.json')
changes=[x for x in changes if x['name'] in ('airstrike_available','locked_object','DirectDrawCreate_thunk')]
common.dump_json(out/'required.json',changes)
base=promote.baseline()
common.dump_json(p/'current-base.json',base)
cat=symbols.amend(symbols.load(),changes,*ctx[:2],st)
symbols.save(cat,p/'amended-symbols.json')
tu='src/main/tr_bull.c'
src=p/'focus_int.c'
a=Path(tu).read_text()
b=a.replace('void create_bullet(void)\n{\n    int i;', 'void create_bullet(void)\n{\n    int i;\n    alien_data *focus;').replace('b->lockalien=damp_loc.focus;', 'focus = damp_loc.focus;\n        b->lockalien = focus;')
b=b.replace('extern void *locked_object;', 'extern int locked_object;')
src.write_bytes(b.encode())
(out/'focus_int.patch').write_bytes(''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='a/'+tu,tofile='b/'+tu)).encode())
build=gate.compile_checked(src,tu,None)
ac=(*ctx[:2],symbols.bindings(*ctx[:2],st,catalog=cat))
diag={}
try:
 proposed,rows,draft=promote.prepare(st,tu,build,{'create_bullet_':0x461e88},ac,cat,False,{},diag)
except ValueError as e:
 print(e)
 common.dump_json(p/'failed.json',diag)
 raise
common.dump_json(p/'success.json',compare.receipt(rows))
print('prepared',proposed['tus'][tu]['functions']['create_bullet_'],flush=True)

sources={tu:src}
t2='src/main/ddraw.c'
a2=Path(t2).read_text()
b2=a2.replace('pixel_format.size = sizeof pixel_format;', '((volatile PixelFormat *)&pixel_format)->size = sizeof pixel_format;')
src2=p/'format.c'
src2.write_bytes(b2.encode())
(out/'format.patch').write_bytes(''.join(difflib.unified_diff(a2.splitlines(True),b2.splitlines(True),fromfile='a/'+t2,tofile='b/'+t2)).encode())
sources[t2]=src2
build2=gate.compile_checked(src2,t2,None)
at2={r['name']:r['va'] for r in common.load_json(p/'ddraw_tu.json')['rows'] if r['status']=='RELOC_NORMALIZED'}
reviewed={'init_direct_draw_':0x473ebc}
ac=(*ctx[:2],symbols.bindings(*ctx[:2],proposed,catalog=draft))
proposed,rows,draft=promote.prepare(proposed,t2,build2,at2,ac,draft,False,reviewed)
common.dump_json(p/'format-rows.json',compare.receipt(rows))
print('prepared',list(proposed['tus'][t2]['functions']),flush=True)
fs,strict,rn=promote.verify_proposal(proposed,sources,draft)
end=promote.baseline()
drift=[k for k in base if end[k]!=base[k]]
common.dump_json(out/'current_inputs.json',dict(baseline=base,changed_keys=drift,changed_sources=[k for k in base['sources'] if base['sources'][k]!=end['sources'].get(k)]))
old=common.load_json(p/'current_prior-rows.json')
prior={v['va'] for m in st['tus'].values() for v in m['functions'].values()}
known={v['va'] for m in proposed['tus'].values() for v in m['functions'].values()}
extra=known-prior
assert extra=={'00461e88',*[f'{v:08x}' for v in at2.values()]}
batchbase=copy.deepcopy(base)
batchbase['symbols']=common.sha256_file(p/'amended-symbols.json')
for name,path in sources.items():
 batchbase['sources'][name[4:]]=common.sha256_file(path)
common.dump_json(out/'batch_template.json',dict(base=batchbase,tus=[dict(tu=tu,at={'create_bullet_':'00461e88'}),dict(tu=t2,at={k:f'{v:08x}' for k,v in at2.items()},reviewed={'init_direct_draw_':'00473ebc'})]))
common.dump_json(out/'proposed_records.json',{t:proposed['tus'][t]['data'] for t in (tu,t2)})
common.dump_json(out/'proposed_entries.json',{t:proposed['tus'][t] for t in (tu,t2)})
common.dump_json(out/'required_claims.json',compare.receipt([strict.rows[int(v,16)][1] for v in sorted(extra)]))
common.dump_json(out/'required_d39.json',strict.d39['placements'][t2])

summary=dict(strict=len(strict),size=sum(fs[v]['size'] for v in strict),pending=len(strict.pending),closed=len(strict-strict.pending),closed_size=sum(fs[v]['size'] for v in strict-strict.pending),normalized=len(rn),d39=len(strict.d39['records']),baseline_unchanged=not drift,additional=[f'{v:08x}' for v in strict if f'{v:08x}' not in prior],lost=[v for v in prior if int(v,16) not in strict],newly_closed=[f'{v:08x}' for v in strict-strict.pending if f'{v:08x}' in extra],lost_closed=[v for v,(_,r) in old.items() if r['closure']=='closed' and int(v,16) not in strict-strict.pending])
print(summary)

common.dump_json(out/'required_projection.json',summary)
common.dump_json(p/'current-d39.json',strict.d39)
common.dump_json(p/'current-strict.json',{f'{v:08x}':r['closure'] for v,(t,r) in strict.rows.items()})
