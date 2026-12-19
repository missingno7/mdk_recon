/* Inferred path main/password_shift.c from the TU map. No retail source path in this range. */
#include "archive.h"

#include <ctype.h>

#define PASSWORD_SHIFT_STEP 7
#define PASSWORD_INITIAL_SHIFT 3

void password_shift(int length, char *src, char *dest)
{
    int shift;

    src += length - 1;
    dest += length;
    shift = PASSWORD_INITIAL_SHIFT;
    *dest-- = 0;
    while (length-- > 0) {
        int c = *src--;
        if (isalpha(c)) {
            c = tolower(c);
            c = (c - 'a' + shift) % 26 + 'a';
        } else if (isdigit(c)) {
            c = (c - '0' + shift) % 10 + '0';
        }
        *dest-- = c;
        shift += PASSWORD_SHIFT_STEP;
    }
}
