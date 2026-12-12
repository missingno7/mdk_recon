# Pending items for infrastructure round 5 (collected from lane reports)
- Indexed relocations with negative addend (-1) into owned data (core10 msg/save_name, core16, core04 00420130).
- Recursive _DATA proof for initialized pointer data (core11 history cursor 00491174).
- Shared function tails / epilogues between adjacent functions: boundary model (core09 004153d2, core13 004082f0,
  core14 00479160, core04 00420040, core01 boundary holds).
- Unrecognized interior switch-table shapes (core16 five-entry table).
- COFF objects and MSVC 4.2 profile (per-TU toolchain) for the movie library (Q8).
- airstrike camera HIGHLOW at 00439e92 not found by try.py (research/stackslots).
- Oracle patch sites (Q1): the GOG exes carry a no-CD patch at 00402945 (E8→B8). Proposal D14: a reviewed
  `config/oracle_patches.json` (site, original byte(s) with evidence that does not come from a candidate, the
  patched bytes) consumed by the verifier to report a separate class STRICT_RESTORED (counted apart from STRICT,
  never merged). Plus a scan of all three exes for other crack patterns (call→mov with rel-equal imm, jcc→jmp
  short/NOP runs at check sites, xrefs of check_cd/cdcheck strings), cross-checked across the three builds and
  the demos (MDKDEM3D/MDKDEM95 have their own check code).
- Shared camera cross-product helper (inline/x87 vector code): blocks render03 (4 functions, 1,916 B RN),
  core20 airstrike (research/stackslots), likely xform3d's three point transforms (core07) — one focused
  astra xhigh task on the helper's source shape would unblock several lanes.
