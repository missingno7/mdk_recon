# MDKD3D image and binding proposal

The playable link differs in **74,456 of 671,232 bytes**. The historical WinMain control differs in **41,352**. Both images remain **UNRESOLVED**. The six proposed D39 cases close 26 bindings under review. No new function or section credit is claimed.

## Reproduction and scope

The [manifest](../../candidates/image5/manifest.json) pins cleanup commit `0f77e85ea120e6025aa01b3de7fe6db15409ca92`, its ledger and D34 inputs. Apply 29 full copies and retire only `play/decoder_end.asm`. The [unified diff](../../candidates/image5/changes.patch) and [line ranges](lines.csv) list every change against that base. Both patches applied byte-for-byte in scratch. fall_3d, main, optkey, tr_alien and traverse retain the concurrent cleanup changes. Game function bodies, accepted compiler flags, frozen order, inventory and catalog are unchanged. Reissue the ledger if the base changes.
Run `python -B research/image5/dry_run.py` from the repository root. It snapshots both trees in build/image5, checks hashes and pin stability, retains the shared include path and the 42-character D42 compiler cwd, then runs baseline.snapshot and playbuild independently on each side. [Summary](summary.json) and [field accounting](account.json) come from out/summary.json and out/after-link/account.json. Only the original image supplies expected bytes. No linked program ran.
Run `tests.py`, `stability.py`, `bindings.py` and `controls.py` under research/image5 the same way after staging. [Verifier-only patch](verifier.patch) is a subset of the full diff. The supervisor owns review. No publication.
An isolated copy of the old headers changed drawbsp and tr_alcmd generation despite identical content. An interim cleanup ddraw also failed the D34 derivation on both sides despite matching import bytes. Rebased after its revision. No exception was added.

## Whole file, fixed oracle offsets

| Region | Before | Playable | Historical main |
|---|---:|---:|---:|
| Headers | 220 | 5 | 4 |
| AUTO | 96,874 | 39,469 | 7,721 |
| .idata | 0 | 0 | 0 |
| DGROUP | 40,477 | 32,959 | 32,957 |
| .bss on disk | 0 | 0 | 0 |
| .reloc | 5,124 | 2,023 | 670 |
| Total | 142,695 | 74,456 | 41,352 |

Layout's 142,694 and this replay differ by a timestamp byte. All runs have zero extra file bytes, 18,937 HIGHLOWs, identical imports, no W1027 and two W1008 requests for LIBC and OLDNAMES from DINPUT. There is no UNDEFSOK. D34's independent certificate remains 3,584 bytes with 109 transfers and 654 transfer bytes assessed separately.

## Link evidence

The earlier WLIB recipe put OMF decoder and VGA code in _TEXT ahead of CRT members. MSVC 4.2 LINK /LIB converts both to COFF (two LNK4033 notices), retaining their language decorations and reversing fixups within OMF data records. Together with three /Zl C units this yields the observed .text family after DirectInput. The pinned MS tool and stock WLINK 2.18 use their own record and alignment rules.
An EXTRN-only play input before finish requests the data member, setup, VGA, player and context. Player pulls the decoder. The old command-line REFERENCE pulled context early. This reproduces the measured extraction sequence including otherwise uncalled entry points. The historical archive recipe remains an **evidence limit**. See [stepwise relinks and request reversal](controls.json).
The following cumulative controls use identical DX3 imports. Reversing just the setup and VGA requests instead produced 74,469 differences and swapped their relative order. The first request test located setup at 00485b90 and VGA at 00485e50. The reverse put VGA at 00485b90 and setup at 00485bc0.

| Increment | Differing bytes |
|---|---:|
| MS library, requests, decoder endpoint and nt_win | 131,154 |
| COFF movie storage and early x87 scratch | 127,544 |
| Game definitions and split overlays including remap bias | 123,623 |
| Remaining assembly segment alignments | 120,886 |
| Separate PLAY helper | 74,547 |
| Interleave decoder tables | 74,456 |

The historical control restores WinMain and omits the helper, reusing every other object. CRT memset is at 004793c0. DirectInput starts 00484ad0, setup 00485b80, VGA 00485e40, player 00485e70, context 00487720, decoder 00487c2c and first transfer 0048e13c. The decoder owns the one-past PUBLIC consumed at 00486104. The gate requires that exact module, segment, extent, pointer and target, and gives the label no callable extent.
D58 is an **evidence limit** for a historical source build of the GOG file. Both links contain E8 at 00402945 where GOG has B8. The control retains the original verify_cd displacement. Play redirects that call into a separately identifiable PLAY segment after CRT, 12 bytes plus four bytes of linker alignment. COFF code and transfers then move by +16. No disc-check byte was edited.
Stock `system nt_win` selects “this is a Windows NT windowed executable” and e_lfanew 128, replacing “this is a PE executable” and 112. A runtime-only setting retained the shorter stub. The historical header differs only at offsets 136–139, the COFF timestamp (oracle 33b7f0d7). Play also differs at 292, the relocation size low byte. **No behavioural significance** for the timestamp. It is generated afresh.

## Initialized and uninitialized storage

Moved the main prefix, fall named parts and radar ring, keyboard tables, save buffer, strike cylinder, BSP message and camera keys, window names, scan codes and pixel remap bias into the respective reading or adjacent owner units. Removed duplicate definitions from native storage. Paragraph _DATA declarations in six assembly units reproduce the observed rounding on segment boundaries including empty contributions. The specific empty SEGDEF owner among adjacent assembly units is inferred.
Main's 24-byte prefix immediately before level_order occurs at 00490018, 004999d0 and 004909b0 in MDKD3D, MDK95 and MDK3DFX. It includes an inferred eight-byte version slot. An unread word following a shorter string cannot be excluded. Ownership and the collide_aliens role remain distinct questions.
st3 retains the release strings and their two pointers after cdcheck. No reader proves the owner. reverse_bsp_order follows drawobj despite a drawbsp reader, and null_uv has three users. Both remain separate overlays. Moving raster_bias to raster_float produced a D15 contribution outside the certified D32 scope. It stays separate pending review (**verifier limit**).
Movie flags, display mode and the DPCM table travel with a provisional MS library data member. Its 58 tentative definitions allocate c_common at 0059a228 after CRT instead of preceding CRT in Watcom _BSS. Of these starts, 57 still differ. The exact allocation mechanism, historic spellings and member ownership are an **evidence limit**. Reversing all 58 tentative declarations moved zero starts. Of the 26 targets from 0059a6b4 onward, 23 are imported by the decoder. That grouping alone cannot distinguish COMMON from a shared storage contribution. No symbols were renamed to steer allocation. See the [earlier COMMON probes](../tables/REPORT.md).
The following oracle zero ranges have no evidenced producer (**missing reconstruction**). Negative numbers are linked minus original. No filler was introduced.

| Oracle gap | Effect |
|---|---|
| 00491190–93 | −4 from display_lut to strikeCylinder inclusive |
| 00491e94–ab | −28 to 00491ee4, then −32 from 00491ef0 after paragraph rounding |
| 004922f4–f7 | −36 through YI end 00499c36, then −32 at .rdata 00499c38 |
| 00499f20–23 | Between the movie signature and error strings, −36 through 0049bcf4 |

The same 24 zeros follow the vectors starting at 0049b8c0 and 00492810 in the siblings. Other successors prevent attributing them to a particular structure. The d3d_device initialized tail also lacks a word. The unbacked d3d_device ends at 00581e94, four bytes before d3d_init's required 00581e98. No direct field identifies an owner for either word. ddraw resumes at 00582a90. The +4 D39 veto stays in force.
st4 retains two shared x87 scratch values after abortcon. fistp_temp lands at 004d3a38. fp_control is at 004d3a34 instead of 004d3a3c. The four bytes at 004d3a34 and the scratch owner are unproven (**evidence limit**).

## Accounting for residual bytes

[account.py](account.py) checks all 18,937 absolute and 6,948 relative targets in both links against the image4 census, including the complete HIGHLOW site bijection, MAP starts, zero gaps and tails. Its pairing coordinates are diagnostic only. At paired positions the sole non-field difference is D58. The raw counts above include displaced runs, so field counts cannot be added to them.
The control's 7,721 AUTO differences comprise 6,774 DGROUP address bytes, one save_name−1, three YI end, 872 COMMON, 63 d3d_init, seven x87 and one opcode. Play adds 112 code-target bytes and three redirect bytes at paired sites. DGROUP has 335 changed internal address bytes and play adds 56 code-pointer bytes. All other raw differences there arise from the shifts above.
WLINK groups 147 pages. Play moves 1,656 HIGHLOW sites, the control 506. Play has 73 ABSOLUTE pads and a 39,196-byte directory, control and oracle 71 and 39,192. Page migration and WLINK's 256-entry block order amplify raw differences.
MASM 6.00B switches between code and actual decoder tables at their related routines. Moving row offsets, selectors and dispatch tables out of a single final .data run preserves segment bytes and the complete fixup multiset. The historical control's changed decoder ranks fall from 312 to 106 of 396 in code and 32 to zero of 48 in data. After undoing block order and grouping shared page pairs the changed ranks span 0048d1b8?0048dec5 in the presenter and palette code. This edit alone changed the historical control from 41,821 to 41,352 differing bytes. No other rank differs. Exact record boundaries are an **evidence limit**. Equivalent ordering of disjoint base fixups has **no behavioural significance**.

## Verification and pending bindings

`baseline.compare()` gives zero losses. WinMain at 0040272c (856 bytes) remains outside STRICT. Game and assembly STRICT remain 1,266 / 523,379 bytes. Closed 1,201 → 1,227. Pending 65 / 126,801 bytes → 39 / 120,478. D39 placements 42 → 47, discharges 285 → 311. D32 remains 21 OBJECT_STRICT and three SEGMENT_STRICT. Runtime remains 307 STRICT / 37,988 bytes and three RELOC_NORMALIZED / 262 bytes.
The D63 proposal covers five exact byte tables and five literal character buffers. Require the reviewed source and preprocessed form, complete compiled DGROUP bytes and named STRICT load or address-taking evidence. The D62-style exception for optsave_action_ requires all 13 HIGHLOW operands including 11 direct starts, +1 and the indexed −1 at 0042b8af. The negative field cannot establish the base.
D39 proposal for six pinned intervals only. Retain shape, reservation, alignment, order, all-field and excess checks. Withhold every field of the consumer. Require three remaining distinct STRICT readers with direct, supported offset-zero PUBLIC witnesses, one per adjacent contribution including the middle. Require exactly one aligned middle placement between the outer extents. No discharge serves as evidence for another.
[Individual bindings](bindings.csv) cover the 65 previous pending readers. The 26 proposed closures are abortcon 3, bni 5, endlev 3, gfx_rle 6, mem 8 and winsound 1. Winsound already had a placement. The 285 prior records survive with only applicable source digest updates.
The remaining 36 D39 cases lack an independent start (13), second start or complete span (8), independent reader (4), multiple sites (2) or direct STRICT field (2), or have the d3d_device / d3d_init order veto (2 + 5). These are **verifier limits** and gaps in independent evidence. Three more are D40 single-site **evidence limits** for push_damp_ (collide_aliens), _movie_mode (display width and height) and _movie_apply_gradient (gradient palette). No movie COMMON placement is certified.
[29 focused tests](checks.json) passed including malformed anchors, unsupported fields, interval ambiguity, altered buffers and duplicate or misplaced endpoints. The eight changed C units each produced one variant over 40 builds, seven assembly inputs one each over two. The staged SDL3 application built under MinGW with MDK_WERROR enabled. No runtime test was performed.
