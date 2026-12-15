# r7align | Conic sound and the next _BSS contribution

**Two-patch dry run passed.** Apply `3d_sound.patch` and `abortcon.patch` together against the 1,135-claim state at `d094e45`. The unmodified D39 walk now rounds `004d3a28` to `004d3a30` exactly. The new claim is `00403750 SOUND_ProcessConicSound_`, 812 bytes STRICT. The batch gives **1,136 STRICT / 401,923 bytes**, preserving all existing claims and 139 D39 consumers, adding one of each. No publication, change to accepted sources, inventory, tooling, or binding rule. The later +12 veto survives independently.

| Full TU | Prior STRICT | Proposed STRICT | _BSS bytes | OMF alignment before / after |
|---|---:|---:|---:|---:|
| main/3d_sound.c | 30 | 31 | 7,888 | 4 / 4 |
| main/abortcon.c | 6 | 6 | 4 | 4 / 16 |

`verification.json` pins both source pairs, toolchain, inventory, ledger and symbols. `results.csv` separates the one gain from the six protected menu functions. `batch.json` is the batch receipt. `d39.json` records a second replay from the actual root, including the individual placement and reader outcomes. `publish_manifest.json` is for the integrated tree.

## Function evidence and classification

The sound patch and source are the unchanged r7conic solution. The accepted source rebuilt with `tools/try.py` has 69 differing bytes out of 812. `semdiff` found 55 stack differences and one immediate at `00403757`, the frame subtraction (oracle 0x54, candidate 0x50). No independent field, global or arithmetic immediate discrepancy emerged. The source residue is stack homes. The r7conic order of locals, promotion of the first sum in each row, shift, reduction and axis scales fix that residue. The matching spelling uses initialized `const double reduction`. See `../r7conic/REPORT.md` for the stack conflict, guided v4 run, failures and alternative matching expressions. I kept its symmetric D25a reconstruction and did not rerun the previous search.

New full-TU measurements give zero differing bytes, 32 resolved fields, no unknowns and an empty operand diff. Every previously STRICT row retains its size, address, hashes and resolved fields in both TUs. The remaining failure of sound alone is a D39 order veto. I isolated SEGDEF selection with declaration probes. `base_*.json` and `x_*.json` are the fresh try receipts, with corresponding semdiff CSVs for the entire TUs.

## What selects alignment

**Verified on the pinned Watcom 11.0 WCC386 base profile.** The compiler keeps a maximum alignment per segment. The set of declarations reaching that calculation includes some that never occupy that segment. In particular a file-scope typedef of a type aligned to eight and a mutable automatic double can raise the _BSS maximum from 4 to 8. The object writer encodes the latter as paragraph alignment, ACBP alignment code 3 (16 bytes). A maximum of 4 becomes code 5 (4 bytes). OMF has no 8-byte code. The nominal alignment of the only stored object, `static int selection`, does not determine the maximum.

I used `tools/wcctrace.py` through its watch class and the existing paired `stackslots.trace.observe` build. `observe.py` replaces only the observer in its own process. It reads the compiler state at four instruction addresses and checks the maximum after each update. Each watched compile has a byte-identical ordinary object control. `trace.json` stores the ordered events, compiler digests, object digests, flags, publics and segment pairs [size, alignment code]. Offsets below are RVAs in the pinned `wccd386.dll`. Routine names are interpretations aided by the later Open Watcom `bld/cc/c/cinfo.c` in the sibling reference tree. The DLL and observed states are the evidence for this version.

| RVA | Observed operation |
|---|---|
| 0c3b8..0c3d8 | Initialize 13 dword entries at 9c16c to 4. Segment 11 uses 9c198. |
| 0b62c..0b66c | On this declaration path exclude externs and skip initialized data. Reclassify segment 4 as 11 at 0b663, then call the segment alignment routine. The callers at 18db5 and 18f0b cover file and local symbols. |
| 0c3dc..0c3f7 | For an in-range segment and zero size-optimization switch at 9c268, get the alignment of the type. The helper at 1a184 peels typedef and array layers and reads recorded aggregate alignment for structs/unions. The request returns in EAX. |
| 0c400..0c415 | Compare and store the maximum of the old slot and the request. |
| 0bd7d..0bd83 | Pass the _BSS slot in ECX to the segment definition call, with EAX = 11. |

The decisive event in `trace.json` under `abortcon_x` has name `MenuRow`, storage class 4, type 20, return addresses 0b671 and 18dba, segment 11, before 4, request 8, after 8. At definition the slot and ECX both read 8. This is the only such raise in that TU. In the corresponding primary source the slot begins and ends at 4. This is a deterministic frontend declaration effect. The slot is initialized, the write is seen, and the same expression with a direct double cast removes the raise. Q11 heap residue is unnecessary to explain any of these results.

| D42 compile | _BSS size | final slot | ACBP code | segment 11 requests above 4 |
|---|---:|---:|---:|---|
| accepted abortcon | 4 | 4 | 5 | none |
| proposed abortcon | 4 | 8 | 3 | MenuRow |
| accepted chunks | 5,046 | 8 | 3 | len, a double local |
| accepted bni | 4 | 4 | 5 | none |
| accepted allocenm | 0 | 4 | 5 | none |
| accepted and proposed 3d_sound | 7,888 | 4 | 5 | none |
| r7conic seed 3d_sound | 7,888 | 8 | 3 | dx, radius_squared, reduction |

`repeat.csv` has eight interleaved ordinary compilations each of accepted/proposed abortcon, chunks, bni, seed/proposed sound. All **48** reproduced their own case's _TEXT digest, fixup digest, _BSS size and alignment. All used `cc.compile_one` with the TU name at the D42 fixed-length directory. No path search. This tests repeatability at D42 only. The watched builds provide the causal test.

### Limits and negative controls

`probes.py` / `probes.json` isolate the following behavior with a small int contribution. These observations refer to the tested spellings, particularly for initialization and qualifiers.

* Typedefs of double, __int64, an array of double and a struct with a double member produce 16. A typedef of a pointer to double or of an eight-byte pair of ints gives 4. Alignment matters independently of total size.
* Automatic double assigned later, initialized mutable double, register double and the traced __int64 local produce 16. The initialized const double in the probe, a float, a cast to double, a double parameter, a prototype and an extern double leave 4. A floating expression alone is insufficient. The seeded and final sound traces distinguish the declarations reaching the segment pass.
* An initialized global double raises _DATA alignment, leaving _BSS at 4. A tentative double changes _BSS size as well as alignment and is excluded as a fix.
* Diagnostic flag changes only in the toy probes showed that `-os` suppresses both typedef effects. `-zp1` and `-zp4` cap the aggregate example while the scalar double typedef still raises the slot. The proposed TUs use the original base flags throughout.
* Ordinary C runtime headers tested did not supply the needed effect. `windef.h`, `windows.h` and `wtypes.h` produced 16 but brought pragma aux bodies into preprocessing. Using BOOL and BYTE with windef and its resource variant still failed that policy check. MIDL_PASS failed parsing. The existing win32_abi declaration route produced 4. A scratch resource/architecture-macro workaround could evade the header conflict but has no credible source rationale and was discarded. See `menu.json` and `probes.json` for the retained controls.

## The menu spelling and the historical limit

The related menu evidence gives a concrete reason to share the two offsets. `src/main/optmenu.c` uses ten rows, text at `31 + 36 * row` and mouse selection from `(pointer_y - 5) / 36`. `src/main/optsave.c` lines 31 and 121 use the same two-choice 175 and 149 as abortcon. The Mac evidence at 00403c70 in `research/evidence1/matrix.csv` for `options_item(int, char *)` supports the 36-pixel stride. The first of two centered choices on a ten-row grid is row 4. The common translation is 144 pixels. Adding 31 gives 175 for drawing, adding 5 gives 149 for hit testing. The title still uses item -1. The stereo loop counts eyes and stays independent.

The patch names the menu dimensions and the fractional row type `MenuRow`. Both drawing and mouse selection use `FIRST_ROW` before conversion to pixels in `MENU_TOP`. The count also governs wrap and selection bounds. The typedef participates in the arithmetic. No variables, objects, declarations for unused storage, pragmas or padding were added. Line numbers at both `__LINE__` uses are unchanged. Object sizes remain 1,034 text, 55 CONST, 0 CONST2, 4 _DATA and 4 _BSS. Publics, code and fixups are unchanged.

**D25a judgment.** The offset relationship is evidenced. The exact spelling, need for double precision, origin of the type in a particular header, and historical SEGDEF are unproved. An integer formula also computes these two offsets. I chose the shared fractional row calculation among tested ordinary matching spellings because it describes both menu operations and preserves half rows before scaling. It is marked reconstructed. No evidence requires the original programmer to have named this type.

`layout.py` / `layout.json` include these falsification tests.

* Direct `(double)` in place of the typedef, a float alias and integer arithmetic all keep the same text and fixups but give alignment 4. The declared type distinguishes the otherwise equivalent double calculation.
* With three choices in a diagnostic copy, fractional rows give immediates 157 and 131 in the two functions. Substituting an integer row type there loses half a row and gives 139 and 113. This tests use of the expression and does not claim a three-choice original.
* A real double local for the first row or the top pixel raised alignment but grew text to 1,067 or 1,061. A double or long double y gave 1,066, __int64 y gave 1,030. None preserves the TU. Deriving 175 from half the 350 pointer clamp can fold, but the clamp has weaker support than the two coordinated offsets and the observed ten-row menu.

## Testing the ownership alternatives

`sites.py` reads the three original PE images as data, locates corresponding functions via tumap, checks instructions, counts HIGHLOW targets and searches for literal addresses byte by byte across the gaps. `sites.csv` lists the sites, with primary disassembly and function membership. `sites.json` gives the counts, sibling observations and primary code intervals. All addresses below are hexadecimal, ends exclusive.

| Image | Sound clear | selection | gap | conversion scratch | control | bni archive |
|---|---|---|---:|---|---|---|
| MDKD3D | 004d1b58..004d3a28 | 004d3a30 | 8 | 004d3a38 (56) | 004d3a3c (7) | 004d3a40 |
| MDK3DFX | 004c2fa8..004c4e78 | 004c4e80 | 8 | 004c4e88 (56) | 004c4e8c (7) | 004c4e90 |
| MDK95 | 0049ff58..004a1e28 | 004a1e28 | 0 | 004a1e30 (248) | 004a1e34 (7) | 004a1e38 |

**Sound tail.** The oracle `SOUND_Init_` loads EBX with 0x1ed0 at field 00402b4b, EAX with the offset-zero HIGHLOW at 00402b50, clears EDX and calls the reviewed D37 memset at 004793c0 via field 00402b5c. This exactly clears 7,888 bytes. Extending the buffer would change its sizeof operand. An unrelated suffix would lose the D39 full-contribution witness. No HIGHLOW or literal pointer references any byte 004d3a28..004d3a2f. MDK95 places selection immediately after the same size clear. These facts weigh against invariant extra sound storage. They cannot exclude unreferenced or build-specific data. Keeping the sound contribution at 4 alignment matters too, since its start is 8 modulo 16.

**Missing contributor.** The final sound code ends at 00403c68, with the next inventory group starting at 00403c70. Abortcon ends at 0040407a, followed by six allocenm functions at 00404080..0040453d, then bni at 00404540. The emitted allocenm _BSS is empty and it is on the far side of the menu. The D32 membership and D34 walk identify no intervening code TU contributing the first eight bytes. A data-only object or missing declarations cannot be excluded from a PE. The observed selection alignment suffices without postulating one. The 95 variant is also a counterexample to a universal 16-aligned menu across builds.

### The twelve bytes after selection

The primary `selection` uses 004d3a30..004d3a33. No direct reference to 004d3a34..004d3a37 surfaced. The remaining eight bytes have specific users.

* **004d3a38** has 56 fields, all in `fall_3d`. FadeToBlack (00410c28), FadeToWhite (00410cc0), Action (004114a4), RenderAliens (00411aa4) and RenderLandscape (0041357c) have 4, 4, 4, 8 and 36 respectively. Fourteen groups store EAX, load float, store integer via FISTP and reload EAX. The first fields are 00410c61, 00410c67, 00410c6d and 00410c72. This is shared float-to-int scratch for the paths currently modeled with `fall_round`. See also round3/r3b and round5/r5b. This identification alone does not establish exact rounding semantics.
* **004d3a3c** has seven fields, all in `main` event_loop at 00401cb8. The fields 00401cc8, 00401ccd, 00401ce9, 00401cef, 00401cf5, 00401cfb and 00401d05 show FNSTCW, read, write, FLDCW, FNSTCW, OR 0xc00, FLDCW. This is the control-word workspace corresponding to the reconstructed `fp_control` role in `main.c`. A separate word store at 00401ce4 goes to 004d1b54 (`fp_mode`). The PS1 MAIN.CPP short `required_FPU_round_and_precision` supports the latter role only.
* The MDK95 sibling has 62 conversion groups. Of those, 41 use FISTP dword and 21 use FSTP qword, for example 0047aa47 to 004a1e30, overlapping the control location at 004a1e34. A shared x87 work area is plausible. Two independent C globals or an exact primary union declaration cannot be inferred. There is no direct user of either address in the adjacent menu or archive code.

**Users are established, the defining object is unresolved.** A separate 16-aligned contribution cannot begin at 004d3a38. The observed order also conflicts with simply appending an ordinary double after an int under the file-scope size ordering in `research/datalayout/REPORT.md`. No independent original object map or declaration connects these locations to a particular defining TU. A data-only input or unmodeled storage remains possible. Assigning the bytes to the menu, sound, or allocenm on adjacency alone would be unsound. A useful next test would be an original symbol or object map identifying the allocation of the x87 workspace.

**The +12 veto is real but does not block this batch.** Current bni alignment is 4. Its expected start from the four-byte menu at 004d3a30 is 004d3a34, versus observed 004d3a40. `d39.json` shows the same +12 failure on abortcon and bni only. The 3 and 5 respective users have no existing D39 credit to withdraw. Neither contribution has a second witnessed PUBLIC start or a reviewed full span, so fixing the gap alone would not discharge those consumers. A claim to their placement will require independent evidence. The 3d_sound placement now has no errors. Of 21 readers, 20 qualify including the new conic reader. The initializer cannot use its own clear. All 19 previous sound records refresh with the changed source.

## Reproduction and integration

Run from the repo root on the pre-integration tree, with a fresh lane scratch directory for the staging step.

```powershell
python -B candidates/r7align/measure.py base x
python -B research/q11/inspect_dll.py 0c3b8-c418 b62c-b673 bd65-bd88 1a184-1a1a9
python -B candidates/r7align/probes.py
python -B candidates/r7align/menu.py
python -B candidates/r7align/layout.py
python -B candidates/r7align/observe.py
python -B candidates/r7align/repeat.py
python -B candidates/r7align/sites.py
git apply --check candidates/r7align/3d_sound.patch candidates/r7align/abortcon.patch
python -B candidates/r7align/check.py batch
python -B candidates/r7align/check.py replay
python -B candidates/r7align/check.py abortcon
python -B candidates/r7align/check.py 3d_sound
python -B candidates/r7align/verify_lane.py
```

`check.py batch` copies only `src/` under `build/r7align/stage`, applies both patches there and compares bytes to `x/`. It invokes `tools/pubmk.py` with `src/main/3d_sound.c=SOUND_ProcessConicSound_@00403750` and `src/main/abortcon.c=abortconfirm_action_@00403eb4`. The latter is an existing placement. All 37 placements are included with imply and no new reviewed addresses. Only the two source hashes in the manifest baseline are updated for the integrated sources. The wrapper directs the source locator and source-hash walk (`gate.ROOT`, `gate.SRC`, `promote.SRC`) to the stage and calls the ordinary `promote.main()` batch CLI. It checks full baseline equality. No verifier code or evidence input was changed. `check.py replay` is a separate process with the original path constants, feeding only the two candidate paths into the normal compilation, prepare and verify_proposal routines.

The last individual checks use the real repository root and the CLI directly.

```powershell
python -B tools/promote.py candidates/r7align/x/abortcon.c --tu src/main/abortcon.c --placements candidates/r7align/abortcon_at.json --reviewed-placements candidates/r7align/reviewed_abortcon.json --imply --scratch build/r7align --json
python -B tools/promote.py candidates/r7align/x/3d_sound.c --tu src/main/3d_sound.c --placements candidates/r7align/at.json --reviewed-placements candidates/r7align/reviewed_3d_sound.json --imply --scratch build/r7align --json
```

`promote_abortcon.json` passes. `promote_3d_sound.json` returns exit 1 after 31 STRICT rows with `lost D39 consumer 00402c1c (withdrawal requires a decision)` against the original menu. This negative control reproduces the reason to integrate both patches together.

After both patches are integrated, the supervisor can check the manifest directly with `python -B tools/promote.py --batch candidates/r7align/publish_manifest.json --scratch build/r7align --json`. Regenerate the baseline and replay if other inputs have changed. The successful dry run has `published=false`.
