# MDK historical search comparison

**Use matchkit first for an unattended draft.** It solved 49/161 against 22/161 for bsearch. Running both found 57 (35.4%) at up to twice the budget. This is one run on past fixes with known-good surroundings. It does not estimate the success rate on open functions.

| Search | Solved | Only here | Median seconds on successes | Median on 14 shared |
|---|---:|---:|---:|---:|
| matchkit relay | 49 (30.4%) | 35 | 2.3 | 1.0 |
| MDK bsearch | 22 (13.7%) | 8 | 2.65 | 3.08 |

104 solved by neither. The published 44 versus 17 compared two matchkit versions. This rerun used 8853e41 and no old-engine arm. The published case manifest was unavailable, so equal counts do not prove identical membership.

## Case and time controls

- MDK 7879c0a, Watcom 11.0. map.py reads config/toolchain.json from that commit, including base-d2 for tr_alcmd.c (D23), compiler SHA, src/include, H and H/NT. history adds the TU directory. No tr_alcmd.c case survived.
- history --any found 411 candidate histories and 165 usable earlier bodies. Both engines ran all 165. Filtering with **7879c0a:recovery.json** gives 161 accepted Watcom cases. Three movie functions were accepted under MSVC 4.2 and init_direct_input was RELOC_NORMALIZED. All four missed on both. The movie scratch copies initially lacked two local headers and got fresh runs with them.
- Every current TU equalled the exported TU after newline normalization. The shared checkout advanced during testing. The bsearch change added reference logging only for code=True, unused by this search. The live ledger later changed, hence the pinned filter.
- First five checks passed before timing. Matchkit trims alignment and masks OMF fixups. 158/161 compiled targets directly equalled the masked oracle prefix. Resolving four rel32 fields from ledger VAs gave equality on the remaining three (audit.json). STREAM_Draw jumps into STREAM_HandlePlayer+787. Recursive calls in intersect_bsp_node and cyl_bsp_coll_node leave nonzero bsearch scores (4 and 8) even on accepted code. Neither solved either, so dropping them gives 49 vs 22 on 159.
- Each engine got **60 wall seconds on one logical CPU per case**, at most eight cases concurrently, fresh processes, default seeds. Windows denied multiprocessing.Pool named pipes. history_pool.py runs history.main with a file-backed subprocess pool, unchanged usable/solve, thread-slot affinity and jobs=1 inside relay. MDK's child inherits the same affinity. The shim redirects common.INFRA inside the lane.
- Native timers allow a batch to drain (max 65.4 s relay, 95.1 s bsearch). Count only successes by 60 s. No first confirmed success was late. Matchkit reports elapsed search through confirmation to 0.1 s. MDK times the first qualifying EXACT PROBE line from the flushed baseline, excluding offline confirmation. Small timing differences are approximate.
- For each earlier body spliced into the current TU, bsearch --probe saves zero-score candidates without writing to shared gate scratch. Recheck them in order using matchkit Functions.confirm with the same historical target and peer checks as relay. Of 27 cases with probes, four failed references (backdrop_setup, joy_axis, STREAMER_Draw2, profile_display) and DRAW_SortAndDrawPolyList changed DRAW_objects_. Probe mode can continue past a hit and caps saved candidates. These are historical search solves, **not STRICT proofs**. No publication gate ran.

## Exclusive successes

**MDK only (8)**  
COL_Reset, delayPoly, FAN_HandleFans, password_shift, STREAM_HandleLightBlob, STREAM_HandleGunter, alien_target_place, create_bullet.

**Matchkit only (35)**  
d3d_submit_fan, backdrop_setup, CHUNK_CreateTriangle, ENDLEV_HandleDamp, gf_text_bigcen_zoom, HUD_ReadBitmaps, MDK_UpdateGameTimer, joy_axis, map_item, arena_aliens, door_play_sound, handle_pendulum_alien, resume_alien, dir_to_obj, move_hide, thome_turn2, thome_weak, damp_visible_loc, bounce_alien, angle_to_me_alien, alien_get_buddy, troll_alien, reset_bullet_camera, BulletMoveNormal, BulletMoveGrenade, bullet_grenade_explode, activate_pickup, CreateCowDrop, DRAW_SortAndDrawPolyList, SoundInit, make_xform_deg, make_xform_deg_xz, make_xform_deg_xyzs, make_xform_deg_xzs, make_rform_deg_xy.

## What to use

- Matchkit automatically builds templates, climbs and then searches a population. It can replace calls and combine control-flow and expression rewrites. make_xform_deg replaces three sincos_deg calls with sincosd. ENDLEV_HandleDamp also switches that helper. HUD_ReadBitmaps reverses the branch and chains zero stores. Review logic changes. Related helper fixes are correlated.
- Keep bsearch for MDK-specific follow-up, especially casts, temporaries and terminal indices. COL_Reset uses the loop exit i instead of NODE_COUNT - 1. delayPoly casts the comparison operand to double. create_bullet introduces an int temporary and widens a product. password_shift adds implausible double casts, a reason to minimize and review. These examples describe hits, not proven minimal edits.
- MDK has direct PE scoring, project symbol and data bindings, a saved beam, stack-home walk and gate integration. The history runner lacks those project checks. Keep round.py for hand-written causes and forms.py for designed alternatives. forms.py requires a template and has no automatic template mode, so no third arm. MDK lacks matchkit's automatic template-to-population workflow.

## Compile cost

One TU (d3d_execute.c), same core, compiler objects already constructed. Time from source staging through reading the object and scratch cleanup, excluding OMF parsing. Python audit hook counted shutil.copyfile. First MDK compile 50.069 ms, zero copies. First matchkit compile 334.136 ms, 377 copies. Ten alternating warm repeats had medians 42.942 and 43.196 ms respectively, zero copies in both. MDK permute_build.Compiler uses INCLUDE directly. Matchkit caches staged headers per worker. No repeated header-copy saving to recover here.

## Commands from repo root (PowerShell)

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
python build/bench2/map.py
python build/bench2/history_pool.py make build/bench2/cases . 7879c0a - --any --tools build/bench2/tools.json --jobs 8
python build/bench2/check.py
python build/bench2/history_pool.py run build/bench2/cases/cases.json --seconds 60 --jobs 8 --out research/search_bench2/matchkit.json
python build/bench2/compile_time.py
python build/bench2/ours.py 0
python build/bench2/ours.py (1..164) > build/bench2/ours.log
python build/bench2/ours.py 135 136 137
python build/bench2/validate.py
python build/bench2/audit.py
python build/bench2/refs.py
python build/bench2/stats.py
~~~

history_pool imports build/p4/aid2/tools/probes/history.py. The per-case invocation under ours.py is
~~~text
python tools/bsearch.py TU PUBLIC=VA --src W/input.c --jobs 1 --minutes 1 --fresh --probe --out W --key run
~~~
W is the absolute build/bench2/ours/INDEX directory. PYTHONPATH points at build/bench2/shim and BENCH_SLOT is 0 through 7. JSON rows in ours, matchkit and audit follow cases.json order. checks and compile contain the preflight and compile measurements.
