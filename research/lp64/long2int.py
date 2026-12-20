"""Spell 32-bit integers as int instead of long in the shared game source (outside strings and comments)."""
import re, subprocess, sys
from pathlib import Path
SKIP = {'win_api.h','win32_abi.h','win_types.h','ddraw_types.h','ddraw_surface.h','ddraw_pc.h','d3d_device.h',
        'd3d_execute.h','execute_types.h','palette_win32.h','render_texture.h','stream_render.h','address.h'}
def convert(text):
    out=[]; i=0; n=len(text); changed=0
    while i<n:
        c=text[i]
        if text.startswith('/*',i):
            j=text.find('*/',i+2); j=n if j<0 else j+2; out.append(text[i:j]); i=j; continue
        if text.startswith('//',i):
            j=text.find('\n',i); j=n if j<0 else j; out.append(text[i:j]); i=j; continue
        if c in '"\'':
            j=i+1
            while j<n and text[j]!=c:
                j+=2 if text[j]=='\\' else 1
            out.append(text[i:j+1]); i=j+1; continue
        m=re.match(r'[A-Za-z_]\w*',text[i:i+64])
        if m:
            w=m.group(0)
            if w=='long':
                rest=text[i+4:i+40]
                prev=''.join(out)[-12:]
                if re.match(r'\s+long\b',rest) or re.search(r'long\s+$',prev):
                    out.append(w)
                else:
                    out.append('int'); changed+=1
            else:
                out.append(w)
            i+=len(w); continue
        out.append(c); i+=1
    return ''.join(out), changed
files=[Path(p) for p in subprocess.run(['git','ls-files','src'],capture_output=True,text=True).stdout.split() if p.endswith(('.c','.h'))]
total=0
for p in files:
    if p.name in SKIP or (p.suffix == '.h' and p.name.startswith('win')): continue
    raw=p.read_bytes(); t=raw.decode('latin-1')
    new,c=convert(t)
    if c:
        p.write_bytes(new.encode('latin-1')); total+=c; print(p, c)
print('total', total)
