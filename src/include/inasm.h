/* The original's inline assembly. Names and arguments: Mac and PS1 symbols (research/inasm/REPORT.md).
   The only file that may define inline routines; its hash is pinned in config/inline_routines.json (D45). */
#ifndef MDK_INASM_H
#define MDK_INASM_H

#include "geometry.h"
#include "bsp.h"

extern float inasm_fistp_temp;

void inasm_MAT_dot(Point3D *a, Point3D *b, float *result);
#pragma aux inasm_MAT_dot = \
    "fld  dword ptr [eax]" \
    "fmul dword ptr [edx]" \
    "fld  dword ptr 4[eax]" \
    "fmul dword ptr 4[edx]" \
    "fld  dword ptr 8[eax]" \
    "fmul dword ptr 8[edx]" \
    "fxch st(1)" \
    "faddp st(2),st" \
    "faddp st(1),st" \
    "fstp dword ptr [ebx]" \
    parm [eax] [edx] [ebx];

void inasm_MAT_planedist(Point3D *point, Plane3D *plane, float *result);
#pragma aux inasm_MAT_planedist = \
    "fld  dword ptr [eax]" \
    "fmul dword ptr [edx]" \
    "fld  dword ptr 4[eax]" \
    "fmul dword ptr 4[edx]" \
    "fld  dword ptr 8[eax]" \
    "fmul dword ptr 8[edx]" \
    "fxch st(1)" \
    "fadd dword ptr 12[edx]" \
    "fxch st(1)" \
    "faddp st(2),st" \
    "faddp st(1),st" \
    "fstp dword ptr [ebx]" \
    parm [eax] [edx] [ebx];

void inasm_MAT_cross(Point3D *a, Point3D *b, Point3D *result);
#pragma aux inasm_MAT_cross = \
    "fld  dword ptr 4[eax]" \
    "fmul dword ptr 8[edx]" \
    "fld  dword ptr 8[eax]" \
    "fmul dword ptr [edx]" \
    "fld  dword ptr [eax]" \
    "fmul dword ptr 4[edx]" \
    "fld  dword ptr 8[eax]" \
    "fmul dword ptr 4[edx]" \
    "fld  dword ptr [eax]" \
    "fmul dword ptr 8[edx]" \
    "fld  dword ptr 4[eax]" \
    "fmul dword ptr [edx]" \
    "fxch st(2)" \
    "fsubp st(5),st" \
    "fsubp st(3),st" \
    "fsubp st(1),st" \
    "fxch st(2)" \
    "fstp dword ptr [ebx]" \
    "fstp dword ptr 4[ebx]" \
    "fstp dword ptr 8[ebx]" \
    parm [eax] [edx] [ebx];

void inasm_MAT_vecmult34(float *mat, Point3D *point, Point3D *result);
#pragma aux inasm_MAT_vecmult34 = \
    "fld  dword ptr [edx]" \
    "fmul dword ptr [eax]" \
    "fld  dword ptr [edx]" \
    "fmul dword ptr 16[eax]" \
    "fld  dword ptr [edx]" \
    "fmul dword ptr 32[eax]" \
    "fld  dword ptr 4[edx]" \
    "fmul dword ptr 4[eax]" \
    "fld  dword ptr 4[edx]" \
    "fmul dword ptr 20[eax]" \
    "fld  dword ptr 4[edx]" \
    "fmul dword ptr 36[eax]" \
    "fxch st(2)" \
    "faddp st(5),st" \
    "faddp st(3),st" \
    "faddp st(1),st" \
    "fld  dword ptr 8[edx]" \
    "fmul dword ptr 8[eax]" \
    "fld  dword ptr 8[edx]" \
    "fmul dword ptr 24[eax]" \
    "fld  dword ptr 8[edx]" \
    "fmul dword ptr 40[eax]" \
    "fxch st(2)" \
    "faddp st(5),st" \
    "faddp st(3),st" \
    "faddp st(1),st" \
    "fxch st(2)" \
    "fadd dword ptr 12[eax]" \
    "fxch st(1)" \
    "fadd dword ptr 28[eax]" \
    "fxch st(2)" \
    "fadd dword ptr 44[eax]" \
    "fxch st(1)" \
    "fstp dword ptr [ebx]" \
    "fstp dword ptr 8[ebx]" \
    "fstp dword ptr 4[ebx]" \
    parm [eax] [edx] [ebx];

/* The same without the translation. */
void inasm_MAT_vecmult34_nt(float *mat, Point3D *point, Point3D *result);
#pragma aux inasm_MAT_vecmult34_nt = \
    "fld  dword ptr [edx]" \
    "fmul dword ptr [eax]" \
    "fld  dword ptr [edx]" \
    "fmul dword ptr 16[eax]" \
    "fld  dword ptr [edx]" \
    "fmul dword ptr 32[eax]" \
    "fld  dword ptr 4[edx]" \
    "fmul dword ptr 4[eax]" \
    "fld  dword ptr 4[edx]" \
    "fmul dword ptr 20[eax]" \
    "fld  dword ptr 4[edx]" \
    "fmul dword ptr 36[eax]" \
    "fxch st(2)" \
    "faddp st(5),st" \
    "faddp st(3),st" \
    "faddp st(1),st" \
    "fld  dword ptr 8[edx]" \
    "fmul dword ptr 8[eax]" \
    "fld  dword ptr 8[edx]" \
    "fmul dword ptr 24[eax]" \
    "fld  dword ptr 8[edx]" \
    "fmul dword ptr 40[eax]" \
    "fxch st(2)" \
    "faddp st(5),st" \
    "faddp st(3),st" \
    "faddp st(1),st" \
    "fxch st(2)" \
    "fstp dword ptr [ebx]" \
    "fstp dword ptr 4[ebx]" \
    "fstp dword ptr 8[ebx]" \
    parm [eax] [edx] [ebx];

/* Rounds to the nearest integer, where a C conversion truncates. */
int inasm_fistp(float value);
#pragma aux inasm_fistp = \
    "mov   inasm_fistp_temp,eax" \
    "fld   inasm_fistp_temp" \
    "fistp inasm_fistp_temp" \
    "mov   eax,inasm_fistp_temp" \
    parm [eax] value [eax];

#endif
