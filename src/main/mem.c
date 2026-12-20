#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#include "address.h"
#include "mdkmem.h"

#define BOUNDS 1
#define STATS  2
#define LEAKS  4
#define GUARD  16
#define LIVE   0x12345678UL
#define LEVEL  0x12345679UL
#define ROOT   0x71625344UL
#define FREED  0x33abcdefUL

#pragma pack(1)
typedef struct Packet {
    unsigned int magic, size;
    struct Packet *next, *prev;
    char file[20];
    int line;
} Packet;

static int initialized = 0;
static int options = 0;
static char *guard = "0123456789ABCDEF";
static struct {
    unsigned int largest, totalBytes, currentCount, currentBytes;
    unsigned int maxBytes, totalCount, maxCount;
    Packet root;
} heap;
#pragma pack()
/* MDK95 and 3DFX both leave one word after the heap, before different tables.
   Its purpose and original name are unknown; nothing in this unit reads it. */
static unsigned int unknown_after_heap;

/* No caller in the image: the boundary is reviewed (D51), the name is ours. */
void MemError(int code, char *msg)
{
    debug_error(msg);
}

void MemBreak(void)
{
}

void MemCheckBounds(Packet *p)
{
    char msg[80];
    char *edge, *data;
    if (!options || !(options & BOUNDS))
        return;
    edge = (char *)(p + 1);
    data = edge + GUARD;
    if (memcmp(edge, guard, GUARD)) {
        sprintf(msg, "Crpt strt pkt sz/ad %lu/" ADDRESS_HEX, (unsigned long)p->size, (Address)data);
        debug_error(msg);
        sprintf(msg, "  from %s line %d", p->file, p->line);
        debug_error(msg);
        memcpy(edge, guard, GUARD);
        MemBreak();
    }
    edge += p->size + GUARD;
    if (memcmp(edge, guard, GUARD)) {
        sprintf(msg, "Crpt end pkt sz/ad %lu/" ADDRESS_HEX, (unsigned long)p->size, (Address)data);
        debug_error(msg);
        sprintf(msg, "  from %s line %d", p->file, p->line);
        debug_error(msg);
        memcpy(edge, guard, GUARD);
        MemBreak();
    }
}

int MemVfy(Packet *p)
{
    char msg[80];
    char *data;
    if (!options)
        return 1;
    data = (char *)(p + 1);
    if (p->magic != LIVE && p->magic != LEVEL) {
        if (options & BOUNDS)
            data += GUARD;
        sprintf(msg, "MemVfy: Bad magic " ADDRESS_HEX, (Address)data);
        debug_error(msg);
        sprintf(msg, "  from %s line %d", p->file, p->line);
        debug_error(msg);
        MemBreak();
        return 0;
    }
    if (options & BOUNDS)
        MemCheckBounds(p);
    return 1;
}

void MemCheckAll(void)
{
    Packet *p;
    if (!options)
        return;
    for (p = heap.root.next; p->magic != ROOT; p = p->next)
        if (!MemVfy(p))
            break;
}

void MemCheckAlloc(void *p, char *what)
{
    char msg[100];
    if (!p) {
        sprintf(msg, "No memory for %s - exiting", what);
        debug_error(msg);
        QuitGame(1);
    }
}

void MemInit(int flags)
{
    if (initialized) {
        debug_error("MemInit: Multiple calls to initialization");
        return;
    }
    initialized = 1;
    options = flags;
    heap.root.magic = ROOT;
    heap.root.size = 0;
    heap.root.next = &heap.root;
    heap.root.prev = &heap.root;
    heap.totalCount = 0;
    heap.maxCount = 0;
    heap.totalBytes = 0;
    heap.maxBytes = 0;
    heap.largest = 0;
    heap.currentCount = 0;
    heap.currentBytes = 0;
}

void MemTerm(void)
{
    Packet *p;
    int first;
    char *data;
    MemCheckAll();
    if (options & LEAKS) {
        first = 1;
        for (p = heap.root.next; p->magic != ROOT; p = p->next) {
            if (first) {
                fprintf(stderr, "Unfreed memory found...\n");
                first = 0;
            }
            data = (char *)(p + 1);
            if (options & BOUNDS)
                data += GUARD;
            fprintf(stderr, "Memory block size %lu at " ADDRESS_HEX "\n", (unsigned long)p->size, (Address)data);
            fprintf(stderr, "  from MemAlloc in %s at line %d\n", p->file, p->line);
        }
    }
}

#define KIND(m) ((m) == LEVEL ? "Level" : (m) == LIVE ? "Mem" : "?")

void MemStats(void)
{
    Packet *p;
    char msg[100];
    if (options & STATS) {
        sprintf(msg, "  Total # of allocations  : %8lu", (unsigned long)heap.totalCount);
        debug_error(msg);
        sprintf(msg, "  Max simultaneous allocs : %8lu", (unsigned long)heap.maxCount);
        debug_error(msg);
        sprintf(msg, "  Total allocated bytes   : %8lu", (unsigned long)heap.totalBytes);
        debug_error(msg);
        sprintf(msg, "  Max simultaneous bytes  : %8lu", (unsigned long)heap.maxBytes);
        debug_error(msg);
        sprintf(msg, "  Largest allocation      : %8lu", (unsigned long)heap.largest);
        debug_error(msg);
        sprintf(msg, "  Current allocated bytes : %8lu", (unsigned long)heap.currentBytes);
        debug_error(msg);
        sprintf(msg, "  Current allocs          : %8lu", (unsigned long)heap.currentCount);
        debug_error(msg);
    }
    for (p = heap.root.next; p->magic != ROOT; p = p->next) {
        char *type = KIND(p->magic);
        sprintf(msg, "%8d from %s line %d : %s", (int)p->size, p->file, p->line, type);
        debug_error(msg);
    }
}

void MemBaseName(int len, char *out, char *path)
{
    char *start = path;
    char *end = path + strlen(path) - 1;
    char *p;
    for (p = path; *p; p++) {
        if (*p == '\\' || *p == ':')
            start = p + 1;
        if (*p == '.')
            end = p - 1;
    }
    if (end < start)
        end = path + strlen(path) - 1;
    if (end - start + 1 >= len)
        end = start + len - 2;
    memcpy(out, start, end - start + 1);
    out[end - start + 1] = 0;
}

void *MemAlloc(unsigned int size, char *file, unsigned short line)
{
    Packet *p;
    unsigned int bytes;
    char *data;

    if (!initialized)
        MemInit(0);
    if (!size)
        return NULL;
    if (!options)
        return malloc(size);

    /* Failed allocations still count toward the heap statistics. */
    ++heap.totalCount;
    if (++heap.currentCount > heap.maxCount)
        heap.maxCount = heap.currentCount;
    heap.totalBytes += size;
    heap.currentBytes += size;
    if (heap.currentBytes > heap.maxBytes)
        heap.maxBytes = heap.currentBytes;
    if (size > heap.largest)
        heap.largest = size;

    bytes = size;
    if (options & BOUNDS)
        bytes += 2 * GUARD;
    bytes += sizeof(Packet);
    p = malloc(bytes);
    if (!p)
        return NULL;

    p->magic = LIVE;
    p->size = size;
    MemBaseName(sizeof(p->file), p->file, file);
    p->line = line;
    p->next = &heap.root;
    p->prev = heap.root.prev;
    heap.root.prev->next = p;
    heap.root.prev = p;
    data = (char *)(p + 1);
    if (options & BOUNDS) {
        memcpy(data, guard, GUARD);
        memcpy(data + GUARD + size, guard, GUARD);
        data += GUARD;
    }
    return data;
}

void *MemAllocLevel(unsigned int size, char *file, unsigned short line)
{
    Packet *p;
    unsigned int bytes;
    char *data;

    if (!initialized)
        MemInit(0);
    if (!size)
        return NULL;
    if (!options)
        return malloc(size);

    /* Failed allocations still count toward the heap statistics. */
    ++heap.totalCount;
    if (++heap.currentCount > heap.maxCount)
        heap.maxCount = heap.currentCount;
    heap.totalBytes += size;
    heap.currentBytes += size;
    if (heap.currentBytes > heap.maxBytes)
        heap.maxBytes = heap.currentBytes;
    if (size > heap.largest)
        heap.largest = size;

    bytes = size;
    if (options & BOUNDS)
        bytes += 2 * GUARD;
    bytes += sizeof(Packet);
    p = malloc(bytes);
    if (!p)
        return NULL;

    p->magic = LEVEL;
    p->size = size;
    MemBaseName(sizeof(p->file), p->file, file);
    p->line = line;
    p->next = &heap.root;
    p->prev = heap.root.prev;
    heap.root.prev->next = p;
    heap.root.prev = p;
    data = (char *)(p + 1);
    if (options & BOUNDS) {
        memcpy(data, guard, GUARD);
        memcpy(data + GUARD + size, guard, GUARD);
        data += GUARD;
    }
    return data;
}

void mem_free(void *data, char *file, unsigned short line)
{
    Packet *p;
    char *ptr;
    if (!initialized)
        MemInit(0);
    if (!data)
        return;
    if (!options) {
        free(data);
        return;
    }
    ptr = data;
    if (options & BOUNDS)
        ptr -= GUARD;
    ptr -= sizeof(Packet);
    p = (Packet *)ptr;
    if (!MemVfy(p))
        return;
    --heap.currentCount;
    heap.currentBytes -= p->size;
    p->prev->next = p->next;
    p->next->prev = p->prev;
    p->magic = FREED;
    free(p);
}

void LevelFree(void *data, char *file, unsigned short line)
{
    mem_free(data, file, line);
}

void *MemAllocMsg(unsigned int size, char *what, char *file, unsigned short line)
{
    char msg[200];
    void *p = MemAlloc(size, file, line);
    if (!p) {
        sprintf(msg, "No memory for %s (%ld bytes)(%s:%d)", what, (long)size, file, line);
        debug_error(msg);
        QuitGame(999);
    }
    return p;
}

void *MemAllocLevelMsg(unsigned int size, char *what, char *file, unsigned short line)
{
    char msg[200];
    void *p = MemAllocLevel(size, file, line);
    if (!p) {
        sprintf(msg, "No memory for %s (%ld bytes)(%s:%d)", what, (long)size, file, line);
        debug_error(msg);
        QuitGame(999);
    }
    return p;
}

#pragma pack(1)
typedef struct {
    unsigned int size;
    char *file;
    int line;
    Address address;
    unsigned int magic;
} MemRecord;
#pragma pack()

int MemCompare(const void *a, const void *b)
{
    /* The original assumes the address difference fits in an int. */
    return ((const MemRecord *)a)->address - ((const MemRecord *)b)->address;
}

void MemDump(char *filename)
{
    MemRecord *records;
    Packet *p;
    int n, i;
    FILE *f;
    if (!options)
        return;
    n = 0;
    for (p = heap.root.next; p->magic != ROOT; p = p->next)
        n++;
    if (!n)
        return;
    records = malloc(n * sizeof(MemRecord));
    if (!records)
        return;
    n = 0;
    for (p = heap.root.next; p->magic != ROOT; p = p->next) {
        records[n].size = p->size;
        records[n].magic = p->magic;
        records[n].file = p->file;
        records[n].line = p->line;
        /* Dumps skip the guard even when bounds checking is off. */
        records[n].address = (Address)((char *)(p + 1) + GUARD);
        n++;
    }
    qsort(records, n, sizeof(MemRecord), MemCompare);
    f = fopen(filename, "wt");
    if (!f)
        return; /* The original leaks records on this path. */
    for (i = 0; i < n; i++) {
        char *type = KIND(records[i].magic);
        fprintf(f, ADDRESS_PADDED " : %7d : %s:%d : %s\n", records[i].address,
                (int)records[i].size, records[i].file, records[i].line, type);
    }
    fclose(f);
    free(records);
}
