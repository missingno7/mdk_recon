{
    int nhot = arena->nhot;
    struct hotspot_struct *h = arena->hotlist; float nz;
    for (; nhot > 0; nhot--, h++) {
        if (h->type != 6) continue;
        if (h->param == 0) {
            if (SPANS(p->z, last->z, h->area.min.z - 5.0f, h->area.max.z, <=) && THROUGH_Y && p->x < h->area.min.x && last->x >= h->area.min.x) return &arena_list.g_arenas[h->id];
        } else if (h->param == 1) {
            if (SPANS(p->z, last->z, h->area.min.z - 5.0f, h->area.max.z, <=) && THROUGH_Y && p->x > h->area.min.x && last->x <= h->area.min.x) return &arena_list.g_arenas[h->id];
        } else if (h->param == 2) {
            if (SPANS(p->z, last->z, h->area.min.z - 5.0f, h->area.max.z, <=) && SPANS(p->x, last->x, h->area.min.x, h->area.max.x, <=) && p->y < h->area.min.y && last->y >= h->area.min.y) return &arena_list.g_arenas[h->id];
        } else if (h->param == 3) {
            if (SPANS(p->z, last->z, h->area.min.z - 5.0f, h->area.max.z, <=) && SPANS(p->x, last->x, h->area.min.x, h->area.max.x, <=) && p->y > h->area.min.y && last->y <= h->area.min.y) return &arena_list.g_arenas[h->id];
        } else if (h->param == 6) {
            if (SPANS(p->x, last->x, h->area.min.x, h->area.max.x, <=) && THROUGH_Y && p->z < h->area.min.z - 0.5 && last->z >= h->area.min.z - 0.5) return &arena_list.g_arenas[h->id];
        } else if (h->param == 7) {
            if (SPANS(p->x, last->x, h->area.min.x, h->area.max.x, <=) && THROUGH_Y && p->z > h->area.min.z - 0.5 && last->z <= h->area.min.z - 0.5) return &arena_list.g_arenas[h->id];
        } else if (h->param == 5) {
            if (SPANS(p->z, last->z, h->area.min.z - 5.0f, h->area.max.z, <=) && SPANS(p->x, last->x, h->area.min.x, h->area.max.x, <=) && THROUGH_Y) {
                nz = (h->area.max.y - h->area.min.y) * (p->x - h->area.min.x) - (p->y - h->area.min.y) * (h->area.max.x - h->area.min.x); if (nz > 0) return &arena_list.g_arenas[h->id];
            }
        } else {
            if (SPANS(p->z, last->z, h->area.min.z - 5.0f, h->area.max.z, <=) && SPANS(p->x, last->x, h->area.min.x, h->area.max.x, <=) && THROUGH_Y) {
                nz = (h->area.max.y - h->area.min.y) * (p->x - h->area.min.x) - (p->y - h->area.min.y) * (h->area.max.x - h->area.min.x); if (nz < 0) return &arena_list.g_arenas[h->id];
            }
        }
    }
    return NULL;


}
