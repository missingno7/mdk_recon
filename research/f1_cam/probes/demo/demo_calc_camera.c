typedef struct { float x, y, z; } Point3D;
extern short g_e216c, g_837b8;
extern float g_e20c0, g_e20c4, g_e20c8, g_e20d4, g_837ec, g_833d0, g_e233c, g_e2340, g_e229a, g_e23cc, g_e23d0, g_e23d4;
extern Point3D g_e2320, g_e2314, g_e232c;
extern float g_e2348, g_e2338, g_e234c, g_e2344, g_e2350;
extern int g_9a449, g_e216e, g_e2354, g_e2358, g_e2364, g_e2368, g_e235c, g_e2360;
extern float g_e236c[4][4], g_e239c[4][4];
void f_41a8c(void);
void f_31a88(float a, float *s, float *c);
double f_506e4(double);
#define climb g_837ec
#define VRP g_e2314
#define VPN g_e2320
#define VUP g_e232c
#define ORTH g_e236c
#define NORM g_e239c
void calc_camera(void)
{
    float costa, sinta, cosra, sinra, cosza, sinza, nx, ny, nz, zdiff, zang, hgt, lookval;
    Point3D u, v, n;

    if (!g_e216c && g_837b8) {
        f_41a8c();
        return;
    }
    zdiff = g_e20c8 - g_e20d4;
    if (zdiff > 0.5f) zdiff = 0.5f;
    if (zdiff < -0.5f) zdiff = -0.5f;
    climb = climb * 0.97 + zdiff * 0.03;
    if (climb < 0 && zdiff >= 0) {
        climb += g_833d0 * 0.02;
        if (climb > zdiff) climb = zdiff;
    } else if (climb > 0 && zdiff <= 0) {
        climb -= g_833d0 * 0.02;
        if (climb < zdiff) climb = zdiff;
    }
    f_31a88(g_e233c, &sinta, &costa);
    zang = g_e2340 + g_e229a - climb * 40.0;
    f_31a88(zang, &sinza, &cosza);
    g_e23cc = zang;  g_e23d0 = sinza;  g_e23d4 = cosza;
    VPN.x = -sinta * cosza;  VPN.y = -costa * cosza;  VPN.z = sinza;
    lookval = g_e2348 + (7.0 - climb * 3.0f);
    hgt = sinza * 9.0f * (lookval + 11.0);
    VRP.x = g_e20c0 - sinta * 13.0f;
    VRP.y = g_e20c4 - costa * 13.0f;
    VRP.z = g_e20c8 + lookval + hgt;
    if (g_e20c8 + 17.0 > VRP.z) VRP.z = g_e20c8 + 17.0;
    f_31a88(g_e2338 + g_e234c, &sinra, &cosra);
    VUP.x = costa * sinra + sinta * cosra * sinza;
    VUP.y = -sinta * sinra + costa * cosra * sinza;
    VUP.z = cosra * cosza;
    if (g_9a449) {
        nx = 1.0 / (g_e2344 * 0.5f);
        ny = 1.0 / (g_e2344 * 280.0f * (1.0f / 384.0f) * 0.5);
    } else {
        nx = 1.0 / (g_e2344 * 0.5f);
        ny = 1.0 / (g_e2344 * 360.0f * (1.0f / 600.0f) * 0.5);
    }
    nz = -1;
    n = VPN;
    u.x = VUP.y * VPN.z - VUP.z * VPN.y;
    u.y = VUP.z * VPN.x - VUP.x * VPN.z;
    u.z = VUP.x * VPN.y - VUP.y * VPN.x;
    v.x = n.y * u.z - n.z * u.y;
    v.y = n.z * u.x - n.x * u.z;
    v.z = n.x * u.y - n.y * u.x;
    v.x = -v.x;  v.y = -v.y;  v.z = -v.z;
    ORTH[0][0] = u.x * nx;  ORTH[0][1] = u.y * nx;  ORTH[0][2] = u.z * nx;
    ORTH[0][3] = -(u.x * VRP.x + u.y * VRP.y + u.z * VRP.z) * nx;
    ORTH[1][0] = v.x * ny;  ORTH[1][1] = v.y * ny;  ORTH[1][2] = v.z * ny;
    ORTH[1][3] = -(v.x * VRP.x + v.y * VRP.y + v.z * VRP.z) * ny;
    ORTH[2][0] = n.x * nz;  ORTH[2][1] = n.y * nz;  ORTH[2][2] = n.z * nz;
    ORTH[2][3] = -(n.x * VRP.x + n.y * VRP.y + n.z * VRP.z) * nz;
    {
        float umag, vmag, nmag;
        umag = f_506e4(u.x * u.x + u.y * u.y + u.z * u.z);
        vmag = f_506e4(u.x * u.x + u.y * u.y + u.z * u.z);
        nmag = f_506e4(u.x * u.x + u.y * u.y + u.z * u.z);
        NORM[0][0] = u.x * umag;  NORM[0][1] = u.y * umag;  NORM[0][2] = u.z * umag;
        NORM[0][3] = -(u.x * VRP.x + u.y * VRP.y + u.z * VRP.z) * umag;
        NORM[1][0] = v.x * vmag;  NORM[1][1] = v.y * vmag;  NORM[1][2] = v.z * vmag;
        NORM[1][3] = -(v.x * VRP.x + v.y * VRP.y + v.z * VRP.z) * vmag;
        NORM[2][0] = n.x * nmag;  NORM[2][1] = n.y * nmag;  NORM[2][2] = n.z * nmag;
        NORM[2][3] = -(n.x * VRP.x + n.y * VRP.y + n.z * VRP.z) * nmag;
    }
    if (g_e216c && g_e216e) {
        g_e2350 = 1.0f;  g_e2354 = 380;  g_e2358 = 280;
        g_e2364 = 109;  g_e2368 = 79;  g_e235c = 299;  g_e2360 = 219;
    } else {
        g_e2350 = 2.4f;  g_e2354 = 600;  g_e2358 = 360;
        g_e2364 = g_e2368 = 0;  g_e235c = 300;  g_e2360 = 180;
    }
}
