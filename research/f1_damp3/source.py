"""Apply the two sets of division statements to the PS1 body, rebased to today's unit."""
from base import *
ready=Path('candidates/f1_damp3/ready/0046ac4c.c')
def make():
    old='''                    dx = 1.f / DT;
                    oldx *= dx;
                    oldy *= dx;'''
    b=ps.replace(old,'''                    oldx /= DT;
                    oldy /= DT;''')
    assert old in ps and b.count('* 0.03333333333333333')==6
    b=b.replace('* 0.03333333333333333','/ 30.0')
    b=b.replace('    {\n        Point3D offs, frnt', '    /* Sample the ground under both ends of the board. */\n    {\n        Point3D offs, frnt')
    b=b.replace('            tpath_get_point(path, t, &pos);\n            dx', '            /* Find the nearest path time in whole steps, then refine it in fifths. */\n            tpath_get_point(path, t, &pos);\n            dx',1)
    b=b.replace('    if (onfloor) {\n        speed = newvpn', '    /* Reuse speed for the heading error, then the turn rate. */\n    if (onfloor) {\n        speed = newvpn')
    s=full(b)
    prefix=b'/* UNRESOLVED: shape */'
    assert s.count(prefix)==1
    return s.replace(prefix,b'/* Follow the board path and bank the view with the board. */')
if __name__=='__main__':
    ready.parent.mkdir(exist_ok=True,parents=True)
    ready.write_bytes(make())
    print(ready,hashlib.sha256(ready.read_bytes()).hexdigest())
