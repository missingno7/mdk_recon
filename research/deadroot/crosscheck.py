"""Cross-check selected PC dispatch intervals and adjacent PS1 gaps."""
import sys
sys.path.insert(0,'research/deadroot')
from evidence import *
img=pe.load()
slots=[img.u32_va(0x440d4c+4*i) for i in range(253)]
md=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_32)
lines=read('deadroot/lines')
import funcmap
tables=funcmap.inventory(img)[0x440bc8]['switch_ranges']
rows={}
for op in (56,186,77,89,29):
    start=slots[op-1]
    end=min(j for j in slots if j>start)
    code=[]
    prev=start
    for stop,resume in sorted((a,z) for a,z in tables if start<=a<end)+[(end,end)]:
        raw=img.read_va(prev,stop-prev)
        block=list(md.disasm_lite(raw,prev))
        assert sum(x[1] for x in block)==len(raw)
        code+=block
        prev=resume
    strings={}
    for p in sorted(img.reloc_sites()):
        if start<=p<end:
            a=img.u32_va(p)
            t=img.read_va(a,128).split(b'\0')[0]
            if re.fullmatch(rb'[ -~]{4,}',t):strings[hex(p)]=(hex(a),t.decode())
    ps=lines['case_intervals'][str(op)]
    events=set(x[1] for x in lines['events'])
    gaps=[[x+1,y-1,y-x-1] for x,y in zip(ps['events'],ps['events'][1:]) if y>x+1 and not events.intersection(range(x+1,y))]
    calls=[hex(a) for a,n,m,v in code if m=='call' and v=='0x40a2d0']
    rows[op]=dict(pc=hex(start),to=hex(end),calls=calls,strings=strings,ps1=ps,internal_gaps=gaps)
    print(op,hex(start),hex(end),calls,strings,gaps[:12])
save('crosscheck',rows)

