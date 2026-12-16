import sys,itertools; sys.path.insert(0,'tools'); sys.argv=['x']
import bsearch as B
B.start(('src/main/main.c','src/main/main.c','parse_command_line_',0x4026d0))
skip=['while (isspace(*cmd)) cmd++;','for (; isspace(*cmd); cmd++) ;']
test=['if (!*cmd) break;','if (*cmd == 0) break;','if (!*cmd) return;','if (*cmd) {','ch = *cmd; if (!ch) break;','if (!(ch = *cmd)) break;']
scan=['end = cmd; while (*end && !isspace(*end)) end++;','for (end = cmd; *end && !isspace(*end); end++) ;','for (end = cmd; *end; end++) if (isspace(*end)) break;','end = cmd; if (*end) while (*end && !isspace(*end)) end++;','end = cmd; if (*end) do { if (isspace(*end)) break; end++; } while (*end);',
 'end = cmd; while (*end) { if (isspace(*end)) break; end++; }','n = 0; while (cmd[n] && !isspace(cmd[n])) n++; end = cmd + n;','for (n = 0; cmd[n] && !isspace(cmd[n]); n++) ; end = &cmd[n];','end = cmd; while (!(isspace(*end) || !*end)) end++;','end = cmd; while (*end != 0 && isspace(*end) == 0) end++;',
 'end = cmd; while ((ch = *end) != 0 && !isspace(ch)) end++;','end = cmd; while ((ch = *end) != 0 && !isspace(*end)) end++;','end = cmd; do { ch = *end; if (!ch || isspace(ch)) break; end++; } while (1);','end = cmd; ch = *end; while (ch && !isspace(ch)) ch = *++end;','end = cmd; ch = *end; while (ch && !isspace(*end)) { end++; ch = *end; }',
 'start = end = cmd; while (*end && !isspace(*end)) end++;','start = cmd; while (*cmd && !isspace(*cmd)) cmd++; end = cmd;','end = start = cmd; ch = *end; while (*end && !isspace(*end)) end++;']
rest=['ch = *end; *end = 0; parse_option(cmd); *end = ch; cmd = end;','ch = *end; *end = 0; parse_option(cmd); cmd = end; *cmd = ch;','ch = *end; *end = 0; parse_option(cmd); *(cmd = end) = ch;','ch = *end; *end = \'\\0\'; parse_option(cmd); *end = ch; cmd = end; continue;']
outer=[('for (;;) {','}'),('while (1) {','}'),('while (*cmd) {','}'),('do {','} while (*cmd);'),('do {','} while (1);'),('do {','} while (ch);')]
V={}
for ct,o,s,t,c,r in itertools.product(('char','int','unsigned char'),outer,skip,test,scan,rest):
    if 'start' in c: r=r.replace('(cmd)','(start)')
    if t=='if (*cmd) {': r=r+' } else break;'
    V['\n'.join((f'{ct} ch; char *end, *start; int n;',o[0],s,t,c,r,o[1]))]=0
n=list(V); r={}; print(len(n))
def go(k): return k,B.compile_batch(['{\n'+q+'\n}' for q in n[k:k+80]])
from concurrent.futures import ThreadPoolExecutor as P
with P(10) as ex:
    for k,x in ex.map(go,range(0,len(n),80)):
        for j,v in x.items(): r[k+j]=v[2]
print(len(r)); 
for i in sorted(r,key=r.get)[:6]: print(r[i],n[i].replace('\n',' '))
