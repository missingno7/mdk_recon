# Decisions (architectural and methodological)

Each entry: date, decision, evidence, alternatives considered. Changes to the verifier or function inventory
must be recorded here with justification and review.

- 2026-12-12 D1: Project layout and integrator model adapted from cyberstorm_recon (Watcom 10.6 Win32 PE):
  one integrator (supervisor session) owns config/docs/ledger/commits; workers own disjoint lanes.
- 2026-12-12 D2: Result classes STRICT / RELOC_NORMALIZED / EQUIVALENT / UNRESOLVED are kept separate; only
  STRICT counts as matched (AGENTS.md).
- 2026-12-12 D3: Primary matching target provisionally MDKD3D.EXE (GOG primary executable, latest build date);
  MDK95/MDK3DFX are secondary corroboration oracles. To be confirmed after toolchain/external research.
