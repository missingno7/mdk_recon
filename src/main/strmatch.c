/* Inferred path main/strmatch.c from the TU map. No retail source path in this range. */
#include "archive.h"

int strmatch(char *s1, char *s2)
{
    char c1, c2;

    for (;;) {
        c1 = *s1++;
        c2 = *s2++;
        if (!c1) {
            if (!c2)
                return 1;
            return 0;
        }
        if (c1 != c2)
            return 0;
    }
}

/* PS1 STRMATCH.CPP calls this strnmatch. */
int match_name(char *s1, char *s2, int n)
{
    char c1, c2;

    while (n-- > 0) {
        c1 = *s1++;
        c2 = *s2++;
        if (!c1) {
            if (!c2)
                return 1;
            return 0;
        }
        if (c1 != c2)
            return 0;
    }
    return 1;
}

int strmatchul(char *s1, char *s2)
{
    char c1, c2;

    for (;;) {
        c1 = *s1++ & 0xdf;
        c2 = *s2++ & 0xdf;
        if (!c1) {
            if (!c2)
                return 1;
            return 0;
        }
        if (c1 != c2)
            return 0;
    }
}

int NameMatches(char *s1, char *s2, int n)
{
    char c1, c2;

    while (n-- > 0) {
        c1 = *s1++ & 0xdf;
        c2 = *s2++ & 0xdf;
        if (!c1) {
            if (!c2)
                return 1;
            return 0;
        }
        if (c1 != c2)
            return 0;
    }
    return 1;
}
