/* Diagnostic callbacks for this MinGW GCC 12 build without libubsan.
 * Link only into the exploratory run. Independently validate with GCC's
 * built-in -fsanitize-undefined-trap-on-error and no custom callbacks. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdatomic.h>

typedef struct { const char *path; unsigned line, column; } Location;
typedef struct { Location site; const void *type; unsigned char log_align, access; } Mismatch;

static void stop(const Location *where, const char *kind)
{
    fprintf(stderr, "UB %s:%u:%u %s\n", where->path, where->line, where->column, kind);
    exit(EXIT_FAILURE);
}

/* Report a recoverable unaligned access once per descriptor. A null or
 * otherwise invalid address, any other UB, or a full log stops the run. */
void __ubsan_handle_type_mismatch_v1(const Mismatch *data, uintptr_t address)
{
    static _Atomic(const Mismatch *) seen[16384];
    const Location *where = &data->site;
    if (data->log_align > 6)
        stop(where, "unknown alignment");
    unsigned alignment = 1u << data->log_align;
    if (!(address & (alignment - 1)))
        stop(where, "other type mismatch");
    size_t i = ((uintptr_t)data >> 4) % 16384;
    for (unsigned n = 0; n < 16384; ++n, i = (i + 1) % 16384) {
        const Mismatch *old = NULL;
        if (atomic_compare_exchange_strong(&seen[i], &old, data)) {
            fprintf(stderr, "UB %s:%u:%u alignment %u\n", where->path, where->line,
                    where->column, alignment);
            return;
        }
        if (old == data)
            return;
    }
    stop(where, "log full");
}

#define STOP(name) void __ubsan_handle_##name(const Location *where, ...) { stop(where, #name); }
STOP(add_overflow)
STOP(sub_overflow)
STOP(mul_overflow)
STOP(negate_overflow)
STOP(divrem_overflow)
STOP(shift_out_of_bounds)
STOP(out_of_bounds)
STOP(pointer_overflow)
STOP(load_invalid_value)
STOP(nonnull_arg)
