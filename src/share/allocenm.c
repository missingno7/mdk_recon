/* PC layout inferred from the clone, based on PS1 badguy and Object. */
#include "chunks.h"
#include "mdkmem.h"





#define FREE(p) mem_free(p, "..\\mdksrc\\" __FILE__, __LINE__)

void free_enemy(badguy *enemy)
{
    if (enemy->objlist) FREE(enemy->objlist);
    enemy->objlist = 0;
    if (enemy->matlkup) FREE(enemy->matlkup);
    enemy->matlkup = 0;
}
/* This entry is empty. make_enemy_clone allocates the clone records. */
void alloc_enemy(badguy *enemy)
{
}

#include <string.h>
#include <stdio.h>



















#include "overlay.h"
#include "namedfile.h"






extern void setup_one_ob(char *, int, badguy *);



#define ALLOC(n, tag) MemAllocMsg(n, tag, "..\\mdksrc\\" __FILE__, __LINE__)

void enemy_resolve(badguy *enemy)
{
    byte *buf = mto_arena_buffer();
    int preceding_entry_count, count, i;
    int *model;
    DirectoryEntry *entry;
    if (!buf) return;
    buf += *(int *)buf + 4;
    preceding_entry_count = *(int *)buf;
    count = ((int *)buf)[1];
    entry = (DirectoryEntry *)(buf + 12) + preceding_entry_count;
    for (i = 0; i < count; i++, entry++)
        if (match_name(enemy->ename, entry->name, 8))
            break;
    if (i == count) return;

    model = (int *)(buf + entry->offset);
    setup_one_ob((char *)(model + 1), *model, enemy);
}
/* model_create_box */

badguy *make_blit_enemy_clone(char *txname, float dx, float dy, float dz)
{
    badguy *newenemy;
    Object *obj;
    Triangle *tri;
    Point3D *pnt;
    int i;
    static int tripnts[12][3] = {
        {0,1,2}, {1,2,3}, {0,4,6}, {0,2,6},
        {0,1,5}, {0,5,4}, {1,5,7}, {1,3,7},
        {3,2,6}, {3,7,6}, {5,4,6}, {5,7,6}
    };

    newenemy = ALLOC(sizeof(badguy), "cen");
    strncpy(newenemy->ename, txname, 9); /* The name must fit with its terminator. */
    newenemy->overlaid = 0;

    newenemy->blit = CHUNK_GetBlit(txname);
    newenemy->matlkup = 0;
    newenemy->nmats = 0;
    newenemy->numobjs = 1;

    /* Triangles follow their object in one allocation. Vertices are
       allocated separately, as they are for a regular clone. */


    obj = newenemy->objlist = ALLOC(sizeof(Object) + 12 * sizeof(Triangle), "cob");
    memset(obj, 0, sizeof(Object));
    newenemy->debris = 0;
    strncpy(obj->oname, txname, 12);
    obj->bbox.min.x = -dx * 0.5;
    obj->bbox.min.y = -dy * 0.5;
    obj->bbox.min.z = -dz * 0.5;
    obj->bbox.max.x = dx * 0.5;
    obj->bbox.max.y = dy * 0.5;
    obj->bbox.max.z = dz * 0.5;

    obj->nverts = 8;
    obj->ntris = 12;
    pnt = obj->verts = ALLOC(8 * sizeof(Point3D), "cpnt");
    tri = obj->tris = (Triangle *)(obj + 1);

    for (i = 0; i < 8; i++, pnt++) {
        if (i & 1)
            pnt->x = dx * 0.5;
        else
            pnt->x = -dx * 0.5;

        if (i & 2)
            pnt->y = dy * 0.5;
        else
            pnt->y = -dy * 0.5;

        if (i & 4)
            pnt->z = dz * 0.5;
        else
            pnt->z = -dz * 0.5;

    }

    /* All faces use the same material and start without UV coordinates. */
    for (i = 0; i < 12; i++, tri++) {
        tri->t1 = tripnts[i][0];
        tri->t2 = tripnts[i][1];
        tri->t3 = tripnts[i][2];

        tri->matindx = -1024;
        tri->tx1.u = tri->tx1.v = tri->tx2.u = tri->tx2.v =
            tri->tx3.u = tri->tx3.v = 0;
        tri->extra.flags = 0;
    }

    return newenemy;
}
/* make_enemy_clone. Closest PS1 body is make_enemy_clone_orig. */

badguy *make_enemy_clone(badguy *enemy)
{
    Object *obj;
    Object *newobj;
    int ob;
    badguy *newenemy;
    char mess[80];

    /* An overlay entry can have a name before its object list is loaded. */
    if (enemy->overlaid && !enemy->objlist) {
        enemy_resolve(enemy);
        if (!enemy->objlist) {
            sprintf(mess, "Failed to resolve overlay alien %s",
                    enemy->ename);
            debug_error(mess);
            return 0;
        }
    }



    newenemy = ALLOC(sizeof(badguy), "cen");
    *newenemy = *enemy;

    /* Clone the objects and vertex arrays. Triangle data and the material lookup are shared. */


    newenemy->objlist = ALLOC(newenemy->numobjs * sizeof(Object), "cob");
    for (ob = 0; ob < enemy->numobjs; ob++) {
        obj = &enemy->objlist[ob];
        newobj = &newenemy->objlist[ob];

        *newobj = *obj;


        newobj->verts = ALLOC(newobj->nverts * sizeof(Point3D), "cvt");
        memcpy(newobj->verts, obj->verts, newobj->nverts * sizeof(Point3D));
    }
    return newenemy;
}

void free_enemy_clone(badguy *enemy)
{
    int ob;
    Object *obj;

    /* Each object owns a private vertex array. */
    if (enemy->objlist) {
        for (ob = 0; ob < enemy->numobjs; ob++) {
            obj = &enemy->objlist[ob];


            FREE(obj->verts);
        }
        FREE(enemy->objlist);
    }
    FREE(enemy);
}

/* PC x87 conversion constants follow tripnts in all three images.
 * Grouped here by layout. Their original source file is unknown.
 * MDK95 adds the second bias before taking the low 32 bits of a double as 16.16. */
float x87_bias_12582912 = 12582912.0f;
float x87_fixed16_bias = 103079215104.0f;
