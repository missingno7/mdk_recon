"""Synthetic BSP checks on reconstructed C only. Run from mdk_recon with python -B."""
import os
from pathlib import Path
import subprocess

work = Path("build/test1").resolve()
work.mkdir(parents=True, exist_ok=True)
(work / "probe.c").write_text(r'''
#include <stdio.h>
#include "bsp.h"
typedef BspNode *Query(Point3D *, Point3D *, BspNode *, Triangle *, Point3D *, Point3D *);
extern Query intersect_bsp, intersect_floor_bsp;
Triangle *intersect_bsp_gettri(void);

int main(void) {
    Point3D vertices[] = {{0,0,0},{4,0,0},{0,4,0}};
    Point3D a = {1,1,1}, b = {1,1,-1}, out;
    BspNode root = {0}, *node;
    Triangle tri = {0};
    int i, hit;
    root.pln.C = 1;
    root.negidx = root.posidx = -1;
    root.samecnt = 1;
    tri.t2 = 1;
    tri.t3 = 2;
    for (i = 0; i < 4; ++i) {
        /* Regular crossing, endpoint, excluded face, hidden but collidable floor. */
        b.z = i == 1 ? 0 : -1;
        tri.extra.flags = i == 2 ? 0x20 : i == 3 ? 0x10 : 0;
        out.x = out.y = out.z = 99;
        node = (i == 3 ? intersect_floor_bsp : intersect_bsp)(&a,&b,&root,&tri,vertices,&out);
        hit = i == 0 || i == 3;
        if (node != (hit ? &root : NULL) ||
            intersect_bsp_gettri() != (hit ? &tri : NULL) ||
            out.x != (hit ? 1 : 99) || out.y != (hit ? 1 : 99) || out.z != (hit ? 0 : 99)) {
            fprintf(stderr, "BSP case %d failed\n", i);
            return 1;
        }
    }
    puts("4 synthetic BSP checks passed");
    return 0;
}
''', encoding="ascii")

wc = Path(r"C:\tools\watcom-11.0")
env = dict(os.environ, TMP=str(work), TEMP=str(work), TMPDIR=str(work),
           WATCOM=str(wc), INCLUDE=f"{wc}/H;{wc}/H/NT")
def run(*args):
    subprocess.run(args, cwd=work, env=env, check=True)

units = [r"..\..\src\share\ray_test.c", r"..\..\src\main\interbsp.c", "probe.c"]
inc = r"..\..\src\include"
for unit in units:
    run(wc/"BINNT/wcc386.exe", "-zq", "-bt=nt", "-mf", "-5r", "-s", "-oaxt", "-of+",
        "-fpi", "-i=" + inc, unit)
run(wc/"BINNT/wlink.exe", "option", "quiet", "format", "windows", "nt", "runtime", "console",
    "libpath", wc/"lib386", "libpath", wc/"lib386/nt", "name", "wcprobe",
    "file", "probe.obj,ray_test.obj,interbsp.obj")
run(work/"wcprobe.exe")
run("gcc", "-O2", "-I" + inc, *units, "-o", "gccprobe.exe")
run(work/"gccprobe.exe")
