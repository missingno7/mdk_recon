"""D37 live extraction and in-memory counterexamples."""
import copy
import unittest

import gate
import objcert
import runtime
import symbols


class Runtime(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        state = symbols.ledger()
        img,funcs,db = gate.context(state)
        cls.img = img
        # Unit fixture for the closed-game input. gate.verify proves closure.
        cls.proof = runtime.derive(state,img,funcs,db,{db["matherr_"]})
        paths,mods,_ = runtime.extract()
        bases,_,_ = runtime.select(img,paths,mods)
        cls.layout = runtime.Layout(img,mods,bases,db["matherr_"])

    def test_scope(self):
        self.assertEqual(runtime.subtotal(self.proof),dict(members=154,
            STRICT=dict(entries=307,bytes=37988),RELOC_NORMALIZED=dict(entries=3,bytes=262)))
        self.assertEqual(sum(len(r["fixups"]) for r in self.proof["STRICT"].values()),1542)
        self.assertEqual(set(self.proof["RELOC_NORMALIZED"]),{"004793e0","004793f3","0047c2e6"})

    def test_d55_identity(self):
        state = symbols.ledger()
        img,funcs,db = gate.context(state)
        entry = funcs[0x48420e]
        pins = self.proof["pins"]
        row = self.proof["STRICT"]["0048420e"]
        self.assertEqual((row["member"],row["publics"],row["end"]),
                         ("math387r/__mtherr",["__matherr"],0x484213))
        ptr = self.proof["identities"]["00492e00"]
        fields = {0x492e00:ptr,0x48420f:row["fixups"][0]}
        self.assertEqual(runtime.review_matherr(self.layout,pins,entry,fields),ptr)
        for change in (dict(offset=11633),dict(sha256="0"*64),dict(archive="0"*64)):
            bad = dict(pins)
            bad[row["member"]] = dict(bad[row["member"]],**change)
            with self.assertRaisesRegex(ValueError,"wrong D55 member"):
                runtime.review_matherr(self.layout,bad,entry,fields)
        with self.assertRaisesRegex(ValueError,"wrong D55 PUBLIC"):
            runtime.review_matherr(self.layout,pins,dict(entry,members=["math387r/_matherr"]),fields)
        with self.assertRaisesRegex(ValueError,"wrong D55 pointer"):
            runtime.review_matherr(self.layout,pins,entry,{0x48420f:fields[0x48420f]})
        with self.assertRaisesRegex(ValueError,"wrong D55 rel32"):
            runtime.review_matherr(self.layout,pins,entry,
                                   {**fields,0x48420f:dict(fields[0x48420f],target=0x402ab9)})
        # A claiming game contribution cannot share even one byte with the callback.
        state["tus"]["competitor"] = dict(data={"x":dict(va="00484212",size=1)})
        with self.assertRaisesRegex(ValueError,"runtime collision math387r/__mtherr"):
            runtime.derive(state,img,funcs,db,{db["matherr_"]})

    def test_d55_linked_fields(self):
        layout = copy.copy(self.layout)
        layout.matherr += 1
        with self.assertRaisesRegex(ValueError,"byte mismatch"):
            layout.check("math387r/__mtherr",1,0x48420e)
        layout.img = copy.copy(self.img)
        layout.img.relocs = lambda: ((v,t) for v,t in self.img.relocs() if v!=0x492e00)
        with self.assertRaisesRegex(ValueError,"relocation sites differ"):
            layout.check("math387r/_matherr",4,0x492de4)

    def test_loss(self):
        state = symbols.ledger()
        for key in ("runtime-library","certificates"):
            with self.assertRaisesRegex(ValueError,"missing D32 or D37"):
                gate.verify({k:v for k,v in state.items() if k!=key})
        with self.assertRaises(ValueError):
            runtime.protect(None,self.proof)
        for key in ("pins","STRICT","RELOC_NORMALIZED","identities","placements"):
            saved = copy.deepcopy(self.proof)
            if key=="placements":
                saved[key].pop()
            else:
                saved[key].popitem()
            with self.assertRaises(ValueError):
                runtime.protect(saved,self.proof)

    def test_stale(self):
        state = symbols.ledger()
        with self.assertRaisesRegex(ValueError,"unproved matherr"):
            runtime.derive(state,*gate.context(state),set())
        for key in ("inventory","oracle","profile"):
            with self.assertRaises(ValueError):
                runtime.protect(dict(self.proof,**{key:"changed"}),self.proof)
        for key in ("target","site","add","evidence"):
            saved = copy.deepcopy(self.proof)
            next(iter(saved["STRICT"].values()))["fixups"][0][key] = None
            with self.assertRaises(ValueError):
                runtime.protect(saved,self.proof)

    def test_conflicting_witness(self):
        key = ("clib3r/segdefns",3)
        with self.assertRaisesRegex(ValueError,"conflicting placement"):
            self.layout.place(key,self.layout.positions[key]+1)

    def test_segments(self):
        for name in ("BEGTEXT","_NULL","XI","YI","DATA32"):
            parts = [p for p in self.proof["placements"] if p["segment"]==name]
            a,b = parts[0]["va"],parts[-1]["va"]+parts[-1]["size"]
            sites = sorted(v for v in self.img.reloc_sites() if a<=v<b)
            data = bytearray(self.img.read_va(a,b-a))
            objcert.extent(self.img,a,b,data,sites)
            data[0] ^= 1
            with self.assertRaisesRegex(ValueError,"byte mismatch"):
                objcert.extent(self.img,a,b,data,sites)
            if sites:
                for wrong in (sites[:-1],sites+sites[:1]):
                    with self.assertRaisesRegex(ValueError,"sites differ"):
                        objcert.extent(self.img,a,b,self.img.read_va(a,b-a),wrong)

    def test_wrong_callback(self):
        k = "clib3r/chipa32"
        p = self.layout.positions
        key = k,runtime.code(self.layout.mods[k])
        p[key] += 1
        try:
            with self.assertRaisesRegex(ValueError,"byte mismatch"):
                self.layout.check(k,5,p[k,5])
        finally:
            p[key] -= 1

    def test_unsupported(self):
        k = "clib3r/strdup"
        m = self.layout.mods[k]
        i = runtime.code(m)
        f = runtime.fixups(m,i)[0]
        old = f.loc
        try:
            f.loc = 1
            with self.assertRaisesRegex(ValueError,"unsupported fixup"):
                self.layout.check(k,i,self.layout.positions[k,i])
        finally:
            f.loc = old


if __name__=="__main__":
    unittest.main(verbosity=2)
