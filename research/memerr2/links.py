"""Diagnostic partial WLINKs, no base addresses or layout directives. No image runs."""
import os
import re
import subprocess
from pathlib import Path
from lane import cc,copies,dest

from common import load_json,dump_json,scratch,sha256_file
import gate,pe,symbols

work = scratch()/"links"
work.mkdir(exist_ok=True)
cfg,w = cc.install("wc110")
state,cat = symbols.ledger(),symbols.load()
src = load_json("research/idata1/inputs.json")["sources"]
order = sorted(src,key=lambda k: src[k]["first"])
order = order[order.index("src/share/loadmats.c"):order.index("src/main/optsave.c")+1]
assert order[4]=="src/main/mem.c"
oracle,funcs,db = gate.context(state,cat)
modules = {}

def build(tu,p):
    if p not in modules:
        objects = {}
        gate.compile_checked(p,tu,state["tus"][tu]["profile"],objects=objects)
        m,raw = objects[tu]
        name = f"u{len(modules)}.obj"
        (work/name).write_bytes(raw)
        modules[p] = (name,m)
    return modules[p]

def link(case,fx=False):
    overrides = {p.stem:p for p in copies.glob("*.c")}
    series = order
    if fx:
        # In MDK3DFX the entire allocator is earlier. Compare this contiguous
        # sibling subsequence only. Do not feed any sibling order to the gate.
        case += "_fx"
        series = [tu for tu in order[:order.index("src/main/opthelp.c")+1] if tu!="src/main/mem.c"]
    inputs = {tu:build(tu,overrides.get(Path(tu).stem,Path(tu))) for tu in series}
    lines = ["format windows nt","option nodefaultlibs,quiet,verbose,undefsok,map="+case+".map",
             "name "+case+".exe"] + ["file "+n for n,m in inputs.values()]
    (work/(case+".lnk")).write_text("\n".join(lines)+"\n",encoding="ascii")
    env = dict(SYSTEMROOT=os.environ["SYSTEMROOT"],TMP=str(work),TEMP=str(work),WATCOM=str(w),
               PATH=str(w/"binnt")+";"+str(w/"binw"))
    proc = subprocess.run([w/"binnt/wlink.exe","@"+case+".lnk"],cwd=work,env=env,
                          capture_output=True,timeout=25)
    log = (proc.stdout+proc.stderr).decode("latin-1")
    (work/(case+".log")).write_text(log,encoding="latin-1")
    assert proc.returncode==0,log[:500]
    unresolved = set(re.findall(r"^Warning! W1028: (.+?) is an undefined reference",log,re.M))
    assert all(l.startswith(("Warning! W1028:","Warning! W1023:")) or
               (l.startswith("file ") and l.split("undefined symbol ")[-1] in unresolved)
               for l in log.splitlines() if l.strip()),log[:500]
    report = (work/(case+".map")).read_text(encoding="latin-1")
    img = pe.PE((work/(case+".exe")).read_bytes())
    # The first member anchors relative offsets only. Read both addresses independently.
    bss = int(re.search(r"^_BSS\s+BSS\s+DGROUP\s+([0-9a-f]+)",report,re.M)[1],16)
    original = pe.load("mdk3dfx") if fx else oracle
    # First dword of loadmats, read from the same three HIGHLOWs.
    start = 0x41aff0 if fx else 0x422c00
    refs = {start+k for k in (0x29c,0x2f2,0x36a)}
    assert refs<=original.reloc_sites()
    anchor, = {original.u32_va(p) for p in refs}
    placed,text = {},{}
    for line in report.split("Module          Segment")[-1].splitlines():
        fields = line.split()
        if len(fields)==6 and fields[1:3]==["_TEXT","CODE"]:
            owner = Path(fields[0]).stem
            text[owner] = int(fields[-3],16)
        if len(fields)>=5 and fields[-5:-3]==["_BSS","BSS"] and int(fields[-1],16):
            placed[owner] = [int(fields[-3],16)-bss,int(fields[-1],16)]
    assert placed and min(x[0] for x in placed.values())==0
    counts = {}
    totals = {}
    if fx:
        wanted = {p:original.u32_va(p) for p in original.reloc_sites() if
                  (0x41aff0<=p<0x41b9b0 and 0x543960<=original.u32_va(p)<0x543998)
                  or 0x543997<=original.u32_va(p)<0x543a50}
    else:
        wanted = {p:oracle.u32_va(p) for p in oracle.reloc_sites() if 0x57ec48<=oracle.u32_va(p)<0x57f2b0}
    sites = img.reloc_sites()
    for tu,(file,m) in inputs.items():
        # Compare *all* original references into the interval at corresponding code sites.
        e = state["tus"][tu]
        for n,i,o,local in m.publics:
            if m.segments[i].name!="_TEXT":
                continue
            r = e["functions"].get(n)
            if not r:
                continue
            va = int(r["va"],16)
            if fx:
                # First addresses of the two readers of display_row move by
                # different amounts. All 14 operands retain their function offsets.
                shift = {"loadmats":0x41aff0-0x422c00,"loadmto":0x41b6a0-0x4232b0,
                         "message":0x41cc80-0x425400,"opthelp":0x41d6e0-0x425e70,
                         "optdispl":0x41d380-0x425b08 if n=="optdispl_action_" else 0x41d120-0x4258a0}
                if Path(tu).stem not in shift:
                    continue
                va += shift[Path(tu).stem]
            linked = text[Path(tu).stem]+o
            if not local:
                hits = re.findall(r"^([0-9a-f]{8})[+* ] +"+re.escape(n)+r"$",report,re.M)
                assert len(hits)==1 and linked==int(hits[0],16),n
            for site in wanted.keys() & set(range(va,va+r["size"])):
                addr = wanted.pop(site)
                p = linked+site-va
                delta = (img.u32_va(p)-bss)-(addr-anchor) if p in sites else None
                key = Path(tu).stem
                if key=="message" and "_msg" in unresolved:
                    delta = "unresolved"
                totals[str(delta)] = totals.get(str(delta),0)+1
                group = counts.setdefault(key,{})
                group[str(delta)] = group.get(str(delta),0)+1
    assert not wanted,wanted
    return dict(order=series,anchor=hex(anchor),placement=placed,relative_field_deltas=counts,
                totals=totals,unresolved=len(unresolved),msg_unresolved="_msg" in unresolved,
                linker_sha256=sha256_file(w/"binnt/wlink.exe"))

data = {}
for case in ("memerr2",):
    for fx in (False,True):
        key = case+("_fx" if fx else "")
        data[key] = link(case,fx)
        print(key,data[key]["totals"],data[key]["relative_field_deltas"])
    assert data[case]["totals"]=={"0":481} and data[case+"_fx"]["totals"]=={"0":171}
    for k in data:
        assert data[k]["relative_field_deltas"]["message"]=={"0":58}
dump_json(dest/"links.json",data)
