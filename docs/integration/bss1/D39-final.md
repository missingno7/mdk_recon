# D39. First proof of an object's uninitialized contribution

Accepted and applied on 2026-12-13 for the pinned MDKD3D inventory. This decision covers per-consumer object BSS binding only.

## Applied result

| Scope | Before | After |
| --- | ---: | ---: |
| STRICT, game C and reviewed assembly | 1,077 / 374,673 B | 1,077 / 374,673 B |
| Closed | 771 / 165,946 B | 879 / 190,308 B |
| Pending-binding | 306 / 208,727 B | 198 / 184,365 B |
| C-only closed / pending in README and status | 676 / 304 | 784 / 196 |
| Pending with any object BSS | 189 | 68 |
| Pending with only object BSS | 157 | 49 |

D39 discharged **121 consumers in 17 of 41 recorded placements**. The aggregate rule passed 23 placements before consumer exclusion. Six of those had only self-evidence. None of the three unclaimed candidates passed. Of the 121 discharges, 102 use distinct PUBLIC starts and 19 use the reviewed full span. Of the same 121, 108 closed (24,362 B), and 13 still have hypothesis dependencies. The change includes 19 closures in `3d_sound` and 12 in `soundset`. Seven RELOC_NORMALIZED entries remain separate. D32, D34 and D37 coverage is unchanged.

## Decision

A binding to an object's `_BSS` may be discharged **for a particular STRICT consumer** if all the checks below succeed on one fresh replay. The claim is the base of the emitted contribution with its stated extent. It proves neither the original declarations nor completeness of that TU's unreferenced storage. It awards no bytes or new STRICT entries. Keep D15's initialized-content proof, D27a's replacement checks and D32's certification rules intact.

1. **Start from the protected ledger.** Rebuild the entire accepted set under its pinned profiles, re-establish existing claims, exact D15 records including exclusions, D32 protection and D37 archive placements. Require a claiming record with that exact segment, section, base and size. An inferred range in a nonclaiming function cannot establish ownership. Treat the record as a proposed base to falsify. A failed gate invalidates the run.
2. **Establish shape from the object.** Require a unique nonempty Intel OMF USE32 PUBLIC-combine `_BSS` of class BSS in DGROUP alone. Reject unsupported records, communal, weak or COMDAT resolution, payload, coverage or fixups in the contribution. Use the fresh SEGDEF size and decode its ACBP alignment (codes 1 through 5 mean 1, 2, 16, 256, 4 bytes). Require exact size and an aligned start. Do not round the size up. A packed last item can end between alignment boundaries.
3. **Bound it independently.** Require the whole half-open range in the primary PE's uninitialized `.bss` with zero file pointer. Cap it by the minimum of mapped extent, section raw size and SizeOfUninitializedData. Reject non-padding relocations touching it, even across a boundary. Reserve all recorded game ranges including rejected ones and every D37 runtime BSS range. Reject overlap, allow adjacency. A zero-filled file page or spare mapped tail is insufficient.
4. **Check order as a veto.** Take D34's frozen source order by first address (SHA-256 of `research/idata1/inputs.json` pinned in the implementation). Require agreement on contributors with the D32 adjusted TU partition. Keep `loading` and `streamer` in the reservation set but exclude both from placement credit and ordered anchors, per the existing inversions in `research/image1/REPORT.md`. Do not choose further exceptions by fitting addresses.

   Walk the remaining contributors in that order. From the preceding anchor's end, align and consume any intervening unplaced emitted sizes, then align for the next anchor. A base below this minimum fails both anchors. If both endpoints and all intervening inventory groups have full STRICT membership and there is no intervening unplaced or quarantined contribution, require equality. Otherwise record any excess as unexplained space. Missing TUs and partial TUs can contribute storage. Use this walk only as a veto. Excess space in an open interval neither supports nor defeats a placement. Claim no storage between contributions. Even complete code membership cannot establish complete data ownership.
5. **Reconcile every attributable field.** Retain all D15 constraints, including pointers in data and the existing rules for independently DIFF code. Independently enumerate direct fixups in accepted STRICT function bodies. Resolve local SEGDEF or own EXTDEF via object offsets. Count a foreign EXTDEF only for a unique nonlocal PUBLIC with confirmed global data identity and no reader-local shadow. An address inside the range alone supplies no identity. Neither a hypothesis nor a projected upgrade can establish that identity.

   Compute the offset from the fresh target PUBLIC start (zero for a segment target), encoded addend and applicable fixup displacement in 32-bit arithmetic. Require a supported absolute 32-bit FLAT field, exactly one HIGHLOW at that site, no overlapping fields and local site membership in the replayed record. Require an in-range offset and `oracle_u32(site) == base + offset`. Preserve the two existing audited indexed exceptions at 0042013e and 00431dbb as signed constraints only. One contradiction defeats the placement regardless of other readers. Never infer a symbol offset from the oracle.
6. **Withhold the consumer.** For positive evidence omit every field owned by the function being tested, including any span proof it provides. Its fields still veto disagreement. Only other already STRICT functions can witness, including byte-STRICT readers pending binding. Their independently located HIGHLOW words are observations. Their binding closure is never a premise. No fixed point, promotion of hypotheses, counting DIFF or RELOC_NORMALIZED, or borrowing data pointers or prefix bytes as positive evidence.

   Require either (a) two distinct witnessed PUBLIC starts in the fresh contribution, including offset zero, or (b) the audited full-span operation below plus an in-range reference from a different remaining reader. Local PUBDEFs count. For a segment target the computed offset must equal an actual PUBLIC start. For an EXTDEF it must equal that very symbol's start. Multiple sites at one offset or interior fields of one array do not suffice. There is no global pass bit reusable by all consumers.
7. **Limit the result.** Remove only the obligation to this TU's `segment:_BSS` at that base for a passing consumer. Retain every other unresolved binding. A consumer without sufficient evidence remains pending. Loss of any published discharge fails the gate, including loss for a consumer still pending on another dependency. Withdrawal requires a separate decision.

## Audited full-span operation

Only `src/main/3d_sound.c` at 00402b40 qualifies. Require the exact STRICT `SOUND_Init_` entry sequence through the call, including an offset-zero HIGHLOW operand at 00402b50 in EAX, EBX equal to the entire fresh SEGDEF size, EDX cleared, and a resolved direct call field at 00402b5c to D37 STRICT `clib3r/memset` at 004793c0. In this oracle the size is 0x1ed0. The intervening ECX load leaves the three arguments intact. The callee takes the count from EBX, replicates DL and uses the byte and dword store routines at 0047b6a0 and 0047b6d7. See `span.txt`. This binds both endpoints of [004d1b58,004d3a28). The initializer cannot use its own operation. New patterns require separate review.

## Rationale and limits

- A scalar and its neighbours can share alignment. Moving an aligned base by four survives the section check but fails the site equations. Truncating or extending a tail may preserve every use, so require the emitted size and independent bounds. A changed declaration with an unused suffix remains a limitation on historical inference.
- `draw_tri` has just one site. `mem` has 62 fields but one qualifying start. `cyl_coll` has starts at 20, 48 and 92 with an unwitnessed prefix. Requiring zero guards against a fabricated leading pad and a compensating base shift. `fall_3d` shows why four agreements cannot excuse two missing sites. `ddraw` shows why fitting many addresses does not create a claim.
- `optutil` alone supplies five starts. `cdcheck` loses all but one site for one reader. A TU-wide decision would let the owner of the only sufficient evidence certify itself. Conversely a complete buffer operation can cover a single-symbol TU without reinterpreting a struct's addends as different objects.
- The two inversions and unexplained gaps even between code-complete groups rule out treating the current order as a full linker map. Whole-segment proof would require independent logical boundaries, all owners including unclaimed, runtime and linker storage, a justified order, exact padding and range coverage, and the same absence of backing and fixups. D39 grants no SEGMENT_STRICT or section credit.

## Persistence and replay

Store `recovery.json`'s top-level `D39` map by eight-digit consumer VA. Each entry identifies the TU, public, source SHA-256, contribution base, size and alignment, proof method and a deterministic pair of supporting fields (reader, site, offset). The source hash is checked against the fresh build stamp along with the TU's other pinned inputs. The pair is an inspectable subset. Each run must still enumerate and test all applicable fields.

Run the shared gate on every verify, status and README generation. Apply D39 after D32 protection and D37 derivation with pre-D39 closure, so neither can bootstrap its own evidence. Recompute from the fresh objects and locked oracle without reading the saved map as input. Require exact agreement with every saved record and reject missing, extra or stale evidence. Only fresh proof changes a row's object BSS dependency to D39. Derive pending status from the remaining hypotheses. The dashboard calculates dependency groups and blocker totals from these same rows.

Promotion must re-prove every existing consumer at the same VA, TU and public. It may add consumers and replace evidence after successful replay. It cannot drop a consumer. The dedicated D39 batch requires the writer lock, a baseline checked before and after the replay and atomic ledger replacement with readback. Only the reviewed pre-D39 ledger hash permits first adoption. No symbol database write is required for this publication.

## Application evidence

The initial batch was `python -B tools/promote.py --batch build/bss1/batch.json --json --scratch build/p4`, followed by the same command with `--publish`. The dry and published results agree except for the publication flag. The published placement outcomes and newly closed VAs match the reviewed phase 1 run. Removing the D39 map in memory and serializing the rest reproduces the previous ledger hash. The symbol database is unchanged.

- Prior ledger SHA-256 `e27f49f86e9d831ba1263c16bde29852de34e29cbe442b47a05c99ae836dc409`
- Published ledger SHA-256 `ddcefde459f46e7b4d88f05d88e325235d0131fafa9ea4d9cfac5c6bff32cf4c`
- [Published batch](published.json), [dry run](phase2-dry.json), [cross-check](check_phase2.py), [per-reader outcomes](users.csv), [placement outcomes](placements.csv), [phase 1 investigation](REPORT.md)

The eligibility proof covers only the emitted ranges. Packing all 44 game and 12 reviewed runtime contributions leaves 473,072 bytes unexplained even after alignment. Further span patterns and any whole-segment claim require separate review.

## Post-publication checks

All eight requested commands exited 0. The gate passed 73 tests, the import section passed 8 and the runtime passed 7. The source regression test rebuilt a comment-only change with identical STRICT sites and rejected the previous source hash. It also rejected loss of a record during promotion.

`verify.py --objcert` confirmed 112 TUs, 22 OBJECT_STRICT, 3 SEGMENT_STRICT and one SECTION_STRICT (.idata, 3,584 bytes). `symbols.py check` confirmed 2,342 records with 1,077 matched. `funcmap.py --check` reported 1,379 Ghidra and 1,878 inventory entries. Independent `status.py` and `readme.py` runs reproduced the discharge counts. The [status snapshot](p2-status.json) accounts for all 374,673 STRICT bytes and retains 68 BSS blockers, 49 of them sole blockers. The other command outputs are in the adjacent `p2-*.log` files.
