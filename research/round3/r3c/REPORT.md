# Round 3 r3c | main/tr_damp.c

## Integration

One new STRICT function, DAMP_HandleLooking_ at 004689c8, 412 bytes. The base Watcom 11.0 profile produces 26 STRICT entries in this TU, up from 25. All 25 previous resolved code hashes are identical. The batch dry run returned 1,091 STRICT and 380,637 bytes for the project with published=false. Eight targets remain UNRESOLVED. There are no new normalized, equivalent, or assembly claims.

Apply only `tr_damp.patch` at the repository root. `tr_damp.c` is the same complete LF source after application. `publish_manifest.json` is for that source at the reviewed base, with 26 claims and all 34 public placements reviewed. If integrating other work first, regenerate the manifest against the new base. I ran no publication or commit. The scratch copy was used to keep lock files and candidate source changes inside the lane.

| VA | Function | Oracle size | Before | Patch | Experiment | Experiment size | Open fields |
|---|---|---:|---:|---:|---:|---:|---:|
|004689c8|DAMP_HandleLooking|412|371|0|0|412|0|
|0046bf40|DAMP_ControlBomber|1188|946|946|927|1184|1|
|00467a70|damp_debug_keys|1292|1185|1185|902|1292|2|
|00469efc|DAMP_ApplyGravity|1436|1320|1320|13|1436|0|
|00469868|DAMP_CheckHang|1536|1028|1028|1028|1544|0|
|00468db8|DAMP_HandleSliding|1796|1641|1641|1413|1796|25|
|00466368|tmove_damp|3184|2839|2839|2799|3164|0|
|0046ac4c|DAMP_ControlSnowBoard|4684|4427|4427|3733|4644|5|
|004646a4|draw_damp|6032|5646|5646|3285|6016|106|

The three difference columns count unequal byte positions plus the length difference over the canonical extent and full candidate extent. I used the resolved diagnostic bytes including placeholders for missing targets, without masking. Open fields count four-byte references in the combined experiment. Offsets below are hexadecimal relative to the function start. Alignment shifts can dominate this measure. Only a verified STRICT comparison counts. `results.csv` uses the publication patch for after_diff_bytes, with separate columns for the combined experiment and lowest observed byte count. The latter can include worse instruction alignments.

## How to check

Run from the root with working directories under the lane. The placements cover all nine targets, including five needing explicit addresses to obtain diagnostics. The tool returns 1 for a TU still containing DIFF rows.

```powershell
python tools/try.py src/main/tr_damp.c --tu src/main/tr_damp.c --scratch build/r3c/t --placements candidates/r3c/placements.json --json
git apply --check candidates/r3c/tr_damp.patch
python tools/try.py candidates/r3c/tr_damp.c --tu src/main/tr_damp.c --scratch build/r3c/t --placements candidates/r3c/placements.json --json
```

`baseline.json`, `final.json`, and `experiment-build.json` are the full try receipts. `peer-check.json` records hash comparisons. For diagnostic experiments only, start with the supplied tr_damp.c, insert add_after_palette_include from `experiments.json` as new lines following the palette include, then replace each named definition from its void signature through the first closing brace in column one with its supplied string. Writing as LF recreates the source hash in experiment-build.json. The grouped debug state is an unproved layout probe. Keep the experiment out of accepted source.

The manifest was made with `python tools/pubmk.py candidates/r3c/publish_manifest.json src/main/tr_damp.c=DAMP_HandleLooking_@004689c8` and the main/tr_damp.c source stamp set to the candidate SHA-256. I copied src, config, tools, recovery.json and pinned extracted toolchain files into a private worktree, replaced only the candidate TU there and used read-only access to the original evidence. From build/r3c/m the successful dry run was

```powershell
python tools/promote.py --batch ../../../candidates/r3c/publish_manifest.json --scratch D:\Prog\mdk_recon\build\r3c\s --json
```

`promotion.json` holds the output. Earlier scratch paths triggered a CONST and _BSS obligation failure in untouched tr_alcmd.c. Direct repeated tests of that peer with unchanged inputs gave tcmd_alien_ size 103864 instead of 103868 in some directories and the correct size under s and pa. This is consistent with the path sensitivity in docs/questions.md. The first run past that check lacked the MASM toolchain in the mirror. I copied the pinned tools and reran the whole gate. No verifier, symbol, boundary, inventory, accepted state or toolchain edits.

## Evidence and search

I searched research, candidates and docs for the VAs and function names using Python because rg was unavailable. I used candidates/core28d/REPORT.md and capsule.md, choice2, ps1loc1, permtool3, regmatch1, wcctrace1, flags1 and Mac work alongside research/evidence1/matrix.csv. The core28d source variants were translated to current external names for comparison. Where possible I also replayed ps1loc1 patches and pt3 best0.diff hunks. The pt3 replays for gravity and drawing are partial because some old context no longer matches.

I used tools/semdiff.py rebuild and differences on all three full TUs. See `b-semdiff.csv`, `final-semdiff.csv` and `experiment-semdiff.csv`. Global and immediate substitutions often pair reordered instructions. I checked the surrounding loads and stores, including the two baseline field alerts. `sites.csv` lists actual oracle instruction VAs and operands. Labels marked hypothesis need independent confirmation. `unresolved.json` and `experiment-unresolved.json` list candidate fixup positions, which can move relative to those instructions.

`wcctrace.json` preserves replay validation, anchors, selected register decisions and the extra trace on the 13-byte gravity variant. The first differing instruction can have several possible owners. I used it to select experiments, without assigning certainty to a particular tie. `shape1.json` and `shapes.json` are tools/asmshapes.py window tests. Probe denotes the selected structural variant, core the translated core28d one and ps1 the earlier local-scope patch. A reachable window alone gives no whole-function guarantee.

`model.json` summarizes 17 single-worker v4 model runs. The stock regmatch1 exclusion list suppressed the targets before exploration, so a lane-only Python wrapper directed permute_model.listed to an empty exclusion list. Search and verification logic were unchanged. Runs used 36 iterations / 55 seconds initially and up to 110 / 95 on subsequent starts. Most unequal-size inputs exhausted the model quickly. Looking was confirmed on compile two. The close gravity start exhausted its iteration budget with 111 compilations including 90 duplicates. `trials.csv` records the separate guided C series, 1,486 measurements including controls and replays. Aligned edits sum the longer side of each differing instruction block with call and branch destinations suppressed. Their purpose is triage only.

## Target notes, smallest first

### 004689c8 DAMP_HandleLooking

Mac traceback +35f7c..36120 has the void signature. PS1 MAIN.SYM lines 3925..3958 give a register int lookok. The DOS demo at +3a104 updates animation within the active arms. The existing common-tail locals induced an extra load from 00573a80 at +11 and a register compare at +1d, shifting most bytes. There was no useful allocator anchor. Earlier choice2 work had assigned per-arm temporaries.

I tested ten forms including cold reads, a shared direct write, reversed assignments and alternative anim views. Writing the two globals inside each arm, animation before priority, restored EDX/ECX and the memory comparison. Shared direct updates lost the entry loads. This left six byte differences, all stack displacements. Declaring up before step fixed the homes. PS1 supports lookok, while the float declaration order is the matching natural spelling under D25a. The existing camera member was retained because the alternative view generated the same tested window.

### 0046bf40 DAMP_ControlBomber

Mac +395bc..39b08 and PS1 movedflags, start/dir/hit, t/dx/dy, enemy and the inner sound and bomb locals guided a replay of bf4010. The trace has axes in EDX over IR 10..650 and an EAX rather than EDI load at +63. Float x/y, inline reciprocals and separate clamps restore the 0x40 frame and the tested entry window. Narrowing the scopes alone did not. The 48 compiled variants included cached hit points or damage, increment order and float/double coordinates. Aligned edits fell from 89 to 63. A damage-first spelling scored 781 differing bytes at size 1176 but failed the intended +3a8 ESI hit-point load and +47a memory comparison. I retained the better aligned variant for diagnosis. The single +30c reference to 004920d8 looks like the PS1 static bomb sound name. An initialized pointer/string or an independent static-data map is needed.

### 00467a70 damp_debug_keys

Mac +34fcc..35488 calls this DAMP_HandleSpecialKeys. No PS1 match was available. The baseline trace has long-lived flag values in EDX and EBX and first aligns a register substitution at +ac. Starting from 7a705, I varied grouping of main.c state, reset capture, toggle idioms, message scope and sizes 108 and 100. The 100-character buffer and reset capture recover a 0x6c frame, 1292 bytes and no register-blind alerts. The entry saves ESI where the original saves EDI, and the toggle sequence around +2d8 still changes. The grouped state experiment treats 005742ec at +7c/+161/+37b as pause_enabled. That alias to the previous allow_flight label needs producer evidence. The two debug_display references at +337/+349 point at 00490c68. A separate display consumer or named static is needed. No overlay or binding was promoted.

### 00469efc DAMP_ApplyGravity

Mac +37574..37b30 and PS1 be4gravloc, zvel, zorig, check_alien, fanvel, i and nested dloc/minspd guided the lifetimes. Translated g12 cut 1320 differences to 112. Reversing the hard landing zero chain and clearing zvel explicitly on the soft path recovered a common tail and 1436 bytes with 34 differences. Restoring the complete PS1 order made the result worse. Declaration ordering reached 25.

Existing fields remove all four unbound references. Offsets +173/+3c9 read 005744b8, the FAN sample initialized in src/main/traverse.c at 1978. +21b/+225 read 00573a24/28, consistent with damp_loc.attachment and the contact mask written by trav_damp_collide in traverse.c around 2901..2923. The probe accesses the latter through DAMP_AIR.contact. This leaves 13 bytes. Replaying the near build shows i in EDX at IR 420..800, landed with all integer registers excluded at IR 50..1740, and stack-resident dz and old_z. The remaining oracle home vs probe pairs are

| Use | Oracle EBP offset | Probe EBP offset | Sites |
|---|---|---|---|
|landed|-1c|-18|+2e, +1d0, +3f6|
|old_z|-24|-1c|+1f0, +25f|
|chute intermediate|-2c|-3c|+82, +90|
|later intermediate|-34|-2c|+2ec, +303|

The last four bytes are the ordering of FSTP and INC EDX at +bf..+c2. Prefix, postfix, while and loop-body increments all issue INC first. The guarded do variant lost the end marker. Product order, tolerance lifetime, scalar declaration permutations and 504 further interleaved declarations with nested i and diff scopes failed to beat 13. The next useful evidence would be the stack allocator's temporary reuse order and scheduler ready set in this block.

### 00469868 DAMP_CheckHang

Mac +36eec..37488 and PS1 reachoffset, two triangle pointers, intersection parameters and the inner cylinder block informed 96 tests. In the baseline b occupies ESI at IR 1510..2490 with an ESI/EDI tie. The first wrong stack store is at +12. The l5 direct fabs test restores the +173 x87 load but worsens total differences. I varied a cached double normal, zero comparison, shared t/u, pointer scope, assignment order and cylinder scope. The 0xcc frame is still missing. One test reduced aligned edits from 204 to 197 while worsening raw bytes to 1337. The retained diagnostic ties 1028, grows to 1544 bytes, and introduces a misleading field pairing between +260 and candidate +2d2. The +4 word load is present earlier at candidate +25b, in SI. No member correction follows from that pair. Keep the baseline.

### 00468db8 DAMP_HandleSliding

Mac +3638c..36ab8 and PS1 xvel/yvel, static movevpn and inner push and facing calculations support separate lifetimes. The entry uses EDI instead of EAX, with the first aligned TEST at +19 and no unique source leaf. The s7 no-plane path first and direct proposal restore 1796 bytes and a 0x5c frame. Aligned edits fall from 209 to 108. A spill at +18a is absent. Across 96 variants, separate angle, half-step, face-vector scope and static samples failed to improve that result.

The 25 accesses split across 004920cc/d0 (BUTSLIDE and BUTBRAKE samples) and 0057ff8c/90/94 (two slope components and a heading). Examples are +14/+22, +bf/+b9 and +db. Lookup strings and the PS1 static support the roles. An independent ordered TU data and BSS layout or matching producer references would establish identities.

### 00466368 tmove_damp

Mac +335e0..341fc and PS1 tmove_damp1 give local sine/cosine, motion and collision scopes. The trace points to EDX in place of EAX at +c2. I replayed t9 with component stores, velocity and reset order, the miss branch first and independent fade logic. The original +fd store at field +48 and the +30 store are both present. The apparent field substitution was a scheduling alignment. The +b88 call targets the matched clear_key_bits at 00421900. Both +a81 and +ac8 use 004d0c10, the save_preview object also used in src/main/optsave.c at 74 and 101. Replacing the return_from_demo and last_thumbnail labels removes all three unknown fields. In 97 tests the two nested scopes give 93 aligned edits versus 192 initially. Raw minimum 2798 has 102 aligned edits. The selected 2799-byte difference keeps the better alignment, still 20 bytes short with the +c2 conflict.

### 0046ac4c DAMP_ControlSnowBoard

Mac +38264..39494 and PS1 movedflags, onfloor, ucontrol, path sampling and static timeofffloor guided the tests. The baseline trace has ECX for EBX at +e and axes in EDX at IR 30..2180. The b14 reuse of the probe reached a 0x140 frame while q055 produced a better raw difference. I varied initial flag order, start_y capture, path scope and heading timing in 96 builds. Putting axes first and capturing old Y restores EBX at +e, but the experiment retains a 0x14c frame and an extra load at +13. The five 004920d4 operations at +7cb/+7e8/+111b/+1130/+1136 fit board_airtime. Independent local static layout between the slide samples and bomber name would support that identity. The timing of BOARD_HEADING remains open.

### 004646a4 draw_damp

Mac +316dc..32f30 has a bsp_object pointer. PS1 supplies ifr, oldframe and inner costa, sinta, bwd, i and idx. The trace gives previous at -28 instead of -2c, and object stays in ESI over IR 20..11880. I combined the d12 separate modulo and comparison with PS1 scope, then varied nested surf and scaling types. The initial window and -2c home are recovered. The nested surf variant reduces aligned edits to 309 but shortens the extent further to 6008. Of ten reverse chute index expressions, separating the four-frame lead-in and two-frame correction reproduced ADD 4 at +ff7 and the -4 displacement at +ffc. The original expression used ADD 2 and +4, giving the same effective offset. The corrected probe still has 3285 differences with 320 aligned edits. No field alerts remain for this function.

The comparison at +d reads stereo_eye at 00490018. The eight reads at +62f/+667/+978/+9b0/+c60/+c6a/+c80/+c8a match traverse_sounds.footstep1..4 at 0057447c..88, independently initialized from FOOT1..4 in traverse.c at 1967..1970. The other 106 references remain open. The strongest groups are player and muzzle sprites and coordinates at 0057ff7c..88, step toggle at 00491f30, muzzle frame at 00492028 and depth at 004d0c08. The climb and jump tables are suggested by +e57/+e5e/+e85/+e8c and +110d/+11e1. Their candidate bases are 00491f34, 00491f74, 00492030 and 00492074. Confirm through independent sprite producers, table content and boundaries, and ordered original static records before binding. All sites and addends are in sites.csv.

