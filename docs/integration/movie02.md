# Movie library integration, movie02

YIELD: 44/63 functions, 3282/7584 bytes (STRICT, dry run only)

Partial. The pinned COFF path, controls and in-memory replay passed. D31 is proposed in [D31.md](D31.md) and has not been applied. No publication, change to accepted symbols or ledger, inventory edit, source installation or commit. The count excludes the already accepted D28 VGA assembly at 00485e40. All paths below are relative to the repository root or this report.

## Verified results

- `python -B tools/test_gate.py` passed 53 tests, including four MSVC controls. See [test_gate.log](test_gate.log).
- `python -B tools/verify.py` verified 109 installed TUs, 1,008 STRICT functions and 357,340 bytes, with 10 RELOC_NORMALIZED. See [verify.log](verify.log).
- `python -B build/movie02/replay.py` compiled the two trial sources, staged each with promote.prepare, then ran gate.verify on the full proposed ledger and catalog with both source overrides. It replayed 1,052 STRICT functions. The accepted symbol and ledger hashes remained unchanged. [dryrun.json](dryrun.json) records the baseline hashes, added entries, build stamps, obligations and catalog delta. [replay.log](replay.log) records the counts.
- `python -B tools/cc.py --profile msvc42 --scratch build/movie02 --as movie/mve_player.c build/movie02/mve_player.c '-fo=build/movie02/cli.obj'` produced i386 COFF with 51 code COMDATs. No linked game image was run.
- `git -c core.whitespace=cr-at-eol diff --check` passed. Plain diff --check reports CR at line ends on files already stored as CRLF in the index. Existing line endings were preserved.

[functions.csv](functions.csv) accounts for every assigned C entry. [summary.json](summary.json) contains the totals. Of the 44 dry-run STRICT entries, 7 are closed (69 bytes) and 37 are pending-binding (3,213 bytes). Setup contributes 9/12 (310/566 bytes), player 35/51 (2,972/7,018 bytes). The remaining 19 entries are UNRESOLVED. No EQUIVALENT claim. Before inference, 11 proposed entries were STRICT and 33 RELOC_NORMALIZED. Only the subsequent full replay earns the reported dry-run credit.

The trial scopes are `src/movie/mve_setup.c` and `src/movie/mve_player.c`. The sources and headers remain here. The per-scope *.before.json files include all provisional placements, *.claims.json and *.reviewed.json separate the requested and other inspected placements, and *.after.json contains the post-promotion replay without provisional addresses. A DIFF row may then be unplaced. The pre-promotion receipts retain its detailed failure. No same-object peer was needed. [abi.json](abi.json) stages explicit guarded decoration amendments for the three pre-existing reconstructed rm labels. It does not activate the unclaimed step label.

## Gate changes and limits

The explicit `msvc42` profile in config/toolchain.json pins C:\tools\msvc42, CL, C1, C2 and the include tree. CL SHA-256 is `c5bf7ad84482e8a54d5753fcbd3e648d8a1192f5ca8b8cf1f5d23b651750585f`. Flags are `/nologo /c /O2 /Ob0 /G4 /Gy`. cc.py isolates CL inputs and captures /EP bytes. gate.py checks both raw and expanded C and records source, expanded content, options and installation locks. The profile requires versioned data obligations and the matching object format. The default Watcom profiles and their proof rules are unchanged.

tools/coff.py reads the observed i386 subset. Each code COMDAT has one function, complete raw coverage and its own alignment. DIR32 and REL32 carry the symbol value and the field addend. REL32 subtracts the VA immediately after the field. The comparator resolves actual targets and compares complete extents and absolute HIGHLOW positions. Distinct string COMDATs retain separate section numbers. object_data checks initialized .data and .rdata against DGROUP and .bss against unbacked zero storage. The replay proves the 20-byte .data#19 magic at 00499f0c from 00485fca. It does not prove ownership of every other global. The existing Watcom data supersession exceptions have not been generalized to changing COFF obligations.

Unsupported common/weak symbols, other image relocation kinds, bad ranges, overlap and truncation fail closed. Only the observed FPO .debug$F metadata with DIR32NB and the expected default-library directive are discarded. No general COFF linker or archive extraction is claimed. promote.py and symbols.py support the leading underscore for new COFF cdecl identities. verify.py reports COFF separately when present.

The tests cover real callback stores, a four-call wrapper, promotion and replay, stamp tampering, a wrong relative addend, malformed fixups, all four section classes, a changed BSS field addend and hidden header assembly. The synthetic BSS control is isolated from the proposed storage model.

## Source and placement evidence

`python -B build/movie02/splits.py` runs evidence.py and the alternate object controls. [sections.json](sections.json) records the section order, sizes, fixup counts, literal payloads and jump cells. [split_controls.json](split_controls.json) records split comparisons. `python -B build/movie02/check.py` prints the remaining body differences. Its optional disassembly substitutes oracle fields only for display. Ordinary bytes, sizes and DIR32 positions form a diagnostic, never a proof of targets or a gate input.

The movie01 baseline gave 49/63 diagnostic matches. The two current scopes give 52/63 (3,732 bytes) on the same canonical comparison. The following changes matter.

- The timer tick and sample routines reproduce a single WinMM poll through the unsigned clock expression. The apparent wait condition is always false after the call. The original source spelling is unknown.
- The DirectSound descriptor layout, independent channel and sample-width expressions and assignment order recover the 291-byte configuration. Updating the destination parameter directly in the PCM/DPCM writer recovers its 292 bytes. Both pass the dry run.
- The context opener now returns the allocation result on failure. Its 207 bytes correspond to the 148 and 59 byte entries at 00487720 and 004877b4. Explicit version-dependent field initialization reproduces the 610-byte step COMDAT. That covers 16 and 548 code bytes at 00487970 and 00487980, seven relocated cells at 00487ba4 and 18 selector bytes at 00487bc0. All seven section-relative cell targets check independently. These four canonical entries (771 bytes) remain held. No merged extent or tail is credited.
- Eight more held entries (450 bytes) agree on ordinary bytes and sites. They are listed in functions.csv as canonical_equal_unchecked_targets with eligibility zero. The holds remain in force.
- Four extra unplaced C bodies also agree on ordinary bytes and sites at 00485ba0 (25), 00485bc0 (1), 00485ed0 (29) and 00485ef0 (25). The single RET has especially weak identity evidence. All four are outside the 63 and earn no credit.

The 14 setup and 51 player contributions in the candidate COFF follow ascending 16-aligned placements, including the four extras. The D28 assembly intervenes between the two runs. All 16 player literal COMDATs occur uniquely in DGROUP in emitted order. The 20-byte signature at 00499f0c ends four bytes before the error pool [00499f24,0049a100). The error text is emitted in reverse assignment order. Splitting just before the error routine reproduced all 16 payloads and 50/51 code contributions. Only the context dispatcher changed. Splitting before movie_play or before movie_open_context preserved all 51, comparing ordinary bytes, relocation coordinates, kinds, symbolic targets and addends across the split. Section order therefore supports the proposed runs but cannot uniquely recover the original object membership. Neither the four zero bytes nor /Gy proves an object cut.

## Names and binding hypotheses

The literal `Interplay MVE File` with 1a and NUL identifies the format. `StepMovie() without PrepMovie()` at 00499f78 supports the step and preparation roles. Retain the prior reconstructed rmprepmovie, rmstepmovie and rmendmovie labels. The caller at 00477870 and the COFF publics support cdecl spelling. Other names describe operations inferred from callback slots, opcode flow, the D30 decoder interfaces and Win32 calls. None is claimed as an original symbol. The evidence supports a third-party Interplay MVE implementation family. Exact library release, original filenames and compiler build remain speculative.

The catalog delta contains 47 data hypotheses and one function-address hypothesis, each with a site witness. The decoder range begins at the D30 matched _movie_decode_dpcm_mono. The address loaded at 00486104 is 0048e13c, exactly the D30 exclusive end and the inventory start of the first import thunk, whose FF 25 operand is the SetFilePointer IAT at 0048f3d4. The C boundary label is used only for subtraction. The gate classifies this address as a function hypothesis because it is a code start. Before publication review its spelling to avoid reserving an eventual thunk identity under a range-end name. There is no claim of a call to that thunk here.

## Remaining failures and negative controls

The seven eligible differences total 3,081 canonical bytes. The diagnostic COMDAT lengths and causes are recorded in functions.csv.

- 00485d70 VGA programming has the right 195 bytes of length and a different overflow-bit evaluation order. Permuting seven terms in batched probes produced hits dependent on the surrounding functions, which failed standalone replay. All 64 groupings of compound OR assignments failed in the proposed setup TU.
- 004861b0 rmstepmovie emits 1,552 bytes. The observed span is 1,508 code bytes plus 72 table bytes, 1,580 total. Only 2/18 projected cells land at their exact intended targets. The version, audio and video expression trials did not close the gap. A table boundary decision alone cannot fix this difference.
- 004867e0 timer configuration has one changed CMP opcode at +25 hex. This was equal in movie01 and regressed in the revised scope. 00486c60 clock wait differs at two register encodings. 004871e0 presentation now has the correct 319-byte extent but early scheduling moves two HIGHLOW sites.
- 004869d0 audio synchronization emits 672 bytes against 645. Deferring the distance computation helped. Ring-condition and loop variants still differ. 00487390 gradient construction emits 278 against 282 after changing pointer iteration to palette indices.

`python -B build/movie02/cuts.py` compares contiguous suffixes. `python -B build/movie02/controls.py` checks two alternate suffixes against the staged bindings. The timer configuration passes STRICT in a suffix starting at rmprepmovie and the gradient passes STRICT starting at movie_release_audio. Both are pending-binding in [controls.json](controls.json). These overlapping experiments change other functions and cannot be pooled with the dry run. No matching count uses them. Intermediate experiments are in step.json, ring.json, locals.json, overflow.json, vga.log and the *.cuts.json files. Earlier sweeps used evolving drafts.

## Next review

Decide D31 independently of boundary review. Prioritize the two context splits and table ownership with the corroborating secondary evidence in candidates/movie01. Seek an original object map or archive before relying on any more precise TU division. Continue matching the dispatch and audio control flow, then revisit register allocation in a fixed source order. Review the binding hypotheses, especially the end marker, before any future publication. No revisions to funcmap or the proof denominator are proposed as a way to resolve code differences.
