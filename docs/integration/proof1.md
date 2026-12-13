# Proof closure, 2026-12-13

## Verified results

The starting ledger and tracked README agreed on 271 closed and 697 pending in the game group. The supplied 265 and 698 do not reproduce on this checkout. Both snapshots use gate.verify and progress.metrics, including MVE C in game. Counts below are functions / bytes.

| Scope and class | Before | After |
|---|---:|---:|
| All STRICT | 1057 / 362082 | 1060 / 362517 |
| All closed | 315 / 41155 | 429 / 72369 |
| All pending-binding | 742 / 320927 | 631 / 290148 |
| Game STRICT | 968 / 342177 | 971 / 342612 |
| Game closed | 271 / 38341 | 365 / 60663 |
| Game pending-binding | 697 / 303836 | 606 / 281949 |
| Assembly closed | 44 / 2814 | 64 / 11706 |
| Assembly pending-binding | 45 / 17091 | 25 / 8199 |
| RELOC_NORMALIZED | 10 / 3711 | 7 / 3276 |

No old STRICT extent lost, renamed or resized. No closed function regressed. Of 112 old pending functions now closed, 98 needed one identity and 14 needed two. Two new matches closed and one remains pending. Closure is the verifier's direct dependency classification. For example finish_movie_only_ now calls a matched public even though play_end_movie_ itself has pending references. See changes.csv and before.json / after.json.

## Census and evidence

bindings.csv and remaining.csv rank by immediate closures (unlock), then distinct dependent functions (total). The sole and functions columns include VAs and names. Each target counts once per function regardless of fixup count. Original evidence identifies the binding witness. Reason describes the missing independent proof at snapshot time. The census asserts exact coverage of catalog hypotheses and agreement with every pending flag. Initial 527 data and 128 function hypotheses fell to 491 and 124. Each CSV also lists 41 object BSS placements separately as kind BSS, with the owner as symbol. Their unlock values are counterfactual only under D15.

The reviewed batch in amend.json records addresses and evidence per edit. Of 40 existing hypotheses confirmed, 36 are data and four are code. Three more hypotheses became matched publics. Three entered the hypothesis set (direct_sound, show_movie_frame and rmstepmovie). No rule change, D32 proposal, inventory, source or verifier edit. No DWARF or name-only Mac inference. A closed function has no direct hypothesis dependency by definition. A matching call site alone was insufficient.

* place.py, placements.json and place.log compare entire replayed initialized contributions against locked DGROUP and check OMF public offsets. Seven named publics came from unique timer, state_scale, winkeys and d3d_init contributions. Three timing aliases follow the FrameTimer layout and stores at 0043a3ff, 0043a3dd and 0043a3e9. No overlapping allocation inferred.
* The unique readcfg contribution supplied 18 independent name and target pairs. evidence.py checks packed nine-byte records starting at 004913d0, both HIGHLOW fields and case-folded key equality. Repeated initialized buffers were insufficient by themselves.
* Twelve identities came from original code review, including the palette conversion loop, text glyph traversal, chunk processing, video stride arithmetic, save lifecycle and separate arena clears. See amend.json, refs.log and bodies.log. These are reviewed semantic identities. Original spelling and whole BSS contribution placement remain unproven. No object BSS dependency was waived.
* The sole DGROUP HIGHLOW to matched project_divide at 0046da10 is 004921f4. The selector writes five matched entries there, with indirect uses at 0046e2d2 and 0046e300. This independently confirms projection and supplies the missing origin for both xform3d matches. The prior distinct-offset attempt failed.
* The movie callback registration at 004778ac and stack arguments at 00477094..9a with plain returns support the D20 cdecl amendment. Claiming the callback itself failed at +0d. It remains a reviewed peer. play_end_movie_ now resolves exactly using this and the prior rmstepmovie ABI, with show_movie_frame, rmstepmovie, direct_sound and direct_draw still hypotheses.

## Remaining work in priority order

1. By immediately closable functions, investigate damp_loc (10 sole / 51 total), _IsTable (5 / 8), endlev (5 / 8), keys (4 / 10) and menu_palette (3 / 17). Seek independent initialization, table consumers and producer semantics before confirming. Shared references alone remain hypotheses. Among object BSS rows 3d_sound (19 / 20) and soundset (12 / 13) lead 122 sole dependencies across all such rows. These stay pending under current rules.
2. By normalized bytes, first find a second distinct cylinder CONST witness or confirmed origin (1264 B), then address draw_bsp_node_ (856 B). Repeated dampobjlist sites do not supply distinct offsets. See normalized.csv for all ten original outcomes. The radar target is CODE outside the specific D29 interval. No data exception applied.
3. DirectInput and DirectDraw account for four current normalized functions (876 B). The eight in integ8 are a separate full-map experiment. full.py reproduced both ambiguous _DATA rejections with the integ8 sources and maps. The additional four are _enumerate_draw_driver@16, joystick_available_, sample_mouse_ and shutdown_direct_input_. See ddraw-full.json and wininput-full.json. No credit for scratch variants.
   
   Bounded initialization search stopped after six variants each plus controls, well under a third of the lane. direct.py and *-trials.json record results. Partial and whole pixel-format clears, local pointer, scope and status changes left the DirectDraw field at 00474062 versus 00474065 with ECX/EDX reversed. DirectInput break paths with different result assignments and window operands missed the 484-byte extent (492 or 500 versus baseline 480). The original success edges at 0046ea64 and 0046eabe go to 0046eb27 and 0046eb61. sample_joystick_ still differs at +e4. Compare *got.txt and *want.txt. A different original error path or COM expression may explain scheduling, but that is speculation. Recover those edges and the GetPixelFormat argument order before retrying all-site inference.

## Commands and audit trail

Run from the root with PYTHONPATH=tools and MDK_SCRATCH=build/proof1. Scratch scripts and outputs are in build/proof1. Publication was a one-time transaction, not a command to rerun on the new base.

* python -B build/proof1/base.py before and after captured full replays. census.py before and census.py after produced the CSVs. audit.py checked retained claims and wrote changes.csv.
* trial.py and retry.py tested promotion in memory. publish.py checked the frozen baseline, ran python -B tools/symbols.py amend build/proof1/amend.json --apply then python -B tools/promote.py --batch build/proof1/manifest.json --publish with full replay. See apply.log, manifest.json and published.json.
* python -B build/proof1/final.py final ran the following tools. All exited zero (final-checks.json and final-* logs). test_gate.py passed 53/53. verify.py replayed 112 TUs, 1060 STRICT, 362517 bytes. symbols.py check returned 2306 entries including 615 hypotheses and 54 confirmed. funcmap.py --check verified inventory 1877. status.py returned 971 game STRICT and readme.py regenerated 69.2% original code.
* git -c core.whitespace=cr-at-eol diff --check -- config/symbols.json recovery.json README.md passed. No commits.
