from discs import *
import pefile,datetime
base=Path('extracted/cdzone47/Dosdemos/Mdk')
demo=base/'MDKDEMO.EXE'
retail=Path('assets/gog/MDKD3D.EXE')
def strings(b):
 return {m.start():m[0].decode() for m in re.finditer(rb'[\r\n\t -~]{4,}',b)}
def le(b):
 h=u(b,60);z=b[h:];assert z[:2]==b'LE'
 n,pg,end,off=[u(z,x) for x in (20,40,44,128)]
 objs=[dict(zip(('size','base','flags','first','count','reserved'),struct.unpack_from('<6I',z,u(z,64)+24*j))) for j in range(u(z,68))]
 for o in objs:o['file']=off+pg*(o['first']-1)
 names=z[u(z,88):u(z,92)]
 assert names[1+names[0]:]==b'\0\0\0' and z[u(z,92)]==0
 assert all(z[u(z,72)+4*i:u(z,72)+4*i+4]==(i+1).to_bytes(3,'big')+b'\0' for i in range(n))
 return dict(header=h,format='MZ/LE',objects=objs,entry_object=u(z,24),entry_offset=u(z,28),resident=names[1:1+names[0]].decode(),pages=n,page_size=pg,last=end,data_start=off,overlay=len(b)-(off+pg*(n-1)+end),debug_offset=u(z,152),debug_size=u(z,156),nonresident_size=u(z,140),import_modules=u(z,116),imports=[],exports=[])
def load(p):
 b=p.read_bytes()
 if p==demo:
  m=le(b);z=b[m['header']:];ob=m['objects'];c,_,d=ob;fix={};a=u(z,104);r=u(z,108)
  for i in range(m['pages']):
   j=r+u(z,a+4*i);e=r+u(z,a+4*i+4)
   while j<e:
    t,f,s,o=struct.unpack_from('<BBhB',z,j);assert t in [5,7] and f in [0,16]
    w=4 if f else 2;dest=ob[o-1]['base']+int.from_bytes(z[j+5:j+5+w],'little');j+=5+w
    if t==7 and i<c['count']:
     site=c['base']+4096*i+s
     assert fix.setdefault(site,dest)==dest
   assert j==e
  code=bytearray(b[c['file']:c['file']+c['size']])
  for x,y in fix.items():struct.pack_into('<I',code,x-c['base'],y)
  return c['base'],bytes(code),d['base'],b[d['file']:],fix
 pe=pefile.PE(data=b);ib=pe.OPTIONAL_HEADER.ImageBase;c,_,d=pe.sections[:3];fix={}
 for block in pe.DIRECTORY_ENTRY_BASERELOC:
  for ent in block.entries:
   if ent.type==3 and c.contains_rva(ent.rva):fix[ib+ent.rva]=pe.get_dword_at_rva(ent.rva)
 return ib+c.VirtualAddress,c.get_data(),ib+d.VirtualAddress,d.get_data(),fix
def catalog(p):
 b=p.read_bytes();s=strings(b);z=b[u(b,60):] if b.startswith(b'MZ') else b''
 m=dict(path=p.as_posix(),size=len(b),sha256=sha(b),format='MZ' if b.startswith(b'MZ') else 'HMI driver bank',tail=b[-32:].hex(),markers={a.decode():b.lower().find(a.lower()) for a in (b'WDBG',b'$$TYPES',b'$$SYMBOLS',b'NB02',b'NB05',b'NB08',b'NB09',b'NB10',b'NB11',b'RSDS',b'.pdb',b'.map',b'.sym',b'.debug')},watcom_trailer=b[-14:-12].hex())
 if z[:2]==b'LE':m.update(le(b))
 if z[:2]==b'PE':
  pe=pefile.PE(data=b);o=pe.OPTIONAL_HEADER
  m.update(format='MZ/PE32',timestamp=datetime.datetime.fromtimestamp(pe.FILE_HEADER.TimeDateStamp,datetime.timezone.utc).isoformat(),linker=[o.MajorLinkerVersion,o.MinorLinkerVersion],debug_size=o.DATA_DIRECTORY[6].Size,coff_symbols=pe.FILE_HEADER.NumberOfSymbols,imports={a.dll.decode():[x.name.decode() if x.name else x.ordinal for x in a.imports] for a in pe.DIRECTORY_ENTRY_IMPORT},exports=[str(a.name) for a in pe.DIRECTORY_ENTRY_EXPORT.symbols] if hasattr(pe,'DIRECTORY_ENTRY_EXPORT') else [])
 m['banners']={i:v for i,v in s.items() if re.search(r'watcom|dos/4g|dos4g|shiny|1\.9[57]|human machine|hmi sound',v,re.I)}
 m['source']={a.start():a[0].decode() for a in re.finditer(rb'(?:\.\.\\(?:mdksrc\\)?(?:\w+\\)|dos\\)?[a-zA-Z0-9_]{2,}\.(?:c|h|cpp|asm)(?=\0)',b,re.I)}
 m['diagnostics']={i:v for i,v in s.items() if re.search(r'error|fail|unable|invalid|bad |cannot|couldn|can.t |%[0-9.]*[sdixuf]|assert|memory|not |illegal|overflow|debug|too |unknown|missing|expected|warning|incorrect|fatal',v,re.I)}
 if p==demo or p.parent==retail.parent:
  c,code,d,data,fx=load(p)
  m['relocated_strings']={hex(y):v[0].decode() for y in sorted(set(fx.values())) if d<=y<d+len(data) and (v:=re.match(rb'[\r\n\t -~]{3,}\0',data[y-d:]))}
  m['relocated_strings']={y:v[:-1] for y,v in m['relocated_strings'].items()}
 return m
if __name__=='__main__':
 cat={}
 for p in list(base.rglob('*.EXE'))+list(base.rglob('*.386'))+[retail,retail.parent/'MDK95.EXE',retail.parent/'MDK3DFX.EXE']:
  m=catalog(p);cat[p.as_posix()]=m;print(p.name,m['format'],m.get('timestamp'),m.get('debug_size'),len(m['source']),len(m.get('relocated_strings',{})),{k:v for k,v in m['markers'].items() if v!=-1})
 save('executables.json',cat)
 src={p:{v.split('\\')[-1].lower():v for v in m['source'].values()} for p,m in cat.items() if m['source']}
 save('sources.json',{k:{p:a.get(k) for p,a in src.items() if 'contents' not in p} for k in sorted(set().union(*src.values()))})
 a,b=[set(cat[p.as_posix()]['relocated_strings'].values()) for p in (demo,retail)]
 print(sorted(x for x in a&b if len(x)>=7)[:100])
