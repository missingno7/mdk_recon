#include <string.h>
#include <stdio.h>
#include "level.h"
#include "mdkmem.h"
#include "setupob.h"

#define MAX_REFS 8

/* A model starts with a count and 16-byte material names. The lookup code expects
 * a compact list with a 10-byte stride in the same buffer. The first copies overlap,
 * and the original uses memcpy there too.
 */
void setup_one_ob(byte *obptr, int isoba, badguy *enemy)
{
    int mn, nmats, ob, nobjs, nrefs;
    char *matnames, *mnptr;
    Object *obj;

    nmats = *(int *)obptr;
    obptr += sizeof(int);
    matnames = (char *)obptr;
    mnptr = matnames;
    for (mn = 0; mn < nmats; mn++) { /* The original memcpy can copy overlapping names. */
        memcpy(mnptr, obptr, OBJECT_LOOKUP_NAME_BYTES);
        mnptr += OBJECT_LOOKUP_NAME_BYTES;
        obptr += OBJECT_FILE_NAME_BYTES;
    }
    /* This slot holds matnames on models and blit on sprites. */
    enemy->blit = (matdef *)matnames;
    enemy->nmats = nmats;
    fix_mat_lookup_err(nmats, matnames, &enemy->matlkup);

    /* A single unnamed object has neither a count nor a pivot. */
    if (isoba) {
        nobjs = *(int *)obptr;
        obptr += sizeof(int);
    } else {
        nobjs = 1;
    }
    enemy->numobjs = nobjs;

/* Keep this gap for the original allocation diagnostic line number. */





    enemy->objlist = obj = MemAllocMsg(nobjs * sizeof(Object), "ol", SOURCE, __LINE__);
    memset(obj, 0, nobjs * sizeof(Object));
    for (ob = 0; ob < nobjs; ob++) {
        obj = &enemy->objlist[ob];
        if (isoba) {
            memcpy(obj->oname, obptr, sizeof(obj->oname));
            obptr += sizeof(obj->oname);
            memcpy(&obj->pivot, obptr, sizeof(Point3D));
            obptr += sizeof(Point3D);
        }
        obj->nverts = *(int *)obptr;
        obptr += sizeof(int);
        obj->verts = (Point3D *)obptr;
        obptr = (byte *)((float *)obptr + 3 * obj->nverts);
        MakeBBox(&obj->bbox, obj->verts, obj->nverts);

        obj->ntris = *(int *)obptr;
        obptr += sizeof(int);
        obj->tris = (Triangle *)obptr;
        obptr += obj->ntris * sizeof(Triangle);
        if (isoba)
            obptr += sizeof(BoundBox);
    }

    /* Skip the stored model bounds. */
    obptr += sizeof(BoundBox);
    nrefs = *(int *)obptr;
    obptr += sizeof(int);
    memset(enemy->refs, 0, sizeof(enemy->refs));
    if (nrefs > MAX_REFS) {
        nrefs = MAX_REFS;
        sprintf(diagnostic_buffer, "Too many reference points for %s", enemy->ename);
        debug_error(diagnostic_buffer);
    }
    if (nrefs > 0)
        memcpy(enemy->refs, obptr, nrefs * sizeof(Point3D));

    enemy->HoldPart = NO_HOLD_PART;
    enemy->AttachParts = 0;
    for (ob = 0; ob < nobjs; ob++) {
        obj = &enemy->objlist[ob];
        if (strmatch(obj->oname, "XG1_BODY"))
            enemy->HoldPart = ob;
        else if (strmatch(obj->oname, "XG1_HEAD"))
            enemy->AttachParts |= 1 << ob;
    }
}

void setup_all_ob(byte *cmdtab, byte *cmdptr, int maxenm, badguy *enemies)
{
    int indx, count, offset, isoba;
    byte *obptr;
    badguy *enemy = enemies;

    count = *(int *)cmdptr;
    if (count > maxenm) {
        debug_error("Overflowed enemy table");
        count = maxenm;
    }
    cmdptr += sizeof(int);
    for (indx = 0; indx < count; indx++) {
        char *p = (char *)cmdptr + 1;
        strcpy(enemy->ename, p);
        cmdptr += *cmdptr + 1;
        offset = *(int *)cmdptr;
        obptr = cmdtab + offset;
        if (!offset) {
            enemy->overlaid = 1;
            enemy->objlist = NULL;
        } else {
            enemy->overlaid = 0;
            isoba = *(int *)obptr;
            obptr += sizeof(int);
            setup_one_ob(obptr, isoba, enemy);
            alloc_enemy(enemy);
        }
        enemy++;
        cmdptr += sizeof(int);
    }
}
