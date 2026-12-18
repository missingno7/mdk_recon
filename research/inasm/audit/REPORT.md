# Compiler steering audit | MDKD3D, 18 December 2026

**Review D49’s control-word boundary.** I found a getter/setter pair that explains the original scheduling with no invented clobber. The remaining explicit clobbers describe actual register writes or conservative widths. I found no reason to change the D45 or proposed D50 lists.

I used the D45/D49 decisions and the three inasm reports as hypotheses. [Inputs](inputs.csv) identify the source snapshot, including the proposal in research/inasm/d50. I saw a transient src/include/inasm_cpu.h during the audit. It differed only in its opening comment after newline normalization. At the final census src had D45 and D49. D50 tests use the proposal.
I changed no source, verifier, inventory or acceptance state. No game code was run. Counts and names below refer to this snapshot.

## Evidence and limits

- **I** means independent support from instruction semantics, live data, repeated sites or ports (a, b, d). **C** means a Watcom convention (c). **M** marks a deduction from matching alone (e). **S** marks possible compensating steering (f). These labels apply to the stated fact, never to the provenance of the literal pragma.
- P, V and M-list below mean `parm`, `value` and `modify`. Void means no scalar result. A dash in a list means omitted. Addresses are hexadecimal, ends exclusive. Site counts are MDKD3D / MDK95 / MDK3DFX. Sibling releases can share source.
- [Sites](sites.csv) contains all 75 primary occurrences in 29 canonical functions, plus sibling hits. I took signatures from the pinned primary image via tools/pe.py, checked both instruction boundaries against its inventory and searched the other AUTO sections. No candidate supplied expected bytes.
- For absolute fields I required relocation sites and checked repeated scratch targets. The CW search included 401cc6..401d1f, timestamp its entire 40-byte caller. Other fixed sequences used the whole block. Sibling hits are pattern evidence, not independent determinations of function limits. Blank TU/public means no accepted association used.
- I also decoded 1,119 accepted C-function ranges outside these sites. SAHF occurred 1,112 times. I found no CPUID, RDTSC, LAHF, PUSHF(D)/POPF(D), CLI, IN/OUT, SETE/SETNE, FNSTCW/FLDCW or matching [esp] decrements/subtractions there. Negative evidence cannot exclude C, intrinsics, another compiler or a different split.
- [Trials](trials.csv) uses fresh, unlinked full units and the project comparator at existing placements, plus the D50 target VAs. “order 213” permutes the prototype, call and registers together. “empty” adds modify [], “exact” on MAT adds modify exact []. Dropped clobbers are deliberately unsafe controls even where the comparator reports STRICT.
- STRICT in these data is a scratch comparator result under its bindings. RELOC_NORMALIZED leaves targets unproven. DIFF, compile failure and missing search results are unresolved, with no equivalence claim. Matching a caller cannot verify historical authorship. None of the audit runs is a publication gate.
- WC11 wcc386 -zq -bt=nt -mf -5r -s -oaxt -of+ -fpi, locked toolchain, 42-character compiler working directory. Scratch under build/steer. Test drivers there include sites.py, test.py, pack.py and review.py. Run with python -B from the root. Unlinked object hashes are diagnostic only.
- To reproduce the four scores, use python -B build/steer/run.py src/main/main.c event_loop_=00401cb8 build/steer/review/main.c --diff 20 and the corresponding winvideo.c paths with present_indexed_frame_=0046f6b8, showBitmap_=0046fa3c and expand_video_pixels_=0046fae0. Use the none directory instead of review for the deletion control.

## What Watcom assumes

- Local WC11 cuserguide.pdf §§10.5.1, 11.25.6–7, 11.25.10 (especially pp. 281–2, 285, 294–5), tutorial p. 310, and cprogguide.pdf “Commonly Asked Questions and Answers”. The register ABI normally takes dwords in EAX, EDX, EBX, ECX. A normal -fpi float argument goes on the stack. For inline code, specify a set per argument. Removing parm on the positive-arity D45 tests gave E1120.
- Without exact, **EAX, argument and result registers are expendable**, plus declared modifications. Other general registers are presumed preserved. No default EDX loss on a void, zero-input routine. Empty parm [] specifies no register arguments. Integer results default to AL, AX or EAX by width. Exact makes the clobber set exhaustive, including results. The x87 stack must be usable on exit.
- [Fresh probes](probes.txt) keep four values live over FLDCW. Omitting all clauses, parm [] alone and modify [] all move EAX aside, retaining EDX, EBX and ECX. With modify [edx], EDX also moves aside. An EDX argument has a similar cost. Exact [] allows EAX through. The optimizer relies on declarations even when the mnemonic has no such effect.
- WC11 H/MMINTRIN.H:148–169 uses no lists for EMMS, parm [eax] alone for MOVD and modify exact [] for binary inputs. H/MALLOC.H:69–71 names ESP explicitly for both result and exact modification. H/I86.H:242 shows a non-EAX value. Fixed sets and small wrappers are period idioms. None of those headers supplies the disputed clobber.

## D49, x87 control word | src/include/inasm_pc.h

| Routine, lines | Actual body and boundary | P / V / M-list verdict |
|---|---|---|
| inasm_fnstcw 106–108 | 401cc6 saves 16 bits at 4d3a3c. I for hardware, M for ending before the EAX load. | [] / void / – C for a memory-only operation. Returning EAX also fits. |
| inasm_fldcw 111–113 | 401ced reads that word. I for FLDCW, M for excluding the immediately preceding store. | [] / void plausible C. [edx] **M, S**. No DX/EDX write or independent consumer requires it. |
| inasm_fp_truncate 116–120 | 401cf3..401d09 saves, ORs dword 0xc00, reloads. I for transfers. Width and C controls favor hand assembly for OR. Separate helper M. | [] / void / – C. No GPR needed. The memory and x87 state change. |

- [Control references](controls.csv) give exactly seven HIGHLOW fields to this slot per image, all in this sequence. The same setup starts at 40104a in MDK95 and 401c7a in 3DFX. The mode word has one such reference in each, a DX store to 4d1b54 / 49ff54 / 4c2fa4. PS1 globals.json:11 independently gives required_FPU_round_and_precision as short. PC signedness and name remain inferred.
- In every image the CW slot follows the four-byte fistp scratch immediately (4d3a38→3c, 4a1e30→34, 4c4e88→8c). That favors a shared x87 scratch convention. There is no separate PC CW caller in this reference set. The only decoded direct call to 484077 (_control87) is at 48284f. A library-call replacement failed.
- **Correction to D49.** Without the list, 49 masked bytes differ. ECX still gets 1. MOV EDX,0xf00 advances, XOR EDX,EDX moves before the first FLDCW and the quit_game zero store precedes both flag stores. In the original ECX carries 1 across both loads and EDX is cleared at 401d0f between the two stores. [Actual differences](bsearch_diff.txt).
- **Alternative v_aclean**, also in build/steer/review. Extend the getter through MOV EAX,[fp_control] (401cc6..401cd1), returning unsigned, parm [] value [eax]. Start the setter at MOV [fp_control],EAX through FLDCW (401ce8..401cf3), void with unsigned parm [eax]. No modify on either. Keep truncate separate. Use the following C in event_loop (src/main/main.c:111–115).

```c
unsigned control = inasm_fnstcw();
fp_mode = 0xf00;
inasm_fldcw((control & ~0xf00) | fp_mode);
inasm_fp_truncate();
```

- The EAX moves are the natural memory bridge for the x87 operands. The mask, mode store and state setup remain C. This mirrors fistp's register-to-memory interface. Both moves are individually C-capable. Under the project's assembly rule, review the pair as a genuine helper boundary before any repin. Equality alone does not license expanding assembly.
- [Three clean replays](replay.csv) per unit with that spelling reproduced every parsed segment, fixup, external and public of the baseline. All eight placed main functions including event_loop_ (1,548 bytes) and all ten winvideo functions compared STRICT. Existing fp_control and fp_mode bindings are hypotheses. WinMain is unplaced in both comparisons. Raw OBJ hashes vary. [Objects and peers](objects.csv).
- Extending just the getter or just the setter misses by 21 masked bytes. Ordinary C __inline wrappers for the moves miss by 49 together. Omitting only value [eax], using signed short mode, or using AX with short types also fits. The AX test still moves full dwords, so the high half is unspecified by that contract. Prefer the unsigned EAX version.
- Joining the EAX setter with truncate (tv_aclean) or attaching the second save to the setter (uv_aclean) also fits. A single merged load/truncate without the EAX transfers or clobber misses by 49. Passing mode in EDX gives 1,552 bytes. Having the helper store DX and EAX together misses by 15. DX alone, EAX+EDX, exact EDX, or moving the declared loss to truncate all match. EDX on the first save alone fails.
- Statement assembly for all three misses by 44. Splitting truncate into save, C `|= 0xc00` and load gives byte operations and 1,556 bytes. Volatile also fails. Changing global versus structure access, signedness alone or helper scope did not rescue the original no-clobber split. [125 event tests and six video controls](control_word.csv), [full-unit checks](cw_objects.csv).
- [Additional C variants](c_spellings.csv) varied mask expressions, temporary width/lifetime, store ordering and chains. No zero among 612 scored, including duplicates. Forty generated cases read an unset temporary and received no score. Some narrow types lose high bits. These are diagnostics only.
- I ran tools/bsearch_try.py with --diff 20 via build/steer/run.py, redirecting common.INFRA to build/steer before import. Targets were event_loop_=00401cb8 and the three video publics below. Only main.c invokes the CW routines. The other includer, winvideo.c, passed all 20 full-unit header controls for all three targets.

## D45 | src/include/inasm.h

The five MAT bodies take EAX and EDX as input pointers and store through EBX. Each has P `[eax] [edx] [ebx]` **I+C**, V void **I** and omitted M-list **C**. No GP register is physically overwritten. The compiler can discard the three inputs. All five x87 stacks balance. Literal absence of a modify clause is unknowable.

| Routine, lines | Sites | Body, limit and support |
|---|---|---|
| inasm_MAT_dot 12–23 | 6/6/6 | 24 bytes, three products, (X+Y)+Z, float store. I for interface and repeated envelope. 4094ab copies EDX to EAX for the self-dot. Commutativity alone cannot identify A versus B. |
| inasm_MAT_planedist 26–39 | 7/7/7 | 29 bytes. Adds D at EDX+12 to Y, reduces (X+Z)+(Y+D). I for plane order and end at store. Both this and dot can be generated by C in isolation. |
| inasm_MAT_cross 42–63 | 12/10/10 | 50 bytes. Six products before any output, FXCH and three subtractions, XYZ stores. I for fixed block and operand order, including paired camera uses. Two extra PC sites at 476885/4768ca sit in 476804 (set_test_camera, currently C in src/d3d/optd3d.c:409). They have no accepted owner here. |
| inasm_MAT_vecmult34 66–103 | 11/11/11 | 91 bytes. EAX row offsets 0/16/32, EDX vector, translations +12/28/44, XZY stores. I from wrapper, projection, animation and eight bounding corners. |
| inasm_MAT_vecmult34_nt 107–138 | 1/1/1 | 76 bytes, same reduction without translation, XYZ stores. I for registers and shared core. Weaker inline boundary, only the tiny mat3_mul_vec wrapper in each build. A dedicated implementation is possible. |
| inasm_fistp 142–147 | 14/41/14 | 22 bytes, EAX→scratch, FLD, FISTP, scratch→EAX. P [eax] I, unusual for -fpi float. V [eax] I+C, omission passes. M-list – C. EDX stays live at 410c5d..410c7c. I for both moves via repeated identical global transfers. |

- I re-read both Mac PEF traceback tables and decoded direct BL targets. [Mac calls](mac_calls.csv) give 6 dot, 7 plane, 10 cross and 14 fistp per image. Mac 1.0.1 offsets 701ac, 702a8, 70210 and 7031c give the pointer types and float argument. Mac linkage does not encode the x86 contract.
- PS1 symbols.json:1325,1665,2085,2302,2785 names both vector helpers, cross, dot and plane. functions.json:579 gives cross A, B, res in DUMMY.CPP. Matrix symbols alone do not describe the PC prototype. I found no matching D49/D50 helper names. The DOS demo listing lacks the characteristic MAT reductions and a corresponding CW pair.
- Staged three-product C reproduced both dot and plane instruction strings in detached functions. Their __inline versions lost the strings inside cyl_bsp_coll_node_ (1,492 vs 1,472) and BSP_PlaceObjects_ (2,020 vs 2,008). This weakens an opcode-only argument for assembly. Repeated fixed registers, memory rounding, port calls and surrounding saves together favor inline helpers.
- **Correction to D45.** project_point_ at 46e1eb saves ECX and copies EBX there across the helper. Omission and modify [] both compare STRICT. Modify exact [] or exact [eax edx] changes the bytes at +65h. Preserving EBX is the distinction. Exact [] also fails on the node and BSP tests, but passes the stream cross and two small transform wrappers.
- Order trials admit only 123 for the node dot and BSP plane, three orders for the stream cross and all six for both matrix wrappers and projection. Pointer roles are stronger evidence than declaration order. Three explicit C sums give 88/80 bytes versus 100/84. A C cast gives 136/256 versus 152/272 in the fades.
- **Two source cautions.** FISTP follows the current rounding mode. The observed setup selects truncation, so the fixed “nearest” comment at line 140 needs qualification. Also cyl_coll.c:140,169 passes `Plane3D *` for `Point3D *` (W1176). The first three floats fit, but the prototype/view deserves review independently of register choices.

## D49, video | src/include/inasm_pc.h

| Routine, lines | Sites | Boundary and lists |
|---|---|---|
| inasm_remap_row 12–24 | 2/0/2 | 46f769 and 46f83a, 36 bytes each, initial SUB through JAE. I for duplicate reverse loop and opposite SIB orders. P EDI dest, ESI source, ECX count, EAX palette I. Void I. ECX consumed, M-list EBX/EDX I+C from zeroing and lookups. |
| inasm_remap_pixels 28–64 | 1/0/1 | 46faef..46fb57. I for second EBP save, EBX counter on stack, groups of four plus tail and stack repair. P EDI dest, ESI source, EAX palette, EBX count I. Void I. M-list ECX/EDX I+C for CX/DX writes. |
| inasm_remap_frame 68–101 | 1/0/1 | 46fa6d..46face. Same P roles except EBX byte skip I. Void I. M-list ECX/EDX I+C. Saved EBP, two stacked counters, 360×150 fixed groups, restoration delimit a coherent loop. |

- In both long loops, ESI/EDI advance, EAX/EBX are consumed, EBP and ESP restored. Their common 52-byte inner run begins at 46fafd and 46fa84. The long bodies look purpose-built for video. Whether they used a common assembler macro is open. The row helper physically preserves EDI, ESI and EAX. Advertising that with exact changes the caller from 488 to 480 bytes.
- Argument **order** is M. Only 1/24 orders reproduced present_indexed_frame_, versus 12/24 each for expand_video_pixels_ and showBitmap_ (destination before palette). Omitting either row clobber gives 472. Omitting ECX fails on both long loops. Omitting EDX happens to pass both, although DX is written. Keep EDX. No evidence that this is artificial steering.

## D50 | proposed research/inasm/d50/inasm_cpu.h

| Routine, lines | Sites | Boundary and lists |
|---|---|---|
| inasm_timestamp 7–9 | 1/1/1 | 43a4d9 RDTSC only I. P [] I+C, V EAX I+C low half, M-list EDX I, real high half. Removing EDX loses save/restore (32 vs 40). A 64-bit EDX:EAX result also fits. |
| inasm_has_cpuid 13–29 | 1/1/1 | 42db7b..42db9c. ID toggle, reread and restore, mask and SETNE CL. P [] I+C. V ECX I from zero-extension and immediate TEST ECX. M-list EAX/EBX I+C, both used as flag copies. |
| inasm_cyrix_div_flags 33–43 | 1/1/1 | 42dba0..42dbb7. SAHF, 5/2 DIV BL, LAHF, check AH and SETE CL. P [] I+C, V ECX I from same consumer. M-list EAX/EBX conservative C for real AX/BX writes, narrow also fits. |
| inasm_cpu_id 47–54 | 2/2/2 | 42dbe0 and 42dc21, 15 bytes. P EAX leaf, EBX buffer I from both setups. V void I, four stores in A/B/D/C order. M-list ECX, EDX, EDI I. EDI protects pointer before CPUID destroys EBX. |
| inasm_cyrix_read 58–64 | 8/8/8 | 9 bytes, 16-bit PUSHF through POPF, CLI and indexed OUT/IN. P AL I, V AL I+C, M-list – C. DH and ECX survive. The index setup is separate, sometimes scheduled around other work. |
| inasm_cyrix_write 67–74 | 4/4/4 | 11 bytes, same protection, immediate OUTs with MOV AL,BL inside. P AL index, BL data I. V void I. M-list – C. AL consumed, BL physically preserved. Exact [al] gives 450 vs 457. |

- Both Boolean tails are supported by paired idioms, less directly than the hardware core. CL results change TEST. Comparing the ID halves in C gives 300 bytes, AH in C gives 284 vs 288. Removing either probe's M-list can pass despite real writes. EAX is implicit and the caller does not distinguish every EBX contract.
- Reversing the CPU or port-write arguments fails. Passing the CPU buffer directly in EDI gives 284. Removing each CPU clobber individually fails. Widening port inputs gives 481 read or 475 write. [Full probe spans](probe_spans.csv) match the two other Windows builds excluding three string and three call fields in processor_type_, none in cyrix_type_.
- DOS MDKDEMO.asm.txt at 311ee, 312f6 and 314fa stores EAX after RDTSC. At 3f800 the ID sequence shares the masks but branches on CMP and uses CPUID directly. This supports the technique, not ECX or the boundary. The Mac TIMER_GetTime and PS1 TIMER symbols offer no x86 ABI evidence. The scratch comparator gives STRICT on all 12 D50 unit functions with both processor placements supplied.

## Remaining mechanisms in src

- [File, line, spelling, reason and occurrence counts](source.csv) cover the other explicit mechanisms across 110 C files, 80 headers and one inc, with comments and strings excluded. Ten standalone assembler modules are outside C compiler steering. No other aux, code_seg, inline pragma, _Packed, register, volatile, _inline, plain inline, _asm or __asm appeared.
- [Packing tests](packing.csv) blanked one pair at a time without moving lines in each including unit. 88 pack(1)/pack() scopes set and restore layout. WC11 §11.21 pack defaults to 8, confirmed by sizeof(char followed by unsigned) = 8. The summary option table is misleading here. Movie files used their recorded MSVC 4.2 profile, tr_alcmd its base-d2 profile.
- Nine scopes affect code/fixups in at least one unit. They cover 3d_snd2, chunks, mdkfile, player, state, tr_damp:12, traverse, readcfg and share/flic. Player and traverse also trip size checks. The rest are layout conventions with no measured emitted effect here. This does not establish historical directives or safe removal for other consumers.
- win_types.h:6, via draw_tri.h:8 and video.h:6, is explicit layout steering. Removing the unused __int64 LONGLONG changed BSS in 30/35 units and no code. Win32 type provenance is plausible. This tests effect, not original header inclusion.
- All six __declspec sites are dllimport including the WINIMPORT definition. __stdcall/WINAPI serve imports, COM slots, WinMain and callbacks (e.g. 46fce7 RET 16). The internal init_window also returns with RET 16. The __cdecl sites describe the movie ABI including callbacks. At 4778a4 the caller cleans eight bytes after 485b80. At 46f445 the clock call uses the import slot. Stack and linkage evidence supports these, with unused placeholders inferred.
- Eleven __inline lines cover seven routines. Removing skipBuffer or closeSave (savegame.c:316,322) changes the packet skip or three load/preview callers. Removing gif_write_bytes, word, byte or init_block (gifwrite.c:12–15,42,48,55,62) changes fwrite expansion, header output or compressor initialization. Removing quit_window (window.c:50) shrinks window_proc from 776 to 764. Matching supports expansion, not the exact keyword.
- quit_window's unused WPARAM/LPARAM pair is a weaker, matching-driven signature. Removing both changes the separate 32-byte body at +4. The message-handler idiom and save set support it, but no surviving call proves the parameter names. [Diagnostic macros](context.csv) and [system intrinsic candidates](intrinsics.csv) are separate. Candidate names do not prove expansion. H/STRING.H:246–255, MATH.H:121–122 and STDLIB.H:123–125 provide WC11 pragmas.
- **Style.** D45 has port-backed names, compact arithmetic and Watcom-order pointers. D49 video uses string registers and hand-managed stacks. D50 follows hardware interfaces and looks like a self-contained detection module. All plausibly coexist in a Watcom project. The common PC-only prefix, file split and single authorship have no independent support. Review the CW boundary and the two D45 cautions. Keep accepted bytes and pins intact pending that review.
