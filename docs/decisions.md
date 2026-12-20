# Decisions (architectural and methodological)

Each entry: date, decision, evidence, alternatives considered. Changes to the verifier or function inventory
must be recorded here with justification and review.

- 2026-12-12 D1: Project layout and integrator model adapted from cyberstorm_recon (Watcom 10.6 Win32 PE):
  one integrator (supervisor session) owns config/docs/ledger/commits; workers own disjoint lanes.
- 2026-12-12 D2: Result classes STRICT / RELOC_NORMALIZED / EQUIVALENT / UNRESOLVED are kept separate; only
  STRICT counts as matched (AGENTS.md).
- 2026-12-12 D3: Primary matching target provisionally MDKD3D.EXE (GOG primary executable, latest build date);
  MDK95/MDK3DFX are secondary corroboration oracles. To be confirmed after toolchain/external research.
- 2026-12-12 D4: Reproducing toolchain = base Watcom C/C++ 11.0 (`C:\tools\watcom-11.0`, not Updates), WCC386
  (C front end), profile `base` = `-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`; runtime CLIB3R/MATH387R/EMU387;
  WLINK 11.0. Evidence: research/toolchain (116 release-exclusive CLIB3R members, 10.6 loses 3 of 9 game probes,
  only WLINK 11.0 reproduces the PE header properties). Status: reproducing configuration, historical identity
  strongly supported. Per-module deviations expected (debug-style frames, frameless raster code, hand assembly).
- 2026-12-12 D5: Primary matching oracle FROZEN as GOG `MDKD3D.EXE` (sha256 fabf7169…). Evidence: GOG primary
  play task; latest build (1997-06-30); all 95 Godot and 47 SDL function addresses and 13/13 string references
  verify on it and on neither other PE (research/external). MDK95 and MDK3DFX remain secondary oracles for
  corroboration of shared code (the same source compiled into three images). The 1996 demo (DOS LE, debug-style
  build) and the PS1 build are evidence sources, not oracles. Open: whether GOG's file equals the original 1.1
  retail file (Q1); no conflicting evidence found.
- 2026-12-12 D6: Name provenance classes: `original` (from MAIN.SYM or an embedded path/diagnostic string,
  with crosswalk evidence), `label` (reconstructed by us or external projects), never mixed silently.
  `config/symbols.json` records the class and evidence per symbol.
- 2026-12-12 D7: Installed reviewed inventory (build/infra/functions_proposed.json → config/functions.json,
  sha256 6bf041b7…). Changes vs bootstrap: +48 starts, 7 ends changed, runtime library 7,224 → 46,612 bytes
  (Watcom 11.0 CLIB3R/MATH387R/EMU387 member matches), 97 `asm-candidate` extents (29,077 bytes; frameless raster
  code with 600-byte stride, carry stepping) excluded from game C pending authorship evidence, 589 unknown bytes.
  The 103,868-byte extent at 00440BC8 is kept as ONE function: single frame, single return, 6 switch tables
  explain 23,185/23,187 instructions (script VM interpreter). Review: supervisor, evidence in
  build/infra/inventory_changes.md (regenerable via tools/funcmap.py). No accepted matches existed.
- 2026-12-12 D8: `config/symbols.json` seeded with 467 working labels (status `label`, research/labels); labels do
  not bind relocations in the verifier. Original names from the PS1 crosswalk will be added as status
  `original-candidate` after review.
- 2026-12-12 Observation: path-string anchors (tools/tumap.py) appear in near-alphabetical order of file stem
  across main/ and share/ (abortcon, allocenm, chunks, demo, endlev, fall_3d, …, setupob, soundset, tr_alcmd),
  suggesting WLINK was given objects in alphabetical order. `traverse.c` at 0041970c and `optd3d.c`/`finish.c` at
  the end are exceptions to explain. Hypothesis H-LINKORDER; to test with the PS1 file list.
- 2026-12-12 D9: Inventory correction APPROVED: [00404aff,00404b00) padding + [00404b00,00404b30) data-in-code
  (object_prefix) replacing padding/unknown; evidence build/infra/inventory_changes3.md (loop at 004052d4:
  stride 12, bound 4, three HIGHLOW float loads; four float32 triples). Implemented as a reviewed override consumed
  by tools/funcmap.py so that regeneration reproduces it.
- 2026-12-12 D10: Struct packing: game structures are 1-byte packed (chunk 0x1aa, player 239). `-zp1` changes no
  code bytes in 25 pilot TUs (build/infra/packing.md), but a global -zp1 would also repack Win32/DirectX header
  structures. Decision: base profile unchanged; game struct declarations in shared headers use
  `#pragma pack(1)` … `#pragma pack()`. Revisit if renderer TUs show DirectX structures at packed offsets.
- 2026-12-12 D11: Shared headers live in `src/include/`. Prefer original header names known from the PS1 build
  (MDK.H, CHUNKS.H, TRAVERSE.H, CONTROL.H, DRAWTRI.H, 3D_SND2.H, STREAM.H → lower case) when contents correspond;
  types only once across the codebase; per-TU static declarations stay in the TU.
- 2026-12-12 D12 (owner): Models — gpt-6.3-astra for hard reasoning, infrastructure and integration; gpt-6.2-sol
  / gpt-6.1-sol allowed as fallback and for token-efficient matching lanes; gpt-6-luna for mechanical tasks.
  Trial: wave-2 lanes platform01, render01, movie01 on gpt-6.2-sol high vs astra lanes; compare STRICT yield per
  lane and token cost before choosing the default for scaling.
- 2026-12-12 D13 (owner request): Tiered model routing with cost-per-match feedback. Supersedes the trial part
  of D12.
  - Metric: cost index per newly STRICT byte (`research/efficiency/tokens.py`; cached input 0.1, output 8.0,
    model weights astra 4, sol 1, luna 0.25 (assumed, calibrate)). Measured per lane and per escalation, recorded
    in `research/efficiency/lanes.csv`. Judge each tier by its *marginal* cost per STRICT byte against the rolling
    median of the current phase (last ~10 lanes), not by fixed thresholds: matching gets harder over time, so the
    baseline moves with it.
  - Tier 0, luna: mechanical work with a checkable output: replaying dry runs and receipts, binding-witness
    tables, header deduplication diffs, applying reviewed patches, extraction/crosswalk tables, report mining.
  - Tier 1, sol high: first pass on each matching lane (whole TUs).
  - Tier 2, astra high: escalation of what Tier 1 left, resuming from its candidate files and attempt log (never
    from scratch); plus infrastructure, integration, and research on systemic blockers.
  - Routing of residue (by `tools/parked.py` class): verifier/binding/boundary limits → central infra fix, not
    escalation; register/stack homes → astra with allocator tracing; shape/size mismatches → astra; plain
    RELOC_NORMALIZED with known targets → integration/luna.
  - Escalate a lane when Tier 1 leaves ≥ ~15% of its bytes unmatched with non-infra causes. Stop or park
    when a tier's marginal cost per STRICT byte exceeds ~3× the rolling median, or two consecutive rounds yield
    nothing; the residue is recorded and revisited only after new evidence or tools.
  - Promote sol to default for escalation, or astra to default for first passes, if the measured marginal cost
    ratios say so; re-evaluate after each wave.
- 2026-12-12 D13a (owner + external evidence): refine D13 tiers. retrobench.ai v0.4.15 (N64/IDO matching, byte-match %,
  5 targets, 25-build budget; self-reported, ±low double digits on hard targets): GPT-6.2 Sol 100/100/100/99/76,
  GPT-6.2 Astra 100/100/100/99.6/87, GPT-6 Luna 100/82/77/35/8 (last column = ~1,600-instruction -O2 function).
  So: sol is sufficient for leaf/mid functions (first pass stays sol); astra's advantage is concentrated in large,
  optimized, FP-heavy functions (escalation and the biggest TUs go to astra); luna is not used for matching, only
  for mechanical, verifiable tasks; terra is not a default (owner judgment; one cheap trial lane core24 finishing
  for the record). Top of that board are Claude Fable 5.2 / Gemini 4 Carbon/Neon (99.9) — not used here unless
  the owner opts in, e.g. for the 104 KB script interpreter (vm-01).
- 2026-12-12 D13b (owner): gpt-6.3-astra is the default for matching (measured $2.26/KB matched vs sol $2.34/KB,
  with higher completeness; prices $8/$0.40/$40 per 1M, unchanged from 6.2). Sol only for small simple TUs.
  Escalation is by reasoning effort, not by changing model family: high -> xhigh -> max -> persistent (no
  Fable/Gemini). artificialanalysis.ai (read 2026-12-12) Astra cost per Intelligence-Index task: high $1.95,
  xhigh $2.74, max $6.13, persistent $18.53; Terminal-Bench 4.1: 64.1 / 66.7 / 66.2 / 63.6 — xhigh is the
  cheap first escalation step; max/persistent only for the largest single functions (vm-01 interpreter).
  Luna: mechanical only. Terra: not used.
- 2026-12-13 D14 (supervisor, Q1): primary STRICT totals stay against the unmodified GOG oracle. A separate
  diagnostic class STRICT_RESTORED exists in the verifier but is disabled until an independently reviewed
  `config/oracle_patches.json` record is installed; it is never counted as STRICT and no image is modified. Scan
  result (build/infra/patch_sites.json): only the WinMain check site (00402945 / mdk95 00401cf1 / mdk3dfx
  004028bd) is confirmed; other windows are heuristic review sites. WinMain remains unaccepted with genuine source.
- 2026-12-13 D15-D20 (supervisor review of infra round 5, build/infra/REPORT5.md "Suggested decision text"):
  D15 contribution witnesses: all-site inference first; on failure only, quarantine independently DIFF code
  sources (recorded), require two non-overlapping distinct-offset claim sites or a confirmed named origin, full
  contribution content proof, unique initialized content and global non-overlap; BSS stays pending.
  D16 initialized self-edge: in-range absolute self-pointers allowed only inside independently placed _DATA during
  its whole-buffer proof, complete incoming agreement, no excluded peers; inter-segment cycles still prohibited.
  D17 indexed forms: only the audited stores at 0042013e and 00431dbb (independent offset-zero witnesses,
  proven stride and bounds); no generalisation to other negative pointers.
  D18 CODE ownership: the five-cell span belongs to 00432de0 under the documented dispatch/predecessor checks;
  held reader 004153ec only with its STRICT predecessor and exact shared return; inventory extents unchanged,
  each byte charged once.
  D19 publication: one ordered reviewed manifest per transaction (promote --batch), fresh whole-state replay,
  locked base checks, journaled rollback; full gate tests require both tracked pilot controls (now hermetic).
  D20 ABI: explicit guarded ABI amendments only; abi5.json (movie callbacks) reviewed separately; the five
  unsupported starts and unresolved symbols deferred.
  Reviewed: counterexample analysis and failing controls in build/infra/REPORT5.md; test_gate 40/40 on empty and
  populated state; verify.py unchanged at 434 STRICT.
- 2026-12-13 D21 (supervisor, measured): the lean lane setup is the default for all matching lanes: generated TU
  capsule (tools/capsule.py) + docs/quickstart_draft.md (no full worker_brief/verification read) + tools/loop.py
  + Codex auto-compaction at 90K tokens; astra **medium** for completions and ordinary TUs, **high** for large
  untouched gameplay TUs; DIFF residue of register/stack/scheduling class goes to tools/permute.py (CPU) instead
  of hand search. Lanes are generated from current ledger coverage (build/tu_coverage.csv), never from the old map.
  Evidence (research/efficiency/lanes.csv): lean lanes 0.25-0.85 USD per new KB (savegame 0.40, options 0.25,
  chunks 0.80, tr_alops high 0.85; endlev 1.84) vs 2.3-3 first passes and 4-8 second passes before; median
  context 37K vs 128K tokens.
- 2026-12-13 D22 (user direction: cheapest capable step first). Every unit of work climbs a cost ladder and stops
  at the first rung that handles it:
  0. free automation: re-proof under new rules, batch publication, scripts written by the supervisor;
  1. free CPU: tools/permute.py on same-size register/scheduling/stack residue, run by the supervisor as a local
     queue (no model tokens);
  2. lean astra **low** (trial) / **medium** lane for completions and small or ordinary TUs;
  3. lean astra **high** for large untouched TUs and integration;
  4. astra xhigh, then max or persistent, only for a residue proven to need reasoning, after rungs 0-1 failed.
  Mechanical text work (renames, manifest prep) goes to luna. No second pass while a known proof blocker
  applies. Measured per rung in research/efficiency/lanes.csv; the ladder is revised from data.
- 2026-12-13 D23 (supervisor; Q9): new profile `base-d2` = base flags with trailing `-d2`
  (`-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi -d2`), mapped in tu_profiles for `src/main/tr_alcmd.c` only. Evidence
  (research/vm/REPORT.md, profile_probe.py): on the untouched vm01a source it gives 9 STRICT / 7 RN / 10 DIFF vs
  1 / 2 / 23 for the experimental `debug` profile and 0 STRICT for base. It reproduces 112 normalised interpreter
  entry instructions and 12/12 modelled handler shapes. An explicit `-od` cannot be told apart (identical code); no
  claim about historical intent or shipped debug records. Other TUs stay base until a one-axis probe shows otherwise.
- 2026-12-13 D24 (supervisor review of build/infra6/REPORT.md): for Watcom OMF contributions to the non-debug PE
  link, SEGDEFs of exact class `DWARF` named .debug_info/.debug_pubnames/.debug_aranges/.debug_line/.debug_loc/
  .debug_abbrev/.debug_macinfo or `.WATCOM_references` are non-image debug metadata: they are never image
  contributions, and their outgoing fixups are dropped from the image placement graph on both passes (neither
  witness nor veto). Nothing else relaxes. Evidence: the WLINK 11 link probe (plain link drops them), and a
  regression control that a DWARF fixup at a wrong address can't make a placement pass. Needed by base-d2 (D23).
- 2026-12-13 D25 (supervisor; authenticity of two dead tests in tcmd_alien). Under the unoptimised base-d2
  profile every CMP/TEST in the code comes from a source comparison, so the oracle's two dead compares (case 56
  `cmp dword [ebp-18h],0` at 004422d1; case 186 `cmp dword [ebp-88h],0` at 00443263; flags overwritten
  unused) prove that the original source tested those values with no surviving action. Case 186 is also
  independently present in Mac PPC 1.0.1 (+1bfbc compares r24 to zero, unconsumed; research/deadtests).
  They are reconstructed as empty conditionals `if (operand < 0) {}` and `if (ival) {}` with a D25 comment. The
  predicate spelling is underdetermined (several produce identical bytes), and what the body originally was
  (perhaps compiled out) is unknown; both are recorded as reconstruction, not as recovered text. This is not
  steering: the construct is required by the code's existence, not chosen to move registers. A source with live
  branches would refine it.
  Published: tcmd_alien (103,868 B) + 15 peers STRICT (integ5 control views.c plus the D25 comments; dry run 840).
- 2026-12-13 D26 (supervisor, measured): leftovers (DIFF functions in TUs that already had a full lane) skip the
  medium rung. Four medium passes (tr_damp, traverse, stream, tr_alien) gained 0 bytes for USD 5.01. Same-size
  residue goes to the free permuter; SHAPE residue (size differs) goes to high effort with a per-function build
  budget. Medium remains the default for first passes and completions of new ground.
- 2026-12-13 D27 (supervisor review of build/infra7/REPORT.md): during promotion only, a TU may supersede its
  own pinned CONST, CONST2 or _DATA record with the same segment name after fresh proof under D15-D20/D24. Every
  old STRICT claim must replay with unchanged identity, extent, scope and obligations. The new record must cover
  the entire old DGROUP interval, keep every proven incoming HIGHLOW at its VA and match the locked image digest.
  Smaller or disjoint replacements, a lost proven site, or a segment rename still need separate review. The
  superseded record is kept in the promotion JSON. Ordinary verification keeps exact record equality.
  Controls: lost function, changed literal, missing witness, shrinkage and overlap all refuse (test_gate 42/42).
- 2026-12-13 D28 (supervisor review of build/infra8/decisions.md, boundaries.csv): the 12 asm01 entries
  (pixel_remap, raster_float, raster_line, raster_line_lut, clip600, masked_pixel, pixel_lookup,
  pixel_lookup_opaque, scan_words, scale_words, combine_bytes, mve_vga) become kind `asm`, eligible, extents
  unchanged. Evidence per entry: complete decode from the start, single RET, in-range branches, reference sites,
  zero fill, an identical MDK3DFX counterpart with the same relocation positions; the table is in
  build/infra8/decisions.md. Reproducing assembler: TASM32 5.0 profile `tasm32-50` (`-ml -m5`, pinned hash).
  TASM32 4.0 gives identical bytes and MASM 5.10A reproduces mve_vga, so the historical assembler is unknown;
  this is a reproducing configuration only. Source policy: no db runs standing in for instructions (gate
  test). The change goes through the inventory generator (funcmap), not a hand edit of config/functions.json.
- 2026-12-13 D27a (supervisor review of build/integ7/REPORT.md): D27 supersession extends to `_BSS`. It requires:
  same segment and section, complete coverage of the old interval, every proven incoming HIGHLOW kept at its VA
  and target, excluded DIFF coordinates recomputed independently, a unique 32-bit DGROUP _BSS contribution with
  matching SEGDEF size and alignment, no file backing, and no overlap. Controls: shrinkage, lost site, overlap,
  misalignment, wrong section, end overflow, size disagreement, file backing, missing DGROUP (test_gate 48/48).
- 2026-12-13 D29 (proposed by integ8, accepted by the supervisor; evidence
  build/integ8/prefix.json). Correct the unowned gap after the RET at 004645a7. Keep eight
  zero bytes as padding. HIGHLOW fields 004668bf and 00469d99 load ESI with 004645b0 and
  004645bc respectively. Each sequence copies three dwords into a stack local via EDI.
  The two reads cover [004645b0,004645c8) exactly, including the all-zero first triple
  misclassified as filler. The second triple is (0.5, 0.5, 2). The tr_damp readers in
  tmove_damp1 and damp_ledge_grab have corresponding same-CODE fixups to the two initializers.
  Review this interval as data-in-code with object_prefix under D9. The first public must
  prove the entire aggregate separately. No function start, end, eligibility or byte credit
  changes. Neither differing reader gains credit. Regenerate with funcmap and replay all claims.
- 2026-12-13 D30 (supervisor review of build/integ9/D30.md): the 85 mve_decode entries [00487c2c,0048e13c)
  become eligible asm through config/asm_reviewed.json, with every boundary, conflict, ownership and gap
  preserved. The proof unit is the disjoint inventory extent including its owned alignment; PUBLIC also marks
  internal entries. No independent callability or object membership is asserted. Evidence (D30.md): complete
  decode (9,436 instructions, 456 direct transfers on starts), the three nibble-dispatch drivers with pushed
  continuations, handler tables at 0049b140/0049b180/0049ba00, identical MDK95/MDK3DFX copies with the same
  relocation positions. Profile `masm611d` (ML 6.11d `/c /Cp`, rebuilt by tools/build_masm611d.py from the pinned
  6.11 media plus Microsoft's ML611D.EXE patch, downloaded with the user's approval) is a reproducing
  configuration for this TU only, not the historical assembler (Q12). Eight handlers with 16 `cmp al,ah`
  encodings (38 E0 vs the original 3A C4) stay DIFF.
- 2026-12-13 D31 (supervisor review of build/movie02/D31.md): the MSVC 4.2 movie player functions in
  [00485b80,00487c29) (63 entries, 7,584 B; excluding the D28 asm entry 00485e40) stay in the game total and get a
  generated provenance field `third-party-mve` through tools/funcmap.py, reported as a subtotal (a subset, never
  added). No change to extents, kind, eligibility, conflicts or ownership. Evidence: the MVE file signature at
  00499f0c, StepMovie/PrepMovie error text, cdecl and 16-byte zero-fill MSVC contributions, and reproduction under
  the pinned msvc42 profile (Q8). The profile is reproducing, not a claim of the exact historical build. Held
  boundaries (004877b4, 00487980, the dispatch tails and gap bodies) need their own review.
- 2026-12-13 D32 (supervisor review of build/objcert1/D32.md, accepted as written there and copied to
  docs/integration/objcert1_D32.md): two proof levels above function STRICT, counted separately and never
  added to function bytes. OBJECT_STRICT: one per rebuilt TU whose every loadable contribution (code, private data,
  tables, internal and incoming alignment fill, all fixup fields) is byte-equal at a placement established by
  evidence independent of any link output, all fixups resolved, no hypothesis or pending binding. SEGMENT_STRICT:
  one per complete logical segment, every byte owned exactly once by certified contributions including linker
  fill; slices of pinned library members give no function or object credit. Initial scope is flat 32-bit Intel OMF
  with public concatenation; COFF, COMDAT, communal and special segments are out of scope until reviewed. Checker:
  tools/objcert.py through `verify.py`. No change to function proof, inventory or the existing ledger rules.
- 2026-12-13 D33 (user direction): evidence-first ordering, refining D22's cost ladder. Work is routed by evidence
  density. (1) Exploit fact-dense sources first: Mac PPC 1.0.1 traceback names, parameter lists and types
  (research/mac); PS1 MAIN.SYM functions, globals, types, line numbers and source files (research/ps1,
  research/crosswalk); the unoptimised Aug-1996 DOS demo (research/demo, demo2); external RE ports
  (refs/external); strings, asserts and embedded paths. (2) Then free automation and the permuter, including
  choice files derived from that evidence. (3) Reasoning-only matching without new evidence is the last resort.
  An evidence-coverage matrix per remaining function decides the order.
- 2026-12-13 D34 (supervisor review of build/idata1/D34.md, accepted as written there and copied to
  docs/integration/idata1_D34.md): SECTION_STRICT, a separate proof level for one complete file-backed PE section
  of the locked primary. Every raw byte is equal with no masking; order, lengths, alignment and bindings are derived
  from sources, object records, pinned libraries and verified linker behaviour, never from oracle bytes or
  oracle-derived symbol sequences; destructive controls are required. Counted once in its own numerator, not added to
  function or object totals. First case: .idata (3,584 raw bytes; the 512-byte mapped tail gets no credit). The 109
  import thunks (654 AUTO bytes) are recorded separately. Caveat on record: the derivation is audited independent
  of the primary's layout, but model development was not blind (MDK95 sibling comparisons, image1 results).
- 2026-12-13 D25a (user direction): D25 is kept, not reverted. Where the original statement behind an evidenced
  compare cannot be recovered exactly, the source uses the most likely construct supported by the evidence,
  provided it reproduces the bytes STRICT. research/deadroot ranks the candidates; the top-ranked byte-identical
  one replaces the placeholder `if (...) {}` spelling, marked as a reconstruction. Outcome (research/deadroot): root cause not recoverable; 32 of 62 constructs pass STRICT; the top-ranked hypotheses (a vestigial mode test in case 186, a vestigial sign test in case 56) are exactly a null conditional, so the existing spelling stays. The same rule covers
  SAVE_RecordGame_ (Mac-evidenced redundant test).
- 2026-12-13 D38 (proposed by masm600b/integ11, accepted by the supervisor): Select the project-local `masm600b` profile only for `src/asm/mve_decode.asm`. Run DOS ML under hash-pinned DOSBox-X with `ml /c /Cp unit.asm`. Keep 6.11d as the negative control and retain the same ML source restrictions. The unchanged TU reproduces all 85 D30 extents (25,866 bytes). Cases 7 through A in both dispatch tables now match. All 16 `CMP AL,AH` encodings are `3A C4` and all 84 alignment fills agree. All 396 code fixups resolve. The two three-byte gaps at 0048a02d and 0048b19d agree and remain uncredited. The 6,464 bytes of data at 0049a100 agree with all 48 fixups resolved. Keep both pending-binding flags and the existing inventory. This establishes a reproducing configuration. Historical attribution remains open (Q12). Evidence in `research/masm600b/REPORT.md` and `build/integ11/results.json`.
- 2026-12-13 D36 (proposed by movie03/integ12, accepted by the supervisor): MVE frame boundaries and embedded dispatch data. Accepted on the secondary-build evidence in docs/integration/movie03/D36.md. MDK95 and MDK3DFX agree on ordinary bytes, relocation offsets and all 25 translated destinations. The builds may share a library. This supports layout without establishing external callability. Addresses below are hexadecimal, ends exclusive. * Merge [00487720,004877ef). The apparent fill ends a MOV immediate. Fallthrough and JNE enter 004877b4 with live ESI/EDI, and all exits restore the outer 54h frame. * Merge [00487970,00487ba4). The store immediate ends at 00487980. The continuation consumes inherited EAX and restores EBX and the 5ch frame. Extend ownership to 00487bd2 for seven relocated targets and 18 byte selectors bounded by the unsigned check at 004879ca. * Extend 004861b0 through 004867dc. Keep code_end 00486791 and three alignment bytes. The unsigned guard and jump at 00486227 own 18 relocated words of four bytes each starting at 00486794. Both tails remain data, and all following zero fill stays unowned. * Record held functions [00485ba0,00485bb9) for the timer query, [00485ed0,00485eed) for the two divisor assignments and [00485ef0,00485f09) for the paired counter outputs. Each has a complete return path. Leave the isolated RET at 00485bc0 unknown. Preserve surviving eligibility, D28, D30 and D31. MVE changes from 63 / 7,584 B to 64 / 7,781 B. Three additions and two removals give one net start. The new bodies add 79 B and the tables add 72 + 46 B. Game C changes from 1,170 / 494,814 B to 1,171 / 495,011 B. Including reviewed assembly the denominator moves from 1,267 / 524,043 B to 1,268 / 524,240 B. Inventory starts rise from 1,877 to 1,878. No new credit follows from these changes.
- 2026-12-13 D37 (proposed by lib1/integ12, accepted by the supervisor): separate Watcom runtime ledger. Accepted for the pinned MDKD3D inventory after D36. Record runtime-library separately in recovery.json, keyed by D7 entry VA within each result class. Of the 309 normalized intervals (38,245 B), 306 earn STRICT (37,983 B from 153 distinct archive members). The other three remain RELOC_NORMALIZED (262 B). No credit transfers to game functions, held starts, restorations, objects, segments or sections. Game STRICT stays 1,076 / 374,449 B against 1,268 / 524,240 B including assembly. Pin the oracle, inventory and wc110 profile. Re-extract CLIB3R, MATH387R and EMU387 on every verify, status and README replay. Compare archive paths and hashes and 224 member pins including offsets, lengths through MODEND and digests. Rebuild the 281 placed nonempty contributions and compare the entire collection, including open records, identities and placement witnesses. A missing, changed or stale record fails replay. Diagnostic links and prior audit output cannot establish an entry. Require an eligible complete PUBLIC interval, disjoint owner, supported Intel OMF semantics, exact initialized payload, correct addends, targets and relative bases, and exact HIGHLOW multiset including boundary crossings. The accepted entries have 1,541 fixup fields. Resolve via independent CODE placements, named imports, closed matherr_ or reviewed data placements. Repeated distinct consumer sites must agree, even within a TU. For singly referenced CONST and _DATA, remove the proposed placement and require one legal reinsertion with the other placements fixed, preserving CODE order, alignment, zero fill and known payload. Require multiple witnesses for BSS and check zero backing, no payload, sites or fixups. These are placement checks only. They do not certify a complete BSS run. Use incoming strdup and mbsupr fields, the PE startup and ANSI __WinMain selection, mbislead table and initializer, and noefgfmt pointers and CONST as reviewed tie evidence. Exclude the nested isprint hit. These choices cover only this pinned profile. At 004793e0 three stricmp wrappers remain indistinguishable and at 004793f3 atoi and atol remain indistinguishable. At 0047c2e6 the _WinMain@16 field at 0047c380 lacks an independently confirmed target. No masked comparison earns credit. A D32 segment claim needs separate approval and proof. This decision gives no whole-member credit and does not establish historical archive extraction order. ## Separate D32 extension after D37 Issue two relocation-free SEGMENT_STRICT certificates through objcert.reviewed. The pinned CLIB3R segdefns member at offset 135184 (578 B through MODEND) supplies BEGTEXT [00401000,00401007) and _NULL [00490000,00490004). The PE section heads, entry-point HIGHLOW at 00479751 to ___begtext at 00401003 and pinned segment definitions establish placement before the link. _NULL relies on the selected member's BEGDATA contribution at DGROUP start, with __nullarea at offset zero. No direct _NULL consumer is asserted. Require sole ownership, correct group, alignment, PUBLIC offsets, complete initialized payload and absence of fixups and relocation sites. Check all rebuilt game objects for competition. Require a fresh address-free WLINK archive probe to reproduce both whole runs with the same single owner and PUBLIC placements relative to the group heads. Claim no trailing gap or other segment in the member. With CONST2 the count is three logical segments. The 22 object certificates stay unchanged.
- 2026-12-13 D34a (supervisor): the D34 frozen-order comparison ignores only the diagnostic trace link's transfer address (`trace_transfer`), which moves whenever an accepted source change alters unrelated object sizes (seen with movie03: +16). The clean link transfer, trace census, library and DLL order, and all 109 resolutions stay frozen; tools/test_idata.py checks both directions. This replaces integ12's hash-pinned paired control, which re-linked against a historical Git blob and would break on the next accepted change.
- 2026-12-13 D39 (proposed by bss1, accepted by the supervisor; open gaps are veto-only, SOUND_Init_ memset is the only reviewed full-span pattern): Accepted and applied on 2026-12-13 for the pinned MDKD3D inventory. This decision covers per-consumer object BSS binding only. ## Applied result | Scope | Before | After | | --- | ---: | ---: | | STRICT, game C and reviewed assembly | 1,077 / 374,673 B | 1,077 / 374,673 B | | Closed | 771 / 165,946 B | 879 / 190,308 B | | Pending-binding | 306 / 208,727 B | 198 / 184,365 B | | C-only closed / pending in README and status | 676 / 304 | 784 / 196 | | Pending with any object BSS | 189 | 68 | | Pending with only object BSS | 157 | 49 | D39 discharged **121 consumers in 17 of 41 recorded placements**. The aggregate rule passed 23 placements before consumer exclusion. Six of those had only self-evidence. None of the three unclaimed candidates passed. Of the 121 discharges, 102 use distinct PUBLIC starts and 19 use the reviewed full span. Of the same 121, 108 closed (24,362 B), and 13 still have hypothesis dependencies. The change includes 19 closures in `3d_sound` and 12 in `soundset`. Seven RELOC_NORMALIZED entries remain separate. D32, D34 and D37 coverage is unchanged. ## Decision A binding to an object's `_BSS` may be discharged **for a particular STRICT consumer** if all the checks below succeed on one fresh replay. The claim is the base of the emitted contribution with its stated extent. It proves neither the original declarations nor completeness of that TU's unreferenced storage. It awards no bytes or new STRICT entries. Keep D15's initialized-content proof, D27a's replacement checks and D32's certification rules intact. 1. **Start from the protected ledger.** Rebuild the entire accepted set under its pinned profiles, re-establish existing claims, exact D15 records including exclusions, D32 protection and D37 archive placements. Require a claiming record with that exact segment, section, base and size. An inferred range in a nonclaiming function cannot establish ownership. Treat the record as a proposed base to falsify. A failed gate invalidates the run. 2. **Establish shape from the object.** Require a unique nonempty Intel OMF USE32 PUBLIC-combine `_BSS` of class BSS in DGROUP alone. Reject unsupported records, communal, weak or COMDAT resolution, payload, coverage or fixups in the contribution. Use the fresh SEGDEF size and decode its ACBP alignment (codes 1 through 5 mean 1, 2, 16, 256, 4 bytes). Require exact size and an aligned start. Do not round the size up. A packed last item can end between alignment boundaries. 3. **Bound it independently.** Require the whole half-open range in the primary PE's uninitialized `.bss` with zero file pointer. Cap it by the minimum of mapped extent, section raw size and SizeOfUninitializedData. Reject non-padding relocations touching it, even across a boundary. Reserve all recorded game ranges including rejected ones and every D37 runtime BSS range. Reject overlap, allow adjacency. A zero-filled file page or spare mapped tail is insufficient. 4. **Check order as a veto.** Take D34's frozen source order by first address (SHA-256 of `research/idata1/inputs.json` pinned in the implementation). Require agreement on contributors with the D32 adjusted TU partition. Keep `loading` and `streamer` in the reservation set but exclude both from placement credit and ordered anchors, per the existing inversions in `research/image1/REPORT.md`. Do not choose further exceptions by fitting addresses. Walk the remaining contributors in that order. From the preceding anchor's end, align and consume any intervening unplaced emitted sizes, then align for the next anchor. A base below this minimum fails both anchors. If both endpoints and all intervening inventory groups have full STRICT membership and there is no intervening unplaced or quarantined contribution, require equality. Otherwise record any excess as unexplained space. Missing TUs and partial TUs can contribute storage. Use this walk only as a veto. Excess space in an open interval neither supports nor defeats a placement. Claim no storage between contributions. Even complete code membership cannot establish complete data ownership. 5. **Reconcile every attributable field.** Retain all D15 constraints, including pointers in data and the existing rules for independently DIFF code. Independently enumerate direct fixups in accepted STRICT function bodies. Resolve local SEGDEF or own EXTDEF via object offsets. Count a foreign EXTDEF only for a unique nonlocal PUBLIC with confirmed global data identity and no reader-local shadow. An address inside the range alone supplies no identity. Neither a hypothesis nor a projected upgrade can establish that identity. Compute the offset from the fresh target PUBLIC start (zero for a segment target), encoded addend and applicable fixup displacement in 32-bit arithmetic. Require a supported absolute 32-bit FLAT field, exactly one HIGHLOW at that site, no overlapping fields and local site membership in the replayed record. Require an in-range offset and `oracle_u32(site) == base + offset`. Preserve the two existing audited indexed exceptions at 0042013e and 00431dbb as signed constraints only. One contradiction defeats the placement regardless of other readers. Never infer a symbol offset from the oracle. 6. **Withhold the consumer.** For positive evidence omit every field owned by the function being tested, including any span proof it provides. Its fields still veto disagreement. Only other already STRICT functions can witness, including byte-STRICT readers pending binding. Their independently located HIGHLOW words are observations. Their binding closure is never a premise. No fixed point, promotion of hypotheses, counting DIFF or RELOC_NORMALIZED, or borrowing data pointers or prefix bytes as positive evidence. Require either (a) two distinct witnessed PUBLIC starts in the fresh contribution, including offset zero, or (b) the audited full-span operation below plus an in-range reference from a different remaining reader. Local PUBDEFs count. For a segment target the computed offset must equal an actual PUBLIC start. For an EXTDEF it must equal that very symbol's start. Multiple sites at one offset or interior fields of one array do not suffice. There is no global pass bit reusable by all consumers. 7. **Limit the result.** Remove only the obligation to this TU's `segment:_BSS` at that base for a passing consumer. Retain every other unresolved binding. A consumer without sufficient evidence remains pending. Loss of any published discharge fails the gate, including loss for a consumer still pending on another dependency. Withdrawal requires a separate decision. ## Audited full-span operation Only `src/main/3d_sound.c` at 00402b40 qualifies. Require the exact STRICT `SOUND_Init_` entry sequence through the call, including an offset-zero HIGHLOW operand at 00402b50 in EAX, EBX equal to the entire fresh SEGDEF size, EDX cleared, and a resolved direct call field at 00402b5c to D37 STRICT `clib3r/memset` at 004793c0. In this oracle the size is 0x1ed0. The intervening ECX load leaves the three arguments intact. The callee takes the count from EBX, replicates DL and uses the byte and dword store routines at 0047b6a0 and 0047b6d7. See `span.txt`. This binds both endpoints of [004d1b58,004d3a28). The initializer cannot use its own operation. New patterns require separate review. ## Rationale and limits - A scalar and its neighbours can share alignment. Moving an aligned base by four survives the section check but fails the site equations. Truncating or extending a tail may preserve every use, so require the emitted size and independent bounds. A changed declaration with an unused suffix remains a limitation on historical inference. - `draw_tri` has just one site. `mem` has 62 fields but one qualifying start. `cyl_coll` has starts at 20, 48 and 92 with an unwitnessed prefix. Requiring zero guards against a fabricated leading pad and a compensating base shift. `fall_3d` shows why four agreements cannot excuse two missing sites. `ddraw` shows why fitting many addresses does not create a claim. - `optutil` alone supplies five starts. `cdcheck` loses all but one site for one reader. A TU-wide decision would let the owner of the only sufficient evidence certify itself. Conversely a complete buffer operation can cover a single-symbol TU without reinterpreting a struct's addends as different objects. - The two inversions and unexplained gaps even between code-complete groups rule out treating the current order as a full linker map. Whole-segment proof would require independent logical boundaries, all owners including unclaimed, runtime and linker storage, a justified order, exact padding and range coverage, and the same absence of backing and fixups. D39 grants no SEGMENT_STRICT or section credit. ## Persistence and replay Store `recovery.json`'s top-level `D39` map by eight-digit consumer VA. Each entry identifies the TU, public, source SHA-256, contribution base, size and alignment, proof method and a deterministic pair of supporting fields (reader, site, offset). The source hash is checked against the fresh build stamp along with the TU's other pinned inputs. The pair is an inspectable subset. Each run must still enumerate and test all applicable fields. Run the shared gate on every verify, status and README generation. Apply D39 after D32 protection and D37 derivation with pre-D39 closure, so neither can bootstrap its own evidence. Recompute from the fresh objects and locked oracle without reading the saved map as input. Require exact agreement with every saved record and reject missing, extra or stale evidence. Only fresh proof changes a row's object BSS dependency to D39. Derive pending status from the remaining hypotheses. The dashboard calculates dependency groups and blocker totals from these same rows. Promotion must re-prove every existing consumer at the same VA, TU and public. It may add consumers and replace evidence after successful replay. It cannot drop a consumer. The dedicated D39 batch requires the writer lock, a baseline checked before and after the replay and atomic ledger replacement with readback. Only the reviewed pre-D39 ledger hash permits first adoption. No symbol database write is required for this publication. ## Application evidence The initial batch was `python -B tools/promote.py --batch build/bss1/batch.json --json --scratch build/p4`, followed by the same command with `--publish`. The dry and published results agree except for the publication flag. The published placement outcomes and newly closed VAs match the reviewed phase 1 run. Removing the D39 map in memory and serializing the rest reproduces the previous ledger hash. The symbol database is unchanged. - Prior ledger SHA-256 `e27f49f86e9d831ba1263c16bde29852de34e29cbe442b47a05c99ae836dc409` - Published ledger SHA-256 `ddcefde459f46e7b4d88f05d88e325235d0131fafa9ea4d9cfac5c6bff32cf4c` - [Published batch](published.json), [dry run](phase2-dry.json), [cross-check](check_phase2.py), [per-reader outcomes](users.csv), [placement outcomes](placements.csv), [phase 1 investigation](REPORT.md) The eligibility proof covers only the emitted ranges. Packing all 44 game and 12 reviewed runtime contributions leaves 473,072 bytes unexplained even after alignment. Further span patterns and any whole-segment claim require separate review. ## Post-publication checks All eight requested commands exited 0. The gate passed 73 tests, the import section passed 8 and the runtime passed 7. The source regression test rebuilt a comment-only change with identical STRICT sites and rejected the previous source hash. It also rejected loss of a record during promotion. `verify.py --objcert` confirmed 112 TUs, 22 OBJECT_STRICT, 3 SEGMENT_STRICT and one SECTION_STRICT (.idata, 3,584 bytes). `symbols.py check` confirmed 2,342 records with 1,077 matched. `funcmap.py --check` reported 1,379 Ghidra and 1,878 inventory entries. Independent `status.py` and `readme.py` runs reproduced the discharge counts. The [status snapshot](p2-status.json) accounts for all 374,673 STRICT bytes and retains 68 BSS blockers, 49 of them sole blockers. The other command outputs are in the adjacent `p2-*.log` files.
- 2026-12-14 D39a (proposed by proof4, accepted by the supervisor): The supervisor accepted one additional full-span operation for D39 on the pinned MDKD3D primary. Admit only the STRICT SoundInit_ at 0046eeb0 in src/share/winsound.c. The following 17 bytes at [0046ef2b,0046ef3c) must be inside that reader. This is an interior block, so do not assume the field is at reader +16 as for the original SOUND_Init_. | Instruction VA | Primary bytes | Required fact | |---|---|---| | 0046ef2b | bb00180000 | EBX = 0x1800, the entire fresh SEGDEF size | | 0046ef30 | b800005800 | EAX = 00580000, local _sound_buffers offset zero, HIGHLOW at 0046ef31 | | 0046ef35 | 31d2 | EDX = 0 | | 0046ef37 | e884a40000 | Resolved field 0046ef38 calls memset_ at 004793c0 | Require the D37 STRICT member clib3r/memset. The Watcom count in EBX and fill byte in DL cover exactly [00580000,00581800). The block has no intervening clobber. The back edge at 0046ef6e returns to the first argument setup. A path that skips the operation supplies no additional evidence. The claim covers only the emitted contribution under all D39 shape, placement, order, exact-offset and reader checks. Preserve the previous SOUND_Init_ rule and its 00402b50 field. No generic memset or copy recognition. STREAMER_InitStreamers_ and the stereo camera copies remain excluded. ## Withholding and controls For each consumer, withhold every one of its fields and any full-span operation it owns. The surviving clear must have another in-range field from a different remaining STRICT reader. An interior field is sufficient for that peer under the full-span rule. It cannot count as a second PUBLIC start. | Consumer | Bytes | Surviving peer field and offset | |---|---:|---| | 0046ec98 alloc_sound_buffer_ | 64 | 0046ed63 from 0046ed58 at +0 | | 0046ed58 dump_sound_buffers_ | 96 | 0046ec9e from 0046ec98 at +8 | | 0046edb8 collect_sound_duplicates_ | 112 | 0046ec9e from 0046ec98 at +8 | | 0046ee28 collect_finished_sounds_ | 136 | 0046ec9e from 0046ec98 at +8 | All four also use field 0046ef31. The deterministic earliest eligible peer for the last three is +8. The review example at 0046ecc4 (+0) also qualifies. SoundInit_ itself remains pending. Withholding its clear leaves only a single PUBLIC start. The D39a regression in tools/test_gate.py tests the fresh object and refuses a changed EBX immediate, a different SEGDEF size, a different function name, missing D37 or call evidence, the initializer alone, and self-witnessing. Negative byte controls use an in-memory observation only. ## Publication From the repository root, after the D40 symbols update, create a whole-ledger batch with rule D39 and the current promote.baseline(). Run python -B tools/promote.py --batch build/proof4/batch.json --json --scratch build/p4 for dry verification. Check the original records and four additions before repeating with --publish. The short compiler path resolves directly under the repository root. The prior ledger SHA-256 is ddcefde459f46e7b4d88f05d88e325235d0131fafa9ea4d9cfac5c6bff32cf4c. The dry run and publication agreed except for the publication flag. The published recovery.json SHA-256 is 73d6212e3c03d498bc27e3ca3fce85713a9ed03ce7847017d7500dff0ccfcf03. Readback reproduced the entire prior ledger with only the four D39 additions. All 121 previous proofs survived unchanged. The two admitted spans belong to 3d_sound and winsound. See build/proof4/batch.json, dry.json, published.json and check_integration.py. D39 now discharges 125 consumers in 18 of 41 claimed placements. Of those consumers, 124 are closed and CHUNK_CreateBubble_ at 00406434 still depends on CHUNK_ProcessBubble, a deferred D40 identity. D39a adds four closures (408 bytes) without awarding any additional STRICT bytes. The 12 newly eligible foreign fields after D40 affect window, d3d_device, d3d_init and ddraw. None of those fields changes a placement result. On 2026-12-14, all 74 gate tests passed, including test_d39a_winsound_span. The independent verify.py --objcert and status.py replays agree on 125 discharges in 18 placements, with 124 closed. The D40 decision records the combined totals and all eight check results.
- 2026-12-14 D40 (proposed by proof4, accepted by the supervisor with the single-site narrowing): Accepted by supervisor review on the D39 baseline. The binding standard is the one used for the earlier proof batches. A distinctive observation (A) or converging evidence for the role (B) supports a confirmation at an existing address. For this batch, **withhold every B proposal with no other direct site outside the defining body and original witness**. Retain the A proposals in that group. The original seed alone does not establish a role. A distinct literal, exact SDK value, import, typed use pattern or diagnostic in the defining body can distinguish a single-site identity. A second site need not be a second function. These grades describe review confidence only. ## Scope of adoption The review covers 281 hypotheses in research/proof4/identities.csv. Start with the 273 guarded changes proposed in research/proof4/amend.json. Join on symbol, exclude B rows where other_direct_sites is zero, preserve change order and require the old status, kind and address. The narrowed amendment is build/proof4/amend.json. | Group | Proposed | Accepted | Kept as hypothesis | |---|---:|---:|---:| | A with another direct site | 107 | 107 | 0 | | A with no other direct site | 18 | 18 | 0 | | B with another direct site | 134 | 134 | 0 | | B with no other direct site | 14 | 0 | 14 | | H | 0 | 0 | 8 | | Total | 273 | 259 | 22 | The 259 confirmations comprise 36 function and 223 data identities. Preserve names, addresses, kinds, aliases, previous records and D6 provenance classes. Functional aliases remain functional aliases. This decision establishes binding identity only. It grants no original-name provenance, ABI, data extent, match, library or object ownership by itself. For the individual cases see the evidence, flags, seed and use columns in research/proof4, including cross.csv, uses.csv and the original review notes. * Deferred single-site B proposals are CHUNK_GetBlit, CHUNK_ProcessBubble, bullet_overlay_centre, bullet_overlay_left, bullet_overlay_right, collide_aliens, cyl_pt_in_tri, draw_diagnostic_lines, fall_intro_view, los2mat, movie_display_height, movie_display_width, movie_gradient_palette and strikePath. * Existing H holds remain air_radius, damp_jumping, enable_control, ground_radius, mortar_frames, movement_or_cursor, previous_anim and traversal_timer. The PS damp_chuting and damp_sproff correspondences and the apparent sound latch still deserve independent review. ## Application Ran python -B tools/symbols.py amend build/proof4/amend.json as a preview, then with --apply. Readback found precisely 259 changes. The catalog has 2,342 records, including 634 confirmed, 1,077 matched and 22 hypotheses. The reviewed research proposal is retained for comparison. Its 273-entry preview is historical and must not be used as the approved batch. | Input | SHA-256 | |---|---| | Original proposal | fed2e8b3ccbd3408faef0b626fdd2b1a964124d794ff3c1f45a929517c824e80 | | Narrowed amendment | cd786ce50cce4fe093ce38eef8a6da5ce2ab9774d3733094edc87887af6e46a8 | | Original symbols | 2c373c7e331e6dacddcb9f019a56ea9d617c96d14c7dc93c670a7ff78354b4fd | | Published symbols | 721485dc64fb143a7fbb423e0c3df331960961f5fafb31b5c298651039a7af34 | The original consumer dependency sets attribute 115 closures (52,576 bytes) to the narrowed confirmations. Holding D39 fixed, this gives 994 closed (242,884 bytes) and 83 pending. This intermediate split is dependency arithmetic. The protected replay includes D39a as well. The four additional winsound consumers each had only a BSS dependency, so the two gains are disjoint. ## Combined effect of D40 and D39a | Game C and reviewed assembly | Before | After | |---|---:|---:| | STRICT | 1,077 / 374,673 B | 1,077 / 374,673 B | | Closed | 879 / 190,308 B | 998 / 243,292 B | | Pending-binding | 198 / 184,365 B | 79 / 131,381 B | | Pending with BSS | 68 | 64 | | Pending only on BSS | 49 | 63 | The net gain is 119 closures (52,984 bytes). The increase in BSS-only cases reflects removal of identity obligations from mixed cases. Of 79 pending consumers, 63 have only BSS obligations, 15 only identity obligations, and one both. The mixed reader is bsp_leaf_tri_test_ at 00409c40 with cyl_coll and cyl_pt_in_tri. The residual covers 30 placement obligations and 22 hypotheses. See D39a for the exact publication and evidence. ## Post-publication replay, 2026-12-14 All eight checks exited zero. python -B tools/test_gate.py passed 74 tests, test_idata.py passed 8 and test_runtime.py passed 7. verify.py --objcert rebuilt 112 TUs and reproduced 1,077 STRICT functions, 998 closed and 79 pending, with seven RELOC_NORMALIZED entries separate. D32, D34 and D37 totals remain 22 OBJECT_STRICT, 3 SEGMENT_STRICT, one SECTION_STRICT (.idata, 3,584 bytes) and 306 runtime STRICT entries (37,983 bytes). symbols.py check verified 2,342 catalog rows. funcmap.py --check verified 1,379 Ghidra and 1,878 inventory entries. status.py and readme.py independently reproduced the results. Only the generated README progress block changed. The README function closure sentence counts game C only (901 closed and 79 pending). Adding all 97 closed assembly functions gives the combined 998. The 52 remaining targets and their individual user counts, sole counts and byte totals agree with the original census minus the approved changes. See build/proof4/checks.json, verify.log, status.json, check_results.py and build/p4/certificates.json.
- 2026-12-14 D34b (supervisor): extends D34a to `trace_undefined`, the count of unresolved externals in the diagnostic (incomplete) trace link. It changes whenever an accepted source change resolves or adds an external (small1: finish.c now references the defined game_window, 780 -> 779). All bytes, the clean link transfer, library and DLL order and the 109 resolutions stay frozen.
- 2026-12-14 D41 (supervisor review of zero1b): publish create_bullet_, init_direct_draw_ and the four DirectDraw
  dependents (shutdown_dd_, lockFrame_, unlockFrame_, _enumerate_draw_driver@16) with the two new DirectDraw data
  records (a 2,960-byte _BSS at 00582a90 under D39, and _DATA 00492310), the refreshed tr_bull record and the
  guarded D40-standard identity amendments (DirectDrawCreate_thunk, IID_IDirectDraw2, airstrike_available, ...).
  A rejected alternative: zero1's `volatile` store in ddraw.c, a scheduling steer without evidence. Accepted
  instead: a `Surface **surface_out` local that names the CreateSurface output (`&primary_surface`, later
  `&render_target`). It is ordinary C, but no independent evidence shows the original spelling, so it is recorded
  as a reconstruction (D25a), like the D25 tests. ddraw.c also now uses the confirmed names force_software,
  force_hel, game_window and diagnostic_buffer.

## D34c: idata local-header pins are diagnostic (2026-12-15)
`tools/idata.py` pinned the bytes of the two local movie headers. The r3m publish moved two externs from
`mve_player.h` into `mve_player.c`, which made the pin fail although every byte and the import order were equal.
Like D34a/D34b, a header mismatch is now only reported: each TU's preprocessed text is pinned in recovery.json by
promote, and the derived import order is still compared against research/idata1/order.json, which is the proof.

## Round 3 integration note (2026-12-15)
Seven astra xhigh lanes (research/round3/) added 20 STRICT functions: 1,090 -> 1,110 / 387,853 B.
- r3a: the source now uses the catalog names `palette_444`/`palette_565` (confirmed by texture-upload witnesses
  00475542/004753f8). Only the two matching `data_map` keys in recovery.json for src/d3d/palette.c were renamed;
  their VAs are unchanged (research/round3/r3a/anchor-proposal.json).
- r3bind: eight D40 identities (DirectInput mouse/keyboard state, window cursor fields, SDK GUIDs and the
  DirectInputCreateA thunk), each with instruction sites in research/round3/r3bind/amend.json.
- r3e `quit_window_` (window.c, 40 B) is held: it moves one intra-object PostQuitMessage site in the frozen D34
  order (78 -> 77) while all .idata bytes stay equal. Publishing it needs a reviewed verifier change (D34d proposal).

## D34d: idata site offsets are diagnostic (2026-12-15)
Round 3 matched `quit_window_` (window.c), which moved one `PostQuitMessage` reference inside window.c's own
object from offset 78 to 77. The frozen D34 order records those intra-object site offsets for each import's first
module. They come from the candidate object, not the oracle, and cannot change the import order; all 3,584 .idata
bytes and 109 thunks stayed equal. `reviewed_order` now ignores `resolution[*].first.sites`; the first module,
its rank, the external and its index are still compared (test_idata covers both directions). Approved by the user.

## Round 4 integration note (2026-12-15)
Resumed round-3 lanes added 13 STRICT functions: 1,111 -> 1,124 / 393,937 B (research/round4/).
- r4b's `STREAM_LAYER_MATRIX` macro (layer*3 rows of 16 bytes) and r4e's parameter-cursor copies in gfx_fade are
  D25a reconstructions: the arithmetic is evidenced by the binary, the exact spelling is not.
- r4m's `_movie_wait_for_clock` (53 B) is held: its patch passed in the lane's isolated copy but in the real tree
  changes the accepted `_movie_set_graphics_mode` extent (4 != 3). Cause not yet diagnosed.

## Round 5: pubmk keeps compiler profiles (2026-12-15)
The held round-4 movie match failed only because tools/pubmk.py wrote manifests without each TU's `profile`, so
promote rebuilt msvc42 movie sources with the default Watcom profile. pubmk now copies any non-base profile from
recovery.json. `_movie_wait_for_clock` and `_movie_sync_audio` then published (1,131 / 398,083 B).


## D42: WC11 WCC386 runs from a fixed 42-byte private directory (2026-12-15)

**Problem (Q11).** r6q11 (research/q11/REPORT.md) showed that WCC386 11.0 allocates absolute source and debug
paths on its own heap before code generation, so the compiler's working-directory length shifts later heap
addresses. Two observed consequences: the multiply optimizer (wccd386.dll 7db1c) reads a byte of a stale temp
pointer as a constant kind (setupob.c), and with -d2 an uninitialised block field inherits a previous block's
alignment sentinel (tr_alcmd.c). Preprocessed input was identical in every case; only paths changed. The gate's
compiler cwd was `scratch()/cc/cXXXXXXXX`, i.e. it followed the caller's `--scratch`, so a lane's choice of
scratch path could change accepted output.

**Decision.** tools/cc.py runs WC110 WCC386 in `INFRA/cc/c<8 random>` regardless of the output scratch, and
fails if that path is not 42 bytes of ASCII. 42 is the existing default; the full ledger (1,133 STRICT /
399,267 B) replays with it, and with nested output scratch (research/q11/pinned.json). Other compilers are
unchanged. This makes verification independent of the caller's scratch path; it does not choose a path to
create a match. Header roots and the checkout path remain part of the compile environment (moving the checkout
changes the length and now fails loudly rather than silently changing output).

**Not decided.** setup_one_ob_'s natural Point3D cursor spelling matches only at cwd lengths 37..40; it is
UNRESOLVED under the canonical 42. The embedded `..\mdksrc\` names do not determine the original absolute
build path, so no per-TU path is chosen to admit it. tr_alcmd also varies at a fixed path with heap region
order (rare at 42: 48/48 samples stable); the gate keeps rejecting any changed object.

## Round 6 integration note (2026-12-15)

Four focused lanes (research/round6/, research/q11/), USD 31.08, 0 new STRICT functions. Applied: r6bind's five
reviewed identities (draw_arena_current 00490dc0, d3d_submit_fan 00471ea4 confirmed, english/french/german_keys)
via symbols.py amend; D42 compiler-path pin with test_gate updated to assert it. Held: ENDLEV_PlacePolys_ (exact
body; needs a reviewed exception for the nonadjacent shared return at 0040b18d inside splitPoly_), init_direct_input_
(SDK data in AUTO needs a reviewed library-data validator; r6bind/sdk.proposed.json), the r4 sound member
corrections (accepted but the functions still differ). Leads: STREAM_HandlePower150_ 1 B, DAMP_CheckHang_ 2 B,
SOUND_ProcessConicSound_ 5 B (stack slots), CHUNK_RunStreamer_ 14 B, SAVE_ReadTravData_ 24 B, load_menu_ 51 B.

## Round 7 integration note (2026-12-15)

Single-target lanes on the round 6 near misses (research/round7/). Published: DAMP_CheckHang_ (1,536 B; declaration
order, `high` at function scope, double Z subtraction like the existing X and Y) and STREAM_HandlePower150_ (308 B;
shared STREAM_LAYER_MATRIX macro and 32-bit integer copies of the coordinates, as in tr_alcmd.c). Both spellings are
D25a choices. Total 1,135 STRICT / 401,111 B. Held: SOUND_ProcessConicSound_ (812 B exact, 30 peers kept) because the
D39 order check finds 8 unexplained bytes between 3d_sound's _BSS end 004d3a28 and abortcon's `selection` 004d3a30.
D39 is unchanged; lane r7align tests whether abortcon's original _BSS had 16-byte alignment.

### r7align: ConicSound stays held (2026-12-15)

**Verified rule (research/round7/r7align/REPORT.md).** WCC386 11.0 keeps a maximum alignment per segment. A
file-scope typedef of an 8-byte-aligned type (double, __int64, or a struct containing one) or a mutable automatic
double raises _BSS from 4 to 16, even though neither is stored there. 48/48 repeat builds were stable.

**Rejected: abortcon.patch.** It adds `typedef double MenuRow` and folding macros to abortcon.c. The batch passes
(1,136 / 401,923 B, all D39 consumers kept), but the typedef has no source evidence and exists to raise alignment.
MDK95 also argues against it: there `selection` is at 004a1e28, not 16-aligned, so an unconditional typedef in this
file would need the 95 source to differ.

**Tested and refuted in this form: a shared Win32 typedef.** WINNT.H declares `typedef __int64 LONGLONG`, and
windows.h does give alignment 16. Most placements start on 16-byte addresses. Adding LONGLONG to
src/include/win_api.h and including that in abortcon.c kept every function claim in the 19 rebuilt TUs, but the gate
lost D39 consumer 00473d20 (ddraw.c). Likely cause: the preceding d3d_init.c base 00581e98 is not 16-aligned although
that file uses Win32. The trial was reverted.

SOUND_ProcessConicSound_ remains byte-exact and held; D39 is unchanged. Evidence that would settle it: which original
headers each TU included. The placement bases (aligned or not) now constrain that per TU.
tools/pubmk.py now splits name@va at the last '@', so stdcall names such as `_window_proc@16` work.

## D43: batched source search, and what may be published from it (2026-12-15)

**Problem.** Lanes spent most of their time compiling spelling variants one at a time. One `cc.compile_one` takes
0.33 s, of which 0.24 s is re-hashing the toolchain. The old permuter sampled a few thousand variants per function.

**Change.** `tools/bsearch.py` appends 120 renamed variants of one function to the unmodified TU and compiles them
together, about 3,000 variants per second on this machine. It selects by overall score, by best match on random
subsets of the original instructions, and by merging complementary variants. It is diagnostic only. A variant with no
differing byte is rebuilt alone in the real TU by `gate.rebuild` with every accepted peer required to stay STRICT,
and publication still goes only through promote.py. The verifier, the gate and the inventory are unchanged.

**Control.** Started from the source before 02608c5, it found GiveDampPickup_ in 164 s (68 s after the selection
change). Reduced, the hit contained the same two edits that were published by hand.

**Rule for publishing a hit.** Edits need not preserve meaning while searching, because byte equality decides. The
published source must be natural C with correct types: no integer holding a pointer, no cast without a reason, no
names such as `value`, no unused variables. When several natural spellings match, D25a applies. A match that exists
only in an unnatural form is reported, not published.

**Not adopted.** Padding declarations (Lemmings 95), costed non-source interventions (reprobit), `volatile` or pragma
levers (KKND, vibesynd), assembly stand-ins (Theme Hospital). See research/review8/REPORT.md.

GiveDampPickup_ itself (608 B): `char *item = item_types[i]; name = item;` and an if/else for the number. An earlier
lane had excluded the copy as redundant; about 60 other spellings failed, and the search now confirms it.

## D44 (approved by the owner and applied 2026-12-15): four initialisers stored before their object's first function

Same class and same mechanism as D9 and D29. Each is loaded by address by one reader, which copies the exact length:
- [0040fec0,0040ff78), 184 B: HIGHLOW 00412fb3, ECX = 46 at 00412fa2, REP MOVSD at 00412fbe. Byte table in fall_3d.
- [00475860,00475868), 8 B: HIGHLOW 00475b63, two MOVSD at 00475b72 (sky_draw_).
- [00475fd0,00475fe8), 24 B: HIGHLOW 00476b0e and 00476b19 load 00475fd0 and 00475fdc, three MOVSD each.
- [00474490,00474494), 4 B, added in round 9: HIGHLOW 00475323, MOV EAX then MOV [EBP-30],EAX in load_texture_surface_, passed
  to palette_565/555 as a four-byte colour. The template of `byte black[4] = { 0, 0, 0, 0 };`. 0047448c..00474490 stays filler.

Recorded today as padding or unknown. Proposed: data-in-code with `object_prefix`, as in D9. No function start, end,
eligibility or byte credit changes. It would let the gate consider backdrop_setup_ and render_d3d_test_, whose bytes
already agree, and then open_d3d_. Since round 9 also load_texture_surface_ (build/p4/tx3.c, exact in natural C).

Applied: config/inventory_overrides.json, regenerated config/functions.json (only 6 gap spans replaced by 8, every
function record identical). StartWind and texture_start_level_ now own the template in front of them, so map and sources
had to change in one step. `tools/promote.py` accepts an `inventory` entry {previous, new} in a batch for that: it
extends accepted claims by newly mapped leading data, moves the map hash, and replays the whole ledger as always.
Matched with it: load_texture_surface_, backdrop_setup_, render_d3d_test_, open_d3d_ and FALL3D_SetupRadarModel_. Writing
the templates as byte arrays is refused by the source rules; they are typed records (RadarFace, PaletteColor).

## D45 (approved by the user 2026-12-15): the original inasm_ routines

research/inasm/REPORT.md shows that 22 unmatched functions contain six fixed inline assembly routines, four of them
named `inasm_...` by the Mac build's own symbols, and that seven of the functions become byte-exact when the routine
is declared inline. AGENTS.md forbids inline assembly standing in for compiled C. Here it would be the original
construct, but the rule and the verifier need an explicit exception.

Form: one header, `src/include/inasm.h`, holding exactly these six routines in mnemonics, no byte codes. The
verifier allows a `#pragma aux` body only in that file and only at a pinned SHA-256. No other file may define one.
Functions that use it stay subject to every other check and are counted as STRICT, and the README states how many
functions and bytes contain an inline routine. Not a precedent for any other function without the same class of
evidence.

Applied 2026-12-15:
- `config/inline_routines.json` holds the pin, the six names and the 22 functions known from the original bytes.
  `tools/gate.py` accepts the six bodies only in that header, and preprocessed text may contain only those exact
  statements. `tools/test_gate.py::test_d45_inline_routines` covers altered, added and misplaced bodies.
- The bodies declare only their parameters (`parm [eax] [edx] [ebx]`), no `modify` list. A list with an empty register
  set, the first draft, is contradicted by `project_point_`, where the original saves the pointer it passed in EBX.
  The plain form fits every function tested.
- The new header changes the digest of `src/include` recorded for D34. `headers` in research/idata1/inputs.json, the
  fingerprint of that file in order.json, and the same fingerprint in `tools/object_data.py` were refreshed after
  review: `sources` and every field of the import order are unchanged, the 3,584 `.idata` bytes and 109 thunks stay
  equal. Adding or editing any shared header needs this step.
- RDTSC in `timer_now` (0043a4bc) and the x87 control word pairs in `event_loop` may be inline assembly too. They are
  not covered.

## Round 8 integration notes (2026-12-15)

Control result, D43 and the method review: research/review8/REPORT.md.

**Matched:** COL_Reset_, DRAW_SortAndDrawPolyList_, d3d_submit_fan_, d3d_set_material_, CHUNK_DrawBlit_,
blit_scaled_to_frame_, ENDLEV_Init_, animate_alien_model_, arena_aliens_, DRAW_objects_, GiveDampPickup_.
1,135 / 401,111 B to 1,146 / 409,387 B.

**Search corrections.**
- Masked relocation fields hid swapped calls. The scorer now compares the target of every call and global that the
  symbol database knows.
- A copy at the end of the TU does not always compile like the function in its place: 11 of 89 open and about 7% of
  accepted functions differ (shared return tails, register knowledge about functions compiled earlier, end padding).
  For those the best variants are now also compiled in place.
- Compiler state (D42) is *not* what keeps the near misses open. The best source of each open function, compiled 120
  times at different positions, gave the same object in 99% of copies, and no unresolved function was exact in some
  states only.
- A mode that shuffles function-scope declarations runs when every instruction lines up and only stack homes differ.

## D46 (approved by the owner and applied 2026-12-15): held MVE entries with a public counterpart

Ten held entries of the third-party movie library have no caller in MDK, so the inventory marks them not eligible. A
public, independent reconstruction of the same library has a separate function for each, with the same parameters,
effects and file order (research/mve_public/REPORT.md). Proposal: treat that correspondence as the boundary review
for exactly 00485e80, 00485eb0, 00485ec0, 00485ed0, 00485ef0, 00487520, 00487590, 00487670, 00487720 and 00487970
(1,260 B). Starts, ends and the denominator stay unchanged, and every other STRICT check still applies. 00485ba0,
00485be0 and 00485d40 stay held: the first has no counterpart, the other two do but are not written yet.

Applied: config/held_reviews.json lists the ten entries, `funcmap.apply_held_reviews` refuses any entry that is not a held,
uncalled third-party function with the recorded end. All ten are STRICT. `test_d46_held_reviews` covers it.

## Round 9 integration notes (2026-12-15)

**Matched after D45:** CalculateObjectTFBBOX_, STREAM_Draw_, FALL3D_GenerateLUTs_, tmove_damp_ (3,184 B, found by the
unattended search). 1,161 / 418,697 B to 1,165 / 424,617 B.

**Search corrections.**
- A variant whose scalar local is read before it is written is now rejected. Such variants had scored well by leaving
  a register undefined, and 10 to 11 earlier results were contaminated.
- A pair of swapped stack homes counts once, and a float constant in place of a double constant costs more.
- New operation `separate values`: one name per reassignment of a reused variable.
- `bsearch_min.py` pointed at a file in `src/` overwrote it with search output. The file was restored from Git, and
  the tools now refuse work directories inside `src`, `assets`, `config` and `tools`.

**Going from an exact artificial hit to natural source.** Searching again from the old source with artificial edits
forbidden found nothing in five of five functions (12 minutes each). Removing only the artificial edits from the exact
hit and searching from there solved FALL3D_GenerateLUTs_ in 8 minutes and brought FALL3D_RenderLandscape_ from 148
to 11. do_bullet_camera_ (136) and BulletTurn_ (22) were not solved that way.

**Byte-exact but waiting for natural source:** do_bullet_camera_, FALL3D_RenderLandscape_, BulletTurn_.

**Cost of worker lanes** (Codex token counts times the prices in research/efficiency/tokens.py, where the model price is
the owner's estimate; the supervisor is excluded):

| Period | Lanes | Cost | New STRICT | Per function | Per KB |
|---|---:|---:|---:|---:|---:|
| Rounds 5 to 7 | 15 | USD 129 | 7 (4,334 B) | USD 18 | USD 30 |
| Rounds 8 and 9 | 18 | USD 91 | 29 (22,898 B) | USD 3.2 | USD 4.0 |

Of the 29, 16 use the inline routines of D45, so the search is not the only reason for the drop.

## Round 10 integration notes (2026-12-15)

1,165 / 424,617 B to 1,182 / 431,113 B: 5 functions with D44, 10 with D46, finished_material_load_ and
DAMP_ControlBomber_ from a lane plus the search.

Five Astra lanes (USD 23.5, 20 to 30 minutes each) rebuilt the structure of 32 far functions and left the spelling to
the search. Reports: research/round10/.

- **A correct structure can score worse.** finished_material_load_ went from 233 to 1,171 when the lane replaced a wrong
  shared local by two global reads, and the search then matched it in one five-minute run. DAMP_ControlBomber_ went
  from 424 to 1,849 with local scopes and operand order restored; the search then only swapped two statements and two
  declarations. damage_area_, STREAM_action_ and others are still open. Judge a lane's version by
  its operations, not by its score.
- After one search run: BSP_PlaceObjects_ 5,633 to 888, tmove_bullet_ 643 to 118, move_video_view_ 353 to 327,
  camera_check_walls_ 343 to 280.
- Editing a function moves the `__LINE__` values after it. traverse.c and fall_3d.c carry pinned line numbers, so keep
  the line count or adjust the marked gap.
- The batch size of the search now shrinks with the function size: draw_damp_ (3.6 KB) hit the compiler timeout with 120
  copies in one file on a loaded machine.

## Round 11 preparation (2026-12-15)

- The search score compares constants by value and honours file scope now. Before, a multiply by an unnamed constant in place of a
  variable, or by a wrong constant, cost nothing. Nine best versions scored worse afterwards, cyl_bsp_coll_node_ 100 to 352 and
  damage_area_ 1,055 to 1,292 among them. 259 sampled accepted functions compiled in their own file: all score 0 except three with
  differences from before this change (a static's namesake in keys.c, two with placement effects of the copy).
  The gate is not affected: it never used this score.
- `tools/like.py` searches the original code of accepted functions for an instruction pattern.
- The search runs its compilers below normal priority.

## Round 11 integration notes (2026-12-15)

1,182 / 431,113 B to 1,191. Seven Astra lanes worked on 51 stalled functions. Reports: research/round11/.

- **Structure membership of a global matters.** Watcom schedules and reuses loads differently when a global is read as a member of a
  larger structure than when it is a separate `extern`. Eight functions became exact by this or by a lane's structure fix, most of
  them straight from the readable version in `src/`. The search could not find it, because it edits function bodies, not
  declarations, and its best versions had moved away from the source that was right.
- The structures are not chosen to fit. The PS1 symbols give the global `state` with its type and field order, and the PC addresses
  have the same spacing (`StateStruct`, now `src/include/state.h`). The save game copies the player object as one block of 724
  bytes (`Damp`, `src/include/traverse.h`, which now has a named field for nearly every offset). Where a field is listed in the PS1
  symbols as a variable of its own (the `damp_` names), the membership on PC rests on the layout, the block copy and the code.
  `VIDEO_POS` / `PREVIOUS_VIDEO_POS` in winvideo.c are weaker: two adjacent x, y pairs, inferred from the code only.
- `tools/members.py` probes one function for this: each global as its own structure, inside `damp_loc`, or grouped with its neighbours.
- **The reverse also holds.** Changing every file to the structure view breaks accepted functions (for `state`: STREAM_Draw_,
  DRAW_objects_, options_action_). Some original files did name the fields as separate variables, or our spelling there
  compensates. So convert per function and keep what the bytes show, not wholesale.
- BulletTurn_ came from a lane's natural version (21 points off) plus one search edit: the angle and the returned error share a variable.
- `test_gate.test_diff_peer` counts the literal references of muse5.c that lie in functions which still differ. Its expected number
  went from 11 to 7, because muse5_plane_ is now equal. Checked against the committed source: the four entries that left are
  00477a45, 00477a62, 00477a76 and 00477a8e, all inside muse5_plane_, and none was added. The verifier is unchanged.
- **DRAW_objects_nosort_ (0040e018, 556 B) is byte-exact and held** (research/round11/held/0040e018.patch). With it drawobj.c is complete,
  and the D39 order check then finds 12 unexplained bytes between its _BSS end 00501444 and draw_tri.c's 00501450. draw_tri.c's _BSS
  would need alignment 16, as abortcon.c's does for SOUND_ProcessConicSound_ (round 7, r7align). findhit.c, bni.c and d3d_device.c
  show the same. No type was added for this: which headers the originals included is still unproved. D39 is unchanged.
  Nearly all files that use Win32 start on 16-byte addresses, which fits a shared `windows.h` (its LONGLONG gives alignment 16).
  d3d_init.c (00581e98) is the counterexample that needs an explanation first.
- do_bullet_camera_ is STRICT in readable form (1,192). It needs one of its globals read as a structure member, and any one of four
  works. Used: `GAME_STATE.drawscreen`, which the PS1 StateStruct names. `stereo_enabled` and `stereo` lie at +0xb6 and +0xba of the same
  object, so they are probably state fields too. Open: their use in the other files.
- `tools/members.py` over all open functions and all pairs of globals for the near-exact versions: no further near miss is explained by
  this. What remains there is mostly the placement of a few stack slots.

## D47: files that use the renderer see a Windows type (2026-12-15)

Applied as a source change. The verifier, the D39 order check and the function inventory are unchanged.

**Question.** DRAW_objects_nosort_ and SOUND_ProcessConicSound_ were byte-exact but held: with them drawobj.c and 3d_sound.c are
complete, and D39 then found unexplained bytes before the _BSS of draw_tri.c and abortcon.c. Those gaps are alignment fill if the two
files have a 16-byte aligned _BSS. WCC386 gives a file that alignment when it declares an 8-byte type (research/round7/r7align).

**Evidence.**
- The three builds differ. The 8 fill bytes before `selection` (abortcon.c) are in MDKD3D and MDK3DFX and not in MDK95. The same holds
  for display_row, previous_mode, movie, loadmats.c, bni.c, chunks.c, col_lut.c, drawobj.c and draw_tri.c: 16-byte steps in the 3D
  builds, 4-byte steps in MDK95. So the cause came with the 3D renderers and is not in the game's own code.
- In MDKD3D the files whose _BSS provably starts off a 16-byte address are 3d_sound, streamer, interbsp, intro, loadmto, mem, optsound,
  optutil, soundset, state_scale and d3d_init. Except for d3d_init.c none of them uses the renderer beyond start_frame_ and
  end_frame_. The files that call clearVideo_, lockFrame_, read_palette_ or the d3d_submit_ functions all fit 16.
- `windows.h` has such a type (`typedef __int64 LONGLONG;` in winnt.h). For MDK3DFX the Glide header does the same with a double.

**Change.** `src/include/win_types.h` holds that one typedef. `src/include/video.h` is new, holds the screen and palette functions that
were declared in menu.h, stats.h and several .c files, and includes it. draw_tri.h includes it too. `last_fall_time` is now a static of
FALL3D_HandlePlayer_, its only user, which explains the 4 bytes before findhit.c.

**What is inferred.** The header names and the split are ours; the original may have had one renderer header that included windows.h.
A type that only has an effect on alignment was refused in round 7 because a single file was the only reason for it. Now one rule covers
the files that use the renderer and a second build agrees.

**Open.**
- d3d_init.c uses the renderer and Direct3D and still starts at 00581e98, 8 mod 16. It declares clearVideo_ itself here and does not
  see the type. Four bytes before it (00581e94) are not referenced by any code.
- bni.c, col_lut.c, muse5.c, readcfg.c and loadmats.c also have a 16-byte start and do not see the type in our source. D39 does not test them yet, because a
  neighbour is incomplete or the gap fits. Expect the same question when they are finished.

Data and scripts: research/round12/.

## Round 12 integration notes (2026-12-15)

- 1,192 to 1,194: DRAW_objects_nosort_ (556 B) and SOUND_ProcessConicSound_ (812 B).
- **Moving a declaration between headers can reorder a file's _BSS.** The order depends on a counter over all declarations (period 25).
  optutil.c, perfchec.c and optsave.c each broke once during this split. `research/round12/bssord.py` prints the order for every file;
  run it in a worktree of the last commit and in the changed tree and compare before publishing. The allowed range is wide (about 20 of 25 positions), so
  it says little about where a declaration really was.

## Reason, then search: the short loop for lanes (2026-12-15)

Taken over from rayman_recon (its docs/BSEARCH.md, commit f994ff1), where long lanes used 35 to 90 million input tokens each, almost all of it the
session reading itself again. Its first lanes with the short loop used 1 to 2 million in half an hour. They had no exact function yet at that
point, so the cost per match is not known there. Measure it here (build/p4/cost.py) before scaling up.

- `tools/packet.py`: one text per function, 1,500 to 6,000 tokens. New against Rayman: the original parameters and locals of the PS1 version, which exist for
  32 of the 54 open functions, and `--type` for a structure definition.
- `tools/round.py`: hand-written causes and the search in one command, with a record of every cause tried, so a trimmed or new session does not repeat them.
- `tools/best_bodies.py`: best version per open function. Scoring only the body inside the current file hid good versions that need
  their own declarations (camera_check_walls_ 952 instead of 7, tpath_alien_ 13,051 instead of 18). It scores both. 27 of 54 open functions are
  within 155 points.
- Lanes run with `-c model_auto_compact_token_limit=45000` and about six functions each.
- `tools/bsearch.py` talks to its workers over plain pipes (a Codex sandbox refuses ProcessPoolExecutor), keeps its time limit inside a generation
  (a 0.2 minute run on a 2 KB function took over two minutes) and can name a pointer-typed temporary.
- One code segment per copy: measured on all 1,009 accepted base functions, of which 994 can be tested. Plain copies: 55 do not score 0. Own segments: 38. The tool now
  takes the layout that agrees with the function compiled in place. With that and a fix for the filler after a copy, 25 remain.
  `research/round12/batch_selftest.py` repeats the test; run it after every change of the scorer.
- A recursive call was compared as a masked reference, so a recursive function could not reach 0. That hid cyl_bsp_coll_node_, which the lane had exact.

**First result (2026-12-16).** Lanes r12b and r12c finished twelve functions in 55 minutes: four exact (4,444 bytes).
draw_sniper_bullets_ waited only for `camera_keys`, confirmed by its data: four entries of seven floats, stepped with stride 28.
cyl_bsp_coll_node_ visits the far child in a loop, not by recursion, and uses the original MAT_dot and MAT_planedist routines (D45).
destroy_alien0_ tests the hidden flag inside the search loop and has a second loop counter. 1,194 to 1,198.

**Cost: no clear saving per match yet.** In weighted tokens (cached input at a tenth, output eightfold, `research/round12/lane_cost.py`) round 11 spent 6.87M on seven lanes and 51 functions, and
the project gained nine functions (1,182 to 1,191), about 0.76M each. Part of those nine came from the supervisor's structure probe, not from a lane. Lanes r12a, r12b and r12c spent 3.11M
for four, about 0.78M each (r12a, 1.26M, found none). The mean context fell from 57k to 32k. The functions differ and this wave started from round 11's near misses, so the two numbers do not
show that the short loop is cheaper. The count "exact files" of the tool covers only `build/lanes` and includes reduced copies; count accepted functions instead.

**Negative result: walking over stack layouts (2026-12-16).** In eight open functions every instruction is right and only stack homes differ (tmove_bullet_, draw_effect_, camera_check_walls_,
write_palette_, setup_alien_draw_, hit_vec_bbox_2_noz_, tpath_alien_, hit_vec_bbox_2_). `bsearch.py --walk` keeps all versions with the right instructions instead of the best scores.
One and a half minutes each gave 72 to 8,549 layouts per function and no exact one; only hit_vec_bbox_2_ improved (55 to 41). In five of them versions exist where all wrong homes are right, but then at least
4 to 63 others are wrong. In draw_effect_ no version corrected any of the three. Likely cause: our set of variables differs from the original's. The lane brief now says so.

**Further results (2026-12-16).**
- optperf_draw_ is STRICT (1,199). The submitted winding and the texture corners were wrong in our version. The original frame holds three texture corners, 8 untouched bytes and three
  vertices as one object. Two separate arrays score about 1,580, a structure with three corners 46, with four corners 0. That the corners and vertices form one object and that there is room for
  a fourth corner is measured. The type and its names are ours. `angle` (00491390) is confirmed by its five uses, all in this function.
- draw_arena_: FAN_Show runs only when `option_a` is set (004189c5 jumps past it). Corrected in src, the function is still open.
- load_menu_ (00429100) is byte-exact only with a hand-computed offset into `save_names` and a cast to double on an integer argument (research/round12/leads). Not published. The plain
  version scores 58 in place: one addition at 00429511 uses the other register. Tried without effect: save entries as a structure, 80 spellings of that site in place, 1,936 combinations of
  both file name sites in the batch, globals as structure members, 106,000 search variants. Its batch score (110) and its score in place (58) disagree, so use `research/round12/inplace_diff.py` there.
- airstrike_anim_: the version that scored 5 writes through an uninitialised pointer. The best valid one scores 15.

**Second short wave: r12d, r12e, r12f (2026-12-16).** 18 functions, 2.20M weighted tokens, under one hour. Four became exact from their results (optperf_draw_, traversal_action_, nextDemo_,
hit_vec_bbox_2_), about 0.55M each. The first wave cost 0.78M each and round 11 about 0.76M. Over both short waves it is 5.32M for eight, 0.66M each. Better, but still with few functions behind it. 1,199 to 1,202.
- traversal_action_ (3,152 B): the lane had every instruction right and 44 references without a proven name. Most had one already under another spelling (teethInFlight, last_red_flash, damp_sshakex,
  palette_changed). `research/round12/unproven_names.py` lists them. Two small locals (`right`, `current`) are needed for the bytes. Which ones the author had is open: other pairs give the same code.
- **Macros hide the spelling.** hit_vec_bbox_2_ became exact when the six faces were written out instead of made by one macro, because the faces differ slightly. The search cannot edit inside a macro.
  Its sibling hit_vec_bbox_2_noz_ also reaches zero that way, but only with four odd locals, each in one face. Not published, a more natural form is wanted.
  Five more searches (1.48 million variants) and 10,345 combinations of natural edits gave one further exact version, as odd as the first, and a consistent natural one at 24 (both in research/round12/leads).
- `draw_disabled_box` takes the light tables and a box, as its caller shows. The body is empty on the PC.

**Third short wave: r12g, r12h, r12i (2026-12-16).** 1,202 to 1,204 so far.
- draw_damp_ (6,032 B, the largest function that was open) and palette_555_ (228 B) are STRICT. In draw_damp_ the order of the jump transitions, the surf jump increment and one snapshot of a
  frame count were wrong. Ten names confirmed (research/round12/amend4.json).
- `traversal_timer` (00491f30) selects the next pair of footstep sounds. It is no timer, but an accepted function relies on the name and `symbols.py` refuses such a rename. Left as it is, with a comment.
- palette_555_ has the catalog name. As for palette_444 and palette_565 (round 3), only its key in the `data_map` of src/d3d/palette.c in recovery.json was renamed. The address 004704d4 is unchanged.
- Several inherited best versions were invalid C that only imitated registers: DAMP_ControlSnowBoard_ (1207), showBitmap_ (847), set_palette_range_ (206). The valid ones score 1276, 986 and 285.
- tfire_gun_ (2,088 B) is STRICT: 1,205. The lane corrected the control flow (600 to 46, only the slots of two points exchanged), then `bsearch.py --walk` found the declaration order in four
  minutes. The order counts across types, so the hit had 16 to 21 declaration groups. `research/round12/declaration_groups.py` moves variables next to others of their type and keeps exact results:
  3,407 of 25,417 orders were exact, the tidiest with six groups. The order is one that fits, not a proven original.
- The same walk on calc_camera_ gave nothing (113,817 variants, best 109). 18 of its 57 wrong homes never appeared in any version, so its variable set is wrong and not only the order.

**Round 13 (2026-12-16).**
- BirdsEyeView_ (512 B) is STRICT: 1,206. One local holds first the view height and later the camera height (`height`); the search found that merge and the declaration order in 77 seconds.
  `overhead_height` was a name of ours for `eventPosition.z` (00490de4 + 8) and is gone.
- Correction to the negative result on stack layouts above: those walks ran for only 90 seconds. With 15 minutes each tmove_bullet_, draw_effect_, camera_check_walls_, write_palette_, setup_alien_draw_ and
  tpath_alien_ still have no exact version (96 to 87,284 layouts). profile_display_ went from 71 to 19.
- Why slots move: the home sort is an unstable shell sort over all names of the function (63 to 237 here), so one temporary more or less anywhere exchanges unrelated slots. `research/stackslots/invert.py`
  replays the sort with names added, dropped or moved and lists the single changes that give the original's layout. camera_check_walls_: one more 8-byte name at place 60. setup_alien_draw_: `run` placed
  among the compiler's own temporaries. draw_effect_ and tmove_bullet_: no single change, so at least two things differ there. It explains and directs; it does not prove a source.
- camera_check_walls_: the odd `double value` block is not needed, the plain sums score the same (7). 16,560 forms of those four statements gave nothing better.
- setup_alien_draw_: five sets of loop counters, a separate pitch variable and the plain comparison, 54,400 variants in 893 objects, stayed at 14.
- setup_one_ob_ (728 B) is STRICT: 1,207 (lane r13c). `error_message` in setupob.h was a name of ours for `diagnostic_buffer` (004d1a50, confirmed). The lane held the version because its first `memcpy` calls
  overlap. The original does the same: 00430d23..00430d32 is the compiler's inline memcpy inside one buffer. The comment in the source says so.
- Moving a line that contains `__LINE__` can change far more than the pushed number: the value takes part in the sharing of constants. Test header changes in the header itself, not by pasting it into the file.
- Lane r13d had the seven functions where only stack homes differ, and `invert.py`. Two became STRICT: hit_vec_bbox_2_noz_ (1,012 B; the two midpoint values in separate scopes) and setup_alien_draw_
  (1,476 B; its own loop index for the object loops, `run`, `rise` and `newvpnz` in the path block). `sniper_depth` and `sniper_lock_disabled` were names of ours for `damp_snipergo` (00573a64) and
  `bullet_view_mode` (00573b08), both confirmed. 0.73M weighted tokens for both.
- BSP_PlaceObjects_ (2,008 B) is STRICT: 1,210. Lane r13b corrected the branch order (968 to 16), the layout walk closed it in 144 seconds. `radius` and an address of the compiler have the same priority
  (1220 each), so their order depends on the rest of the function. Two named intermediate values (`mid`, `half`) are needed in the first sphere calculation and not in the second. Other spellings with the same
  effect exist (a chained assignment to `radius`), so this detail is one that fits and not proven. It calls `inasm_MAT_planedist` (D45), as the original bytes show. `research/round13/tidy.py` groups
  scattered declarations of an exact version.
- Round 13 so far: tfire_gun_, BirdsEyeView_, setup_one_ob_, hit_vec_bbox_2_noz_, setup_alien_draw_ and BSP_PlaceObjects_, 3.8M weighted tokens for four lanes (0.63M each).
- Round 14: STREAM_action_ (1,664 B) is STRICT: 1,211. Lane r14a had the exact bytes and rejected them, because `byte level = stream.fadepalettein * 256.0` is out of range when the fade is 1.0. The
  original does exactly this: FISTP and then `mov al, byte ptr` (00435812..0043581a), the direct conversion to a byte, where a conversion through `int` loads the whole word. The supervisor allowed the form for that
  reason, not for the score. A brief must say: follow the original when its bytes show a conversion that C leaves undefined, and report it. The value wraps to 0 only in a frame where the fade is exactly 1.0.
- A sample of 127,000 combinations of natural forms removed the casts on the colour values; after that a 200 second sample of declaration orders gave 23,000 different exact versions, so the order is not evidence. Two `(double)` casts on the fade steps and the
  local `kurt` are still needed. `+=`, `-=`, `1.0 * dt` and the plain `g_frame_dt` are not exact. The names stereo_enabled, save_stereo_camera, restore_stereo_camera and set_eye replace our own four labels in
  stream_render.h; stream_frame (00491cf4) is confirmed.
- STREAM_init_ went from 160 to 22 (one exchanged register pair in the third call for the light tables). Round 14 used 2.2M weighted tokens for three lanes and 18 functions; only STREAM_action_ closed.
- **D47. How a function refers to its globals decides registers, and only the complete set is exact.** draw_view_ (540 B) is STRICT: 1,212. Three instructions used ECX where the original has ESI. About 110 tried causes had failed.
  `research/stackslots/reginv.py` (new) replays the ranking and the register choice of the compiler with one name more, fewer, moved or reweighted. Its answer was two or three more global names in the list.
  With `damp_loc.sniper_mode`, `damp_loc.snipergo`, `GAME_STATE.drawscreen`, `GAME_STATE.stereo` and `palette_effect` as RGBQUAD the function is exact. Each of these changes alone keeps or worsens the score, so `members.py`,
  which keeps only single improvements, could not find it. `tools/refs.py` (new) samples complete sets; from the old body it finds the exact set in 13 seconds.
- Several sets are exact (256 of 1,295 tested), so the bytes do not prove the choice. The accepted one uses the structure for every field, as the other accepted functions of the file do.
- Names confirmed for it: palette_effect (004922c4, defined in palette.c), overlay_colour, scope_origin, scope_size. `render_flags & 2` was byte 2 of renderer_options. The unnamed fields +b6 and +ba of StateStruct are stereo_enabled and stereo.
- The byte register of a load before a test against zero (`mov bh,[mem]; test bh,bh`) comes from the late load/store pass. It takes the registers AL AH DL DH BL BH CL CH in turn and skips used ones, counted from the start of the
  function (docs/watcom_playbook_cyberstorm.md). parse_command_line_ needs one more such request before the inner loop while CL is in use, draw_diagnostic_lines_ one fewer. 21,000 and 90,000 natural forms, signed
  characters and compiler options did not give it.
- D47 continued: three more functions are STRICT (1,215) after their globals became fields of the structures that the PS1 symbols name. destroy_alien_quiet_ (200 B): `damp_loc.exit_alarm_ticks`, one word.
  sky_draw_ (1,141 B, 208 before): `GAME_STATE.backdraw`, `VIEW.vpn_ang` and `VIEW.vpn_final_sin_zang`. optload_action_ (1,577 B, 00429100, our old name was load_menu): the game state, `keys` and `mouse`.
- sky_draw_ needs exactly three members, and 1,125 different sets of three give the same bytes. The accepted set is the only one in which each member is a field that other evidence already names. With the view position as a pair in addition
  it is no longer exact, so `video_left` and `video_top` stay separate in that file.
- optload_action_ was byte-exact before only with a hand-computed offset, a `(double)` cast and other mechanical forms, and was held back. With the three structures the plain source is exact. A mechanical form in an exact version is therefore
  a hint that the structures are wrong, not a need of the compiler.
- `refs.py` first varied only names with a proven address, which hid the two view angles in sky_draw_. It now varies every declared global, samples natural spellings together with them (`--alts`) and switches whole structures (`--groups`).
- `pubmk.py` drops a reviewed placement when its address is claimed under the function's own name (the old manifest still said load_menu_).
- airstrike_anim_ (1,152 B) is STRICT: 1,216. The plain source in `src/` with its 12 loose globals written as fields of damp_loc, GAME_STATE and keys was 15 bytes off, and the point line above the integers in the declarations closed it (1,376 of
  5,760 tidy declaration orders are exact). The bodies that a search had shaped over several rounds (5 bytes, with a write through an unset pointer) could not lead there. Start from the plain version with the real fields, not from the best score.
- Tools: `tools/fields.py` writes loose globals as the fields of the structures that contain their addresses; `tools/joint.py` searches spellings and reference styles at the same time (about 900 variants per second).
- In the pause test the original uses `keys.pause_key | keys.escape_key` (OR at 00439b66), not `||`. Names confirmed: game_paused (00490050), strikeAnim (00574b10), plane_parts (00491ddc).
## Round 15 integration notes: 1,216 to 1,220 (2026-12-16)

- **opthelp_action_** (229 B), **STREAM_DrawBG_** (852 B), **CHUNK_SpawnStreamer_** (400 B) and **muse_draw_arena_** (1,396 B), found by two
  gpt-6.3-astra lanes (research/round15/lanes/) and rewritten with proven names. draw_hud_ (928 B) is exact and held, see below.
- STREAM_DrawBG_: `x`, `y` and `cam_lastmat` are statics of the function, as in the PS1 symbols. They lie at 00491d2c, 00491d30 and 00491d34,
  and the matrix starts as the identity there.
- CHUNK_SpawnStreamer_: the original copies the new stream's vertex buffer onto itself (source and destination are the same register).
- `Damp.tloc` (damp_loc+0x18, a Point3D2D) replaces `unknown_18`: the PS1 lists damp_lastloc, damp_tloc, damp_vpn, damp_bbox in this order and
  with these sizes.
- **The mouse is one record.** All files now use `mouse.x` instead of loose `pointer_x`, `mouse_dx` and so on. options_action_, abortconfirm_action_ and
  update_d3d_options_ stopped matching when only the mouse changed and were exact again with their other globals as structure
  fields too (D47). optsave.c is converted completely.
- **D47 applied to two more files.** With CHUNK_SpawnStreamer_ chunks.c is complete and with muse_draw_arena_ muse5.c is. D39 then found 8
  bytes before col_lut.c and before muse5.c. D47 names both as files whose _BSS starts on a 16-byte address in both 3D builds and not in MDK95,
  and expected this question. Both now include `video.h`. muse5.c uses the renderer itself; col_lut.c builds the blend tables for it and has no
  other evidence for the header than its address.
- **draw_hud_ is held** (research/round15/held/). Completing hud.c shows 412 bytes before interbsp.c. They are the joystick, key, mouse and key input
  records of input.c, which our source never defines. Defining them withdraws the OBJECT_STRICT certificate of input.c, which was issued without them.
- New tool `tools/forms.py`: samples natural forms from a template with named choices and shuffled declarations. With the PS1 locals in their blocks it brought
  camera_check_walls_ from a plain version to 4 unequal bytes and tpath_alien_ to 20, without any mechanical form.
- optperf.c still declares `pointer_x` and `pointer_y` itself. With the one mouse record DirectDrawEnumerateA becomes external 55 of that object instead of 56.
  All .idata bytes stay equal, but the frozen order compares that index (D34d relaxed only the site offsets). The check is unchanged.
- `test_gate.test_diff_peer` needs a function of muse5.c that differs, and none is left. The test now makes muse_draw_arena_ differ in its own copy (one opcode byte
  and one literal address) and expects the same seven excluded references as before. It also checks that the wrong literal address alone, in
  a function that otherwise matches, still refuses the pool. The verifier is unchanged.
## draw_arena_ STRICT: 1,221 accepted (2026-12-16)

- **draw_arena_** (004185f0, 2,572 B), from the forms of its sibling muse_draw_arena_. What closed it: one counter per loop (`vertex`, `j`, `shot`, `i`), `raised` and `p` in the block of the player,
  `end.clipflags & start.clipflags` in this order, the debug flag as GAME_STATE.debug_enabled, and the two alien line blocks written out.
- Negative result: parse_command_line_ (92 B, 2 unequal bytes, CL instead of BH for `end[1]`). About 3.4 million versions (loop shapes, scopes, types, isspace arguments) give 10 at best. nextDemo_ has the same loop
  and the original uses CL there, so the cause is not in the loop.
## D48: the OBJECT_STRICT certificate of input.c is withdrawn (2026-12-16)

Approved by the user on 2026-12-16, for src/main/input.c only.

- **Why.** D32 certified input.c as a complete rebuilt object with 531 bytes of code and no data. The original object also owns 412 bytes of uninitialised data at 0057ea10 to 0057ebac: live_joystick (32),
  keys (228), mouse (28) and keyinput (124). Our source declared them and no file defined them, so the certificate covered an incomplete object.
- **Evidence.** With draw_hud_ exact, hud.c is complete and D39 finds exactly 412 unexplained bytes between the _BSS of hud.c and of interbsp.c. input.c lies between these two files in link order. The PS1 symbols
  list the same four records, with the same sizes, in INPUT.CPP. Their addresses were already in the symbol database.
- **Change.** The entry for input.c is removed from `objcert.REVIEWED` and from `certificates.OBJECT_STRICT` in recovery.json. No other certificate, scope or check changes. The comparison of functions is untouched, and the three
  functions of input.c stay STRICT under it. OBJECT_STRICT goes from 22 to 21.
- **Then** input.c defines the four records and draw_hud_ is published.
- **Open.** D32 does not certify objects that depend on their own _BSS. Certifying input.c again needs an extension of the object proof, with its own decision and approval.
- Result of D48: draw_hud_ (00420830, 928 B) is STRICT, 1,222 accepted. The _BSS of our input.c now lists live_joystick, keys, mouse, keyinput in the original order, and D39 finds no gap between hud.c and interbsp.c.
- `test_gate.test_compiler_hash_and_framing` failed once here by chance. It changed a character of the scratch path in the first OMF record, and when the checksum of that record is 0 (1 path in 256) the reader rightly skips
  the check, because OMF defines 0 as "not computed". The test now writes a checksum that is wrong and never 0. The reader is unchanged.
## Round 16: computed declaration order, torus population, tmove_bullet_ (2026-12-16)

- **tmove_bullet_** (1,964 B) is STRICT: 1,223. Only stack homes were wrong. `research/stackslots/order.py` computed the order from one trace, `scopes.py` then found a structure without the mechanical pieces. Many orders
  are exact (146 of 146 computed ones), so the published order is one that fits, not evidence. `mortar_extents` replaces our label `bullet_cylinder`.
- The declaration order of function locals only breaks ties in two unstable sorts of the compiler. That can be replayed, so it is computed now and no longer searched. Validated on 40 scrambled accepted functions: 44 of 52 runs exact
  when the instructions were right. If no order reaches zero, a scope or temporary is wrong, and the tool names it.
- `tools/forms.py` now keeps its population on a 12x8 torus (idea from the owner's projects revo and revo2) and counts names out of order when only homes differ. 29 of 45 benchmark runs solved against 22 (p = 0.065). `--grid 0 --plain` is the old behaviour.
- Open after this, with homes that no computed order fixes: draw_effect_ 1 (4,550 structures, none better; always the spill of `-b->z`), write_palette_ 2, tpath_alien_ 2 (score 18 to 12, plain source), profile_display_ 4, calc_camera_ 10, DAMP_ControlSnowBoard_ 16.
- DAMP_ControlSnowBoard_ has every instruction right (127 bytes differ, all displacements). `heading` is read without being set on two paths, in the original too. STREAM_DrawClippedTri_ went from 41,026 to 6,040 (research/round15/lanes/f1.md). Both stay UNRESOLVED.
- The verifier, the gate, the inventory and all boundaries are unchanged.
- Benchmark and results: research/search_bench/. Handoff for the shared `ai_decomp` project: research/handoff/.
- Correction: the first `scopes.py`, `neutral.py` and `extra.py` let the model move names that are not declarations at the top. They are repaired and compile what they predict. The numbers above for draw_effect_, tpath_alien_ and
  DAMP_ControlSnowBoard_ come from the repaired tools. Those for write_palette_ and calc_camera_ come from `order.py`, which was not affected. profile_display_ is 5 by `order.py`; the 4 above came from the faulty version.
- tpath_alien_ rewritten as plain source from the PS1 locals (research/round16/): every instruction right, one pair of homes exchanged (12). It replaces the old draft as the starting point.
## Round 17: audit of the search tools (2026-12-16)

The owner asked whether the tools do what they should, because an evolutionary search still finds things when parts of it are broken. Every part was tested alone, bugs were planted to test the tests, and settings were compared on
functions with a known answer. Numbers, literature and files: research/search_bench/literature.md.

- **Bugs found.** (1) `decode` hid registers, so "only stack homes differ" was also true with wrong registers. (2) `expand` tried 600 random children of a state and called it finished; tpath_alien_ has 2,356. (3) The unset check took
  `*p = x` for a write to p. (4) One local for two variables lowered the score of a wrong program. (5) A structure change scrambled a third of the learned declaration order. (6) `x * y * z` was read as a pointer type y. (7) `]]` in C ended a
  template choice. (8) best_bodies.py missed better drafts. Merging and inverse edits were repaired by rayman_recon (727d79b, b66fc45) and are ported: 86 % of single wrong steps can be taken back, 73 % before (514 steps, 47 functions).
- **Template search rebuilt** (`tools/forms.py`): ask and tell, a sort key per name, a fitness that aligns instructions without homes and counts causes. 4x4 cells with neighbours is the default. The old options are replaced by `--set` and `--fit`.
- **Not done on purpose:** dead stores as edits (rayman_recon `bsearch_dead.py`). They are statements without effect that steer the compiler; D25a and D41 forbid them.
- The scorer is diagnostic. The gate, the verifier, the inventory and all boundaries are unchanged. 300 accepted functions score the same as with the committed scorer.
- **Markers in templates.** `<<` inside a line was taken as text, so those versions never compiled. The round 16 template of write_palette_ had it for every structure with variables in an inner scope. The engine now refuses it. Repeated with the
  inner scopes working: 563,940 versions, all instructions right after 840, the same one temporary in the wrong home. The conclusion of round 16 stands, now tested.
- **Lost drafts.** `best_bodies.py --deep` reads every stored version and checks that the chosen file compiles as it stands. STREAM_init_ is back at 22 (it was searched from 752), tpath_alien_ at 6, profile_display_ at 25.
- **False improvements of this round, not followed:** parse_command_line_ 10 -> 5 (unset pointer), profile_display_ 71 -> 19 (one local for two variables), STREAM_init_ 752 -> 312 (bad start).
- **Nearest open functions:** one local or temporary in the wrong home: camera_check_walls_ 6, tpath_alien_ 6, draw_effect_ 7, write_palette_. One register pair: STREAM_init_ 22. gf_text_bigleft_zoom_: 311,820 versions of a plain template stop at 634, so a
  structure is missing (research/round17/).
- No new STRICT. 1,223 accepted.
- **parse_command_line_, cause found, not accepted.** The search reached the original bytes with a mechanical form. All it needs is a store of the first byte of the word back to its place, which the compiler removes. Such a store has no effect and
  no evidence, so it is not published (D25a, D41). research/round17/parse_command_line.md.
## camera_check_walls_ STRICT: 1,224 accepted (2026-12-16)

- **camera_check_walls_** (00417ee8, 1,288 B). `tools/missing.py` showed two stored versions that each had exactly the stack home right which the other had wrong. `order.py` on one of them gave 17 exact orders. What the source needed: the declarations of
  the callees as they are defined (radius a Point3D, results pointers), the plane distance through `inasm_MAT_planedist` (D45), `dx = dx + d * 0.5 * ny` written out (`+=` gives other code), a pointer `start` for the first test, and
  the computed declaration order. The two `double` blocks of the old draft are not needed. 13 lines of the filler gap in force_material_load were removed, so every `__LINE__` is unchanged.
- **Lesson: order and structure were searched in the wrong sequence.** A version with six wrong homes can be one reordering away while one with a single wrong home cannot be repaired. `research/stackslots/reorder.py` computes the best
  order for every stored version with the right instructions and for their edits.
- **`tools/missing.py`**: for each original instruction, what any version ever gave (never, register, home), what was always wrong with it, and the best version that has it right. Result for the 25 open functions: only event_loop_,
  present_indexed_frame_, showBitmap_, expand_video_pixels_ and STREAM_DrawClippedTri_ lack instructions altogether. In the others every instruction was right in some version: the parts are known, the combination is not.
## tpath_alien_ STRICT: 1,225 accepted (2026-12-16)

- **tpath_alien_** (0043c258, 1,340 B). `reorder.py` found an exact order for the first structure it tried. `plain.py` then removed what was odd, one piece at a time, with the order computed again after each. The compiler needs: `pt1` and
  `rel` declared at the top, `int a` and `int b` in their blocks (the PS1 symbols list both) and `(double)sinta`. Not needed: the temporaries `value`, the other casts, `b` outside its block.
- `order.reach` now compiles up to 60 orders with the same predicted homes. 18 of 340 were exact here, and with one try the version without `value` had looked like a failure.
- **profile_display_: the drafts at 25 and 37 were a wrong program** (the width of a bar stored in `pitch`). A correct plain version has every instruction and the right size (research/round17/profile_display_template.txt, score 390 after
  ordering): `end` is in the wrong home and with it one register. The score of a wrong program hid this version for weeks.
- `forms.py`: ending the worker pool could fail inside Python and took the results with it. Repaired.
## profile_display_ STRICT: 1,226 accepted (2026-12-16)

- **profile_display_** (0043a58c, 585 B). Replaces the entry above, where it was still open. Three steps: the wrong program was replaced by a plain correct template; the ordinary search reached exact bytes from it, in a mechanical form
  (double and float casts, split chains) that was not published; that hit showed which parts matter, and a template with only natural forms (research/round17/profile_display_gen.py) was searched by `scopes.py`, which computes the
  best declaration order of every structure. It was exact after 216 structures and 3 seconds.
- What the compiler needs: the eight pixels of a column written as one chained assignment, `x += end - drawn` before `value`, and the number of the row kept in `color` for the text call. The chain is shared by both loops as the macro DRAW_COLUMN.
- The plain forms failed when they were put into the mechanical hit one by one (`plain.py`: all 14 needed). They work together, not alone. So a failed reduction does not show that a mechanical form is needed.
- Only the key of 0043a4bc in the `data_map` of src/main/timer.c in recovery.json was renamed, `read_cycles_` to the confirmed catalog name `timer_now_`, as for palette_444. The address is unchanged.
- `pubmk.py` took a name from an old manifest although the function was identified since. It now uses the confirmed catalog name for that address. The gate is unchanged.
- `scopes.py` printed "wrong homes" for structures whose instructions were wrong. Corrected; the search is the same.
## Review of the shared tools in ai_decomp 74c41c6 (2026-12-17)

- `matchkit/` there holds our template search, the score, the OMF reader, the unset check and a Watcom batch compile without any knowledge of MDK. Compared on our code (compiler 11.0, our flags):
  - profile_display_, same template and seeds 1 to 4: shared 1,140 / 720 / 420 / 1,260 versions, ours 1,380 / 900 / 420 / 1,080, all exact, 2 seconds each. Equal within the noise of the worker order.
  - Copies agree with the normal build for 15 of 15 functions of palette.c, 34 of 34 of tr_damp.c, 48 of 49 of tr_alien.c, 55 of 59 of traverse.c. It refuses the others.
  - Two causes of refusals are defects there: copies get `zv00000.c` as file name, so every function with `__FILE__` is refused; and it never tries the end of the file, the only place where the copies of profile_display_ are right
    when they have a segment and a line number of their own. With that place added (in a scratch copy) it solved the function.
  - Its stricter OMF reader reads the objects of all 102 accepted C files of the base profile exactly as ours does. The gaps it reports in our reader (data past the segment, segments behind a COMDAT) do not touch an accepted file.
- **Decision:** we keep our tools. They do the same or more (stack homes, report of missing instructions), and nothing there solves better. Taken over: `unset` in `tools/bsearch.py` also sees declarations that share a line (test added).
- profile_display_ again: with the natural template the plain `forms.py` needs 420 to 1,380 versions and 2 seconds, without computed declaration orders. The template decided it, not the engine.

## draw_effect_: what the original's stack needs (2026-12-17)

- `research/stackslots/rank.py` (new) gives one or two names another register priority in the compiler's list and solves the declaration order again. Of 920 pairs only one kind works: the value of `-b->z` without register competition and the
  unused home (`fraction` in ours) with it. No single change of a priority works, and no added or dropped temporary (548 tried), and no later creation of the value.
- In all stored traces a float that is used in several blocks has competition in the first round of register allocation. It can lose it only in a third round. `research/stackslots/rounds.py` (new) shows the rounds: every version of draw_effect_ has
  two. 4,063 structures with other places for each variable (research/round17/draw_effect_gen.py) and 69,029 forms of the round 16 template: none reaches the original homes.
- The older guess that the value is "created in a later pass" is refuted for this function, and no single later creation explains write_palette_ either.
## gf_text_bigleft_zoom_: 110 to 68, one store left (2026-12-17)

- The draft at 110 had every stack home and only exchanged registers. `reginv.py` listed the ranking: `row` got its register after `w << 16`, 20 points too low, because `row = v > 0 ? a : src` goes through a temporary of its own.
  With `if`/`else` and `offset = v >> 16; offset *= g->width; row = src + offset;` the registers of the loop are right.
- The ordinary search from there reached 68 (1,187,162 versions): one store of `y`, 22 bytes too late, everything else equal. It needs a copy of `y`, and `below` used again as the loop counter, so it is not publishable.
- Without the copy: 896, or 584 with a counter of its own. Natural template (research/round17/gf_text_bigleft_zoom_template3.txt, 565,440 versions): 421.5. Something is still missing there.
## gf_text_bigleft_zoom_ (612 B) is STRICT: 1,227 (2026-12-17)

Four causes, each found by asking why a mechanical version was better and then writing the natural form:

1. `row` with `if`/`else` instead of `?:`, and `offset = v >> 16; offset *= g->width; row = src + offset;` (registers of the loop).
2. The start value has its own variable: `start = (above << 16) - (y - top) * dy; ... for (v = start; ...)`. Every version that computes it directly into `v` stays 80 instruction points behind (6,912 combinations).
3. `w = g->width` is read right after `above` and `below`. The code reads it much later, because later passes of the compiler move the read down. Its place in the code is not its place in the source.
4. The third argument of `gf_text_highlight` is a float expression, like its neighbours: `(float)x`. It gives the argument a name of its own in EBX.

Cause 4 was the hard one. The search always found `value = (float)y` at the top (68, three separate runs), which is exact except for one store. The trace of the allocator showed why it helped: when the address for `w` gets a register, EBX is
preferred only if an earlier name already had it. The copy of `y` was such a name. A template with every natural value that could pass through EBX (the third argument register) was exact after 900 versions. Afterwards the order of the declarations hardly matters.

## Equal text, other code: the place of a copy in a batch (2026-12-17)

`research/stackslots/poscheck.py` compiles 60 equal copies of a body in one run. For most functions all are equal. For profile_display_, draw_arena_, BSP_PlaceObjects_, cyl_bsp_coll_node_, draw_sniper_bullets_, damage_area_ and a few others 1 to 8 of 60 are
compiled differently (score 57 or 4,548 for the same text). This is the dependence on heap addresses of D42. The usual code is the one that the real file gives. So a search loses a few percent of its versions for such functions, and nothing is gained
by looking at the rare codes: 1,000 copies of each of 22 open functions gave no rare code that is closer to the original.

## ai_decomp: two defects fixed there (cb987a0, 2026-12-17)

On the owner's request, from a separate clone and after its agent had committed. `__FILE__` in copies is translated back. The second defect was not a missing layout, as the review of 2026-12-17 says: one of two test copies had the rare code above.
Now 7 of 10 copies have to agree. traverse.c 59 of 59, timer.c 7 of 10 (three names are macros).
## Ties in the allocator's list: what stacking neutral edits can and cannot do (2026-12-17)

The search drops a version whose code it has already seen. Such an edit can still add or remove a name, and several together can exchange two names of equal weight. `research/stackslots/ties.py` compiles every single edit, keeps the harmless ones and tries random
sets of them. **Result: no improvement** for showBitmap_, write_palette_, present_indexed_frame_, read_config_, trun_pickup_, draw_effect_, damp_debug_keys_, parse_command_line_, draw_diagnostic_lines_ and expand_video_pixels_ (170,000 to 820,000 sets for most).
So the drafts of these functions do not wait for an unlucky tie. Something in their structure is still wrong. The tool is useful as a probe: it shows which places in a function move which pair.

- `reginv.py` is 30 times faster (17 s instead of 9 min). It cannot exchange two names that live at the same time. `orderinv.py` looks at the order only and can.
- **STREAM_init_ stays open, one exchanged pair in the third light table call.** The old draft was a false summit: one operand order in three, a cast in one of three calls, and another statement order in the third block. With one statement order for all three
  blocks (`speed`, `vel.x`, `flags`, `vel.y`, `vel.z`) the last block is right without tricks. Three ties are left (third sum, third call, `gunter->anim`). Two extra names fix two of them; no set of 100,000 fixed all three.
  Checked and excluded: ten forms of the table address, `lut[9]`/`[3][3]`/three arrays, constant spellings, loop forms.
- **set_palette_range_: the stored best draft (206) was a wrong program** (it read variables that were never set) and is replaced. The plain one has the right size and, with `remap = palette_remap + start`, the loop in the right registers (68 instruction points).
  Open: the address of `palette_remap` gets its register before the scaled index, as if it had a variable of its own, and the homes are count, start, remap. With such a variable (`base`) all homes are right, but the compiler adds the address as a constant (4 bytes shorter).
  Excluded: 10,800 equivalent plain forms, copies of the parameters, `store_palette_` inlined (it keeps a second `count`).
- Open functions: 21. `build/p4/work.json` still listed accepted ones; `palette_555_` was "solved" a second time because it has another name there. Take the list from `recovery.json`.
The other open functions, same day: no change for event_loop_, SAVE_ReadTravData_, DAMP_HandleSliding_, traversal_load_ and calc_camera_. Small ones for check_connect_ (342 to 312), damage_area_ (1000 to 980) and DAMP_ControlSnowBoard_ (235 to 229),
all from a single edit, so not from ties. STREAM_DrawClippedTri_ was not tested: its stored draft does not compile in place.
## Audit of the open drafts: draw_diagnostic_lines_ and SAVE_ReadTravData_ STRICT, 1,229 accepted (2026-12-17)

On the owner's request each open draft is checked by a worker (gpt-6.3-astra, medium to xhigh) that derives the program from the original code BEFORE it sees the draft (docs/briefs/audit21.md), then compares, then samples a natural template.

- **SAVE_ReadTravData_** (0042fb18, 1,704 B): the stored draft was a wrong program. It wrote `zm_eventState.v`, a probe structure left over from `tools/members.py`, and the score cannot see that because relocated addresses are masked. With `eventState` and
  the loops in their plain form (`a = a->next` after the copy has restored the link, separate loop variables) the declaration order made it exact: 312 versions in three small rounds. Weeks of searches had started from the wrong draft.
- **draw_diagnostic_lines_** (0042b468, 99 B): the draft had a `float` cast of a character. What the code needs is an early `return` and `while ((*out++ = c = *p++) && c != '\\')`. About 10 minutes of one worker, after 83 earlier causes.
- **Lesson: check the names of a stored draft too.** Masked relocations hide a wrong global. Every external of a draft has to exist in config/symbols.json with the address of the original.

### D49, proposed, not applied: six more original inline routines

showBitmap_, expand_video_pixels_, present_indexed_frame_ and event_loop_ contain inline assembly in the original (EBP used as a data pointer, counters at [esp], FNSTCW and FLDCW). With the routines written as `#pragma aux` in a scratch copy all four have
every byte equal. Evidence, limits and the exact texts: research/inasm/d49/REPORT.md. `src/include/inasm.h`, its pin and the gate are unchanged until the owner decides. No further C search on these four.
## draw_effect_ STRICT, 1,230 accepted (2026-12-17)

- **draw_effect_** (0040d6c0, 1,060 B), one stack home wrong since round 16 and the subject of three tools. The draft was the right program. The answer: the two results live in DIFFERENT scopes (`result_b` at function level, `result_a` in the final block) and
  `fraction` is the first declaration. Both at function level scores 20 or more, both local 1848. 1,080 versions after the worker had traced which home was unused.
- Our earlier template gave both results the same scope, and every later tool worked from such versions. The entry "what the original's stack needs" above is right about what it measured, and its conclusion that no structure reaches the homes was too strong.
- **Lesson: sample the scope of each variable on its own,** never of a pair that looks symmetric.
- write_palette_ with the same idea (every local at function, branch or loop level, 281,700 versions): still the two homes of the blue spill and of `remap` exchanged. Its draft had float and short casts that did nothing; the plain version has 7 wrong bytes.
## STREAM_DrawClippedTri_ and DAMP_HandleSliding_ STRICT, 1,232 accepted (2026-12-17)

- **STREAM_DrawClippedTri_** (0043731c, 5,972 B, the largest open function; the stored draft did not even compile). The worker read all eleven clip steps from the original code and wrote them in the style of draw_tri.c. Every instruction was right once each side pass
  had its own edge counter. The rest was the declaration order. The old model failed here because the compiler splits the live ranges of reused pointers into 25 extra names whose order follows the declarations;
  with these in the model (research/round18/split_orders) 11 orders were exact. Uses the names of the renderer, d3d_submit_colored_triangle and d3d_submit_colored_fan.
- **DAMP_HandleSliding_** (00468db8, 1,796 B). The stored draft was a wrong program (order of two tests and of two stores). The plain version stood one byte away: a frame 8 bytes too large. Three steps:
  1. homes.py lists every name with its home: one unused `double` too many, so `pushspeed` is a float.
  2. Then two homes wrong, and 600,000 versions did not change that: one 4-byte name too few before `sinta`.
  3. The turn of the frame and the blended heading are one variable (`angle`). Exact after 15 seconds.
- **Lessons.** (a) Holes in the original's frame tell the number and size of the variables that never reach memory. (b) One variable with two roles is a structure of its own; no order or scope replaces it. Put "are these two one variable?" into every template.
- **Codex workers cannot create process pools in their sandbox**, so forms.py ran serially there and tried about 50 times fewer versions than it should. `build/p4/searchd.py` (copy in research/round18) runs their jobs from a queue directory.
## Round 2 of the audit: damp_debug_keys_, trun_pickup_, read_config_, damage_area_ STRICT, 1,236 accepted (2026-12-17)

Ten Astra workers continued their sessions with docs/briefs/audit21_round2.md and a search server. Four functions became exact. Reports: research/round18/audit_VA.md.
- **damp_debug_keys_** (00467a70, 1,292 B): the two animation assignments stand first; the globals are the confirmed ones (damp_anim, damp_snipergo, damp_enemies, view_active). The stored draft was a wrong program (13 invented externs).
- **trun_pickup_** (0043daf4, 952 B): the PS1 block with `angle, dx, dy`, where dx and dy hold first the direction and then the distance. The tests for a missing and for a paused animation are two separate branches.
  Ten forms without goto (or, and-not, empty branch, do/while(0), repeated body) score 371 and worse, so the two labels stay.
- **read_config_** (0042e654, 824 B): both token scans are a guarded `do { if (..) ++p; else break; } while (*p)`. The second NUL test is in the original code. Four plain `while` and `for` forms leave 11 bytes.
- **damage_area_** (00463a94, 1,816 B): the triangle loop is a guarded do/while whose `continue` runs the step. Eight `for` forms score 1,336 and worse. Shifts by the group number have no mask, as in the original. The stored draft was a wrong program.
- **Open**: parse_command_line_ 2 bytes, write_palette_ 7, STREAM_init_ 6, traversal_load_ 11, calc_camera_ 4 homes (score 39), DAMP_ControlSnowBoard_ homes (167), set_palette_range_ (312), check_connect_ (862).

**Compiled code that varies from run to run.** The final replay of STREAM_DrawClippedTri_ failed by chance: STREAM_Draw_, which nobody had edited, came out 20 bytes longer in 5% of the compiles. The cause is the new
`#include "d3d_execute.h"`: it moves the heap of the compiler (D42). Without it 320 of 320 runs agree. The same happened to DAMP_CheckHang_ when tr_damp.c got `state.h` after `tr_damp.h`; with `state.h` first 220 of 220 runs agree.
`tools/stable.py TU` compiles a file 120 times and names the functions that vary. Run it on every changed file before publication.

**savegame.c owns its variables.** With read_config_ exact, the D39 order check found 24 unexplained bytes between the data of readcfg.c and soundset.c. They are six variables of savegame.c (0057f350 to 0057f365) that our source only declared `extern`.
Defined there, the object has the 16-byte alignment that the address needs, with no extra measure. Their order follows the compiler's rule (size rank, group of 25 declarations, hash of the name; research/datalayout). Our own labels saveLength, saveSum and
saveUsed contradict the original order and were no evidence, so the source now calls them saveSize, checksum and saveFill. The catalog keeps the old labels, because symbols.py refuses to rename confirmed entries.
## D49 (approved by the user 2026-12-17): six more inline assembly routines of the original

Approval in the user's words: "If the original code most likely had the inline assembly we can use it, just don't use it as a shortcut."
Every routine was checked again against that condition before it was added. Evidence and limits: research/inasm/d49/REPORT.md.

- **Pixel conversion** (`inasm_remap_row`, `inasm_remap_pixels`, `inasm_remap_frame`): EBP is a data pointer and counters live at [esp], which no accepted C function has.
  The row loop writes the same address as `[esi+ecx]` and as `[ecx+esi+1]` in neighbouring instructions. Both loops of `present_indexed_frame_` do it, no other function of the program does.
- **Control word** (`inasm_fnstcw`, `inasm_fldcw`, `inasm_fp_truncate`): the compiler never emits FNSTCW or FLDCW for a variable. `fp_control |= 0xc00` in C gives `or byte ptr [m],0Ch`, while the original
  has `or dword ptr [m],0C00h`, so the OR is part of the assembly.
- **What is deduced and not proven:** the names, the split, and `modify [edx]` on `inasm_fldcw`. Without EDX in a modify list 1 goes to another register (49 bytes differ). Tested without success: no list, EAX, EBX, ECX, EAX+ECX+EDX, one joined routine, a parameter
  in EDX, `_asm { }` statements in five splits (Watcom 11.0 accepts them when a semicolon follows), and 168 C spellings of the block. Lists with EDX and without ECX all give the original code. The list adds no instruction and replaces no C.

Form: a second header, `src/include/inasm_pc.h`. In `inasm.h` the new names changed the order of the variables of drawbsp.c (the gate refused draw_trilist_), so the original did not have them in the shared header either. `inasm.h` and its D45 pin are unchanged.
`config/inline_routines.json` pins each header with its own routine list and `tools/gate.py` holds each to its own list of instructions. All other checks are unchanged, and the statement pattern is too. Tests: altered, renamed and misplaced routines of both headers are refused.
This header changes the D34 header digest, so the three pins named under D45 were refreshed. `sources` and the derived order are unchanged.

**Matched:** event_loop_ (1,548 B), present_indexed_frame_ (488 B), showBitmap_ (164 B), expand_video_pixels_ (128 B). **1,240 accepted.** Five old invented names in main.c are replaced by the catalog's names. `event_loop` is no longer `static`, for which there was no evidence.

This is no precedent for the eight functions that are still open. `asmscan.py` finds nothing in them that a compiler would not write.

## 2026-12-17: ties in the remaining functions
In six of the eight open functions the instructions are right and only registers or stack homes differ. The other two are set_palette_range_ and check_connect_.
The allocator sorts its list with an unstable sort, so the place of a compiler temporary depends on the total number of names. A rewrite that leaves the code equal but changes that number can repair homes that no declaration order reaches.

- `research/stackslots/formorder.py` uses this: it samples structures from a template, keeps those with the right instructions, and computes the best declaration order of each. calc_camera_: 3,901 structures, best 5 homes wrong (the known best has 4). DAMP_ControlSnowBoard_: 1,039 and
  4,456 structures with the right instructions, no exact one (680 ordered, best 13 homes wrong).
- `ties.py` on the corrected versions, up to 2,185,020 sets: write_palette_ 15, parse_command_line_ 10, STREAM_init_ 22, traversal_load_ 55, all without gain. set_palette_range_ 312 to 293.
- set_palette_range_: an address formed with a shift and integer arithmetic scores 116 against 224 for every pointer form, but it is 4 bytes short. No natural form found yet.
- The best valid version of each open function is in `research/round18/open/`. The starting points in `build/best` are replaced by them, except check_connect_, write_palette_ and parse_command_line_, whose scores are equal or better there.
### D49, second part: the link order confirms the assembly; the frozen D34 ranks are corrected
Before the push `verify.py --objcert` refused with "derivation differs from frozen order". All 3,584 .idata bytes, the 109 thunks and the order of all 109 imports were equal. Only `module_rank` was one lower for 68 imports.

- The reason is the library module `cntrl87` (`_control87`). Our old C version of event_loop_ called it, so the linker took it early, as module 112. Now `signal` is the first to need it, and it stands between `abort` and `i8d`.
- **The original has exactly that order:** abort 0048405f, _control87 00484077, __I8D 004840c4. The only call of `_control87` in the whole program is in `signal` (0048284f). This evidence does not depend on the code of event_loop_. It shows that the original did not
  call the library function there. The frozen record held the mistake of our draft.
- Correction: these 68 `module_rank` numbers in research/idata1/order.json, each lower by one, nothing else. No field leaves the comparison and no check is relaxed. It changes a frozen reference, so the user approved this one edit separately (2026-12-17). The script checked that every other compared field was equal.
- **General:** the place of a library module in the original image tells which function was the first to need it. This can refute or support a library call in a draft.
## D52 (approved by the user 2026-12-18): ENDLEV_PlacePolys_ may end in splitPoly_'s return (D18 addendum)

ENDLEV_PlacePolys_ 0040b438 has three `je` jumps (0040b44f/45c/467) whose rel32 targets the epilogue 0040b18d of splitPoly_ 0040af9c,
five publics earlier in the same CODE segment of src/main/endlev.c. D18's shared_tail only recognises the immediately preceding owner, so
the gate held the reader even with every byte equal. tools/compare.py `endlev_tail` admits exactly this case and nothing else: image mdkd3d,
TU src/main/endlev.c, reader 0040b438 with range conflict [0040b18d] and end 0040b4e8, sole caller CALL 0040c64b, HIGHLOW 0040af8c naming
the owner, owner STRICT, claimed, 668 bytes and at the right offset, both frames `5589e55351525657`, the tail `8d65ec5f5e5a595b5dc3`, and
each of the three jumps equal in the object and the image. The return is charged once, to splitPoly_; the reader takes the owner's
dependencies. Any altered displacement, wrong TU, missing owner claim, altered tail or changed conflict refuses (research/held2/replay.py).
The source correction (draw_arena_current, the fourth vertex, BSP_PutObjectAtNode's node index) is research/round6/r6bind/endlev.patch.
Not yet published: completing endlev.c closes the D39 interval between cyl_coll.c and drawbsp.c, where demoPalette/demoBitmap (demo.c)
and tumbleMatrices (endlev.c) are declared extern but defined by no unit, and the walk refuses to drop cyl_coll's binding. That is a
data-ownership task, not a reason to relax D39.

## D53 (approved by the user 2026-12-18): the DirectX 3 SDK supplies the DirectInput data formats

MDKD3D was built against DirectX 3 (research/dx3, research/dx3bind): DX3 dinput.lib's dilib1.obj/dilib2.obj equal `_c_dfDIMouse` 00484ad0
and `_c_dfDIKeyboard` 00484b60 in every byte and relocation, DX3 dxguid.lib the six GUIDs, while DX5 differs at seven mouse bytes
(DIDFT_ANYINSTANCE). Independent of the tables: the game's D3DDEVICEDESC is 172 bytes and DDCAPS 316 bytes (DX3 layouts) and
init_direct_input_ passes DIRECTINPUT_VERSION 0x0300. DX3 and DX5 import libraries give the same .idata, so D34 is unaffected.
tools/dx3sdk.py validates the two library members (SHA-256 pins, COFF layout, payloads, unique placement, exact HIGHLOW multiset, DIR32
targets and addends, GUID payloads) and tools/compare.py uses it for exactly two absolute zero-addend fields of one reader:
0046eb28 `_c_dfDIMouse` and 0046eb62 `_c_dfDIKeyboard` in init_direct_input_ 0046ea04, src/share/wininput.c. No generic AUTO-data or
runtime credit; placement of the tables remains the validator's stated hypothesis.
The libraries are not in C:\tools: download archive.org/details/directx3sdk `DIRECTX3.rar` (SHA-1 11b777e71afaba9cdad6e3f90c6959dd1fe15c9a)
and extract DIRECTX3\SDK\LIB\DINPUT.LIB and DXGUID.LIB with 7-Zip to extracted/dx3sdk/sdk30/ (3.0a, directx3asdk, has identical libraries).
## D50 (approved by the user 2026-12-18): six inline routines of the original's CPU and timer code

Approval, in the user's words: "I approve D50 under the existing principle that original inline assembly is legitimate when supported by
convincing evidence ... Do not allow this approval to become a general precedent for replacing difficult compiled C with handwritten assembly."
Evidence: research/inasm/d50/REPORT.md (lane inasm50). An independent audit of every register list of D45, D49 and D50 runs separately
(research/inasm/audit/); its findings may narrow what is written here.

**Why the original most likely used assembly.** The three functions detect the processor (EFLAGS.ID, the Cyrix division test, CPUID, Cyrix
configuration registers through ports 22h/23h) and read the cycle counter. These operations have no C expression. A 1997 Watcom game had two
ways to write them: `#pragma aux` routines or a separate assembly module. Both functions keep their spacing in MDK95 and MDK3DFX with the
Cyrix body equal in all three builds, and their frames, saves and switch tree are ordinary Watcom 11.0 output, so they are C functions that
contain assembly, not assembly modules. The 1996 DOS demo has the same RDTSC and CPUID probe shape (there it may be separate assembly).

**Which Watcom alternatives were tried.** I86.H and CONIO.H supply `_disable`, `inp` and `outp`: they give CLI with the port in DX and no
flags save, not `out 22h,al` inside PUSHF/POPF. `__rdtsc` and `__cpuid` do not exist as intrinsics in 11.0 and compile to calls. The C
library has no CPUID or flags function. `_asm` blocks that store C locals give other code (64, 296, 546 bytes against 40, 288, 457). No
accepted C function of 1,118 contains RDTSC, CPUID, PUSHF(D), POPF(D), LAHF, an 8-bit DIV, CLI, IN, OUT, SETE or SETNE. That absence and
the failed spellings support the hypothesis; they do not prove that no C spelling exists.

| Routine | Instructions that need it | Boundary | parm / value / modify, and how established | Independent | Inferred from the match |
|---|---|---|---|---|---|
| `inasm_timestamp` | RDTSC | the one instruction | none / EAX / EDX: RDTSC writes EDX:EAX, only the low half is used | the instruction's own outputs | that the source declares the low half only (a 64-bit value also matches) |
| `inasm_has_cpuid` | PUSHFD, POPFD on EFLAGS.ID | flag toggle, restore, compare, SETNE | none / ECX / EAX EBX: the probe uses EAX for new flags and EBX for saved ones | the operation needs the flags register | that the AND/CMP/SETNE belong inside: SETNE never appears in compiled C, and returning AH or EBX:EAX to C gives 284 and 300 bytes |
| `inasm_cyrix_div_flags` | SAHF, DIV BL, LAHF | flags cleared, 5/2 division, flags read, compare, SETE | none / ECX / EAX EBX | the period test needs the flags after DIV | as above for the CMP and SETE; whole EAX/EBX in modify is conservative |
| `inasm_cpu_id` | CPUID | copy of the buffer pointer, CPUID, four stores | EAX leaf, EBX buffer / none / ECX EDX EDI | CPUID destroys EAX to EDX, so the stores must follow at once | the pointer in EBX copied to EDI (taking it in EDI gives 284 bytes) |
| `inasm_cyrix_read` | PUSHF, CLI, OUT 22h, IN 23h, POPF | one indexed read with interrupts held | AL index / AL / none | the indexed pair must not be interrupted; immediate ports | none beyond the names |
| `inasm_cyrix_write` | PUSHF, CLI, OUT 22h, OUT 23h, POPF | one indexed write | AL index, BL data / none / none | as above | BL for the data |

**What stays C.** Every frame, save, branch and return; the vendor string comparisons with three `stricmp` calls; family and feature bits;
the whole Cyrix switch tree; the timer's family check and fallback. The routines are the smallest spans that hold the instructions above
plus, in two probes, the comparison that turns flags into a result.

**Deduced, not proven:** the names, the split into six routines, BL as the write data register, EDI as the CPUID pointer copy, and the
comparisons inside the two probes.

**cpu_type.** timer_now_ reads 005742f0. The catalog confirms it as `cpu_type` (D40, proof4: startup stores processor_type_'s result at
004027d1; optperf_diagnostics_ reads it), and the accepted optperf.c declares it the same way. The timer used the invented name
`processor_flags`.

Form: a third header `src/include/inasm_cpu.h`, pinned in config/inline_routines.json with its own routine list and instruction set in
tools/gate.py, like D49.

**Independent audit (research/inasm/audit, 2026-12-18).** A separate audit that did not rely on the lane's conclusions found every D50
contract plausible: the hardware operations support each clobber (removing any CPU clobber fails; EDX after RDTSC is the real high half),
reversed or widened arguments fail, and the probe spans agree with MDK95 and MDK3DFX apart from three string and three call fields.
It leaves underdetermined: the timestamp's width (a 64-bit EDX:EAX result also fits), the probes' exact boundaries, and whether the two
Boolean tails (SETNE/SETE CL) were inside the assembly; the DOS demo uses the same technique with a different tail.

**Publication (2026-12-18).** Completing timer.c and processor.c first failed D39's order walk: two intervals closed with space no source
accounted for, and the walk refused to drop read_config_'s and TIMER_GetTimer_'s bindings. Both were our data, not D50's:
- the 256 bytes after timer's _BSS are `static unsigned char bp[256]` local to GenerateBonesAirstrike in tr_alien.c (PS1 gives the declaration;
  Mac and both Windows siblings agree; research/data1). The extern `strikePath` it replaces is kept in the catalog as a label.
- the 8 bytes before readcfg's _BSS are its 16-byte alignment: readcfg.c includes win_types.h, whose __int64 type gives the unit's _BSS
  16-byte alignment (D47); MDK3DFX repeats the gap. No variable was added.
With those two source changes (each stable in 120 builds, every accepted function and D39 discharge re-proved) timer_now_, processor_type_
and cyrix_type_ are STRICT. tools/test_gate.py holds the third header to its own six routines and refuses altered instructions, lists,
names or byte forms.
## D49a (approved by the user 2026-12-18): the control word passes through EAX; `modify [edx]` is withdrawn

D49 gave `inasm_fldcw` a `modify [edx]` list that only the match supported: the routine writes no EDX, and an independent audit
(research/inasm/audit) found that of 125 event_loop spellings only an EDX clobber reproduced the code with the old split.
The audit found a second split that reproduces all bytes with no clobber at all, and the owner chose it:
`unsigned inasm_fnstcw(void)` = `fnstcw word ptr fp_control; mov eax,fp_control`, `parm [] value [eax]`, and
`void inasm_fldcw(unsigned)` = `mov fp_control,eax; fldcw word ptr fp_control`, `parm [eax]`; event_loop masks the word in C.

**What the original does (401cc6..401cf3), and how the routines represent it.** FNSTCW stores 16 bits to the scratch dword 004d3a3c;
a 32-bit MOV loads that dword into EAX; compiled C masks it (`and ah,0f0h; or ah,0fh`) and stores the mode word (DX) to 004d1b54;
a 32-bit MOV stores EAX back to the dword; FLDCW loads 16 bits from it. The routines contain exactly these four memory accesses with
these widths. Each routine's two instructions are adjacent in the original. The value/parm lists name the only registers they use;
EDX, ECX and EBX are untouched, matching that the original keeps ECX=1 and EDX=0f00h live across both.

**Why this boundary.** FNSTCW/FLDCW need a memory operand and Watcom C has no intrinsic for them; a routine that hands the word over
in a register needs the move, as Watcom's own MMINTRIN.H routines pass values through EAX (`parm [eax]`, `value [eax]`). It is minimal
among the splits that need no clobber: extending only the getter or only the setter misses by 21 bytes; moves written in C around
the old routines, or in `__inline` C wrappers, miss by 49; a merged load-and-truncate misses by 49. `inasm_fp_truncate` stays one
routine. Three fresh builds of main.c and winvideo.c reproduced every segment, fixup and symbol of the baseline; stable.py one variant
in 120 runs each.

**What stays uncertain.** The source-level interface is ours: the names, `unsigned` (a signed or short mode type also fits, and AX
moves are not distinguishable from the bytes alone because the original moves full dwords), and whether the original wrote one
routine per instruction pair or a macro. Joining the setter with the truncate routine also fits. This is the most plausible
reconstruction available, not proof of the original text. The two added moves are argument and result transfer, not C replaced by
assembly; D49's other routines and the D45/D50 headers are unchanged.
## D51 (approved by the user 2026-12-18): named review of uncalled game functions

**Approval scope.** The owner approved seven functions by name: parse_ctl_init, gif_write_bytes, intro_init, mto_file, MemError,
dsb_volume, verify_cd. "The absence of an incoming reference is not sufficient reason to reject an otherwise well-supported
reconstruction." It is a narrow exception after D46, not a general rule; the two functions that need new units (00415540, 00416d00)
and the runtime member `__matherr` (0048420e) are separate investigations.

**Mechanism.** config/uncalled_reviews.json names each function's VA, end, TU, public, unit evidence and sibling evidence.
tools/funcmap.py `apply_uncalled_reviews` re-checks every entry against the image on each run and refuses (stale review) unless the
inventory row is a still-held game function (not third-party, not eligible, no conflict, no prior evidence) with no caller and no
pointer, a paragraph-aligned `55 89 e5` start after zero fill from the previous extent, its own `ret` plus at most owned fill
(empty, 90, 8bc0, 8d4000) as the end, and the next inventory entry there. tools/compare.py grants the held boundary only to the
named public in the named TU; the same bytes in another unit or under another name stay held. Every byte, fixup, peer and data
check is unchanged. The result is identity and extent: the row's evidence reads "D51 reviewed uncalled function", and the dashboard
keeps listing these as held entries, so nothing claims they run. tools/test_gate.py `test_d51_uncalled_reviews` refuses a wrong
end, an interior address, an ordinary called function, a D46 entry, an unreviewed uncalled function, an entry without a unit or
without sibling evidence, another decision name, and a wrong unit or public at the gate.

**Evidence per function** (research/dead/REPORT.md; each entry repeats it in short):
| VA | public | unit evidence | siblings |
|---|---|---|---|
| 00420040 | gif_write_bytes_ | fwrite to gifwrite's static FILE 00574c30, read by the next helpers | DOS demo 27c70, called by the GIF87a writer |
| 004217a0 | intro_init_ | MemAllocMsg with intro.c's path at line 246; the next function frees at 261 | intro's static fire buffer 0057ebdc |
| 004232b0 | mto_file_ | returns the FILE that load_overlay_init writes | MDK95 41a840, MDK3DFX 41b6a0 |
| 00479160 | verify_cd_ | CD_NONE/MDK strings, find_cd_drive and cd_dialog calls | Mac verify_cd__Fv; WinMain's patched site would call it (D14) |
verify_cd is the catalog's Mac name; the PC spelling check_cd in cdcheck.c and main.c was ours and is renamed (no byte changes).

**Published 2026-12-18: four.** The other three compile exactly and pass their reviews, but completing their units closes a D39
interval with storage that our source does not yet define, and D39 refuses to drop the neighbours' bindings:
- MemError_ completes mem.c: the BSS from mem.c to optsave.c must then fill 0057ec8c..0057f2b0 (1,572 B); message_time,
  message_zoom and message_queue are catalogued there but appear in no source.
- parse_ctl_init_ completes control.c: 28 unreferenced bytes 004d4e14..004d4e30 between col_lut.c and cyl_coll.c.
- dsb_volume_ completes winsound.c and loses its own consumer 0046ec98.
Their entries and source comments are kept in build/p4/d51/ until the data is found; they need no further approval.

## D54 (owner approved 2026-12-18) Two uncalled graphics units

The [approved review](../research/units2/PROPOSAL.md) retains the D7 extents. Both Windows siblings preserve
the cuts. Each of the four adjacent-unit merges changes an extent or a relative position. See the
[controls](../research/units2/REPORT.md) and [source evidence](../research/dead/REPORT.md).
The DOS demo calls the wrapper and the Mac traceback names the six-int line. Both paths and the wrapper
name are inferred. Callers pass an int colour to screen_plot, which stores BL. Default argument promotion
could also explain the calls. Ownership of null_uv remains open.

Only the named TU and public can use each review. Require held frames without callers, pointers or conflicts.
Between 00415536 and 00415620 the wrapper occupies [00415540,00415614) with RET at 00415613.
Between 00416cf5 and 00416f80 the line occupies [00416d00,00416f77). Both axes exit via 00416de3 to
RET 8 at 00416de9. The final jump at 00416f75 returns to 00416ef7. Check all four zero gaps without
crediting them. D51 remains unchanged. No reachability follows.

D34 inserts the two wcc386 inputs at FILE indices 28 and 33. Preserve the relative order of the other
112 inputs and raise all 109 first module ranks by two. Swapping either unit with its successor kept import
bytes equal but broke the MAP offsets. Retain the frozen input digest, D34a-d comparisons and D39 replay.

## D55 (owner approved 2026-12-18) Watcom math error callback

Correct the D7 kind and corresponding span of [0048420e,00484213) and remove only the frozen matherr_bridge
singleton from D32 game membership. This moves one function and five bytes from game inventory to runtime.
The [member evidence](../research/units2/PROPOSAL.md) identifies MATH387R __mtherr at offset 11632,
154 bytes through MODEND. Its only PUBLIC __matherr follows fstatus and one alignment zero and ends at
iobaddr. D37 reuses that disjoint placement and pins the archive, member, sole incoming HIGHLOW at
00492e00 (__RWD_matherr in _matherr) and rel32 to closed matherr_ at 00402ab8. Check both contributions
on every replay. The one fixed opcode cannot establish identity by scanning. Scan thresholds stay fixed.
Credit only the five-byte PUBLIC in the runtime ledger. The alignment byte remains outside the claim.
## D56 (owner approved 2026-12-18) Controlled runtime testing

The owner authorized running isolated copies of the original MDKD3D.EXE and of GOG's bundled DirectDraw wrapper
(ddraw.dll with dxcfg.ini) for behavioural reference testing, and running our reconstructed executables with the same
wrapper. This is the only exception to the rule that original files are never run.
`python tools/rundir.py NAME [--exe PATH]` copies the game data, MDK.CFG, the wrapper and the executable into
build/rt/NAME, checking every source against config/asset_hashes.json before copying and every copy afterwards;
assets/ is never executed, linked or written, and each folder has its own configuration, Saves and Scratch. The original
and each of our builds use separate folders. Only the known original binaries and bundled dependencies are used: no
system-wide settings, no installed drivers, no other wrappers. Desktop-control tools may drive the game window for
screenshots, input and comparisons. Compatibility differences that also affect the original under the same environment
are recorded as such, separately from reconstruction defects. None of this changes any verification rule.

## D57 (owner approved 2026-12-19) The native port lives in port/ and shares src/

The modern native build of the game (C17, CMake, SDL3, 64-bit) lives in `port/` and compiles the reconstructed
game units of `src/` directly: one authoritative implementation of the game, the same files that Watcom compiles
back to the original. It replaces the separate repository mdk_definitive, which is retired.

- Changes to shared files under `src/` must keep the historical match: every accepted function stays STRICT and the
  gate publishes them like any other source change. Portable edits that keep the bytes (types, declarations,
  layout checks limited to 32-bit builds, casts through a small typedef header) and better reconstruction are welcome.
- Platform and assembly code by nature lives in `port/`: the SDL3 backend under the original backend function
  names, C versions of the assembly modules and inasm_ routines, storage definitions, file search, loaders and save
  serialization where they cannot stay shared. The port puts `port/include` before `src/include`, so a few small
  headers (such as fields.h, which maps separately declared field names to the members of their aggregates) have a
  port version instead of conditional code. Conditionals in shared units are a last resort, counted in
  port/docs/PROVENANCE.md.
- The port needs nothing of the matching side: no Watcom, original executable, tools/, config/ or ledger. The
  matching-only mechanisms (play/ views and overlays, steering, verification) stay out of it.
- Measured before the decision (GCC 12, x64, C17): 101 of 116 units compile unchanged; with three edits that keep all
  110 Watcom objects identical, all compile. Moving the separately declared field externs into one header kept the 24
  changed objects identical, while rewriting them as member accesses changed about 20.

## D58 (supervisor, 2026-12-19; for the owner's review) WinMain enters the separate STRICT_RESTORED class of D14

D14 (2026-12-13) defined the class and left it disabled "until an independently reviewed `config/oracle_patches.json`
record is installed". The record is now installed. Nothing else changes: no verifier code, no inventory row, no denominator.

**What it says.** One byte of the distributed MDKD3D.EXE differs from compiler output: at 00402945 the file has `b8`
(`mov eax, imm32`) where the source's `call verify_cd` compiles to `e8`. The four bytes that follow are the call's own
rel32 to verify_cd (00479160), so the distributed file loads the old displacement as a constant and skips the CD check.
MDK95 (00401cf1 -> 0047cf40) and MDK3DFX (004028bd -> 00474500) have the same single site, each followed by the same
`85 c0 0f 85` test. `tools/oracle_patches.reviewed` re-derives this from the three images on every load and refuses
any other site, opcode pair or evidence key; `restored` accepts a row only when it has exactly one problem (a byte
mismatch), no missing or invalid field, the site is not inside a fixup, the adjacent field resolves to verify_cd and
the candidate equals the original with only that byte replaced.

**Reviews.** research/held2/REPORT.md section 3 (technical review, 2026-12-18), then a supervisor replay on today's
tree (research/final1/winmain): the gate's dry run of main.c gives `_WinMain@16` DIFF with the single problem
"byte mismatch at +219", no missing field and every other field resolved, since processor_type_, init_direct_input_
and verify_cd_ were published. The catalog entry at 0040272c is renamed from the Mac name MDK_Main to `WinMain`
(external `_WinMain@16`, confirmed; MDK_Main kept as alias): the Watcom startup calls that symbol at 0047c37f, so the
PC source name is not in doubt.

**Result.** `tools/verify.py` prints "STRICT_RESTORED (separate) 1 functions 856 bytes". The function is not STRICT,
is not in the ledger and is not counted in any total: `gate.accepted` excludes the class and
`test_gate.py` holds that. Against the baseline of the same day: no loss, one gain in the separate class
(`tools/baseline.py diff`). The distributed-file patch therefore accounts for exactly one byte of the remaining
whole-image gap; the other 855 bytes of WinMain are compiler output of the present source.

**Limits.** This shows that the present main.c reproduces the function apart from the patch byte. It does not show
what the unpatched retail file contained (no pristine copy is among the assets) and makes no behavioural claim.

**Test change.** `test_diff_peer` replaces `section_bytes` of the image with doubled DGROUP bytes to make a data proof
fail. With the record installed, every `Comparison` first reviews the patch record against the image's code, and that
review read the same mock and raised before the data proof ran. The test now holds `oracle_patches.reviewed` out of
that single mocked comparison; its assertion (the data proof fails) is unchanged. The review itself is covered by its
own test (`test_restoration`: wrong destination, another changed byte, a missing field, an opcode inside a fixup).

## D59 (supervisor, 2026-12-19) One definition of the player record; fields as members; the arena table is a pointer

Source-only changes, published through the gate (every C unit re-stamped; `tools/baseline.py diff` against
research/final1/baseline0.json: no loss). Evidence and scripts: research/final1/damp/, research/final1/fields/,
research/final1/cleanup/.

1. **Damp has one definition** (src/include/traverse.h). The ten byte ranges overlaid by anonymous structures, the nine
   cast views of tr_damp.h (DAMP_AIR, DAMP_ANIM, ...), the three of pickup.h and the two of muse5.c are gone; 1,813
   access paths renamed. Members carry the PS1 names of the separate damp_* globals where the crosswalk or the type
   identifies them (names.csv gives the class of each of 132 members). `damp_jumping` at 00573a44 (+0x84) was ours:
   the word is PS1 damp_chuting; damp_loc.jumping is +0x8c. Every Watcom object identical (members are not symbols).
   Three sub-records are unnamed structures, and standplane stays `void *` with one cast macro: a new typedef, tag or
   include in this header moved other units' BSS (Watcom orders uninitialised data by groups of 25 declarations).
2. **Fields as members.** The separate spelling of a record field changes unrelated register and tail-merge ties in
   Watcom's optimiser: each extern scalar a function names is one entry in the allocator's conflict list, a member
   none (research/f1_stream). 18 names passed as members in the units that used them; five functions close a binding
   that way (input_read_axes_, ENDLEV_HandleDamp_, trun_ws_nuke_, HandleAirstrikeTargetGFX_, traversal_setdefaults_).
   Every remaining use through a field's own symbol is written FIELD(name): in this build `name`, in the port the
   member from one unconditional table in port/include/fields.h. The 18 externs stay declared in
   src/include/fields.h: removing a declaration moved 31 units' BSS.
   optperf.c keeps FIELD() for its five names although they pass the gate as members: the members remove five
   EXTDEFs, which moves DirectDrawEnumerateA's external index in the frozen D34 order (research/idata1/order.json,
   56 -> 51; import order and all .idata bytes equal). Changing the frozen order needs the owner's review.
3. **Hypotheses retired.** Eight `hypothesis` records lost their only reference to a member access and became labels
   with their history (research/final1/cleanup/retire.py): command_size, damp_jumping (renamed damp_chuting, alias
   kept), enable_control, movement_or_cursor, nukeBlast, previous_anim, scope_scale_x, scope_scale_y.
4. **arena_list is a pointer** (`extern arena_struct *arena_list;`, PS1 type), the four words after it are reached
   through `LEVEL_DATA`; savegame.c, whose findAlien_ is exact only with the structure symbol, defines
   LEVEL_DATA_AS_RECORD and names the table ARENAS. With the pointer, check_connect_ is exact (one more conflict, the
   residue of research/f1_conn); it is not claimed yet: completing traverse.c makes D39 require definitions for the
   80 bytes 00574ae0..00574b30 that no unit defines (lane travbss).
5. **D34 header pin refreshed** as at each header change before (research/idata1/inputs.json `headers`, its digest in
   order.json and tools/object_data.py). `#include <level_data.h>` in world.h, like `<fields.h>`, so that the port's
   own header wins.
6. Stale `UNRESOLVED` markers removed from accepted functions (32).

## D46a (owner approved 2026-12-19) Two more MVE entries with a public counterpart

D46's boundary review now covers twelve entries: also 00485be0 (`movie_io_buffer`, public MVE_memIO: hands pointer and
size to the buffer setter) and 00485d40 (`movie_set_default_vga_timing`, public ForceVres350: the same eight constants
to the VGA timing routine). D46 left them out only because they were not written yet. The criterion, the check
(`funcmap.apply_held_reviews`: held, uncalled, third-party, recorded `ret` end) and the denominator are unchanged.
Evidence and the in-memory replay: research/final1/d46a/. 00485ba0 (`movie_timer_elapsed`) has no public counterpart
and stays held; `test_d46_held_reviews` keeps it refused.

## D61 (owner approved 2026-12-19) tr_damp.c was compiled with `-on`

**Status: strongly supported inference** about the original build configuration, not a recorded fact.
config/toolchain.json has a profile `base-on` (the `base` flags plus `-on`, Watcom's "allow numerically unstable
optimizations"), mapped to src/main/tr_damp.c only, as tr_alcmd.c has `base-d2` (D23).

Evidence (research/f1_damp3, research/final1/d61):
- DAMP_ControlSnowBoard_ (0046ac4c, 4,684 B) was exact in every instruction but 90 bytes of stack displacements;
  the allocator replay needed one more compiler temporary. It is Watcom's shared reciprocal: under `-on`,
  `oldx /= DT; oldy /= DT;` becomes one reciprocal and two multiplications, as the PC code has; without `-on` two
  divisions remain whatever the spelling (`-om` and 219 spellings tried).
- The same source on the other platforms divides twice: Mac `fdivs` with the same register twice (+f50/+f54), PS1 two
  calls of the division helper with one divisor. The difference is the compiler's option, not the text; the body uses
  the Mac/PS1 forms (`/= DT`, `/ 30.0`).
- Every other function of tr_damp.c compiles to the same bytes with `-on` (no other affected construct).
- Game-wide (research/final1/cleanup/flagsweep.py): `-on` leaves 106 of 107 Watcom units identical; optperf.c's
  draw_bar would turn `/ 125` into a multiplication and the original divides, so optperf.c was built without it. The
  option is therefore per unit; for the other 105 units the bytes cannot tell.
- Stable in 120 builds each; published with every existing STRICT function, closure, certificate and D39 record kept.

src/share/winkeys.c includes win_types.h (as D47): completing tr_damp.c closes the D39 order interval after its BSS
(ends 0057ff98); winkeys.c's keyboard_state starts at 0057ffa0. The 8 bytes are winkeys.c's 16-byte BSS alignment,
which a unit gets when it sees a 64-bit Windows type; MDK95 (0054cb28 -> 0054cb30) and MDK3DFX (005453b8 ->
005453c0) repeat the gap, and winkeys.c is a DirectInput unit that saw windows.h.

**Native port:** the port does not reproduce `-on` and must not enable global fast-math. See port/docs/PROVENANCE.md
("Floating point"): the original's reciprocal multiply can differ from the port's two divisions in the last bit of
the snowboard's planar speed; no gameplay effect is expected, and bit-identical float results are not a goal of the
port.

## D60 (owner approved 2026-12-19) Named boundary review of movie_timer_elapsed (00485ba0)

Specific to this one entry; no general rule. config/held_reviews.json `named` holds it: end 00485bb9, public
`_movie_timer_elapsed`, unit src/movie/mve_setup.c. `funcmap.apply_held_reviews` re-checks it on every run (held,
uncalled, third-party, recorded `ret` end, the inventory neighbours movie_memory and movie_io unchanged) and marks it
`D60 named review`. Evidence (research/final1/d60): compiled from mve_setup.c with the ledger's msvc42 profile its bytes
and references equal the image; every other function of the unit is STRICT at consecutive addresses of the same
compiled segment; MSVC's 16-byte alignment and the one-byte movie_timer_noop at 00485bc0 sit where the object puts them.

## D62 (owner approved 2026-12-19) MemError_ with message.c's storage; one negative-addend site; D32 boundary cells

Integrated from research/memerr2 (sources.patch, tools.patch, publish.py). MemError_ (00424540, D51 boundary) STRICT
and closed; 1,169 of 1,170 game C functions are STRICT.
- message.c defines `MESSAGES msg` (144 bytes at 0057ec90). Base and extent come only from the eleven +0 references
  (e.g. 00425829) and the PS1/Mac MESSAGES layout (two 36-byte lines, six words, four 12-byte queues); never from the
  negative site.
- D17/D39 admit exactly one negative addend: HandleMessages_'s store at 00425806 to msg-1, after IMUL 36*nlines at
  004257fb and INC EAX at 00425802 (Watcom folds the -1 of `++i - 1` into the displacement). object_data.py checks the
  site, the local definition, the FLAT LOC9 fixups, the eleven zero addends and the INC; a negative field can only veto.
  test_gate refuses another site, -2, another symbol, a missing INC and a base inferred from the negative field.
- D32: message.c's OBJECT_STRICT certificate keeps its _TEXT (1,184 B) and CONST (24 B) contributions verbatim and adds
  the 144 unbacked bytes with the eleven anchors and seven binding peers, two of them the neighbouring cells
  optdispl.c `display_row` and opthelp.c `previous_mode` (now defined there), so optdispl_init_, optdispl_action_,
  opthelp_init_ and opthelp_finit_ stay closed.
- mem.c keeps one unread word after the heap, `unknown_after_heap` (placeholder name): MDK95, MDK3DFX and the DOS demo
  carry the same 4-byte step after the allocator before different successors; its purpose is unknown.
- tr_pick.c keeps six unused view typedefs of the actor record locally: without them Watcom 11 compiles
  DAMP_SelectPickup_ differently in a few builds of a hundred (stale heap read, D42); in a shared header they change
  tcmd_alien_ instead. Stable in 120 builds.
Every certificate, closure and D39 record kept; tools/baseline.py diff: 72 gains, 0 losses.

## D63 (owner approved 2026-12-19) Reviewed initialized data tables

The gate's text policy refuses numeric array initializers ("numeric array blob", "initialized byte array") so that no
byte array can stand in for compiled code. tools/data_tables.py admits exactly three reviewed tables, each pinned by
owner unit, name, element type, count, address and reader (research/tables): main.c `int level_order[8]` (490030;
start_level's eight-slot scan), fall_3d.c `byte haze_blend[24]` (490d1c; FALL3D_GenerateLUTs), tr_alien.c
`int mortar_frames[15]` (491e4c; trun_thumper_'s stage-indexed compare; name provisional). The raw and preprocessed text
must hold that file-scope definition with explicit decimal elements equal to the values read from the locked primary;
the compiled object must emit one public in a DGROUP _DATA segment with those bytes, no relocations or overlaps; the
data obligation must place it at its address; a STRICT reader must reference it with a load or compare of the declared
width (capstone-checked). Anything else (new tables, tables in code, unproven values, address-taking) stays refused.
Also: fall_intro_view and fall_world_up (blocked behind haze_blend) defined in fall_3d.c; allocenm.c defines the two
conversion biases after tripnts (4900f0, 1.5*2^23 and 1.5*2^36 as floats; only MDK95 reads them); their historical
owner is unresolved. Pending 72 -> 69; tools/baseline.py diff: 78 gains, 0 losses.

## D64 (owner approved 2026-12-19) Shared storage unit GAMEVARS; seven inputs added to the frozen link order

Integrated from research/layout (candidates/layout/manifest.json, dry_run.py).
- **src/main/gamevars.c** defines the 20 shared storage objects at [00501474, 00574413) (memblock, control, streamers,
  stream, fall, enemies, aliens, fans, menu_palette, light_luts, firstfreestreamer, camera, damp_loc, free_alien,
  bullets, free_fan, loading, cddata, quit_game, player). **Proven:** every start, size and order (MDKD3D, MDK95 and
  MDK3DFX reference every start; relative offsets agree), the 4-byte alignment, the single contribution. **Inferred:**
  that these were one unit, its name (after PS1 GAMEVARS.CPP), its membership and its place in the original source.
  It is a data-only input: D39 recompiles the pinned unit, reserves it against every other contribution and places it
  after findhit (`storage_only`, ordering key only; no code address or function is assigned). The 120 code units and D32
  membership are unchanged; the old loading and streamers reservations and their inversion exceptions are retired.
- **D34 order:** the 114 frozen inputs keep their relative order; seven inputs are inserted at the positions the image
  evidences (draw_effect, gamevars, loadbsp, processor, password_shift, setupob, strikean); swapping any of them with
  its successor moves a start away from its original address. Only the input digest and first-module ranks change in
  order.json; .idata stays exact.
- Storage now owned by source: the three font pointers in gf_text.c, screen and materials alignment from the Windows
  type (D47) in gfx_rle.c and loadmats.c, the stream light material grouped with the streamer data (inferred), clip600's
  paragraph alignment declared before the flat model. play/st1.c and st2.c are gone; 42 duplicate definitions and 12
  unused aliases left play/. The port compiles gamevars.c instead of its own copies.
- Result: pending 69 -> 65, D39 285 discharges over 42 placements; whole-image differing bytes 592,033 -> 142,694
  (research/layout/REPORT.md); tools/baseline.py diff: 89 gains, 0 losses.

## D65 (supervisor, 2026-12-20, within the owner's campaign mandate) Data ownership and whole-image closure (image5)

Integrated from research/image5 (candidates/image5/manifest.json, dry_run.py). The owner's mandate of 2026-12-19 allows
revisiting verifier assumptions that independent evidence shows to be unnecessarily restrictive, without weakening any
existing proof. Three narrow extensions, each pinned and tested (research/image5/checks.json, 29 cases):
- **D63 tables:** five more exact byte tables and five literal character buffers, under the same conditions (reviewed
  source and preprocessed form, complete compiled DGROUP bytes, named STRICT reader).
- **D62 mechanism, second site:** optsave_action_'s indexed store `save_name[name_pos++]` at 0042b8af (save_name-1, after
  INC EAX at 0042b8ac), with all 13 save_name operands checked; neither the -1 nor the +1 field can establish the base.
- **D39 bounded witness** for six pinned intervals only (abortcon, bni, endlev, gfx_rle, mem, winsound): when the ordinary
  two-start witness is missing, a placement is accepted if exactly one aligned position fits between two proven
  neighbours, after every shape, reservation, alignment, order and field check, with three distinct independent STRICT
  readers holding offset-zero witnesses (one per contribution), the consumer's own fields withheld.
Source and build: storage moved to its readers (main prefix, fall named parts and radar ring, keyboard tables, save
buffer, strike cylinder, BSP message and camera keys, window names, scan codes, pixel remap bias); assembly paragraph
alignments; mve_decode's tables interleaved with their routines as MASM emits them; the playable build archives the
movie library with MSVC 4.2 LINK /LIB (OMF to COFF, as the original's extraction order shows), requests its members in
the evidenced order, and supplies the decoder end from the decoder itself (play/decoder_end.asm retired).
Result: pending 65 -> 39 (1,130 game C functions closed), D39 311 discharges; playable image 142,695 -> 74,456 differing
bytes, historical control (WinMain as compiled, no play helper) 41,352; tools/baseline.py diff: 141 gains, 0 losses.
Remaining differences, by class, in research/image5/REPORT.md.

## D66 (supervisor, 2026-12-20) 32-bit integers spelled `int` in the shared game source, for 64-bit Linux

The native port (D57) now also builds on Linux x86-64, where `long` is 64 bits. 108 uses of `long` in the shared
game code outside the Win32 API headers (win*.h, ddraw*, d3d*, execute_types.h, palette_win32.h,
render_texture.h, stream_render.h, address.h) are spelled `int` (research/lp64/long2int.py: outside strings and
comments). Exceptions kept as `long`: control.c's ctl_init (read with the original's `%lu`) and the two
tr_alcmd.c diagnostic casts. Seven print calls with the original's `%lu`/`%ld` formats cast their arguments to
`long`; strikean.c writes `~0U` for `~0UL`. Watcom C 11.0 (and MSVC 4.2) give `int` and `long` the same 32-bit
representation: `tools/keep.py check`: 120 of 120 objects identical; every changed unit deterministic; ledger
republished; tools/baseline.py diff against the previous replay: 0 gains, 0 losses (141 / 0 against the
campaign baseline). This is a spelling change made for the port, not a historical claim: the original may well
have written `long`.

