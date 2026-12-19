"""Static PE checks and historical-main control. Expected words only from pe.load."""
import csv
import re
import sys
import struct
from collections import Counter, defaultdict
from pathlib import Path
import cc
import idata
import pe
import playbuild
from common import ROOT, load_json, dump_json
sys.path.append(str(ROOT/"research/layout"))
import check_link


def audit(directory,root,new):
    playable = check_link.measure(directory)
    assert not playable["W1027"] and playable["highlow"]==18937
    if not new:
        return playable
    inputs = load_json(idata.RESEARCH/"inputs.json")
    paths = playbuild.sources(root,inputs["sources"])
    script = (directory/"play.lnk").read_text()
    assert "undefsok" not in script.lower()
    # Isolate D58. Reuse exactly the same objects and library for everything else.
    tu = "src/main/main.c"
    rec = load_json(root/"recovery.json")["tus"][tu]
    prof = cc.profile(rec["profile"])
    rc,msg = cc.compile_one(root/tu,directory/"original.obj",prof["flags"],
                            prof["install"],prof["tool"],as_name="main/main.c")
    assert rc==0,msg
    plain = script.replace("MDKD3D.","plain.").replace(f"file u{paths.index(tu)}.obj","file original.obj")
    plain = plain.replace(f"file u{paths.index('play/nocd.c')}.obj\n","")
    (directory/"plain.lnk").write_text(plain,encoding="ascii")
    _,wc = cc.install("wc110")
    idata.run(wc,directory,"wlink.exe",["@plain.lnk"],"plain")
    control = check_link.measure(directory,"plain.EXE","plain.log")
    import account
    return dict(playable=playable,original_main=control,paired=account.check(directory))
