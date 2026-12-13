# D33 evidence coverage, 2026-12-13

Start with **draw_damp at 004646a4**. Its 6,032 bytes have support from all seven families. The strongest immediate experiment is a frame-lifetime comparison. The PS1 debug records put `ifr` in r3 and `oldframe` at stack −40. The current C declares `previous, i, frame`. Check where the prior animation frame stops being live against the DOS frame and retail stack accesses. Compare PPC +00031a54 (`fmul f2, f3, f2`) with the corresponding PC arithmetic once control flow is aligned. A similar name or an isolated multiply cannot establish that alignment.

## Verified inventory and routing

[matrix.csv](matrix.csv) has one row per VA. [plan.csv](plan.csv) ranks the two sections independently. Use `source_identifier` for current C, `name` for archived blocker or ledger lookups. The first 40 unmatched actions include specific evidence sites or debug variables. Pending actions point to outstanding targets. Their priority measures evidence coverage of the caller, not the payoff of resolving a shared binding across many callers.

| Section | Functions | Bytes | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | At least 3 | Bytes at least 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Eligible unmatched |184|158886|6|30|26|32|38|27|21|4|122|125494|
| STRICT pending binding |631|290148|28|103|130|141|143|65|17|4|370|249135|

The inventory has 1,116 eligible game and 97 eligible assembly entries. Subtract eligible accepted entries only. This leaves 176 game and eight asm, including seven RELOC_NORMALIZED and 177 UNRESOLVED. No EQUIVALENT result is inferred. The separate pending section includes all 606 game and 25 asm pending claims, including 15 held game entries flagged eligible=0. Excluded are 429 closed claims, 23 unaccepted held entries, libraries and thunks. No accepted count changes.

**Verification scope.** Read-only snapshot joins in Python with bytecode disabled. SHA-256 prefixes for functions.json, recovery.json and build/proof1/after.json were respectively `9b58eb379655224f`, `5ab579c4aaa638ed` and `4a41e761375e0cb1`. Checked the ledger inventory hash, all 1,060 VA/TU/public/size tuples against the after census, pending VAs against research/proof1/remaining.csv, and every distinct dependency kind/VA user count against build/objcert1/status-published.log. The published verify log reports 631 pending and 429 closed. No fresh gate run here. The gate's scratch helper excludes research directories. The census supplies the seven normalized identities and the published status confirms their aggregate. Pending means a hypothesis or object BSS dependency under tools/compare.py. Inspect binding_targets before changing source.

## Score and pointer key

A=3, B=2, C=1, dash=0. Count each nonzero family once. Sum its strongest grade and multiply the sum by canonical extent bytes. Sort descending, then ascending known diagnostic diff_bytes, unknown last, then VA. Scores estimate information available over an extent. They do not predict success or independence. For example Mac transfers can depend on the very strings and calls counted here. Residue measurements and existing C are diagnostics, outside the seven families.

| Family | Unmatched | Pending | How to follow a pointer from research/ |
|---|---:|---:|---|
| Mac |121|407|mac/pc_names.csv by PC VA, tracebacks.csv by start, pc_types.csv and types.csv by spelling, compare.csv by update_addr|
| PS1 |69|164|crosswalk/names.csv by PC VA, ps1/functions.json by record offset, lines.json by unit, overlay, file and half-open address range|
| DOS demo |18|38|demo/correspondence.csv by demo address, MDKDEMO.frames.json and MDKDEMO.asm.txt at that address|
| External ports |125|329|external/{godot,sdl,recomp}_functions.csv, then the cited refs/external checkout file and line|
| Retail literals |45|149|crosswalk/pc_features.json by VA and instruction, demo/lines.csv by retail frame for possible assert setups|
| STRICT neighbours |162|571|config/functions.json caller sites and crosswalk/pc_features.json calls, target VA/public from recovery.json|
| Confirmed shared data |79|155|config/symbols.json confirmed data VA, retail instruction after @ and an additional STRICT user from the after census|

**Cross-platform hypotheses.** A/B/C retain high/medium/low transfer confidence. The Mac grade covers identity and access to a body. It does not certify a PC signature. Capstone PPC32 big-endian samples show selected arithmetic, bit operations or comparisons, and up to six backward branch sites in update code. Compared the SHA-256 of each traceback body to compare.csv. Of 121 unmatched mappings, 120 have identical bodies across the Mac releases. The WinMain proposal differs. Check conditional paths for code retained on only one platform. A backward branch alone establishes neither a source loop form nor dead code. Encoded parameters do not supply a return type.

PS1 unit_file_ordinal is the units.json unit number and one-based sourcefiles.json function position in that file. Neither proves PC link order. Source span uses debug function boundaries. Recorded span and distinct lines use only same-file records in the function. **Exact statement counts are unknown**. One line can hold several statements, and line records repeat or disappear. Locals use @storage and #lexical block. Look up layouts by aggregate name in ps1/types.json, preferring member definitions over same-name typedefs. PS1 sizes, register numbers and stack offsets are platform facts. Transferring them requires independent PC access evidence. At 00466368 PS1 says tmove_damp1, Mac and current C say tmove_damp. Keep both spellings visible.

The demo is strongly consistent with unoptimized Watcom code. Frame spans and loads are heuristic. Demo2 supplied trials.csv (44 DIFF rows over ten VAs, SHA-256 prefix `4082cbf49b5b439d`). Included edit outcomes in demo2_trials. No replacement correspondence table was present. A trial alone gives no address-pair credit. Godot and SDL get B for a named exact MDKD3D address, C for a bare mention. They cover 124 and 79 unmatched VAs respectively. They share research. No reimplementation is assumed. The recomp EU seed list provides no verified Japan-to-EU transfer. Even the numeric collision for 0045e74c is unscored.

**PC evidence.** A path or possible line setup earns A, another literal B. Five unmatched entries have possible assert line setups. Verify the argument and helper before calling it an assertion. Either direction of a direct STRICT edge earns B, including outside-function direct jumps. The matrix lists one site per neighbour (113 unmatched have callers, 124 have callees). Indirect calls can be missed. A confirmed data base with an exact relocation and another STRICT consumer earns A. This proves sharing at that address, without certifying a proposed field layout. For asm, which crosswalk omitted, scanned canonical asm spans up to code_end with Capstone x86-32 and pe.load('mdkd3d') relocation sites after checking the inventory image hash. All eight unmatched asm entries reference confirmed movie_width_bytes. Their recorded 32 differing bytes concern assembler choices. Leave them in the assembly lane.

**Distance limitations.** blockers1/blockers.csv by VA supplies the family, evidence pointer and last archived positional difference count (183 numeric, one unknown). Its masked comparison can hide wrong targets. Zero does not imply a match. permtool3/rows.csv supplies 56 unmatched baseline and best scores and the residue kind by public and TU. Its score is a different metric. The two STRICT baseline controls are excluded from that unmatched join. Demo2 scores are separate again. There is no simultaneous fresh distance for every current working body. Use the archived positional count only to break ties. Pending STRICT distance is zero by definition.

## Underused evidence and proposed lanes

**What can be established.** Scanned 175 unmatched C definitions, stripping comments and literals and checking whole tokens inside each selected definition, including arguments. Searched peer and archived names, decoration variants and cross-platform names in the TU. Unscanned are matherr_bridge and eight asm entries. A missing spelling proves absence in that text only. Macros, aliases and discarded experiments prevent a claim that the information was never considered. A present token need not denote the same variable. In particular there is no reliable audit trail showing whether line counts or storage guided an earlier edit.

1. **PS1 locals and types.** Of 69 proposals, 66 have locals, 65 have aggregate layouts and 60 lack at least one local spelling in current C, including 28 high-confidence transfers. Start with draw_damp and DAMP_ControlSnowBoard (215 distinct lines, costa at stack −384). Align block boundaries with calls, test local scope and lifetime separately, then test one signedness or aggregate access change supported by PC offsets. Use line density to find missing work. Never force MIPS storage onto Watcom.
2. **Mac names and signatures.** Current C already shares 99 of 121 proposed names. Audit the other 22, starting with the 13 high-confidence cases, including keyboard_menu versus optkey_action at 00427bbc. Six definitions lack a named Mac type token. Check typedefs first. draw_damp already uses BspObject, and SAVE_RecordGame takes a PC filename where the Mac uses FSSpec. large_scaled already has the five parameter types suggested by gf_text_bigleft_zoom. Separate editorial names from ABI trials. Compare callers before changing a prototype.
3. **Demo-guided choice files.** Only three of the 18 pairs are high confidence. At nextDemo (0040a51c), use the two failure messages at DOS 0x3c2f2 and 0x3c1a1 and the 176-byte frame to align error arms, then vary buffer scope and early returns separately. At setup_alien_draw (0043b65c), validate the medium-confidence constant cluster and 96-byte frame before testing temporary order. Avoid repeating demo2's unchanged gif_write direct variant or the BirdsEyeView height edit that lost a STRICT peer. Compare each choice against the baseline and protect all TU peers. Pass only fresh STRICT results to the integrator.

**Open questions.** Which Mac-only arms reflect platform code, and which identify expressions lost in retail optimization? Can the six rows with no counted source gain a direct address or indirect caller witness? A zero records the limits of these joins. It is not proof that no evidence exists.

## Read-only checks from repository root

```powershell
Get-Content build/objcert1/verify-published.log -First 7
Get-FileHash config/functions.json,recovery.json,build/proof1/after.json,research/demo2/trials.csv
Import-Csv research/evidence1/matrix.csv | Group-Object section,sources | Select-Object Name,Count
Import-Csv research/evidence1/plan.csv | Select-Object -First 40 rank,va,source_identifier,priority,apply_first
```

