/* Independent code-generation probes. Names describe inferred operations. */
unsigned relativeOffset(unsigned address, unsigned base)
{
    if (address < base)
        return (unsigned)-1;
    return address - base;
}

unsigned absoluteOffset(unsigned offset, unsigned base)
{
    if (offset != (unsigned)-1)
        return offset + base;
    return 0;
}

typedef struct { float x, y, z; } Point;
float distanceSquared(const Point *a, const Point *b)
{
    float sum, d;
    d = a->x - b->x;
    sum = d * d;
    d = a->y - b->y;
    sum += d * d;
    d = a->z - b->z;
    sum += d * d;
    return sum;
}

int sameString(const char *a, const char *b)
{
    for (;;) {
        char x = *a++;
        char y = *b++;
        if (!x)
            return !y;
        if (x != y)
            return 0;
    }
}

extern void putByte(int value);
void putBuffer(int count, const unsigned char *p)
{
    while (count-- > 0)
        putByte(*p++);
}

extern void stageOne(int index);
extern void stageTwo(int index);
extern void setEnabled(int value);
void applyIndex(int index)
{
    stageOne(index);
    stageTwo(index);
    setEnabled(1);
}

extern float scale;
void selectScale(int mode)
{
    switch (mode) {
    case 0: scale = 12; break;
    case 1: scale = 20; break;
    case 2: scale = 15; break;
    case 3: scale = 20; break;
    default: scale = 20; break;
    }
}

extern unsigned char *font;
int textWidth(const unsigned char *s)
{
    unsigned char *glyph;
    int width = 0;
    unsigned offset;
    while (*s) {
        offset = ((unsigned *)font)[*s++];
        if (!offset)
            width += 6;
        else {
            glyph = font + offset;
            width += glyph[2];
        }
    }
    return width;
}

extern unsigned char *smallFont;
int smallTextWidth(const unsigned char *s)
{
    unsigned char *glyph;
    int width = 0;
    unsigned offset;
    while (*s) {
        offset = ((unsigned *)smallFont)[*s++];
        if (!offset)
            width += 4;
        else {
            glyph = smallFont + offset;
            width += glyph[2];
        }
    }
    return width;
}
