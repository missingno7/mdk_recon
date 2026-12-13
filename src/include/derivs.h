#ifndef MDK_DERIVS_H
#define MDK_DERIVS_H

#pragma pack(1)
typedef struct {
    int frame, flag;
    float cont, tens, bias, easeto, easefrom;
    float pos[3], ds[3], dd[3];
} PosKey;
#pragma pack()

void CompAllDerivsClosed(int, PosKey *);
void CompAllDerivsOpen(int nkeys, PosKey *keys);

#endif
