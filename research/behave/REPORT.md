# Behaviour comparison blocked at startup (2026-12-19)

The original exited before frame 1 in two idle probes. No original versus build
comparison was possible. No game process remained after the probes.

## Preparation

From the repository root, both D56 commands stopped with the same error.

```text
python -B tools/rundir.py behave_o
python -B tools/rundir.py behave_b --exe build/play/MDKD3D.EXE
unpinned or changed asset assets/gog/dxcfg.ini
```

The source INI specifies `display=3840x2160@240` (SHA-256 prefix `4d1b34ccf512`).
The pinned copies specify `display=desktop` (`d27b443b1fe8`). This is input
drift. Neither incomplete folder was run. No asset or pin was changed.

I rehashed all 77 files in each existing D56 folder, `build/rt/orig` and
`build/rt/play`. All matched their rundir manifests and all GOG files matched
the pins. The original EXE is `fabf7169eeb6`. The old play EXE (`fb56f0996220`)
differs from the current build (`16db0162c217`). I did not pair the old EXE
with the current MAP or run either reconstructed EXE.

## Probe and evidence

The existing `build/rt/scripts/idle8.json` contains only `[[8,"end"]]`.
Both runs used 10 Hz wall-clock sampling and sent no keys.

```text
python -B tools/rtprobe.py orig build/rt/scripts/idle8.json --out build/behave/idle.jsonl --vars playing_intro
python -B tools/rtprobe.py orig build/rt/scripts/idle8.json --out build/behave/idle2.jsonl --vars playing_intro
```

Both logs begin with successful reads at t=0. The only sampled values were
`game_state=menu_mode=level_index=frame_count=blink_counter=playing_intro=0`,
`pos=[0,0,0]`, `vpn=0` and `arena=null`. These startup zeros do not establish
initialized state. The probe logged 7 and 2 external input events respectively.
Both commands returned 1. Their final records were

```jsonl
{"t": 1.01, "event": "exited", "code": 1}
{"t": 0.3, "event": "exited", "code": 1}
```

## Classification and limits

The probe environment reported `WinSta0`, thread desktop
`CodexSandboxDesktop-7a01ef98c541e1c4d7bc0735fd7d68` and a null foreground window.
This matches the private-desktop startup failure described in `tools/rtprobe.py`
(`Game`). In `src/main/main.c:390-391`, window initialization failure returns 1
before the disc check at line 414. The exit code alone cannot prove that branch.
The elapsed times and input counts differ between original-only attempts.
These are environment observations, with no evidence of a no-CD or reconstruction
defect. Runtime work stopped at the sandbox boundary.

Levels 1–6, movement, same-build save/load and both cross-load directions remain
untested. No paired fields, frame-aligned samples or saves were obtained.
