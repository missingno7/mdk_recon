# D33 PS1 header line census

**Verified result.** Zero header ranges inside a function attributed to another source file. All 43 header events are accounted for. The 38 positive ranges cover 2,928 bytes in 17 separately delimited header functions. The five remaining records are empty at the ends of units 3, 11, 20, 36 and 51. A join on address alone falsely assigns these to the next unit, e.g. MDK.H line 2046 at 8001da40 to MDK_StartGame.

## Reproduction and controls

Run from the root with Python and Capstone.

    python -B research/inline1/census.py
    43 38 2928 17 13 19 21 18156

The columns count events, positive ranges, covered bytes, definitions, unique symbols, direct JAL sites, blocker functions and blocker bytes. The script checks MAIN.SYM, resident and both WAD overlay hashes against research/ps1 inventories. It uses the decoded JSON as input. Each event extends to the next record in stream order or the unit end, exclusive. Intersect with functions by unit and overlay. Check sourcefiles totals and exact coverage of each header function. See inlines.csv for raw lines, SYM record offsets and ranges including empty controls.

Grouping by numeric min/max would be misleading. The identical alien_data bodies start at TRAVERSE.H 935 but subsequent lines read 23, 5261 or 6799 depending on unit. Conversely line 1443 names three distinct camera operations. DRAWTRI.H in unit 7 records line 33 against definition line 128. groups.csv therefore uses definition path, start line and mangled name. definitions.csv preserves all line sequences, typed parameters and returns, addresses, hashes and counts. No reliable lexical end lines for inline bodies emerged.

## MIPS evidence and interpretation

Disc addresses are supported alignments, not proven revision identity. As documented in research/ps1/REPORT.md, the resident executable differs from SYM. For each resident definition and caller independently, test word-aligned shifts from -256 through +256 requiring a return at end minus eight and rank by neighboring return agreement within six functions either side. Use the documented +8 overlay mapping. For example activate_arena needs +92 and its target +152. A single shared shift would fail. See mips.txt for complete decoded bodies. calls.csv records 19 aligned direct JALs to these starts across the three images, all within same-unit caller extents after alignment. These are static sites. Indirect calls and execution frequency remain unknown.

**Supported interpretation.** The 13 symbols resemble C++ special members, likely compiler-generated. The original source spelling and whether any were explicitly declared inline are unknown. Typed machine signatures in definitions.csv use the PS1 debug pointer forms. The following names describe the inferred operations.

* TRAVERSE.H alien_data, bullet_data and cameracam default constructors return this after counter loops without stores. CONTROL.H ControlData and DRAWTRI.H Object simply return this. CHUNKS.H nested anonymous member, 3D_SND2.H SOUND and STREAM.H tun also have store-free loops. The chunk constructor saves registers and calls the nested member and Object constructors on this + 0x8c and this + 0x1d8.
* MDK.H PLAYER assignment copies fields with word and byte accesses and two loops. DRAWTRI.H Object assignment copies a 12-byte prefix then words. TRAVERSE.H cameracam assignment and copy construction have identical 488-byte bodies with field and nested array copies. All return the destination. The repeated alien_data, cameracam default and PLAYER assignment definitions each agree by SHA-256 across units.

## PC applicability

Exact mangled joins found no definitions in crosswalk/names or evidence1/matrix and no same-named copies in either Mac traceback CSV after stripping the leading dot. Different compiler naming limits that negative result. Searching both Mac name columns for a leading dot followed by double underscore and ct, as or a digit also returned zero.

Four direct sites map to three PC callers via the two CSVs. In src/main/traverse.c draw_sniper_bullets (0041eb10) declares a saved Camera without a matching constructor, and activate_arena (00419d00) has no corresponding PLAYER assignment. At 0045c9a0 the low-confidence run_state mapping conflicts with the matrix label run_hit_script. The C run_state in src/main/tr_alcmd.c explicitly clears and initializes scratch_object, which a store-free constructor cannot implement. Separately, src/share/allocenm.c near line 153 identifies make_enemy_clone_orig as a likely relative of make_enemy_clone. Its existing *newobj = *obj expresses the Object copy directly. This is a source analogy outside the exact CSV joins. No PC equivalent established for other sites.

blockers.csv retains all 21 shared-helper rows and their evidence pointers. Nine have matrix PS1 names. Zero mapped direct sites overlap these rows. Absence of header events cannot exclude macros attributed to invocation lines or helpers flattened before debug emission.

**Decision.** No evidence supports choosing an inline function or macro for a PC TU. No candidate, Watcom trial, peer comparison, diff or match receipt was produced. No change to proof status. A useful next test would compare plane dot-product expressions and operand loads in cyl_bsp_coll, camera_check_walls and tinertia_alien against an accepted PC caller, using PS1 caller lines only as anchors. Whether those expressions share a definition remains open.
