from index_pc import *
import sys,re
for x,n in sorted(s.items()):
    if not re.fullmatch(sys.argv[1],n):continue
    print(n, hx(x),img.read_va(x,8).hex() if x<0x4a0000 else '')
    for p in refs[x][:int(sys.argv[2])]:
        if p in fields:
            a,j=fields[p];w=int(sys.argv[3])
            print(hx(p),nm(a),' | '.join(i[1]+(' '+i[2] if i[2] else '') for i in records[a][max(j-w,0):j+w+1]))

