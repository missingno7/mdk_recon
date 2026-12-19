"""Compile the native shared units with the port's MinGW warnings-as-errors flags."""
from lane import copies,work
import subprocess,os
env=dict(os.environ,TMP=str(work),TEMP=str(work))
flags="""-Wall -Wextra -pedantic -Werror -std=c17 -fno-strict-aliasing -fwrapv
-Wno-unused-parameter -Wno-unused-but-set-variable -Wno-unused-function
-Wno-sign-compare -Wno-missing-field-initializers -Wno-maybe-uninitialized
-DMDK_NATIVE -funsigned-char -Iport/include -Isrc/include -Iport""".split()+["-D__int64=long long"]
objects=[]
for path in [*sorted(copies.glob("*.c")),copies/"port/game/storage.c"]:
    obj=work/(path.stem+".o")
    extra=["-DMDK_SHARED_UNIT","-DMDK_UNIT_"+path.stem,"-include","fields.h"] if path.parent==copies else []
    subprocess.run(["gcc",*flags,*extra,"-c",path,"-o",obj],env=env,check=True)
    objects.append(obj)
joined=work/"native.o"
subprocess.run(["gcc","-r",*objects,"-o",joined],env=env,check=True)
report=subprocess.check_output(["nm","-g",joined],env=env,text=True)
for sym in ("msg","display_row","previous_mode"):
    lines=[line for line in report.splitlines() if line.endswith(" "+sym)]
    assert len(lines)==1 and " B " in lines[0],lines
    print(lines[0])
