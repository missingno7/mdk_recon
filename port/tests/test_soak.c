/* One process per campaign level. Run through CTest in a disposable profile. */
#include "platform/backend.h"
#include "core/files.h"
#include "game_main.h"
#include "game.h"
#include "mdkstate.h"
#include "camera.h"
#include "world.h"
#include "fall_3d.h"
#define SDL_MAIN_HANDLED
#include <SDL3/SDL_main.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int level, target, active, falls, pauses, menus, jumps, chutes, scopes, zooms, deaths;
static int moving, firing;
static const char *shots;
static uint32_t seed;
static bool held[SDL_SCANCODE_COUNT], want[SDL_SCANCODE_COUNT];

static void fail(const char *reason)
{
    fprintf(stderr, "level %d frame %d mode %d menu %d active %d: %s\n", level,
            GAME_STATE.frame_count, GAME_STATE.game_state, GAME_STATE.menu_mode, active, reason);
    exit(EXIT_FAILURE);
}

static uint32_t random_word(void)
{
    /* Independent of the game's rand() stream. */
    seed ^= seed << 13;
    seed ^= seed >> 17;
    seed ^= seed << 5;
    return seed;
}

static void send_keys(void)
{
    for (int i = 0; i < SDL_SCANCODE_COUNT; ++i) {
        if (held[i] == want[i])
            continue;
        SDL_Event event = {0};
        event.type = want[i] ? SDL_EVENT_KEY_DOWN : SDL_EVENT_KEY_UP;
        event.key.scancode = (SDL_Scancode)i;
        event.key.down = want[i];
        if (!SDL_PushEvent(&event))
            fail(SDL_GetError());
        held[i] = want[i];
    }
    memset(want, 0, sizeof want);
}

static void capture(const char *name)
{
    char path[1024];
    int n = snprintf(path, sizeof path, "%s/level%d-%s.bmp", shots, level, name);
    if (n < 0 || (size_t)n >= sizeof path)
        fail("screenshot path too long");
    SDL_Surface *surface = SDL_CreateSurfaceFrom(640, 480, SDL_PIXELFORMAT_RGB565, screen_pixels(), 1280);
    if (!surface || !SDL_SaveBMP(surface, path))
        fail(SDL_GetError());
    SDL_DestroySurface(surface);
}

static bool finite_point(Point3D p)
{
    return isfinite(p.x) && isfinite(p.y) && isfinite(p.z);
}

static void traverse(void)
{
    static int menu_age, pause_age;
    static uint32_t choice;
    static Point3D previous;
    if (!finite_point(damp_loc.pos))
        fail("nonfinite player");
    if (game_paused) {
        ++pauses;
        if (++pause_age == 18)
            want[SDL_SCANCODE_P] = true;
        return;
    }
    if (GAME_STATE.menu_mode == SubModeOptions) {
        ++menus;
        if (++menu_age == 24)
            want[SDL_SCANCODE_ESCAPE] = true;
        return;
    }
    menu_age = pause_age = 0;
    moving += active && (damp_loc.pos.x != previous.x || damp_loc.pos.y != previous.y);
    previous = damp_loc.pos;
    firing += damp_loc.firing != 0;
    jumps += damp_loc.jumping != 0;
    chutes += damp_loc.chuting != 0;
    scopes += damp_loc.sniper != 0;
    if (damp_loc.sniper && damp_loc.zoom_speed != 0 && ++zooms == 20)
        capture("scope");
    if (active == 150)
        capture("walk");
    if (active == target - 1)
        capture("end");

    /* Alternate short movement bursts with stationary aiming. Holding jump
     * during descent opens the ribbon chute in traversal. */
    int phase = active % 960;
    if (phase == 560)
        want[SDL_SCANCODE_F12] = true;
    else if (phase == 620)
        want[SDL_SCANCODE_P] = true;
    else if (phase >= 300 && phase < 530) {
        if ((phase == 320 && !damp_loc.sniper) || (phase == 490 && damp_loc.sniper))
            want[SDL_SCANCODE_SPACE] = true;
        if (damp_loc.sniper) {
            want[SDL_SCANCODE_A] = phase >= 363 && phase < 402;
            want[SDL_SCANCODE_LCTRL] = phase >= 407 && phase < 419;
            want[SDL_SCANCODE_Z] = phase >= 430 && phase < 460;
        }
    } else if (phase < 300 || phase >= 650) {
        int step = phase < 300 ? phase : phase - 650;
        if (step % 75 == 0)
            choice = random_word();
        want[SDL_SCANCODE_UP] = true;
        want[SDL_SCANCODE_LSHIFT] = step >= 75 && (step < 150 || (choice & 1));
        want[SDL_SCANCODE_LCTRL] = step % 75 < 50;
        want[SDL_SCANCODE_LALT] = (step >= 155 && step < 235) || damp_loc.falling;
        if (step >= 75 && step % 75 < 8 + (int)(choice % 28))
            want[(choice & 16) ? SDL_SCANCODE_LEFT : SDL_SCANCODE_RIGHT] = true;
    }
    ++active;
    if (active == target) {
        mdk_platform_run_options(GAME_STATE.frame_count + 1, NULL);
        GAME_STATE.quit_game = 1;
    }
}

static void play(void)
{
    /* poll_keyboard pumps again within a frame. CTest also bounds stalls
     * that never return to the event source. */
    static int last = -1, repeats;
    static bool entered;
    static int resume_frame;
    int frame = GAME_STATE.frame_count;
    if (last == frame) {
        if (++repeats > 10000)
            fail("frame stalled");
        return;
    }
    if (frame < last)
        fail("frame counter went backwards");
    last = frame;
    repeats = 0;
    if (!finite_point(VIEW.vrp) || !finite_point(VIEW.vpn) || !finite_point(VIEW.vup) ||
        !isfinite(VIEW.width) || !isfinite(VIEW.vpn_ang) || !isfinite(VIEW.vpn_zang))
        fail("nonfinite camera");
    for (int row = 0; row < 3; ++row)
        for (int col = 0; col < 4; ++col)
            if (!isfinite(VIEW.orth_mat[row][col]) || !isfinite(VIEW.norm_mat[row][col]))
                fail("nonfinite camera matrix");
    if (GAME_STATE.menu_mode != SubModeNone && GAME_STATE.menu_mode != SubModeOptions)
        fail("unexpected menu");
    switch (GAME_STATE.game_state) {
    case ModeIntro:
    case ModeOptions:
        if (active || falls) {
            if (entered && player.deaths == deaths + 1) {
                ++deaths;
                entered = false;
                resume_frame = frame + 360;
            }
            if (!resume_frame || frame > resume_frame + 30)
                fail("unexpected return to front end");
            /* Death creates LASTGAME and selects Resume. */
            want[SDL_SCANCODE_RETURN] = frame == resume_frame;
        } else if (frame == 360) {
            /* New Game covers the briefing and orbital descent. The menu's
             * level select maps number keys 3..8 to the data file numbers. */
            GAME_STATE.level_select = level != 1;
            want[level == 1 ? SDL_SCANCODE_RETURN : SDL_SCANCODE_1 + level_order[level - 1] - 1] = true;
        }
        break;
    case ModeStats:
        want[SDL_SCANCODE_ESCAPE] = frame % 30 == 0;
        break;
    case ModeFreefall:
        if (fall.kurt && !finite_point(fall.kurt->pos))
            fail("nonfinite freefall player");
        if (++falls == 550)
            capture("fall");
        want[SDL_SCANCODE_LEFT] = falls % 160 < 32;
        want[SDL_SCANCODE_RIGHT] = falls % 160 >= 80 && falls % 160 < 112;
        want[SDL_SCANCODE_LALT] = falls % 160 >= 120;
        break;
    case ModeTraversal:
        resume_frame = 0;
        if (GAME_STATE.level_index != level - 1)
            fail("wrong campaign level");
        /* traversal_init polls for all keys up before its first frame. */
        if (entered)
            traverse();
        entered = true;
        break;
    default:
        fail("unexpected game mode");
    }
    send_keys();
}

int main(int argc, char **argv)
{
    char error[1024];
    SDL_SetMainReady();
    if (argc != 5)
        fail("expected DATA LEVEL FRAMES SHOTS");
    level = atoi(argv[2]);
    target = atoi(argv[3]);
    shots = argv[4];
    /* On level four the player can still be airborne on the first attempt
     * to enter sniper mode. Allow three full input cycles for coverage. */
    if (level < 1 || level > 6 || target < 3000 || target > 100000)
        fail("expected level 1..6 and 3000..100000 traversal frames");
    if (!mdk_files_set_root(argv[1], error, sizeof error))
        fail(error);
    FILE *cfg = fopen("MDK.CFG", "w");
    if (!cfg || fclose(cfg))
        fail("cannot reset test profile");
    seed = 0x4d444b00u + level;
    mdk_video_option("renderer", "original");
    mdk_platform_headless(1);
    mdk_platform_run_options(target * 2 + 3000, NULL);
    mdk_platform_set_event_source(play);
    int status = mdk_game_main(1, argv);
    printf("Level %d (map %d) active %d fall %d menu %d pause %d move %d fire %d "
           "jump %d chute %d scope %d zoom %d hp %d deaths %d\n",
           level, level_order[level - 1], active, falls, menus, pauses, moving, firing,
           jumps, chutes, scopes, zooms, player.health, deaths);
    if (active != target || (level == 1 && !falls) || !menus || !pauses || !moving ||
        !firing || !jumps || !chutes || !scopes || zooms < 20)
        fail("missing gameplay coverage");
    return status || mdk_platform_result();
}
