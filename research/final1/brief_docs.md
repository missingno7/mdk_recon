# Brief: engine documentation and source audit for one area (lane doc_<area>)

MDK (Shiny, 1997) has been rebuilt as C that the original Watcom compiler turns back into the original bytes; 1,162 of
1,170 game functions are exact. The same `src/` is compiled by a native SDL3 port (`port/`). The matching work is
nearly over. Now the source has to become readable for a competent C programmer who has not followed the
reconstruction. You read ONE area of the code completely and deliver two things from that one reading:
a subsystem document and an audit list. Work from `D:/Prog/mdk_recon`.

## Rules
- Read-only on everything except your own directory `research/final1/docs/<area>/`. Never edit `src/`, `port/`,
  `config/`, `tools/`, `docs/`. No commits. You compile nothing unless you need the compiler to settle a fact
  (then use `python tools/keep.py check TU --file COPY.c` on a copy inside your directory).
- Everything you state must come from the code or from the evidence files named below. Give `file:line` (or the
  function name) for every non-obvious statement. Where you infer, say "inferred". Do not pad.
- Names: `src/` names come from the PS1 debug symbols (`research/ps1/*.json`, `types_render.h`) and the Mac
  PowerPC traceback names (`research/mac/pc_names.csv`) where those exist; everything else is reconstructed.
  `python tools/symbols.py show NAME` prints a name's class and evidence. When you propose a better name, give the
  evidence class (PS1 symbol, Mac name, string in the game, or "ours").
- The player record `damp_loc` is being renamed right now: use the member names of
  `build/k/inc/traverse.h` (new definition of `Damp`, table in `research/final1/damp/names.csv`) in what you write,
  not the old ones that `src/` still has (old to new: `research/final1/damp/rename.py`, MEMBERS and VIEWS).

## Deliverable 1: `research/final1/docs/<area>/<area>.md` (the subsystem document, 150 to 300 lines)
Written for a maintainer. Explain, for your area:
- what the subsystem does and where its entry points are (functions, files, who calls them, in which order per frame);
- the data: the main structures, who owns each object and how long it lives (allocation, pools, free lists);
- units and conventions: coordinate systems and handedness, angle units, fixed-point formats, time units
  (ticks, frames, seconds), colour and pixel formats, flag bits that matter (give their values and meaning);
- the algorithms that are not obvious, step by step, with the names used in the code;
- state machines: states, transitions, what triggers them;
- file formats the area reads or writes: layout and assumptions;
- behaviour that is surprising or wrong in the original (a bug, an unused branch, a value read before it is set,
  an off-by-one): say what the code does, why you think it is unintended, and that it must stay (the bytes are
  the original's).
Plain declarative prose and tables. No history of the reconstruction, no praise, no filler. Short paragraphs.

## Deliverable 2: `research/final1/docs/<area>/audit.csv` (the audit list)
Columns: `file,line,function,kind,finding,proposal,evidence,risk`. One row per finding. Kinds:
`name` (decompiler-style, misleading or placeholder name of a local, parameter, member, function or global: propose a
better one and say why), `magic` (a number or flag bit that should have a name; say the name and where else it
occurs), `type` (a wrongly inferred type, an int that is a pointer, a byte array that is a structure), `cast` (a
needless or suspicious cast), `flow` (goto or artificial control flow that a natural form could replace), `temp`
(a redundant temporary or assignment), `macro` (a mechanical or duplicated macro), `dup` (duplicated declaration
or definition), `comment` (stale, wrong or research-only comment; or a place that needs one), `ub` (undefined or
implementation-defined behaviour, portability risk), `native` (an `MDK_NATIVE` difference that could be smaller or
needs explaining), `bug` (original bug or quirk, also listed in the document).
`risk` is your estimate of whether the proposal can change the compiled code: `none` (comment, name of a local or
member), `low` (cast, parentheses, equivalent expression), `high` (types, control flow, declarations at file level:
in this compiler a new or removed declaration in a header can move other units' data, and a changed local can move
stack slots). Be specific and complete rather than long: a reviewer will apply the `none` and `low` rows
mechanically and test the rest. Do not list formatting.

## Evidence you can use
`research/ps1/` (PS1 symbols: functions with parameters and locals, globals, types), `research/mac*/` (Mac names and
types), `research/demo/` (unoptimised 1996 DOS demo), `research/crosswalk/`, `docs/decisions.md`, `docs/codegen_rules.md`,
`port/docs/ARCHITECTURE.md` and `port/docs/PROVENANCE.md` (what the port changes and why), the game's own strings.

## Final message
`STATUS: done`, the two paths, then at most 10 lines: the five most important findings of the audit and anything you
could not determine.
