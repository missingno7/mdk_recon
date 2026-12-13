# D33 symbol integration and Q10

## Evidence and decisions

The join by PC VA contains 889 targets. See audit.csv for every decision and both source grades. An original spelling is attested on a port. Transferring that spelling to a PC VA remains a supported inference. Byte equality does not prove a historical PC spelling.

| Decision | Functions | Globals | Basis |
|---|---:|---:|---|
| original | 643 | 0 | High Mac pair, including all 124 high PS1 functions |
| original | 7 | 0 | Medium Mac with additional PS1 evidence |
| original | 0 | 35 | High PS1 global reference sets, names already in DB |
| original-candidate | 142 | 45 | Medium without sufficient corroboration |
| Withheld | 12 | 5 | Low alone |

The Mac high set has 312 Mac-only rows, 327 equal PS1 base names and four variants. I chose Mac names for the four variants using research/mac/REPORT.md and the PC source. DISTANCESQ describes the squared distance between the other two distance helpers. check_passwords matches the password strings and pickup calls. tpush_alien fits the PC floating-point signature. tmove_damp matches the existing definition and control diagnostics. The PS1 alternatives are mickDISTANCE, PauseCode, xtpush_alien and tmove_damp1 respectively. The two high/high differences have no proof of which spelling retail Windows used.

For medium pairs I required a separate port spelling and structural support that survived removing explicit alignment anchors. The seven PS1 low rows add creator callback references or ordered caller sites to the Mac evidence. See research/mac/withheld.csv and research/crosswalk/names.csv at the listed VAs. The control still shares TU grouping. It is a sensitivity check, not a third witness. CHUNK_DrawBlit at 00407048 disappeared without the anchors and stays a candidate. The duplicated get_inter and conflicting fall at 005208b0 are not alternate active bindings. The latter uses data_005208b0 as a placeholder.

## Source and DB

Of 685 original names, 405 retained their DB spelling, 266 replaced DB labels and 14 were added. The 266 changes cover 240 matched, 20 hypothesis, four label, one confirmed and one original-candidate record. Four additional source-only names changed, giving 270 old spellings preserved as aliases in renames.json. Of 329 historical conflicts in research/mac/conflicts.csv, 253 received original spellings, 70 remain candidates and six are low. The live catalog supersedes that snapshot. All 35 high globals already used the proposed names.

The evidence1 unmatched audit has 121 named source bodies. Of 22 spelling differences, 13 high names changed, including keyboard_menu to optkey_action. Seven medium and two low remain unadopted. The removed mac_names.h had 77 mappings at the start of this pass. Another 23 local macros became redundant. All changed C files retain their line counts. tr_alcmd.h lost 12 lines. The gate checks the dependent TU.

Mac mangling gives parameter types without variable names. For 409 prototypes across 281 functions I copied parameter names from PC definitions where their types agree with the Mac signature (applied_prototypes.json). The two traversal sound declarations now use the typed owner, position and matrix pointers and s3d return from 3d_sound.c. PC-specific representations such as SAVE_RecordGame's filename and typed sprite and wave pointers remain. No Mac-only filesystem type was introduced.

The stock symbols.py amend CLI rejects matched identities and active external changes. pass.py calls symbols.amend on a separate D6 spelling catalog (amend.json), then joins the results by unchanged VA and kind to the original bindings. It uses name_class for provenance and preserves the gate's binding status independently. A different medium spelling lives under name_candidate. A new original without a binding uses inactive label status. The driver translates ledger publics and witness names, refreshes hashes from actual inputs, runs gate.verify and publishes via symbols.publish_pair under promote.writer after a baseline check. Neither the verifier nor inventory was edited. This is a one-time migration against the saved pre-pass inputs.

## Negative results

The initial replay failed on unchanged MSVC movie code. Adding six parameter names in mdk.h alongside the two function renames gave _movie_configure_video 429 bytes against 430 in five targeted builds. Removing only those parameter names restored the accepted extent in five builds (python build/names1/movie.py). The shared header still changes the preprocessed hash. The specific compiler mechanism was not established.

## Verified results

Run from the repository root. The scratch scripts are a record of the migration, not idempotent commands for the published state. The final source includes cleanup.py and a manual rollback of the six mdk.h parameter edits, retaining show_error and gf_text_find. The final prototype list excludes those edits.

- `python build/names1/post.py` verified 2,339 symbols, all 270 aliases and 77 former header mappings. All prior VAs and kinds survived. The accepted records, peers, data obligations, inventory hash and certificates agree with the snapshot after external name translation. Source hashes changed for 71 accepted TUs and preprocessed hashes for 100. There are 63 direct original-candidate classifications and 124 proposals under name_candidate. The 17 low-only proposals are in audit.csv.
- `python build/names1/checks.py` exited 0. It ran the six commands below. The corresponding logs and status.json are in this directory.
- `python tools/test_gate.py` passed 63 tests.
- `python tools/verify.py` replayed 112 TUs with 1,062 STRICT functions covering 363,125 bytes, including 89 assembly functions. All 12 OBJECT_STRICT and the one SEGMENT_STRICT (CONST2) passed. Seven RELOC_NORMALIZED remain separate. No EQUIVALENT or UNRESOLVED work counted as matched.
- `python tools/symbols.py check` accepted 2,339 records. Its totals describe binding status, including 1,062 matched entries.
- `python tools/funcmap.py --check` passed with 1,877 inventory entries.
- `python tools/status.py` and `python tools/readme.py` succeeded. The latter reported 69.3% STRICT.
- `git -c core.whitespace=cr-at-eol diff --check` passed. The source diff covers 103 modified files and the retired header.

## Open questions and next steps

The four port variants still need a Windows symbol or diagnostic to establish the exact historical spelling. Seek independent call sites or address references for the 187 medium candidates before promoting further names. For the shared header, isolate the MSVC code generation difference in a separate experiment before attempting those six parameter edits again. No cause is assumed.
