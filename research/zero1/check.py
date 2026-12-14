from pathlib import Path
import json,csv,sys
from collections import Counter
sys.path.insert(0,'tools')
import common
p=Path('build/z1')
out=Path('research/zero1')
read=common.load_json
def rows(file):
 with (out/file).open(newline='') as h:return list(csv.DictReader(h))
obs=rows('obligations.csv')
notes={
'00409de0':'CONST +40 only. Retry needs second distinct direct offset or confirmed origin. _DATA +0 and +4 pass separately.',
'0040b7f0':'_DATA +0. Joint +4 from draw_bsp_node_. BSP_PlaceObjects_ excluded. 7332 identical spans.',
'0040b9fc':'_DATA +4. Joint +0 from draw_trilist_. 7332 identical spans. Bind reverse_bsp_order and place draw_trilist_ calls together.',
'00412f94':'External radarLUT addresses a CODE template. Needs ownership review, typed initializer and first-public proof.',
'00428f9c':'Review load_menu_ at 00429100. Three CONST references to +8 only after exclusions. Five external data identities.',
'00430fc8':'CONST +92 only after excluding setup_one_ob_. Restore another distinct offset or confirm named origin.',
'00461e88':'Ordinary byte DIFF plus two identities. Typed focus temporary, int lock flag and two D40 amendments restore STRICT.',
'0046e4b0':'_DATA +12. Three identical contributions on retry. _BSS already placed, recheck D39 if claimed.',
'0046e8e8':'_DATA +16. Three identical contributions on retry. Keep init_joystick_ placement.',
'0046e908':'Ordinary bytes and HIGHLOW mismatch, five external identities, _DATA +4 ambiguity. Local reorder alone insufficient.',
'0046ebe8':'_DATA +0 +4 +8. Distinct-offset condition met, three identical contributions on retry.',
'00473d20':'_DATA +0 and DirectDrawCreate thunk. Restore all sites in init_direct_draw_. _BSS lacks +0 after withholding this callback.',
'00474314':'_DATA +0 +4 +8 +12 +20. Restore init_direct_draw_ field to avoid ambiguous retry.',
'004743ac':'_DATA +8 +16 +24. Restore all sites. _BSS +2208 start and interiors, D39 supported by callback.',
'00474450':'_DATA +16 +24. Restore all sites. _BSS +2244 interior, D39 supported by callback.',
'00475fe8':'No unresolved field. D9/D29 review for entire unowned 24-byte CODE prefix before first public.'}
base=read(p/'current_prior-rows.json')
latest=read(p/'current-strict.json')
extra=latest.keys()-base.keys()
claims=read(out/'required_claims.json')
projection=read(out/'required_projection.json')
assert not base.keys()-latest.keys()
assert read(p/'current_prior-base.json')==read(p/'current-base.json')
assert extra==set(projection['additional'])=={f"{r['va']:08x}" for r in claims}
assert all(r['status']=='STRICT' and r['got']==r['want'] and not r['missing'] and not r['problems'] for r in claims)
assert len(obs)==16 and sum(int(r['size']) for r in obs)==6253
assert len(rows('fields.csv'))==sum(int(r['unresolved']) for r in obs)==71
assert len(read(out/'dry_runs.json'))==38 and not any(x['result']=='PASSED prepare' for x in read(out/'dry_runs.json'))
for r in obs:
 v=r['va']
 for tag in ('','_tu'):
  f=Path(r['tu']).stem+tag+'.json'
  def target(root):return next(a for a in read(root/f)['rows'] if a['va']==int(v,16))
  if (p/'new'/f).exists():assert target(p)==target(p/'new')
 r.update(obligation=notes[v],projected='STRICT' if v in extra else r['joint_amended'],closure=latest.get(v,''),credit_bytes=r['size'] if v in extra else '0')
with (out/'obligations.csv').open('w',newline='') as h:
 w=csv.DictWriter(h,fieldnames=obs[0]);w.writeheader();w.writerows(obs)
prior_closed={v for v,(_,r) in base.items() if r['closure']=='closed'}
closed={v for v,c in latest.items() if c=='closed'}
assert not prior_closed-closed
assert not (closed-prior_closed)-extra
summary=dict(baseline=read(out/'current_prior.json'),staged=projection,prior_closure_changes=sorted((closed^prior_closed)-extra),new_strict=len(extra),new_bytes=sum(int(r['credit_bytes']) for r in obs),closed_delta=len(closed-prior_closed),closed_bytes=sum(int(r['size']) for r in obs if r['va'] in closed),unchanged_source_gains=0,scoped=dict(Counter(r['scoped'] for r in obs)),targets_same_on_both_bases=True)
common.dump_json(out/'summary.json',summary)
print(summary)

records=read(p/'current-d39.json')['records']
prior_records=read(p/'current_prior-d39.json')['records']
added={v:r for v,r in records.items() if v not in prior_records}
assert set(added)=={'004743ac','00474450'}
common.dump_json(out/'d39_additions.json',added)
