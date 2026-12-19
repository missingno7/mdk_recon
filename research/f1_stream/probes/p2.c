typedef unsigned char byte;
typedef struct ColourTree ColourTree;
typedef struct { byte rgba[4]; } StreamColour;
extern ColourTree tree;
extern byte *light_luts;
extern StreamColour cols[];
void COL_GenerateTransparencyLUT(ColourTree *, byte *, int, byte *);

void get(int *);
void probe(int n)
{
    byte lut[9];
    int i;
    get(&i);
    for (i = 0; i < n; i++) {
        cols[i].rgba[3] = 90;
        cols[i + 64].rgba[3] = 85;
        cols[i + 128].rgba[3] = 80;
        cols[i + 192].rgba[3] = 60;
        cols[i + 256].rgba[3] = 40;
        cols[i + 320].rgba[3] = 15;
        COL_GenerateTransparencyLUT(&tree, lut + 6, 90, light_luts + i * 256);
        COL_GenerateTransparencyLUT(&tree, lut + 6, 85, light_luts + (i + 64) * 256);
        COL_GenerateTransparencyLUT(&tree, lut + 6, 80, light_luts + (i + 128) * 256);
        COL_GenerateTransparencyLUT(&tree, lut + 6, 60, light_luts + (i + 192) * 256);
        COL_GenerateTransparencyLUT(&tree, lut + 6, 40, light_luts + (i + 256) * 256);
        COL_GenerateTransparencyLUT(&tree, lut + 6, 15, light_luts + (i + 320) * 256);
    }
}
