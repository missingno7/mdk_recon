# Log for ai_decomp

Findings after `ai_decomp_2026-12-16.md`, newest last. One entry each: what, evidence, where, how far it carries.

## 2026-12-16
- **Throw the old draft away before slot work.** Old drafts carry invented variables from earlier searches. Two projects saw the same on one function each: tpath_alien_ here (18 to 12, not exact) and setBossReachingSpeeds in
  rayman_recon (exact after 2,909 versions of a plain template with about 18 named alternatives, after 272 traced forms of the old draft had failed) [R]. Two cases, so a lead and not a rule.
- **Trap in counting wrong homes** [R]: an edit that merges two variables can lower the count although the original has two homes. rayman_recon adds a penalty when one home of ours stands for two. Not used here yet.
- **Always compile what a model predicts** and print both numbers. See the bug note in the main file, section 5.
- write_palette_ (408 B): a plain template gives every instruction when the byte goes through a variable (`channel = *source++; entry->rgbRed = channel; component = channel + level;`). 2,573 structures, 738 with the right
  instructions, all stop at 6 wrong homes. They have one cause: the spill of the argument `entries[i].peBlue` gets the first home in the original and the last in ours. 24 prototypes of `pack_color` change nothing.
  The original seems to create this temporary in a later pass. Template: `research/round16/write_palette_template.txt`.
- **Tools changed after 48fb2c4; do not export older copies.** `tools/forms.py` is a new engine, `tools/bsearch.py` has repaired scoring, turns, merge and inverse edits, `tools/bsearch_undo.py`, `tools/test_forms.py` and `tools/test_bsearch.py`
  are new. Section 5 and the torus rows of the main file describe the old versions: the 12x8 torus and "29 of 45" are superseded by the next entries.
- **Population size** (27 planted cases, 16 workers in flight): 4x4 with neighbours 25 solved, 8x6 24, 12x8 22, one cell 21, 48 cells alone 12. With one batch at a time one cell is as good and needs a third of the versions. 256x16 needed 5 and
  87 times the versions of one cell on two cases and failed on a third. Shape is worth a few points at most, here and in Dorronsoro et al. 2004. Growing restarts gave nothing. Carries over where single right steps show in the score.
- **Crossover earns its place** (25 against 19 solved, p = 0.002), so does counting causes in the fitness (p = 0.016 and 0.031). Mutation rates hardly matter.
- **If the answer is in the template, it is found in some thousand versions.** A function that stays open after 50,000 lacks an alternative. Search settings do not help it.
- **False summits are the main danger of a byte score** [both projects]: writing through an unset pointer, one variable for two. Check for both, and check a draft's behaviour before searching on it.
- **Test a search by its parts, with planted bugs.** 19 bugs were planted in the template search, for example a lost mutation or a parent that is ignored. The tests of single parts catch all 19; the bugs that hid in the old version for days were found this way, not by looking at results.
- **Keep the best draft of each function findable.** Six open functions were being searched from a worse draft than we had. Renaming globals breaks stored drafts; rename them too or store the body only.
- **A template can hide that a choice never compiles.** Count the versions that fail per choice, and refuse misplaced markers. One of our negative results rested on structures that were never compiled (write_palette_; repeated, it stands).
- **Batches in flight belong to the test of a search.** Our old tool kept 16 batches of 240 in flight, so it learned almost nothing in its first 4,000 versions. A test with one batch at a time did not show it.
- edit_key() in `tools/bsearch.py` (skip edits that failed twice elsewhere) is not measured here. rayman_recon solved 12 of 60 before and 9 of 60 after its change, p = 0.38. Measure it before sharing it.
- **A mechanical exact version is a measuring instrument, even when it may not be published.** parse_command_line_ was reduced by hand to one cause in two small batches (research/round17/parse_command_line.md). Test parts of the hit in a grid; the
  automatic reduction left useless pieces in.
- **Compute the declaration order for every version with the right instructions, not for the best one.** camera_check_walls_ became exact this way after weeks of being "one stack home away" (research/stackslots/reorder.py). The number of wrong homes
  of a version says little about how many remain after reordering.
- **`tools/missing.py`: what did no version ever produce?** For 20 of 25 open functions the answer is nothing; then the useful output is which instructions were never right together, and the pair of versions that complete each other. Tests:
  `tools/test_missing.py`. Carries over as it is where versions are scored instruction by instruction.
- **After an exact hit: remove the oddities one by one and compute the order again after each** (research/stackslots/plain.py). Removing a temporary moves other homes, so a plain version looks far away until its order is computed. tpath_alien_
  became plain in 8 steps.
- Pool.terminate() in Python 3.11 on Windows can raise ValueError (concurrent send_bytes) and skip the code after it. Save results first, or catch it.
- **Template of natural forms + computed order for every structure (`scopes.py`) solved profile_display_ in 3 seconds** (216 structures). The ordinary search needed minutes and 356,523 versions, and gave an unusable form. Order of work that paid off:
  correct program first, ordinary search to learn which parts matter, then a natural template where every structure is judged with its best declaration order.
- **Reducing a mechanical hit one edit at a time can fail completely although a natural version exists** (14 of 14 edits "needed"). Search natural forms together before giving up.
- A wrong program can hold the best score for weeks (25 against 413 for the correct one). Check that a draft is the right program before searching from it.
- (Fixed in ai_decomp cb987a0. Point 2 was a wrong diagnosis, see the next entry.) **Feedback on matchkit 74c41c6, measured on MDK with Watcom 11.0** (details: docs/decisions.md, 2026-12-17). (1) `#line N "zv00000.c"` changes `__FILE__`, so every function that uses it is refused: 3 of the 4 refusals looked at were not real,
  this is one. Keep the real file name, and find the failing copy by its line number. (2) Add a third layout: copies behind the end of the source, each in its own segment. For profile_display_ in src/main/timer.c it is the only one that agrees
  (before the function: 597 instead of 585 bytes). (3) `layout` crashes with AttributeError on a file with a function that is not public. (4) One byte of filler behind draw_sniper_bullets_ is reported as a target that cannot match.
  With (2) it solved profile_display_ as fast as our engine, seeds 1 to 4.
- A function whose copies agree in none of the usual places can agree in another: animate_alien_model_ only before the function and in `_TEXT`.
- `rank.py` and `rounds.py` in research/stackslots: which register priority would allow the original stack homes, and which edits change the number of allocation rounds. They say what to look for when `order.py` leaves one or two homes.
- **A wrong register can come from `c ? a : b`.** The conditional expression makes one more temporary than `if`/`else`, and the variable gets a lower priority. In gf_text_bigleft_zoom_ `reginv.py` showed `row` 20 points short; `if`/`else` gave all registers of the loop.
- **Equal text can compile to other code in another place of a batch** (Watcom 11.0, 1 to 8 of 60 copies for some functions). Test a layout with ten copies and a majority, not with two. `research/stackslots/poscheck.py`.
- **When a mechanical edit helps, ask the allocator what it changed, then look for a natural form with the same effect.** gf_text_bigleft_zoom_: a useless copy of `y` helped only because it put some name into EBX early. A float argument in third place does that naturally.
  Tools: `reginv.py` (ranking, field `given`), `insert_name.py`. Forbid the shortcut in the search (`--forbid cast`) to see other routes.
- **The place of a load in the code is not its place in the source.** Put every order of independent statements into the template, also those that contradict the code.
- **Stacking edits that leave the code equal did not move any of ten stalled drafts** (`research/stackslots/ties.py`, up to 820,000 sets each). A stalled draft is usually wrong in its structure, not unlucky in a tie. The same tool shows quickly which places of a function control a pair of registers.
- **Check that the best draft is a valid program before you search from it.** The stored draft of set_palette_range_ read unset variables, and searches started from it. A plain version written from the code scored worse in bytes (374 against 206) and better in instructions.
- **Inconsistent spelling in copied blocks is a sign of a false summit.** Force one form for all copies in the template and compare what is left.
- Let a script take the list of open functions from the ledger, never from a saved list, and match by address, not by name.

## 2026-12-17, audit of the open drafts (21 to 16 open in one day, four more exact in scratch)
- **Let a worker derive the program from the original code before it sees the draft.** Method: docs/briefs/audit21.md. Three of 17 drafts were wrong programs, most others had tricks. Five functions became exact within hours after weeks of searching from the drafts.
- **Compare the instruction shapes of open functions with all accepted ones** (research/inasm/d49/asmscan.py). Instructions that no accepted function has show inline assembly: the frame pointer used as a data pointer, counters at [esp], FNSTCW. No C search can succeed there. Run this before any search.
- **Masked relocations hide a wrong global in a draft.** Check the names.
- **Holes in the stack frame** tell the number and the size of variables that never reach memory (research/stackslots/homes.py).
- **One variable with two roles** and **the scope of each single variable** belong into every template. Each solved one function that had been one step away for weeks.
- **Split live ranges create extra names whose order follows the declarations** (research/round18/split_orders). A model of the stack order needs them.
- **Sandboxed Codex workers on Windows cannot open multiprocessing pipes.** Give them a search server with a queue directory (research/round18/searchd.py).
- **Second round with the same workers:** 4 of 13 more functions exact in 50 minutes. Continue the sessions, do not start new ones, and give all of them what closed the first functions.
- **An exact function can make another function of the file vary from run to run** (Watcom reads stale heap memory, an added #include is enough). Compile every changed file 100 times before publication (tools/stable.py).
- **A data placement check found variables without an owner** as soon as the last open function before them was closed. `extern` in the file that owns a variable hides this. The order of such variables also tests invented names.
- **The place of a declaration can refute it.** New names in a shared header changed the order of another file's variables and the gate refused it. So the original did not declare them there (docs/decisions.md, D49).
- **Before you accept inline assembly, try to explain every register list.** Test no list, every other register, the compiler's own `_asm` statement and C spellings, and write down what stays a deduction.
- **Watcom 11.0 accepts `_asm { ... };` only with the semicolon.** Without it the next identifier is reported as undeclared.
- **The number of names decides ties** (unstable sort in the allocator). Search structures that keep the instructions and order each one separately (research/stackslots/formorder.py). It has not closed a function yet.
- **The place of a library module in the image tells who needed it first.** Link the candidate and compare the module order with the original. MDK: `_control87` comes late because only `signal` calls it, so event_loop did not. This supports inline assembly without looking at the function itself.

## 2026-12-18, completion campaign: blind fresh drafts on the open functions
- **A fresh blind draft closed a function that weeks of search from its draft had left 2 bytes short.** parse_command_line_ (92 B, many bodies before): GPT-6.3-astra at high effort, folder with the unit minus the body (`tools/blind.py make`), the original code and 30 counted tries. Exact at try 9, 1 min 45 s; the audit of its commands named only its own folder. The old draft modified `cmd` itself and reused one `char` for two roles; the exact body walks a separate cursor `p` with `p = end` in the `for` and declares `save` first. Start that closed it: fresh (C arm), worker, no search needed.
- `tools/blind.py` is the MDK layout of ai_decomp's `tools/probes/drafts.py` for open functions: the target is the oracle, not a compiled body. It removes macros that only the blanked body uses (an earlier draft wrote them), pads bodies of files that pass `__LINE__`, prints the calls, names and constants that differ, and `audit` reads Codex session files. Codex needs `-C FOLDER -- --add-dir REPO/build` so the worker's own directory is its folder and the compiler can still write its scratch.
- DirectX 3, not DX5: the DX3 SDK dinput.lib (1996-08-30; identical in 3.0 and 3.0a, archive.org directx3sdk/directx3asdk) supplies MDKD3D's mouse and keyboard data formats in every byte and relocation, and its dxguid.lib the six GUIDs. DX5 differs at seven mouse bytes (DIDFT_ANYINSTANCE). This is the independent exact mouse supplier research/held2 lacked for init_direct_input_ (research/dx3/REPORT.md). Admission is a binding-rule change and waits for the owner.
- D50 (approved) is staged but not published: completing timer.c and processor.c closes two intervals of the D39 BSS order walk and exposes data no source defines (256 B after timer's _BSS where strikePath lies, declared only extern in tr_alien.c; 8 unreferenced bytes before readcfg's). The walk refuses rather than drop the bindings, which is right. Data-ownership lane data1 is on both; D50 is saved in build/p4/d50/.
- Whole-image link (research/image2, tools/image.py): all 120 units link; .idata equal; 612 undefined names and 472 KB of unowned .bss dominate. Data ownership, not code, is the largest gap to a complete executable.
- Steering audit (research/inasm/audit, independent of earlier reports): D45 and D49-video register contracts have independent or conventional support (argument order partly match-only); D50's contracts are plausible. D49's `modify [edx]` on inasm_fldcw is match-only: no instruction writes EDX. An EAX getter/setter pair (getter ends with `mov eax,fp_control`, setter starts with `mov fp_control,eax`, no modify) reproduces all 1,548 bytes of event_loop_ and the ten winvideo functions in three clean replays, at the price of moving two C-capable moves into assembly. 125 C spellings without the clobber failed. Choice between the two is the owner's (pinned header).
- Two D45 source cautions from the audit: inasm_fistp's comment says round-to-nearest, but the observed setup selects truncation, so FISTP truncates there; cyl_coll.c:140,169 passes Plane3D* where Point3D* is declared (W1176). Neither changes bytes.
