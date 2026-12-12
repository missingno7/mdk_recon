# MDKD3D matching lane

Work from the repository root in PowerShell. Follow [AGENTS.md](../AGENTS.md) and your assignment. Write only in your own `candidates/<lane>/` and `build/<lane>/`. Leave assets, external checkouts, accepted source, headers, inventory, DB and ledger untouched. Never run an oracle. No commits, publication or background jobs.

## Start with one TU

Substitute your lane, TU, canonical path and first VA. Check the assignment snapshot and any previous claims. Reuse an existing source and maps where present. Generate once at assignment or when stale. Read the capsule in sections if output is capped.

```powershell
$env:PYTHONUTF8='1'
$env:PYTHONDONTWRITEBYTECODE='1'
[Console]::OutputEncoding = $OutputEncoding = [Text.UTF8Encoding]::new($false)
$L='core11'
$T='keys'
$U="src/main/$T.c"
$V='00421900'
$C="candidates/$L"
$B="build/$L"
$env:MDK_SCRATCH=$B
New-Item -ItemType Directory -Force $C,$B | Out-Null
python -B tools/capsule.py $T --out "$C/capsule.md"
python -B tools/capsule.py $V --check "$C/capsule.md"
Select-String -Encoding UTF8 -Path "$C/capsule.md" -Pattern '^##'
Get-Content -Encoding UTF8 "$C/capsule.md"
```

Check names, holds, owned fill, callers, data, earlier failures and unplaced peers. Follow the DB identity. Report strong Mac or PS1 alternatives and check PC offsets independently. Use the actual shared headers and scoped game packing. Preserve source order, diagnostic line numbers and the mapped path. Keep a compiling whole object in address order, including unresolved work. Default to the pinned TU profile (normally Watcom 11.0 base). No dummy locals, fabricated padding, inline assembly, emitted bytes or invented bindings. Never alter expected bytes, inventory or proof rules.

## Check one predicted change

Use two JSON objects of exact OMF publics to hex strings, e.g. `{"clear_key_bits_":"00421900"}`. Keep all evidenced placements including nonclaims in `$T.placements.json`. List only requested claims including previous claims in `$T.claim.json`. Record evidence for every mapping. The reviewer must check them.

```powershell
python -B tools/loop.py "$C/$T.c" --tu $U --placements "$C/$T.placements.json" --first 2
$trial=$LASTEXITCODE
if ($trial -in 0,1) { Copy-Item "$B/try.json" "$B/trial-01.json" }
```

Loop uses the try.py comparison. Exit 0 means every emitted row is STRICT, 1 means incomplete, 2 means error. Check receipt freshness and source hash. The window prioritizes the first known mismatch. Unknown fields and raw objects need binding review. Use a fresh checkpoint filename each time. Log one entry per family, including negatives. Replace the sample observation with actual evidence.

```powershell
python -B tools/notes.py add --scratch $C --lane $L --va $V --hyp 'Change declaration order' --result 'Same size, same first difference' --verdict dead-end
python -B tools/notes.py show $V
```

After two fruitless checkpoints or eight unsupported variants in a family, move to untouched bodies. Preserve the best peer-safe object. For STACK-SLOTS or HOMES follow the loop's allocator command with a fresh output directory and consult [codegen rules](codegen_rules.md) and [stack slots](../research/stackslots/REPORT.md).

## Dry run and hand off

```powershell
python -B tools/promote.py "$C/$T.c" --tu $U --placements "$C/$T.claim.json" --reviewed-placements "$C/$T.placements.json" --imply --json | Out-File "$B/dry-01.txt" -Encoding UTF8
$dry=$LASTEXITCODE
if ($dry -in 0,1 -and (Test-Path "$B/promotion.json")) { Copy-Item "$B/promotion.json" "$B/promotion-01.json" }
```

Archive fresh receipts, failures, field evidence, controls, maps, results CSV and REPORT.md. Distinguish STRICT (closed or pending-binding), RELOC_NORMALIZED, independently supported EQUIVALENT and UNRESOLVED (including DIFF). Only accepted STRICT earns credit. Fixtures, placements and implied dry runs remain diagnostic. The integrator reviews, rebuilds and publishes.

## When to open verification.md

- For stale receipts or unplaced functions see [lane workflow](verification.md#lane-workflow-and-attempt-memory). For a name collision see [symbol identity](verification.md#symbol-identity).
- For a held boundary, leading table, extent or HIGHLOW problem see [function proof](verification.md#function-proof) and [inventory](verification.md#inventory).
- For a missing site, recursive pointer or peer see [same-object data](verification.md#same-object-data-and-reviewed-placements). Keep every incoming fixup. Escalate proof blockers with the exact field and control.
- For pending targets, new hypotheses or a failed dry run see [implication](verification.md#implication-publication-and-progress).
