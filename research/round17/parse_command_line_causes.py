import sys,itertools; sys.path.insert(0,'tools')
import bsearch as B
B.start(('src/main/main.c','src/main/main.c','parse_command_line_',0x4026d0))
def body(decl='char ch;\n    char *end;', test='ch = *cmd;\n        if (!ch)\n            break;', mid='', save='ch = *end;', tail='*end = ch;\n        cmd = end;', loop='while (*end && !isspace(*end))\n            end++;', zero='*end = 0;'):
    return f'''{{
    {decl}

    for (;;) {{
        while (isspace(*cmd))
            cmd++;
        {test}
        end = cmd;
        {mid}
        {loop}
        {save}
        {zero}
        parse_option(cmd);
        {tail}
    }}
}}'''
D='char *end;\n    int value;'; T='if (*cmd == 0)\n            break;'; M='*end = *cmd;'; S='value = *end;'
V={'base':body()}
tails={'one':'*end = value;\n        cmd = end;','after':'cmd = end;\n        *cmd = value;','twice':'cmd = end;\n        *cmd = value;\n        *cmd = value;','junk':'cmd = end;\n        *cmd = end;\n        *cmd = value;','junk2':'cmd = end;\n        *cmd = end;\n        *cmd = value;\n        *cmd = value;'}
for d,dt in (('int','int value;'),('char','char value;')):
  for t,tt in (('cmd',T),('ch','ch = *cmd;\n        if (!ch)\n            break;')):
    for m,mt in (('none',''),('self',M),('selfint','{\n            int current = *cmd;\n            *end = current;\n        }')):
      for k,x in tails.items():
        V[f'{d}/{t}/{m}/{k}']=body('char *end;\n    '+dt+('\n    char ch;' if t=='ch' else ''),tt,mt,S,x)
n=list(V); r=B.compile_batch([V[k] for k in n])
for i,k in sorted(enumerate(n),key=lambda q:r.get(q[0],(0,0,9999))[2]): print(r[i][2] if i in r else 'ERR',k)
print('-----'); V={}
pre={'none':'','int c':'{ int c = *cmd; }'}
for ty in ('int','char','unsigned char','unsigned','short'):
  for ty2 in ('char','int','unsigned char'):
    d=f'char *end;\n    {ty} c;\n    {ty2} ch;'
    for tn,tt in {'!*cmd':'if (!*cmd)\n            break;','c=':'c = *cmd;\n        if (!c)\n            break;','(c=)':'if ((c = *cmd) == 0)\n            break;','ch=':'ch = *cmd;\n        if (!ch)\n            break;','c=,!*cmd':'c = *cmd;\n        if (!*cmd)\n            break;','!*cmd,c=':'if (!*cmd)\n            break;\n        c = *cmd;'}.items():
      for mn,mt in {'':'','c=*cmd':'c = *cmd;','c=*end':'c = *end;','ch=*end':'ch = *end;','*end=c':'*end = c;'}.items():
        for ln,lt in {'while':'while (*end && !isspace(*end))\n            end++;','for':'for (; *end && !isspace(*end); end++)\n            ;','whc':'while (*end && !isspace(*end))\n            c = *++end;','c&&':'while (c && !isspace(*end))\n            c = *++end;','c&&c':'while (c && !isspace(c))\n            c = *++end;','(c=)':'while ((c = *end) && !isspace(*end))\n            end++;','(c=)c':'while ((c = *end) && !isspace(c))\n            end++;','(c=)c0':'while ((c = *end) != 0 && !isspace(c))\n            end++;','if':'for (;;) {\n            c = *end;\n            if (!c || isspace(*end))\n                break;\n            end++;\n        }'}.items():
          V[f'c:{ty} ch:{ty2} | {tn} | {mn} | {ln}']=body(d,tt,mt,'ch = *end;','*end = ch;\n        cmd = end;',lt)
n=list(V); r={}
for k in range(0,len(n),100):
    for j,x in B.compile_batch([V[q] for q in n[k:k+100]]).items(): r[k+j]=x
print(len(n),len(r))
for i,k in sorted(enumerate(n),key=lambda q:r.get(q[0],(0,0,9999))[2])[:40]: print(r[i][2] if i in r else 'ERR',k)
