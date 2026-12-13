# Movie03 matching report

Partial. Three new STRICT functions totaling 680 bytes in a dry run. Against movie02 this projects 47/63 and 3962/7584 bytes. No publication, inventory edits or commits. The only proposed replacement is candidates/movie03/mve_player.c. Both adjacent headers are byte-identical copies for the build.

## Reproduction and proof

Run from the repository root with Python 3 and -B.

* python -B build/movie03/publish_dry.py compiled the whole replacement through gate.compile_checked with msvc42, staged three claims via promote.prepare and ran gate.verify. The player retained all 32 earlier claims and reached 35 STRICT. Full replay returned 1068 STRICT. The baseline comparison passed. dryrun.json records hashes, proposed TU and three catalog upgrades. player.receipt.json gives individual fixups and dependencies. No new data placements were requested.
* python -B build/movie03/audit.py reproduces summary.csv, dispatch_review.c and local_fixups.json. audit.log captures the comparison. The score adds unequal ordinary bytes, absolute site symmetric difference and absolute length difference. It ignores target fields and cannot prove a match. The script checks agreement with the actual dry-run additions. For rmstepmovie it uses a separate 1580-byte diagnostic window. The gate uses the existing inventory.
* python -B build/movie03/review.py produces boundaries.csv and tables.json. D36.md covers all twelve holds, two dispatch tails and four gaps with a proposed inventory diff. No credit for those changes.
* python -B build/movie03/check.py 5d70 67e0 6c60 71e0 7390 shows baseline differences. Diagnostics use MSVC 4.2 /nologo /c /O2 /Ob0 /G4 /Gy. No evidence justified separate object flags. No executable was run from assets.

## Accepted by the dry run

* 004867e0 movie_configure_timer, 79 bytes, pending-binding. The original one-byte difference disappears in the full TU.
* 004871e0 movie_present, 319 bytes, pending-binding. Using movie_display_mode directly removes the extra divisor local.
* 00487390 movie_build_gradient, 282 bytes, closed. The baseline emitted 278.

tri.py case 56 preserves one source layout for all three. MovieResult names follow the error strings indexed by 2 minus code. MovieSurfaceFormat names describe the descriptor values and RGB masks already used by the video setup. These names are reconstructed. Experiments in gp.jsonl and tri.jsonl show code generation changing with declaration context across functions. A compiler allocation effect is plausible. This does not establish historical declaration order or require combining overlapping source cuts.

## Unresolved work and negative results

* 00485d70 movie_program_vga. Baseline 195 bytes with 54 differences. near.py case 201 uses CRTC indices and decrements vDisplay before computing blankStart. near.c reaches 195 with four differing immediates at +37, +3a, +4a and +4d hex. The two display overflow extractions trade places. Permuting terms, regrouping, alternate masks and named bit temporaries failed to close it (vga.py, vgroup, vexpr, vmore, vbits and locals logs). Next test shifts from a shared high byte.
* 004861b0 rmstepmovie. The publication candidate emits 1552 against canonical 1508. dispatch.py case 0 separately reloads palette words across calls, masks the legacy audio size from the 32-bit read, shares the end result exit and separates the two resolution failures. It reaches 1580 including the table. The remaining +270 hex CMP reversal survived operand swaps, locals, unsigned comparisons, enum and opcode changes (dispatch.log, findstep.jsonl and mode.py). Keep this draft separate until D36 review. Check mode storage type and revalidate every peer after integration.
* 004869d0 movie_sync_audio. Trial 674 versus 645 expected, up from 672 baseline. Ring interval and explicit drop tests in shape.py failed. Compare oracle.txt with step7.py output, especially the repeated GetStatus path, wrap branches and margin lifetime. Next reconstruct the loop around the status refresh.
* 00486c60 movie_wait_for_clock. Correct 53-byte length. EDX replaces ECX in the period load and deadline update at +27 and +30 hex. clockprobe.py tested 256 loop, signedness and local variants without success. Recheck after audio changes.

The four remain UNRESOLVED. The experimental VGA and dispatch drafts are only diagnostic. No behavioral equivalence or relocation-normalized claim is inferred. Review D36 separately and replay the candidate against the current ledger before promotion.
