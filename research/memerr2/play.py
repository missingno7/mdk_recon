"""Link playbuild with the proposed sources. No execution."""
from lane import common,work,copies,idata,cc,private
import playbuild
playbuild.OUT=work
playbuild.compiler_directory=private
old=playbuild.compile_unit
def unit(root,tu,obj,record):
    p=copies/tu.split("/")[-1]
    if tu=="play/views.c":
        # Independent pre-existing spelling drift. Use a diagnostic copy only.
        path=work/"diagnostic"/tu
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes((root/tu).read_bytes().replace(b"g_timing.g_frame_ticks",b"g_timing.ticks")
                         .replace(b"g_timing.g_frame_dt_ticks",b"g_timing.dt_ticks"))
        return old(work/"diagnostic",tu,obj,record)
    if tu=="play/st4.c":
        prof=cc.profile(cc.default_profile(tu))
        rc,log=cc.compile_one(copies/tu,obj,prof["flags"],prof["install"],prof["tool"],
                              extra_include=(root/"play",),as_name="st4.c")
        assert not rc,log
        return True
    if tu.startswith("src/main/") and p.is_file():
        class Source:
            def __truediv__(self,key):
                assert key==tu
                return p
        return old(Source(),tu,obj,record)
    return old(root,tu,obj,record)
playbuild.compile_unit=unit
raise SystemExit(playbuild.build(common.ROOT,work/"play",common.load_json(idata.RESEARCH/"inputs.json")))
