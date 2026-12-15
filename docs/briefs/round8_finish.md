# Lane r8fin: turn search hits into natural source

Write only in `candidates/r8fin/` and `build/r8fin/`. Never edit src/, tools/, config/, docs/, research/ or
recovery.json. Never commit, never run promote.py --publish. Never touch assets/. Leave no background processes.
Another process is using the CPU heavily; do not stop it.

`tools/bsearch.py` found source variants whose compiled body equals the original byte for byte. The edits are
mechanical and sometimes ugly (`int value = pointer`, `(double)` around an integer). Your job is to write the most
natural C that still matches, and to prepare it for publication.

Inputs: `build/bsearch/s1/<va>/` holds hit*.c (STRICT in the full TU) or bind*.c / best.c (bytes equal, a relocation
target or ownership check open). min1.c, where present, is a reduced version; otherwise run
`python tools/bsearch_min.py TU name_=VA build/bsearch/s1/VA/hit1.c ... --src START.c`. START is src/ unless noted.

| VA | Function | TU | State | Known |
|---|---|---|---|---|
| 00407f38 | COL_Reset_ | src/main/col_lut.c | STRICT | `free_nodes = nodes; nodes[i].child[0] = NULL;` after the loop |
| 0040e5f4 | DRAW_SortAndDrawPolyList_ | src/share/drawobj.c | STRICT | a local `matdef **textures` used both for the save (`textures = materials.active_textures; previous_textures = textures;`) and in the loop (`textures = record->textures; materials.active_textures = textures;`) with the existing order `previous_textures, textures; int i; item, record; tri; vertices; effect` scored exact |
| 00471ea4 | d3d_submit_fan_ | src/d3d/d3d_execute.c | STRICT | scale_u/scale_v declared inside the else block that uses them, and a separate counter for the last loop |
| 00407048 | CHUNK_DrawBlit_ | src/main/chunks.c | STRICT | `w = (width * scale) >> 9`, height read into a local before `p[0].sx`, `h` computed after it |
| 00471290 | d3d_set_material_ | src/d3d/d3d_execute.c | bindings open | a no-op float cast on two integer stores; find the natural cause (temporary, field or variable type) |
| 00404690 | blit_scaled_to_frame_ | src/share/blit_scale.c | bindings open | |
| 00475868 | backdrop_setup_ | src/d3d/gfxtback.c | bindings + "unowned CODE prefix" | `height = (float)g_sky_height` |
| 0040a9e0 | ENDLEV_Init_ | src/main/endlev.c | bindings open; gate also reports peer ENDLEV_finit_ lost, find out why | |
| 00476afc | render_d3d_test_ | src/d3d/optd3d.c | 7 open code/CONST bindings | declaration order plus `test_angle = test_angle - ...` |

For each function:
1. Read the reduced change and work out what the compiler needed (usually: the value passes through one more local,
   a narrower scope, a separate loop counter, another declaration order, a different integer type).
2. Write several natural spellings of that and test them together. Fast test, about 0.2 s for many variants:
   `python build/p4/try.py VA SPEC.py`, where SPEC defines `V = [[(old, new), ...], ...]` (text replacements in the
   function body) and optionally `BASE = "path.c"`. It prints (size, score, differing bytes, distance, mask); 0 is exact.
   Choose what a 1997 game programmer would most likely have written. Types must be right; no `int` holding a
   pointer, no cast without a reason, no unused variable, no meaningless names (`value`, `temp`).
   Only if no natural spelling works after a real effort, report the least unnatural one and say so.
3. Put the result into a full copy of the TU under candidates/r8fin/src/<dir>/<file>.c. Two functions share
   d3d_execute.c: combine them. Remove the stale UNRESOLVED comment above the function but keep the line count
   before any `__LINE__` use unchanged.
4. Check with `python tools/pubmk.py candidates/r8fin/OUT.json src/<dir>/<file>.c=name_@va ...` (see its --help and
   earlier manifests in research/round7/) and `python -B tools/promote.py --batch ... --scratch build/r8fin` (dry run).
   For open bindings, work out each target's VA from the original relocation, find evidence, and write proposals in
   the form `research/round6/r6bind/` used for its accepted identities. For the two ownership questions, find the
   exact check that fails and what evidence would satisfy it. Do not change any verifier.

Report: `candidates/r8fin/REPORT.md` with, per function, the final spelling and why it is plausible, spellings
tested, dry-run result and any proposal. Final message: first line `STATUS: done | partial | blocked | failed`,
then at most 15 lines.
