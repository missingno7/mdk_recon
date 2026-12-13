"""Static SYM survey and nearby PS-X code cross-check. Run from repo root."""
import sys
sys.path.insert(0,'research/deadroot')
from evidence import *
files={x['path']:x for x in read('ps1/files')}
def load(n):return check(Path('extracted/ps1',n),files[n]['sha256'])
sy=psxsym.parse(load('MAIN.SYM'))
b=load('SCPS_100.52')
import bisect
base=files['SCPS_100.52']['exe']['base']-2048
def word(a): return struct.unpack_from('<I',b,a-base)[0]
def code(a,z):
    return {hex(p):m+' '+v for p,n,m,v in cs.Cs(cs.CS_ARCH_MIPS,cs.CS_MODE_MIPS32).disasm_lite(b[a-base:z-base],a)}
def rows(name,ls):
    with (out/(name+'.csv')).open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=ls[0])
        w.writeheader()
        w.writerows(ls)
def main():
    units=[8,10,11,12]
    summary={}
    gaps=[]
    refs=[]
    owners={x['address']+180:x['name'] for x in sy['functions'] if x['unit'] in units}
    names={0x800733c8:'debug_error?',0x800a49d0:'printf?',0x800a5198:'sprintf?',0x80044028:'gosub_error?'}
    funcs=[]
    for f in sy['functions']:
        u=f['unit']
        if u not in units or not f['source_file'].endswith('.CPP'):continue
        name=f['name']
        src=f['source_file'].split('\\')[-1]
        a,z=f['address']+180,f['end']+180
        aligned=word(z-8)==0x03e00008
        events=sorted((r['address']+180,r['line']) for r in sy['lines'] if r['unit']==u and r['file']==f['source_file'] and a<=r['address']+180<z and f['start_line']<=r['line']<=f['end_line'])
        lines=sorted(set(l for p,l in events))
        funcs.append(dict(unit=u,src=src,name=name,start=hex(a),end=hex(z),jr=aligned,events=len(events),distinct=len(lines)))
        if not events:continue
        def at(p):
            k=bisect.bisect_right(events,(p,10**6))-1
            if k<0:return {}
            l=events[k][1]
            j=lines.index(l)
            return dict(line=l,prev_gap=(l-lines[j-1]-1 if j else None),next_gap=(lines[j+1]-l-1 if j+1<len(lines) else None))
        for l,h in zip(lines,lines[1:]):
            gaps.append(dict(unit=u,src=src,name=name,left=l,right=h,missing=h-l-1))
        if name.startswith('tcmd_alien'):
            eventmap=collections.defaultdict(set)
            for p,l in events:eventmap[p].add(l)
            offsets=collections.Counter()
            samples=[]
            twins=[]
            for i,x in enumerate(f['blocks']):
                p=x['start']+180
                if x['start_line_relative']==x['end_line_relative'] and len(eventmap[p])==1:
                    line=next(iter(eventmap[p]))
                    delta=line-(869+x['start_line_relative'])
                    offsets[delta]+=1
                    samples.append((p,line,delta))
                if x['parent'] is None:continue
                parent=f['blocks'][x['parent']]
                if parent['start']==x['start'] and parent['end']==x['end'] and x['end']>x['start'] and x['start_line_relative']==parent['start_line_relative']+1 and x['end_line_relative']==parent['end_line_relative']>x['start_line_relative']:
                    twins.append(dict(child=i,parent=x['parent'],disc=hex(p),line_candidates=sorted(eventmap[p]),outer=868+parent['start_line_relative'],inner=868+x['start_line_relative'],last=868+x['end_line_relative'],size=x['end']-x['start']))
            tablebase=0x800babdc
            slots=[word(tablebase+i*4) for i in range(253)]
            cases={}
            for op,p in enumerate(slots,1):
                q=min((v for v in slots if v>p),default=z)
                cases[op]=dict(start=hex(p),next_address=hex(q),events=[l for j,l in events if p<=j<q])
            save('lines',dict(case_intervals=cases,events=[(hex(p),l) for p,l in events],calibration=dict(count=sum(offsets.values()),modes=offsets.most_common(12),unique_counts=collections.Counter(t[2] for t in set(samples)).most_common(10),near=[(hex(p),l,d) for p,l,d in sorted(set(samples)) if 1500<=l<=1540]),twins=twins,
                locals=[v for v in f['locals'] if v.get('block') in (778,779,780,781)],
                tail=code(0x8004993c,0x8004994c),target=owners[0x80036600],
                log=code(0x800733c8,0x800733f0),fmt=b[0x800b9550-base:0x800b9550-base+12].split(b'\0')[0].decode()))
        if not aligned:continue
        for p in range(a,z,4):
            w=word(p)
            t=(p&0xf0000000)|((w&0x3ffffff)*4)
            if w>>26==3 and t in names:
                refs.append(dict(src=src,name=name,pc=hex(p),kind='jal',target=hex(t),label=names[t],**at(p)))
            if w>>26!=9:continue
            for j in range(p-4,max(a-4,p-36),-4):
                v=word(j)
                if v>>26!=15 or ((v>>16)&31)!=((w>>21)&31):continue
                target=((v&65535)<<16)+(w&65535)-(65536 if w&32768 else 0)
                if base<=target<base+len(b):
                    s=b[target-base:target-base+200].split(b'\0')[0]
                    if re.fullmatch(rb'[\t\r\n -~]{4,}',s):
                        refs.append(dict(src=src,name=name,pc=hex(p),kind='ascii?',target=hex(target),label=s.decode(),lui=hex(j),**at(p)))
                break
    for src in sorted(set(x['src'] for x in funcs))+['tcmd_alien']:
        sel=lambda x:x['src']==src or x['name'].startswith(src)
        gs=[x['missing'] for x in gaps if sel(x)]
        fs=[x for x in funcs if sel(x)]
        summary[src]=dict(functions=len(fs),aligned=sum(x['jr'] for x in fs),events=sum(x['events'] for x in fs),unique=sum(x['distinct'] for x in fs),pairs=len(gs),ge3=sum(x>=3 for x in gs),ge4=sum(x>=4 for x in gs),hist=collections.Counter(gs))
        print(src, list(summary[src].values())[:-1],collections.Counter(gs).most_common(5))
    rows('gaps',gaps)
    rows('functions',funcs)
    save('counts',summary)
    save('references',refs)
    for r in refs:
        if r['label']!='gosub_error?':print(r['name'].split('__')[0],r['pc'],r.get('line'),r.get('prev_gap'),r.get('next_gap'),r['label'])
if __name__=='__main__':main()


