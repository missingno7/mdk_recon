"""Standalone TASM32 diagnostics and reviewed TASM32 / ML OMF gate input."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import build_masm600b as dos_ml
import cc
from common import scratch, sha256_file

TASM = Path(r"C:\tools\tasm-5.0\expanded\tasm32.exe")
SHA256 = "ba50fe547863b96242d98cff54cdf95ab268a8682395afad172eedbfc46c5b26"
FLAGS = ("-ml", "-m5")
ML_SHA256 = "33455c7e38348ffda7b73eb66b818f0c00e5d8d52f08eae665616e3a5c9c9b8b"
ML_ERR_SHA256 = "6d8ca8b5e41c601531639814bf8fa3b6c7db289c83bcfeee5c9fdab79905431f"
ML_FLAGS = ("/c", "/Cp")

# Deliberately small MASM dialect. No macro expansion, text equates, includes,
# conditionals, response files, ORG or alternate ways of emitting raw bytes.
INSTRUCTIONS = set("""
    mov movzx movsx xchg push pop pushad popad pushfd popfd
    add adc sub sbb inc dec neg mul imul div idiv cdq cwd cwde cbw
    shl shr sal sar shld shrd rol ror rcl rcr and or xor not test cmp
    lea clc stc cld std nop call jmp ret retn retf leave loop jecxz
    je jne jz jnz ja jae jb jbe jg jge jl jle jc jnc js jns jo jno jp jnp
    in out outsb int cli sti stosb stosw stosd lodsb lodsw lodsd movsb movsw movsd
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
        if segment == "code" and re.fullmatch(r"align\s+4", s):
            label = None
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
            elif not re.fullmatch(r"[a-z0-9_?(),.+\s-]+", values) and not (
                    op == "dd" and all(re.fullmatch(rf"offset\s+flat:{IDENT}", v.strip())
                                       for v in values.split(","))):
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


def run(source, directory, exe, flags, ml=False):
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        work = Path(tmp)
        (work / "unit.asm").write_bytes(source)
        env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", r"C:\Windows"),
               "TMP": tmp, "TEMP": tmp, "PATH": str(exe.parent)}
        args = ["unit.asm"] if ml else ["unit.asm", "unit.obj", "unit.lst"]
        result = subprocess.run([exe, *flags, *args],
                                cwd=work, env=env, capture_output=True, timeout=30)
        if result.returncode or not (work / "unit.obj").is_file():
            raise ValueError(f"{exe.name} failed\n" + (result.stdout + result.stderr).decode("latin-1"))
        listing = None if ml else (work / "unit.lst").read_text(encoding="latin-1")
        return (work / "unit.obj").read_bytes(), listing


def run_dos_ml(source, directory, base, invocation):
    if sha256_file(dos_ml.DOSBOX) != dos_ml.INPUTS[dos_ml.DOSBOX]:
        raise ValueError("DOSBox-X hash mismatch")
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        work = Path(tmp)
        for rel, digest in dos_ml.PAIR.items():
            dest = work / Path(rel).name
            shutil.copyfile(base / rel, dest)
            if sha256_file(dest) != digest:
                raise ValueError(f"{rel} hash mismatch")
        (work / "unit.asm").write_bytes(source)
        dos_ml.dos(work, invocation + " > log.txt\nif errorlevel 1 goto failed\necho ok > ok.txt\n:failed")
        if not (work / "ok.txt").is_file() or not (work / "unit.obj").is_file():
            raise ValueError("DOS ML failed\n" + (work / "log.txt").read_text(encoding="latin-1"))
        return (work / "unit.obj").read_bytes()


def checked(source, directory, prof):
    if prof["tool"] == "ml":
        if prof["install"] not in ("masm611d", "masm600b") or tuple(prof["flags"]) != ML_FLAGS:
            raise ValueError("expected reviewed ML profile")
        if tables(source.decode("latin-1")):
            raise ValueError("ML profile forbids inline CODE data")
        ent, base = cc.install(prof["install"])
        if prof["install"] == "masm600b":
            dos_ml.validate(ent)
            invocation = " ".join(("ml", *ML_FLAGS, "unit.asm"))
            obj = run_dos_ml(source, directory, base, invocation)
            return obj, [], dict(executable=ent["dir"] + "/BIN/ML.EXE",
                                 sha256=dos_ml.PAIR["BIN/ML.EXE"],
                                 error_sha256=dos_ml.PAIR["BIN/ML.ERR"],
                                 dosbox_sha256=dos_ml.INPUTS[dos_ml.DOSBOX], invocation=invocation)
        if (ent["tools"]["ml"] != "BIN/ML.EXE" or ent["key_files"] !=
                {"BIN/ML.EXE": ML_SHA256, "BIN/ML.ERR": ML_ERR_SHA256}):
            raise ValueError("unlocked ML installation")
        obj, _ = run(source, directory, base / ent["tools"]["ml"], ML_FLAGS, ml=True)
        return obj, [], dict(executable=ent["dir"] + "/BIN/ML.EXE", sha256=ML_SHA256,
                             error_sha256=ML_ERR_SHA256)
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
