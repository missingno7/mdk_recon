# SDL3 backend

Original paths refer to the reconstructed PC units at mdk_recon 5f0df89. Native files use the same basenames in this directory.

- platform.c (new platform code) owns the SDL window and renderer.
- share/window.c (new platform code) SDL window, focus and quit events.
- share/wintime.c (new platform code) SDL ticks with 32-bit wrap or a bounded simulation clock.
- share/winkeys.c (substantially rewritten) SDL physical keys to DirectInput and latched key bits.
- share/wininput.c (new platform code) relative mouse, wheel and SDL gamepad axes with the original dead zone.
- main/ddraw.c (new platform code) CPU and SDL renderer share a lockable RGB565 screen.
- main/winvideo.c (substantially rewritten) portable row expansion and whole-frame clears for shake.
- d3d/palette.c (mechanically adapted) RGB565, config.brightness and original effect, omitting hardware palette writes.
- share/winsound.c (new platform code) SDL stream, 256 sample and duplicate slots, DirectSound gain and pan.
- d3d/d3d_device.c (new platform code) clip and flush the SDL scene in submission order.
- d3d/d3d_init.c (mechanically adapted) suspend and resume the current batch without COM.
- d3d/d3d_execute.c (new platform code) SDL geometry with affine UVs, fans and gradient lines.
- d3d/d3d_overlay.c (mechanically adapted) original additive RGB565 box, platform includes.
- d3d/texture.c (substantially rewritten) SDL texture cache, indexed conversion and original material setup.
- d3d/gfxtback.c (substantially rewritten) wrapped RGB565 rows replace tiled DirectDraw blits.
- d3d/optd3d.c (adapted) Video dispatch and original Direct3D submenu and feature test.
- optvideo.c and settings.c (new platform code) live Video options and user profile storage.
- surfaces.c (new platform code) CPU surfaces for the tunnel background.
- movie.c (new platform code) movie frame surfaces, palette expansion and ending event loop.
- movie_audio.c (new platform code) SDL stream and PCM ring for decoded movie audio.
