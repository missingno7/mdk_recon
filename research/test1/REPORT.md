# MDK behavioural reference tests

**Recommendation.** Keep one synthetic geometry check, add one timer sequence, then record one short traversal twice. Compare named values in order. Add a probe only when a difference or an untested rule calls for it.

## Facts from the two projects

Paths below are relative to the named checkout. Commit IDs identify history reviewed. Counts and outcomes in this section are reported by those projects. I did not run their games or tests.

### Aladdin definitive (e6ce7ee)

- The comparator landed in 3e35037. The hashed ROM runs under emulation. Read-only instruction gates sample RAM and registers at level ready, BEGIN, END and actual transfers. The two pad reads can see different values. The recording includes their clocks, history ID and terminal hash (verification/oracle/FORMAT.md:3-5,20-36,52-75).
- RUN tests clean entry and uninterrupted play. STEP imports one original BEGIN, checks the import, then runs K steps. Campaign carries state across death, pause and visits with exact poll and sound accounting (a3c4ac2, verification/replay/README.md:34-40,65-71,98-120). Ordered events expose causes, though state deltas can miss a projectile born and destroyed between samples (708fdc3, verification/events/README.md:28-49,62-69).
- A second emulator reproduced the compared fields for 9,009 Market ticks after synchronizing pad delivery and the boot-dependent seed. Only 1,057 of 1,062 pictures matched (verification/bizhawk/README.md:3-11).
- Small contact tests set health, support and timers directly (tests/game/contacts.cpp:20-61). The packet verifier withholds expected outputs and input tapes. Tests reject duplicated, reordered and unread requests (docs/verification.md:14-18,33-48, tests/test03_transport.py:53-60,67-76).
- Artificial triggers used repeat original observations and checked whether the intended contact actually occurred (verification/triggers/FOLLOWUP.md:3-14,64-72). In 1caaffc, sentinels caught a short switch scan. Six probes found held-frame art corruption even with equal state, sound and polls (verification/triggers/README.md:131-151).

### PRE2 definitive (8853713)

- The offline tracer (559f33d) wraps the verified C translation on its logical machine. It observes level loads, tick boundaries, nested sprite passes, sequences and audio. The independent native runner followed in bd7822c (verification/ref_trace.c:1-22, docs/VERIFICATION.md:3-26). Both sides could share a translation error (docs/BEHAVIOUR_COVERAGE.md:170-171).
- Keys and pause are scheduled in logical time. Some scenarios set state explicitly, e.g. checkpoint and boss energy before a real attack (verification/scenarios/boss02_defeat.scn:1-15). The slow clock at entry is pinned. End-of-tick pacing has explicit exclusions (docs/VERIFICATION.md:159-166).
- Compare short traces first, expand differing group hashes near the failure. The comparator shows order, first field, nearby records and unequal lengths (verification/README.md:75-87, verification/compare.py:246-284). Extended comparisons in b71be62 exposed camera indexing and fade initialization faults. Later checks also caught tracer defects (docs/VERIFICATION.md:250-270).
- Audit 8610e00 found that level05 missed the boss and forced exits supplied the answer. Walking out tested progression. From 11,279 short scenarios, 459 retained cases caught 214 of 300 injected faults, missing some one-tick boundaries (docs/BEHAVIOUR_COVERAGE.md:13-22,127-147,174-178).
- Reference observations select the corpus. Ordinary replay needs game data, but can drop the reference process, machine layout and raw slot numbers. It compares named facts through the end of both sequences (verification/behaviour/record.py:2-8,27-28, tests/behaviour/replay_test.cpp:1-10,345-376,592-601).

## MDK facts (bcc0566 checkout, static source unless marked run)

Source citations below use filenames relative to src/main/ unless prefixed. The pinned target is GOG MDKD3D.EXE, preferred base 0x400000 (config/oracles.json:162-175). Function proof and the Watcom 11 profile are described in README.md:21-44.

- main.c:107-146,191-208 sets x87 mode and polls before dispatch. Pause can skip traversal. keys.c:196-235 handles four keyboard words, live abort and edges. input.c:51-85 clears mouse and joystick in demo mode.
- savegame.c:892-914 reads DEMO, KEYS and RATE then seeds 12345. demo.c:81-117,123-149 also loads game data and polls during a wait. I found no demo-named file in assets/gog or assignment enabling recording in src/main (demo.c:37,140 only clears it).
- timer.c:7-9,48-138 derives rate in 120 Hz units, smooths dt, carries a remainder and bounds ticks. Demo playback still uses a live clock for draw decisions. traverse.c:3177-3193 updates timing near the end, before arena cleanup.
- traverse.c:2986-3055,3082-3089,3122-3130 has early returns, movement, fire, alien updates, scripts and camera, then drawing before platform contact and later random shake. trav_damp_collide changes attachment (traverse.c:2885-2917).
- Full saves assign IDs and omit transient pointers. The writer stores last_time_left, the reader assigns more.duration to it after traversal_init(2). Simple saves can raise health to 100 (savegame.c:451-497,524-555,615-634,699-744).
- Successful save draws two random values then reseeds. Load and even preview reseed to 12345. SAVE_RecordGame has an unresolved comparison comment (savegame.c:948-964,990-993,1020-1036). Do not invoke save or preview as passive instrumentation.

### Local experiment, synthetic only

Run `python -B research/test1/smoke.py` from the MDK root. It builds unmodified src/share/ray_test.c and src/main/interbsp.c with a tiny driver under build/test1. No assets, game executable, original DLL or DirectX required.

- Watcom 11 and GCC 12.2 each passed four calls on one triangle. A crossing hits (1,1,0), an endpoint misses, flag 0x20 excludes the face, and a 0x10 floor still hits. Checks include triangle identity and untouched miss output (smoke.py:15-40, interbsp.c:20-38,64-89,100-147).
- A deliberately wrong endpoint expectation failed at case 1 with exit 1 under Watcom. Restored checks passed. Initial WLINK system 386 lookup failed, resolved with explicit NT console format and library paths (smoke.py:51-61).
- Expectations come from geometry and reconstructed rules. This exercises neither retail execution nor the full game FP environment. Both builds use their own pointer widths.

## Inferences

- MDK's demo format suggests useful input boundaries. Assuming a ready-made deterministic replay or equating one presentation with one simulation step would hide poll, timing and contact differences.
- A full save is a useful starting condition only after checking loaded state. An uninterrupted run may differ from a reload by design. A shared error can survive two compilers and a later port.
- The sibling results justify separating gameplay, visuals and audio. Whole-memory dumps, a video oracle, PCM, exhaustive coverage accounting and a scenario language are unnecessary for the first gameplay question. Pictures remain valuable for rendering claims.

## Proposal

### Evidence and comparison

1. Keep input, observations and expected output separate. Label each observation **O** for independently captured MDKD3D, **H** for an instrumented historical source build, **N** for native, or **S** for a hand-derived check. Store producer and input origin separately. H using an O input still produces H output.
2. No O traces were produced here. Accept only separately supplied, provenance-checked observations from an authorized observer of the unchanged, hash-pinned image. Ask for passive samples on entry and return at the same boundaries, with actual device polls and timer readings. Map by loaded base plus VA minus preferred base. Starting points in config/symbols.json are traversal_action 0041d4d8 (52398-52402), timer_frame 0043a158 (51431-51435), camera, damp_loc and g_timing (16109-16113,20207-20211,27416-27420). Require validated field offsets. Unknown fields stay unobserved.
3. Save a small manifest with image or build hash, source revision, compiler flags, FP mode, data/config/save hashes, difficulty, level, initial state, observer version, interventions, fields and stop condition. Require two equal captures with the same consumed inputs before freezing a reference. Quarantine differing fields/runs. Keep O immutable. Compare O-H and O-N independently where available. H-N alone is regression evidence. None changes STRICT status.
4. For H and N use test-only caller probes outside the matching build. Buffer stored values and format offline to reduce FP spills and clock effects. Check an uninstrumented subsystem result against its traced run. At each poll substitute latched/down keyboard words after poll_keyboard (src/share/winkeys.c:30-72), plus raw mouse and joystick samples. Compare mapped controls, leaving device acquisition untested. Use a fresh process, same start route, settings, bindings and seed history. Check ready state before giving input.
5. Start with one ordered CSV per run, e.g. `visit,step,phase,ordinal,subject,field,value`. Count traversal invocations, including early exits. Mark pause, load, cutscene and transition separately. Use arena index, authored object index or spawn ordinal plus generation, geometry indices and script offsets. Preserve list order and null/sentinel distinctions.
6. A short lockstep diff suffices. Reject empty, truncated, extra, reordered or unused records and mismatched input requests. Print first key, field, both values and preceding input. Compare integers, events and stored float bits exactly first. Report native float deltas in ULPs separately. Allow a documented tolerance only per measured field, never for a changed hit, branch or tick. No automatic resync or updating expectations.

### Capture budget

Start with ready, traversal entry and return, plus ordered polls, timing and RNG. Add detailed rows only around the first divergence or a selected fixture.

| Boundary | Values to compare | Source anchors |
|---|---|---|
| Level ready | Level index and resolved level, skill, command size, spawn pose, arena names/count, active BSP counts, initial object order and timers | traverse.c:840-848,2079-2108,2116-2121,2152-2165,2621-2670 |
| Poll and time | Keyboard latched/down words, mouse deltas/buttons/wheel, joystick axes/buttons, mapped actions, clock samples, rate, scale, dt, ticks, remainder, draw flag | keys.c:2-3,196-235, input.c:51-85, control.c:57-86, timer.c:58-138 |
| Movement and contact | Position, previous position, velocity, yaw/pitch, jump/fall, floor, slide, arena, platform and health before/after movement and after late contact | tr_damp.c:483-487,574-610,731, traverse.c:2885-2917,3018-3028,3045-3053 |
| BSP | Query kind, endpoints, cylinder, slide limit, flags, node/face ID, plane, final point and ordered callbacks | interbsp.c:59-96, src/share/cyl_coll.c:45-90 |
| Camera and visibility | Eye, direction, up, scope, both 3x4 matrices, viewport, ordered arenas and admitted face/object IDs before reset. Separate draw bit 0x10 from collision bit 0x20 | src/include/camera.h:9-18, traverse.c:181-231,3082-3089,3253-3257, drawbsp.c:15-32,429-463 |
| Objects, AI, animation, events | Birth/death, pose, target, HP, command offset/opcode and next offset, pause timer, flags, eventState/position, path, animation ID, fractional/integer frame and sound crossing | tr_alien.c:126-165,908-951, tr_alcmd.c:502-527, savegame.c:459-469 |
| Weapons and damage | Fire, weapon, ammo, bullet owner/path, hit part, damage and HP change, occlusion and score | traverse.c:1720-1758,1803-1838, tr_bull.c:355-380,684-718 |
| RNG and sound | Reseeds and ordered rand results by consumer, sample ID, start/reuse/stop, restart, pitch, volume and outcome. Observe device completions separately | main.c:437,505-508, traverse.c:2629,3124-3129, 3d_sound.c:208-251,394-405 |
| Save/load | Packet order, sizes, checksum validity, restored IDs and next-step state. Exclude reserved bytes and host addresses | savegame.c:246-281,536-555,615-644,699-744,824-849 |

### First fixtures in order

1. **BSP now.** Keep the four checks above. Pure point_in_triangle and get_inter use caller data only (src/share/ray_test.c:5-59, interbsp.c:41-53). The BSP wrapper has shared scratch, so run serially. For a real query, freeze the pre-call geometry or reference it by data hash plus arena and flag changes, rebuild pointers locally and compare return and output separately. Never feed the recorded hit back into the query.
2. **Timer next.** From reset feed rates 4,5,7,0,20. Source prediction for ticks is 1,1,2,1,4 and remainders 0,1,0,0,0. Also compare smoothed dt bits. Compile only the unchanged timer_compute body and types in a scratch driver, excluding clock and display code (timer.c:9,26-31,48-56,121-138). Other pure candidates are matmult and matmult3x3 with noncommuting transforms, and relativeOffset/CREATE_PTR with null and base cases (src/share/xform3d.c:58-75,89-102, savegame.c:22-34). Isolate those functions from unrelated dependencies. No DirectX or original needed.
3. **First integrated window when a build is available.** From a clean traversal start record idle, forward, jump/release, landing and a short burst at a visible enemy. Replay without reseeding. Require observed floor loss/regain and target HP change to claim those cases. Split out a shot if the route misses. Feed the recorded rate at timer_compute on the timing update that produced it, with the initial timing captured separately. Test clock-to-rate separately using recorded time_ms calls (src/share/wintime.c:2-7). Derive controls and RNG results on each side. If only a single call is reproducible, label its narrower scope.
4. **Only then** branch that recording at a full save. Compare each build's reload to the corresponding reference reload and first few steps. Prioritize a state where duration and last_time_left differ. Include preview only if the reference used it.
