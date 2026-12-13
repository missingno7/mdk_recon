"""Vary one property at a time around vm02's tiny80 TU."""
from experiment import *
import capstone
from elftools.dwarf.structs import DWARFStructs
from elftools.dwarf.lineprogram import LineProgram
from io import BytesIO
def dw(n):
 m=compare.object_module(out/(n+'.obj'))
 d=bytes(next(x for x in m.segments if x and x.name=='.debug_line').data)
 stream=BytesIO(d)
 st=DWARFStructs(little_endian=True,dwarf_format=32,address_size=4,dwarf_version=2)
 header=st.Dwarf_lineprog_header.parse_stream(stream)
 t=LineProgram(header,stream,st,stream.tell(),len(d))
 return {e.state.address:e.state.line for e in t.get_entries() if e.state}
def variants():
 s=(archive/'tiny80.c').read_text()
 a='void bump(int *p) { ++*p; }\n'
 b='int nonzero(int x) { return x != 0; }\n'
 for k,x in [('before',a+s),('after',s+a),('ab',a+b+s),('ba',b+a+s)]:
  yield k,x,{}
 proto='void gosub_error(Actor *);\nextern unsigned char *command_table;'
 yield 'protorev',s.replace(proto,'\n'.join(reversed(proto.splitlines()))),{}
 yield 'localrev',s.replace('state_cmd, tag','tag, state_cmd'),{}
 for count in range(1,5):
  yield 'stmt'+str(count),s.replace('    switch(op)','    ++alien->depth;\n'*count+'    switch(op)'),{}
 yield 'pairs79',s.replace('SIXTEEN(144)','EIGHT(144) FOUR(152) PAIR(156)'),{}
 yield 'pairs81',s.replace('SIXTEEN(144)','SIXTEEN(144) PAIR(160)'),{}
 for k in (3,10,14,15,16,17,18,19,20,23,24,28,29,30,31,32,33,36,37):
  yield 'path'+str(k),s,dict(rel='p'*(k-2)+'.c')
 yield 'longcopy',s,dict(rel=r'main\other\interpreter_long.c')
 yield 'subdir',s,dict(folder='elsewhere',rel=r'main\other\interpreter_long.c')
 yield 'big_env',s,dict(extra=8192,rel=r'main\other\interpreter_long.c')
def inspect(name):
 m=compare.object_module(out/(name+'.obj'))
 b=bytes(m.segments[1].data)
 start=next(z for k,y,z,_ in m.publics if k=='parse_')
 stop=min([z for k,y,z,_ in m.publics if y==1 and z>start]+[len(b)])
 ins=list(capstone.Cs(3,4).disasm(b[start:stop],start))
 # parse_ is straight code with the dispatch table *before* it. Exclude trailing inter-function fill.
 end=max(i.address+i.size for i in ins if i.mnemonic=='ret')
 pads=[(i.address,i.bytes.hex()) for i in ins if i.address<end and i.bytes.hex() in ('90','8bc0','8d4000') and (i.address+i.size)%4==0]
 return dict(parse_pc=hex(start),parse_bytes=end-start,pad_count=len(pads),fill_size=sum(len(p)//2 for a,p in pads),
             offsets=' '.join(hex(a-start) for a,p in pads),object_pcs=' '.join(hex(a) for a,p in pads),fills=' '.join(p for a,p in pads))
def marks():
 s=b'''#define READ(x) { x = *p++; if (x == 0) x = *p++; }
int next(int *p) {
    int value;
    READ(value)
    return value;
}
'''
 items=[]
 for k,end in [('crlf',b'\r\n'),('lf',b'\n'),('space',b' \n'),('tab',b'\t\n')]:
  u=s.replace(b'\n',b'\r\n').replace(b'READ(value)\r\n',b'READ(value)'+end)
  name='mark'+k
  b,r=run(name,u)
  items.append(dict(name=name,bytes=len(u),code=b.hex(),lines=str({hex(x):y for x,y in dw(name).items()})))
 save('markers.csv',items)
 print(items)
def main():
 rows=[]
 for r in csv.DictReader(open(lane/'controls.csv')):
  if not r['name'].startswith('tiny'):continue
  rows.append(dict(name=r['name'],path_len=len(r'main\tr_alcmd.c') if r['name'] not in ('tinyshort','tinylong') else (3 if r['name']=='tinyshort' else 29),source_size=r['source_size'],code_sha256=r['code_sha256'],**inspect(r['name'])))
 for k,s,params in variants():
  name='sm_'+k
  b,r=run(name,s,**params)
  rows.append(dict(name=name,path_len=len(params.get('rel',r'main\tr_alcmd.c')),source_size=r['source_size'],code_sha256=r['code_sha256'],**inspect(name)))
 save('small.csv',rows)
 for row in rows:print(row['name'],row['source_size'],row['path_len'],row['parse_pc'],row['fill_size'],row['offsets'])
 marks()
if __name__=='__main__':main()
