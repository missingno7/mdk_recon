# Integration 9 | MVE decoder

**Published 77 STRICT entries and 16,542 bytes in one batch.** The primary ledger now covers 1,008 STRICT functions and 357,340 bytes across 109 TUs. All 108 prior TU records and all pre-existing symbol records compare equal to the baseline. No commit was made. [D30](D30.md) is proposed for supervisor review. The references to D30 in the review file identify this proposal. No decision text was installed in docs.

## Verified results

| Primary gate | Before | After |
|---|---:|---:|
| STRICT functions / bytes | 931 / 340,798 | 1,008 / 357,340 |
| Assembly STRICT | 12 / 3,363 | 89 / 19,905 |
| Closed | 265 / 38,197 | 302 / 39,686 |
| Pending-binding | 666 / 302,601 | 706 / 317,654 |
| RELOC_NORMALIZED functions | 10 | 10 |
| Held-boundary functions / bytes | 31 / 3,573 | 31 / 3,573 |

[Summary and final hashes](summary.json) | [Before](before-verify.log) | [After](after-verify.log) | [Batch](batch.json) | [Full fresh comparison](replay.json)

| Decoder extents | Count | Bytes | External fields |
|---|---:|---:|---:|
| STRICT closed | 37 | 1,489 | 0 |
| STRICT pending-binding | 40 | 15,053 | 259 |
| DIFF | 8 | 9,324 | 24 |

[Per-entry proof](proof.csv) covers all 85 entries. [Differences](diff.csv) lists every differing instruction. Cases 7, 8, 9 and A in both eight-bit drivers differ at 16 CMP AL,AH instructions, 32 bytes total. The primary has 3A C4 and ML emits 38 E0. The source retains the mnemonics. The complete TU remains unequal. The two extra PUBLICs are unplaced three-byte gap sentinels. The raw comparison reports each as DIFF for lacking an inventory start. Neither is a function or a claim.

## Assembly and inventory

Run `python -B tools/build_masm611d.py` from the root with the pinned C:/tools media and DOSBox-X. The script checks the hashes in INPUTS, expands ML.EX$ and ML.ER$ with DECOMP on scratch copies, checks the unpatched pair, unpacks only PATCH.EXE, PATCH.RTD and PATCH.RTP from the Microsoft self-extracting ZIP and runs PATCH against the copies. It checks both outputs against config/toolchain.json. A second build checked the identical installed pair. [Rebuild log](rebuild.log) records all input, intermediate and output SHA-256 values.

- `extracted/masm_patches/dl/ML611D.EXE` SHA-256 `113a225465971a28f8c0fe1fbecd9ef4df937cdceb9b856d0007ee206241bd22`
- `extracted/toolchain/masm-6.11d/BIN/ML.EXE` SHA-256 `33455c7e38348ffda7b73eb66b818f0c00e5d8d52f08eae665616e3a5c9c9b8b`
- `BIN/ML.ERR` SHA-256 `6d8ca8b5e41c601531639814bf8fa3b6c7db289c83bcfeee5c9fdab79905431f`

Only src/asm/mve_decode.asm defaults to masm611d. tools/asm.py checks the pinned pair and /c /Cp, runs ML in an isolated directory and consumes its OMF. TASM32 stays the general default. ML accepts ALIGN 4 and data-segment DD OFFSET FLAT references, rejects inline CODE data and uses no listing exception. Proof.test_masm611d exercises case preservation, alignment, comparison encoding, relocation production, option drift, both hash pins and forbidden source forms.

Used the ML dialect source candidates/asm02/mve_decode_ml.asm. [Stage script](stage.py) compared fresh candidate and named builds for identical segments including coverage, FIXUPP records, external order and public offsets after [renaming](names.json). Expected bytes come from the pinned MDKD3D image. No original executable was run. The profile reproduces only the accepted extents. Q12 remains open.

[Boundary analysis](review.py) and [85 rows](boundaries.csv) give the evidence for the three split drivers, continuations, 48 handlers, two copy families and other entries detailed in D30. The review verifies 9,436 decoded instructions and 456 direct edges. The three Ghidra conflict lists retain 30, 29 and 21 starts respectively. All [84 alignment sequences](alignment.csv) match, totaling 173 bytes. Of these, 75 have explicit owned padding spans totaling 152 bytes, seven lie within code spans and two lie in the unowned gaps. Each gap is C3 8B C0. They remain unknown in the inventory.

The first framing check failed at 004885cd. Inspection showed register saves and restores around the row table initializer, with an exact listing range and three direct calls. The check now verifies that form separately. Eight starts have no recorded direct or relocated ingress, including the two copy roots. Their structural evidence supports extent comparison. Runtime reachability remains open.

The generator now checks the entire ordered sequence of owned code and padding, exact review endpoints and exact Ghidra conflicts before changing eligibility. Tests reject stale padding and conflict lists. The optional scratch proposal test checks a stable boundary, while the installed inventory test checks eligibility against the full review file. [Install guard](install.py) required the regenerated map to equal the baseline with only the 85 eligibility and classification changes and corresponding code-span classifications. No boundaries, padding, owners or function counts changed. [Repin](repin.json) replayed 931 STRICT on 108 TUs. The only ledger change at that step was the inventory hash.

## Relocation proof and Q8

[Fresh audit](audit.py) rebuilt the installed source without provisional placements. [Fields](fields.csv) records a one-to-one match between the 444 OMF fields and the primary HIGHLOW sites in CODE and _DATA, with each resolved target checked against the image. [Counts](audit.json) separate results by owner.

- CODE has 396 fields. Of these, 55 point into code, 58 into the data contribution and 283 to 25 external data addresses. All 283 targets agree including the 24 in DIFF extents.
- The full 6,464-byte _DATA interval [0049a100,0049ba40) is STRICT with 58 inbound sites and 48 relocated table cells. Its SHA-256 is `d8f10a9dd0ce7424721e74dc6556273900b6ac91e45ff9ff73e921bda7b7f0f0`. It receives no additional function credit. No excluded peers, provisional addresses or data_map overrides were needed.
- The eight unmatched labels have confirmed **addresses**. Each is defined by a specific nibble and table. The unique primary HIGHLOW cell selects its inventory start, and both [siblings](siblings.json) select the same offset relative to their decoder. [Removing each address](removed_handlers.csv) in memory individually demoted the table proof to RELOC_NORMALIZED with precisely the corresponding missing cell. No body was accepted on placement evidence.
- The 25 external identities remain hypotheses with site witnesses from STRICT claims through the normal imply path. [External checks](externals.csv) list the witnesses and counts. Removing each binding in memory exposed exactly its sites. Moving each by four bytes produced DIFF in every affected extent. The 25 targets are distinct in all three images. Both siblings preserve the ordinary bytes and relocated site pattern throughout code and tables. Secondary images only corroborate the primary proof.
- [Movie references](movie.csv) checks 15 relative calls to 11 decoder entries and 74 HIGHLOW fields across the Q8 interval in all three images. These include 68 references to 23 shared external addresses, three start/end references and three references to the default palette callback slot at 00499efc, which points to 0048de71. [Call windows](calls.txt) show caller cleanup. The 12 reconstructed cdecl spellings were registered as labels before promotion. The interval endpoints are diagnostic aliases only.
- An initial assumption of complete Q8 ownership failed. References 00485ed9 and 00485ee4 are in the unowned interval [00485ed0,00485f10). They prove addresses only. The existing D28 mve_vga at 00485e40 remains the sole accepted entry within Q8. No MSVC bodies or COFF profile were promoted.

## Supported interpretations and open questions

The 256 signed words at 00499cd0 have three decoder references and matching sibling contents. The word lookup based at 0059a6b4 has four references and an eight-bit index. These support the DPCM delta and pixel translation labels respectively. Neither address has an outside HIGHLOW reference. Data names, sizes inferred from access patterns, case meanings and cdecl spellings are reconstructed. Independent object ownership and historical names remain unknown.

The movie01 draft calls 0059a8d0 a bank shift. The primary stores argument eight there at 00485cda and checks and calls through that slot in the decoder. Argument nine goes to 0059a248 at 00485d08. The installed hypothesis uses _movie_bank_callback for 0059a8d0. Revisit the draft signature and callback convention during Q8 work. The MSVC draft is unchanged.

**Speculation.** An older serviced ML could combine the primary comparison encoding and alignment behavior. Q12 and candidates/asm02/masm_versions.json document prior unsuccessful variants. This round establishes no historical version. Review D30, then test 6.00a/b or 6.10/a if authenticated media become available. Keep all eight DIFF entries excluded pending exact proof.

## Commands and checks

Commands ran from the repository root with Python -B and scratch under build/integ9. The publication inputs are historical records, guarded against a stale baseline. Recheck the current state with audit.py, movie.py and post.py instead of replaying the writes.

1. `python -B build/integ9/checks.py before` recorded the initial gate, symbol, inventory and status results. The baseline suite passed 48 tests.
2. `python -B tools/build_masm611d.py`, `python -B build/integ9/review.py`, copy reviews.json to config/asm_reviewed.json, `python -B tools/funcmap.py`, then `python -B build/integ9/install.py` and `python -B tools/promote.py --repin-inventory --publish`.
3. `python -B build/integ9/calls.py` and `python -B build/integ9/stage.py` produced [dry results](dry.json) and the [guarded identity changes](amend.json). [Publication script](publish.py) installed the source, used `python -B tools/symbols.py amend build/integ9/amend.json --apply`, and ran `python -B tools/promote.py --batch build/integ9/manifest.json --publish` once with [77 requested entries](manifest.json).
4. `python -B build/integ9/post.py` ran all [six checks](after-checks.json) with separate scratch paths. [test_gate.py](after-test_gate.log) passed 49/49. [verify.py](after-verify.log), [symbols.py check](after-symbols.log), [funcmap.py --check](after-funcmap.log), [status.py](after-status.json) and [readme.py](after-readme.log) exited zero. Status reports the unchanged game C subset of 919 STRICT. README now shows 68.2% by original-code bytes and omits the empty candidate row.
5. `python -B build/integ9/audit.py`, `python -B build/integ9/movie.py`, `python -B build/integ9/summary.py` and `git -c core.whitespace=cr-at-eol diff --check` passed. No background job remains.

Plain git diff --check reports the carriage returns on changed lines in CRLF files. Comparing the working files with HEAD confirmed that config/toolchain.json, tools/cc.py, tools/funcmap.py and tools/test_gate.py use CRLF throughout in both versions. Preserved those line endings. With cr-at-eol the check passes.
