"""Original evidence only. Cross-build fingerprints are diagnostics, never proof."""
import csv
from collections import defaultdict, Counter
from pathlib import Path
import capstone
from lane import dest
from common import load_json,dump_json,sha256_bytes
import symbols,pe

def hx(n):
    return f"{n:08x}"

def shape(img,start,end):
    data = bytearray(img.read_va(start,end-start))
    instructions = list(capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(data,start))
    assert instructions[-1].address+instructions[-1].size==end
    fields = img.reloc_sites() & set(range(start,end))
    calls = {i.address+1 for i in instructions if i.mnemonic=="call" and i.bytes[0]==232}
    for p in fields | calls:
        data[p-start:p-start+4] = bytes(4)
    return dict(start=hx(start),end=hx(end),instructions=len(instructions),rel32=len(calls),
                highlow=len(fields),diagnostic_sha256=sha256_bytes(data)),instructions

def retail(name):
    img = pe.load(name)
    def first(unit):
        r = next(r for r in partition if r["tu_name"]==unit)
        return int(r["va" if name=="mdkd3d" else name],16)
    mem,block,msg,display,help_,options = map(first,units)
    refs = defaultdict(list)
    for p,t in img.relocs():
        if t==3:
            refs[img.u32_va(p)].append(p)
    # Data VAs are recovered from the original HIGHLOW targets of each reader.
    def most(lo,hi):
        sec = img.section(".bss")
        base = sec.rva+img.image_base
        return Counter({a:sum(lo<=v<hi for v in group) for a,group in refs.items()
                        if base<=a<base+sec.rawsize and any(lo<=v<hi for v in group)})
    heap = min(most(mem,mem+0xb6c))
    inside = most(msg,display)
    # The repeated string base, two lines and queue yield the same unique base.
    candidates = [b for b in inside if all(b+k in inside for k in (36,72,76,80,84,88,92,96))]
    b, = candidates
    row,n = most(display,help_).most_common(1)[0]
    assert n==14
    previous, = [a for a in most(help_,options) if row<a<row+32]
    assert len(refs[previous])==2
    m,_ = shape(img,mem,mem+0xb6c)
    text,ins = shape(img,msg,display)
    minus, = refs[b-1]
    store, = [k for k,i in enumerate(ins) if i.address<=minus<i.address+i.size]
    context = {hx(i.address):i.mnemonic+" "+i.op_str for i in ins[store-4:store+2]}
    counts = {a-b:len(refs[a]) for a in sorted(refs) if b-1<=a<b+144}
    assert sum(counts.values())==58 and counts[0]==11
    assert all(msg<=p<display for a in range(b-1,b+144) for p in refs.get(a,[]))
    return dict(sha256=sha256_bytes(img.data),code={u:hx(first(u)) for u in units},
                allocator=m,message=text,heap=hx(heap),msg=hx(b),display_row=hx(row),
                previous_mode=hx(previous),row_minus_msg=row-b,help_minus_row=previous-row,
                references=counts,minus_one=hx(minus),store_context=context,
                preceding_word_direct=[hx(p) for p in sorted(refs[b-4])],
                following_record_fits_round_up=(row==(b+144+(previous-row-1))//(previous-row)*(previous-row)))

def ports():
    g = load_json("research/ps1/globals.json")
    msg, = [x for x in g if x.get("type_id")=="anon_MESSAGES" and x["name"]=="msg"]
    before, = [x for x in g if x["storage_size"]>0 and x["address"]+x["storage_size"]==msg["address"]]
    after, = [x for x in g if x["address"]==msg["address"]+msg["storage_size"]]
    ps1 = {x["name"]:dict(unit=x["unit"],start=hx(x["address"]),size=x["storage_size"],
                         end=hx(x["address"]+x["storage_size"])) for x in (before,msg,after)}
    tt = load_json("research/ps1/types.json")
    fields, = [x["members"] for x in tt if x["name"]=="anon_MESSAGES"]
    ps1["offsets"] = {x["name"]:x["offset"] for x in fields}
    ps1["containing_records"] = [t["name"] for t in tt if any(
        m.get("type_id")=="anon_MESSAGES" for m in t.get("members",()))]
    mac = load_json("research/data4/ports.json")
    return dict(ps1=ps1,mac={k:[r for r in mac[k]["refs"] if r["r2_based"] in
                                 ("000093e4","000093e8")] for k in ("cd","update")})

partition = list(csv.DictReader(open("research/tumap/functions.csv",encoding="utf-8-sig")))
units = ("mem","memblock","message","optdispl","opthelp","options")
sources = load_json("research/idata1/inputs.json")["sources"]
order = sorted(sources,key=lambda t:sources[t]["first"])
ts = order[order.index("src/main/mem.c"):order.index("src/main/options.c")+1]
names = list(dict.fromkeys(r["tu_name"] for r in partition))
assert list(units)==[Path(t).stem for t in ts]==names[names.index("mem"):names.index("options")+1]
state = symbols.ledger()
out = dict(frozen=[dict(tu=t,first=sources[t]["first"],inventory_start=next(
    r["va"] for r in partition if r["tu_name"]==Path(t).stem),
    bss=state["tus"][t]["data"].get("_BSS",{}).get("va"),
    D32=t in state["certificates"]["OBJECT_STRICT"]) for t in ts],**ports())
for name in ("mdkd3d","mdk3dfx","mdk95"):
    out[name]=retail(name)
    print(name,out[name]["msg"],out[name]["row_minus_msg"],out[name]["following_record_fits_round_up"])
dump_json(dest/"evidence.json",out)
