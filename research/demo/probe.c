typedef struct Node {
    int a, index;
    struct Node *next;
    int rest[7];
} Node;
extern Node *head;
extern void *memset(void *,int,unsigned);
extern void fatal(char *);
Node *take(void) {
    Node *node = head;
    if (node) {
        head = node->next;
        memset(node, 0, sizeof(Node));
        node->index = -1;
        return node;
    }
    fatal("No more colour nodes");
    return 0;
}
int sample(int a,int b,int c,int d) {
    return a*b+c*d;
}
float scale(float a, float b) {
    return a*b+3.0f;
}
typedef unsigned char Byte;
typedef struct RGB { Byte r,g,b,unused; } RGB;
typedef struct Palette { Node root; RGB entries[256]; } Palette;
extern int lookup(Palette *, RGB *);
void blend(Palette *p, RGB *color, int alpha, Byte *out) {
    int i;
    RGB v;
    for (i=0; i<256; i++) {
        v.r = (p->entries[i].r*(256-alpha)+color->r*alpha)>>8;
        v.g = (p->entries[i].g*(256-alpha)+color->g*alpha)>>8;
        v.b = (p->entries[i].b*(256-alpha)+color->b*alpha)>>8;
        out[i] = lookup(p,&v);
    }
}
