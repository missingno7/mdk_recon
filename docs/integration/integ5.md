# Integration round 5 · main/tr_alcmd.c

## Verified outcome

One published D19 batch added 11 STRICT functions, 3,279 bytes and one TU. Seven closed functions account for 1,199 bytes and four pending-binding functions for 2,080. No newly held boundary, data contribution, self-edge, ABI amendment, inventory change or tool edit. No commits. The interpreter is withheld. The normalized input control and the reviewed source have different verdicts.

Fresh `python tools/status.py` before and after the batch, in before.json and after.json. TUs increased from 97 to 98.

| Class | Before functions | Before bytes | After functions | After bytes |
|---|---:|---:|---:|---:|
| STRICT | 813 | 184063 | 824 | 187342 |
| closed | 217 | 29431 | 224 | 30630 |
| pending-binding | 596 | 154632 | 600 | 156712 |
| RELOC_NORMALIZED | 24 | 5337 | 28 | 10397 |
| other | 333 | 305414 | 318 | 297075 |
| total | 1170 | 494814 | 1170 | 494814 |

## Per-function results

Reviewed uses all 27 addresses in reviewed.json. Ledger uses the same canonical source with only the published bindings, as gate.verify does. RN means RELOC_NORMALIZED. DIFF is the comparator's diagnostic for an unresolved row and includes missing placements. Only STRICT was published. The ledger sees four new RN functions. The full placement diagnostic has 15 RN peers totaling 12,908 bytes with 92 outstanding fields, plus the interpreter which differs in shape. See verdicts.csv for both controls, PC names, Mac confidence and individual evidence.

| VA | Source | Oracle bytes | Reviewed | Ledger | Closure or issue |
|---|---|---:|---|---|---|
| 00440300 | gosub_error | 132 | RN | DIFF | 2 fields, CONST |
| 00440384 | give_order | 588 | RN | DIFF | 2 fields, CONST |
| 004405d0 | give_order2 | 884 | RN | DIFF | 2 fields, CONST |
| 00440944 | get_var_ptr | 240 | RN | DIFF | 2 fields, _damp_vars _missing_var |
| 00440a34 | get_flag_ptr | 168 | RN | DIFF | 2 fields, _missing_flags |
| 00440adc | anim_find_localban | 172 | STRICT | STRICT | closed |
| 00440b88 | anim_resolve | 64 | STRICT | STRICT | closed |
| 00440bc8 | tcmd_alien | 103868 | UNRESOLVED | DIFF | 103860 compiled, case 56 and 186 comparisons |
| 0045a184 | alien_cyl_bsp_coll | 88 | STRICT | STRICT | closed |
| 0045a1dc | move_home_fix | 600 | RN | DIFF | 11 fields, CONST |
| 0045a434 | move_home_stuck_fix | 928 | RN | DIFF | 19 fields, CONST |
| 0045a7d4 | homeinxy | 1696 | RN | DIFF | 6 fields, CONST |
| 0045ae74 | homeinxyz | 2132 | RN | DIFF | 5 fields, CONST |
| 0045b6c8 | toper_alien | 3536 | RN | RN | 10 fields, _target_position CONST thome_weak_ |
| 0045c498 | ALIEN_BlowPartOffNoBlood | 120 | STRICT | STRICT | pending-binding |
| 0045c510 | ALIEN_BlowPartOff | 1168 | RN | RN | 5 fields, CHUNK_SetupTempDebris_ CONST |
| 0045c9a0 | run_state | 232 | RN | RN | 21 fields, _scratch_object |
| 0045ca88 | find_named_enemy | 124 | RN | RN | 1 fields, CONST |
| 0045cb04 | find_max_id | 132 | STRICT | STRICT | closed |
| 0045cb88 | find_door_alien | 288 | STRICT | STRICT | closed |
| 0045cca8 | gen_blit_alien | 324 | RN | DIFF | 1 fields, CONST |
| 0045cdec | gen_alien | 372 | STRICT | STRICT | pending-binding |
| 0045cf60 | Alien_CheckTouchDamage | 480 | STRICT | STRICT | pending-binding |
| 0045d140 | special_130 | 1108 | STRICT | STRICT | pending-binding |
| 0045d594 | edge_intersection_parameter | 320 | STRICT | STRICT | closed |
| 0045d6d4 | solve_quadratic | 156 | RN | DIFF | 3 fields, CONST |
| 0045d770 | GenerateBLUPos | 135 | STRICT | STRICT | closed |

## Source and controls

- `python build/integ5/validate5.py` applied the exact action.diff hunk to a private copy of build 99, checked against build/align/wide_explicit.c and invoked research/align/validate.py's check with scratch paths redirected. The first blockdiff invocation lacked the JSON and previous-object arguments. The corrected run produced validation.json. Automatic base-d2, 120055 CODE bytes, SHA-256 aa6534c94d71f69d1269358f353822e826ff8211a4943e748d71fd7b240039bd. All 3467 block offsets and sizes agree. With placements 3304 matched and 163 had unknown references. One gain at 004507eb, no losses, 279 table entries checked. Interpreter 103868 bytes RN, 270 fields. Peers 10 STRICT and 16 RN.
- Reconstructed macros read operands, advance the bytecode cursor, check stack depth, save and restore state, select branches, update timers or compute movement. They expand to ordinary C. The four explicit branches after find_hide, move_hide, find_jump_set and find_jump_turngo test 43, 197, 221 and 229 respectively. No code bytes, forced alignment, inserted padding, placeholder cases or dummy locals added. The BLOWOFF diagnostics use SOURCE and the observed PC lines 6033 and 6094. The path is marked inferred. Headers retain existing PC layouts, including Player, Pickup, Damp, traversal sound slots and alien views. The new tr_alcmd.h packs the script, collision, command, local hit and teleport views at 1. The PC union for alternative command arguments is inferred. PS1 does not prove that PC declaration.
- `python build/integ5/stage.py --all` recorded the naming and type changes in renames.json and controls.csv. An initial build dropped the shatter externs and failed. Restoring their declarations fixed it. Shared layouts preserve the full RN control views.c and discharge 51 interpreter fields and one peer field. This control retains the two input empty tests for diagnosis only.
- **Rejected steering.** Case 56 used an empty test of operand < 0 and case 186 an empty test of ival. The oracle compares to zero at 004422d1 and 00443263, but the next hit point compare overwrites the first flags and the second calculation ends with an unconditional jump at 0044328a. Neither establishes the predicate or an action. Removing either alone produced 103864 bytes, both 103860, with the same 26 peer verdicts before promotion. Source retains the signed HP delta and consumes the speed mode byte. A disabled debug check would be speculation. No invented condition or padding was substituted. Only tcmd_alien at 00440bc8 has a shape difference with reviewed placements. Investigate these two source operations before attempting any permutation.

## Relocation evidence

`python build/integ5/audit.py` rebuilds both RN controls against the saved pre-batch catalog and checks each original operand and target. fields.csv covers all 364 missing fields from the explicit run, 270 interpreter and 94 peer. Every image-local site has a PE HIGHLOW. Every direct external call has an E8 and matching inventory caller. The callback has an inventory pointer reference. The 32 proposals agree on site counts, endpoints, addends, bases and supplied outside examples. identities.csv contains all individual sites and corroboration. These are diagnostic identities until supported by the gate. No candidate supplied oracle bytes.

Interpreter breakdown is 130 CONST, 45 BSS, 10 initialized local fields, 67 external HIGHLOWs and 18 external calls. After applying shared views 219 remain in the RN control, comprising 185 local, 14 shatter, two trigger and 18 call fields. The canonical DIFF interpreter cannot serve as a placement witness. All 92 remaining peer fields agree between the shared control and canonical placed run.

| Local unit | Base | Bytes | Image sites | DWARF | Evidence |
|---|---|---:|---:|---:|---|
| CONST | 00496c14 | 1348 | 194 | 1 | 161 offsets, full initialized bytes equal, one DGROUP occurrence |
| _DATA | 00491eac | 56 | 13 | 4 | Six offsets, full bytes equal, two DGROUP occurrences |
| _BSS | 0057fc30 | 830 | 67 | 4 | 21 offsets, uninitialized in range, no content proof |

- Bases follow from each original dword minus the full OMF addend. All agree within each segment, with no overlap against prior accepted data. See explicit_segments.csv and views_segments.csv for hashes. The duplicate initialized bytes prevent using uniqueness in a D15 exclusion retry. The ordinary all-site path has a separate debug contributor failure.
- _DATA +0 and +4 are the missing buddy variable and flags fallback slots at 00491eac and 00491eb0, with one and two fields. +8 at 00491eb4 is the 48-byte 3 by 4 transform. Ten fields include the three translation slots at segment offsets 14, 24 and 34 hex and its address passed to CHUNK_CreateSlime. The identity rows are real initialized data.
- _BSS +0 and +4 at 0057fc30 and 0057fc34 are yaw and position copied from Damp or a selected target. PS1 globals.json unit 11 supports dampyvpn and dampyloc. PC target_yaw and target_position are retained as DB link names. Six yaw and 40 position fields. +10 hex at 0057fc40 is the 814-byte scratch_object initialized and executed by run_state, 21 fields. Its original spelling is unknown.
- peer_sites.csv checks all 89 vm01a image sites by VA. Later CONST offsets increase by 936 as the interpreter enters the pool. The earlier implied 00496fbc for those fields reduces to 00496c14. Targets stay identical. Both controls reproduce vm01a's same nine debug references by source, target segment and offset. See explicit_debug.csv and views_debug.csv. Six .debug_info fields reference the six local objects, and three .debug_aranges fields reference the three bases. Their sources lack an image placement. object_data.infer returns unplaced contributing data segment on all three. No D15 quarantine can exclude these non-code sources. No D16 self pointers, D17 indexed exceptions or D18 ownership exceptions apply.
- promote.imply rejects a mixed row containing unproven object fields. No external hypotheses were seeded from unaccepted rows. The all-claims dry run stopped at gosub_error_. Only the 11-function batch was published.

## Identity decisions and confidence

The following are supported reconstructions. The field addresses and machine operands were verified independently. The spellings and inferred PC types remain hypotheses unless separately documented. The Mac crosswalk is research/mac/pc_names.csv. PS1 sources include globals.json, functions.json and types_render.h under research/ps1. tr_alcmd.h maps ten Mac peer spellings to reserved DB names. find_door_alien and solve_quadratic have medium Mac confidence. special_130 retains its DB label. edge_intersection_parameter describes the projected edge calculation. The blitter callback name is descriptive. All substitutions are recorded in verdicts.csv, renames.json and identities.csv.

| VA | Input | Reviewed source | Fields | Evidence |
|---|---|---|---:|---|
| 00406434 | sub_406434_ | CHUNK_CreateBubble | 1 | Mac high and direct PC call to inventory start |
| 00406b3c | sub_406b3c_ | CHUNK_CreateSlime | 1 | Mac high and direct PC call to inventory start |
| 0042d9c0 | sub_42d9c0_ | texture_set_frame | 2 | Two direct calls. PC picture_frame.c signature texture_set_frame(matdef *, int, float). Working name only. |
| 0045dbac | sub_45dbac_ | find_hide | 1 | Mac high and direct PC call to inventory start |
| 0045dfac | sub_45dfac_ | move_hide | 1 | Mac high and direct PC call to inventory start |
| 004603d4 | sub_4603d4_ | alien_wall_ad | 2 | Mac high and direct PC call to inventory start |
| 004605d0 | sub_4605d0_ | damp_visible | 3 | Mac high and direct PC call to inventory start |
| 00460730 | sub_460730_ | alien_visible | 1 | Mac high and direct PC call to inventory start |
| 00460a6c | sub_460a6c_ | find_jump_set | 1 | Mac high and direct PC call to inventory start |
| 00460d24 | sub_460d24_ | find_jump_turngo | 1 | Mac high and direct PC call to inventory start |
| 00460f00 | sub_460f00_ | alien_target_place | 1 | Mac high and direct PC call to inventory start |
| 00461024 | sub_461024_ | alien_target_fire | 1 | Mac high and direct PC call to inventory start |
| 004612e0 | sub_4612e0_ | angle_to_me_alien | 1 | Mac high and direct PC call to inventory start |
| 004614d0 | sub_4614d0_ | alien_get_buddy | 1 | Mac high and direct PC call to inventory start |
| 004d5358 | _shatter_velocity | bsphitdir | 8 | drawbsp.c _BSS +8. PS1 globals bsphitdir, SHATTER_SPEED in drawbsp.c. Three floats. |
| 004d5374 | _shatter_origin | bsphitpos | 6 | drawbsp.c _BSS +24 hex. PS1 globals bsphitpos, centroid subtraction at drawbsp.c:478. Three floats. |
| 00573a3c | _damp_vertical | DAMP_AIR.zvel | 7 | Damp +7c. Float accumulated with z impulse and copied to motion.z. Distinct from the function alias in mac_names.h. |
| 00573a80 | _damp_priority | DAMP_ANIM.priority | 5 | Damp +c0. Priority <9 gates animation 901 then becomes 9. |
| 00573b0c | _damp_forward | DAMP_AXES.forward | 2 | Damp +14c. Forward speed contributes to both rotated horizontal velocity components. |
| 00573b10 | _damp_side | DAMP_AXES.side | 2 | Damp +150. Side speed contributes perpendicular to forward speed. |
| 00573bd4 | _script_angle | DAMP_SLIDE.immunity | 4 | Damp +214. Case 244 sets/adds duration. Case 240 tests positive. tr_damp.c decrements immunity. |
| 00573be8 | _slide_active | DAMP_SLIDE.active | 2 | Damp +228. Tested before sliding_init and cleared on exit. |
| 00573bec | _slide_contact | DAMP_SLIDE.wind | 1 | Damp +22c. Set inside hot volume. DAMP_SLIDE.wind in tr_damp.h. |
| 00573c08 | _damp_push_x | DAMP_SLIDE.push_x | 4 | Damp +248. Accumulated horizontal impulse after yaw rotation or direct input. |
| 00573c0c | _damp_push_y | DAMP_SLIDE.push_y | 4 | Damp +24c. Paired horizontal impulse immediately before floor pointer. |
| 00573c14 | _slide_floor | STAND_PLANE | 1 | Damp +254. Adjacent to FLOOR_FACE. STAND_PLANE is tested as a pointer. |
| 00573c80 | _teleport_arena | damp_teleport.newarena | 4 | Damp +2c0. PS1 dampy_teleport.newarena. traverse.c:3038 and 3188 handle null and -1. |
| 00573c84 | _teleport_pos | damp_teleport.x/y/z | 9 | Damp +2c4. Three absolute or relative coordinates. PS1 dampy_teleport fields and traverse.c:3039. |
| 00573c90 | _teleport_yaw | damp_teleport.vpn | 3 | Damp +2d0. PS1 dampy_teleport.vpn. Last float passed to force_teleport in traverse.c:3039. |
| 0057432c | _script_items | player.pickups | 2 | Player +8. Stride 36, test type and sum number at +4. |
| 005743e0 | _script_item_count | player.npickups | 1 | Player +bc immediately after five 36-byte pickups. Loop bound. |
| 0057eac0 | _script_trigger | script_trigger | 2 | Case 13 requires cheat_mode and clears this dword. Independent store at 0042225a, field 0042225b. Descriptive only. |
| 00405b44 | CHUNK_SetupTempDebris_ | CHUNK_SetupTempDebris | 1 | Mac high and direct PC call to inventory start |
| 00416260 | sub_416260_ | blit_transparent_pixels | 1 | special_130 stamp.draw HIGHLOW. Inventory ptr_refs, BLITPASS input, skips transparent source bytes at 00416260. |
| 0045e448 | thome_weak_ | thome_weak | 1 | Mac high and direct PC call to inventory start |
| 00573b4c | _damp_vars | damp_vars | 1 | Selector 0 indexes four floats preceding damp_varflags. MAIN.SYM crosswalk in DB. |
| 00574464 | _alarm_sample | traverse_sounds.alarm_sample | 1 | tr_sounds.h +0x24 from traverse_sounds. Alarm played in toper_alien. |

### Accepted bindings

dependencies.csv lists every accepted dependency and reference. symbol_changes.json records 11 matched records and two hypotheses. Same-object call field 0045c4c0 targets the static ALIEN_BlowPartOff at 0045c510, consistent with the detail wrapper, command callers, allocation diagnostics and crosswalk. This is the only retained peer. At 0045d553 the absolute function pointer in stamp.draw targets the inventory start 00416260. `python tools/show.py 416260` shows fixed-point traversal and a conditional byte store consistent with a transparent BLITPASS callback. No claim is made for that assembly candidate. The pending rows also depend on earlier hypotheses for effects_detail, get_free_alien, enemies, player_bounds and hole width, height and bitmap. The other seven have closed references. There is no batch data map.

### Rule review requested

D15/D23 — Review whether non-image Watcom .debug_info and .debug_aranges contributors may be classified separately while retaining every mapped image obligation and all existing exclusion checks.

## Reproduction and follow-up

From the repository root with MDK_SCRATCH set to build/integ5 and PYTHONDONTWRITEBYTECODE set to 1, the executed sequence was as follows. The manifests are bound to pre-publication hashes. Do not republish them.

1. `python tools/status.py` saved before.json. The two candidate placement lists agree after adding the interpreter. No lane JSONL attempt logs were present.
2. Run the validation and source controls above. manifest.py saved the before state, installed the two reviewed source files and used `python tools/promote.py --base`. `python tools/promote.py --batch build/integ5/all.json` failed as recorded in all.log.
3. `python tools/promote.py --batch build/integ5/batch.json` produced dry.json. The same command with `--publish` produced publish.json, identical except for the publication flag. All 97 prior TU entries remain unchanged.
4. `python tools/symbols.py check` passed with 2021 records. `python tools/verify.py` verified 98 TUs and 824 STRICT, 29 held globally and zero separately restored. `python tools/progress.py --json` game totals agree with `python tools/status.py` in after.json. `python tools/loop.py src/main/tr_alcmd.c --tu src/main/tr_alcmd.c --placements build/integ5/reviewed.json --first 0` returned 1 for the unresolved functions. canonical.log and canonical/try.json retain the full comparison. Audit checked the ledger-only rebuild separately. Git diff whitespace check passed.

The next proof work is the DWARF contributor review and independent source evidence for the two unused comparisons. Recheck all local contributions and mixed external rows under any approved change. A repeated _DATA image alone cannot identify its placement.
