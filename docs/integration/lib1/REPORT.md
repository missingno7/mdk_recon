# Watcom 11 runtime audit · 2026-12-13

**Partial, dry run only.** Of 309 D7 RELOC_NORMALIZED entries (38,245 B), 306 (37,983 B from 153 distinct members) have a selected owner and pass unmasked replay under the rules below. Of 1,561 distinct fixup fields in the 309 entries, 1,560 reproduce the primary, including three sites shared by indistinguishable alternatives. One game target lacks independent proof. No new STRICT entries or certificates were published.

The v1 ledger in `tools/symbols.py` has TUs and certificates. The function gate in `tools/gate.py` admits game C and reviewed assembly. There is no library entry collection. See [D37](D37.md) for proposed rules and [README preview](README.preview.md) and [status preview](status.preview.json) for separate reporting. No canonical inputs, tools or progress files were edited in this lane.

## Verified results

Run from the repository root with Python assertions enabled, in order.

1. `python build/lib1/game.py` verified 112 fresh game objects, saved the snapshot and closed starts in `game.json` and found no nonempty contributions to the five candidate segments or XI/YI markers.
2. `python build/lib1/audit.py` checked the same baseline before completing. See `audit.log`, `summary.json`, `inventory.json` (one row per entry), `pins.json`, `members/`, `fields.json`, `parts.json`, `alternatives.json`, `segments.json` and `controls.json`. Addresses in JSON are decimal VAs unless noted. Re-extraction checked the saved pin set and every emitted file.
3. `python build/lib1/checks.py` ran the six checks below. See `checks.json` and per-tool logs. It calls `readme.main()` with only its destination redirected to a scratch copy. `git diff --no-index --stat README.md build/lib1/README.md` showed no difference.
4. `python build/lib1/preview.py` added a dry-run section to separate copies and checked that removing the added status key restores the original JSON.

| Check under tools | Result |
|---|---|
| test_gate.py | 64 passed |
| verify.py --objcert | 112 TUs, 1,065 STRICT / 364,445 B, 7 RELOC_NORMALIZED, 761 closed, 304 pending |
| symbols.py check | 2,339 bindings, passed |
| funcmap.py --check | Passed, 1,877 inventory entries |
| status.py | Passed |
| readme.py | Passed, 69.5% |

Existing certificates remain 22 objects, one segment (CONST2) and one file-backed section (.idata, 3,584 B). The 109 import thunks stay separate.

## Extraction and replay evidence

* The scope is the requested wc110 CLIB3R, MATH387R and EMU387 profile. The inventory can name other variants. No uniqueness claim extends to other libraries. Archive hashes are checked against the toolchain configuration. 224 raw candidate and dependency members are pinned by archive, offset, length through MODEND and SHA-256. All 501 entries (46,629 B) have candidate coverage. The funcmap span count of 46,612 excludes 11 bytes of owned padding and six enterdb data-in-code bytes.
* `libscan` exact+sites hits supply candidate CODE intervals. Filter by primary import and external PUBLIC evidence, reject nested coincidences such as isprint in mbistrai, require disjoint placements and check the normalized PUBLIC boundaries. 190 selected CODE members plus linker dependencies give 207 link members. 281 placed nonempty contributions were checked. Across the inventory 459 eligible entries (45,568 B) replay with selected owners, including the 306 above. The 39 held entries (799 B) stay held.
* The explicit diagnostic link uses sorted extracted objects, ordinary archive dependencies and a small root supplying WinMain, matherr and a fltused reference. The second probe uses normal archive extraction. Neither fixes addresses. See `root.c`, `probe.c`, `run.map`, `probe.map`, `link.json` and `probe.json`. Re-evaluate fields in each link's coordinates. Diagnostic stubs supply no primary binding evidence.
* `fields.json` records 1,823 fields across selected contributions and dependencies, including 1,668 _TEXT, 70 _DATA, 72 DATA32, ten XI and three YI. The five alternatives have separate records. The verifier uses OMF offset32, target or DGROUP frames, local segments, local and global PUBLICs, named IAT entries and closed matherr. Add the OMF displacement and in-place addend and subtract the next VA for self-relative fields modulo 2^32. Compare the whole payload and HIGHLOW multiset with `objcert.extent`. For the one unresolved contribution check all other fields, unaffected bytes and sites. No masked comparison earns credit.
* `parts.json` witnesses give inferred base, consuming member and site. Require agreement with CODE placements and all other data consumers. For singly referenced CONST and _DATA contributions, remove the placement and require one reinsertion in the anchored run given the other placements, CODE subsequence, minimal alignment, zero fill and known pure payloads. This constrains the equal itoa/lltoa/ltoa buffers. BSS targets have multiple distinct field witnesses, zero-backed section bounds and no payload or relocations.
* All nine in-memory controls failed as intended. A changed byte in each segment, a missing HIGHLOW in each relocated segment and a wrong chipa32 callback base were rejected.

## Selection evidence and limits

The five explicit tie choices use incoming strdup from mainwnt at 0x47bb44, mbsupr from mbcicmp at 0x47ef96, the PE entry cstrtwwt calling __WinMain in the ANSI startup member, mbislead referencing ___MBCSIsTable at 0x59a114 with the XI initializer, and noefgfmt at 0x4815c8 with two incoming _DATA pointers and a distinct CONST at 0x4999c8. These are supported selections. Repeated sites can come from the same TU. The reinsertion test holds other placements fixed. Neither test establishes global uniqueness across all possible archive selections. Full D27a BSS boundaries remain open. The dry counts measure successful replay under those assumptions.

| D7 start | B | Outstanding evidence |
|---|---:|---|
| 0x4793e0 | 5 | _istrcmp, _istricm and _istrico all jump to stricmp_ at 0x47afbc |
| 0x4793f3 | 87 | atoi and atol both reference __IsTable twice |
| 0x47c2e6 | 170 | wmainwnt call field 0x47c380 decodes to 0x40272c, lacking a confirmed _WinMain@16 binding |

The first two need independent caller symbol records. Existing hypotheses cannot choose the spelling. MDK_Main is an original-candidate only (Q1 and `docs/attempts.jsonl` lines 274–277). A matching caller displacement cannot establish that identity.

A separate supported attribution is math387r/__mtherr at 0x48420e. Its five bytes fit between fstatus and iobaddr, the pointer at 0x492e00 selects it and it jumps to closed matherr_ at 0x402ab8. It falls outside D7 runtime classification. Review separately without changing this inventory.

## D32 assessment

Half-open intervals below reproduce the primary. `segments.json` lists hashes, ordered owners, sites and both observed layouts. No new scope has the required review in `objcert.reviewed`.

| Segment | VA interval | B / sites | Assessment |
|---|---|---:|---|
| BEGTEXT | 401000–401007 | 7 / 0 | segdefns at AUTO start, ___begtext at 401003, both links pass check_run |
| _NULL | 490000–490004 | 4 / 0 | segdefns at DGROUP start, both links pass check_run |
| XI | 499be8–499c24 | 60 / 10 | Same owners, archive order differs. Slot assignment uses observed callbacks and needs independent order proof |
| YI | 499c24–499c36 | 18 / 3 | Archive order agrees, explicit order differs. Review relocated slices and order |
| DATA32 | 49ba40–49bcf4 | 692 / 72 | chipa32 408 B then chipd32 284 B, 24 incoming fields, both orders agree. End inferred from sizes without a closing marker |

XI/YI bounds agree with initrtns marker consumers, certified CONST2 end and six-byte record counts. An earlier root without fltused gave only 54 XI bytes. A console root gave 60 with argcv replacing chipbug. Size alone cannot select owners. The trailing 268 DGROUP zeros after DATA32 remain outside the claim. _TEXT has a verified zero at 0x4814a5 between cinit and efgfmt beyond minimal alignment, with no established owner. _BSS has a gap at 0x59999c–0x5999a0. Stack placement and complete game CONST and _DATA coverage remain open.

**Next review** should start with the two relocation-free segdefns slices. Then establish independent startup and alias bindings, recover archive extraction order from game references and review relocated segment rules. The diagnostic links demonstrate reproducibility under the tested inputs. Historical extraction order remains unknown.
