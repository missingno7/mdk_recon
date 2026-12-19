#include <string.h>
#include <stdio.h>
#include "materials.h"
#include "mdkmem.h"
#include "setupob.h"
#include "disk.h"

#define MAX_REFS 8

/* A model starts with a count and 16-byte material names. The lookup code expects
 * a compact list with a 10-byte stride in the same buffer. The first copies overlap,
 * so use memmove.
 */
void setup_one_ob(byte *obptr, int isoba, badguy *enemy)
{
    int mn, nmats, ob, nobjs, nrefs;
    char *matnames, *mnptr;
    Object *obj;

    nmats = disk_int(obptr);
    obptr += sizeof(int);
    matnames = (char *)obptr;
    mnptr = matnames;
    for (mn = 0; mn < nmats; mn++) {
        memmove(mnptr, obptr, 10);
        mnptr += 10;
        obptr += 16;
    }
    /* This slot holds matnames on models and blit on sprites. */
    enemy->blit = (matdef *)matnames;
    enemy->nmats = nmats;
    fix_mat_lookup_err(nmats, matnames, &enemy->matlkup);

    /* A single unnamed object has neither a count nor a pivot. */
    if (isoba) {
        nobjs = disk_int(obptr);
        obptr += sizeof(int);
    } else {
        nobjs = 1;
    }
    enemy->numobjs = nobjs;
    /* Keep geometry in the object list allocation, as free_enemy owns
     * only that block. Walk the serialized sizes before expanding it. */
    byte *scan = obptr;
    size_t bytes = nobjs * sizeof(Object);
    for (ob = 0; ob < nobjs; ++ob) {
        if (isoba) scan += 12 + DISK_POINT;
        int nv = disk_int(scan);
        scan += 4 + nv * DISK_POINT;
        int nt = disk_int(scan);
        scan += 4 + nt * DISK_TRIANGLE;
        if (isoba) scan += 2 * DISK_POINT;
        bytes += nv * sizeof(Point3D) + nt * sizeof(Triangle);
    }
    enemy->objlist = obj = MemAllocMsg(bytes, "ol", SOURCE, __LINE__);
    memset(obj, 0, bytes);
    byte *storage = (byte *)(obj + nobjs);
    for (ob = 0; ob < nobjs; ob++) {
        obj = &enemy->objlist[ob];
        if (isoba) {
            memcpy(obj->oname, obptr, sizeof(obj->oname));
            obptr += sizeof(obj->oname);
            obj->pivot = disk_point(obptr);
            obptr += sizeof(Point3D);
        }
        obj->nverts = disk_int(obptr);
        obptr += sizeof(int);
        obj->verts = (Point3D *)storage;
        storage += obj->nverts * sizeof(Point3D);
        for (int v = 0; v < obj->nverts; ++v, obptr += DISK_POINT)
            obj->verts[v] = disk_point(obptr);
        MakeBBox(&obj->bbox, obj->verts, obj->nverts);

        obj->ntris = disk_int(obptr);
        obptr += sizeof(int);
        obj->tris = (Triangle *)storage;
        storage += obj->ntris * sizeof(Triangle);
        for (int t = 0; t < obj->ntris; ++t, obptr += DISK_TRIANGLE)
            obj->tris[t] = disk_triangle(obptr);
        if (isoba)
            obptr += sizeof(BoundBox);
    }

    /* Skip the stored model bounds. */
    obptr += sizeof(BoundBox);
    nrefs = disk_int(obptr);
    obptr += sizeof(int);
    memset(enemy->refs, 0, sizeof(enemy->refs));
    if (nrefs > MAX_REFS) {
        nrefs = MAX_REFS;
        sprintf(diagnostic_buffer, "Too many reference points for %s", enemy->ename);
        debug_error(diagnostic_buffer);
    }
    for (int i = 0; i < nrefs; ++i, obptr += DISK_POINT)
        enemy->refs[i] = disk_point(obptr);

    enemy->HoldPart = 0xff;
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

    count = disk_int(cmdptr);
    if (count > maxenm) {
        debug_error("Overflowed enemy table");
        count = maxenm;
    }
    cmdptr += sizeof(int);
    for (indx = 0; indx < count; indx++) {
        char *p = (char *)cmdptr + 1;
        strcpy(enemy->ename, p);
        cmdptr += *cmdptr + 1;
        offset = disk_int(cmdptr);
        obptr = cmdtab + offset;
        if (!offset) {
            enemy->overlaid = 1;
            enemy->objlist = NULL;
        } else {
            enemy->overlaid = 0;
            isoba = disk_int(obptr);
            obptr += sizeof(int);
            setup_one_ob(obptr, isoba, enemy);
            alloc_enemy(enemy);
        }
        enemy++;
        cmdptr += sizeof(int);
    }
}
