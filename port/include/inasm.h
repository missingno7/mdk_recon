/* Portable definitions in game/inasm.c. */
#ifndef MDK_INASM_H
#define MDK_INASM_H

#include "geometry.h"
#include "bsp.h"

void inasm_MAT_dot(Point3D *a, Point3D *b, float *result);

void inasm_MAT_planedist(Point3D *point, Plane3D *plane, float *result);

void inasm_MAT_cross(Point3D *a, Point3D *b, Point3D *result);

void inasm_MAT_vecmult34(float *mat, Point3D *point, Point3D *result);

/* The same without the translation. */
void inasm_MAT_vecmult34_nt(float *mat, Point3D *point, Point3D *result);

/* Rounds to the nearest integer, where a C conversion truncates. */
int inasm_fistp(float value);

#endif
