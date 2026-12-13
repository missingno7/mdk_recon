"""Search-only Watcom fast path. Controls and replay use the canonical driver."""
import os
from pathlib import Path
import re
import subprocess

import cc
from common import SRC
from permute_edits import bounds, decl


class Compiler:
    """Verify once per run and use a private temporary directory per proposal."""
    def __init__(self, profile):
        self.flags = profile['flags']
        ent, root = cc.install(profile['install'])
        tool = profile['tool']
        exe = ent['tools'][tool]
        if tool != 'wcc386' or exe not in ent['key_files']:
            raise ValueError('expected locked wcc386')
        self.exe = str(root/exe)
        self.includes = [root/p for p in ent.get('include', [])]
        self.env = dict(SYSTEMROOT=os.environ.get('SYSTEMROOT', r'C:\Windows'),
                        WATCOM=str(root), PATH=str(root/'BINNT'))

    def compile(self, lane, work, data, preprocess=False):
        rel = Path(lane.tu.removeprefix('src/') or lane.path.name)
        if rel.anchor or '..' in rel.parts or rel.suffix.lower() != '.c' or str(rel).startswith(('-', '@')):
            raise ValueError('expected relative C source path')
        path = work/rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        obj = work/'unit.obj'
        obj.unlink(missing_ok=True)
        inc = [lane.input, *self.includes, lane.path.parent, SRC/'include']
        env = dict(self.env, TMP=str(work), TEMP=str(work), INCLUDE=';'.join(map(str, inc)))
        flags = self.flags + (['-p'] if preprocess else [])
        r = subprocess.run([self.exe, *flags, str(rel), '-fo=unit.obj'], cwd=work,
                           env=env, capture_output=True, timeout=120)
        if r.returncode or not obj.is_file() or not obj.stat().st_size:
            return None, (r.stdout+r.stderr).decode('latin1')[:500] or 'missing object'
        return obj, None


class Expanded:
    """Splice only permutations of unchanged, macro-free declaration lines."""
    def __init__(self, lane, expanded):
        src = lane.src
        start = bounds(src, lane.name)[0]+1
        other = bounds(expanded, lane.name)[0]+1
        head = re.match(r'[ \t]*\n(?:[ \t]+[^;\n]+;[ \t]*\n)+', src[start:])
        lines = head[0].splitlines(True) if head else []
        while lines and not decl(lines[-1].strip()):
            lines.pop()
        if not lines:
            raise ValueError('no plain declarations')
        prefix = ''.join(lines)
        if not expanded.startswith(prefix, other):
            raise ValueError('no identical declaration prefix')
        self.left, self.right = src[:start], src[start+len(prefix):]
        self.before, self.after = expanded[:other], expanded[other+len(prefix):]
        self.lines = lines

    def apply(self, src):
        if not src.startswith(self.left) or not src.endswith(self.right):
            return
        middle = src[len(self.left):len(src)-len(self.right)]
        lines = middle.splitlines(True)
        if len(lines) != len(self.lines):
            return
        # Preserve initialized declarations, line numbers and all other tokens.
        def signature(group):
            return sorted((i if not decl(line.strip()) else -1, line) for i,line in enumerate(group))
        if signature(lines) == signature(self.lines):
            return self.before+middle+self.after
