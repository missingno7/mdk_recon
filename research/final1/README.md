# final1: completion and cleanup campaign (started 2026-12-19)

Owner: the supervisor session. Machine-readable state for detecting regressions through both phases.

| File | Contents |
|---|---|
| `baseline0.json` | `python tools/baseline.py save`: every inventory entry with class, unit, public, extent, closure and unproven dependencies; D32 scopes; D37 runtime entries; D39 discharges; D34 coverage. HEAD fc9332a, before any change. |
| `port_tests0.log` | `ctest` of the native port at the same commit (9 of 9 pass; MinGW GCC, SDL 3.4.16). |
| `envsweep.py` | Does a function's code depend on the compiler's cwd or header root length? (Q11 mechanism.) |
| `brief_hard.md` | Brief of the four function lanes f1_stream, f1_cam, f1_conn, f1_damp. |

Compare any later state with `python tools/baseline.py diff research/final1/baseline0.json` (fresh run; nonzero when
a STRICT function, a closed binding, a certificate, a runtime entry or a D39 discharge is lost).

## Baseline (fresh `tools/verify.py` path, 2026-12-19)

| Class | Functions | Bytes |
|---|---:|---:|
| Game C, STRICT closed | 1,068 | 323,553 |
| Game C, STRICT pending-binding | 93 | 156,615 |
| Game C, open | 9 | 14,838 |
| Assembly, STRICT closed | 97 | 29,229 |
| Runtime library, STRICT | 307 | 37,988 |
| Runtime library, RELOC_NORMALIZED | 3 | 262 |
| Import thunks (D34, separate) | 109 | 654 |

Certificates: 21 OBJECT_STRICT, 3 SEGMENT_STRICT, 1 of 4 file-backed sections (.idata, 3,584 B). D39: 272 discharges
over 40 placements, 265 closed. 43 hypothesis bindings.

Open game functions: WinMain 0040272c (856, one patched byte in the distributed file, D14), calc_camera 004174d0
(2,584), check_connect 0041c550 (3,444), MemError 00424540 (16, exact code, storage rule), STREAM_init 00433b50
(3,168), DAMP_ControlSnowBoard 0046ac4c (4,684), and three held third-party MVE entries 00485ba0 (25), 00485be0 (24),
00485d40 (37).

## Negative result: the four open C functions do not depend on the build path (2026-12-19)

Watcom 11.0's back end reads stale heap memory in two known places, which makes some code depend on the length of
the compiler's working directory and of the header root (Q11; setup_one_ob_'s natural spelling is exact only at
37 to 40 bytes). The four best stored bodies were compiled at every cwd length from 25 to 110 bytes and with the
header root lengthened by 0 to 12 bytes (1,118 combinations each, old tree of commit 1480ab0 where they score as
documented). Each function gave exactly one code:

| Function | Score | Distinct codes |
|---|---:|---:|
| calc_camera_ | 39 | 1 |
| DAMP_ControlSnowBoard_ | 158 | 1 |
| STREAM_init_ | 22 | 1 |
| check_connect_ | 862 | 1 |

So the residue of these four is not the original build path. It is in the source.
