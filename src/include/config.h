#ifndef MDK_CONFIG_H
#define MDK_CONFIG_H

extern char cddata[128], hddata[128];
extern int hduse, debug_enabled;
extern int soundfx, soundmusic;
extern int config_changed, exclusive_buttons[];
extern int skill, brightness, forcepcorrect;
extern int joytype, joyon, mouseon, mouseyreversed;
extern char joywaxesmap[], mousewaxesmap[];
extern int joywbuttmapa[], mousewbuttmapa[];
extern float mousewxscale[];
extern int keyleft, keyright, keyup, keydown, keyjump, keysidel, keyside, keysider;
extern int keysniper, keyfire, keyturbo, keysturbo, keylookup, keylookdown;
extern int keyzoomin, keyzoomout, keyitemnext, keyitemprev, keyitemuse;

#endif
