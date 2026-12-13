"""Use the ordinal of a compiler event, independent of absolute heap address."""
from experiment import *
def watch(addr,skip,delta):
 return f'''break *0x694{addr:05x}
ignore 2 {skip}
continue
disable 2
set $word = $eax{delta}
printf "START %x %x %d\\n",$eax,$word,*(int*)$word
awatch -l *(int*)$word
commands
silent
printf "ACCESS %x %x %x %x %x %d\\n",$pc,$eax,$ebx,$ecx,$edx,*(int*)$word
continue
end
'''
for key in sys.argv[1:]:
 if key in ['tiny','origin']:
  s=(archive/'tiny80.c').read_bytes()
  script=watch(0x46cce,632,'-0xd160' if key=='tiny' else '-0xd614')
 else:
  s=src.replace(b'\r\n',b'\n')
  script=watch(0x73491,2558,'+0xb4')
 b,info=run('watch'+key,s,gdb=script)
 print(info['name'],info['code_sha256'])
