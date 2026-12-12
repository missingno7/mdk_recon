# External MDK evidence survey

**Use the PC labels as hypotheses at preferred virtual addresses in the local GOG MDKD3D.EXE.** Godot has a small, separately identifiable MDK95 software-renderer cluster. Neither port supplies a Glide map. The PS1 checkout binds to Europe and supplies no original debug names. This survey makes no changes to the canonical inventory, boundaries, verifier or accepted state. No compilation or byte-matching proof was attempted. All candidate identities remain **UNRESOLVED** for matching purposes.

[Machine-readable summary](summary.json) · [Claim ledger](claims.md) · [Call sites](call_sites.csv) · [Address tests](entry_checks.csv) · [Survey script](survey.py)

## What is in the checkouts

- **mdk-godot @ d6ce122** is the retired Godot 4.7 / GDScript port. `README.md` points to its successor. `docs/README.md` and `docs/engine.md:1-21` identify Ghidra analysis of MDKD3D and explicitly describe assigned names. The strongest starting point is `tools/ghidra/names.txt` with 95 functions, 26 data labels and annotations. `docs/scripts/notes_part1.md` through `notes_part3.md` add helper prototypes, globals, object and arena layouts, VM control flow and uncertainties. `docs/gameplay.md` covers timing, player movement, camera, game states, menus, saves, the fall and stream. `docs/bsp.md`, `docs/sound.md` and `docs/animated_textures.md` specialize in collision, DirectSound and material layouts. `docs/formats.md` covers DTI, MTO, MAT/MTI, BNI, SNI, CMI, fonts and other assets. `docs/beta96.md` is separate pre-release evidence. Do not mix it into retail bindings.
- **Godot tooling.** `tools/ghidra/ApplyNames.java` applies the labels and notes. `ExportAll.java` emits decompiled code, function, string/xref and import listings. These exports are not shipped here. `FindMissedFunctions.java` uses frame prologues. `fn.py` queries exports, `const.py` reads PE constants, and `x86watcomreg.cspec` models the ABI. `SplitScriptOpcodes.java` creates synthetic case functions for decompiler convenience. Its output must stay out of any real function inventory. `tools/python/script_opcodes.json`, `mdk_script_dis.py`, `gen_script_table.py`, `opcode_coverage.py` and model/stream tools provide independent ways to inspect data, subject to licence review.
- **mdk-sdl @ 367cc6f** is the C++20/SDL3 port (README badge 2.0.0). The older Godot README mentions C#, and the current checkout contains generated material with C# ancestry. `docs/original-engine.md:1-37` explicitly follows MDKD3D and describes the register order. `docs/formats.md` and `src/formats/` cover readers and layouts. `docs/architecture.md` describes modern code. `src/game/objects/MdkObject.h`, `src/game/kurt/Kurt.h`, `src/game/scripts/`, `src/game/collision/`, audio, HUD, flow and tests contain VA comments, member offsets and testable behavior. No dedicated original symbol map or Ghidra loader surfaced. `src/formats/scripts/ScriptOpcodes.g.cpp:1` credits the Godot data. All 251 mnemonics agree, so these lists are correlated. Port fields, classes and tests reflect design choices and fixes.
- **mdk-recomp @ bef8ed8** is a European PlayStation static recompilation project using psxrecomp and recomp-ui. `VERSION` reads 0.1.4. Use the commit as the pin. `game.toml`, `catalog_identity.json`, `disc_probe.json` and `project-manifest.toml` bind the disc and load layout. `seeds/ghidra_funcs.txt` gives automatic JAL targets and the entry PC, not an analyzed Ghidra function list. `tools/sync_symbols.py` generates `psx_symbols.h` from `symbols.toml`. The single name is `BootEntry`, explicitly guessed with emission disabled. The generated `func_800933D4` alias denotes the same entry. `docs/FEASIBILITY.md` and `docs/DEVLOG.md` describe setup and smoke testing. No game-specific field map, file-format study, Watcom evidence or MAIN.SYM-derived names were found. No claim of full behavioral equivalence follows from a startup test.

## Executable binding

The PC sources name the executable but supply no identifying retail PE checksum, timestamp or file-length pin that I could find. SDL's upscaler SHA-256 settings are unrelated. Exact compatibility with the local addresses is strongly supported. Identity of every byte of the authors' copies cannot be established. SHA-256 values below are local measurements, with raw COFF timestamps. All three images use preferred base `0x400000`.

| Local image | Bytes | Timestamp | SHA-256 |
| --- | ---: | --- | --- |
| MDKD3D.EXE | 671232 | 33b7f0d7 | `fabf7169eeb6bb23b813969350e240cec33b0c1f0407e5dd1fb8dbb9e1c787a5` |
| MDK95.EXE | 684544 | 33960282 | `e57bd63ba6af1ce201e3dd28a352e36ffa737267a9be0ed733fb81e6c40ba788` |
| MDK3DFX.EXE | 646144 | 33960619 | `920292c19f6e9115a2b03a0369b964c3d39355a3b477dece3ac9f6e9fbc3bc5d` |

### Function start tests

I compared the same unre-based numeric VAs across all three images. Godot uses every `func` directive. SDL uses 47 named associations from comments/tests, excluding three references to locations inside larger routines (46634e, 466b40, 46883c) and two VM cases (442402, 45694b). These sets overlap at 22 VAs. The PS1 negative control includes every seed. PS1 addresses are outside all three PC code sections, so their rates describe mapping failures only.

| Source sample | MDKD3D | MDK95 | MDK3DFX |
| --- | ---: | ---: | ---: |
| Godot map | 95/95 (100%) | 0/95 (0%) | 6/95 (6.32%) |
| SDL mentions | 47/47 (100%) | 0/47 (0%) | 1/47 (2.13%) |
| Recomp seeds | 0/1146 (0%) | 0/1146 (0%) | 0/1146 (0%) |

`entry_checks.csv` includes **all** code references. Filter `sample=1` to reproduce these rates. A plausible entry has `55 89 e5` or `55 8b ec`, or starts by pushing ECX, EDX, EBX, EBP, ESI or EDI with a possible incoming E8 rel32 or a preceding near return and up to three alignment tokens. Accepted tokens are 90, 8b c0, 8d 40 00, cc or 00. The raw first section is AUTO. Watcom recorded zero virtual sizes here, so using only VirtualSize would miss the code. A byte scan can see data and operands as calls or returns. This test neither establishes boundaries nor proves names.

- On D3D, 90/95 and 46/47 have frame prologues, 66/95 and 34/47 have the return pattern, and 92/95 and 45/47 have a possible E8 incoming call. Godot's five exceptions to the frame pattern are CRT labels. No E8 found for 409c40, 4646a4 or 46da10 in the Godot set, or 4634ac and 4646a4 in SDL.
- Glide also passes at Godot VAs 4040e8, 404578, 40a2d0, 423420, 42e578, 471954 and SDL VA 45a1dc. Even the prologue at 40a2d0 does not reproduce D3D's debug.err operand. Do not transfer a name from a prologue alone.
- The [string probes](strings.csv) found **13/13** identical pointer-and-string pairs in D3D (12 Godot, one SDL), **0/13** in each other image. Godot explicitly states `body` at 4932ec and `pxxyhccixyiisjn` at 4956d0. The remaining probes use cited functions and string content, locating the operand and target on D3D first. Examples include 440d1c loading 496c58 for the loop limit, 45a115 loading 496fdc for an unknown command and 42ba95 loading 4955b0 for SDL's SV_ASK. These are associations, not thirteen independent predictions of literal addresses. See `occurrences` for the weaker string-only control.
- [Seven operand checks](operands.csv) pass only on D3D, including three exact doubles, the VM table, the wait-time operand and both SDL second-arena globals. [Global literal scans](global_checks.csv) find 26/26 Godot map addresses in D3D AUTO, zero in each other AUTO. SDL has 111/112, 2/112 and 3/112 respectively. The missing D3D literal 491dd8 is a range endpoint. These are raw dword searches, not necessarily references. Indexed fields can lack literal references. The [level-order check](level_order.csv) also singles out D3D.
- **Software exception.** `docs/formats.md:196-217,230,245-255,292-293,327-334` mixes renderers. Only MDK95 passes all three helper tests (3/3 versus 0/3 for each other PE). Its dispatch at 40c93f calls 46e940, 47a770 and 412970. The dispatch, 40c8e2 and 46da0a are sites, not asserted entries. Software data 540b20, 5414d8, 54ec94, 54ec98 have 37, 12, 2, 3 literal references there and none in the other two. The LUT routine cited at 4081a4 fits D3D. A Glide frame also occurs there. MDK95 does not have that entry.

### PlayStation negative control

`disc_probe.json` names **SLES_005.99**, Europe, load 80010000, entry 800933d4, payload b4000 hex. It specifies Track 01 at 108351936 bytes, SHA-256 `29c584e75668153d48874efa2759e404374d2b48fc694b8ce4240755cb67a253` and boot SHA-256 `d80358840ef1e5b8e2b5d7ef775af9f10c52c31fc497898fd8d9bbf94468a181`. These are upstream pins, unverified against a European disc.

I read the Japanese raw track as 2352-byte sectors with 2048-byte payloads at +24, followed the ISO root and SYSTEM.CNF in memory, and checked the PS-X EXE header. Track 01 is 107716896 bytes. **SCPS_100.52** has load 80010000, entry 8008ff98, payload d5800 hex and boot SHA-256 `a7355b4563998c188cc2070877dbfc57869cc1d83faf942975c68a2ad543b844`. MAIN.SYM is present (6339501 bytes, MND version 1 signature). Full hashes are in `summary.json`. No Japanese symbol was attributed to the European checkout.

Only **17/1146 (1.48%)** EU addresses appear among 1,184 possible Japanese in-image JAL targets plus the Japanese entry. [Per-seed results](recomp_vs_japan.csv) come from scanning aligned little-endian words for opcode 3, reconstructing the destination with the PC+4 high nibble and retaining targets in the loaded payload. This includes possible data words. Coincidence does not imply shared identity. A future Japanese symbol extraction should use `PS1-original-symbol derived` with the disc, symbol record and build association explicitly identified.

## Watcom convention and observed callers

`tools/ghidra/README.md:3-8`, `docs/engine.md:12-14` and `tools/ghidra/x86watcomreg.cspec:1-23,53-84` describe `-5r` / `__watcall`. For 1–4 byte integer or pointer arguments, use **EAX, EDX, EBX, ECX** left to right. The first argument that does not fit and subsequent arguments go on the stack right to left. The callee removes stack parameters with `ret n`. Scalar integers/pointers return in EAX, eight-byte integer values in EDX:EAX and floating values in ST0. The claimed exact modification rule preserves registers unused for arguments or results, including ESI, EDI and EBP, with balanced ESP. Argument and result registers can change. Variadic calls need separate treatment.

The XML header still describes a stack default in one passage. The actual `default_proto` selects `__watcall`. Its unaffected list includes EBX, ECX and EDX even when arguments use them, and marks EAX killed. Its default outputs list ST0 and EAX, with no EDX:EAX join. Treat that model as a decompiler approximation. The comparison at 43a040 actually advances EDX. The observations support the register convention and selected preservation rules. They do not prove the exact compiler switch, eight-byte returns, every unused register or the ABI of all libraries.

**Twelve direct calls** were decoded and their destinations asserted by `survey.py`. [Call table](call_sites.csv) and [instruction windows](evidence.csv) give exact locations.

- At 4310fd, 403a7c receives the SNI name, WAV address, volume and flags in the claimed order. At 403aa0 it calls 403c38 with EAX, tests EAX and still uses EDX for the WAV. At 403c4f two name pointers are supplied to 43a040 and ECX remains live.
- At 402ee1 the wrapper passes EAX to 402d5c, which saves EBX, ECX and EDX. At 402efa it forwards five dwords in descending offset order to 402db0. The latter consumes the four register inputs, reads stack slots +8 through +18 hex and executes `ret 0x14`. The wrapper also uses `ret 0x14`.
- At 43c875 the object is copied from EDX to EAX. EDX is reused immediately after 440bc8, which restores it at 45a17c. At 43bde2, 45fd4c consumes an arena in EAX and returns an object in EAX. Its call at 45fe21 uses EAX, EDX and EBX for the clear operation, preserving ECX. At 423577, 47a40f takes buffer, element size, count and file in the four registers.
- At 41ab41 the vector distance helper 417450 computes a square root and leaves ST0 for the caller's `fst` and `fcomp`. At 4491eb the operation selector is in EAX and three floats are on the stack. 45da90 returns an EAX condition and pops 12 bytes. This agrees with `docs/scripts/notes_part2.md:218`.
- At 440d28, the variadic formatting call to 479511 uses five pushed words and **caller** cleanup of 20 bytes. A uniform register-only model fails here.


## Using the outputs

All paths in the CSV files are checkout-relative with one-based line numbers. `summary.json` contains the complete commit IDs, file hashes, section triples (VA, raw bytes, virtual bytes), sample counts and versions of the disc evidence. CSV addresses are hexadecimal VAs. Aliases have separate rows. `signature` records argument sketches and call examples rather than validated C declarations. `notes` flags special cases. Use `source` to trace each association.

| Prefix | Code VAs / named rows | Data VAs / named rows | Partial layouts |
| --- | ---: | ---: | ---: |
| godot | 682 / 278 | 626 / 263 | 27 |
| sdl | 295 / 52 | 112 / 112 | 12 |
| recomp | 1146 / 1 | 0 / 0 | 0 |

- `*_functions.csv` and `*_globals.csv` retain named and anonymous references. Blank names with `unlabelled` denote addresses with no identified label, including range endpoints, code interiors, constants and possible non-addresses. They are never invented function boundaries. `reconstructed label` includes port-chosen helper, CRT and library identifications, contextual aliases, local notation and configuration-key handles. `guessed` covers explicit uncertainty and survey shorthand derived from prose. All SDL global handles are such shorthand. No original debug-symbol rows were established. No original names were inferred from spelling or matching prologues.
- For a conservative first import, filter Godot for `ApplyNames func` and `ApplyNames data` in notes and review the contradictions first. Every one of those 121 pairs is asserted during generation. The 268 reconstructed Godot code-label rows also include script note tables and helper lists. The annotations for 43a040 and 43a070 conflict with the bytes. `object_kill` appears at 43d670 and 43d6d4. `game_frame` occurs in multiple contexts including 41ba68 and 43c7dc, while the map labels 41d4d8. `sound_stop` at 402d04 stops a voice and 402d5c walks a sample's voices. Keep source-specific aliases separate.
- `godot_references.csv` and `sdl_references.csv` index 3,917 and 732 textual occurrences respectively, including repeated mentions and raw Ghidra FUN/DAT identifiers. The search covers tracked project text in the suffix list in `lines()`, excluding vendor and Android trees. It recognizes hex 4xxxxx and 5xxxxx prefixed by 0x, FUN_ or DAT_, including 00 padding. The flag 400000 and GLB constant 4e4942 are excluded from the label tables. Six-digit ranges are split at 490000 for the observed D3D references, with explicit software overrides. This is a survey of address-linked names. Free prose, abbreviated addresses, indirect references and port-only identifiers are not exhaustively addressable. Some references can be coincidental. `*_port_context.csv` adds lexical neighbours in modern source without claiming a mapping. A nearby declaration may refer to a different quantity.
- `godot_config_keys.csv` expands the grouped settings in `docs/gameplay.md:2654-2670` from the D3D table at 4913d0. Its 95 spellings are real runtime keys. Using them for globals is a reconstruction. The table exposes an ambiguity in the document's mouse range. The first MouseWAxesMap pointer goes to 5741a2 while MouseWButtMap points to 574178.
- `godot_opcodes.csv` includes every byte value, case destinations from D3D, synthetic labels derived from the split script, and the 251 named opcodes. Only 250 distinct non-default jump targets are split. FF is separate. `sdl_opcodes.csv` records each SDL name, source and comparison. Exclude these case labels from function imports.
- `*_types.json` records byte offsets, partial sizes, normalized descriptive members, some types and file versus runtime scope. Member names are survey descriptions. Null sizes mean unknown extent. Some offsets overlap, including embedded objects, vector components and alternative uses of object+302. The SDL object and arena subsets use SDL's own offset mentions. Neither a full C declaration nor packing is proven. Distinguish DTI record +8 (angle in file documentation) from waypoint weight in helper notes. The interpretation of object+ac and +13c is unsettled. [Claims](claims.csv) has 21 verified observations, five contradictions and nine open tests.
- `recomp_functions.csv` retains unnamed seeds. Empty `recomp_globals.csv` and `recomp_types.json` document the negative result. Submodules were not fetched or attributed to the parent.

## Reproduction and safeguards

From the repository root in PowerShell, with Python 3.11.9, pefile 2024.8.26 and Capstone 5.0.7 here.

```powershell
foreach ($repo in 'mdk-godot','mdk-sdl','mdk-recomp') {
    git -C "refs/external/$repo" rev-parse HEAD
    git --no-optional-locks -C "refs/external/$repo" status --porcelain --untracked-files=no
    git -C "refs/external/$repo" grep -inE 'MAIN\.SYM|MDKD3D|MDK95|MDK3DFX|SLES_005|sha256|timestamp|md5' -- README.md docs tools disc_probe.json game.toml
}
python -B research/external/survey.py
Import-Csv research/external/entry_checks.csv | Where-Object { $_.sample -eq '1' -and $_.plausible -eq '1' } | Group-Object repo,exe
```

The revisions matched the requested pins and tracked status was clean. The script reads source, discs and PEs as data only, checks calls and label coverage, emits CSV/JSON here and converts the curated `claims.md` to CSV. No external scripts or assets were executed. There was no Ghidra installation change or canonical verifier run. The PC search returned executable names and unrelated hashes, without a retail checksum. The PS1 search returned explicit disc hashes. The absence of a local EU disc and the lack of PC upstream hashes bound what can be verified.

## Licences and reuse

- **Godot and SDL.** Each `README.md` licence section names Marek Draškaba, 2026, and specifies GNU GPL version 3 for the port's own code. Each `LICENSE` contains GPLv3. Do not assume an “or later” grant. Internal study and modification are permitted. For redistribution of covered code, preserve notices, licence and change notices, apply GPLv3 to covered modified works, and meet corresponding-source requirements for binaries. Consult [GPLv3 sections 4–6](https://gcc.gnu.org/onlinedocs/libstdc%2B%2B/manual/appendix_gpl.html). Check bundled dependencies, documentation and any separately sourced files individually. Neither README grants rights to game data.
- **Recomp.** `LICENSE` applies [PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses) to its own files. Use, modification and distribution are limited to permitted purposes including noncommercial research. Copies require terms or the licence URL and required notices including `Required Notice: Copyright (c) 2026 Alex Beav`. `THIRD_PARTY_NOTICES.md` assigns the scaffold, including `tools/sync_symbols.py`, to the separate psxrecomp noncommercial terms, and identifies recomp-ui as MIT. Verify the pinned submodule texts before using them. No rights to the original game, BIOS, disc or generated retail code are supplied.
- **Integration choice.** Keep these extracted labels and relationships as attributed internal research. Recheck facts on the target, write original code and avoid wholesale incorporation of port source, tables or prose into a differently licensed deliverable. Check redistribution rights separately before publication. This is a practical reading of the pinned notices.

## Next steps

1. Review the Godot map against the project's canonical function boundaries. Start with sound and object allocation, where multiple callers constrain register use and layout. Quarantine contradicted names and keep code-interior references out of the inventory.
2. Trace the disputed field uses and flag branches in `claims.md` before committing types. Validate full caller/callee sets before choosing prototypes. Recheck low-confidence globals against actual operands and pointer chains.
3. Treat the Japanese MAIN.SYM as a separate source of provenance. Establish which Japanese binary it describes before attempting a semantic PC crosswalk. Verify European seeds only against the pinned EU build if available.

