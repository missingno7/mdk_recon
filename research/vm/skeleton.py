"""Generate and compile synthetic whole-TU scaling controls. Run from repository root."""
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, 'tools')
import cc
import compare

OUT = Path('build/vm')
os.environ['MDK_SCRATCH'] = str(OUT)
COUNTS = (12, 13, 32, 33, 64, 65, 128, 129, 252, 253)


def source(n, repeat):
    yield """typedef unsigned char byte;
typedef struct { byte *pc; int count; float v[8]; } actor;
extern float adjust(float, int);
extern void post(actor *, float, int);
void step(actor *a)
{
    byte *p = a->pc;
    int op, i, limit = 0;
    float f;
    while ((op = *p++) != 255) {
        if (++limit > 1000) return;
        switch (op) {"""
    for j in range(1, n+1):
        yield f'        case {j}:'
        for k in range(repeat):
            idx = (k+j) % 8
            yield f"""            i = *p++;
            f = a->v[{idx}] + i * {j+k}.0f;
            if (i & {1 << (j % 7)}) f = adjust(f, {j+k});
            a->v[{idx}] = f;
            if (f < 0) post(a, f, {j});"""
        yield '            break;'
    yield """        default: a->count = -1; return;
        }
    }
    a->pc = p;
}
int pending(actor *a) { return a->count; }"""


def build(n, repeat, od):
    name = f'{"d" if od else "b"}{n}x{repeat}'
    src, obj = OUT/(name+'.c'), OUT/(name+'.obj')
    src.write_text('\n'.join(source(n, repeat))+'\n')
    flags = [x for x in cc.profile('base')['flags'] if not od or x != '-oaxt']
    if od:
        flags.append('-od')
    start = time.perf_counter()
    rc, log = cc.compile_one(src, obj, flags, as_name='main/scale.c')
    if rc:
        raise RuntimeError(log)
    mod = compare.object_module(obj)
    print(name, round(time.perf_counter()-start, 3), mod.publics, log[:200], flush=True)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True, parents=True)
    for od in (False, True):
        for count in COUNTS:
            build(count, 1, od)
        for count in (252, 253):
            build(count, 5, od)

