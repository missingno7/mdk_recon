"""Historical first pass, before the traversal and setup work. Output goes to build/bind1/initial.
Rebuild the lane's candidates from the current src/ (lane bind1): definitions for data symbols that the catalog
only knew from one reference. Each edit is an exact, single replacement, so a changed source fails loudly.

  python research/bind1/apply.py [unit ...]      default: every unit below

  build/bind1/initial/<file>.c            pass the gate's text scan
  build/bind1/initial/movie/<file>.c      MSVC units, with copies of src/movie/*.h (MSVC looks next to the source)
  build/bind1/initial/policy/<file>.c     DIAGNOSTIC: natural definitions that the gate's text scan refuses
                                       ("numeric array blob", "initialized byte array"); not for publication as is
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"build"/"bind1"/"initial"
EDITS = {}


def unit(path, sub=""):
    def wrap(fn):
        EDITS[fn.__name__] = (path, sub, fn)
        return fn
    return wrap


class Text:
    def __init__(self, s):
        self.s = s
        self.nl = "\r\n" if "\r\n" in s else "\n"

    def rep(self, old, new, count=1):
        old, new = old.replace("\n", self.nl), new.replace("\n", self.nl)
        if self.s.count(old) != count:
            raise SystemExit(f"expected {count} of {old!r}, found {self.s.count(old)}")
        self.s = self.s.replace(old, new)

    def sub(self, pattern, new, count=1):
        import re
        self.s, n = re.subn(pattern, new, self.s)
        if n != count:
            raise SystemExit(f"expected {count} of /{pattern}/, found {n}")


@unit("src/main/tr_bull.c")
def tr_bull(t):
    # _DATA [00491f0c,00491f24) -> [00491ef0,00491f30): current_mortar and the three overlay sizes in front of
    # the three origins, mortar_extents behind them. The next byte is tr_damp.c's first.
    t.rep("int bullet_camera_left[2] = { 72, 10 };\n",
          "bullet_data *current_mortar = NULL;\n"
          "int bullet_overlay_left[2] = { 140, 70 };\n"
          "int bullet_overlay_centre[2] = { 140, 70 };\n"
          "int bullet_overlay_right[2] = { 140, 70 };\n"
          "int bullet_camera_left[2] = { 72, 10 };\n")
    t.rep("extern int bullet_overlay_left[2], bullet_overlay_centre[2], bullet_overlay_right[2];\n", "")
    t.rep("extern bullet_data *current_mortar;\n", "")
    t.rep("extern Point3D mortar_extents;\n", "Point3D mortar_extents = { .5f, .5f, .5f };\n")


@unit("src/main/tr_damp.c")
def tr_damp(t):
    # _DATA [00491f30,0049202c) -> [00491f30,004920dc), up to tr_pick.c's first byte. The two jump tables start
    # one float before the catalog's labels jump_speeds (00492030) and jump_speeds_2 (00492074): PS1 jumprate[17]
    # and rjmprate[17], whose first element is 0 in the PS1 executable as well. That explains the "unreferenced
    # word" at 0049202c and the 17/16 split. Then the two collision cylinders (PS1 static defaultcollcyl[2]), the
    # two samples (PS1 statics butslide, butbrake), the snowboard's air time and the bomb's sound name. The
    # literal "DROP" becomes the first string of CONST: [00497594,..) -> [0049758c,..), tr_bull.c's CONST end.
    t.rep("int muzzle_frame = 0;\n",
          "int muzzle_frame = 0;\n"
          "/* PS1 jumprate and rjmprate: seventeen steps each. Step 0 is never read. */\n"
          "float jumprate[17] = {\n"
          "    0.0f, 25.0f, 26.0f, 27.0f, 20.0f, 15.0f, 13.0f, 9.0f, 6.6f,\n"
          "    4.0f, .2f, -3.0f, -6.3f, -10.0f, -14.0f, -17.0f, -20.0f\n"
          "};\n"
          "float rjmprate[17] = {\n"
          "    0.0f, 25.0f, 26.0f, 27.0f, 20.0f, 15.0f, 13.0f, 9.0f, 6.6f,\n"
          "    4.0f, .2f, -3.0f, -6.3f, -10.0f, -14.0f, -17.0f, -20.0f\n"
          "};\n"
          "/* PS1 defaultcollcyl[2] (in the air, on the ground), butslide and butbrake. */\n"
          "Point3D air_radius = { .4f, .4f, 2.5f }, ground_radius = { .6f, .6f, 2.5f };\n"
          "ssam *slide_sample = NULL, *brake_sample = NULL;\n"
          "int board_airtime = 0;\n"
          "char *bomb_sound_name = \"DROP\";\n")
    # With the tables one step earlier the two loops are plain: "while the fall is slower than the next step's
    # rate, advance". The `step` temporary was only needed while the index had no +1 (the plain loop against the
    # old labels gives 6,044 bytes of draw_damp_ instead of 6,032). The member names are matched, not spelled,
    # because another lane renames them.
    for old, table in (("jump_speeds", "jumprate"), ("jump_speeds_2", "rjmprate")):
        t.sub(r"( *)int step;\n( *)while \(([\w.]+) <= " + old + r"\[step = ([\w.]+)\] && step < (\d+)\)\n"
              r"( *)([\w.]+) = step \+ 1;\n",
              r"\2while (\3 <= " + table + r"[\4 + 1] && \4 < \5)\n\6\4++;\n")
    # _BSS [0057ff70,0057ff8c) -> [0057ff70,0057ff98). The three floats lie behind draw_damp's static locals, and
    # file-scope objects come before every static local, so they are static locals of a later function. Only
    # DAMP_HandleSliding reads them.
    t.rep("void DAMP_HandleSliding(void)\n{\n    float angle, sinta, speed, costa;\n",
          "void DAMP_HandleSliding(void)\n{\n    static float slide_slope_x, slide_slope_y, slide_heading;\n"
          "    float angle, sinta, speed, costa;\n")


@unit("src/main/traverse.c")
def traverse(t):
    # _DATA [00490dc0,00490e20) -> [00490db0,00490e2c): four camera words in front and camera_radius behind. The
    # line count stays (the file passes __LINE__). bsp_message[32] and camera_keys[4] follow up to gifwrite.c's
    # first byte (00490ebc), but the text scan refuses `char bsp_message[32] = ""` ("initialized byte array").
    t.rep("arena_struct *draw_arena_current = NULL;\n",
          "int detail_toggle = 1, camera_arena = 0;\n"
          "float climb = 0, fall_pitch = 0;\n"
          "arena_struct *draw_arena_current = NULL;\n")
    t.rep("extern int detail_toggle, camera_arena;\nextern float climb, fall_pitch;\n", "")
    t.rep("extern Point3D camera_radius;\n", "Point3D camera_radius = { .1f, .1f, .1f };\n")


@unit("src/main/main.c")
def main_c(t):
    # _BSS (not placed so far) becomes 0xf46 bytes: save_preview, diagnostic_buffer, gameInitialized and, last
    # because it is two bytes long, fp_mode at +0xf44 = 004d1b54; 3d_sound.c's _BSS begins at 004d1b58.
    t.rep("extern unsigned short fp_mode;\n", "unsigned short fp_mode;\n")


@unit("src/movie/mve_player.c", "movie")
def mve_player(t):
    # The object's own .data becomes [00499ed0,00499f0c): the fifteen initialised words that end where its first
    # string (.data#19, "Interplay MVE File") begins. They stand after the last function: MSVC 4.2's code for
    # three to four functions of this file changes with every identifier that enters the symbol table before them
    # (tested: the same lines after the includes, with and without parameter names in the prototype).
    if not t.s.endswith(t.nl):
        raise SystemExit("mve_player.c: expected a final newline")
    t.s += ("\n"
            "void __cdecl movie_setup_noop(void);\n"
            "void __cdecl movie_write_palette(const byte *colors, unsigned first, unsigned count);\n"
            "\n"
            "IDirectDraw *movie_direct_draw = 0;\n"
            "int movie_timer_started = 0;\n"
            "int movie_drop_frame = 0, movie_previous_frame_dropped = 0;\n"
            "IDirectSound *movie_direct_sound = 0;\n"
            "IDirectSoundBuffer *movie_sound_buffer = 0;\n"
            "IDirectDrawSurface *movie_surface = 0, *movie_previous_surface = 0;\n"
            "MovieShow movie_show_callback = (MovieShow)movie_setup_noop;\n"
            "int movie_mode_initialized = 1;\n"
            "int movie_current_mode = 0;\n"
            "MoviePalette movie_palette_callback = movie_write_palette;\n"
            "int movie_held = 0, movie_prepared = 0, movie_decoder_unprotected = 0;\n").replace("\n", t.nl)


@unit("src/main/tr_alien.c", "policy")
def tr_alien(t):
    # _DATA [00491e40,00491e4c) -> [00491e40,00491e94). Refused by the text scan: "numeric array blob".
    t.rep("extern int mortar_frames[];\n",
          "int mortar_frames[15] = { 28, 54, 64, 71, 77, 82, 87, 92, 97, 102, 107, 112, 117, 122, 127 };\n")
    t.rep("extern Point3D strikeCylinder;\n", "Point3D strikeCylinder = { 3, 3, 1.5f };\n")


@unit("src/main/fall_3d.c", "policy")
def fall_3d(t):
    # _DATA [00490cbc,00490d1c) -> [00490cbc,00490d7c), up to fan.c's first byte. Refused by the text scan:
    # "numeric array blob" and "initialized byte array" for the 24 haze levels that lie between oba_names and the
    # two vectors. The line count stays (the file passes __LINE__).
    t.rep("/* Haze, the two view vectors and radar_ring follow oba_names in the PC image.\n"
          " * Externs describe references while storage ownership remains open. */\n"
          "extern byte haze_blend[24];\n", "")
    t.rep("void FALL3D_GenerateLUTs(byte *pal)\n",
          "byte haze_blend[24] = {\n"
          "    0, 0, 0, 0, 0, 0, 0, 0, 3, 6, 12, 18, 24, 48, 72, 96, 120, 144, 168, 192, 215, 230, 245, 255\n"
          "};\n"
          "void FALL3D_GenerateLUTs(byte *pal)\n")
    t.rep("extern Point3D fall_intro_view;\n", "Point3D fall_intro_view = { 0, 0, 0 };\n")
    t.rep("extern Point3D fall_world_up; /* Default up vector (0, 0, 1). */\n",
          "Point3D fall_world_up = { 0, 0, 1 }; /* Default up vector. */\n")
    t.rep("/* Six unit hexagon vertices starting at (0.5, 0.866), clockwise.\n"
          " * Data ownership pending with the adjacent haze levels and view vectors. */\n"
          "extern TexUV radar_ring[6];\n",
          "/* Six unit hexagon vertices starting at (0.5, 0.866), clockwise. */\n"
          "TexUV radar_ring[6] = { { .5f, .866f }, { 1, 0 }, { .5f, -.866f },\n"
          "                        { -.5f, -.866f }, { -1, 0 }, { -.5f, .866f } };\n")


def main():
    for name in sys.argv[1:] or EDITS:
        path, sub, fn = EDITS[name]
        t = Text((ROOT/path).read_bytes().decode("latin-1"))
        fn(t)
        out = OUT/sub/Path(path).name
        out.parent.mkdir(parents=True, exist_ok=True)
        if sub == "movie":
            for h in (ROOT/"src"/"movie").glob("*.h"):
                (out.parent/h.name).write_bytes(h.read_bytes())
        out.write_bytes(t.s.encode("latin-1"))
        print("wrote", out.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()
