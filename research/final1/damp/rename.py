"""One definition of the player record: fold the overlapping views into plain members with the PS1 names.

  python -B research/final1/damp/rename.py --tree build/k      write the rewritten files into a staging tree
  python -B research/final1/damp/rename.py --apply             rewrite src/, port/ and play/ in place

Before: `Damp` in traverse.h had ten byte ranges overlaid with anonymous structures, and three other files viewed the
same bytes through their own structures and cast macros (tr_damp.h: DAMP_AIR, DAMP_ANIM, ...; pickup.h: DAMP_MOVE, ...;
muse5.c: MUSE_ANIM, MUSE_ACTION). The same storage had up to three names, and the word `jumping` named +0x84 in one
view and +0x8c in another.

After: one structure of plain members. A member has the PS1 name of the separate `damp_*` variable at that place
(research/crosswalk/globals.csv; the PS1 port has the fields of this record as separate globals whose names are the
member names with the prefix `damp_`), three PS1 structures (AlCol, dampy_stats, dampy_teleport) are members of
their own, and the remaining names are ours. names.csv records the class of every member.

The script only renames access paths (`damp_loc.old` and `VIEW.member`): members are not symbols, so every object has
to stay identical (tools/keep.py check --tree). Re-runnable on the current tree; already renamed text is left alone.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"tools"))
import tidy  # noqa: E402

RECORD = "damp_loc"

# offset, declaration, name class (ps1 = name of the PS1 variable at this place, grade from the crosswalk;
# ps1-shape = PS1 variable identified by its type and neighbours, not by the crosswalk; ours = reconstructed), old names
NEW_STRUCT = r'''/* The player ("Damp"). One object of 724 bytes: traverse.c clears it with one memset and the save game copies it whole.
 *
 * Names. The PS1 port has these fields as separate globals damp_loc, damp_arena, damp_vpn, ...; a member here has
 * that name without the prefix wherever the variable at this place is identified (research/final1/damp/names.csv
 * gives the evidence per member). `damp_loc` itself is the PS1 name of the first member, the position; the PC
 * symbol for the whole record is not known, so the catalog keeps that name for the record's address.
 * collis, stats and teleport are the PS1 structures AlCol, dampy_stats and dampy_teleport. They are written out
 * here without type names: a new typedef in this header moves the BSS of units that include it (Watcom orders
 * a unit's uninitialised data by groups of 25 declarations).
 * The pointer members that the save game stores as indices have an `_id` twin.
 * Angles are degrees, speeds are world units per tick (1/30 s), times are ticks unless a comment says seconds. */
typedef struct {
    Point3D pos;                                                    /* 000 PS1 damp_loc */
    Point3D lastloc;
    Point3D2D tloc;
    float vpn;                                                      /* 030 heading */
    BoundBox bbox;
    arena_struct *arena;                                            /* 04c the arena the player is in */
    int cursor_x, cursor_y;
    struct {                                                        /* 058 PS1 AlCol: the alien stood on */
        union { int flags; byte flag_bits; };
        float alplatheight, platlockheight;
        union { alien_data *alplat; int alplat_id; };
        int alplatobj;
    } collis;
    int enemies, gravity, enable_control, firing;
    float zvel;
    int hang, chuting;                                              /* 084 parachute open */
    float falling;
    int jumping, hold, landing, newturnhyst, jump_lock;
    int sniper, snipergo;
    arena_struct *arenashow;                                        /* 0a8 the neighbouring arena that is drawn */
    int arenashowon, anim, animlast, animframe;
    float run_frame;
    int animpri, animdir, fwdbck, enemylock;
    Point3D lock_offset;
    union { alien_data *lockalien; int lockalien_id; };
    float lock_scale;                                               /* 0e0 */
    int gametimer;
    float shakesize;
    int shake_lx[2], shake_ly[2];
    float sshakex, sshakey;
    int idle, tracking, view_active, bullet_hyst;
    struct ssam *song_a, *song_b;                                   /* 114 */
    int song_volume;
    struct ssam *previous_song_a, *previous_song_b;
    int previous_song_volume, alerting, exit_alarm_ticks;
    arena_struct *current_arena;
    int active, sturbo, mat_loading, corr_loading;
    union { int bullet_view; float speed; };                        /* 148 two files read this word with two types */
    float forward, side, turn, zoom_speed;                          /* 14c PS1 damp_inertia[4] */
    float lookud, hurtmeter;
    arena_struct *oldarena, *oldarenashow;
    int song_loading;
    arena_struct *song_overlay;
    char music[12], ambient[12];                                    /* 174 */
    float vars[4];
    unsigned long varflags;
    int level_ending, flight, flashlut, flashlutlast, hurtlut;
    union { int hurtlutlast; float fade; };                         /* 1b4 two files read this word with two types */
    float pivot_distance, pivot_height;
    int sprite_scale;
    union { alien_data *alienplat; int alienplat_id; };
    unsigned platform_mask;                                         /* 1c8 */
    int platlocked, palette_count;
    struct ssam *ovsounds[16];
    float indestructible;                                           /* 214 */
    int airstrike;
    Point3D airstriketarget;
    int sliding, wind_zone;
    float slide_velocity[2], slide_limit;
    Point3D slide_normal;
    float push_x, push_y;
    Triangle *standface;                                            /* 250 the floor face under the player */
    void *standplane;                                               /* 254 Plane3D *: see STAND_PLANE in tr_damp.h */
    int activepowerup, teeth_in_flight;
    union { alien_data *decoy; int decoy_id; };
    union { alien_data *wmib; int wmib_id; };                       /* 264 the World's Most Interesting Bomb */
    union { float targetvpn; int count; };                          /* 268 */
    union { alien_data *aliencoll; int aliencoll_id; };
    union { alien_data *controlalien; int controlalien_id; };       /* 270 what the player rides or steers */
    int draw_flags, fadedout;
    struct {                                                        /* 27c PS1 dampy_stats: cg chain gun, sg sniper gun */
        int num_cg_shots, num_cg_hits, num_sg_shots, num_sg_hits, numheadkills, naliens, nkills;
    } stats;
    float scope_scale_x, scope_scale_y;
    int muse_action, brun_bombs;
    float brun_bomb_timer;
    badguy *debris_list;
    int cheats_used;
    float alienhealth_timer;
    union { alien_data *alienhealth; int alienhealth_id; };
    int death_timer;
    struct {                                                        /* 2c0 PS1 dampy_teleport: newarena NULL = none pending */
        arena_struct *newarena;
        float x, y, z, vpn;
    } teleport;
} Damp;'''

# old member of the record -> new access path
MEMBERS = {
    "bounds": "bbox", "player_arena": "arena",
    "collis": "collis.flags", "collis_flags": "collis.flag_bits", "plat_z": "collis.alplatheight",
    "foot_offset": "collis.platlockheight", "attachment": "collis.alplat", "attachment_id": "collis.alplat_id",
    "contact_mask": "collis.alplatobj",
    "enable_motion": "gravity", "jumping": "chuting", "unknown_9c": "jump_lock", "sniper_mode": "sniper",
    "locked_object": "enemylock", "focus": "lockalien", "focus_id": "lockalien_id", "shake": "shakesize",
    "target_ticks": "bullet_hyst", "alarm_ticks": "alerting", "g_current_arena": "current_arena", "pitch": "lookud",
    "white_flash": "flashlut", "last_white_flash": "flashlutlast", "red_flash": "hurtlut", "last_red_flash": "hurtlutlast",
    "platform_object": "alienplat", "platform_object_id": "alienplat_id", "ledge_state": "platlocked",
    "overlay_sounds": "ovsounds", "immunity": "indestructible", "strike_target": "airstriketarget",
    "on_floor": "standface", "interesting_bomb": "wmib", "interesting_bomb_id": "wmib_id",
    "touched_objects": "aliencoll", "touched_objects_id": "aliencoll_id", "mount": "controlalien", "mount_id": "controlalien_id",
    "fire_ticks": "stats.num_cg_shots", "on_target_ticks": "stats.num_cg_hits", "rounds_fired": "stats.num_sg_shots",
    "hits": "stats.num_sg_hits", "headshots": "stats.numheadkills", "enemies_created": "stats.naliens",
    "enemies_killed": "stats.nkills",
    "cutscene": "muse_action", "bombs": "brun_bombs", "bomb_delay": "brun_bomb_timer", "debris": "debris_list",
    "used_codes": "cheats_used", "health_bar_seconds": "alienhealth_timer", "health_bar_object": "alienhealth",
    "health_bar_object_id": "alienhealth_id", "delay": "death_timer",
    "teleport": "teleport.newarena", "teleport_pos": "teleport", "teleport_angle": "teleport.vpn",
}
# names that exist in both definitions with another meaning: `jumping` was +0x84 and is +0x8c now, `teleport` was the
# arena and is the record now. A second run must not rename them again; the marker comment in traverse.h tells.

VIEWS = {
    "DAMP_SCREEN": {"x": "cursor_x", "y": "cursor_y", "flags": "collis.flags", "platform_z": "collis.alplatheight",
                    "foot_offset": "collis.platlockheight"},
    "DAMP_AIR": {"contact": "collis.alplatobj", "enemies": "enemies", "gravity": "gravity", "collision": "enable_control",
                 "firing": "firing", "zvel": "zvel", "hang": "hang", "chute": "chuting", "falling": "falling",
                 "jumping": "jumping", "hold": "hold", "landing": "landing", "turn_lock": "newturnhyst",
                 "jump_lock": "jump_lock"},
    "DAMP_ANIM": {"arenaShowOn": "arenashowon", "anim": "anim", "last": "animlast", "frame": "animframe",
                  "run_frame": "run_frame", "priority": "animpri", "direction": "animdir", "forward": "fwdbck",
                  "locked": "enemylock"},
    "DAMP_SIGHT": {"lock_scale": "lock_scale", "phase": "gametimer", "shake": "shakesize", "idle": "idle",
                   "tracking": "tracking", "active": "view_active", "ready": "bullet_hyst", "alarm": "alerting"},
    "DAMP_AXES": {"speed": "speed", "forward": "forward", "side": "side", "turn": "turn", "zoom_speed": "zoom_speed",
                  "pitch": "lookud", "hurt": "hurtmeter"},
    "DAMP_FLASH": {"flight": "flight", "white": "flashlut", "channel": "flashlutlast", "red": "hurtlut", "fade": "fade",
                   "return_height": "pivot_distance", "pivot_height": "pivot_height", "sprite_scale": "sprite_scale"},
    "DAMP_PLATFORM": {"index": "platform_mask", "ledge": "platlocked"},
    "DAMP_SLIDE": {"immunity": "indestructible", "active": "sliding", "wind": "wind_zone", "vx": "slide_velocity[0]",
                   "vy": "slide_velocity[1]", "limit": "slide_limit", "normal": "slide_normal", "push_x": "push_x",
                   "push_y": "push_y"},
    "CONTROL_STATE": {"flags": "draw_flags", "fadedout": "fadedout", "bombs": "brun_bombs", "bomb_delay": "brun_bomb_timer"},
    "DAMP_MOVE": {"lastloc": "lastloc", "vpn": "vpn"},
    "DAMP_VIEW": {"sniper_mode": "sniper", "sniper_ready": "snipergo"},
    "DAMP_CAMERA": {"arenaShowOn": "arenashowon", "anim": "anim"},
    "MUSE_ANIM": {"anim": "anim", "last": "animlast", "frame": "animframe", "arenaShowOn": "arenashowon"},
}
WHOLE = {"FLOOR_FACE": "standface", "BOARD_HEADING": "targetvpn", "MUSE_ACTION": "muse_action"}
# offsetof(Damp, old): the first member of a former byte range, and the first float of the teleport position
OFFSETS = {"motion": "lastloc", "cursor": "cursor_x", "view": "collis.alplatobj", "camera": "arenashowon",
           "movement": "lock_scale", "angles": "bullet_view", "state": "music", "palettes": "platform_mask",
           "collision": "indestructible", "inventory": "draw_flags", "teleport_pos": "teleport.x"}
MARK = "PS1 damp_loc */"                 # present in traverse.h once the new definition is installed


# other variables of the record's type: (file, name)
OTHERS = {"src/main/savegame.c": {"copy"}, "port/game/savegame.c": {"copy"}, "port/game/save_records.h": {"d"},
          "port/tests/test_game.c": {"d", "e"}}
DEFINE = re.compile(r"^[ \t]*#[ \t]*define[ \t]+\w+(?:\([^)\n]*\))?((?:\\\r?\n|[^\n])*)", re.M)


def rewrite(text, done, others=()):
    """Rename access paths in one file. `done`: the tree already has the new definition (second run)."""
    toks = tidy.lex(text)
    for m in DEFINE.finditer(text):                       # macro bodies are code too
        for t in tidy.lex(m.group(1)):
            t.start += m.start(1)
            t.end += m.start(1)
            toks.append(t)
    toks.sort(key=lambda t: t.start)
    edits, manual = [], []
    for i, t in enumerate(toks):
        if t.kind != "id":
            continue
        nxt = toks[i+1] if i+1 < len(toks) else None
        nn = toks[i+2] if i+2 < len(toks) else None
        prev = toks[i-1] if i else None
        if prev is not None and prev.kind == "op" and prev.text in (".", "->"):
            continue
        if (t.text == RECORD or t.text in others) and nxt is not None and nxt.text in (".", "->") and nn is not None \
                and nn.kind == "id" and nn.text in MEMBERS and not done:
            edits.append((nn.start, nn.end, MEMBERS[nn.text]))
        elif t.text == "offsetof" and i+5 < len(toks) and toks[i+1].text == "(" and toks[i+2].text == "Damp" \
                and toks[i+3].text == "," and toks[i+4].kind == "id" and toks[i+5].text == ")" and not done:
            old = toks[i+4].text                              # the port's save records name the start of a run of words
            new = OFFSETS.get(old, MEMBERS.get(old))
            if new:
                edits.append((toks[i+4].start, toks[i+4].end, new))
        elif t.text in VIEWS:
            if nxt is not None and nxt.text == "." and nn is not None and nn.kind == "id" and nn.text in VIEWS[t.text]:
                edits.append((t.start, nn.end, RECORD+"."+VIEWS[t.text][nn.text]))
            else:
                manual.append((text.count("\n", 0, t.start)+1, t.text+(" ."+nn.text if nn is not None and nxt.text == "." else "")))
        elif t.text in WHOLE:
            edits.append((t.start, t.end, RECORD+"."+WHOLE[t.text]))
    for a, b, new in sorted(edits, reverse=True):
        text = text[:a]+new+text[b:]
    return text, len(edits), manual


def blank(text, start, end):
    """Remove a block but keep its line count (a .c file's line numbers reach the code through __LINE__)."""
    return text[:start]+"\n"*text[start:end].count("\n")+text[end:]


def headers(files):
    """The structural edits: new definition, views and their macros removed."""
    t = files["src/include/traverse.h"]
    if MARK not in t:
        a = t.index("/* The player. One object of 724 bytes")
        b = t.index("} Damp;")+len("} Damp;")
        t = t[:a]+NEW_STRUCT+t[b:]
        files["src/include/traverse.h"] = t
    t = files["src/include/tr_damp.h"]
    if "DampAir" in t:
        a = t.index("/* PC-only subviews into the opaque ranges of Damp")
        b = t.index("#endif", a)
        keep = ("/* The plane under the player. traverse.h cannot name Plane3D: any way of making the type visible there\n"
                " * (an include, a moved typedef, a structure tag) adds a declaration to other units and moves their BSS. */\n"
                "#define STAND_PLANE (*(Plane3D **)&damp_loc.standplane)\n\n")
        files["src/include/tr_damp.h"] = t[:a]+keep+t[b:]
    t = files["src/include/pickup.h"]
    if "DampMovement" in t:
        a = t.index("#pragma pack(1)\ntypedef struct { Point3D lastloc;")
        b = t.index("#endif", a)
        files["src/include/pickup.h"] = t[:a]+t[b:]
    t = files["src/main/muse5.c"]
    if "MuseAnimation" in t:
        a = t.index("/* Animation prefix shared with DampAnim")
        b = t.index("\n", t.index("#define MUSE_ACTION"))
        files["src/main/muse5.c"] = blank(t, a, b)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tree", help="staging tree (headers to TREE/inc, sources to TREE/src/..., port and play to TREE/port, TREE/play)")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    if bool(a.tree) == a.apply:
        ap.error("give --tree DIR or --apply")
    paths = [p for base in ("src", "port", "play") for p in sorted((ROOT/base).rglob("*"))
             if p.is_file() and p.suffix.lower() in (".c", ".h")]
    def staged(p):
        """A file already in the staging tree (an earlier layer put it there) is the input."""
        rel = p.relative_to(ROOT).as_posix()
        if a.tree:
            q = Path(a.tree)/("inc/"+rel[len("src/include/"):] if rel.startswith("src/include/") else rel)
            if q.is_file():
                return q
        return p
    files = {p.relative_to(ROOT).as_posix(): staged(p).read_bytes().decode("latin-1") for p in paths}
    original = dict(files)
    done = MARK in files["src/include/traverse.h"]
    total, manual = 0, []
    for name in files:
        files[name], n, m = rewrite(files[name], done, OTHERS.get(name, ()))
        total += n
        manual += [(name, *x) for x in m]
    headers(files)
    changed = [n for n in files if files[n] != original[n] or (a.tree and n.startswith("src/include/"))]
    for name in changed:
        if a.apply:
            out = ROOT/name
        elif name.startswith("src/include/"):
            out = Path(a.tree)/"inc"/name[len("src/include/"):]
        else:
            out = Path(a.tree)/name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(files[name].encode("latin-1"))
    print(f"{total} access paths renamed in {len(changed)} files")
    for name, line, what in manual:
        print(f"  by hand: {name}:{line} {what}")


if __name__ == "__main__":
    main()
