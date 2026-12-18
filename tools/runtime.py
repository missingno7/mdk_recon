"""D37. Reconstruct the reviewed wc110 runtime placements from fresh OMF.

Only D7 normalized PUBLIC intervals and D55's __matherr earn credit here. Other contributions
supply placement evidence but never enter the game claims or D32 counts.
"""
from collections import defaultdict
from pathlib import Path

import cc
import libscan
import omf
import symbols
from common import sha256_bytes
from objcert import align, alignment, extent, fill, initialized, require

# Dependency closure of the reviewed CODE set. No diagnostic MAP is an input.
DEPENDENCIES = {"clib3r/"+n for n in """
    fltused winrtns iob 01h chipvar 8087cw environ segdefns amblksiz istable
    mbisdbcs isktable heapmod umaskval hugeval dosseg
""".split()} | {"math387r/__mtherr"}
TIES = {0x48007e:"strdup", 0x47974c:"cstrtwwt", 0x4820f1:"mbsupr",
        0x4815da:"mbislead", 0x4815c8:"noefgfmt"}
AMBIGUOUS = {0x4793e0:{"_istrico","_istricm","_istrcmp"}, 0x4793f3:{"atoi","atol"}}
OPEN = set(AMBIGUOUS) | {0x47c2e6}
MTHERR = "math387r/__mtherr"
BRIDGE = 0x48420e


def extract():
    cfg, root = cc.install("wc110")
    modules, pins = {}, {}
    paths = [root/lib for lib in cfg["runtime"]]
    require([p.stem for p in paths]==["clib3r","math387r","emu387"], "D37 profile drift")
    for lib,path in zip(cfg["runtime"],paths):
        raw = path.read_bytes()
        digest = sha256_bytes(raw)
        require(digest==cfg["key_files"][lib], "D37 archive drift")
        for offset,m in omf.parse_library(raw):
            key = path.stem+"/"+m.name
            require(key not in modules, "duplicate member "+key)
            _,end = omf.parse_module(raw,offset)
            modules[key] = m
            pins[key] = dict(lib=lib,archive=digest,offset=offset,length=end-offset,
                             sha256=sha256_bytes(raw[offset:end]))
    return paths,modules,pins


def code(m):
    i, = [i for i,s in enumerate(m.segments) if s and s.cls=="CODE" and s.size]
    return i


def fixups(m,i):
    return [f for f in m.fixups if f.seg==i]


def addend(m,f):
    return int.from_bytes(m.segments[f.seg].data[f.off:f.off+4],"little")+f.disp


def observed(img,m,f,base):
    site = base+f.off
    return (img.u32_va(site)+(site+4 if f.self_rel else 0)-addend(m,f)) & 0xffffffff


def select(img,paths,mods):
    hits = [h for h in libscan.scan(img,paths) if h["class"]=="exact+sites"]
    candidates = defaultdict(list)
    keys = set()
    for hit in hits:
        k = Path(hit["lib"]).stem+"/"+hit["module"]
        keys.add(k)
        m,a = mods[k],hit["va"]
        for f in fixups(m,code(m)):
            n = m.target_name(f)
            dest = observed(img,m,f,a)
            if n.startswith("__imp_") and symbols.import_va(img,n)!=dest:
                break
            if (f.self_rel and f.target[0]&3==2 and n!="_WinMain@16"
                    and not any(h["public_vas"].get(n)==dest for h in hits)):
                break
        else:
            candidates[a].append(k)
    require({a for a,v in candidates.items() if len(v)>1}==set(TIES)|set(AMBIGUOUS),
            "changed runtime ambiguities")
    bases = {}
    for a,options in candidates.items():
        if a in AMBIGUOUS:
            require(set(options)=={"clib3r/"+n for n in AMBIGUOUS[a]}, "changed open aliases")
            continue
        k = "clib3r/"+TIES[a] if a in TIES else options[0]
        require(k in options and k not in bases, "ambiguous CODE placement")
        bases[k] = a
    nested = bases.pop("clib3r/isprint")
    parent = "clib3r/mbistrai"
    require(bases[parent]<=nested<bases[parent]+mods[parent].segments[code(mods[parent])].size,
            "changed nested coincidence")
    return bases,candidates,keys


class Layout:
    def __init__(self,img,mods,bases,matherr):
        self.img, self.mods, self.bases, self.matherr = img,mods,bases,matherr
        self.members = sorted(set(bases)|DEPENDENCIES)
        self.public = {}
        self.positions = {}
        self.witnesses = defaultdict(list)
        for k in self.members:
            m = mods[k]
            for n,i,o,local in m.publics:
                key = (k if local else None,n)
                require(key not in self.public, "ambiguous PUBLIC "+n)
                self.public[key] = k,i,o
        # Independently matched CODE always wins over a decoded operand.
        for k,a in sorted(bases.items()):
            m = mods[k]
            self.place((k,code(m)),a)
            for f in fixups(m,code(m)):
                ref = self.reference(k,f)
                if ref:
                    q,j,o = ref
                    v = observed(img,m,f,a)-o
                    self.place((q,j),v)
                    self.witnesses[q,j].append([k,a+f.off])
        self.place(("clib3r/segdefns",4),img.image_base+img.section("DGROUP").rva)
        self.place(("clib3r/fltused",4),0x4924fc)
        self.place(("math387r/math2err",2),0x4999ec)
        self.place((MTHERR,1),BRIDGE)
        # XI/YI slots cross-check callbacks only. Never infer CODE from a slot.
        for k,i,s in self.data():
            if s.name in ("XI","YI"):
                f, = fixups(mods[k],i)
                j = 10 if s.name=="XI" else 13
                lo,hi = (self.positions["clib3r/segdefns",x] for x in (j,j+2))
                target,_ = self.resolve(k,f)
                slots = [v for v in range(lo,hi,6) if observed(img,mods[k],f,v)==target]
                require(len(slots)==1, "ambiguous callback "+k)
                self.place((k,i),slots[0])

    def place(self,key,v):
        require(self.positions.setdefault(key,v)==v, "conflicting placement "+str(key))

    def data(self):
        for k in self.members:
            for i,s in enumerate(self.mods[k].segments):
                if s and s.size and s.cls!="CODE" and s.name!="STACK":
                    yield k,i,s

    def reference(self,k,f):
        if f.target[0]&3==0:
            return k,f.target[1],0
        n = self.mods[k].target_name(f)
        return self.public.get((k,n),self.public.get((None,n)))

    def resolve(self,k,f):
        m = self.mods[k]
        ref = self.reference(k,f)
        if ref:
            q,j,o = ref
            s = self.mods[q].segments[j]
            if f.target[0]&3==0:
                require(addend(m,f)<s.size, "out-of-range local target")
            if f.frame[0]==1:
                require(any(g and g[0]=="DGROUP" and s.name in g[1] for g in self.mods[q].groups),
                        "target outside DGROUP")
            return self.positions[q,j]+o,[q,j,o]
        n = m.target_name(f)
        if n.startswith("__imp_"):
            target = symbols.import_va(self.img,n)
            require(target, "unknown import "+n)
            return target,["IAT",n]
        if n=="matherr_":
            return self.matherr,["closed",n]
        require(k=="clib3r/wmainwnt" and n=="_WinMain@16", "unresolved external "+n)
        return None,["unresolved",n]

    def check(self,k,i,a):
        m = self.mods[k]
        s = m.segments[i]
        require(m.dialect=="intel" and not (m.unsupported or m.weak or m.comdefs or m.comdat_index)
                and a%alignment(s)==0, "unsupported contribution "+k)
        if s.name=="_BSS":
            bss = self.img.section(".bss")
            start = self.img.image_base+bss.rva
            require(not bss.filesize and start<=a<=start+bss.rawsize-s.size
                    and not any(s.covered) and not fixups(m,i)
                    and not any(t and a-3<=v<a+s.size for v,t in self.img.relocs())
                    and len({site for _,site in self.witnesses[k,i]})>=2, "unproved BSS "+k)
            return []
        require(initialized(m,i), "incomplete payload "+k)
        payload,used,sites,rows = bytearray(s.data),set(),[],[]
        masked = None
        for f in fixups(m,i):
            v = a+f.off
            require(f.loc==9 and 0<=f.off<=s.size-4 and not used.intersection(range(v,v+4))
                    and f.target[0]&3 in (0,2) and (f.frame[0]==5 or
                    (f.frame[0]==1 and m.groups[f.frame[1]][0]=="DGROUP")), "unsupported fixup "+k)
            used.update(range(v,v+4))
            target,reason = self.resolve(k,f)
            if not f.self_rel:
                sites.append(v)
            if target is None:
                require(v==0x47c380 and f.self_rel, "unexpected unbound operand")
                # Only this field remains masked. Its entire PUBLIC is excluded.
                masked = f.off
            else:
                value = (target+addend(m,f)-(v+4 if f.self_rel else 0)) & 0xffffffff
                payload[f.off:f.off+4] = value.to_bytes(4,"little")
            rows.append(dict(site=v,name=m.target_name(f),frame=list(f.frame),method=f.target[0],
                             relative=f.self_rel,add=addend(m,f),target=target,evidence=reason))
        if masked is None:
            extent(self.img,a,a+s.size,payload,sites)
        else:
            extent(self.img,a,a+masked,payload[:masked],[v for v in sites if v<a+masked])
            extent(self.img,a+masked+4,a+s.size,payload[masked+4:],
                   [v for v in sites if v>=a+masked+4])
            require(not any(t and a+masked-3<=v<a+masked+4 for v,t in self.img.relocs()),
                    "relocation across unbound operand")
        return rows

    def fits(self,order,lo):
        prev = 0
        for a,k,i in order:
            if k in self.bases:
                if self.bases[k]<=prev:
                    return False
                prev = self.bases[k]
            s = self.mods[k].segments[i]
            if align(lo,alignment(s))!=a:
                return False
            fill(self.img,lo,a,alignment(s))
            lo = a+s.size
        return True

    def validate_runs(self,const2_end,candidates):
        # Include the unresolved aliases only to bound neighboring CODE.
        chain = [(a,k) for k,a in self.bases.items()]
        chain += [(a,candidates[a][0]) for a in AMBIGUOUS] + [(self.positions[MTHERR,1],MTHERR)]
        chain.sort()
        for (v,k),(a,q) in zip(chain,chain[1:]):
            end = v+self.mods[k].segments[code(self.mods[k])].size
            if (end,a)==(0x4814a5,0x4814a6):
                extent(self.img,end,a,bytes(1))  # unexplained gap, no credit
            else:
                fill(self.img,end,a,alignment(self.mods[q].segments[code(self.mods[q])]))
        lo = const2_end
        for name in ("CONST","_DATA","DATA32","CONST2","XI","YI"):
            order = sorted((self.positions[k,i],k,i) for k,i,s in self.data() if s.name==name)
            require(self.fits(order,order[0][0]), "invalid runtime run "+name)
            if name in ("XI","YI"):
                marker = 10 if name=="XI" else 13
                require(self.positions["clib3r/segdefns",marker]==lo==order[0][0]
                        and all(self.mods[k].segments[i].size==6 for _,k,i in order), "callback start")
                lo += len(order)*6
                require(self.positions["clib3r/segdefns",marker+2]==lo, "callback end")
            if name in ("CONST","_DATA"):
                self.reinsert(order)

    def reinsert(self,order):
        # With one or zero consuming fields, remove the placement and require
        # exactly one aligned slot among the other fixed contributions.
        for a,k,i in order:
            if len({v for _,v in self.witnesses[k,i]})>=2:
                continue
            require(a!=order[0][0], "unanchored run head")
            others = [r for r in order if r!=(a,k,i)]
            s = self.mods[k].segments[i]
            possible = []
            for ix,(v,q,j) in enumerate(others,1):
                trial = align(v+self.mods[q].segments[j].size,alignment(s))
                if self.fits(others[:ix]+[(trial,k,i)]+others[ix:],order[0][0]):
                    if fixups(self.mods[k],i) or self.img.read_va(trial,s.size)==s.data:
                        possible.append(trial)
            require(possible==[a], "nonunique data slot "+k)

    def disambiguate(self,fields):
        require(self.img.image_base+self.img.entry_rva==self.bases["clib3r/cstrtwwt"]
                and self.positions["clib3r/segdefns",3]==self.img.image_base+self.img.section("AUTO").rva,
                "startup placement")
        evidence = {}
        for site,name,owner,target in (
            (0x47bb44,"strdup_","strdup",0x48007e),
            (0x47ef96,"_mbsupr_","mbsupr",0x4820f1),
            (0x47974d,"__WinMain","wmainwnt",0x47c2e6),
            (0x47c7ef,"___MBCSIsTable","mbislead",0x59a114),
            (0x499c14,"__mbInitOnStartup_","mbislead",0x4815e8),
            (0x492c7c,"_no_support_loaded_","noefgfmt",0x4815c8),
            (0x492c80,"_no_support_loaded_","noefgfmt",0x4815c8),
            (0x4815cf,"seg:CONST","noefgfmt",0x4999c8),
        ):
            row = fields[site]
            require(row["name"]==name and row["target"]==target
                    and row["evidence"][0]=="clib3r/"+owner, "lost identity "+name)
            evidence[f"{site:08x}"] = row
        return evidence


def review_matherr(layout, pins, entry, fields):
    """D55: reuse the checked dependency, including the incoming _DATA field."""
    require(pins[MTHERR]==dict(lib="lib386/math387r.lib",offset=11632,length=154,
            archive="46e8de11ed4b5deed7fec50b2a983f3ea8761dfcea11ddbbf7f2d06895a4cd1e",
            sha256="34e0f905daa565312abd76f7bb6f56963391d2f121eb4f6ead98a4f11820e203"),
            "wrong D55 member")
    m = layout.mods[MTHERR]
    require(entry["members"]==[MTHERR] and entry["names"]==["__matherr"]
            and entry["end"]==entry["code_end"]=="00484213" and entry["size"]==5
            and not entry["callers"] and entry["ptr_refs"]==["00492e00"]
            and m.publics==[("__matherr",1,0,False)] and code(m)==1
            and m.segments[1].size==5 and layout.positions[MTHERR,1]==BRIDGE,
            "wrong D55 PUBLIC")
    before = "clib3r/fstatus"
    require(layout.bases[before]+layout.mods[before].segments[code(layout.mods[before])].size==BRIDGE-1
            and layout.bases["clib3r/iobaddr"]==BRIDGE+5 and alignment(m.segments[1])==2,
            "wrong D55 neighbors")
    site = 0x492e00
    require(layout.public[None,"__RWD_matherr"]==("math387r/_matherr",4,28)
            and layout.positions["math387r/_matherr",4]==site-28
            and layout.mods["math387r/_matherr"].segments[4].name=="_DATA"
            and [v for v,t in layout.img.relocs() if t==3 and layout.img.u32_va(v)==BRIDGE]==[site]
            and fields.get(site)==dict(site=site,name="__matherr",frame=[5,None],method=6,
                relative=False,add=0,target=BRIDGE,evidence=[MTHERR,1,0]), "wrong D55 pointer")
    require(fields.get(BRIDGE+1)==dict(site=BRIDGE+1,name="matherr_",frame=[5,None],method=6,
            relative=True,add=0,target=0x402ab8,evidence=["closed","matherr_"]), "wrong D55 rel32")
    return fields[site]


def derive(state,img,funcs,db,closed):
    require(db.status.get("matherr_")=="matched" and db["matherr_"]==0x402ab8
            and db["matherr_"] in closed, "unproved matherr")
    paths,mods,pins = extract()
    bases,candidates,keys = select(img,paths,mods)
    layout = Layout(img,mods,bases,db["matherr_"])
    layout.validate_runs(state["certificates"]["SEGMENT_STRICT"]["CONST2"]["end"],candidates)
    game = [(int(r["va"],16),r["size"]) for t in state["tus"].values() for r in t.get("data",{}).values()]
    parts,fields = [],{}
    end = 0
    for (k,i),a in sorted(layout.positions.items(),key=lambda x:x[1]):
        s = mods[k].segments[i]
        if not s.size:
            continue
        require(end<=a and all(v+n<=a or v>=a+s.size for v,n in game), "runtime collision "+k)
        end = a+s.size
        rows = layout.check(k,i,a)
        fields.update((r["site"],r) for r in rows)
        parts.append(dict(member=k,index=i,segment=s.name,va=a,size=s.size,
                          witnesses=layout.witnesses[k,i]))
    ties = layout.disambiguate(fields)
    ties["00492e00"] = review_matherr(layout,pins,funcs[BRIDGE],fields)
    for a in AMBIGUOUS:
        for k in candidates[a]:
            layout.check(k,code(mods[k]),a)
    entries,remaining = {},{}
    scanned = libscan.normalized_functions(img,funcs)
    require(BRIDGE not in scanned and MTHERR not in bases, "competing D55 owner")
    owners_by_member = {**bases,MTHERR:layout.positions[MTHERR,1]}
    for a in sorted(scanned | {BRIDGE}):
        f = funcs[a]
        b = a+f["size"]
        va = f"{a:08x}"
        require(f["kind"]=="runtime-library" and f["eligible"], "ineligible runtime start")
        if a in AMBIGUOUS:
            remaining[va] = dict(size=b-a,alternatives=sorted(candidates[a]))
            continue
        owners = [k for k,v in owners_by_member.items() if v<=a and b<=v+mods[k].segments[code(mods[k])].size]
        require(len(owners)==1 and owners[0] in f["members"], "wrong runtime owner "+va)
        k, = owners
        m,v = mods[k],owners_by_member[k]
        i = code(m)
        starts = sorted({v+o for _,j,o,_ in m.publics if j==i}|{v+m.segments[i].size})
        require((a,b) in zip(starts,starts[1:]), "incomplete PUBLIC "+va)
        rows = [fields[v+x.off] for x in fixups(m,i) if a-3<=v+x.off<b]
        require(rows and all(a<=r["site"]<=b-4 for r in rows), "straddling or missing field")
        if any(r["target"] is None for r in rows):
            remaining[va] = dict(size=b-a,unresolved="_WinMain@16")
            continue
        entries[va] = dict(member=k,base=v,end=b,size=b-a,fixups=rows,
                           publics=sorted(n for n,j,o,_ in m.publics if j==i and v+o==a),
                           highlow=sorted(r["site"] for r in rows if not r["relative"]))
    require(set(remaining)=={f"{v:08x}" for v in OPEN} and len(entries)==307
            and sum(r["size"] for r in entries.values())==37988, "D37 reviewed scope changed")
    return dict(profile="wc110",oracle=sha256_bytes(img.data),inventory=state["inventory_sha256"],
                pins={k:pins[k] for k in sorted(keys|DEPENDENCIES)},placements=parts,
                identities=ties,STRICT=entries,RELOC_NORMALIZED=remaining)


def protect(saved,fresh):
    require(saved==fresh, "D37 publication missing, stale or changed")


def subtotal(fresh):
    strict = fresh["STRICT"]
    return dict(members=len({r["member"] for r in strict.values()}),
                **{level:dict(entries=len(fresh[level]),bytes=sum(r["size"] for r in fresh[level].values()))
                   for level in ("STRICT","RELOC_NORMALIZED")})

