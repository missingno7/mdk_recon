from probe import *
import pe,capstone as c,collections
def read(n):return list(csv.DictReader(open('research/'+n+'.csv',encoding='utf8')))
mac={r['name']:r['params'] for r in read('mac/functions')}
im=pe.load()
md=c.Cs(c.CS_ARCH_X86,c.CS_MODE_32);md.detail=True
funcs={r['va']:r for r in json.load(open('config/functions.json'))['functions']}
sites=collections.defaultdict(list)
for r in read('mac/pc_types'):
 n=r['mac_name'];typ=r['type'];v=r['pc_va']
 if v not in funcs or r['confidence']!='high' or mac.get(n,'').split(',')[0]!=typ+' *':continue
 start=int(v,16);end=int(funcs[v]['code_end'],16)
 regs={'eax'}
 for i in md.disasm(im.read_va(start,end-start),start):
  if i.mnemonic.startswith(('call','j','ret','loop')):break
  op=i.operands
  for x in op:
   if x.type==c.x86.X86_OP_MEM and i.reg_name(x.mem.base) in regs and not x.mem.index and x.mem.disp>=0 and i.mnemonic!='lea':
    sites[typ,x.mem.disp].append(f'{i.address:08x} {i.mnemonic} {i.op_str} ({n} arg1 hypothesis)')
  copy=len(op)==2 and i.mnemonic=='mov' and all(o.type==1 for o in op) and op[1].size==4 and i.reg_name(op[1].reg) in regs
  for j in i.regs_access()[1]:
   z=i.reg_name(j)
   for a in regs.copy():
    if z in (a,a[1:],a[1]+'l',a[1]+'h'):regs.remove(a)
  if copy:regs.add(i.reg_name(op[0].reg))
  if not regs:break
if __name__=='__main__':
 for k,v in sites.items():
  if k[0] in ('bullet_data','alien_data','chunk','AlienAnim') and ('word ptr' in v[0] or 'byte ptr' in v[0]):print(k,v[0])
 for a,z in [(0x4462f4,30),(0x406f6c,26)]:
  for i in md.disasm(im.read_va(a,z),a):print(hex(i.address),i.mnemonic,i.op_str)
