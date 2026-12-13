"""Run from root with python -I -B research/deadroot/controls.py."""
import sys, site, os, json, re, hashlib
from pathlib import Path
sys.path.extend(["tools",site.getusersitepackages()])
import capstone, cc, gate, symbols, object_data
out=Path('research/deadroot')
work=Path('build/deadroot')
work.mkdir(parents=True,exist_ok=True)
os.environ['MDK_SCRATCH']=str(work)
tu='src/main/tr_alcmd.c'
state=symbols.ledger()
ctx=gate.context(state)
entry=state['tus'][tu]
profile=cc.default_profile(tu)
assert profile==entry['profile']=='base-d2'
data_map={n:int(v,16) for n,v in entry['data_map'].items()}
src=Path(tu).read_text(encoding="latin1")
lines=[l.strip() for l in src.splitlines() if 'D25' in l]
assert len(lines)==2
hdr='#define NDEBUG\n#include <assert.h>\n'
mac='#define NDEBUG\n#ifdef NDEBUG\n#define DPRINTF(x)\n#endif\n'
loop='#define DPRINTF(x) do { } while (0)\n'
variants=[
 ('canonical',None,''), ('removed','',''), ('braces','if (@) {}',''),
 ('null','if (@);',''), ('body','if (@) DPRINTF(@);',mac),
 ('multiline','if (@)\n{\n    DPRINTF(@);\n}',mac),
 ('void','if (@) { (void)0; }',''), ('assert_all','assert(@);',hdr),
 ('assert_body','if (@) assert(0);',hdr), ('print_all','DPRINTF(@);',mac),
 ('do_all','DPRINTF(@);',loop), ('do_body','if (@) DPRINTF(@);',loop),
 ('do_break','do { if (@) break; } while (0);',''),
 ('cond','(@) ? (void)0 : (void)0;',''), ('while_break','while (@) break;',''),
 ('while_empty','while (@) {}',''), ('opposite','if (!(@)) {}',''),
 ('equal',('if (operand == 0) {}','if (ival == 0) {}'),''),
 ('discard',('operand < 0;','ival != 0;'),''),
 ('bare',('operand < 0;','ival;'),''),
 ('samearms',('if (operand < 0) {}','if (ival) ydiff = alien->speed; else'),''),
 ('skip_assign',('if (operand < 0) {}','if (ival) {} else'),''),
 ('outer','if (@) {} else {}',''),
 ('jump','if (@) goto NEXT;\nNEXT: ;',''),
 ('do_test','do {} while ((@) && 0);',''),
 ('switch','switch (@) { default: break; }',''),
 ('one56',('if (operand < 0) {}',''),''),
 ('one186',('','if (ival) {}'),'')]
shape=[
 ('shape_brace','if (ival)\n{\n    (void)0;\n}', ''),
 ('shape_print','if (ival)\n{\n    DPRINTF(ival);\n}', mac),
 ('shape_assert','if (ival)\n{\n    assert(0);\n}', hdr),
 ('shape_loop','if (ival)\n{\n    DPRINTF(ival);\n}', loop),
 ('shape_empty','if (ival) {}\n\n\n', ''),
 ('shape_discard','ival != 0;\n\n\n',''),
 ('shape_scope','if (ival) {}\n{\n    {\n', ''),
 ('shape_guard','if (ival)\n{\n    {\n        (void)0;', ''),
 ('shape_inline','if (ival) DPRINTF(ival);\n\n\n',mac),
 ('shape_do','while (ival) break;\n\n\n',''),
 ('shape_break','do {\n    if (ival)\n        break;\n} while (0);',''),
 ('shape_goto','if (ival)\n    goto resume_speed;\n\nresume_speed:', ''),
 ('shape_null','if (ival);\n\n\n', ''),
 ('shape_cond','ival ? (void)0 : (void)0;\n\n\n',''),
 ('shape_arms','if (ival) {\n    ydiff = alien->speed;\n} else {\n',''),
 ('shape_opp','if (!ival) {}\n\n\n','')]
if 'shape' in sys.argv:
    variants=[(k,('if (operand < 0) {}',s),p) for k,s,p in shape]+[
       ('repeat',None,''), ('multi_repeat',variants[5][1],mac),
       ('assert_noheader','if (@) assert(0);','#define NDEBUG\n#ifdef NDEBUG\n#define assert(c) ((void)0)\n#endif\n'),
       ('assert_control','if (@) {}',hdr),
       ('inverse',('if (operand >= 0) {}','if (!ival) {}'),''),
       ('do_value','if (@) { ((void)0); }',''),
       ('single_multiline',('if (operand < 0) {}','if (ival)\n{\n    DPRINTF(ival);\n}'),mac)]
if 'span' in sys.argv:
    variants=[
        ('span_macro',('if (operand < 0) DPRINTF(operand);','if (ival)\n{\n    DPRINTF(ival);\n}'),mac),
        ('span_both',('if (operand < 0) DPRINTF(operand);','if (ival) DPRINTF(ival);\n\n\n'),mac),
        ('span_scopes',('if (operand < 0) {}','{ if (ival) {}\n{\n\n'), ''),
        ('span_printscope',('if (operand < 0) DPRINTF(operand);','{ if (ival) DPRINTF(ival);\n{\n\n'), mac),
        ('span_assert',('if (operand < 0) assert(0);','if (ival)\n{\n    assert(0);\n}'),hdr),
        ('span_empty',('if (operand < 0) {}','if (ival) {}\n\n\n'),''),
        ('span_discard',('operand < 0;','ival != 0;\n\n\n'),''),
        ('span_test',('if (operand < 0) {}','if (ival) {\n{\n\n'),''),
        ('span_bodyonly',('if (operand < 0) {}','if (ival)\n{\n    DPRINTF(ival);\n}'),mac),
        ('span_loop',('if (operand < 0) DPRINTF(operand);','if (ival)\n{\n    DPRINTF(ival);\n}'),loop),
        ('span_inv',('if (operand >= 0) {}','if (!ival) {}\n\n\n'),'')]
result={}
for key,template,prefix in variants:
    source=prefix+src
    repl=[]
    for i,(l,cond) in enumerate(zip(lines,['operand < 0','ival'])):
        s=l if template is None else template[i] if isinstance(template,tuple) else template.replace('@',cond).replace('NEXT','done'+str(i))
        repl.append(s)
        assert source.count(l)==1
        source=source.replace(l,s)
    if key.startswith(('shape_','span_')):
        start=source.index('        case 56:')
        last=source.index('        case 24:',start)
        h=source[start:last]
        h=h.replace('\n            xcmdptr += 2;\n            if',' xcmdptr += 2; if')
        h=h.replace('\n            xcmdptr += 2;\n            operand < 0;', ' xcmdptr += 2; operand < 0;')
        h=h.replace('65000) alien','65000)\n                alien').replace('{\n                alien->hitpts = 0;', '{\n\n\n\n                alien->hitpts = 0;')
        source=source[:start]+h+source[last:]
        closing={'shape_scope':'    }\n}', 'shape_guard':'    }\n}', 'shape_arms':'}\n'}.get(key,'\n')
        source=source.replace('            ydiff = alien->speed;\n            alien->framespd = ydiff', '            ydiff = alien->speed;\n'+closing+'\n            alien->framespd = ydiff')
        a=source.split('        case 186:')[1].split('        case 91:')[0].splitlines()
        assert 'ydiff = alien->speed;' in a[6] and 'framespd =' in a[9]
        assert 'alien->hitpts = 0;' in h.splitlines()[7]
        if key.startswith('span_'):
            if key in ['span_scopes','span_printscope','span_test']:
                source=source.replace('ydiff = alien->speed;\n\n\n            alien->framespd','ydiff = alien->speed;\n} }\n\n            alien->framespd')
            for left,right,gap in [(56,24,13),(186,91,14)]:
                marker='        case %d:' % right
                i=source.index('        case %d:' % left)
                j=source.index(marker,i)
                n=gap-source[i:j].count('\n')
                assert n>=0
                source=source[:j]+'\n'*n+source[j:]
                block=source[i:source.index(marker,i)].splitlines()
                if left==56: assert '65000' in block[1] and '+=' in block[2] and '<= 0' in block[3] and '= 0;' in block[7]
                else: assert 'READ_SCALAR' in block[1] and 'ydiff =' in block[6] and 'framespd =' in block[9] and 'break;' in block[10]
    path=work/(key+'.c')
    path.write_text(source,encoding='latin1')
    if key=='canonical': path=Path(tu)
    mod,stamp=gate.compile_checked(path,tu,profile)
    c=gate.GateComparison(mod,*ctx,{},tu,data_map=data_map)
    rows=list(c.reports())
    r=next(x for x in rows if x['name']=='tcmd_alien_')
    peers={k:v for k,v in entry['functions'].items() if k!=r['name']}
    passed=gate.accepted(rows)
    peer_ok=all(passed.get(k)==v for k,v in peers.items())
    data_ok=object_data.obligations(rows,entry['functions'])==entry['data']
    code=bytes(mod.segments[1].data[r['offset']:r['offset']+r['size']])
    md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    sites={}
    for op,start,end,n in [(56,0x4422be,0x4422d1,4),(186,0x44323b,0x443263,7)]:
        anchor=ctx[0].read_va(start,end-start)
        off=code.find(anchor,start-r["va"]-200,start-r["va"]+200)
        assert off!=-1
        pos=off+len(anchor)
        oracle=ctx[0].read_va(end,n)
        sites[op]=dict(offset=hex(pos),oracle_cmp=oracle.hex(),same_cmp=code[pos:pos+n]==oracle,
            next=[(code[a:a+l].hex(),m+' '+v) for a,l,m,v in md.disasm_lite(code[pos:pos+50],pos,6)])
    result[key]=dict(replacements=repl,prefix=prefix,stamp=stamp,sites=sites,size=r['size'],status=r['status'],
        missing=len(r['missing']),resolved=len(r['resolved']),data_ok=data_ok,peer_ok=peer_ok,
        rows=[{k:x[k] for k in ('name','va','size','status','problems')} for x in rows])
    print(key,r['size'],r['status'],peer_ok,data_ok,[x['same_cmp'] for x in sites.values()],flush=True)
    if key=='canonical':
        assert passed==entry['functions'] and peer_ok and data_ok and stamp['source_sha256']==entry['source_sha256']
    (out/('span.json' if 'span' in sys.argv else 'shape.json' if 'shape' in sys.argv else 'controls.json')).write_text(json.dumps(result,indent=2))

