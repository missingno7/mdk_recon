# parse_command_line_ (004026d0): cause found, not accepted

The repaired search reached identical bytes with a mechanical form (2026-12-16, 207,036 versions; 3.4 million had failed before). Reduced by hand, one thing matters:

    if (!*cmd)
        break;
    c = *cmd;
    end = cmd;
    *end = c;          /* stores what is already there; the compiler removes it */
    while (*end && !isspace(*end))
        end++;

The type of `c` does not matter, nor does the form of the end of the loop. The test must read `*cmd` itself, not `c`. Without the store: 10, as before.

Not published: the store has no effect and nothing shows that the original had it (D25a, D41). 4,050 forms around it and 15,552 plain forms (loops, tests, types, restoring the byte in other ways) do not reach 0 without it.
To look for: a reason why the original stores the first byte of a word back, for example a restore of the cut byte that also runs for the first word, or code left over from handling quotes.
Scripts: parse_command_line_causes.py, parse_command_line_natural.py.
