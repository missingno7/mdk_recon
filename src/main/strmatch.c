/* Fixed-width and case-folded comparisons for resource names.
 * The PC unit path is inferred from the translation-unit map. */
#include "archive.h"

int strmatch(const char *s1, const char *s2)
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
int match_name(const char *s1, const char *s2, int n)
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

int strmatchul(const char *s1, const char *s2)
{
    char c1, c2;

    for (;;) {
        /* The original bit mask also clears bit 5 in digits and turns spaces into terminators. */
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

int NameMatches(const char *s1, const char *s2, int n)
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
