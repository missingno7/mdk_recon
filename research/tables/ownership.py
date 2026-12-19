"""Falsify unique ownership with a second full-TU D15 and D27a trial. No link."""
from pathlib import Path
from lane import common, work, dest, copies
import gate, promote, symbols

state = symbols.ledger()
ctx = gate.context(state)
def trial(tu,src):
    e = state["tus"][tu]
    at = {n:int(r["va"],16) for n,r in e["functions"].items()}
    b = gate.compile_checked(src,tu,e["profile"])
    proposed,rows,_ = promote.prepare(state,tu,b,at,ctx,symbols.load())
    data = proposed["tus"][tu]["data"]["_DATA"]
    assert data["sha256"]==common.sha256_bytes(ctx[0].read_va(int(data["va"],16),data["size"]))
    return dict(tu=tu,protected=len(at),data=data)

out = {"staged":trial("src/share/allocenm.c",copies/"allocenm.c")}
tu = "src/main/chunks.c"
text = Path(tu).read_text()
bias = "float x87_bias_12582912 = 12582912.0f;\nfloat x87_fixed16_bias = 103079215104.0f;\n"
src = work/"before_chunks.c"
src.write_text(text.replace("\n\n\n\n","\n"+bias+"\n",1))
try:
    trial(tu,src)
except ValueError as exc:
    assert "_BSS conflicting bases" in str(exc)
    out["before_BSS"] = str(exc)
else:
    raise AssertionError("revisit negative control")
# Let the BSS declarations keep their groups. Move the initializer and the
# two floats below those declarations, using blank lines to preserve __LINE__.
pointer = "static chunk *processing_chunk = 0;\n"
prefix = "static int blit_mat_count;\n"
other = text.replace(pointer,"").replace(prefix,prefix+bias+pointer).replace("\n\n\n\n","\n\n",1)
assert len(other.splitlines())==len(text.splitlines())
src.write_text(other)
out["alternative_only"] = trial(tu,src)
assert out["alternative_only"]["data"]["va"]=="004900f0"
assert out["alternative_only"]["data"]["size"]==12
common.dump_json(dest/"ownership.json",out)
print("Two possible _DATA contributions. Do not combine.")
