/* Inferred path share/derivs.c from the TU map. No retail source path in this range. */
#include <math.h>

#include "derivs.h"

void CompElementDeriv(float pp, float p, float pn, float *ds, float *dd,
                      float ksm, float ksp, float kdm, float kdp)
{
    float delm = p - pp;
    float delp = pn - p;
    *ds = ksm * delm + ksp * delp;
    *dd = kdm * delm + kdp * delp;
}

static void CompDeriv(PosKey *keyp, PosKey *key, PosKey *keyn)
{
    int i;
    float tm, tmcm, tmcp, bm, bp, cm, cp;
    float ksm, ksp, kdm, kdp, c, dt, fp, fn;

    /* Weight the two frame intervals, blending toward equal spacing. */
    /* The outer key times must differ before taking this reciprocal. */
    dt = 0.5 * (keyn->frame - keyp->frame);
    fp = (key->frame - keyp->frame) * (1.0f / dt);
    fn = (keyn->frame - key->frame) * (1.0f / dt);
    c = fabs(key->cont);
    fp = fp + c - c * fp;
    fn = fn + c - c * fn;

    cm = 1.0 - key->cont;
    tm = 0.5 * (1.0 - key->tens);
    cp = 2.0 - cm;
    bm = 1.0 - key->bias;
    bp = 2.0 - bm;
    tmcm = tm * cm;
    tmcp = tm * cp;
    ksm = tmcm * bp * fp;
    ksp = tmcp * bm * fp;
    kdm = tmcp * bp * fn;
    kdp = tmcm * bm * fn;

    for (i = 0; i < 3; i++)
        CompElementDeriv(keyp->pos[i], key->pos[i], keyn->pos[i],
                         &key->ds[i], &key->dd[i], ksm, ksp, kdm, kdp);
}

void CompAllDerivsClosed(int nkeys, PosKey *keys)
{
    int i;
    CompDeriv(&keys[nkeys - 1], &keys[0], &keys[1]);
    for (i = 1; i < nkeys - 1; i++)
        CompDeriv(&keys[i - 1], &keys[i], &keys[i + 1]);
    CompDeriv(&keys[nkeys - 2], &keys[nkeys - 1], &keys[0]);
}

void CompAllDerivsOpen(int nkeys, PosKey *keys)
{
    int i;
    /* The endpoint calculation requires at least two keys, even when the loop is empty. */
    CompDeriv(&keys[0], &keys[0], &keys[1]);
    for (i = 1; i < nkeys - 1; i++)
        CompDeriv(&keys[i - 1], &keys[i], &keys[i + 1]);
    CompDeriv(&keys[nkeys - 2], &keys[nkeys - 1], &keys[nkeys - 1]);
}
