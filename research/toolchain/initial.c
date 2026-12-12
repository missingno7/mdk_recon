/* Independent code-generation probes. Names describe inferred operations. */
unsigned relativeOffset(unsigned address, unsigned base)
{
    if (address < base)
        return (unsigned)-1;
    return address - base;
}

unsigned absoluteOffset(unsigned offset, unsigned base)
{
    if (offset == (unsigned)-1)
        return 0;
    return base + offset;
}

typedef struct { float x, y, z; } Point;
float distanceSquared(const Point *a, const Point *b)
{
    float dx = a->x - b->x;
    float dy = a->y - b->y;
    float dz = a->z - b->z;
    return dx * dx + dy * dy + dz * dz;
}

