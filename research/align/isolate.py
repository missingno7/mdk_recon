"""Independent one-axis controls on the compiler spelling of build 99."""
from experiment import *
lf=src.replace(b'\r\n',b'\n')
lines=src.splitlines(keepends=True)
def mix(f):
 return b''.join(l.replace(b'\r\n',b'\n') if f(i,l) else l for i,l in enumerate(lines,1))
def macro(l):
 return re.search(rb'\b[A-Z_]+\([^\r\n]*\)\r\n$',l) is not None
def cases():
 yield 'repeatlf',lf,{}
 yield 'pathlf',lf,dict(folder='elsewhere')
 yield 'envlf',lf,dict(extra=8192)
 yield 'shortlf',lf,dict(rel='x.c')
 yield 'longlf',lf,dict(rel=r'main\other\interpreter_long.c')
 yield 'lf_same_size',lf+b' '*(len(src)-len(lf)),{}
 yield 'lf_space',lf.replace(b'\n',b' \n'),{}
 yield 'lf_macro',mix(lambda i,l:macro(l)),{}
 yield 'lf_other',mix(lambda i,l:not macro(l)),{}
 yield 'lf_def',mix(lambda i,l:i<527),{}
 yield 'lf_uses',mix(lambda i,l:527<=i<=3064),{}
 yield 'lf_stop',mix(lambda i,l:b'STOP_SCRIPT(alien)' in l),{}
 yield 'lf_reads',mix(lambda i,l:b'READ_' in l),{}
 yield 'lf_state',mix(lambda i,l:b'STATE(' in l),{}
 yield 'lf_prefix',mix(lambda i,l:i<=1768),{}
 yield 'lf_post',mix(lambda i,l:i>1768),{}
def test(cases,file):
 crcode=code(archive/'99.obj')
 lfcode=code(out/'reallf.obj')
 rows=[]
 for name,s,opts in cases:
  b,row=run(name,s,**opts)
  row.update(same_code='CRLF' if b==crcode else 'LF' if b==lfcode else 'other',
             equal_interpreter=b[0x8c8:0x19e84]==lfcode[0x8c8:0x19e84],
             name_bytes=b[0x104e9:0x104ee].hex(),table_bytes=b[0x135d9:0x135dc].hex(),
             debug_line_size=len(compare.object_module(out/(name+'.obj')).segments[9].data))
  rows.append(row)
  print(name,*list(row.values())[-6:],flush=True)
 save(file,rows)
def locality():
 for k in [1673,1695,1741,1758,1763]:
  yield f'early{k}',mix(lambda i,l:i<k),{}
  yield f'late{k}',mix(lambda i,l:k<=i<=1767),{}
 for k in ['GET_STATE','SET_STATE','TEST_STATE','READ_VARIABLE']:
  yield 'only'+k,mix(lambda i,l:1673<=i<=1767 and k.encode()+b'(' in l),{}
def prefix():
 for k in [1233,1466,1574,1633]:
  yield f'init{k}',mix(lambda i,l:i<k),{}
  yield f'mid{k}',mix(lambda i,l:k<=i<1673),{}
def narrow():
 for a,b in [(1633,1655),(1655,1673),(1668,1673),(1663,1668),(1655,1663),(1645,1655)]:
  yield f'm{a}_{b}',mix(lambda i,l:a<=i<b),{}
def singles():
 for idx in [(1655,1657),(1659,1661),(1655,1659),(1657,1661),(1655,),(1657,),(1659,),(1661,)]:
  yield 'nl'+'_'.join(map(str,idx)),mix(lambda i,l:i in idx),{}
def styles():
 for style in ['split','join_read','join_break','explicit','action','handler']:
  s=src.decode()
  for num,fn,cond in [(46,'sub_45dbac',43),(197,'sub_45dfac',197)]:
   a=f'case {num}: GET_STATE()'
   b=f'{fn}(alien);'
   c=f'TEST_STATE(alien->action == {cond})'
   tail='break;'
   original=[a,b,c,tail]
   alt=dict(split=[f'case {num}:','GET_STATE()',b,c,tail],
            join_read=[a+' '+b,c,tail],
            join_break=[a,b,c+' '+tail],
            explicit=[a,b,f'if (alien->action == {cond}) SET_STATE()','else ELSE_STATE()',tail],
            action=[a,b,f'TEST_ACTION({cond})',tail],
            handler=[f'case {num}: CHECK_ACTION({fn}, {cond})',tail])[style]
   join='\r\n            '.join
   assert join(original) in s
   s=s.replace(join(original),join(alt))
  if style in ['action','handler']:
   macrodef=('#define TEST_ACTION(id) TEST_STATE(alien->action == (id))' if style=='action' else
             '#define CHECK_ACTION(fn, id) { \\\r\n    GET_STATE() \\\r\n    fn(alien); \\\r\n    TEST_STATE(alien->action == (id)) \\\r\n}')
   s=s.replace('#define READ_SCALAR',macrodef+'\r\n#define READ_SCALAR')
  yield 'form_'+style,s.encode(),{}
def quartet():
 idx=[1655,1657,1659,1661]
 for skip in [0,*idx]:
  yield 'four_except_'+str(skip),mix(lambda i,l:i in idx and i!=skip),{}
 yield 'four_size',b''.join(l.replace(b'\r\n',b'\n') if i in idx else l.replace(b'\r\n',b' \n') if 1655<=i<=1662 else l for i,l in enumerate(lines,1))+b'    ',{}
def wider():
 for style in ['split','explicit','split2']:
  ls=lines.copy()
  for i in [1655,1659,1663,1668]:
   if style=='split' or (style=='split2' and i>=1663):
    ls[i-1]=ls[i-1].replace(b': ',b':\r\n            ')
   if style=='explicit':
    j=i+1 if i<=1659 else i+2
    ls[j]=ls[j].replace(b'TEST_STATE(',b'if (').replace(b')\r\n',b') SET_STATE()\r\n            else ELSE_STATE()\r\n')
  yield 'wide_'+style,b''.join(ls),{}
if __name__=='__main__':
 for batch in sys.argv[1:] or ['cases']:
  if batch=='prepare':
   for name,s in [('reallf',lf),('wide_explicit',dict((k,x) for k,x,_ in wider())['wide_explicit'])]:
    print(name,len(s),sha(s))
    (out/(name+'.c')).write_bytes(s)
   continue
  if batch=='solutions':
   for name in ['reallf','wide_explicit']:
    print(name,run(name,(out/(name+'.c')).read_bytes())[1]['code_sha256'])
   continue
  test(globals()[batch](),('isolate' if batch=='cases' else batch)+'.csv')
