"""Independent of lane C. Decode instruction signatures, retain cross-image and port evidence."""
from lanes import *
from collections import Counter,defaultdict
import re,capstone as cs,struct,pe
from common import oracle_bytes
def table(path):return list(csv.DictReader(open(path,encoding='utf-8-sig')))
def va(a):return f'{a:08x}'
def ins(seq):return ' | '.join((m+' '+o).strip() for _,_,m,o in seq)
def decode(buf,addr):return list(md.disasm_lite(buf,addr))
def shape(seq):
    # Compare registers by first use, retain register equality, widths, displacements and x87 stack depth.
    regs={}
    return re.sub(r'\be(?:[abcd]x|[sb]p|[sd]i)\b',lambda m:regs.setdefault(m[0],'P'+str(len(regs))),ins(seq))
md=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_32)
seeds=dict(cross=(0x476885,50),dot=(0x4097eb,24),planedist=(0x40be94,29),
           vecmult34=(0x46dcd7,91),vecmult34_nt=(0x46dd3b,76))
roles=dict(cross='A B result',dot='A B float_out',planedist='point plane float_out',
           vecmult34='matrix point result',vecmult34_nt='matrix point result')
names={r['pc_va']:r['mac_name'] for r in table('research/mac/pc_names.csv')}
names.update({'00476804':'set_test_camera','0046dcd4':'transformPoint','0046dd38':'mat3_mul_vec','0046e1e8':'project_point'})
tus={x['va']:x for x in table('research/tumap/functions.csv')}
sigs={}
for k,(a,n) in seeds.items():
    raw=img.read_va(a,n)
    seq=decode(raw,a)
    assert sum(i[1] for i in seq)==n and seq[-1][2]=='fstp'
    sigs[k]=dict(anchor=va(a),length=n,shape=shape(seq),instructions=ins(seq),eax_edx_ebx=roles[k],
                 count=len(seq),sha256=hashlib.sha256(raw).hexdigest())
def scan(buf,base):
    # Every possible start with a memory FLD m32, including unaligned byte hits.
    hits=defaultdict(list)
    for x in re.finditer(rb'(?=\xd9[\x00-\x07\x40-\x47\x80-\x87])',buf):
        off=x.start()
        seq=decode(buf[off:off+256],base+off)[:38]
        if len(seq)<6 or seq[1][2]!='fmul' or seq[2][2]!='fld' or seq[3][2]!='fmul':continue
        for k,r in sigs.items():
            cut=seq[:r['count']]
            if shape(cut)==r['shape']:
                hits[k].append(base+off)
    for k,(a,n) in seeds.items():
        raw=[base+x.start() for x in re.finditer(re.escape(img.read_va(a,n)),buf)]
        assert hits[k]==raw,(k,hits[k],raw)
    return hits
def compare_owner(other,a,b,n):
    blocks=[]
    for p,v in [(img,a),(other,b)]:
        code=p.read_va(v,n)
        skip={i-v for i in p.reloc_sites() if v<=i<v+n}
        dis=decode(code,v)
        skip.update(w+1-v for w,l,m,o in dis if m=='call' and l==5 and code[w-v]==0xe8)
        blocks.append((set(range(n))-{i+j for i in skip for j in range(4)},code,dis))
    (ok1,c1,_),(ok2,c2,seq)=blocks
    return ok1==ok2 and all(c1[i]==c2[i] for i in ok1),seq,n-len(ok1)
def retail():
    sites=[]; owners={}; cnt=[]; deep=[]
    for id_ in ('mdkd3d','mdk95','mdk3dfx'):
        p=pe.PE(oracle_bytes(id_),id_)
        base=p.image_base+p.section('AUTO').rva
        hits=scan(p.section_bytes('AUTO'),base)
        for k,ls in hits.items():
            cnt.append(dict(image=id_,kernel=k,exact=len(ls),register_independent=len(ls)))
            for addr in ls:
                if id_=='mdkd3d':
                    a,= [a for a,r in inventory.items() if a<=addr<int(r['end'],16)]
                    assert int(tus[va(a)]['end'],16)==int(inventory[a]['end'],16)
                    b=a
                    owners[addr]=(a,k)
                else:
                    a,b=next((x,int(tus[va(x)][id_],16)) for loc,(x,y) in owners.items()
                        if y==k and tus[va(x)][id_] and loc-x==addr-int(tus[va(x)][id_],16))
                n=inventory[a]['size']
                same,seq,masked=compare_owner(p,a,b,n)
                end=addr+sigs[k]['length']
                assert same and end<=b+n and not (set(range(addr,end))&p.reloc_sites())
                idx=next(i for i,t in enumerate(seq) if t[0]==addr)
                j=idx+sigs[k]['count']
                assert seq[j][0]==end and shape(seq[idx:j])==sigs[k]['shape']
                sites.append(dict(image=id_,kernel=k,site=va(addr),end=va(end),owner=va(b),owner_end=va(b+n),
                    primary=va(a),name=names[va(a)],tu=tus[va(a)]['tu_name'],lane=tus[va(a)]['lane'],
                    owner_masked_bytes=masked,same_outside_mask=same,
                    standalone=(idx==2 and seq[j+2][2]=='ret'),primary_direct_call_sites=len(inventory[a]['callers']),
                    before=ins(seq[max(0,idx-12):idx]),after=ins(seq[j:j+5])))
    for a,r in inventory.items():
        for v,l,i,o in decode(img.read_va(a,r['size']),a):
            if i in ('fsubp','fsubrp','faddp') and o in ('st(3)','st(4)','st(5)','st(6)','st(7)'):
                hit=next((k for loc,(_,k) in owners.items() if loc<=v<loc+sigs[k]['length']),'')
                deep.append(dict(owner=va(a),va=va(v),op=i,dest=o,kernel=hit))
    print(Counter((r['op'],r['dest'],bool(r['kernel']))for r in deep))
    csvwrite(R/'deep.csv',deep)
    csvwrite(R/'sites.csv',sites)
    csvwrite(R/'counts.csv',cnt)
    print(Counter((r['image'],r['kernel'])for r in sites))
    (R/'signatures.json').write_text(json.dumps(sigs,indent=2)+'\n')
if __name__=='__main__':retail()
