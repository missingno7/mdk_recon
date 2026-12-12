"""Independent checks for aliases, outbound references and partial segment coverage."""
from survey import *
import libraries
targets=list(images())
libraries.targets=targets
def extras():
    # Report individual segments excluded from the one-CODE-segment totals.
    rows=[]
    for item in json.loads((out/'libraries.json').read_text()):
        if not item.get('multiple_segments'):continue
        for m in omf.load(item['path']):
            parts=[(i,s) for i,s in enumerate(m.segments) if s and s.cls=='CODE' and s.size]
            if len(parts)<2:continue
            for i,s in parts:
                fs=[f for f in m.fixups if f.seg==i]
                if not all(s.covered) or any(f.size()!=4 for f in fs):continue
                hits=search(bytes(s.data),tuple(sorted((f.off,f.self_rel) for f in fs)))
                for n,h in (hits or {}).items():
                    if len(h)==1:rows.append([item['version'],item['lib'],m.name,s.name,n,hex(h[0]),s.size])
    return rows

def graph(n,p,c,b,sites):
    key=lambda r:(r['va'],r['size'])
    def subset(v,lib):return [r for r in members if r['version']==v and r['image']==n and r['lib']==lib]
    clib=subset('11.0','clib3r.lib')
    rm=set(map(key,clib))
    sm=set(map(key,subset('11.0','clib3s.lib')))
    upd=set(map(key,subset('11.0/Updates','clib3r.lib')))
    previous={key(r) for r in members if r['image']==n and not r['version'].startswith('11.0')}
    pubs={}
    for r in clib+subset('11.0','math387r.lib'):
        for k,a in r['publics'].items():pubs.setdefault(k,set()).add(int(a,16))
    covered=miss=unknown=0
    disagreements=[]
    for lib,where in [('clib3r','nt/'),('math387r','')]:
        modules={m.name:m for m in omf.load(roots['11.0']/'lib386'/(where+lib+'.lib'))}
        for r in subset('11.0',lib+'.lib'):
            m=modules[r['module']]
            for f in m.fixups:
                if not f.self_rel or f.target[0]&3!=2 or m.segments[f.seg].cls!='CODE':continue
                sym=m.target_name(f)
                addr=int(r['va'],16)+f.off
                val=struct.unpack_from('<I',c,addr-b)[0]
                add=struct.unpack_from('<I',m.segments[f.seg].data,f.off)[0]
                ptr=(addr+4+val-add-f.disp)&0xffffffff
                if sym not in pubs:unknown+=1
                elif ptr in pubs[sym]:covered+=1
                else:
                    miss+=1
                    disagreements.append([r['module'],hex(addr),sym,hex(ptr),list(map(hex,sorted(pubs[sym])))])
    return dict(S_extents_outside_R=len(sm-rm),update_extents_outside_base=len(upd-rm),
                base_only_vs_all_scanned=len(rm-upd-previous),relative_fields_agree=covered,
                relative_fields_disagree=miss,relative_fields_unbound=unknown,conflicts=disagreements)
if __name__=='__main__':
    data={n:graph(n,*args) for n,*args in targets}
    data['excluded_multi_segment_hits']=extras()
    save('relations.json',data)
    print(str(data)[:1600])
