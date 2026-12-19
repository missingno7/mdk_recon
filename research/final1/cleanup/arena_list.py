"""arena_list is a pointer, as in the PS1 symbols; the four words behind it are reached through a view.

  python -B research/final1/cleanup/arena_list.py --tree build/k [--member FILE:FUNCTION ...]

The storage lanes wrapped five words at 00574ae0 into `struct LevelData arena_list` with the arena table pointer as
member `g_arenas`. The PS1 symbol `arena_list` is the pointer itself (`struct arena_struct *`, crosswalk high), and
check_connect_ is exact only when it reads a scalar global there: a scalar adds one entry to Watcom's conflict list,
a structure member none (research/f1_stream, research/f1_conn).

After: `extern arena_struct *arena_list;` and `arena_list[i]`. The other four words keep their record, viewed from
the pointer's address: `LEVEL_DATA.command_size`. A unit that is exact only with the structure symbol (--member FILE:
savegame.c, for findAlien) defines LEVEL_DATA_AS_RECORD before its includes and names the table ARENAS.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"tools"))
import tidy  # noqa: E402

HEADER = '''#ifndef MDK_LEVEL_DATA_H
#define MDK_LEVEL_DATA_H

#include "traverse.h"

/* The arena table of the level (PS1: struct arena_struct *arena_list), and the four words that follow it in the
 * PC image, for which no PS1 variable is identified. The CMI size that validates saved games is command_size,
 * at arena_list + 16. */
struct LevelData {
    arena_struct *g_arenas;
    byte *scope_main, *g_base_palette, *g_dti;
    int command_size;
};
#ifdef LEVEL_DATA_AS_RECORD
/* savegame.c. Watcom keeps a scalar global in a register through a loop and writes it back on the way out; the
 * original findAlien reloads the table pointer in every round, which this compiler does for a structure member. */
extern struct LevelData arena_list;
#define LEVEL_DATA arena_list
#define ARENAS arena_list.g_arenas
#else
extern arena_struct *arena_list;
#define LEVEL_DATA (*(struct LevelData *)&arena_list)
#define ARENAS arena_list
#endif

#endif
'''
PORT_HEADER = '''#ifndef MDK_LEVEL_DATA_H
#define MDK_LEVEL_DATA_H

#include "traverse.h"

/* Native storage of the level data: one record. The shared sources name the arena table `arena_list` (a pointer,
 * as in the original) and the rest LEVEL_DATA.member; src/include/level_data.h has the original layout. */
struct LevelData {
    arena_struct *g_arenas;
    byte *scope_main, *g_base_palette, *g_dti;
    int command_size;
};
extern struct LevelData level_data;
#define LEVEL_DATA level_data
#define arena_list (level_data.g_arenas)
#define ARENAS arena_list

#endif
'''


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tree", required=True)
    ap.add_argument("--member", action="append", default=[], help="FILE or FILE:FUNCTION whose uses keep the member spelling")
    a = ap.parse_args()
    tree = Path(a.tree)

    def path(rel):
        return tree/("inc/"+rel[len("src/include/"):] if rel.startswith("src/include/") else rel)

    def get(rel):
        p = path(rel)
        return (p if p.is_file() else ROOT/rel).read_bytes().decode("latin-1")

    def put(rel, text):
        p = path(rel)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode("latin-1"))

    n = 0
    for base in ("src", "port", "play"):
        for p in sorted((ROOT/base).rglob("*")):
            if not p.is_file() or p.suffix.lower() not in (".c", ".h"):
                continue
            rel = p.relative_to(ROOT).as_posix()
            text = get(rel)
            if "arena_list" not in text or rel.endswith("level_data.h"):
                continue
            spans = []                                        # bodies of the functions that keep the member spelling
            for item in a.member:
                f, _, func = item.partition(":")
                if f != p.name:
                    continue
                if not func:
                    spans.append((0, len(text)))
                    continue
                m = re.search(r"\b"+re.escape(func)+r"\s*\([^;{]*\)\s*\{", text)
                if not m:
                    raise SystemExit(f"no function {func} in {rel}")
                depth, k = 0, m.end()-1
                while True:
                    depth += text[k] == "{"
                    depth -= text[k] == "}"
                    if not depth:
                        break
                    k += 1
                spans.append((m.start(), k))

            def sub(m):
                nonlocal n
                n += 1
                if m.group(1) == "g_arenas":
                    return "ARENAS" if spans else "arena_list"
                return "LEVEL_DATA."+m.group(1)
            new = re.sub(r"\barena_list\s*\.\s*(g_arenas|scope_main|g_base_palette|g_dti|command_size)\b", sub, text)
            if spans and base == "src":
                k = new.index("#include")
                new = new[:k]+"#define LEVEL_DATA_AS_RECORD\n"+new[k:]
                first = new.index("\n\n", k)                     # give the line back: the file passes __LINE__
                new = new[:first]+new[first+1:]
            if rel == "port/game/storage.c":
                new = new.replace("struct LevelData arena_list;", "struct LevelData level_data;")
            if rel.startswith("play/"):
                new = new.replace("struct LevelData arena_list;", "struct LevelData arena_list_record;")
            if new != text:
                put(rel, new)
    put("src/include/level_data.h", HEADER)
    put("port/include/level_data.h", PORT_HEADER)
    print(f"{n} uses rewritten")


if __name__ == "__main__":
    main()
