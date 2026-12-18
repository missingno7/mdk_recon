{ /* test remaining product against nz both */
    int count = arena->nhot;
    struct hotspot_struct *h = arena->hotlist;
    float nz;
    for (; count > 0; --count, ++h) {
        if (h->type != 6) continue;
        if (h->param == 0) {
            if (((p->z >= h->area.min.z-5.0f && p->z <= h->area.max.z) ||
                ((p->z < h->area.min.z-5.0f) ^ (last->z < h->area.min.z-5.0f)) ||
                ((p->z < h->area.max.z) ^ (last->z < h->area.max.z))) && ((p->y >= h->area.min.y && p->y <= h->area.max.y) ||
                ((p->y < h->area.min.y) ^ (last->y < h->area.min.y)) ||
                ((p->y < h->area.max.y) ^ (last->y < h->area.max.y))) && p->x < h->area.min.x && last->x >= h->area.min.x)
                return &arena_list.g_arenas[h->id];
        } else if (h->param == 1) {
            if (((p->z >= h->area.min.z-5.0f && p->z <= h->area.max.z) ||
                ((p->z < h->area.min.z-5.0f) ^ (last->z < h->area.min.z-5.0f)) ||
                ((p->z < h->area.max.z) ^ (last->z < h->area.max.z))) && ((p->y >= h->area.min.y && p->y <= h->area.max.y) ||
                ((p->y < h->area.min.y) ^ (last->y < h->area.min.y)) ||
                ((p->y < h->area.max.y) ^ (last->y < h->area.max.y))) && p->x > h->area.min.x && last->x <= h->area.min.x)
                return &arena_list.g_arenas[h->id];
        } else if (h->param == 2) {
            if (((p->z >= h->area.min.z-5.0f && p->z <= h->area.max.z) ||
                ((p->z < h->area.min.z-5.0f) ^ (last->z < h->area.min.z-5.0f)) ||
                ((p->z < h->area.max.z) ^ (last->z < h->area.max.z))) && ((p->x >= h->area.min.x && p->x <= h->area.max.x) ||
                ((p->x < h->area.min.x) ^ (last->x < h->area.min.x)) ||
                ((p->x < h->area.max.x) ^ (last->x < h->area.max.x))) && p->y < h->area.min.y && last->y >= h->area.min.y)
                return &arena_list.g_arenas[h->id];
        } else if (h->param == 3) {
            if (((p->z >= h->area.min.z-5.0f && p->z <= h->area.max.z) ||
                ((p->z < h->area.min.z-5.0f) ^ (last->z < h->area.min.z-5.0f)) ||
                ((p->z < h->area.max.z) ^ (last->z < h->area.max.z))) && ((p->x >= h->area.min.x && p->x <= h->area.max.x) ||
                ((p->x < h->area.min.x) ^ (last->x < h->area.min.x)) ||
                ((p->x < h->area.max.x) ^ (last->x < h->area.max.x))) && p->y > h->area.min.y && last->y <= h->area.min.y)
                return &arena_list.g_arenas[h->id];
        } else if (h->param == 6) {
            if (((p->x >= h->area.min.x && p->x <= h->area.max.x) ||
                ((p->x < h->area.min.x) ^ (last->x < h->area.min.x)) ||
                ((p->x < h->area.max.x) ^ (last->x < h->area.max.x))) && ((p->y >= h->area.min.y && p->y <= h->area.max.y) ||
                ((p->y < h->area.min.y) ^ (last->y < h->area.min.y)) ||
                ((p->y < h->area.max.y) ^ (last->y < h->area.max.y))) && p->z < h->area.min.z-0.5 && last->z >= h->area.min.z-0.5)
                return &arena_list.g_arenas[h->id];
        } else if (h->param == 7) {
            if (((p->x >= h->area.min.x && p->x <= h->area.max.x) ||
                ((p->x < h->area.min.x) ^ (last->x < h->area.min.x)) ||
                ((p->x < h->area.max.x) ^ (last->x < h->area.max.x))) && ((p->y >= h->area.min.y && p->y <= h->area.max.y) ||
                ((p->y < h->area.min.y) ^ (last->y < h->area.min.y)) ||
                ((p->y < h->area.max.y) ^ (last->y < h->area.max.y))) && p->z > h->area.min.z-0.5 && last->z <= h->area.min.z-0.5)
                return &arena_list.g_arenas[h->id];
        } else if (h->param == 5) {
            if (!(((p->z >= h->area.min.z-5.0f && p->z <= h->area.max.z) ||
                ((p->z < h->area.min.z-5.0f) ^ (last->z < h->area.min.z-5.0f)) ||
                ((p->z < h->area.max.z) ^ (last->z < h->area.max.z))) && ((p->x >= h->area.min.x && p->x <= h->area.max.x) ||
                ((p->x < h->area.min.x) ^ (last->x < h->area.min.x)) ||
                ((p->x < h->area.max.x) ^ (last->x < h->area.max.x))) && ((p->y >= h->area.min.y && p->y <= h->area.max.y) ||
                ((p->y < h->area.min.y) ^ (last->y < h->area.min.y)) ||
                ((p->y < h->area.max.y) ^ (last->y < h->area.max.y))))) continue;
            nz = (p->y-h->area.min.y)*(h->area.max.x-h->area.min.x);
            if ((p->x-h->area.min.x)*(h->area.max.y-h->area.min.y) - nz > 0) return &arena_list.g_arenas[h->id];
        } else if (((p->z >= h->area.min.z-5.0f && p->z <= h->area.max.z) ||
                ((p->z < h->area.min.z-5.0f) ^ (last->z < h->area.min.z-5.0f)) ||
                ((p->z < h->area.max.z) ^ (last->z < h->area.max.z))) && ((p->x >= h->area.min.x && p->x <= h->area.max.x) ||
                ((p->x < h->area.min.x) ^ (last->x < h->area.min.x)) ||
                ((p->x < h->area.max.x) ^ (last->x < h->area.max.x))) && ((p->y >= h->area.min.y && p->y <= h->area.max.y) ||
                ((p->y < h->area.min.y) ^ (last->y < h->area.min.y)) ||
                ((p->y < h->area.max.y) ^ (last->y < h->area.max.y)))) {
            {
                float value = p->y-h->area.min.y;
                nz = (value)*(h->area.max.x-h->area.min.x);
            }
            if ((p->x-h->area.min.x)*(h->area.max.y-h->area.min.y) - nz < 0) return &arena_list.g_arenas[h->id];
        }
    }
    return NULL;
}
