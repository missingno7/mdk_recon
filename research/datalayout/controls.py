"""One-axis controls and link permutation experiment."""
from probe import *
from layout_model import *
import itertools,re,pe

def phase(src,flags=()):
    names=sorted(['dlprobe_'+str(i) for i in range(40)], key=bucket)
    actual=[x for x in bss(cc(src+'\n'+'\n'.join('int '+n+';' for n in names),flags)) if x in names]
    matches=[i for i in range(25) if sorted(names,key=lambda n:key(n,4,i+names.index(n)))==actual]
    result,=matches
    return result

def capture(src,flags=()):
    m=cc(src,flags)
    return dict(source=src,flags=flags,
        segments={s.name:dict(size=s.size,align_code=s.align,
            publics={n:o for n,j,o,l in m.publics if j==i},
            **({'hex':s.data.hex()} if s.name not in ('_BSS','_TEXT') else {}))
            for i,s in enumerate(m.segments[1:],1)},
        references=[[m.target_name(f),int.from_bytes(m.segments[f.seg].data[f.off:f.off+4],'little')+f.disp] for f in m.fixups])

def controls():
    prefix=['','int x;int x;','extern int x;extern int x;','extern int x;int x;','void x(void);void x(void){}',
        'void x(int a);','typedef int T;','enum T {t,u};','struct t {int a;};','int x(void){return 1;}',
        'void x(void){}','int x(int n){int b; return n;}','void x(void){static char a;static int b;}',
        'char *x="foo"; char *y="foo";','char *x="foo";char *y="bar";','char x[]="foo";',
        'char *foo(){return "first";}','int x(void){return sizeof("xyz");}', 'void x(){extern int a;}',
        'void x(){int a[3]={1};}', 'const int k;','const int k=4;','void f(void){puts("aa");puts("bb");}',
        'int a;void f(){extern int a;}', 'void f(){static char *s="pp";}', 'double f(double x){return x*2.7;}',
        '#include <stdio.h>','#include <math.h>','#include <string.h>','#include <stdlib.h>']
    cases=['int a,b,c,d,e,f,g;','static int a,b,c,d,e,f,g;','int a,b,c,d,e,f,g;int t(){return g+f+a;}',
        'extern int z; int a,b,c,d,e,f,g;','extern int g; int a,b,c,d,e,f,g;',
        'int a,b,c,d,e;int f=0;int g;','int chunks,nblits;','int nblits,chunks;',
        'char a=1; double b=2;char c=3; char d[8]={4};char e=1;struct {char x[8];} f={{2}}; char g=1; __int64 h=2;',
        'char a=1;struct {char c;int i;} foo={2,3};char b=4;short ar[3]={1};char c=5; double db[2]={6};char d=7;',
        'char a[8];short b[4];int k[2]; char zz[2];short y;char h[6];char z;char u[9];',
        'char a[8];short b[4];int k[2];double d;char zz[2];short y;char h[6];char z;char u[9];',
        'char a; void t(){static char z;static short g;static int d; static int a; static char w[8];static double f; extern void u();u(&z,&g,&d,&a,&w,&f);} char d;',
        'void f(){static int b=3;static char z=1;}char c=7;',
        'const int foo=1; const int bar; const char str[]="hello";char *p="here";static const int k=2;char t;void f(){static const int j; static const char c=1;}',
        'const char *r="str";char *const t="ok";const volatile int a=5;static const char abc[]="xyz";',
        'char *foo(){return "abc";}char *x="other";char *y="abc";',
        'char *foo(){return "first";}char *q="next";char *bar(){return "third";}char *u="end";',
        'char *t="a";char *u="first";char *v="st";char *w="";char *x="a";char *z="A";',
        'extern void s();void f(){s("one","two","three","four","five","six");}',
        'char *p="a"; double f(double x){return x*2.7;}char *g(){return "zzz";}double h(double x){return x*2.7;}',
        'double f(double x){extern void p();p("abc"); x*=2.3; p("def");return x+4.4;}',
        'char a; short b; int c; double d; void f(){static char x;static double y;}',
        'char a[9];char b[3];char c[5];int z=0;char d[100]={0};',
        'int a;int b=1;int a=0;','char a=1;int b=2;const double q=1;',
        'char *arr[]={"cat","dog","cat","horse"};', 'char *t(int n){return n?"yes":"no";}',
        'void f(void){char s[]="hi";extern void p();p(s);}',
        'void f(void){static char *s="init";extern void p();p("one");p("two");}char *t="later";',
        'int f(){return sizeof("hello");}', 'extern void p();void f(){p("abc");p("abc");p("bc");}',
        '#pragma data_seg("CONST2")\nchar a=1;short b=2;char c=3;int d=4;double e=1;',
        'char a; void f(){static char b; static char w;static int x;extern void u();u(&w,&x,&b);} void g(){static char a;static short d;extern void u();u(&a,&d);}',
        'char a; void f(){static char a;{static int k;static short g;extern void u();u(&a,&k,&g);} }']
    cases+=['char b;'+s for s in ['double f(void);','double f(void){return 1.0;}', 'void f(double d){}',
        'void f(void){double x;}', 'void f(void){double *x;}','typedef double T;', 'extern double t;',
        'typedef struct X{double d;} X;', 'void f(){const double k=1;}', 'void f(){static double x=1;}']]
    cases+=['unsigned short *p=L"A";char *q="A\\0\\0";',
            'unsigned short *p=L"A";char *q="A";unsigned short *r=L"A";',
            'char *p="A\\0B";char *q="A";char *r="A\\0B";',
            'char *p="a";char b[4]="abc"; char *q="abc";const char x[4]="abc";',
            'double f(double x){extern void p();p(x*2.7);p(x+2.7);return x-2.7;}',
            'double f(double x){extern void p();p(x*2.7);p("st");return x+1.5;}double g(double x){return x+1.5;}',
            'char *f(void){return "abc";}char *g(void){return "abc";}']
    result={}
    for flags in [[],['-zp1']]:
        result['zp1' if flags else 'base']=dict(phase={x:phase(x,flags) for x in prefix},
            cases=[capture(x,flags) for x in cases])
    result['zc']=capture(cases[14],['-zc'])
    save('controls.json',result)

def link(explicit=False):
    inputs={}
    for i,n in enumerate('abc',1):
        src=f'char {n}z[{2*i+1}]; char {n}p[{2*i+1}]={{1}};char *{n}f(){{return "{n*i}";}}'
        if n=='b':
            src='double bd;double be=1;'+src
        if explicit:
            src+=f'\n#pragma data_seg("CONST2")\nchar {n}r[{i}]={{1}};\n#pragma data_seg()\n'
        m=cc(src,[],n+'.c',n+'.obj')
        inputs[n]=dict(source=src,segments={s.name:[s.size,s.align] for s in m.segments[1:]})
    results=[]
    for perm in itertools.permutations(inputs):
        order=''.join(perm)+('2' if explicit else '')
        args=f'format windows nt option nodefaultlibs,quiet,map={order}.map,start=af_ name {order}.exe file '.split()
        args.append(','.join(n+'.obj' for n in perm))
        run('wlink.exe',args)
        img=pe.PE((WORK/(order+'.exe')).read_bytes())
        maptext=(WORK/(order+'.map')).read_text()
        symbols={n:int(a,16) for a,n in re.findall(r'^([0-9a-f]{8})[+*]? +(\w+)$',maptext,re.M)}
        segments={n:(int(a,16),int(sz,16)) for n,a,sz in re.findall(
            r'^(\w+) +\w+ +\w+ +([0-9a-f]{8}) +([0-9a-f]{8})$',maptext,re.M)}
        observed={s:[] for s in segments}
        for n in perm:
            code=symbols[n+'f_']
            lit=img.u32_va(code+4)
            assert img.read_va(lit,1)==n.encode()
            if explicit:
                observed['CONST2'].append(symbols['_'+n+'r']-segments['CONST2'][0])
            for s,va in [('_TEXT',code),('CONST',lit),('_DATA',symbols['_be' if n=='b' else '_'+n+'p']),
                         ('_BSS',symbols['_bd' if n=='b' else '_'+n+'z'])]:
                observed[s].append(va-segments[s][0])
        for s, offsets in observed.items():
            pos=0
            for n,off in zip(perm,offsets):
                size,al=inputs[n]['segments'][s]
                assert align_up(pos,{3:16,5:4}[al])==off
                pos=off+size
            assert pos==segments[s][1]
        results.append(dict(order=order,args=args,segments=segments,relative_offsets=observed))
    save('link_const2.json' if explicit else 'link.json',dict(inputs=inputs,links=results))
    print('link permutations',len(results))

if __name__=='__main__':
    pins=json.loads((ROOT/'config/toolchain.json').read_text())['installs']['wc110']['key_files']
    hashes={}
    for tool in ('binnt/wcc386.exe','binnt/wlink.exe'):
        hashes[tool]=hashlib.sha256((WC/tool).read_bytes()).hexdigest()
        assert hashes[tool]==pins[tool]
    save('toolchain.json',dict(flags=FLAGS,tools=hashes))
    link()
    link(True)
    controls()

