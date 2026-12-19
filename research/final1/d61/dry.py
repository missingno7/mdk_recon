"""In-memory dry run of D61 on the current ledger: profile base-on for tr_damp.c, the staged tr_damp.c and winkeys.c.
Nothing in config/, src/ or the ledger is written.   python -B research/final1/d61/dry.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"tools"))
import cc, common, gate, promote, symbols
HERE = Path(__file__).parent
TU, KEYS = "src/main/tr_damp.c", "src/share/winkeys.c"
cfg = common.load_json(common.CONFIG/"toolchain.json")
base = cfg["profiles"]["base"]
cfg["profiles"]["base-on"] = dict(base, flags=base["flags"]+["-on"])
cfg["tu_profiles"][TU] = "base-on"
lane = ROOT/"build"/"d61"; lane.mkdir(parents=True, exist_ok=True)
common.dump_json(lane/"toolchain.json", cfg)
cc.CONFIG = lane
state, cat = symbols.ledger(), symbols.load()
build = gate.compile_checked(HERE/"tr_damp.c", TU, "base-on")
at = {n: int(f["va"], 16) for n, f in state["tus"][TU]["functions"].items()}
at["DAMP_ControlSnowBoard_"] = 0x46ac4c
proposed, rows, draft = promote.prepare(state, TU, build, at, gate.context(state, cat), cat)
kb = gate.compile_checked(HERE/"winkeys.c", KEYS, state["tus"][KEYS]["profile"])
kat = {n: int(f["va"], 16) for n, f in state["tus"][KEYS]["functions"].items()}
proposed, _, draft = promote.prepare(proposed, KEYS, kb, kat, gate.context(proposed, draft), draft)
_, strict, _ = promote.verify_proposal(proposed, {TU: HERE/"tr_damp.c", KEYS: HERE/"winkeys.c"}, draft)
row = strict.rows[0x46ac4c][1]
print("STRICT", len(strict), "pending", len(strict.pending), "D39", len(strict.d39["records"]),
      "| DAMP_ControlSnowBoard_", row["status"], row.get("closure"))
