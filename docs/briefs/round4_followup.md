# Round 4: continue your lane

Your round-3 work was reviewed and published by the integrator. The accepted state is now 1,111 STRICT functions
(round 3 added 21, including your STRICT targets). src/ now contains every published round-3 patch, so re-read
the current source of your TUs before continuing; your candidates/ patches for published targets are already in.

Continue on the same target list and TUs, with the same ownership and rules as your original brief. Work in
candidates/<your lane>/round4/ and build/<your lane>/ (clean scratch at the end).

Priorities:
1. Your closest leads first (functions within ~30 differing bytes, or with a recorded improved candidate); push
   them to STRICT with wcctrace-guided natural source changes and the permuter v4 (`--model`).
2. Then targets you only triaged briefly in round 3.
3. Binding-blocked targets: record exactly which identity would close them and its instruction-site evidence.

The base moved, so regenerate any publish manifest with tools/pubmk.py on the current tree and include a
promote.py --json dry-run receipt for each STRICT target (one patch per TU against current src).
Use at most 3 search processes. Natural C only (D25a, D41); no volatile, dummy locals, padding externs, invisible
statements, inline asm or byte blobs.

Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 12 lines, ending with
`YIELD: <functions>, <bytes>`.
