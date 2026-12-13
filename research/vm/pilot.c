/* Compile-only profile control. Insert into the vm01a TU at the extern declaration. */
extern float target_yaw, player_heading, elapsed_vm;
extern Point3D target_position, player_location;
extern alien_data *alternate_target, *secondary_target;
extern byte *command_table;
extern char loop_message[];
extern void unmodeled(int);

#define STOP_SCRIPT(a) { (a)->cmdptr = 0; SCRIPT(a).depth = 0; TIMERS(a)[SCRIPT(a).depth] = 0; return; }
#define READ_VALUE(dest) \
    vtype = *xcmdptr++; \
    if (vtype == 3) { dest = *(float *)xcmdptr; xcmdptr += 4; } \
    else { vnum = *xcmdptr++; vptr = get_var_ptr(alien, vtype, vnum); dest = *vptr; }

void tcmd_alien(alien_data *alien)
{
    byte *dptr, *state_ptr, *statee_ptr, *xcmdptr;
    int op, cmd, whotype, ival, count, whonumb, en, no;
    int vtype, vnum, onoff, cmptype, curmaxid;
    int *fptr, state_cmd, opcount, lval;
    float dist, dist2, ang, fval, fval2, sinta, costa, xdiff, ydiff, zdiff;
    float *vptr, xval, yval, zval, dpct, wpct;
    badguy *enemy;
    arena_struct *arena;
    char *whoname, matchname[32];
    CmdParms cmdprms;
    target_position = player_location;
    target_yaw = player_heading;
    if (alien->target_kind != 2) {
        if (alternate_target) {
            target_position = alternate_target->pos;
            target_yaw = alternate_target->vpn;
        } else if (secondary_target) {
            target_position = secondary_target->pos;
            target_yaw = secondary_target->vpn;
        }
    }
    xcmdptr = alien->cmdptr;
    if (alien->pausetime > 0) {
        alien->pausetime -= elapsed_vm;
        if (alien->pausetime > 0) return;
        alien->pausetime = 0;
        xcmdptr = alien->pauseloc;
    }
    enemy = alien->model;
    arena = alien->arena;
    opcount = 0;
    for (;;) {
        op = *xcmdptr++;
        if (op == 255) break;
        opcount++;
        if (opcount > 1000) {
            sprintf(loop_message, "Alien %s looped %d commands, off %lx", enemy, opcount, xcmdptr-command_table);
            debug_error(loop_message);
            alien->cmdptr = 0;
            return;
        }
        switch (op) {
        /* CASES */
        default: {
            char mess[100];
            sprintf(mess, "%s %s Unknown command opcode %d %lx", arena, alien->model, op, xcmdptr-command_table);
            debug_error(mess);
            STOP_SCRIPT(alien)
        }
        }
    }
    alien->hitPart = 0;
}
