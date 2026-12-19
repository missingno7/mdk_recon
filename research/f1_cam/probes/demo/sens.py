import sys, io, contextlib
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h
base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'demo_calc_camera.c')).read()
tests = {
 'swap costa/sinta decl': [('float costa, sinta,', 'float sinta, costa,')],
 'u v n -> n v u': [('Point3D u, v, n;', 'Point3D n, v, u;')],
 'hgt lookval swapped decl': [('zang, hgt, lookval;', 'zang, lookval, hgt;')],
 'nx*u.x': [('ORTH[0][0] = u.x * nx;', 'ORTH[0][0] = nx * u.x;')],
 'nx * -(dot)': [('ORTH[0][3] = -(u.x * VRP.x + u.y * VRP.y + u.z * VRP.z) * nx;', 'ORTH[0][3] = nx * -(u.x * VRP.x + u.y * VRP.y + u.z * VRP.z);')],
 'dot terms VRP first': [('ORTH[0][3] = -(u.x * VRP.x + u.y * VRP.y + u.z * VRP.z) * nx;', 'ORTH[0][3] = -(VRP.x * u.x + VRP.y * u.y + VRP.z * u.z) * nx;')],
 'climb = climb +': [('climb += g_833d0 * 0.02;', 'climb = climb + g_833d0 * 0.02;')],
 'cross commute': [('u.x = VUP.y * VPN.z - VUP.z * VPN.y;', 'u.x = VPN.z * VUP.y - VUP.z * VPN.y;')],
 'vup commute': [('VUP.x = costa * sinra + sinta * cosra * sinza;', 'VUP.x = sinta * cosra * sinza + costa * sinra;')],
 'vup commute2': [('VUP.x = costa * sinra + sinta * cosra * sinza;', 'VUP.x = sinra * costa + sinta * cosra * sinza;')],
 'mags fn-level': [('float costa, sinta, cosra, sinra, cosza, sinza, nx, ny, nz, zdiff, zang, hgt, lookval;', 'float costa, sinta, cosra, sinra, cosza, sinza, nx, ny, nz, zdiff, zang, hgt, lookval, umag, vmag, nmag;'), ('        float umag, vmag, nmag;\n', '')],
 'v negate *= -1': [('v.x = -v.x;', 'v.x *= -1;')],
 'final order': [('g_e23cc = zang;  g_e23d0 = sinza;', 'g_e23d0 = sinza;  g_e23cc = zang;')],
 'zang assoc': [('zang = g_e2340 + g_e229a - climb * 40.0;', 'zang = g_e2340 + (g_e229a - climb * 40.0);')],
 'nz = -1.0f': [('nz = -1;', 'nz = -1.0f;')],
 '1.0f/': [('nx = 1.0 / (g_e2344 * 0.5f);\n        ny = 1.0 / (g_e2344 * 280.0f', 'nx = 1.0f / (g_e2344 * 0.5f);\n        ny = 1.0 / (g_e2344 * 280.0f')],
 'n = VPN memberwise': [('n = VPN;', 'n.x = VPN.x; n.y = VPN.y; n.z = VPN.z;')],
 'if !sniper nested': [('if (!g_e216c && g_837b8) {', 'if (g_e216c == 0 && g_837b8 != 0) {')],
}
for name, reps in tests.items():
    s = base
    for a, b in reps:
        assert a in s, a
        s = s.replace(a, b, 1)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf): nd = h.compare(s, show=0)
    except Exception as e: nd = 'ERR ' + str(e)[:100]
    print(f'{name:28} differing {nd}')
