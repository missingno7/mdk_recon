# MDKD3D translation-unit map

**Verified coverage** — [functions.csv](functions.csv) assigns all 1,170 functions and 97 assembly candidates once, totalling 524,043 canonical bytes. This includes 151 entries outside current eligibility. The 501 runtime entries and 109 import thunks are excluded by kind. [tus.csv](tus.csv) proposes **119 units**, with 53 high, 53 medium and 13 low confidence groupings. The binary gives 25 explicit paths. The original object count and other filenames remain open. No STRICT, RELOC_NORMALIZED or EQUIVALENT result is claimed. Object identity remains UNRESOLVED.

**For scheduling** — use [lanes.csv](lanes.csv) for ownership, [milestones.csv](milestones.csv) for large units and [uncertain.csv](uncertain.csv) for ten priority review regions. The first core lane has 72 functions, 22 leaves and a maximum extent of 585 bytes. Start with strmatch, BNI and the overlay loader there. Review low-confidence singletons before creating permanent source filenames.

## Reproduce from the repository root

```powershell
python -B research/tumap/scan.py
python -B research/tumap/build_map.py
python -B research/tumap/check.py
python -B tools/xref.py 41970c
```

The scan uses tools/pe.py to verify all three oracle locks, validates the installed inventory via xref.Index and calls tumap.group in memory to avoid the project writer in build/infra. It finds 34 direct-path runs without conflicts. It writes build/tumap/scan.json. The second command applies the reviewed cuts in [bounds.txt](bounds.txt), regenerates the analysis CSVs and [summary.json](summary.json), and checks pilot agreement. The last analysis command independently reads the outputs back against config/functions.json, checking extents, counts, gap arithmetic, non-overlap, paths, queue separation, owner and milestone coverage, and sibling runs. The xref command illustrates the first traverse path. The image and inventory hashes are recorded in the summary. Requires Python with Capstone and the pilot and research inputs in this checkout.

All map addresses are hexadecimal VAs with exclusive ends. The first column of bounds.txt uses RVAs. DOS correspondence addresses retain the demo survey's convention. A TU's first_va and end_va enclose its canonical functions. Its bytes sum only their installed sizes, including owned fill. internal_gap_bytes accounts for intervening holes. object_start_hint also considers leading tables. Hints never add bytes. In boundaries.csv gap_bytes is measured from the preceding **in-scope** extent, so the two large jumps around runtime code include excluded entries.

## Evidence and inference

**Verified inputs.** Seventy relocated operands in 46 functions reference the 25 paths. [paths.csv](paths.csv) gives exact string and operand addresses in all three images. The path column in tus.csv records only literal D3D paths with normalized separators and case. A path anchors the referring function. Its neighbors inherit only the proposed grouping. All 244 placement rows from candidates/{palloc,pgif,pmem,popt,prdb,psnd} agree in name and extent with the assigned entries, covering 243 distinct entries in 24 units. The six REPORT.md files provide the placement reasoning. Some rows are context or partial objects, especially main and chunks. These placements helped construct the map.

**Naming.** All 339 crosswalk/names.csv links resolve to the reported mangled name in ps1/sourcefiles.json. Of these, 321 have the same PS1 stem as the proposed PC unit. The 18 differences are ten sound links to STUB/SFX, debug_error in DUMMY, six font functions in MESSAGE and mickDISTANCE in MAIN. These are port relationships. The crosswalk confidence and tu_order.csv stem hints stay separate in functions.csv. The labels/labels.csv working names are identification aids. Of 89 populated DOS links, 86 land in scope and three land on runtime functions. DOS stem occurrence from demo/sources.json and address correspondence from demo/correspondence.csv are separate signals. For example, the DOS colour-tree diagnostics support col_lut after the demo's 15090 frame, while loadbsp is still a weak guess. A filename such as texture is a proposed role even where another port contains that basename.

**Judgment.** High confidence indicates pilot placement or several consistent signals such as an ordered PS1 series, path and clean structural cuts. Medium marks a plausible family with less certain edges or attribution. Low marks isolated or ambiguous code and coarse library groups. Confidence applies to grouping, independent of exact historical spelling. The cuts are a hand-reviewed interpretation of alignment, references, calls, source evidence and sibling movement. Counts on that partition are descriptive, with selection effects.

### What distinguishes an object boundary?

* Among consecutive in-scope pairs with pilot placements on both sides, **14/14 changes** have 1–13 unowned zero bytes to the next 16-byte address. The 219 within-unit transitions have 160 owned pads, 53 direct joins and six nonzero gaps. Across pilot entries, terminal owned fill is 53 instances of 90, 53 of 8B C0 and 60 of 8D 40 00. This supports a compiler alignment convention inside C objects and a different linker fill between them. The sample cannot demonstrate that every object has a visible gap.
* Before the first runtime at 004793C0, the 113 proposed transitions comprise 101 ordinary zero gaps, seven gaps with a referenced prefix and five direct joins. The 22 internal gaps total 688 bytes and have inbound references from the following switch code. For example 00429A16 points into the 112 bytes before 004298F8. Splitting on every gap would break optmenu. [boundaries.csv](boundaries.csv) includes every proposed start, every gap and every paragraph-aligned alternative.
* Seven earlier start hints are supported by relocated references into the preceding space. They are main 00401C80, chunks 00404B00, fall_3d 0040FEC0, tr_damp 004645B0, texture 00474490, gfxtback 00475860 and optd3d 00475FD0. For example 00476B0E and 00476B19 reference 00475FD0 and 00475FDC. The inventory labels some of these bytes padding or unknown. No ownership was changed.
* All 79 testable proposed starts in MDK95 and 94 in MDK3DFX remain paragraph aligned after holding the prefix size fixed. Among testable aligned internal entries, 131/167 and 154/188 respectively also stay aligned. Even without fill, 27 uncut joins are aligned in all three, including two inside the psnd object. See alignment.other_candidates. Alignment alone is weak.
* Of 1,071 entries with decoded direct callers, 437 have only same-unit callers and no recorded pointer sites. This suggests private helpers but cannot establish static linkage. For example 00403C70 has three calls from 00403EB4 and no outside caller. This supports the earlier abortcon start.

The five proposed joins with no fill deserve special attention.

| Start | Basis for separating the next unit |
|---|---|
| 0040A2D0 | BSP collision gives way to debug.err and the DOS 15690 error series. No independent displacement break. |
| 00416260 | Two assembly candidates touch. Their MDK95 shifts change from −D0 to +57420, and 3DFX from +320 to +A70. |
| 004235C0 | The MTO accessor ends on the pmem SavePath start. Overlay literals give way to SAVES and SCRATCH at 004949C4. |
| 004258A0 | Message state reset ends on popt's first display function. The pilot CONST block begins at 00494F2C. |
| 0042BB40 | Save prompts give way to sound controls. Distinct BSS reference clusters at 0057F2B0 and 0057F2CC. MDK95 shifts change nearby, while 3DFX stays contiguous. This split remains tentative. |

### Data order and string pooling

[pools.csv](pools.csv) compares lower medians of distinct relocated target addresses per proposed unit before runtime. An inversion is an earlier median greater than a later one, skipping empty units. Ranges give minimum and maximum referenced addresses inclusive. For the filtered test, count an address only if one proposed unit refers to it within the scoped code. This is a proxy for private data. The working windows are 00490000–00492F18 for early initialized data, 00492F18–00499A58 for the constant-rich region, and the PE .bss range 0049C000–0059B000. The first two are empirical windows around the start of the early constants and runtime strings. Their precise OMF segment boundaries are unknown.

| Target sample | Units | Inverted pairs | Adjacent ranges overlapping or reversed |
|---|---:|---:|---:|
| All DGROUP | 92 | 1,157 / 4,186 | 72 |
| Early data, exclusive references | 63 | 0 / 1,953 | 6 |
| Constant region, exclusive references | 84 | 0 / 3,486 | 0 |
| Printable candidates in constant region | 70 | 0 / 2,415 | 0 |
| All BSS | 91 | 1,398 / 4,095 | 77 |
| BSS, exclusive references | 72 | 327 / 2,556 | 27 |

**Finding.** Constant addresses strongly support the proposed order. Global references and BSS medians fail a monotonicity rule. An offset into shared state can appear exclusive even when the containing structure is global. The string test uses NUL-terminated printable candidates with three consecutive letters. False positives are possible. Of 58 repeated texts, 57 occur across units and none of those share an exact address across units. For example JOY_TEST appears at 004951F0 and 00495358 in optjoy and optmouse. [repeat_strings.csv](repeat_strings.csv) records the cases. A single global literal pool would give misleading joins.

## Link order

**Verified test.** Sort distinct embedded paths by first relocated code operand. String storage order agrees in every image. Count pairwise inversions versus ASCII file stems. The middle sample uses the same 23 main/share paths in all images, excluding finish and backend paths.

| Image | All paths, lowercase | Middle, lowercase | Middle, uppercase | Middle without traverse |
|---|---:|---:|---:|---:|
| D3D | 46 / 300 | 16 / 253 | 15 / 253 | 0 / 231 |
| MDK95 | 18 / 276 | 1 / 253 | 0 / 253 | 0 / 231 |
| 3DFX | 40 / 325 | 1 / 253 | 0 / 253 | 0 / 231 |

**Supported interpretation.** H-LINKORDER works as a prior for a mixed main/share block. Uppercase puts TRAVERSE before TR_ALCMD because A precedes underscore. This explains the sole lowercase inversion in the siblings. D3D genuinely moves traverse. Its first path function 0041970C maps to 00432404 and 00433BF4 in the siblings, near the end of their common gameplay code. The run 00417450–004185F0 starts at 00430160 and 00431950. The distance trio moves with calc_camera, although a second object at 004174D0 remains possible.

The direct paths miss other exceptions. In the 00402B40–0046E310 block the 47 names supported at least by a retail path, same PS1 stem or DOS basename give 29/1,081 uppercase inversions. The full 93 proposed names give 243/4,278 and 15 adjacent descents. The latter test depends on invented labels. In D3D endlev precedes drawbsp, while its sibling starts 0040DDE0 and 0040CED0 follow drawbsp at 00409860 and 0040ABD0. D3D tr_alien precedes trig and tr_alcmd. Its first retained sibling hits at 00455500 and 00456FF0 sit between tr_alcmd and tr_alops. The popt key-before-joy order is another warning against forcing a lexical sort.

The startup function at 0040272C has a caller in the runtime __WinMain entry 0047C2E6. The PS1 MAIN link, pilot and five trailing zeros put rndint at 00402B24 in main, with 3d_sound starting at 00402B40. Early sprite and assembly objects also precede this mixed block. The Windows services, backend code, then finish, muse5 and CD checks form a plausible later sequence. Only D3D has the optd3d path, only 3DFX has texture and gfxtback paths, and all three put main/finish.c last among path anchors. **Speculation** includes separate linker response groups, explicit object overrides and renamed source or object stems. No response file proves the cause.

## Three-image comparison

The scanner searches each entire canonical D3D extent in both locked AUTO sections. It masks HIGHLOW dwords and decoded external five-byte direct call/jump displacements, requires the same relative HIGHLOW sites and compares every other byte, including owned fill. It keeps only singleton hits with at least 12 fixed bytes and rejects overlapping sibling placements. There is no independently installed sibling inventory here. This measures correspondence, with no verifier credit. A changed instruction, table or pad can lose a hit.

| Sibling | Retained | No hit | Multiple | Short singleton | Overlap rejected | D3D bytes retained |
|---|---:|---:|---:|---:|---:|---:|
| MDK95 | 893 | 252 | 115 | 4 | 3 | 291,223 |
| 3DFX | 976 | 169 | 118 | 4 | 0 | 339,559 |

**Negative control.** The short wrappers 00401624, 0040A35C and 004746F8 each yielded the same unique MDK95 hit at 00408F3C. Rejecting all three removed a spurious software-renderer link for texture. Raw hit counts and retained VAs are in functions.csv. Signed hexadecimal displacements in tus.csv are sibling minus primary, with decimal counts.

**Call check.** Decode the masked E8 destination at corresponding sites in retained functions. Where the callee also has a retained hit, all 575 distinct MDK95 and 672 distinct 3DFX targets agree. [call_targets.csv](call_targets.csv) separately lists the other 154 and 129 inferred destinations. They can identify a changed implementation's role. Eight calls corresponding to 00471954 point to 00470074 in 3DFX despite no retained body. Four and six calls to the VM suggest 004388D8 and 0043A238. The following 0045A184 maps to 00451E90 and 0045397C. The implied spans of 103,864 and 104,260 bytes differ from D3D's 103,868. These are endpoint hypotheses.

**Shared runs.** [shared_runs.csv](shared_runs.csv) contains 880 functions and 282,361 bytes in 175 maximal runs, 122 with multiple functions. Both sibling deltas must stay constant across consecutive retained functions. Intervening gaps must also agree after base-relocation masking. A run can cross multiple objects. The longest spans 0045DA40–004646A4, starting at 0045ACF0 and 0045CA30. Its 65 functions include all of tr_alops, tr_bull and the first tr_damp entry. Likewise the 41-function run at 00402A84 crosses four pilot units. Conversely a single changed function can break a run inside a TU.

| D3D interval | Functions | MDK95 retained | 3DFX retained | Both |
|---|---:|---:|---:|---:|
| 00402B40–0046E310 | 921 | 732 | 799 | 721 |
| 0046E310–004701D0 | 52 | 20 | 24 | 20 |
| 004701D0–00470DC0 | 17 | 1 | 4 | 1 |
| 00470DC0–00474494 | 34 | 0 | 0 | 0 |
| 00474494–00476FF0 | 45 | 0 | 8 | 0 |
| 00476FF0–004793C0 | 30 | 21 | 22 | 19 |
| 00485B80–0048E13C | 149 | 110 | 110 | 110 |

The clearest backend interval begins with execute-buffer code at 00470DC0. It includes a lock helper user, D3D device enumeration and DirectDraw. Eight texture hits reappear near the 3DFX texture path operand at 00471832. Backdrop and D3D options then diverge, followed by shared finish code. Absent hits alone do not identify a renderer. For example much of winsound also diverges. Earlier drawobj routines move to the front of 3DFX, with a retained hit at 0040101C. A backend can replace or reorder modules throughout the image.

### Tail and residual risks

The five-byte jump at 0048420E points to 00402AB8 between runtime members and has a pointer at 00492E00. Keep it as matherr_bridge pending runtime review. The later library-like block has an Interplay MVE File string at 00499F0C, movie errors at 00499F24 onward and a client at 00477870. All 110 retained hits there move by +3DE0 in MDK95 and −4C50 in 3DFX. Entries have frequent zero fill even within the movie API. Applying the earlier boundary rule there would imply many tiny objects. The four MVE groups are coarse ownership proposals. In particular the VGA candidate may belong inside the same module as the ordinary functions. The dispatch families near 0048A030 and 0048B1A0 share state and may conceal more assembler units. Do not infer assembly provenance from a queue assignment.

## Lane plan and next checks

Each lane owns whole proposed units. Functions in a lane need not be adjacent. Core work comes first, with dedicated platform, renderer, assembly, movie, bridge and VM queues. Within a queue lower score comes first. The per-unit heuristic rounds the sum of four times the non-leaf fraction, log2(1 + largest extent / 128), min(3, 20 × x87-like instruction count / bytes) and min(2, 1000 × indirect calls / bytes). A leaf has no decoded call. The mnemonic prefix f approximates floating-point work. Scores are byte-weighted per lane. Tail calls, switch complexity, naming uncertainty and binding work can change the ranking.

* 31 of 44 lanes are 4–8 KiB. asm-01 is 3,363 bytes and special-01 isolates the five-byte bridge. All 97 assembly candidates are in the assembly queues.
* Eleven objects exceed 8 KiB alone. The 37 milestones are sequential scope suggestions under those same owners. No function is split. vm-01 owns tr_alcmd including the isolated second milestone 00440BC8–0045A184. Prioritize smaller neighbors before tackling that function.
* Start with core-01 through core-03 and validate the proposed data and code starts using complete OMF layouts. For a first high-confidence pilot-heavy lane, core-03 contains input, mdkfopen, demo, abortcon and allocenm. Check the no-fill joins and prefix tables before merging neighboring work. Retain one integrator for any eventual inventory or shared binding review.

The highest-value new evidence would be original link lists, sibling module maps or archival movie library members. Until then use the rows as disjoint research assignments. A later object proof must independently establish full code and data extents, padding and relocation targets.

