"""rtprobe.py: run one isolated MDK copy, drive it with a key script and sample named state from its memory.

  python -B tools/rtprobe.py NAME SCRIPT.json [--map build/play/MDKD3D.MAP] [--out build/rt/NAME.probe.jsonl]

NAME is a folder made by tools/rundir.py (build/rt/NAME, hash-checked copies; D56). SCRIPT is a JSON list of steps
[seconds, "key", KEYNAME] or [seconds, "hold", KEYNAME, duration] or [seconds, "end"], times from the start. Keys are
sent only while the game's own window is in front (see post); a step is skipped and logged otherwise.
Input that this tool did not send (the user's keyboard or mouse) is logged as user_input and makes the exit code 2. Variables are read
with ReadProcessMemory: addresses from config/symbols.json for the original image, or from --map for our build.
Writes one JSON line per sample with the values that changed, and stops the process at the end.
"""
import argparse, ctypes, json, re, struct, subprocess, sys, time
from ctypes import wintypes
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
u32, k32 = ctypes.WinDLL("user32", use_last_error=True), ctypes.WinDLL("kernel32", use_last_error=True)
k32.OpenProcess.restype = wintypes.HANDLE
k32.ReadProcessMemory.argtypes = [wintypes.HANDLE, wintypes.LPCVOID, wintypes.LPVOID, ctypes.c_size_t,
                                  ctypes.POINTER(ctypes.c_size_t)]
u32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
u32.GetForegroundWindow.restype = wintypes.HWND

# name: (symbol, offset, struct format)
VARS = {"game_state": ("game_state", 0, "<B"), "menu_mode": ("menu_mode", 0, "<B"),
        "level_index": ("level_index", 0, "<i"), "frame_count": ("frame_count", 0, "<i"),
        "blink_counter": ("blink_counter", 0, "<I"), "pos": ("damp_loc", 0, "<3f"),
        "vpn": ("damp_loc", 0x30, "<f"), "arena": ("damp_loc", 0x4c, "<I")}
KEYS = {"esc": (0x1b, 0x01, 0), "enter": (0x0d, 0x1c, 0), "space": (0x20, 0x39, 0), "up": (0x26, 0x48, 1),
        "down": (0x28, 0x50, 1), "left": (0x25, 0x4b, 1), "right": (0x27, 0x4d, 1), "ctrl": (0x11, 0x1d, 0),
        "y": (0x59, 0x15, 0), "n": (0x4e, 0x31, 0), "f1": (0x70, 0x3b, 0)}


def addresses(map_path):
    if map_path is None:
        symbols = json.loads((ROOT / "config/symbols.json").read_text(encoding="utf-8"))["symbols"]
        return {n: int(symbols[n]["va"], 16) for n in {v[0] for v in VARS.values()}}
    text = Path(map_path).read_text(encoding="latin-1")
    found = {m.group(2)[1:]: int(m.group(1), 16) for m in re.finditer(r"^([0-9a-f]{8})[*+ ]\s+(_\w+)\s*$", text, re.M)}
    return {n: found[n] for n in {v[0] for v in VARS.values()}}


GAME_PID, SENT = [0], [0]


def window_of(pid):
    hits = []
    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def each(hwnd, _):
        owner = wintypes.DWORD()
        u32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        title = ctypes.create_unicode_buffer(64)
        u32.GetWindowTextW(hwnd, title, 64)
        if owner.value == pid and u32.IsWindowVisible(hwnd) and title.value == "MDK":
            hits.append(hwnd)
        return True
    u32.EnumWindows(each, 0)
    return hits[0] if hits else None


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("ki", KEYBDINPUT), ("pad", ctypes.c_byte * 8)]


def post(hwnd, key, down):
    """Send one key to the game and nowhere else, or return False.

    In front, DirectInput reads the system keyboard and ignores window messages, so the key is a scan-code
    SendInput, sent only while the foreground window belongs to the game. The window message goes too, for the
    case where DirectInput has no keyboard."""
    vk, scan, ext = KEYS[key]
    owner = wintypes.DWORD()
    u32.GetWindowThreadProcessId(u32.GetForegroundWindow(), ctypes.byref(owner))
    if owner.value != GAME_PID[0]:
        return False
    flags = 0x0008 | (0x0001 if ext else 0) | (0 if down else 0x0002)  # SCANCODE, EXTENDEDKEY, KEYUP
    event = INPUT(type=1, ki=KEYBDINPUT(0, scan, flags, 0, 0))
    u32.SendInput(1, ctypes.byref(event), ctypes.sizeof(INPUT))
    SENT[0] = last_input()
    lparam = 1 | scan << 16 | ext << 24 | (0 if down else (1 << 30 | 1 << 31))
    u32.PostMessageW(hwnd, 0x100 if down else 0x101, vk, lparam)
    return True


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]


def last_input():
    info = LASTINPUTINFO(cbSize=ctypes.sizeof(LASTINPUTINFO))
    u32.GetLastInputInfo(ctypes.byref(info))
    return info.dwTime


class Game:
    """MDKD3D.EXE in its run folder. The GOG wrapper puts its window in front, where DirectInput reads the system
    keyboard and mouse. (On a private desktop the game exits at once with code 1: Direct3D needs the input desktop.)"""

    def __init__(self, run):
        self.proc = subprocess.Popen([str(run / "MDKD3D.EXE")], cwd=run)
        self.pid = self.proc.pid

    def poll(self):
        return self.proc.poll()

    def close(self):
        if self.proc.poll() is None:
            self.proc.kill(); self.proc.wait()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("name"); ap.add_argument("script"); ap.add_argument("--map"); ap.add_argument("--out")
    ap.add_argument("--rate", type=float, default=10.0)
    ap.add_argument("--vars", default="", help="extra 32-bit symbols to sample, comma-separated")
    a = ap.parse_args(argv)
    for name in filter(None, a.vars.split(",")):
        VARS[name] = (name, 0, "<i")
    run = ROOT / "build/rt" / a.name
    if not (run / "rundir.json").is_file():
        sys.exit(f"{run} was not made by tools/rundir.py")
    script = json.loads(Path(a.script).read_text(encoding="utf-8"))
    where = addresses(a.map)
    out = Path(a.out or ROOT / "build/rt" / f"{a.name}.probe.jsonl")
    proc = Game(run)
    GAME_PID[0] = proc.pid
    SENT[0] = last_input()
    touched = 0
    handle = k32.OpenProcess(0x0410, False, proc.pid)
    start, last, hwnd, step, held = time.time(), {}, None, 0, {}
    with out.open("w", encoding="utf-8") as log:
        def note(**kw):
            log.write(json.dumps(dict(t=round(time.time() - start, 2), **kw)) + "\n"); log.flush()
        try:
            while proc.poll() is None:
                now = time.time() - start
                hwnd = hwnd or window_of(proc.pid)
                for key, until in list(held.items()):
                    if now >= until:
                        while not post(hwnd, key, False):  # never leave a key down
                            time.sleep(0.05)
                        del held[key]
                while hwnd and step < len(script) and now >= script[step][0]:
                    s = script[step]; step += 1
                    if s[1] == "end":
                        note(event="end", user_input=touched); return 2 if touched else 0
                    if not post(hwnd, s[2], True):
                        note(event="skipped", key=s[2], reason="game window not in front"); continue
                    if s[1] == "key":
                        time.sleep(0.05)
                        while not post(hwnd, s[2], False):
                            time.sleep(0.05)
                    else:
                        held[s[2]] = now + s[3]
                    note(event=s[1], key=s[2])
                if last_input() != SENT[0]:  # input this tool did not send: the user's keyboard or mouse
                    touched += 1; SENT[0] = last_input()
                    note(event="user_input", count=touched)
                values = {}
                for name, (sym, off, fmt) in VARS.items():
                    buf = ctypes.create_string_buffer(struct.calcsize(fmt)); got = ctypes.c_size_t()
                    if k32.ReadProcessMemory(handle, where[sym] + off, buf, len(buf), ctypes.byref(got)):
                        v = struct.unpack(fmt, buf.raw)
                        values[name] = [round(x, 3) if isinstance(x, float) else x for x in v] if len(v) > 1 else \
                            (round(v[0], 3) if isinstance(v[0], float) else v[0])
                changed = {k: v for k, v in values.items() if last.get(k) != v}
                if changed:
                    note(**changed); last.update(changed)
                time.sleep(1 / a.rate)
            note(event="exited", code=proc.poll())
            return 1
        finally:
            proc.close()
            k32.CloseHandle(handle)


if __name__ == "__main__":
    sys.exit(main())
