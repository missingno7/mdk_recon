# MDKD3D matching lane • quickstart

Use this page and your generated assignment. AGENTS.md and docs/verification.md govern. Stop and read the relevant section before any unusual proof case. The integrator reviews the full rules. Run from the repository root in PowerShell.

**Own only** `candidates/<lane>/` and `build/<lane>/`. Substitute your lane and TU below. No commits, publication, canonical edits, long-running jobs or background processes. Never touch assets or run an oracle. Use the locked readers. External checkouts are read-only.

```powershell
$L='core11'
$T='keys'
$U="src/main/$T.c"
$C="candidates/$L"
$B="build/$L"
$env:MDK_SCRATCH=$B
$env:PYTHONDONTWRITEBYTECODE='1'
New-Item -ItemType Directory -Force $C,$B | Out-Null
python -B tools/notes.py show 00421900
python -B tools/symbols.py show 00421900
python -B tools/xref.py 00421900
python -B tools/show.py 00421900 > "$B/asm.txt"
```

**Before editing** check the assignment's snapshot, extents, previous claims and failed families. Start from any existing TU. Use one readable C file per original object in address order, including unresolved bodies as you reconstruct them. Keep each checkpoint compiling. Use the Watcom 11.0 base profile, real declaration order, shared headers and scoped game packing per D4/D10/D11. Preserve diagnostic lines. No fake locals, code blobs, assembly, byte emission, fabricated padding or invented aliases. Never alter boundaries, targets or expected bytes to obtain a match.

Use the DB identity for a known VA. Record high-confidence Mac/PS1 alternatives and signatures for review. Check PC offsets independently. Use the assigned slices of research/tumap, mac, crosswalk and demo. Use Select-String for local searches. For allocator residue read docs/codegen_rules.md and research/stackslots/REPORT.md before more permutations.

**Two maps** use exact OMF publics and hex strings, e.g. `{"clear_key_bits_":"00421900"}`. In your candidate folder put all evidenced site locations, including nonclaims, in `$T.map.json`. Put only requested publics including previous claims in `$T.claim.json`. Record evidence for every entry. The reviewer must confirm the map.

```powershell
python -B tools/try.py "$C/$T.c" --tu $U --placements "$C/$T.map.json" --diff > "$B/diff.txt"
python -B tools/parked.py "$B/try.json" --json
python -B tools/promote.py "$C/$T.c" --tu $U --placements "$C/$T.claim.json" --reviewed-placements "$C/$T.map.json" --imply --json
```

Check exit status and receipt freshness. Archive try.json and promotion.json per checkpoint before overwriting. With zero viable claims, preserve the failed dry run. Never submit fixtures for acceptance. A placement, fixture result or implied dry run is diagnostic only. Report STRICT, RELOC_NORMALIZED, EQUIVALENT with independent evidence, and UNRESOLVED separately. DIFF remains unresolved. Only the ledger earns credit.

**Stop per family** after two fruitless checkpoints or eight unsupported variants. Move to untouched bodies. A missing site, held boundary, foreign ABI or self-reference goes to the blocker queue with exact field and control. Never omit incoming fixups or change data ownership to bypass proof. Read docs/verification.md §§ Lane workflow, Function proof, Same-object data and Implication as applicable. Record one notes.py add per family, including negatives. Save results.csv and REPORT.md at each handoff using the assignment template.
