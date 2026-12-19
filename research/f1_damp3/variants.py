from trace3 import *
def variants():
 b=(R/'probe.c').read_text()
 yield 'base',b
 def edit(*pairs):
  t=b
  for x,y in pairs:
   assert x in t,x
   t=t.replace(x,y)
  return t
 decl='float target = limit;'
 for name,t in [
  ('step',edit(('seconds * 90.f','step'),(decl,decl+'\n    float step = seconds * 90.f;'))),
  ('recip',edit(('d = 1.f / dt;\n        dx *= d;\n        dy *= d;', 'dx *= 1.f / dt;\n        dy *= 1.f / dt;'))),
  ('divide',edit(('d = 1.f / dt;\n        dx *= d;\n        dy *= d;', 'dx /= dt;\n        dy /= dt;'))),
  ('dx_before',edit(('        dx = p[0] - x;\n        dy = p[1] - y;\n        d = 1.f / dt;', '        dx = p[0] - x;\n        dy = p[1] - y;'), ('        actor->idx = t;', '        d = 1.f / dt;\n        actor->idx = t;'))),
  ('across_call',edit(('        d = 1.f / dt;', ''),('    sample(t, p);','    sample(t, p);'),('    t = actor->idx;', '    target = 1.f / dt;\n    t = actor->idx;'),(' *= d;', ' *= target;'))),
  ('pause_short',edit(('(int)t;', '(short)t;'))),
  ('pause_plain',edit(('(int)t;', 't;'))),
  ('roll_plain',edit(('roll -=','roll = roll -'))),
  ('both_plain',edit(('roll -=','roll = roll -'),('roll +=','roll = roll +'))),
  ('pitch_plain',edit(('actor->pitch -=','actor->pitch = actor->pitch -'))),
  ('advance_plain',edit(('t += .2;', 't = t + .2;'))),
  ('retreat_plain',edit(('t -= .2;', 't = t - .2;'))),
  ('float_fine',edit(('.2;', '.2f;'))),
  ('hold_fine',edit(('.2;', 'inc;'),(decl,decl+'\n    double inc = .2;'))),
  ('float_roll',edit(('45.0','45.f'))),
  ('double_pitch',edit(('90.f','90.0'))),
  ('cond_if',edit(('target = actor->angle;', 'if (airborne) target = actor->angle; else target = limit;'))),
  ('cond_expr',edit(('target = actor->angle;', 'target = airborne ? actor->angle : limit;'))),
  ('clamp_expr',edit(('if (roll < target) roll = target;', 'roll = roll < target ? target : roll;'))),
  ('cmp_double',edit(('t != actor->idx','t > 1.5'))),
  ('cmp_float',edit(('t != actor->idx','t > 1.5f'))),
  ('extra_hoist',edit(('target = actor->angle;', 'if (airborne) roll -= seconds * 60.f; else roll += seconds * 60.f; target = actor->angle;'))),
  ('roll_equal',edit(('else if (roll < target) {','else {'))),
  ('roll_chain',edit(('else if (roll < target) {','else {'),('45.0','45.f'))),
  ('mul_before',edit(('t = actor->idx;','target = seconds * 45.0;\n    t = actor->idx;'),('target = actor->angle;','roll += target;\n    target = actor->angle;'))),
  ('cap_before',edit(('t = actor->idx;', 'target = actor->idx;\n    t = target;'),('t != actor->idx','t != target'))),
 ]: yield name,t
if __name__=='__main__':
 v=list(variants())
 src=v[0][1].split('void test')[0]+'\n'.join('void '+k+t.split('void test')[1] for k,t in v)
 rs,folder=observe('mini',src.encode(),fulltu=False)
 assert len(rs)==len(v)
 print('variant rough late total frame constant:index step:index | rough edits | late edits')
 for (k,t),r in zip(v,rs):
  print(k,*summary(r),*[next((i for i,n in enumerate(info(r)[0]) if n['savings']==sv and n['type']==ty),'-') for sv,ty in [(21,11),(3,10)]], '|',' | '.join(diff(rs[0],r))[:220])
