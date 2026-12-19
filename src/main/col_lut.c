/* Inferred path: main/col_lut.c. */
#include <string.h>
#include "mdkmem.h"

#define COLOUR_DEPTH 7

#define NODE_COUNT 1352

#pragma pack(1)
typedef struct {
    byte r, g, b, flags;
} Colour;

typedef struct ColourNode {
    byte r, g, b, depth;
    int index;
    struct ColourNode *child[8];
} ColourNode;

typedef struct {
    ColourNode root;
    Colour palette[256];
} ColourTree;
#pragma pack()

static ColourNode *nodes = NULL;
ColourTree bones_palette_tree = { { 127, 127, 127, 0, -1 } };
enum { RED = 1, GREEN = 2, BLUE = 4 };
/* Search the three faces, three edges, then the opposite corner. */
#pragma pack(1)
static struct { byte flip; } neighbours[] = {
    { RED }, { GREEN }, { BLUE },
    { RED | GREEN }, { RED | BLUE }, { GREEN | BLUE },
    { RED | GREEN | BLUE }
};
#pragma pack()
/* The list head uses child[0], just like the other free nodes. */
static ColourNode free_list;

extern byte *memblock_game(int size);
void COL_Reset(void);
void insert_colour(ColourNode *, Colour *, int);
ColourNode *COL_GetNode(void);
int COL_FindColour(ColourNode *, Colour *);

void COL_Init(void)
{
    if (nodes) {
        nodes = NULL;
        free_list.child[0] = NULL;
    }
    nodes = (ColourNode *)memblock_game(NODE_COUNT * sizeof(ColourNode));
    COL_Reset();
}


void COL_Reset(void)
{
    int i;
    for (i = 0; i < NODE_COUNT - 1; i++)
        nodes[i].child[0] = &nodes[i + 1];
    free_list.child[0] = nodes;
    nodes[i].child[0] = NULL;
}

void free_colour_tree(void)
{
    nodes = NULL;
    free_list.child[0] = NULL;
}

void COL_GeneratePaletteTree(ColourTree *tree, Colour *palette)
{
    int i;
    COL_Reset();
    memset(&tree->root, 0, sizeof(ColourNode));
    tree->root.index = -1;
    tree->root.depth = 0;
    tree->root.r = tree->root.g = tree->root.b = 128;
    for (i = 0; i < 256; i++)
        insert_colour(&tree->root, &palette[i], i);
    memcpy(tree->palette, palette, sizeof(tree->palette));
}

void insert_colour(ColourNode *node, Colour *colour, int index)
{
    int octant, step;
    ColourNode *child;
    while (node->depth != COLOUR_DEPTH) {
        octant = 0;
        if (colour->r >= node->r) octant = 1;
        if (colour->g >= node->g) octant |= 2;
        if (colour->b >= node->b) octant |= 4;
        if (!node->child[octant]) {
            child = COL_GetNode();
            node->child[octant] = child;
            if (!child)
                return;
            child->depth = node->depth + 1;
            step = 1 << (7 - child->depth);
            if (octant & 1) child->r = node->r + step;
            else child->r = node->r - step;
            if (octant & 2) child->g = node->g + step;
            else child->g = node->g - step;
            if (octant & 4) child->b = node->b + step;
            else child->b = node->b - step;
        }
        node = node->child[octant];
    }
    node->r = colour->r;
    node->g = colour->g;
    node->b = colour->b;
    node->index = index;
}

ColourNode *free_colour_node(ColourNode *node)
{
    int i;
    for (i = 0; i < 8; i++)
        if (node->child[i])
            node->child[i] = free_colour_node(node->child[i]);
    node->child[0] = free_list.child[0];
    free_list.child[0] = node;
    return NULL;
}

ColourNode *COL_GetNode(void)
{
    ColourNode *node = free_list.child[0];
    if (node) {
        free_list.child[0] = node->child[0];
        memset(node, 0, sizeof(ColourNode));
        node->index = -1;
        return node;
    }
    debug_error("No more colour nodes");
    return NULL;
}

void COL_GenerateTransparencyLUT(ColourTree *tree, Colour *colour, int weight, byte *lut)
{
    int i;
    Colour mix;
    for (i = 0; i < 256; i++) {
        mix.r = (colour->r * weight + tree->palette[i].r * (256 - weight)) >> 8;
        mix.g = (colour->g * weight + tree->palette[i].g * (256 - weight)) >> 8;
        mix.b = (colour->b * weight + tree->palette[i].b * (256 - weight)) >> 8;
        lut[i] = COL_FindColour(&tree->root, &mix);
    }
}

int COL_FindColour(ColourNode *node, Colour *colour)
{
    int octant, i;
    while (node->depth != 7) {
        octant = 0;
        if (colour->r >= node->r) octant = 1;
        if (colour->g >= node->g) octant |= 2;
        if (colour->b >= node->b) octant |= 4;
        if (node->child[octant])
            node = node->child[octant];
        else {
            for (i = 0; i < 7; i++)
                if (node->child[octant ^ neighbours[i].flip]) {
                    node = node->child[octant ^ neighbours[i].flip];
                    break;
                }
            if (i == 7) {
                debug_error("Illegal tree");
                return -1;
            }
        }
    }
    return node->index;
}
