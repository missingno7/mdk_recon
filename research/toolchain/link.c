typedef struct { float x, y, z; } Point;
extern float distanceSquared(const Point *, const Point *);
Point point;
int __stdcall WinMain(void *instance, void *previous, char *line, int show)
{
    return distanceSquared(&point, &point) > 0;
}
