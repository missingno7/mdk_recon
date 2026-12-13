# Three bounded blocker experiments

**No new STRICT matches.** All three tests falsified the proposed C spellings under the required joint criteria. All four pilot or individual targets remain UNRESOLVED. The carried clipping index is the strongest partial result. The frame failed its test even though the desired instructions appeared.

## Scope and proof

I ran 6, 4 and 4 fresh full-TU builds, in that order. Each file in this directory is a complete candidate named for its build in [results.csv](results.csv). The three canonical source hashes and preprocessed baseline hashes agree with recovery.json. Each variant starts from that TU. The compiler saw the same main\fall_3d.c, main\stream.c or main\traverse.c path, original peers and base profile throughout. The reproducing compiler was wc110 wcc386 with -zq -bt=nt -mf -5r -s -oaxt -of+ -fpi. No flags, placements, inventory entries or canonical inputs were edited. None of the four targets is in research/perm4/queue.csv.

The build driver in build/exp1/trial.py uses gate.compile_checked with MDK_SCRATCH=build/exp1. Each object went through gate.GateComparison twice. The ledger view uses accepted bindings and the TU data map. The diagnostic view also places all named data_map functions at the recorded VAs, including arena_name_. Receipts store both views under rows and placed. The audit checks all accepted records by public, VA, size, locality and any boundary or owned-data fields in both views. All pre-existing code publics and recorded peers survived. Watcom also emitted a local vector_cross_ body in each helper trial. The baseline already has an unplaced fall_round_ in fall_3d.

All named controls stayed STRICT in their respective TUs. Of 389 accepted-function checks across 89 distinct peers, 387 passed. Both failures were free_arena_ in experiment 1. Both builds were rejected. Data obligation changes are recorded separately in results.csv even where every accepted function stayed STRICT. No result is proposed for promotion.

Offsets below are hexadecimal relative to the function entry. Each build has a JSON receipt with segment bytes, plus .want and .got disassemblies under build/exp1. The oracle is the gate's primary mdkd3d image. For wrong-size bodies the candidate listing uses raw object fields. Call counts and opcode sequences are diagnostic, and printed raw call destinations do not prove their bindings. The CSV raw_target_sha256 column always hashes the unrelocated object extent.

## 3. Whole-vector cross product — falsified

The two baseline builds and two matched pairs tested los2mat (004123e8) and STREAM_GetLookMatInStream (004366f4). Both sites in each owner use the same six float products in yz, zx, xy, zy, xz, yx order, followed by three differences. The expanded form uses members directly. The shared static __inline helper takes three Point3D pointers and finishes reading both inputs before storing results, allowing output aliasing. Both pilot sources contain the same helper definition.

**Verified.** Both sites inlined in each caller. los2mat has no calls. Look retains its four calls with two six-product sequences in the caller, and its raw target hash is identical to the expansion. Watcom separately retained a 64-byte local helper in each TU. Both helper first sites reduce with FXCH ST(5) and FSUBRP ST(2), diverging from the oracle's FXCH ST(2) and FSUBP ST(5).

* los2mat went from 372 to 384 bytes in both variants, matching the extent only. Neither had the EAX, EDX and EBX LEAs at +1c, +24 and +27 starting at 00412404. The first products instead use EBP-relative operands. The frame grew from the oracle's 0x40 to 0x70.
* Look went from 288 to 300 bytes against 308. Both variants still push EDX at +3 where the oracle pushes EBX. The frame grew from the oracle's 0x3c to 0x6c.
* All 24 fall_3d and 19 stream accepted peers stayed STRICT, including FALL3D_GetAlien (00410a84) and STREAM_GetAlien (004347b0). The unaccepted FALL3D_SetupRadarModel went from RELOC_NORMALIZED to DIFF in both edited fall builds. Its +41 immediate changed with the MemAllocLevelMsg __LINE__ argument from 2169 to 2185 or 2178. CONST sites and exclusions changed.

Both pilots failed. I stopped without replaying the other four owners. **Supported interpretation.** Ordinary pointer inlining did not preserve the address-register interface here. The 48-byte increase is consistent with twelve float homes. It does not identify the original implementation.

## 2. Clipping index — falsified under the combined test

STREAM_DrawClippedTri (0043731c, 5972 bytes) starts at 6012 bytes in canonical stream.c. I restored only cl8's constant mask guard for the comparison baseline and both variants. No palette-index changes from cl3 were imported. The guard eliminated four load/test sequences after clearing the flags. All three cl8-based builds go straight from each of the last four clears to a call, as at oracle +1194, +131f, +1530 and +16c0.

**Verified.** The cl8 control measured 5948 bytes and frame 0x2e8. The oracle frame is 0x2d0.

* Carry initializes other to 1, uses it for both output buffers and copies side to other before toggling side after the closing edge. It recovers MOV EAX,1 at +105 and XOR DL,1 at +b16, shifted from +111 and +b4e. The latter is bracketed by a byte load, a full-width old-side read and a byte write, using -54h instead of -5ch. Later DL toggles appear at +f09 and +12bd. The frame remained 0x2e8 and the body shrank to 5824 bytes.
* Entry computes other as side ^ 1 when entering an active plane, reuses it for both destinations and assigns it to side after the closing edge. It emits neither required register form. The body measured 5812 bytes and the frame moved farther away to 0x2f4. Stop.

STREAM_RenderFrame (0043592c), STREAM_GetAlien and all other accepted peers held at 19/19 throughout. The three cl8-based receipts differ from the ledger in CONST exclusions. **Supported hypothesis.** A carried opposite index explains the save and toggle sequence, but its lifetime alone does not explain the frame or exact placement.

## 1. First SPANS lifetime — falsified

The PC public arena_name_ (0041c550) is check_connect in canonical traverse.c via src/include/mac_names.h. I confined the comparison to param 0 and the lower Z bound, the first pair of comparisons in La5..L134. The baseline THROUGH_Z already expands to direct reads. The member control spells out SPANS at that site. The local form takes the raw float h->area.min.z at first use inside the direction and keeps the subtraction inside each comparison, avoiding a rounded intermediate bound. The direct form writes out the same short-circuit and XOR expressions. No calls, writes or volatile accesses intervene between those field reads.

**Verified discrepancy in the premise.** Both the fresh oracle and build/core27d/c550.json show XOR EDI,[EBP-28h] at +d3. The canonical build has XOR EAX,[EBP-44h] there. Both read memory. On the first false arm the oracle zeroes EDI at +10e then jumps. The candidate zeroes EDI at +108 and adds a store at +10a. I tested against the actual oracle operands and false arm.

* All four builds preserve the ordered 186 conditional jump mnemonics. This does not establish equal destinations or equal unconditional jumps.
* Baseline, member and direct have the same raw 3444-byte target and frame 0xa0. The local restores 0xa4 but grows to 3452 bytes, spills the field at -68h and still uses XOR EAX,[EBP-50h] at +d8 with the extra store at +10f. Neither alternative repairs the first crossing. No second direction was tested.
* fix_connect (0041c22c) stayed STRICT. Baseline and member retained 46/46. Local and direct each retained 45/46. free_arena_ (0041e53c) first differs at +14. The immediate in MOV EBX changes from 3902 to 3903 or 3904, exactly tracking FreeLevel's __LINE__ in each source. Both builds also changed CONST sites and exclusions. I rejected them without altering the diagnostic or adjusting the canonical line gap.

## Evidence and reproduction

From the repository root, the following commands describe the build groups in a fresh scratch lane. Each tag is built once. The existing receipts are sufficient for audit without compiling again.

    python -B build/exp1/cross.py base expand helper
    python -B build/exp1/clip.py base cl8 carry entry
    python -B build/exp1/spans.py base member
    python -B build/exp1/spans.py local
    python -B build/exp1/spans.py direct
    python -B build/exp1/audit.py

The two peer-losing spans commands deliberately exit at the protection assertion after saving evidence. During the initial cross run a diagnostic assumption about unplaced locals stopped listing generation on the baseline. I recovered that listing from the saved segment after verifying its hash and used the original public set including fall_round_. I also separated changed data records from accepted-function losses after the first expansion. No extra compilations were needed. The final audit checks both views, source hashes, oracle extents, queue, controls and diagnostic instructions. It produced 14 rows and 0 new STRICT results. Compare the archived controls with these commands.

    git diff --no-index -- build/core29d/cl8.c build/core29d/cl3.c
    Select-String -Path build/exp1/2_carry.got -Pattern 'mov eax, 1$|xor dl, 1$' -Context 1,2
    Select-String -Path build/exp1/1_base.want,build/exp1/1_base.got -Pattern '^00d3 |^0108 |^010a |^010e ' -Context 0,1
    Import-Csv candidates/exp1/results.csv | Format-Table build,gate,actual_bytes,frame,retained,lost,data_changes

## Open questions

The original source interface and the causes of the remaining home assignments are unknown. A useful next investigation would compare existing allocator evidence for the carried index against the missing 24 frame bytes, focusing on which homes survive projection. For SPANS, inspect the lifetime of the two comparison results on the false edges before changing more field reads. A fixed-register original helper remains speculative. No additional builds or cross-owner replay were run.
