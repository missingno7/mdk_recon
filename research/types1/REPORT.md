# D33 type audit

Three PC access patterns support changes to the declarations. None improved a pending function. Keep these as review candidates only. The original source could have used explicit casts. The instructions establish how the values were used, without uniquely determining the declaration.

## Scope and evidence quality

The inventory is recovery.json at the hash in inputs.csv. coverage.csv covers all 51 pending peers in 26 TUs. It lists the transitive quoted includes' types and file-level definitions as an upper bound on use. The audit includes all project headers, even those outside this set. There is no per-expression use analysis or type assignment to unmatched machine code without a C peer. Function-local anonymous temporaries and external SDK internals are outside this inventory.

Watcom measured 196 definitions (167 header, 29 TU-local, counting separate definitions by source) and 1,792 fields. probe.py compiles a scratch copy with sizeof and offset constants in the including TU's profile and reads the OMF data without executing it. layout.csv records one representative context per definition. Pack labels reflect source directives. Use the measured offsets and sizes to check order, padding, array extents and nested members. The scratch probe is independent of acceptance testing.

diffs.csv contains 2,035 rows including size rows and 47 unmatched PS names. There are 64 PS1 alignments including partial views and 132 definitions without a defensible counterpart, including platform APIs and opaque views. PS1 types.json supplies offsets and widths, with types_render.h as the readable cross-check. Alias and nested member mappings in audit.py are hypotheses. Nested PS offsets are relative to the named container. PC subviews add their base for site lookup. Positional matches indicate compatible slots only. "Same representation" compares normalized spelling and width locally. Check offset deltas and child rows separately. A PS-only name can also be grouped inside a PC field, as with PathKey vector components.

Mac types.csv lists 41 named types. Encoded parameters identify candidate types, with 43 associations counting views and repeated definitions. No Mac member offsets, padding or signedness are available there. Mac functions.csv supplies the parameter lists in coverage.csv. All three targets use 32-bit pointers. Classic Mac big-endian byte order differs from little-endian PC and PS1, which matters for interpreting packed words but does not reverse field order. No Mac byte layout was inferred. PS1 MIPS alignment can introduce gaps absent under PC pack(1). PS1 flixed scalars and PC float can both occupy four bytes with different numeric representations.

308 rows have PC site annotations. Crosswalk structs.json and field_sites.csv supply up to two examples per matched key. Co-occurrence alone is weak. sites.py adds first-argument hypotheses from high-confidence Mac links, tracking EAX copies to the first branch, call or return. A matching displacement alone cannot select a union arm. The datalayout fields.json pilot covers global storage and relocation offsets in 12 TU groups. It cannot settle individual member signs. Missing sites remain unresolved.

## Reviewed PC uses

* alien_data.lost_part at +0x21c. In special_130_ the byte comparison at 0045d154 uses ja. At 0045d23e the byte is masked to 255 before decrement and scaling by Object stride 0x5c. PS1 hitob at +0x220 is unsigned and BulletAlienHit.part_copy agrees. Split this byte from the two signed fields. Existing byte casts in tr_alcmd.c around 3806 and 3814 explain why the edit can be neutral.
* alien_data.timers at +0x26c. In tcmd_alien_ the depth at +0x248 is doubled at 004462eb. EAX is cleared at 004462f2 before the AX load at 004462f4. The add at 004464b0 is word-sized. PS1 has five unsigned shorts at +0x270. Replace ten bytes and the signed pointer cast with five unsigned shorts and direct array access. The existing unsigned conversion around tr_alcmd.c line 391 already covers the read.
* chunk.data.chunk.basecol at +0x94. CHUNK_Draw sign-extends the byte at 00406f7a and ncols at +0x95 at 00406f6c. PS1 anon_61290 uses plain char for both, which alone cannot settle sign. The PC cast around chunks.c line 1015 already supplies signed interpretation. A dword store in another payload view does not establish this field's width.

## Size differences retained

Sizes below are PC / PS1 in decimal. These are layout observations with proposed explanations. Only the cited PC accesses independently corroborate specific fields.

* Object 92 / 96 lacks PS nameval. The 92-byte stride above supports PC. ChunkStreamer 100 / 104 embeds Object. chunk 426 / 604 overlays payloads from offset 140 where PS lists separate chunk, object, blit and streamer storage. Packed triangles begin at payload +10 versus +12. Flags at 390 versus 568 agree with the PC dword store at 00405b63, [esi+0x186].
* matdef 56 / 52 includes a PC texture slot. badguy 136 / 140 lacks trailing Subdivide. The blit and matnames correspondence remains uncertain. Timing 20 / 24 omits eframe.
* Player 239 / 240 places load_time at +0xc7 versus +0xc8 after three bytes. AAPieceTF 34 / 36 places baseframe at 22 versus 24. Both fit packed PC versus aligned PS records.
* AlienAnim 16 / 12 uses dword counts at +4 and +8 (0043ab8d and 0043ab9b) and array base +12 (0043ab96). PS uses shorts at +4 and +6.
* alien_data 814 / 928 omits interpos (-12), widens four screen shorts (+8), packs line vectors (-2) and overlays variant storage (44 versus 152). The net -4 before timers explains both shifted fields above. The screen loads starting at 0043b89a use fild dword. arena_struct 1126 / 1248 embeds the control record at 280 and lacks another eight PS tail bytes. Fan 72 / 64 has 60 opaque PC bytes after the first 12. The eight-byte difference remains unexplained.
* Bullet 252 / 240 widens two timers (+4) and four screen coordinates (+8). PC uses dwords for type and frame where smaller PS fields have padding. See 00462454, 00463933, 00463947 and 0046393a, plus fild screen loads starting at 0046251d.
* Movie 1112 / 980 has a 260 versus 128 byte filename. BLITPASS 564 / 52 includes a 256-entry unsigned short palette. CmdParms 12 / 16 overlays dptr and pos where PS stores both sequentially.

## Replay and negative results

Run from the root using python -B research/types1/<script>.py in the order probe, audit, check, isolate, coverage. check regenerates candidates/types1/types.patch and the three full headers. git apply --check candidates/types1/types.patch passed. No patch was applied. The comparison uses gate.context, gate.rebuild and gate.accepted with the recorded profiles and data maps. Only the include root points to a complete scratch header copy. No oracle bytes come from the probe or candidate.

* checks.csv records all 22 affected registered C TUs with changed preprocessing and 408/408 accepted functions STRICT with unchanged acceptance records. isolated.csv records unchanged controls 408/408, lost_part 408/408, timers 408/408 and basecol 178/178 across its eight TUs. These groups overlap.
* peers.csv compares canonical and combined candidate output. All 35 affected peers have identical generated bytes. Before and after values give length / differing byte positions including length difference, a diagnostic only. 33 remain DIFF and two remain RELOC_NORMALIZED (draw_bsp_node_ and FALL3D_SetupRadarModel_). The other 16 peers have no changed include. No new STRICT receipts or yield.
* first.csv preserves an unsuccessful include overlay. DAMP_SelectPickup_ failed once and passed on repeat. get_var_ptr_ and get_flag_ptr_ had unresolved missing_var/flags targets and tcmd_alien_ differed in extent (103872 versus 103868). Keeping the cast or reverting traverse edits did not resolve this. Unchanged headers reproduced the three tr_alcmd failures. Running paths.py gave 24/27 for unchanged scratch directories x through xxxx and 27/27 for both control and candidate under xxxxx (path_trials.txt). This is consistent with the path sensitivity in docs/questions.md Q11. The underlying compiler cause is unproven.

The integrator should replay in the normal tree before considering any source cleanup. For further matching, trace actual pointer origins through branches in the unresolved views, especially Fan. The current evidence gives no byte-matching reason to adopt the patch.
