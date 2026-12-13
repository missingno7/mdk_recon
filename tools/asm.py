"""Standalone TASM32 diagnostics and reviewed, self-contained gate input."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile

import cc
from common import scratch, sha256_file

TASM = Path(r"C:\tools\tasm-5.0\expanded\tasm32.exe")
SHA256 = "ba50fe547863b96242d98cff54cdf95ab268a8682395afad172eedbfc46c5b26"
FLAGS = ("-ml", "-m5")

# Deliberately small MASM dialect. No macro expansion, text equates, includes,
# conditionals, response files, ORG or alternate ways of emitting raw bytes.
INSTRUCTIONS = set("""
    mov movzx movsx xchg push pop pushad popad pushfd popfd
    add adc sub sbb inc dec neg mul imul div idiv cdq cwd cwde cbw
    shl shr sal sar shld shrd rol ror rcl rcr and or xor not test cmp
    lea clc stc cld std nop call jmp ret retn retf leave loop jecxz
    je jne jz jnz ja jae jb jbe jg jge jl jle jc jnc js jns jo jno jp jnp
    in out stosb stosw stosd lodsb lodsw lodsd movsb movsw movsd
    fld fild fst fstp fistp fxch fadd faddp fsub fsubp fmul fmulp fdiv fdivp
""".split())
IDENT = r"[a-z_][a-z_0-9]*"
NUMBER = r"[+-]?[0-9][0-9a-f]*h?"
WIDTH = {"db":1, "dw":2, "dd":4, "dq":8, "dt":10}


def tables(text):
    """Check directives and return explicit CODE data labels and byte counts.

    TASM's symbol listing locates these after assembly. A name alone cannot
    authorize data over instructions in the inventory.
    """
    public = set()
    inline = {}
    segment = label = None
    for line, raw in enumerate(text.split("\n"), 1):
        def reject(reason):
            raise ValueError(f"assembly line {line}: {reason}")
        if re.search(r"[^\t\x20-\x7e]", raw.removesuffix("\r")):
            reject("expected plain ASCII")
        s = raw.partition(";")[0].strip().lower()
        if not s:
            continue
        if re.fullmatch(r"\.38[67]|\.model\s+flat|assume\s+cs\s*:\s*_text|end", s):
            continue
        seg = re.fullmatch(r"(_text|_data|_bss|const)\s+segment(?:\s+(?:byte|word|dword|para|public|use32))*\s+'(code|data|bss|const)'", s)
        if seg:
            if (seg[1] == "_text") != (seg[2] == "code"):
                reject("segment class mismatch")
            segment, label = seg[2], None
            continue
        if s in (".code", ".data", ".data?", ".const") or re.fullmatch(rf"{IDENT}\s+ends", s):
            segment, label = (s[1:] if s.startswith(".") else None), None
            continue
        if m := re.fullmatch(rf"public\s+({IDENT}(?:\s*,\s*{IDENT})*)", s):
            public.update(n.strip() for n in m[1].split(","))
            continue
        if re.fullmatch(rf"{IDENT}\s+equ\s+{NUMBER}|extrn\s+{IDENT}\s*:\s*(?:byte|word|dword|qword|near)", s):
            continue
        if m := re.fullmatch(rf"({IDENT})\s*:\s*(.*)", s):
            label, s = m.groups()
            if not s:
                continue
        data = re.fullmatch(rf"(?:({IDENT})\s+)?(db|dw|dd|dq|dt)\s+(.+)", s)
        if data:
            name, op, values = data.groups()
            if segment not in ("data", "data?", "const", "bss"):
                name = name or label
                if segment != "code" or not name or name in inline:
                    reject(f"unlabelled or ambiguous {op} in code")
                items = values.split(",")
                if not all(re.fullmatch(rf"{NUMBER}|(?:offset\s+)?{IDENT}", v.strip()) for v in items):
                    reject("expected individual CODE table elements")
                inline[name] = WIDTH[op] * len(items)
            elif not re.fullmatch(r"[a-z0-9_?(),.+\s-]+", values):
                reject("unsupported data expression")
        else:
            instruction = re.sub(r"^rep(?:e|ne)?\s+", "", s)
            if (instruction.split()[0] not in INSTRUCTIONS or
                    re.search(r"[^a-z0-9_\[\]()+*,:\s-]|\b(?:db|dw|dd|dq|dt|macro|equ|include|incbin)\b", s)):
                reject("unsupported instruction or directive")
        label = None
    if public.intersection(inline):
        raise ValueError("assembly public entry cannot be a data table")
    return inline


def run(source, directory, exe, flags):
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        work = Path(tmp)
        (work / "unit.asm").write_bytes(source)
        env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", r"C:\Windows"),
               "TMP": tmp, "TEMP": tmp, "PATH": str(exe.parent)}
        result = subprocess.run([exe, *flags, "unit.asm", "unit.obj", "unit.lst"],
                                cwd=work, env=env, capture_output=True, timeout=30)
        if result.returncode or not (work / "unit.obj").is_file():
            raise ValueError("TASM32 failed\n" + (result.stdout + result.stderr).decode("latin-1"))
        return (work / "unit.obj").read_bytes(), (work / "unit.lst").read_text(encoding="latin-1")


def checked(source, directory, prof):
    if prof["tool"] != "tasm32" or tuple(prof["flags"]) != FLAGS:
        raise ValueError("expected reviewed TASM32 profile")
    ent, base = cc.install(prof["install"])
    rel = ent["tools"]["tasm32"]
    exe = base / rel
    if ent["key_files"].get(rel) != SHA256:
        raise ValueError("unlocked TASM32 executable")
    inline = tables(source.decode("latin-1"))
    obj, listing = run(source, directory, exe, prof["flags"])
    spans = []
    for name, size in inline.items():
        hits = re.findall(rf"^{name}[ \t]+\w+[ \t]+(?:FLAT|_TEXT):([\da-f]+)[ \t]*$", listing, re.I | re.M)
        if len(hits) != 1:
            raise ValueError(f"missing or ambiguous CODE table {name} in TASM listing")
        start = int(hits[0], 16)
        spans.append((start, start + size))
    return obj, spans, dict(executable=exe.as_posix(), sha256=SHA256)


def assemble(source, directory=None):
    """Standalone probe, independent of the installed project profiles."""
    if sha256_file(TASM) != SHA256:
        raise ValueError("TASM32 hash mismatch")
    if source.suffix.lower() != ".asm":
        raise ValueError("expected .asm source")
    directory = scratch(directory or os.getenv("MDK_SCRATCH") or "build/asm01")
    return run(source.read_bytes(), directory, TASM, FLAGS)[0]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".obj":
        parser.error("output must be .obj")
    scratch(args.output.resolve().parent)
    result = assemble(args.source)
    args.output.write_bytes(result)
