# Transformers: The Game port: notes

This file records the port: what each step found, with its evidence. The project starts from the ultimate base
(renut_nx_ultimate_base, `E:\Ports\Xbox Recomp\renut-ultimate\base`, read-only): its SDK, app, tools, Renut renderer on
deko3d and post-codegen passes. The base's own docs (docs/*.md other than this file, docs/transformers-near-exact.md and
docs/progress-log.md) are kept as they came; Katamari's notes are the worked example.

The user's request (2026-12-09): port Transformers: The Game (415607F1) "as we did Kane & Lynch", following the base's
porting prompt (filled in as `E:\Ports\Xbox Recomp\transformers\prompt.txt`). The Switch is the main goal; work
uninterrupted, decisions written down here.

## Decisions (made without asking, as the request said)

| What | Decision | Why |
|---|---|---|
| Game files | `transformers\game` from the disc image (`Transformers - The Game (USA, Europe).iso`, 4.6 GB of files, `tools/extract_iso.py`) | the request's inputs |
| Title update | **Ported with title update #1** (`TU_10LC1VH_...0081`, content 000B0000): its only file, `default.xexp`, copied next to `default.xex` in `transformers\game` (also kept in `transformers\update`); the generator applies it ("base version 0.0.0.1, new version 0.0.1.1") | the latest code the game shipped |
| DLC | "Transformers: The Game - Unlocks Pack" (content type 2, one 9-byte file `Unlock.bonus.content`) extracted to `transformers\dlc`; the runtime installs packages from the `dlc` folder (`app/src/renut_engine/dlc_install.cpp`) | the request's inputs |
| Port folder | `transformers\transformers-nx`, a new git repo whose first commit is the base's files (the same tree kanelynch-nx started from: identical but for line endings) | the request |
| Katamari's pieces | taken out as kanelynch-nx did (its commit d37c355d, renamed), then kanelynch-nx's game-agnostic SDK and tool fixes brought in (`sdk/` whole, autopilot.py, build and run scripts) | "as we did Kane & Lynch"; the same base |
| Host binaries | `sdk/out/win-amd64` (the code generator and the PC libraries), the DXC shim's `dxc-bin` and FFmpeg's generated config copied from kanelynch-nx's build of the same SDK | same sources; saves the host build (the PC build rebuilds them) |
| `app/assets` | a junction to `transformers\game` | the manifest reads `assets/default.xex`; no second copy |
| Commits | author `Iqbalriz`, the user's GitHub noreply address | the user's port rules |
| Ryujinx data folder | `E:\Ports\Xbox Recomp\New folder\ryu-data\transformers` from kanelynch's system folders, keys and firmware (bis, system, profiles, Config.json), empty sdcard | ryu-data has no `katamari` folder; kanelynch's came from the default Ryujinx folder |

## The user's decisions

- 2026-12-10, MSAA: "keep MSAA off". msaa_level = 1 stays the default in renut_play.toml (every console run used it);
  the 360's own 2x is the player's choice (msaa_level = 2), not measured on the console: the GPU is already the
  limit (16.9 ms a frame in run 13), so it would cost frame rate.

## The game (2026-12-09)

- Disc: XGD2. `default.xex` (PE name `transformers_Release.exe`): title **415607F1**, media `2A794C41`, version 0.0.0.1
  (0.0.1.1 with the title update); base `0x82000000`, entry `0x821F3C28`, image 0x950000 (9.3 MB); AES + basic
  compression.
- XDK: every static library **2.0.5426** (XAPILIB / D3D9 2.0.5426.2); **D3D9 and XAUD, not their LTCG forms**, so hooked
  Direct3D functions keep their arguments. Also XMEDIA (the movies), XMP, X3DAUD, XONLINE. Imports xam / xboxkrnl
  2.0.5759. Hexic 2 is the same XDK build (banjo-nx docs/xdk-versions.md).
- Data by kind:

| Kind | Files | Size | Notes |
|---|---|---|---|
| `TRANS.DAT` | 1 | 1,888 MB | the game's one archive |
| `.wmv` | 236 | 2.5 GB | `FMV\ENG` and `FMV\USA` (the same movies twice, e.g. `Transformers_intro.wmv` 79 MB each): XMedia, culdcept-nx's / kanelynch-nx's container |
| `.xma` | 1387 | ~195 MB | `audio\_Dialogue`, `_Music`, `_SoundFX` |
| `.cfg` | 4 | small | `audio\*.CFG` |
| update | 1 | 0.4 MB | `default.xexp` |

## Code generation (2026-12-09)

- Config `app/renut_config.toml`: the base's codegen keys that need no per-game audit (as kanelynch-nx); the register
  diet waits for this game's audits.
- First codegen (`tools/codegen.ps1`, kanelynch-nx's build of the same SDK's generator): clean on its first run, the
  title update applied ("XEX patch applied successfully: base version 0.0.0.1, new version 0.0.1.1"); no "target not
  in any function".
- Function discovery: `tools/pointer_fixpoint.py` 58 functions (one pass to the fixed point), `tools/gap_sweep.py` 33,
  both in `app/overrides.toml` with their evidence; `tools/built_ptr_scan.py`: 0 candidates (17,398 functions).
- setjmp `0x82667210` / longjmp `0x826670F0` by shape (the same XDK CRT routines as Kane & Lynch's; evidence in
  `renut_config.toml`).
- `tools/switch_check.py`: 0 tables without generated code; 2 odd shapes (bctr 0x82547EF8, 0x82549C78: tail calls
  through function tables in data, as kanelynch-nx's two).
- `tools/post_codegen.py` in full: exit 0.

## The PC build (2026-12-09)

- Host pieces from kanelynch-nx's build (same SDK): `sdk/out/win-amd64`, the DXC shim's `dxc-bin`, FFmpeg's generated
  config, `out/glslang/StandAlone/glslangValidator.exe` (the EDRAM compute shaders; the first build stopped without it).
- The shader dump (`out/renut_shader_dump`) must exist before the first configure, or Renut's gpu.cmake runs a Renut
  checkout's `tools/dump_shaders.py`, which this tree has not. `tools/transformers_shader_scan.py` (kanelynch-nx's
  scan; a single file may be given): **61 containers in the image (21 vertex, 40 pixel), none found in `TRANS.DAT`**.
  TRANS.DAT is Traveller's Tales' archive: an 8-byte header (`63FA89FF 3C740200`), plain text in places (animation
  scripts at 0x100000) and incompressible data elsewhere (64 KB windows at 1 GB and 1.5 GB do not deflate): its files
  are compressed, so a byte scan cannot see their shaders. Renut captures what the game creates at run time
  (`renut_shader_capture`) for the next build; an unpacker for TRANS.DAT is the way to have them all up front.

## Renut at Transformers' Direct3D (XDK 2.0.5426; 2026-12-09)

hexic2-nx (github.com/ChanseyIsTheBest/hexic2-nx, GPL-3.0; a shallow clone in `transformers\ref\hexic2-nx`, read
only) ported Renut to Hexic 2, which links **the same Direct3D build** (D3D9 2.0.5426.2): its hook list, layout port
and data finders apply here, at other addresses.

### Placing the hooks

- The two signature tables give leads only (`out/renut_map/find_5632.txt`: 51; `find_6534.txt`: 38): neither XDK.
- **Hexic 2's addresses minus this game's run in constant shifts**: the 48 leads that are also Hexic hooks fall into a
  few runs of one delta each (0x0FDBBA08 for the texture layout functions, 0x0FDB8F30 for the resource functions, ...):
  the library's objects are whole, only their link order differs. `out/renut_map/place.py` moves each Hexic hook by
  the delta of its nearest lead in Hexic's order, kept only where that lands on a function start here; 236 of those
  have **Katamari's instruction count exactly** (the 5632 table's count): `out/renut_map/placed.json` (285 with the
  leads). Every placed render / sampler state getter and setter is in this game's state tables (below): 0 outside.
- The rest by hand (`tools/renut_hook_map_transformers.txt`, 34 lines with evidence): `tools/renut_best_match.py`
  against kanelynch-nx's placed hooks (its generated tree is on this PC) and Hexic's distances between neighbours
  (SetStreamSource -> SetIndices +0x1A8, Swap -> Present +0x598, BeginTiling -> EndTiling +0x588, ...), the shader
  constant setters by their immediates (`addi r10,r10,2496` / 2500, `addi r11,r4,2504` / 2520), Direct3D_CreateDevice
  by `li r3,22144` (the 0x5680 device). Not linked here: DrawIndexedTessellatedVertices. Left as Katamari had them
  (unhooked): SetClipPlane and XGRegisterPixelShader, whose Hexic positions are other functions here.
- `tools/renut_hook_remap_transformers.py` (kanelynch-nx's tool, by D3D name): 314 hooks placed (30 by hand, 284 from
  placed.json), 7 left unhooked as not placed (Acquire / ReleaseThreadOwnership as Hexic, BeginRingManual,
  Buffer2Frames x2, SetTexture_Inline, DrawIndexedTessellatedVertices); report `out/renut_map/remap_report.txt`.

### Guest data

| What | Katamari | Transformers | Evidence |
|---|---|---|---|
| render / sampler state tables | `0x82AD8E48` / `0x82AD9308` | `0x827087E8` / `0x82708C98` | 100 rows (10 stubs `8220E380` / `821759F0` first) and 20; InitializeApiState sub_82375A88 `cmplwi cr6,r30,400` |
| XDK build qword | `0x82AD93F8` | `0x82708E68` | the value 2.0.5426 QFE 2 |
| VdGlobalDevice import record | `0x82000750` | `0x820007A0` | D3D_LockResource sub_8235CD38's first two references |
| D3DCAPS9 | `0x820FC1F8` | `0x82036F10` | Katamari's bytes; GetDeviceCaps sub_82368928 copies it |
| full viewport | `0x820FAEB4` | `0x82036E9C` | Katamari's bytes |
| format table | `0x820FA9D0` | `0x8201A920` | Katamari's bytes |
| no-large-pages flag | `0x8315DFE0` | `0x827AD708` | XPhysicalAlloc sub_821F4C40 (`lwz r11,-10488(0x827B0000)`, the MmAllocatePhysicalMemoryEx caller) |
| HiZ owner | `0x8315E830` | `0x828DF400` | CreateSurface sub_8235C6D0, Destroy sub_8235CB50 |
| XMemFree / XMemAlloc | `sub_824CAB98` | `sub_82358C40` / `sub_82358BA8` | Destroy frees with `lis r4,0xB1800000`; 82358C40 sends physical blocks to XPhysicalFree, the rest to the heap |
| GetCurrentThreadId | `sub_824C1C10` | `sub_823590A0` | `lwz r11,256(r13); lwz r3,332(r11); blr`, the only copy |

### The device layout

Hexic 2's (tools/renut_port_transformers.py = hexic2-nx's renut_port_hexic2.py with the addresses above): 100 render
states, the constants at +0x400 (not +0x480), every field after them 128 bytes below Katamari's, the device 0x5680.
Two of its exact edits were re-fitted to this base (d3d_native.h's FenceNoWrite / FenceRingBits block, port 435, moved
-128 too; draw.h's own-declaration range 0x2F98 -> 0x2F18).

The tool left six literals at Katamari's offsets, as it did in Hexic 2: the state getters of TessellationMode (0x28F8),
ViewportEnable (0x28CC), HalfPixelOffset (0x2940) and LastPixel (0x2938), and the two Wrap words (0x28AC / 0x28B0).
They were moved by hand, using hexic2-nx's values. tools/renut_getter_check.py (`--base 0x82000000`) compares every getter `case` with the game's own
getter at 0x827087E8 and now reports 0 differences. tools/renut_unshifted_literals.py (MARK 'transformers') lists
only the off:: constants (already Hexic's values), dirty-bit masks and other literals that are not offsets.

## First boots on the PC (2026-12-09, emulated GPU)

- `boot1` (120 s, `--banjo_renderer=emulated --gpu_plugin=xenos`): no error lines; the XMedia intro movie
  (`FMV\*\Transformers_intro.wmv`) plays on the game's own player; audio (XMA) decodes.
- `menu1` (300 s; input_script `15:START@2r,25:A@2r,...` every 10 s to 145 s then every 15 s, sticks from 230 s):
  **gameplay** (Bumblebee in the first level, the HUD and minimap) from about 270 s. No fix was needed to get there.
- The game looks for a shader cache of its own on `D:\SHADERS\0X<hash>` (opens to read, then to create: a developer
  cache of shaders it compiles at run time, D3DX9 being linked) and for `D:\stuff\LegoCubeMap.dds`,
  `D:\SPECTXTF_360.TEX`; `D:` is not mapped, the opens fail and the game goes on (its data comes from TRANS.DAT).
- TRANS.DAT's index (`~header word << 8`, here 0x76059D00, 160,828 bytes): version -2, 3,269 files of {offset >> 8,
  stored size, size, type}; 3,135 stored as they are, 134 compressed (type 2). So the byte scan did see nearly all
  the files: the game's shaders are not kept as Xenos containers there (compiled at run time, or in the 134).

## First Renut runs on the PC (2026-12-09, Vulkan)

- `--banjo_renderer=renut --renut_gpu_backend=vulkan`, menu1's buttons (START and A in turn every 10 s to 145 s, then A
  every 15 s; out/pc_runs/menu_script.txt). The game compiles its shaders at run time (the `D:\SHADERS` cache above),
  so none were in the build's shader library at first: Renut captured them (app/out/pc/shader_capture) and the next
  build added them to out/renut_shader_dump (177 after two rounds; 61 more containers came from the image scan).
  Both folders are game-derived and stay out of the repository.
- `renut4`: the title screen, the menus and **gameplay** at 60 fps (Bumblebee in the first level), 0 draws dropped,
  0 shaders missing, no error lines. A shader the game compiles in a later level is captured the same way; the
  console package carries the library made from every capture (step 10).

## Hook argument registers (2026-12-09)

There is no Katamari generated tree on this machine for tools/arg_regs_compare.py, so this game's own reads were
listed instead (out/renut_map/hook_arg_reads.txt: every hooked function's argument registers read on entry, by
arg_regs_compare's entry_reads). All 316 hooked functions read their arguments. This Direct3D is not LTCG-linked, so
no constant argument was dropped, as in Hexic 2's same build. The one function listed with no reads, D3D_SetViewport
(sub_82366B68), is a false alarm: its prologue calls the FPR save helper two instructions after `mflr r12`, which the
tool does not step over. After the helper it reads r3 and f1-f6, as the hook's (device, x, y, width, height, min_z,
max_z) takes them.

## The calling convention (porting prompt step 2, 2026-12-09)

- tools/cc_entry_census.py: "pointer-reached functions reading v0 or v32-v63 on entry (must be none): none".
- tools/cc_exit_census.py: 5,209 indirect call sites, 6 with an EXIT_DEAD register read after the call, all r0. By
  tools/cc_exit_reads.py, all 6 are `twi 31,r0,22`, an unconditional trap whose result does not depend on r0
  (sub_823DF780 twice, sub_823A7968, sub_8236F988, ...). They are value-independent, so the exit liveness stays on
  (no SASRT_REG_LIVENESS_EXIT_ABI=0).

## The census run (porting prompt step 1, 2026-12-09)

`cg13_gameplay1`, 900 s on Renut (Vulkan), from the title screen to the first level's fights: docs/transformers-near-exact.md
has every number. In short: CG-13 met denormals in 69 of 89 windows (1.9 % of FPU-mode regions). Every site looked at
is a threshold compare or a culling test that gives the same result with the value flushed, so `BLUR_FPCR_ONE_MODE`
stays ON. The delta layout guard retired clean, and the snapshot verify found 0 of 491,167 draws different. The game
writes round-toward-zero into the FPSCR (396 times), which step 7 checks under one flush mode. app/indirect_promotions.txt
now has 84 sites (step 6 applies them with a code generation).

## The Switch build (porting prompt step 3, 2026-12-09)

- **Tools:** the deko3d host-shader tools (uam built with MSYS2's gcc, SPIRV-Cross from RenderDoc 1.46) were copied
  from kanelynch-nx's out/deko3d_tools: they are built on this PC and are in no repository.
- **The shader cache for the Switch:** tools/renut_switch_shader_cache.py `--pc app/out/pc` (this repository's PC
  folder; the tool's default is app/out/pc-me) writes app/out/renut_switch/shader_cache_switch.cpp from the PC tree:
  all 238 shaders the PC runs captured (177) or the image scan found (61), SPIR-V only.
- **The built-in config's raw string:** `R"TRANSFORMERSCONFIG(...)"` did not compile. A raw-string delimiter has at
  most 16 characters, and that one has 18. It is `TFCONFIG` now (app/src/transformers_builtin_config.h.in).
- **NRO:** author Iqbalriz, version 1.0.0 (kanelynch-nx's rules). The icon is tools/switch/icon/transformers_icon.jpg,
  the game's own title image from its XDBF (64x64, scaled to 256x256; git-ignored, game-derived). It is a stand-in
  until the user gives a cover.
- **The tomls** (app/transformers_switch_defaults.toml, app/transformers_switch.toml): rewritten from kanelynch-nx's;
  each key's evidence is beside it.
  - Renut on deko3d; post-process precision "Game"; shadows "1x"; docked at 720 lines; a release build's logging; no
    forwarder.
  - SMAA after ps 0E67753852849788. The draw log (smaa1, PC, gameplay frame 15682) shows the scene drawn to
    1280x704 at 2 samples, the blur/bloom chain at 640x352 and 320x352, then a 13,572-index full-screen grid onto
    1280x736 with that shader. That is the last full-screen draw before the HUD.
  - SMAA is off in both modes (pixel-identical; kanelynch-nx's choice).
  - **The game's own MSAA is 2x** ("resolve of a 1280x704 2x view", two tiles). Renut's msaa_level 1 draws it
    single-sampled, so edges are harder than on the 360. msaa_level 2 (the game's own count, more GPU work) or SMAA
    (an addition) is the user's decision. The player's toml says "2 (the Xbox 360's own for this game)".
  - `banjo_late_input` stays on: "first reads on the swapping thread 601, on another 0" (renut4).
  - Step 5's four keys, from the census run: `sasrt_gpu_skip_inert_draws` false (0 in 89 of 89 windows),
    `ultimate_renut_replay_inherit_same` false (the game records no command buffers that are replayed),
    `banjo_renut_stream_redeem` false (no line in 900 s), `banjo_renut_tags_check` the base's 32 (its line never
    printed: nothing is recorded).
  - Not taken from Kane & Lynch: guest_readonly_as_readwrite (no MmSetAddressProtect here), thread_event_pulse_exact
    (PulseEvent 0 a second), net_offline_sockets and xam_guest_signin_on_connect (not used here).
- **Emulator SD:** `ryu-data\transformers\sdcard\switch\transformers-nx\game_root` and `update_root` are junctions to
  E:\Ports\Xbox Recomp\transformers\game and ...\update (no copy; game data stays out of the repository).

## Ryujinx (porting prompt step 4, 2026-12-09)

- **emu_switch1:** every draw that needed a game shader failed ("Creating shader ... failed", 148 shaders). The deko3d
  GLSL package had not been made: tools/switch_shaders.ps1 (XenosRecomp, SPIRV-Cross, uam's GLSL, the package) must
  run before the Switch build. Then reconfigure: banjo_renut_gpu.cmake checks for deko3d_glsl_switch.cpp at configure
  time, so a folder configured without it does not add it on a plain rebuild.
- **emu_switch2:** the game ran to gameplay with every shader. The top-left quarter of the screen showed scaled-down
  copies of the scene (the bloom pyramid). The cause is `renut_post_process_precision = "Game"` (from kanelynch-nx's
  toml). It reproduces on the PC with that key (ppgame1). It is a Renut fault any game can hit: out/base-handoff.md 1
  in E:\Ports\Xbox Recomp\transformers. The Switch default is now "High", as on the PC.
- **emu_switch3:** the right picture (the title, the menus, the first level, the pause menu). Snapshot verify 0
  differences after start-up; one start-up window has 1 of 520 draws different, at device +0x300B. That is the last
  byte of the FVF word the game's SetFVF (sub_82360E98, no hook) stores next to its own declaration. Renut reads no
  part of that word, so the picture cannot change (as kanelynch-nx's +0x2FEB). Layout guard retired clean. 0 error
  lines.
- **Audio:** FL FR C in every window, RL / RR in some, LFE 0: the game mixes 5.0.
- **Emulator fps** are not measured or compared (the console decides).

## Movies (porting prompt step 8, 2026-12-09)

**The files.** FMV\ENG and FMV\USA hold 118 movies a language, 2.5 GB in all: ASF with WMV3 video (1280x720 at
29.97 fps) and WMA Pro audio (ffprobe of FMV\ENG\Activision_Logo.wmv).

**The player.** The game links the same XMedia WMV9 wrapper as Kane & Lynch and Culdcept, with the same layout. Its
interface filler is sub_825C5008, found from the WMV FourCC functions. It stores the entry points of the codec
interface C:

| C+ | entry | Kane & Lynch's |
|----|-------|----------------|
| 4 | destroy sub_825C4978 | sub_827FC118 |
| 8 | decode sub_825C4A28 | sub_827FC1C8 |
| 12 | get output sub_825C4A88 | sub_827FC228 |
| 16 | flush sub_825C4920 | sub_827FC0C0 |
| 40 | GetData sub_825C4660 | sub_827FBE00 |

The status-to-HRESULT helper is sub_825C4588 (a table over statuses 0-11). Read in app/generated: decode loads
V = C+32 and the decoder at V+68 and writes V+108 times the count; get output checks V+108 against the size (0x80500006
when it is small), refuses an odd height (V+36), and writes the pts from V+72. That is Kane & Lynch's layout, field for
field.

**The hook.** app/src/cpu/transformers_wmv_ffmpeg.cpp is kanelynch-nx's kanelynch_wmv_ffmpeg.cpp (itself culdcept-nx's;
GPL-3.0, credited in the file) with these addresses and transformers_ key names: transformers_wmv_ffmpeg (0 the game's
decoder, 1 FFmpeg on the host, the default, 2 both compared), transformers_movie_nvdec, transformers_movie_decode_priority,
transformers_movie_max_clock, transformers_movie_vic_copy, transformers_movie_verify(_dump). The hooks bind to the
generated functions by symbol (REX_HOOK_RAW), so no codegen was needed.

**Opus.** Not used in this port. Every sound file is XMA (audio\: 1,387 .xma, 197 MB), and the movies' audio is WMA Pro
in the ASF files. Kane & Lynch's Opus media replaced 16-bit PCM, which this game does not ship. TRANS.DAT (1.98 GB) is
an archive with no RIFF headers in it.

**Checked on the PC (2026-12-09).** wmv2 (transformers_wmv_ffmpeg 2, out/pc_runs/wmv2): the three start-up movies,
1280x720 with sequence header 4F F1 08 01; 120 pictures compared (40 a movie, I and P), every one with 0 samples
different in Y, U and V. GetData always came with offset 0, so mode 2's copy is the whole frame. wmv1 (the default,
mode 1, out/pc_runs/wmv1): 311 and 381 frames decoded by FFmpeg, 0 failed, 0 damaged, 1.8-1.9 ms a frame to decode and
0.11 ms to copy; the captures show the movies playing. No toml key is needed: the defaults are in the source, as in
Kane & Lynch.

**Checked in Ryujinx (emu_wmv1, 2026-12-09).** The Switch NRO links nxvideo (devkitPro's switch-ffmpeg has nvtegra).
Three movies played by FFmpeg (WMV3: 311, 224 skipped by the test keys, 125 frames), 0 failed, 0 damaged, 0 errors;
11.3 ms a frame to decode in the emulator. The H.265 path (NVDEC through nxvideo) waits for the installer's movies
(step 10).

## Step 5: the enhancement keys (2026-12-09)

- The four keys decided from the census log (above, "The Switch build"): `sasrt_gpu_skip_inert_draws`,
  `ultimate_renut_replay_inherit_same` and `banjo_renut_stream_redeem` false in transformers_switch_defaults.toml;
  `banjo_renut_tags_check` the base's 32. `switch_perf_count_calls` is false in the player's toml.
- The verify keys stayed clean with every other enhancement at the base's default: emu_switch3 and emu_wmv1 in
  Ryujinx and the PC census, snapshot verify 0 of 491,167 draws different.
- **Stereo (`audio_speaker_config=1`, PC `stereo1`, 340 s, menus into the first level).** The game ignores it. With
  the speaker config at 00000001 it still writes the centre in nearly every gameplay frame, the rear pair in the
  fights (RL up to 1,763, RR up to 1,757 of 1,876 frames) and the LFE in some scenes (up to 1,567). So there is no
  stereo mix of its own to save the mixer's work, and the port keeps the exact default (0x00010001) and folds the 5.0
  itself. A patch (blur-nx's tools/stereo_mix.py) is worth it only if audio shows near the top of a console profile.
- `audio_switch_pump_pairs` stays off (the user's choice: +5.3 ms of latency for CPU).
- The section 4 trials (vivapinata_shader_noearly and the like) are console A/B measurements: not turned on.

## Step 6: the machine copies (2026-12-09)

- **Ryujinx profile** `emu_profile1`: the Switch NRO for 600 s with `switch_profile_stacks = true` (the movies, title,
  menus, into the first level). The register save / restore helpers (__savegprlr_N) take a large share of the guest
  threads' samples, as in Kane & Lynch; the audio thread (XT@8255CCA0) is 70 % host code (the helpers, spin locks, the
  XMA decoder's registers).
- **PC profile** `pcprof1` (`banjo_pc_profile_s=60`, 430 s, the census script into the first level; windows 4-7 of
  gameplay): sub_821EFDD8 7.0 % of all busy samples, then sub_82562068 1.8 %, sub_822DDCD8 1.6 %, sub_822D5C20 1.2 %
  (the main thread's vector maths: sub_822D5C20 is also CG-13's second site).
- **List** (app/src/cpu/hot/localized_bulk.txt): `switch_hot_bulk.py out/emu_runs/emu_profile1/rex_profile.log
  app/out/switch/renut --write ... --min-samples 3 --merge` gave 108 functions (left out: 79 under 40 instructions, 4
  tiny leaves); then the PC profile's guest functions with at least 100 samples not already listed, by the same size
  rules (under 40 instructions only with 50 samples or more, no call-free leaf of 8 or fewer): 58 more. 166 in all.
- Hand-written natives: none. The rules keep them to a console profile.
- **Made:** a fresh codegen and one post_codegen (out/codegen_bulk1.log, out/post_codegen_bulk1.log): "bulk: 163
  copies in 12 shards" (3 entries are Renut's own hooks and were left out by the tool). The same post_codegen applied
  app/indirect_promotions.txt: 84 sites promoted to a guarded direct call (12 with two or three targets).
- **PC verify** (`tools/run_pc_verify.ps1`, the guard on every call):
  - `verify_bulk1` (430 s; the guard is slow, so this reached only the first level's loading screen): 95 of 163
    copies reached, 296.6 M calls compared, 0 differences.
  - `verify_bulk2` (900 s, the census script, into the first level): 163 of 163 reached, 587.4 M calls compared,
    **1 difference**: sub_82227838 wrote 0x7F where the original wrote 0xFF (byte +12 of a 32-byte range, three passes
    in a row) after 38,482 calls. The function is vector and float maths with vnmsubfp, fneg and fmadds, so this is
    most likely a NaN's sign stored to memory. It is kept out with a `# out:` line instead of being excused. 6 more
    register differences were a NaN's sign alone (taken as the same). Every other verify counter was 0: promoted
    indirect calls 8.73 M checked, r1 mirror 1.03 G calls, stack forwards 1.79 M, flush-mode flow 1.45 G.
- **Made again** without it (out/post_codegen_bulk2.log): 162 copies, the same 84 promotions.
- **Ryujinx** (`emu_bulk1`, 600 s, the NRO with the 162 copies in place, the promotions and step 7's near-exact set;
  NRO 54.9 MB): title, menus, the first level's loading and gameplay (Bumblebee in the town, the HUD and minimap; the
  picture as before). 0 errors. Not a speed comparison (emulator runs are not compared).

## Step 10: the package and the web installer (2026-12-09)

**The console package** `..\builds\2026-12-09_0555_rc1` (tools/package_switch.ps1 -Name rc1): the everyday Switch NRO
of emu_bulk1 (52.4 MB, md5 3b28b317..., commit 6cf91f80), transformers.toml (dist's renut_play.toml), configs/
(renut.toml with the log and profilers, renut_play.toml, renut_ab.toml with 30 s halves and target 1 as the control),
the ELF, the source snapshot, README.txt and PACKAGE_NOTES.txt (what to test, how to take a console profile). No game
data inside; game_root/, update_root/ and dlc/ hold notes on what to put there. No prebuilt DKSH cache: the console
compiles the variants on its first start.

**The release NRO** (app/out/switch-release, 57.7 MB; no PGO, no LTO): `BANJO_RENUT_RELEASE_SHADERS=ON`. Of the 238
shaders, 61 are containers in default.xex (the update applied) and 177 are the ones the game compiles at run time,
which no game file holds. tools/renut_release_shaders.py --keep out/transformers_shader_records.json builds those 177
into the NRO (3.3 MB raw), and the page makes deko3d_glsl.bin for the other 61. Ryujinx `emu_release1` (with the
tools' copy of that file beside it): to gameplay, 0 errors, every shader found.

**The installer** (../transformers-nx-installer, its own git repository, commit 5c76e9a, not pushed): a copy of
renut-ultimate\installer with kanelynch-nx-installer's fixes and this game's game.json (tools/make_release.py with
the records' nro_shaders and the emulator's pipeline list: 2,999 pipelines, 1,063 stage variants). Decisions:
- Movies: H.265 in their ASF files, fraction 0.35, a keyframe every 120 frames, ZXC-packed when re-encoded; unticked,
  the WMV originals are kept as they are ("asis": ZXC packed them to 99 %, so it saves nothing).
- Sound: kept as XMA (197 MB, about 4 % of the disc; .xmop would save little).
- TRANS.DAT: LZ4, 1,889 to 1,412 MB (74.7 %).
- default.xexp in "asis" (a game folder that has the update's file in it, as this PC's does, otherwise trips
  check_zip.py's "unpacked too" check).
- The icon: plain text (the user's cover art can replace it).

Checked: test/full_node.mjs on the game folder, the title update package and the DLC package (31 s; 4.40 GB zip, 61
shaders, 1,296 variants, the files packed 2,080 to 1,588 MB); test/check_zip.py OK (1,637 entries, CRCs, the release
files, the title update, TRANS.DAT's 7,555 blocks equal). The zip's own folder in Ryujinx (`emu_installer1`, through a
junction in place of the SD folder, put back after): the page's DKSH cache read (1,296 variants; 27 compiled at run
time in 420 s), the page's deko3d_glsl.bin (61 shaders) and the NRO's 177, TRANS.DAT.lz4b and the folder index read;
into gameplay, 0 errors. Not run: the page in a browser end to end (WebCodecs' H.265).

**H.265 movies** (`emu_hevc1`): a test game folder of hard links (../game_hevc) with FMV/USA/Activision_Logo.wmv
replaced by tools/hevc_movie.py's H.265 copy (NVENC; 5.5 to 2.1 MB). The game plays FMV/USA's movies with the
console language English. 311 of 311 frames decoded by nxvideo (software in Ryujinx, 28 ms a frame emulated), then
the WMV3 movies by FFmpeg; 0 errors. NVDEC on the console is not tested.

## The first console run (2026-12-09, `console_run1`, on the user's word)

The installer's output (the release NRO, 1,296 prebuilt variants, the WMV movies as they are) copied to the card by
the user, started from the user's forwarder; out/console_runs/console_run1/console_profile1.toml (emu_profile1's
input script, the stack profiler, info logging, the GPU profile every 10 s). The card's transformers.toml was saved
first (hash matched the installer's) and put back afterwards (hash matched).

**Run 1: a crash about 80 s in** (on the title screen's way to the menu): a memory access fault in Massive's in-game
advertising code (guest sub_82206080, "Found %d servers:"). The game makes its own title-server enumerator with
XamCreateEnumeratorHandle, which the SDK refuses with X_ERROR_INVALID_PARAMETER (positive: the game's wrapper takes it
as success), and XamEnumerate on that bad handle returned without writing the count; XamEnumerate_entry then stored
its unset local into the guest's count. The game looped over that count in 208-byte steps off the end of its stack.
On the PC and in Ryujinx the slot happened to be 0. **Fix:** `uint32_t dummy = 0;` in sdk/src/kernel/xam/xam_enum.cpp
(base handoff 4). Both NROs rebuilt; the installer's release NRO replaced (its commit 1198cf6).

**Run 2 (the fix): 12 minutes, no crash**, through the logos, the menus and into the first level (Cybertron) and its
fights. Handheld clocks (Reverse-NX says handheld: CPU 1020 MHz, GPU 460.8 MHz, memory 1600 MHz), MSAA off,
frame_cap 60.
- **Menus: 60 fps.** **Gameplay: 14-34 fps, mostly 20-27** (10 s windows), CPU total 160-175 % of 4 cores.
- **The renderer's thread is the limit**: "renut render" at 103 % of its core; the game's main thread waits 72 % of
  the time (in XamInputGetState's latency wait, rex::latency::BeforeInputRead) for it.
- **~70 % of the render thread is memcpy** in checks::QueueKickFlush's lambda, FlushVertexFillsLocked(): the copy
  fills (g_copy_fills: the raw vertex-fetch data copied at each kick). The release NRO keeps no renderer counters (its
  "per frame" line reads 0 draws), so how many bytes a kick copies is not known yet: that needs the everyday NRO
  (app/out/switch) on the console, a run at the user's word.
- 0 emulated reads a second (unlike Kane & Lynch).
Logs: out/console_runs/console_run1 (run 1's crash log and renut_002.log; r2/rex_profile.log; screenshots).

## The second console run and the Unlocks Pack's fetch copies (2026-12-09, `console_run2`, on the user's word)

The everyday NRO (app/out/switch: the renderer's counters) in place of the release one, console_run1's toml; the
card's NRO and transformers.toml saved first and put back after (hashes matched). Same picture as run 2: menus 60 fps,
gameplay ~20 fps at handheld clocks. Renut's 10 s line: **"fetch copies made" 16-21 GB every 10 s** in gameplay, about
80 MB a frame: the render thread's memcpy (FlushVertexFillsLocked's copy fills).

**The cause is the DLC, not the console.** Every Ryujinx run from the dev folder (no DLC) copied 1-2.3 GB every 10 s;
emu_installer1 (the installer's folder, the Unlocks Pack in dlc/) copied 12-24 GB. emu_dlc1 (the dev folder with only
the Unlocks Pack added): 13-18 GB, and a third of the draws. The installer's shader numbers (deko3d_glsl.bin's table)
match this build's for every shader compared.

**Which buffers** (transformers_renut_diag_fetch_copy_census, new, off by default; emu_census1): fetch constant 94,
buffers of 1.2-1.3 MB in four guest regions 1.25 MB apart (0x06E8xxxx, 0x06FCxxxx, 0x0710xxxx, 0x0724xxxx), each
copied 50-96 times every 10 s from a start that moves forward and an end that stays: four rings, each draw's fetch
constant from its write position to the ring's end, and the renderer copied all of it for every draw.

**Fix: transformers_renut_fetch_contained** (on; render/draw.cpp). A fetch buffer of 64 KB or more that lies inside a
copy an earlier draw queued in the same upload chunk since the last kick is read there, at its offset (a 16-byte
multiple), and not copied again. All copies of a kick interval read guest memory at the same flush, so the bytes are
the ones a copy of its own would hold. The exact-match reuse (FetchCopyHeld) was there already; this extends it to a
range inside. Ryujinx with the Unlocks Pack (emu_contained1 vs emu_census1, same toml): fetch copies 13-18 GB to
0.4-0.9 GB every 10 s; gameplay 14-24 fps to 29-46 fps; render thread 40-72 ms to 20-40 ms a frame; errors unchanged
(31 both). The captures look right (particles, smoke, the HUD). Both NROs rebuilt; the installer's release NRO
replaced (its commit e25955c). The emulator's SD keeps the Unlocks Pack in dlc/ from now on, as a player's has it.
Not measured on the console yet.

## The third console run: the fix on the console (2026-12-09, `console_run3`, on the user's word)

The release NRO with transformers_renut_fetch_contained (the installer's, e25955c), the Unlocks Pack installed,
console_run1's toml, the same 12 minutes; handheld clocks. The card's toml saved and put back (hash matched); the new
release NRO stays on the card. No crash. Renut's 10 s lines, gameplay, console_run2 (no fix) to console_run3:
- **Game frames: 17-37 fps to 50-60 fps** (menus 60 fps in both).
- Render thread busy: 27-60 ms a frame to 9-18 ms.
- Fetch copies made: 15-21 GB to 1.0-1.2 GB every 10 s.
- The overlay showed the GPU at 99 % in gameplay: the GPU is now the limit, not the render thread.
Logs: out/console_runs/console_run3 (renut_005.log, rex_profile.log, screenshots).

## The Unlocks Pack's shaders (2026-12-09, `emu_dlcshaders1`)

Console run 3's log, and every Ryujinx run with the Unlocks Pack, showed "DRAWS NOT DRAWN ... no host shader"
(30,000-100,000 every 10 s on the console, about 50 a frame): the pack makes 29 shaders (13 vertex, 16 pixel) that
the PC runs without it never made, so the shader library had no translation for them and their draws were skipped
(parts of the picture missing). Renut captured them on the emulator SD (`shader_capture/`, the 29 hashes in the log).

- Added to out/renut_shader_dump (238 to 267) and to out/transformers_shader_records.json as a second
  "nro_shaders" list (none of them is in a game file: they are built into the NRO, 177 to 206).
- PC table regenerated (app/out/pc/renut_gpu/shader_cache.cpp removed, then tools/build_pc.bat), then
  tools/switch_shaders.ps1 (267 compiled, 0 failed), tools/renut_release_shaders.py --keep, both Switch builds.
- emu_dlcshaders1 (emu_census1's toml, the pack in dlc/): **0 draws not drawn, 0 shaders missing, 0 error lines**;
  draws per 10 s back at the level of runs without the pack; the same scenes at 46-60 fps in gameplay.
- The installer's release files remade with the new release NRO and the emulator SD's pipeline list (it now holds
  the pack's pipelines: out/pipeline_list_emu_dlc.bin, 692,604 to 828,598 bytes).

A player whose game makes a shader that none of these runs made still has it captured to `shader_capture/`; the
console has not run this build yet.

## The fourth console run: the pack's shaders on the console (2026-12-09, `console_run4`, on the user's word)

The release NRO with the Unlocks Pack's 29 shaders (installer 8fbad4b), console_run1's toml (console_profile4.toml),
the same 12 minutes, handheld clocks. Card files hashed before (matched), the toml put back after (matched); the new
release NRO stays on the card. No crash, no new shader captured on the card.
- **0 draws not drawn, 0 shaders missing** (run 3: 51 of 72 windows had skipped draws, 29 shaders missing).
- The skipped draws cost GPU time: gameplay **50-60 fps to 40-42 fps**, GPU 15-20 ms to 23-25 ms a frame, render
  thread 15 ms a frame (not the limit).
- Where the GPU time goes (one 10 s window of gameplay, run 3 to run 4): the main 1280x704 color+depth pass 6.3 to
  10.2 ms (619 to 650 draws a frame: about 30 more, the pack's); **the 320x352 color pass 6.0 to 6.4 ms for 17 draws
  a frame** (in both runs; a quarter-size target, so a few very expensive draws); the 1280x736 pass 1.8 ms, resolves
  1.7 ms, the 640x2048 shadow depth pass 0.3-0.7 ms.
Logs: out/console_runs/console_run4 (renut_006.log, rex_profile.log, screenshots). The next GPU work starts with the
320x352 pass and the pack's 30 draws in the main pass.

## Where the GPU time goes (2026-12-09, after console_run4)

Ryujinx gives no GPU times (its profile reads 0 ms), but `emu_gpushaders1` (banjo_renut_diag_gpu_shaders) and
`emu_framediag1` (deadpool_frame_diag_at_s = 300) name the work:
- **The 320x352 pass (about 6 ms a frame on the console)** is a ping-pong blur: 16 rounds a frame of clear, one
  full-screen rectangle with PS 407FB5BAE8EA547D (7 taps of one texture, mip level 2 of 82888080), and a resolve back
  into that level. Each tap is fetched with the Xenos piecewise-linear gamma, so the shader decodes it (the segments
  at 64/255, 96/255, 192/255: about 12 operations a channel) and encodes the result again on write. That decode is
  the game's real work, not a translation leftover: sasrt_gpu_fetch_conversion_spec already folds the channels that
  need none. A cheaper formula would have to give the same bits; not tried.
- **The main 1280x704 pass grew 6.3 to 10.2 ms** with about 30 more draws a frame, the Unlocks Pack's (pixel shaders
  49A913D56798F0D2 and A4F8FD7096E6C6EC among them). Their shaders are like the base game's (4 textures, alpha
  test, blended), so the cost is in the pixels they cover, which only the console's counters measure.
- Prepared, not run: out/console_runs/console_run5/console_profile5.toml, console_run4's toml with
  banjo_renut_diag_gpu_shaders and renut_gpu_profile_counters (each pass split by pixel shader, with its pixel
  shader invocations a frame). It needs the user's word.

## The fifth console run: the GPU profile by shader (2026-12-09, `console_run5`, on the user's word)

console_run4's NRO and toml with banjo_renut_diag_gpu_shaders and renut_gpu_profile_counters; the same 12 minutes,
handheld clocks, no crash; the card's toml put back (matched). Gameplay 38-51 fps, GPU 19-25 ms a frame. A typical
10 s window of gameplay (pixels shaded a frame in brackets):
- **resolves 4.6-4.7 ms** [5.1 M] and **the bloom pyramid's draws (PS 407FB5BAE8EA547D, 16 a frame) 3.5 ms
  [0.317 M]**: together about 8.2 ms, the same total as console_run4's 320x352 pass plus resolves. The 16 draws are
  small (about 20,000 pixels each: the rectangle of mip level 0-4 of texture 82888080, after a clear of the whole
  320x352 target) and their resolves copy part of the target into that level ("drawn at once: part of the target
  into another size", banjo_deko3d_color_handover). By pixels that is well under 1 ms of work; the rest is waiting
  of some kind. Ryujinx's command trace shows no barriers between the rounds (`T12:0 Cc D` repeated), so it is not
  the barriers this log counts. Which step of a round waits needs one frame's timestamps on the console.
- PS A4F8FD7096E6C6EC (the Unlocks Pack's) 2.6-3.7 ms [0.81-0.91 M]: about 2.8 ns a pixel, cheaper per pixel than
  the base game's PS 3C6E4062CED975C3 (5.6 ns); it costs because the pack's model covers most of the screen. Real
  work: nothing picture-identical to take out of it.
- The post-process PS 0E67753852849788 1.0 ms [0.92 M], the 640x704 pass 0.8-0.9 ms, depth resolves 0.6 ms, the
  shadow map (640x2048, 434 draws, no pixel shader) 0.6 ms.
Prepared, not run: out/console_runs/console_run6/console_profile6.toml (console_run4's toml with
deadpool_frame_diag_at_s = 420: one gameplay frame's GPU time by pass and shader, its deko3d command trace and every
draw and resolve, in logs/frame_diag_<time>.log).

## The sixth console run: one gameplay frame's diagnostic (2026-12-09, `console_run6`, on the user's word)

console_run4's NRO and toml with deadpool_frame_diag_at_s = 420 (a frame at 40.8 fps, GPU 24.4 ms, 206 timestamp
marks); the card's toml put back (matched). logs: out/console_runs/console_run6/frame_diag_20261209_195009.log.
- By pass: the main 1280x704 pass 10.7 ms (747 draws), resolves 4.6 ms, the 320x352 bloom pyramid 4.0 ms, the
  1280x736 pass 1.7 ms. By shader: the pyramid's PS 407FB5BAE8EA547D 3.56 ms (16 draws), the pack's PS
  A4F8FD7096E6C6EC 3.11 ms (21 draws), **"resolves | the clear after" 2.48 ms**, PS 8FA78E4975ED8B8F 2.37 ms (107
  draws), resolves of the 1280x704 scene 0.72 + 0.32 ms, the shadow map's depth resolve 0.45 ms.
- The pyramid's 16 rounds are each `PASS 320x352 fmt 11` / `DRAW` (a 3-vertex rectangle) / `RESOLVE` into level 0-4
  of 82888080 with the clear flag / `CLEAR 320x352`: no barrier between rounds (34 fragment barriers in the frame,
  none of them there), no MSAA, 1x. The clear takes about 155 us and the draw about 220 us (for about 20,000 pixels):
  far more than their pixels need. ssasr_handover_pingpong is off in this port (its counters are the front buffer's
  ssasr_scanout_rows_handover, about one a frame).
- Every console run so far had renut_gpu_profile on (10 s, plus per-shader splits in runs 5 and 6). Each of its
  timestamp marks is a point the GPU's work is timed at; with 64 of them in the pyramid alone, the small spans may be
  partly the marks' own cost. The players' toml has renut_gpu_profile = 0.0 and the 10 s fps line prints without it,
  so a run with the card's own toml measures what players get. Not run yet.

## The seventh console run: what players get (2026-12-09, `console_run7`, on the user's word)

The card's own toml (console_run1/card_transformers.toml: every diagnostic off) with only the menu script and the
log on, for the 10 s line (console_profile7.toml); the card's toml put back after (matched). Gameplay **38-41 fps,
GPU 24-26 ms a frame**, render thread 9-17 ms: the same as the profiled runs 4-6, so the timestamp marks were not
inflating the GPU's time. The release build with the Unlocks Pack runs gameplay at about 40 fps at handheld clocks
(the menus at 60), and the GPU is the limit.

What the bloom pyramid is, from runs 5-7: texture 82888080's levels 0-4 (640x704 down to 40x44); each of its 16
rounds a frame is a whole clear of the 320x352 target (host image R16G16B16A16_UNORM, its own size: BuildTarget), a
draw of the level's rectangle (about 20,000 pixels on average) and a resolve of that part into the level, which
emits no GPU command (the trace's round is `T13:0 Cc D`). A clear takes about 155 us and a draw about 220 us on the
console, several times what their pixels and memory need; why is not known yet. The whole clear of each round is
written over or never read within the round (the draw covers its rectangle opaquely, the resolve copies only that
rectangle), but proving that for the target's later readers is a renderer change of its own.

## The eighth console run: the bloom pyramid round by round (2026-12-09, `console_run8`, on the user's word)

The release NRO with the frame diagnostic's section 6 (716ee174: every timestamp span in order, with its pixel shader
invocations) and console_run6's toml with renut_gpu_profile_counters; the installer's release NRO and the card's toml
put back after (both matched). The frame: 41.2 fps, GPU 23.9 ms. Each round of the pyramid (PS 407FB5BAE8EA547D):
- the resolve: about 2 us (no copy: the colour hand-over gives the target's image to the level at the next whole
  clear, and the target takes another);
- the draw: 56,320 pixels 598-740 us, 28,160 pixels 215-287 us, 14,080 pixels 230-497 us, 7,040 pixels 32-103 us:
  about 10 ns a pixel (5-35), where the game's other full-screen shaders take 0.7-3.9 ns (PS 2199DED1E58E58DA 1.8,
  F74829C78136ABCF 0.7, FFE9DDE80F62C79C 3.9 with 13 taps to this one's 7);
- "the clear after": no pixels, 2-390 us: the tail of the draw before it, still running when the clear's timestamp
  is written.
So the pyramid's cost is its draws, at several times the cost per tap of the game's other blur (FFE9DDE8). Its taps
sample the image the round before rendered (handed over); whether that is what costs is the next run's question:
out/console_runs/console_run9/console_profile9.toml (A/B 73: the colour hand-over off every other 4 s; the same
texels either way).

## The ninth console run: the colour hand-over is not the cost (2026-12-09, `console_run9`, on the user's word)

The installer's release NRO with console_run4's toml and A/B 73 (banjo_deko3d_color_handover off every other 4 s);
the card's toml put back after (matched). Over 52 gameplay windows: on 44.68 fps, GPU 22.14 ms; off 44.94 fps,
GPU 21.93 ms. No difference: whether each round's result is handed over or copied, the pyramid costs the same.

Ruled out besides, from files already here:
- **Registers.** The compiled shaders' headers (out/deko3d_shaders/dksh): PS 407FB5BAE8EA547D uses 42 registers,
  FFE9DDE80F62C79C 65, 2199DED1E58E58DA 31, F74829C78136ABCF 17. The cheaper blur uses more.
- **Generic shaders.** The installer's variants.txt holds 407FB5BAE8EA547D's specialised variants (926, 950 known),
  and the console log says "0 drawn with a generic variant still".
- **Fetch code.** Both blurs read fetch constant 0 with texture(); the same decode, folded the same way.

What run 8's spans do say, per round (a draw's mark to the next draw's mark, so its tail is in):
- first group: 28,160 pixels 269-332 us a round; 7,040 pixels 367, 148, 131 us;
- second group: 56,320 pixels 821, 647 us; 14,080 pixels 894, 397, 385 and 37 us; 3,520 pixels 506, 139 us.
- in all about 1.9 ms and 3.8 ms: some 5.7 ms of the frame's 23.9.
The first round of a level (the downsample, reading the level above) costs more than the blurs after it, as it
should. But identical rounds vary up to 24 times (14,080 pixels: 894 us and 37 us), and a 3,520-pixel round took
506 us. The captured frame is one command list, so the GPU was not waiting for the render thread inside it. Work of
the same shape taking ten times as long one round as the next looks like memory: every texel here is 8 bytes
(R16G16B16A16_UNORM, from renut_post_process_precision "High"; the game's own buffers are 8_8_8_8), each round
clears the whole 320x352 target and samples the level the round before wrote, and the GPU shares memory with the CPU
cores running the game.

**Next (needs the user's word):** console_run10 (out/console_runs/console_run10/console_profile10.toml): run 8's
timeline NRO and toml with `renut_post_process_precision = "Game"`, to compare the pyramid's spans with 4-byte
texels. "Game" still shows the known top-left copies (out/base-handoff.md 1), so it is a measurement only. If the
pyramid's time halves, the cost is bandwidth, and the choice is between "High" (no visible steps in the glow) and a
fixed "Game" (the Xbox 360's own 8 bits, faster): the user's decision.

## The tenth console run: not bandwidth either (2026-12-09, `console_run10`, on the user's word)

Run 8's timeline NRO with console_profile10.toml (`renut_post_process_precision = "Game"`: the pyramid's targets at
8_8_8_8, 4-byte texels; the known top-left copies showed, as expected); the installer's release NRO and the card's
toml put back after (both matched). Frame 24.16 ms. The pyramid's rounds cost what they cost in run 8, round for
round (draw mark to next draw mark):

| round (pixels) | run 8 (16-bit) | run 10 (8-bit) |
|---|---|---|
| 56,320 | 821, 647 | 810, 655 |
| 14,080 | 894, 397 | 904, 400 |
| 3,520 | 506, 139 | 561, 148 |
| 14,080 (texture 82887F40) | 385, 37 | 394, 32 |

Half the bytes, the same time, and the same pattern in two runs: the cost is neither bandwidth nor memory contention
with the CPU, and it is deterministic per round. Also ruled out:
- **Anisotropy:** the game asks it for 35 of 32,733 samplers ("samplers made" line).
- **The hand-over:** HandOverResolveLocked requires a one-level destination (d->mip_levels == 1); the pyramid's
  resolves into texture levels are drawn (banjo_deko3d_draw_resolves, ~23 a frame), which is why A/B 73 changed
  nothing.
- **Uncached memory:** every image block is DkMemBlockFlags_GpuCached.

With the counters, run 10's "colour 320x352 format 20 and clear" spans hold each round's drawn resolve (as many
pixels as its draw), and that span waits for the draw before it to finish. So a 3,520-pixel round really takes
~550 us, and the last 14,080-pixel round 27 us. An 80x44 source fits in the GPU's cache; that long a round is
latency, not work. What differs between rounds is what each samples (its texture, level, and the vertex shader's
offsets): the next step is to log each round's textures and constants (renut_diag_ps_constants, the draw log) in
Ryujinx, where that state is the same as on the console.

## The bloom pyramid's cost found: its mip levels are never made (2026-12-09, Ryujinx emu_pyramid1)

**The log.** `renut_diag_ps_constants` now takes a third field, "HASH:FIRST-LAST:VFIRST-VLAST" (the vertex shader's
float constants), its [pstex] line has each fetch's mip range, filters, LOD bias and mip address, and inside the draw
log's two frames every draw of HASH is logged, not one every 5 s (render/draw.cpp LogPsConstants). Run
out/emu_tomls/emu_pyramid1.toml: `renut_diag_ps_constants = "407FB5BAE8EA547D:0-0:160-173"`, the draw log at 385 s and
banjo_renut_diag_resolve_trace. Rounds: out/emu_runs/emu_pyramid1/pyramid_rounds.txt.

**The rounds.** Separable 7-tap blurs (offsets v161-v166 one texel apart, x then y), uv 0-1 over the texture
(v173 = 1 1 0 0), each reading one guest level through the fetch's mip range (mips 1-1, 2-2, 3-3, 4-4); x passes
bilinear, y passes point. 82888080 (640x704) levels 1-3, 82887DB0 (1280x704) levels 1-4, the last into 82887F40
(160x88, one level).

**The fault.** Both mipped textures are made with one host level ("[trace] sample resolved 82887DB0 (1280x704 levels
1 fmt 20)", the same for 82888080): ResolveTarget makes a destination from the texture's header, and the header has
no mip levels (the device's fetch constant has them: "[flash] header vs device ... dword 4 (mip levels)" on every
bind). Then a resolve into level 1-4:
- with "High": the source (16-bit) differs from the destination's format, and the converting path takes level 0 only
  ("resolve into 82887DB0 kept in format 20 (source format 11) not drawn (level 1..4)"): the levels are never
  written;
- with "Game": the formats match and DrawResolveCopy draws it with no regard to the level (render/draw.cpp, the
  banjo_deko3d_draw_resolves branch checks slice and z only): into level 0's top-left corner. That is
  out/base-handoff.md 1's "scaled-down copies in the top-left quarter", not targets sharing an image.
Either way every round samples level 0 (the sampler's range is cut to the host's one level): the whole 1280x704 or
640x704 image, at 2-8 texels a pixel, where the console reads a small level that fits the cache. Round 8, which reads
82887F40 (a real 160x88 texture), takes 27 us; round 7, the same size reading "level 3" of 82887DB0, 386 us.

**What players see.** With "High" the bloom is built from the full-size scene at every step, not from the blurred,
smaller levels the console uses: not the Xbox 360's glow, though nothing looks broken. With "Game" the corner copies.

**The fix (not made; the picture changes, to the console's):** give a resolve destination the guest's mip levels
(from the device's fetch constant, or made again when a resolve targets a level it lacks), and draw a level's
resolve into that level (a framebuffer over a one-level view; converting where the formats differ). The pyramid would
then read small levels (expected: most of its ~5.7 ms back), the bloom would match the console's, and "Game" would
lose its corner copies.

## The fix: level textures (2026-12-09, `transformers_renut_level_textures`, on the user's word)

The user chose the console's picture. render/textures.cpp: a colour resolve into level 1-15 of a plain 2D texture
goes into that level's own one-level texture (GetResolveLevelTextureLocked: the level's size, the resolve's format,
kept per texture and level, made again only when the format, scale or the level-0 texture's base or size changes).
render/draw.cpp's resolve then treats it as a level-0 resolve (dest_level 0), so every path a level-0 resolve has
applies (the drawn copy, the skip of an unchanged source; not ssasr_resolve_dirty_rect, whose records are by the
destination's address, shared by its levels). BindTextureLocked: a fetch whose mip range is exactly that level
(MinMipLevel == N > 0; MaxMipLevel N or the base map only) binds it, and BindingWords gives its sampler the range as
level 0 (TextureBinding::level_view). A level never resolved, a fetch over several levels, depth, stacked and
bordered textures: as before. Key on by default; false is the old behaviour; in-run A/B 451.

**Ryujinx emu_pyramid2** (the "High" default, emu_pyramid1's toml): 7 level textures made once each (82887DB0
levels 1-4 at 640x352 .. 80x44, 82888080 levels 1-3 at 320x352 .. 80x88, format 11), 56,767 binds of them, no "kept
in format ... not drawn" line, 0 error lines; the title, menus, loading screen and gameplay as before (contact
sheets), the glow now built from the blurred levels.

**Ryujinx emu_levels_game** (`renut_post_process_precision = "Game"`, out/emu_tomls/emu_levels_game.toml): the same
7 level textures in format 20, 57,005 binds, 0 error lines, and no corner copies in any gameplay frame (they showed in
every one before: emu_switch2, ppgame1, console_run10). out/base-handoff.md 1 is fixed by this key. "Game" stays a
user's decision (the console's 8 bits, with its faint steps in the glow, against "High"). Not yet measured on the
console: the pyramid's spans with the fix need a console run (the user's word).

## The eleventh console run: the level textures measured (2026-12-09, on the user's word)

out/console_runs/console_run11: the release NRO of 4a9cfbc3 (607baa74...), console_run8's toml (frame diagnostic at
420 s, span timeline, counters) with `banjo_renut_ab_target = 451` and `banjo_renut_ab_s = 4`: the level textures on
and off in alternate halves of one run, handheld clocks (GPU 460.8 MHz), 12 minutes. renut_013.log: 0 error lines, 7
level textures made, the same as in Ryujinx.

The 50 gameplay windows (both halves over 500 draws a frame), weighted by their seconds:

| half | fps | GPU ms a frame | seconds |
|---|---|---|---|
| level textures on | 52.83 | 18.34 | 248 |
| off (as before) | 44.54 | 22.66 | 252 |

+8.3 fps and -4.3 ms of GPU a frame. The whole run's GPU profile by half: on 13.90 ms, off 16.82 ms. The captured
frame (an "on" half, 21.75 ms against run 10's 24.16 ms, another moment of play): the pyramid's 320x352 rounds 4.04 ms
to 1.13 ms (17 draws), its 640x704 round 1.16 to 0.75 ms, resolves 4.79 to 3.32 ms. Gameplay is still under 60 fps in
the heavier scenes (the 1280x704 scene draws, ~11.9 ms, are now the largest part); the installer's release NRO does
not have the fix yet.

**The installer's release (2026-12-09, on the user's word):** transformers-nx-installer's release/transformers-nx.nro
is now run 11's NRO (607baa74..., the release-shaders build of 4a9cfbc3) and manifest.json its hash. Checked:
test/full_node.mjs on the disc image with the title update and the DLC (40 s, 4.40 GB zip, 61 shaders, 1,467
variants), test/check_zip.py OK (1,630 game_root files, TRANS.DAT's 7,555 blocks, the shader files the reference
build's). The card still holds the previous installer NRO (8d985e9d...): the user installs the new one from the page.

## What run 11's frame leaves, and the tiled strips (2026-12-10, `transformers_renut_tiled_strips`)

Run 11's captured frame (fix on, 21.75 ms) by draw, with what each samples (Ryujinx emu_costly1;
`renut_diag_ps_constants` now takes several shaders separated by ';'):
- ps 0E67753852849788 (0.99 ms, one draw): the final composite, a 13,572-index grid onto 1280x736 that writes depth
  (SV_Depth) from 82887E00 and colour = 82887DB0 (the scene, level 0, LOD ~0) + the blur 82887F40 (160x88) x a depth
  factor. ~16 bytes a pixel: bandwidth, real work; the picture right (it reads level 0 only).
- ps 2199DED1E58E58DA (0.75 ms, one draw, 640x704): the screen-space shadow pass (two 640x2048 cascades and the
  scene's depth). Real work.
- ps A4F8FD7096E6C6EC (3.67 ms, 22 draws) and 8FA78E4975ED8B8F (2.55 ms, 113 draws): model shaders over 1024x1024
  DXT1/DXN maps, some with one level in the game's own data (as on the console). Real work.
- Resolves 3.32 ms. The 640x2048 shadow resolve's 542 us has no pixels: it waits for the shadow draws (the span
  starts when the GPU reaches it). The scene's resolves are the tiles': 1280x704 is drawn under predicated tiling in
  three tiles (rows 0-320, 320-608, 608-704) and resolved strip by strip: colour A22A4A70 into 82887DB0 and A22A4AF0
  into 82887E50 (each clearing its rows), depth A22A4B70 into 82887E00, interleaved, nothing between. The host draws
  the scene once into one whole target, so every strip was a copy (~0.36-0.57 ns a pixel, bandwidth: 0.93 ms colour,
  0.32 ms depth a frame); the colour and depth hand-overs take whole resolves only.

**The fix (render/draw.cpp, before ResolveTargetsLocked):** a strip resolve in place (whole rows, to the same rows of
its destination, level 0, no exponent bias, single-sampled; colour clearing nothing or its own colour, depth clearing
nothing) is held with its clear. When a target's held strips cover it, they run as one whole resolve with that clear,
through the existing path, which the hand-over takes. Anything else first runs the held strips as they came:
another resolve that is not such a strip, a strip that overlaps or differs (82888120's overlapping mid-frame strips),
a strip whose target is an EDRAM colour alias of a held one (a colour clear writes its aliases), and the flush points
FlushHeldStripsLocked sits at: DrawStateLocked, ClearTargetsLocked, PresentLocked, SetTilesLocked,
SetTilingExtentLocked, ReleaseHostSurfaceLocked, ReleaseHostTextureLocked, ReadRenderTargetLocked. A held strip's
target must be as it was held when it runs (generation and writes; counted, expected 0). Key on; A/B 452.

**Ryujinx:** emu_strips1-4 (emu_drawlog.toml). 153,508 strips held in 7 minutes, 46,857 whole resolves made of
them, 12,936 run as they came (82888120's), 0 targets changed while held (emu_strips1-3 counted 2 in frame 1: the
check's own false alarm, a flushed strip's clear before the same target's next strip, fixed in the check), 0 errors.
Colour hand-overs 2,056 to 3,037 in 10 s, strip copies ("part into its size") 3,975 to 927, depth hand-overs 1,028
to 1,518. The picture as before (no seam at rows 320 or 608).

## The twelfth console run: the tiled strips measured (2026-12-10, on the user's word)

out/console_runs/console_run12: the release NRO of 26270032 (136991f9...), run 11's toml with `banjo_renut_ab_target =
452` (the strips held, and not, in alternate 4 s halves), handheld, 12 minutes. renut_014.log: 0 error lines; 185,182
strips held, 53,961 whole resolves made of them, 23,298 run as they came, 0 targets changed while held.

| half (50 gameplay windows) | fps | GPU ms a frame | seconds |
|---|---|---|---|
| strips held | 54.87 | 17.24 | 248 |
| off (each strip copied) | 53.47 | 18.24 | 252 |

-1.0 ms of GPU a frame, +1.4 fps (the whole run's GPU profile by half: 13.22 against 13.87 ms). The captured frame
(19.97 ms; resolves 3.32 ms in run 11's, 2.19 ms here): 82887DB0's and 82887E50's whole resolves 3.4 and 4.0 us (left
in the image, against ~0.93 ms of strips); the depth's whole resolve is drawn (362 us, about what its three strips
cost): its words are read ("depth hand-over not taken: words true"), so the depth hand-over cannot take it. 82888120's
overlapping mid-frame strips stay copies (146 + 125 + 46 us). Against run 10 (before both fixes, 24.16 ms captured):
the level textures and the strips together, about 6 ms of GPU a frame in gameplay.

**The installer's release (2026-12-10, on the user's word):** release/transformers-nx.nro is run 12's NRO (136991f9...,
the release-shaders build of 26270032: the level textures and the tiled strips) and manifest.json its hash.
test/full_node.mjs with the title update and the DLC (61 shaders, 1,467 variants) and test/check_zip.py OK (the shader
files the reference build's). The card still holds the older installer NRO (8d985e9d...).

## After run 12: what is left (2026-12-10)

Run 12's 10 s windows in gameplay: 54.6 fps, GPU 17.24 ms a frame, render thread busy 13.8 ms (99th 18.1), so the GPU
is still the limit, ~1.3 ms above 60 fps in the heavier scenes. Its captured frame by shader (time, ns a pixel):
A4F8FD70 3.3 ms 4.4, 8FA78E49 2.4 ms 4.9 (the model shaders: ~120 ALU ops, 4 DXT fetches, two blended RGBA8
targets: about 2-3 ns a pixel on paper, no outlier like the pyramid's), the composite 1.4 ms 1.5, the pyramid's 16
rounds 0.9 ms (fixed cost a round, ~56 us), the shadow pass 0.8 ms 1.75. Resolves 2.19 ms: the scene depth's whole
resolve 362 us (drawn: its 24_8 words are read, which the depth hand-over cannot keep) and 82888120's overlapping
mid-frame strips 317 us (the target is drawn after: a copy either way). No further exact GPU saving found; what is
left changes the picture (dynamic resolution, banjo_renut_dynamic_gpu_ms, off for this game; MSAA stays the player's
1) or is CPU work (PGO and LTO, step 9: the user's word).

## PGO + LTO (porting step 9, 2026-12-10, the user: "Start PGO + LTO")

**Instrumented build.** Tree at 3833f399 (clean), the release's options plus the profile: build folder E:\trpgo\gen1,
`-DBANJO_PGO=generate -DBANJO_SWITCH_LTO=ON -DBANJO_RENUT_RELEASE_SHADERS=ON -DBANJO_PGO_DIR_IN_PLACE=E:/trpgo/pgo-inplace`,
IN_PLACE=ON, GUARD_FORMS=OFF, BLUR_FPCR_ONE_MODE ON (as shipped). About 45 minutes; renut.nro 82.7 MB (sha256
d517fb68a0964125...). Paths without spaces (GCC's parallel LTO link writes the build folder into a makefile unquoted).

**Ryujinx check** (run_ryujinx.ps1 -Build pointing at E:\trpgo\gen1, emu_drawlog.toml): emu_pgogen1 stayed black for
7 minutes: the emulated SD's DKSH cache was an old one (639 variants), so a release-shaders NRO compiled its first
130 KB variant at run time with the instrumented uam and never got further. emu_pgogen2, with the page's cache (1,467
variants, from test/full_node.mjs) and its deko3d_glsl.bin on the emulated SD for the run: title, menus, loading,
gameplay, 0 error lines, pgo/banjo_pgo_1.stream 5.3 MB written. The emulated SD's own files were put back after
(out/emu_sd_saved). Training is on the console (the prompt's "my console session"); the stream comes back by hand
(sys-autopilot reads text only).

**Training (the user's console session, 2026-12-10).** The instrumented NRO (d517fb68...) on the card with the normal
card toml (c50659fa...); the user played and copied sdmc:/switch/transformers-nx/pgo/banjo_pgo_1.stream to
E:\trpgo\streams (5,559,343 bytes, sha256 621e5b9e..., matched the card's). `tools/pgo_merge.py E:/trpgo/streams
E:/trpgo/pgo-inplace --gen-build E:/trpgo/gen1/renut.nro`: one session, 537 .gcda files (6.5 MB), runs = 1. The
profile is kept in the repository as pgo-inplace/ (the release script's default BANJO_PGO_DIR_IN_PLACE).

**Optimised build.** The same tree (4efe9baf: only these notes changed since the instrumented build), build folder
E:\trpgo\use1, tools\build_switch_release.bat with `CMAKE_EXTRA=-DBANJO_PGO_DIR_IN_PLACE=E:/trpgo/pgo-inplace`
(PGO use, LTO, release shaders, copies in place, no guard forms, BLUR_FPCR_ONE_MODE ON). renut.nro 61,058,824 bytes,
sha256 c18fc88a0e030531... (the non-PGO release 136991f9 was 58.2 MB). No profile mismatch in the log: its 4
"mismatching definition" notes are LTO's on the Vulkan headers' enums (as in kanelynch-nx), not the profile.

**Ryujinx check** (emu_pgouse1, emu_drawlog.toml, the page's DKSH cache and deko3d_glsl.bin on the emulated SD for the
run, put back after): title, menus, loading, gameplay, 0 error lines, 0 run-time compiles. Ryujinx's fps is the
emulator's, not a measure of PGO. The card has its NRO (8d985e9d...) and toml back; the stream stays on the card.
Kept: out/console_runs/console_pgotrain1 (pgo_gen1.nro, pgo_use1.nro, the stream).

## The thirteenth console run: PGO + LTO measured (2026-12-10, on the user's word)

out/console_runs/console_run13: the PGO + LTO NRO (c18fc88a..., d6441bb8) with console_run12's toml unchanged (A/B 452
kept), handheld, 12 minutes; the NRO is the only difference from run 12. The close sequence's HOME did not reach the
system this time (three tries; the game stayed in front), so the user closed the game by hand and the log ran on past
the 12 minutes. renut_015.log: 0 error lines, no rex_crash.log. Read over each run's first 72 ten-second windows (the
12 minutes), gameplay = 500 draws a frame or more:

| run (50 gameplay windows each) | fps | render thread ms a frame | us a draw | GPU ms a frame | draws a frame | slowest window |
|---|---|---|---|---|---|---|
| 12 (136991f9, no PGO, no LTO) | 54.22 | 15.46 | 14.07 | 17.60 | 1,099 | 47.30 |
| **13 (c18fc88a, PGO + LTO)** | **55.86** | **9.53** | **8.65** | **16.90** | 1,102 | **49.90** |

The render thread's time a frame fell by 38 % at the same draws a frame, and the CPU over all threads by 25 % (the A/B
lines: 25.9 -> 19.3 ms a frame in the strips-on halves). The GPU is still the limit (16.9 ms against 9.5 of the render
thread), so the frame rate gains less: +3.0 %, the slowest window +5.5 %. The A/B 452 halves in this run: strips on
13.58 ms of GPU against 14.18 off (-4.2 %), as in run 12. Exact: compiler work only (-ffp-contract=off at the link,
BLUR_FPCR_ONE_MODE as trained and shipped).

**The installer's release (2026-12-10, on the user's word):** release/transformers-nx.nro is run 13's PGO + LTO NRO
(c18fc88a..., 61,058,824 bytes), manifest.json's nro_sha256 with it. test/full_node.mjs with the title update and
the DLC, then test/check_zip.py against the extracted game and update: OK (1,630 game files right, the title update
right, deko3d_glsl.bin and deko3d_shaders.bin the reference build's; the zip's NRO c18fc88a). The test zip is deleted.
To rebuild this NRO: `set BUILD_DIR=E:\trpgo\use1` (a path without spaces) and tools\build_switch_release.bat with
`CMAKE_EXTRA=-DBANJO_PGO_DIR_IN_PLACE=E:/trpgo/pgo-inplace` (a copy of pgo-inplace/); train again after a change to
the draw path or the machine copies (docs/building.md).

## Step 10 again: the rc2 package (2026-12-10)

`..\builds\2026-12-10_1337_rc2` (tools/package_switch.ps1 -Name rc2 -Build E:\trpgo\use1 -Notes <rc2 notes>): the PGO +
LTO NRO (c18fc88a..., the installer's release), transformers.toml (dist's renut_play.toml), configs/ (renut.toml,
renut_play.toml, renut_ab.toml with target 1 as the control and 451 / 452 named), the unstripped ELF, the source
snapshot of 1b566d07 (with pgo-inplace/), README.txt and PACKAGE_NOTES.txt (what changed since rc1, what to test, the
console profile, and that this NRO needs the page's deko3d_glsl.bin beside it: no game shader is inside). No game data,
no personal detail (checked). 223 MB.

## Step 11: the base handoff patches (2026-12-10)

../out/base-handoff.md entries 1 (level textures), 4 (XamEnumerate's count), 5 (fetch rings) and the new 6 (tiled
strips) now have patches against the base's tree: ../out/handoff1_level_textures.patch, handoff4_xam_enumerate_count.patch,
handoff5_fetch_contained.patch, handoff6_tiled_strips.patch (`patch -p1` from the base's root). Made from this
repository's commits with line endings normalised; the tiled strips' patch leaves out the renut_diag_ps_constants
change (it builds on a diagnostic of this port's). All four apply to a copy of the base in the order 4, 1, 5, 6 with
line offsets only, and the patched draw.cpp, textures.cpp, surfaces.cpp and present.cpp pass -fsyntax-only with the
Switch build's flags (draw.cpp's four device-layout static_asserts fail the same way on the unpatched base when it is
compiled against this port's XDK headers). Not built or run as the base's own game.

## "Game" precision shipped, and PGO trained again (2026-12-10, the user: "keep Game precision")

The build shipped "High" since 2026-12-09 (the corner copies' workaround). Ryujinx emu_pgo_game1 (the PGO + LTO NRO
c18fc88a with `renut_post_process_precision = "Game"` from emu_levels_game.toml, the page's caches on the emulated SD
for the run, put back after): the bloom pyramid's targets in format 20 as in emu_levels_game, no corner copies in the
gameplay frames, 0 error lines. Commit 0a447d67 makes "Game" the compiled default (app/transformers_switch_defaults.toml);
89e13d4e says so in dist/switch/README.txt (and gives the console's measured frame rate).

The profile is trained with the settings the build ships with (the porting prompt's step 9), so this is a new training
round on the tree of 89e13d4e: instrumented build E:\trpgo\gen2 (profile folder E:/trpgo/pgo-inplace2), renut.nro
82,743,048 bytes, sha256 c717b96c..., `renut_post_process_precision = "Game"` in its built-in settings (gen1's has
"High"). The console was off the network when it was to go on the card (2026-12-10 14:1x).

**Second training (the user's console session, 2026-12-10 14:3x-14:5x).** The instrumented NRO c717b96c with the
installer's shipped transformers.toml on the card (the user's own toml, which since run 13 turns on handheld dynamic
resolution, saved as console_pgotrain2/card_toml_now.toml, 0c52eae4..., and put back after: the profile is trained
with the settings that ship). pgo/banjo_pgo_2.stream (5,563,928 bytes, sha256 513bd24f..., matched the card's) merged
alone into E:/trpgo/pgo-inplace2: 537 .gcda files, runs = 1. They replace pgo-inplace/ in the repository.

**Optimised build.** E:\trpgo\use2 (tools\build_switch_release.bat, `CMAKE_EXTRA=-DBANJO_PGO_DIR_IN_PLACE=E:/trpgo/pgo-inplace2`;
the tree of 89e13d4e, only these notes since): renut.nro 61,062,920 bytes, sha256 555c5ed0159ef254..., "Game" in its
built-in settings; no profile mismatch (the 4 Vulkan-header notes only). Ryujinx emu_pgouse2 (emu_drawlog.toml, no
precision key: the compiled default; the page's caches for the run, put back after): format-20 bloom targets, no corner
copies, 0 error lines, 0 run-time compiles. The card has 8d985e9d... and the user's toml (0c52eae4...) back.

## The fourteenth console run: "Game" precision measured (2026-12-10, on the user's word)

out/console_runs/console_run14: the PGO + LTO NRO with "Game" compiled in (555c5ed0..., trained with it, 2515ad1e),
console_run13's toml unchanged (no precision key: the compiled default), handheld, 12 minutes. renut_016.log: 0 error
lines. Over each run's first 72 ten-second windows, gameplay = 500 draws a frame or more (runs 13 and 14 are different
sessions, so a difference of a few percent is within the console's drift):

| run (50 gameplay windows each) | precision | fps | render thread ms a frame | GPU ms a frame | draws a frame | slowest window |
|---|---|---|---|---|---|---|
| 13 (c18fc88a) | High | 55.86 | 9.53 | 16.90 | 1,102 | 49.90 |
| **14 (555c5ed0)** | **Game** | **56.08** | **9.37** | **16.67** | 1,136 | **50.70** |

The same-scene A/B pairs over the 12 minutes: GPU 14.32 us a draw with the strips on (run 13: 14.99), the strips
+3.1 % fps (run 13: +2.8 %). "Game" costs nothing and is a little lighter on the GPU (the bloom targets at 4 bytes a
pixel instead of 8), with the console's own picture.

The close: HOME does not reach the system while the toml's input_script still runs (it ends at 830 s); after it, HOME
opens the home menu, and X and A close the game, each sent on its own with a screenshot between (run 13's failed close
was the same). The A/B lines after 15:39:37 are the home menu's suspended minutes (halves stretched, no frames):
read a run's A/B over its own minutes. The card has 8d985e9d... and the user's toml (0c52eae4...) back.

**Shipped (2026-12-10, on the user's word).** transformers-nx-installer e20b0c8: release/transformers-nx.nro is run 14's
NRO (555c5ed0..., 61,062,920 bytes) and manifest.json's nro_sha256 with it; test/full_node.mjs with the title update
and the DLC, then test/check_zip.py: OK (1,630 game files right, the zip's NRO 555c5ed0); the test zip deleted. The
console package `..\builds\2026-12-10_1546_rc3` (tools/package_switch.ps1 -Name rc3 -Build E:\trpgo\use2): the same
NRO, the source snapshot of 4911d27c (with the profile trained with "Game"), PACKAGE_NOTES.txt with what changed since
rc2; no game data, no personal detail (checked). To rebuild this NRO: `set BUILD_DIR=E:\trpgo\use2` and
tools\build_switch_release.bat with `CMAKE_EXTRA=-DBANJO_PGO_DIR_IN_PLACE=E:/trpgo/pgo-inplace2` (or a copy of
pgo-inplace/, which holds the same profile).

## The installer page in a browser (2026-12-10, the Claude desktop app's browser pane, Chromium)

Servers from the session's launch.json (serve.py with --test-files ../game, --test-packages the title update's folder,
--test-out under ../out; 127.0.0.1 only). The page itself loads at http://127.0.0.1:8193/.

- **test/movie_browser.html** (FMV/USA/Activision_Logo.wmv, fraction 0.35): "H.265 encoder: true"; 5,781,784 to
  2,229,784 bytes, 311 frames, 1,483 kbit/s, 1 s. test/movie_check.mjs (FFMPEG=C:/ProgramData/chocolatey/bin/ffmpeg.exe):
  OK, 311 frames, 28 audio objects the same, PSNR y 55.5 dB on average (min 48.5). The output deleted.
- **test/browser.html?movies=0** (the page's whole flow, as the page's default with H.265 unticked): the title update
  read from its package (1 file), 61 shaders, the 1,467 variants compiled in 23 s on 11 threads ("the same as the
  release's reference build"), the packing started. Run 1 failed at 3.0 GB of the zip, packing TRANS.DAT ("stream
  error: Failed to fetch"; the server logged no error, every request it saw answered); run 2's pane closed ("target
  closed") as the packers started. The PC had 8 GB of 31.8 free (other programs: Chrome 9.2 GB, an emulator 4.8 GB),
  so the pane most likely ran out of memory. Not finished; the partial zip deleted. test/full_node.mjs runs the same
  worker code to a checked zip (above); what only a browser adds is its file reading and download, not tried to the end.

**The full flow, again (2026-12-10 16:1x-16:2x, 21 GB free).** Run 3 failed the same way ("Failed to fetch" at 4.0 GB,
nothing in the server's log): not memory. No local-port shortage either (64,511 dynamic ports, no TIME_WAIT). The cause
is serve.py's listen backlog of 5 (socketserver's default) against the workers' bursts of HTTP/1.0 connections: with
a backlog of 128 (a wrapper, then transformers-nx-installer 2ff777a) runs 4
and 5 finished: 4,400,679,718 bytes in 70 s, the shaders in 18 s ("the same as the release's reference build"), TRANS.DAT
LZ4 1,412 MB in 19 s; test/check_zip.py OK on both (1,630 game files, the title update, the reference build's
deko3d files, the NRO 555c5ed0). The page in a browser works end to end; the failures were the test server's.
Handed off: ../out/base-handoff.md entry 7 and handoff7_installer_serve_backlog.patch. The zips deleted.

## H.265 movies on the console's NVDEC (console_hevc1, 2026-12-10 16:26, handheld)

The intro movie re-encoded in the browser (test/movie_browser.html, as the page does for a player who ticks H.265:
5,781,784 to 2,229,784 bytes, movie_check.mjs OK, PSNR 56 dB) put in place of the card's game_root/FMV/USA/
Activision_Logo.wmv, with the shipped NRO 555c5ed0 and the package's configs/renut.toml (log on, no input_script).
The user: "logo played fine". renut_017.log: "an H.265 movie: hevc 1280x720 on NVDEC (nvtegra)"; "movie closed
(H.265): 311 frames, 311 decoded by NVDEC, 0 not, 0 damaged"; 3.06 ms a frame decoding (2.99 in nxvideo) and 1.01 ms
copying, NVDEC and VIC at 979 MHz. The game's WMV3 movies after it, on FFmpeg in software, took 8.7-15.5 ms a frame
(one of them logged 2 damaged frames of 3,655, the WMV3 path, not this test). The VFS index was not used (the SD's
movie size differed from the index the original made), as expected: the installer writes its index from the files it
packs. No errors. The card put back and checked by hash: transformers.toml 0c52eae4 (the user's), the NRO 8d985e9d,
Activision_Logo.wmv 208deb8f (the original). The H.265 movie deleted; the log kept in out/console_runs/console_hevc1.

## The cover art as the icon, and rc4 (2026-12-10 16:3x)

The user gave the icon: transformers\icon.png (1024x1024 RGB, no text chunks). Scaled with ffmpeg (lanczos, no
metadata) to tools/switch/icon/transformers_icon.jpg (256x256 baseline JPEG 4:2:0, git-ignored as before; the stand-in
kept beside it as transformers_icon_standin.jpg) and to the installer's icon.png (256x256).

The NRO was not relinked: elf2nro packs the icon after the link (the POST_BUILD of app/CMakeLists.txt). elf2nro on
E:\trpgo\use2's renut.stripped.elf and renut.nacp with the stand-in icon gave 555c5ed0 again, byte for byte; with the
cover, E:\trpgo\use2_icon\renut.nro 27aa58eb (61,065,468 bytes): the NRO's code part (its first 61,030,400 bytes)
equal to 555c5ed0's, only the asset section (the icon) differs. So the PGO rule holds: the code is the trained build's.

- Installer 521e33f: icon.png, release/transformers-nx.nro 27aa58eb, manifest nro_sha256, README. The page shows it.
- ..\builds\2026-12-10_1634_rc4 (tools/package_switch.ps1 -Name rc4 -Build E:\trpgo\use2_icon, the ELF and
  CMakeCache.txt copied in from use2): the NRO 27aa58eb, transformers.toml = renut_play.toml, 223 MB, no personal
  details, no game data.
- The card keeps 8d985e9d (the user's); the new icon shows on the console once the user installs rc4 or the page's zip
  (the user's Home-menu forwarder has its own icon).
- README.md in kanelynch-nx's (pgr3-nx's) form, with the cover as docs/icon.jpg (commit after 6619393e);
  it claims only what the runs showed (no "whole game": the console runs reached the first levels).

## The base's ports 554-662 merged (branch ultimate-662, 2026-12-10, the user: "Yes, rebase")

The base folder (renut-ultimate\base) is now a git clone of github.com/ChanseyIsTheBest/renut_nx_ultimate_base at
4e6a2970 (ports to 662); the plain copy this port was made from is kept as renut-ultimate\base-4ebbe019. master stays
at 0c38ce40 (1.0.0); the merge is on the branch ultimate-662.

- a61b7049: FFmpeg's nine configure-made headers tracked, as the base tracks them.
- 3da698bb: the merge. This repo's first commit has 4ebbe019's tree, so a local graft (`git replace --graft b5f3e407
  4ebbe019`, removed after) gave git its merge base. The whole-file conflicts came from line endings (this port's
  commits rewrote some base files as CRLF): each was merged again with `git merge-file --zdiff3` on LF copies. The
  resolutions, file by file, are in the merge's message. In short: the base's own forms of what this port had fixed
  first (Kane & Lynch's opus, page bits, xam_net, memory), this port's device offsets and level textures kept, joined
  with port 569 (texture int formats) and port 570 (fetch-contained copies, which replace this port's
  transformers_renut_fetch_contained and its census).
- The follow-up commit: a brace the textures.cpp join had moved, a doubled function head in draw.cpp, and two things
  for the base (handoff entry 8): port 640's texture-slot offset as a number (1152, Katamari's layout; here
  offsetof(d3d::Device, m_Constants), 0x400) and port 565's log line that split the config message's if / else.

Codegen with the new generator: 397 generated files, 396 the same as before; only renut_pch.h, port 655's card groups
(Switch only). The PC build links; switch_shaders.ps1: 267 compiled, 0 failed (the new XenosRecomp: every shader's GLSL
differs, the package 469,432 bytes against 441,648). The Switch NRO links (59,418,876 bytes, the everyday build, no PGO).

Ryujinx (emu_drawlog.toml, 430 s):
- emu_sync662a: black, 0 fps from 15 s. Not the merge: the emulated SD had no deko3d_glsl.bin (the release-shader NRO
  has no game shaders of its own; the earlier runs had the package there). The DKSH cache was "another compiler's"
  (the new uam) and started over.
- emu_sync662b, with app/out/renut_switch_release/sd/deko3d_glsl.bin on the SD (removed after: game data): "GLSL
  package: 267 shaders", the movie, the title and the first level at 60 fps; at 407 s the same scene and picture as
  emu_pgouse2 (1.0.0) apart from the game's own timing (a pick-up counter, the radar's icons). The same 32 "error"
  matches as 1.0.0 (XMA cache info lines). Render thread 53.0 % against 50.6 % of a core: the emulator's, not the
  console's.

Not done, and the user's to start:
- a console run of this build (the only way to see whether ports 643, 599, 593/617 and the rest gain anything here:
  this port is GPU-bound, so expect little);
- PGO: the profile of 1.0.0 is stale for this tree (the PGO rule). A new training session is needed before a release;
- the installer: the new XenosRecomp changes the shaders, so its py/ and wasm translator need the base's
  (ports 569, 590, 612, 634) before a page could serve this build.

## console_sync662: the rebased tree on the console (2026-12-10 18:31, the user: "Yes, console run")

The NRO: app/out/switch-release of ultimate-662 (66c99e52..., 62,736,636 bytes; release shaders, no PGO, no LTO, as
run 12's), handheld, console_run13's toml (A/B 452 kept, frame capture at 420 s) with two keys: the new
`transformers_deko3d_files_folder = "sync662"` and `renut_pipeline_list = "sync662/pipeline_list.bin"`.

Why the folder: the new XenosRecomp and uam make another shader package and another DKSH cache, and autopilot reads
only text files, so the player's deko3d_glsl.bin (1,110,408 bytes) and 7 MB cache could not be saved and put back.
The key (banjo_renut_deko3d.cpp, "" by default: beside the NRO, as before) puts the package, the DKSH cache and
deko3d.log in a folder of their own; the pipeline list has its own key already. sync662/ on the card: this build's
package, the installer's pipeline list (release/pipeline_list.bin) and the DKSH cache emu_sync662c built with this NRO
(848,244 bytes). Checked first in Ryujinx (emu_sync662c, 300 s): all three in sync662/, the SD's own files unchanged.
After the run: the card's NRO (8d985e9d) and the user's toml (0c52eae4) back, both matched; the player's package,
cache, index and pipeline list beside the NRO kept their sizes. sync662/ stays on the card (2.2 MB; nothing is
deleted there by these tools).

renut_018.log: 0 error lines (the 81 matches are XMA cache info lines and a file name). 143 uam compiles in the first
33 windows (the emulator's cache covered the menus, not all of the level), none after, none blocking. Read as runs
12-14 (first 72 ten-second windows, gameplay = 500 draws a frame or more):

| run | build | fps | render thread ms a frame | us a draw | GPU ms a frame | draws a frame | slowest window |
|---|---|---|---|---|---|---|---|
| 12 (136991f9) | old base, no PGO, no LTO, High | 54.17 | 15.46 | 14.07 | 17.60 | 1,099 | 47.22 |
| **sync662 (66c99e52)** | **base 662, no PGO, no LTO, Game** | **54.37** | **11.57** | **10.61** | **17.51** | 1,090 | 43.95 |
| 14 (555c5ed0) | old base, PGO + LTO, Game | 56.02 | 9.37 | 8.25 | 16.67 | 1,136 | 50.62 |

From window 34 (the compiles over), without window 42 (the frame capture at 420 s, which is the 43.95; the next
slowest is 48.88): run 12 54.61 fps, render 15.30, GPU 17.45; sync662 54.86, 11.26, 17.27; run 14 56.63, 9.23, 16.43.

Reading: the base's render-thread rounds take a quarter of the render thread's time a frame (-25 %, the same build
kind as run 12); the GPU is the same (run 14 put "Game" precision at about -0.2 ms), so the frame rate does not move:
this port is GPU-bound. With PGO + LTO the render thread would fall further, as it did from 12 to 13 (-38 %), still
under the GPU's ~17 ms. The base's ports give this game headroom on the CPU, not frames. A release from this tree needs
the PGO retrain (the user's session), and the installer's translator from the base (its shaders differ).

## ultimate-662 into master, and PGO trained a third time (2026-12-10, the user: "Yes, merge + retrain")

master fast-forwarded to e24aac65 (the merge of base ports 554-662 and its fixes; nothing pushed).

**Instrumented build.** E:\trpgo\gen3 (tools\build_switch_release.bat, `CMAKE_EXTRA=-DBANJO_PGO=generate
-DBANJO_SWITCH_LTO=ON -DBANJO_RENUT_RELEASE_SHADERS=ON -DBANJO_PGO_DIR_IN_PLACE=E:/trpgo/pgo-inplace3`, IN_PLACE=ON,
GUARD_FORMS=OFF; the tree of e24aac65): renut.nro 88,238,332 bytes, sha256 b02cc3f7.... Ryujinx emu_pgogen3
(console_sync662.toml, the sync662/ files on the emulated SD): gameplay, 0 error lines, a stream written (moved to
out/emu_sd_saved/emu_pgogen3.stream: not training data).

**Training (the user's console session, 2026-12-10 19:3x-20:2x).** The instrumented NRO on the card with the
installer's shipped toml (c50659fa) plus the two sync662/ keys (out/console_runs/console_pgotrain3/train_toml.toml,
ff66182b...): the card's own package and cache beside the NRO are the old translator's, so this build read its own from
sync662/ (where the files are read from only). pgo/banjo_pgo_3.stream (6,080,843 bytes, sha256 c45fb4b9..., matched
the card's), merged alone into E:/trpgo/pgo-inplace3: 538 .gcda files (one more than before: rexfilesystem's
read_filter.cpp, new in the base), runs = 1. They replace pgo-inplace/ in the repository. The card has 8d985e9d and
the user's toml (0c52eae4) back, both matched.

**Optimised build.** E:\trpgo\use3 (tools\build_switch_release.bat, `CMAKE_EXTRA=-DBANJO_PGO_DIR_IN_PLACE=E:/trpgo/pgo-inplace3`,
the same tree): renut.nro 65,628,412 bytes, sha256 789c1c1b11fde18a...; 0 errors, no profile mismatch (the 4 Vulkan-
header LTO notes only). Ryujinx emu_pgouse3 (430 s): gameplay at about 1,430 draws a frame, 0 error lines, 0 run-time
compiles.

Not yet: a console run of use3 against run 14 (the user's word), the installer (its translator and uam from the base,
then this NRO and its shader files), a release package.

## The fifteenth console run: PGO 3 on the rebased tree (2026-12-10 20:56, the user: "Yes, console run")

out/console_runs/console_run15: use3 (789c1c1b..., PGO 3 + LTO, master d99ac930), console_sync662's toml (run 13's with
the sync662/ keys), handheld (charging this time), 12 minutes. renut_019.log: 0 error lines, 0 run-time compiles (the
sync662/ cache was warm from console_sync662 and the training). The card has 8d985e9d and the user's toml (0c52eae4)
back, both matched.

| run (first 72 windows, 50 gameplay) | build | fps | render thread ms | us a draw | GPU ms | draws a frame | slowest |
|---|---|---|---|---|---|---|---|
| 14 (555c5ed0) | old base, PGO 2 + LTO | 56.02 | 9.37 | 8.25 | 16.67 | 1,136 | 50.62 |
| **15 (789c1c1b)** | **base 662, PGO 3 + LTO** | **55.08** | **8.40** | **7.32** | **17.34** | 1,148 | **50.48** |
| sync662 (66c99e52) | base 662, no PGO | 54.37 | 11.57 | 10.61 | 17.51 | 1,090 | 43.95 |

From window 34 without window 42: run 14 56.63 fps, render 9.23, GPU 16.43; run 15 55.52, 8.32, 17.18.

Reading: the render thread is 10 % lighter than 1.0.0's (11 % a draw); the GPU's mean is 0.67 ms (4 %) higher and the
frame rate 1.7 % lower. The captured frames (420 s) are different moments of the fight (main pass 416 draws in run 14,
670 here), but the shaders both frames drew cost the same a draw (3C6E4062... 7.0 against 7.0 us, 0E677538... 1,134 against
1,147 us, A4F8FD70... 180 against 169 us, the full-screen passes within a few percent): the new translator's shaders
are not costlier. The GPU difference is the windows' content and the session (runs 13 and 14, a session apart, differed
by 0.23 ms), so one run each cannot say whether the rebased tree is a little slower, the same or a little faster: a run
of 555c5ed0 in the same sitting would. What is certain: no frame-rate gain for this GPU-bound game, a lighter render
thread, and nothing broken (0 errors, the picture as before in the screenshots).

## The sixteenth console run: 1.0.0 again, in run 15's sitting (2026-12-10 21:16, the user: "Yes, run 1.0.0 now")

out/console_runs/console_run16: 555c5ed0 (1.0.0) with run 14's toml unchanged (the card's own shader files), handheld,
charging, 20 minutes after run 15. renut_020.log: 0 error lines. The card has 8d985e9d and the user's toml back,
both matched.

| run (first 72 windows, 50 gameplay) | fps | render thread ms | us a draw | GPU ms | GPU us a draw | draws a frame | slowest |
|---|---|---|---|---|---|---|---|
| 14 (555c5ed0, its own day) | 56.02 | 9.37 | 8.25 | 16.67 | 14.67 | 1,136 | 50.62 |
| **16 (555c5ed0, this sitting)** | **55.62** | **9.37** | **8.49** | **17.14** | **15.51** | 1,105 | 49.34 |
| **15 (789c1c1b, this sitting)** | **55.08** | **8.40** | **7.32** | **17.34** | **15.10** | 1,148 | 50.48 |

From window 34 without window 42: run 16 56.09 fps, render 9.19, GPU 17.02; run 15 55.52, 8.32, 17.18.

Reading: 1.0.0's own GPU time moved by 0.47 ms between the two sittings (14 -> 16), most of what run 15 seemed to lose.
In the same sitting the rebased build is 1.0 % lower in fps with 3.9 % more draws a frame in its windows (the script's
fights differ from run to run), 2.6 % less GPU time a draw and 10 % less render-thread time a frame. Within what one
run each can show, the two are the same speed for the player; the rebased tree is lighter on the CPU.

## 1.1.0 and the installer (2026-12-10 21:3x, the user: "Yes, update installer")

**The NRO's version.** 1.1.0 (app/CMakeLists.txt VERSION). The trained build (use3, 789c1c1b) was not relinked:
nacptool with 1.1.0 and elf2nro on use3's renut.stripped.elf with the same icon, in E:\trpgo\use3_v110. The same steps
with 1.0.0 give 789c1c1b byte for byte; the 1.1.0 NRO (a7d85498..., 65,628,412 bytes) has the same code part (its first
65,593,344 bytes) and one byte else (the version). The PGO rule holds: the code is the trained build's.

**The installer** (transformers-nx-installer 152a27b, not pushed):
- py/ and release/shader_common.h from this tree (tools/sync_from_base.py --base transformers-nx): deko3d_glsl.py,
  deko3d_glsl_opt.py, early_alpha.py and shader_common.h changed with the base.
- wasm/renut_hlsl and wasm/uam rebuilt from this tree (EMSDK E:/tools/emsdk; uam with the VS 2022 Build Tools CMake in
  a fresh build folder: CMake 4.4's FindThreads failed in the old one).
- lib/variants.js CACHE_TAG uam110-sw8-bnx7 (kCacheTag since base port 612).
- tools/make_release.py as for 1.0.0 with --nro use3_v110\renut_1.1.0.nro --version 1.1.0: 267 shaders (61 in
  default.xex, 206 in the NRO), 3,589 pipelines, 1,205 stage variants.

Tests:
- test/full_node.mjs (game, Title Update 1, Unlocks Pack, --reference): 61 shaders, 1,467 variants in 21 s; the
  reference files written into the manifest (deko3d_glsl.bin 5cf01b93, deko3d_shaders.bin bc2ef755). 19 of 61 GLSL
  files the native chain's byte for byte (1.0.0: 0 of 61; the rest differ by DXC's version, as the test says).
  test/check_zip.py: OK. The zip deleted.
- Ryujinx emu_page11: the 1.1.0 NRO with the page's own deko3d_glsl.bin, DKSH cache and pipeline list on the emulated
  SD (its own files saved in out/emu_sd_saved/before_page11 and put back after): "DKSH cache: 1467 variants"
  (the bnx7 tag accepted), 0 run-time compiles, 0 error lines, title to gameplay, the same picture as emu_sync662b.
- The browser pane (test/browser.html?movies=0, twice): the shaders "the same as the release's reference build",
  then serve.py stopped answering the zip's writes at 2.5-2.7 GB (ERR_CONNECTION_TIMED_OUT; the server answered
  again after). The packing code is 1.0.0's, which passed there; not completed this time.
- test/check_release.py: the 5 release files the manifest names, in git HEAD too.

Not done: the console with the page's files (the user's install), the rc package, pushes.

## Open world and explosions; blacklight_reswitch's crowd cut (2026-12-10, the user: "still heavy on open world gameplay especially when there is explosion")

The user's 1.1.0 session on the console left no log (the shipped toml has logging off), so it has no numbers yet.

**blacklight_reswitch** (lemasterxar5, Prototype, GPL-3.0, on the same ultimate base), read through its public files:
`prototype_crowd_density` (menu 100/75/50/25 %, default 50; the cvar's range 10-100) hooks the game's
ai_SetMaxVehiclesAndPeds and ai_ResetMaxVehiclesAndPeds only to remember the game's own factors, then at each Swap
writes game factor x percent into its AI manager's pedestrian and vehicle factors (manager pointer 0x82DAAC80, +1272
and +1276). The game then spawns fewer people and cars, so the CPU work goes too, not only the draws. Its README
still reports 24.7-24.9 fps (not 30) at 50 %, with a hand-written native of the crowd's CPU skinning. Its addresses
are Prototype's: nothing carries over but the idea.

**Transformers' side, a first look:** the image has cPedestrian (the error strings of "cPedestrian::SpawnOnPath" at
0x82011FA4, used by sub_82595270, called from 8 places; "Invalid ped Type" at 0x82011234, used by sub_82624FF0).
Not yet found: a cap or factor for pedestrians and cars. Explosions may cost the GPU (particles, debris, overdraw)
more than the CPU: a run with the frame diagnostics in an open-world fight comes first, to know which a cut would help.
Already in the menu: frame_cap "30 fps", and dynamic resolution (handheld on, docked off by default).

## The seventeenth console run: an open-world fight by hand (2026-12-10 22:46, the user: "Yes, console run")

out/console_runs/console_run17: 1.1.0 (a7d85498, installed from the page) with the shipped toml plus logging, the CPU
sampler, renut_gpu_profile 2 s with counters and banjo_renut_diag_gpu_shaders (console_profile17.toml). Handheld,
CPU 1020 MHz, GPU 460.8 MHz. About 9.5 minutes, the user playing in the open world with explosions. 0 error lines.
The card's toml put back after (c50659fa, matched); the NRO untouched. deadpool_frame_diag_at_s = 300 wrote no
frame diagnostic (no frame_diag file and no line about it in the log).

Gameplay windows (48 x 10 s with 500+ draws a frame): 30.1 fps on average, 21.4-42.7 fps per window, 1 % lows mostly
15-25 fps; 1,100-3,400 draws a frame (the first level's runs 14-16: ~1,100 and 55 fps). The GPU took 16-25 ms a frame
and the render thread 7-14 ms: neither fills a 30-45 ms frame. The CPU sampler (reports 9-52, tools/profile_breakdown.py
with E:\trpgo\use3\renut.map): **Main XThread 97.9 % CPU** (0 % waiting in the kernel), half in the game's own code
(sub_822F3D30 6.4 %, sub_822DB610 3.1 %, sub_822DDCD8 2.8 %, sub_8222AA70 2.7 %, sub_822312A8 2.6 %, ... a long flat
list in 0x821D0000-0x822FFFFF) and half in the runtime, of which the renderer's capture of draws on that thread
(CaptureDelta 6.0 %, QueueDraw 2.3 %, QueuePrefetchedPlain 1.4 %); the render thread 34 %. A second game thread
(XT@8255CCA0) runs sub_82562068 and sub_82564B88 (4.3 % and 2.1 % of all samples).

Reading: the open world is held by the game's main thread, not the GPU. Frame time against draws a frame over the 48
windows: 20.0 ms + 6.0 ms per 1,000 draws (r 0.54): more on screen, more of the main thread's work (the game's update
and culling of what it draws, and the draws' capture). So a cut of what the game spawns (pedestrians, cars, debris),
as blacklight_reswitch's crowd density does for Prototype, is aimed at the right thread; dynamic resolution and the
GPU would not help here. A 30 fps cap would hold in the lighter windows but not below 30.
Next: find Transformers' own caps or factors for pedestrians and cars (from cPedestrian, sub_82595270's callers),
and what sub_822F3D30 and the other hot functions are.

## Pedestrian caps (2026-12-10, the user: "Yes, find the caps")

Read from the generated code and the image (out/renut_image.bin, base 0x82000000):

- **The level script's commands** (a table of name and handler at 0x826D6478, 44 entries): `SETLEVELMAXPATHPEDS n`
  (sub_82172AA0) stores min(n, 260) at *(0x82754134)+2816; `SETPEDDRAWDIST d` (sub_82172A60) stores d at +2808 and
  d + 40 at +2812; `PEDPERCENTAGE <type> p` (sub_82174160) the mix of Civvy, Tramp, Police, Ambulance, Military, S7 and
  Jumpsuit (floats at +2756...), not a density. The defaults (sub_8218CC60): max path pedestrians 260. In TRANS.DAT
  (read locally, game data) one level script sets SETLEVELMAXPATHPEDS 10 and one SETPEDDRAWDIST 225; the rest keep 260.
- **The slot search**, sub_8217E290(manager, kind): -1 when the manager's alive count (u16 at manager+42388) has reached
  F x 310, F the float at 0x827AD3F0 (zero-initialised data, so set at run time; its writer not found yet: its other
  readers, sub_82129D80 and sub_821386C0, use it like a per-frame step, so what F is stays open); kind 0 searches
  slots 0..max-1 (max at *(0x82754028)+2816), kind 1 the 50 slots 260-309. Callers: sub_8218FB80, sub_8218FCC0,
  sub_8218FE78. (A first try at the addresses said 0x8279D2B0: lis -32133 is 0x827B0000, so the base is 0x827AD2B0.)
- **Cars:** "Traffic manager", "VehicleManager" and "cVehicleDD_Manager" strings (sub_820CCCA8, sub_820F0CF8,
  sub_820F0D70, sub_821F17F0); no cap found yet.

**The probe** (src/cpu/transformers_crowd.cpp, CMakeLists.txt): a hook of sub_8217E290 with two keys, both changing
nothing by default: `transformers_crowd_probe_s` (log the inputs and answers every N seconds) and
`transformers_crowd_density` (10-100, default 100: below 100 a kind-0 search is answered -1 once the alive count
reaches that percent of the smaller of F x 310 and the level's max). sub_8217E290's bulk machine copy is taken out of
app/src/cpu/hot/localized_bulk.txt (an in-place copy owns the symbol, so the hook never ran): codegen and
post_codegen.py again (384 of 396 generated files unchanged). Note: post_codegen.py on a finished tree failed in
dead_ctx_defs ("cannot restore"); a code generation first is the way, as building.md says.

Ryujinx emu_crowd1 (copy still in place) and emu_crowd2 (hooked): 0 error lines, and no probe lines at all: the
scripted run plays the Autobot base level, which has no pedestrians, so the search is never called there. The
numbers need the open world: a console run played by hand. Everyday build with the density key: 2adf79dd.

### Console run 18, session A (2026-12-11 00:0x, the user: "Yes, console run")

out/console_runs/console_run18: the everyday build with the probe (2adf79dd, no LTO or PGO) and the run-17 toml plus
transformers_crowd_probe_s 2.0, transformers_crowd_density 100; the user played the open world about 4-5 minutes.
0 error lines, the keys loaded without a warning, the hook linked (its own sub_8217E290 beside __imp__ in the map),
and **not one probe line**: sub_8217E290 was never called, not even at the level's start. So the 310-slot search
and SETLEVELMAXPATHPEDS are not what fills the open world's streets (some other mode or level type uses them).
22 gameplay windows: 26.0 fps, render thread 18.0 ms (the everyday build's, against ~12 in the release), GPU 20.2 ms,
2,412 draws a frame. Session B (50 %) not run: the key could not act. The card has 1.1.0 (a7d85498) and the
user's toml (c50659fa) back, both matched.

What the profile showed running in the pedestrian area: sub_8218FA50, sub_8218F1C8, sub_8218EA28, sub_8217E0E0,
sub_8217D7E0, sub_8218B6F0 and others in 0x8217-0x8219, and the cPedestrian class in 0x8258-0x825A (SpawnOnPath,
sub_82595270, has 28 callers there: a state machine that places pedestrians back on paths). +42390 of the manager
(pointer at 0x827543AC) is a frame counter for spreading updates, not a count.

Next, if wanted: find the open world's own count from the population side (who creates cPedestrian objects and
what stops it), with the profile's running functions as the start; or measure first whether pedestrians are
the main thread's cost at all (their functions' share of the main thread's samples).

## The open world's engine hot spots (2026-12-11, the user: "Engine hot spots")

From run 17's profile (reports 9-52, Main XThread): 70.6 % of the thread is in 0x821A0000-0x822FFFFF, spread thin:
the top 25 functions are 1-6 % each, all already machine copies. The shapes (instructions, vector, float, calls):

- **sub_822F3D30, 6.4 %** (355 instructions, 26 calls): draws one model instance. It picks a level of detail from the
  camera distance (thresholds, floats at +188, against the distance from sub_822cc108/sub_822cec00), fades by
  distance (f29), then walks the model's parts (the list at the LOD entry) and each part's materials (linked
  through +452) and submits each through sub_822F3A20, sub_822F3B08 or sub_822F3C58, plus one more pass per entry
  of a light or shadow list (0x8283B900+60/+68). Visibility first through sub_822DDCD8 (2.8 %), unless the cached
  answer at 0x82704938 is set. Its own time is pointer chasing per draw: it grows with the draws (6 ms per 1,000).
- **sub_822DB610, 3.1 %** (2,481 instructions, 1,393 vector, 1 call): CPU vertex processing (vupkd3d128 unpacks of
  packed vertices in unrolled loops; a stride or format switch on r6). A hand-written NEON form might halve it:
  ~1.5 % of the thread.
- The rest (sub_822DDCD8, sub_8222AA70, sub_822312A8, sub_822D6810, sub_82220FD8, sub_82227838...): 1-3 % each, a
  mix of float math, vector math and calls: the scene's per-object update and draw path.
- The renderer's own work on this thread: CaptureDelta 6.0 %, QueueDraw 2.3 %, QueuePrefetchedPlain 1.4 % (9.7 %),
  the capture of each guest draw for the render thread.

Reading: no single function holds the frame; the main thread's time grows with the number of instances and draws.
The levers, largest first: fewer draws (a level-of-detail or draw-distance scale: changes the picture, the user's
call), the renderer's capture cost per draw (ours, no change to the picture), and hand-written natives of single
functions (1-3 % each).

### The draw capture's cost on the main thread (2026-12-11, the user: "Draw capture cost")

Run 17's profile (reports 9-52, Main XThread, 12,312 samples) by instruction, with E:\trpgo\use3's map and
renut.stripped.elf (aarch64-none-elf-objdump):

- **CaptureDelta, 735 samples (6.0 %)**, 0x29EDC0-0x2A25F4: the hottest instructions are the two 64-byte loads of the
  compare of each chunk the game marked against the chain's last copy (0x29F2C8 78, 0x29F2CC 41, 0x29F2BC 40), just
  after their prefetch loop (0x29F280-0x29F29C): misses the prefetch issued a few instructions earlier cannot hide.
  The capture itself is lean: 240 bytes kept a draw, 2.0 chunks and 1.1 constant groups a delta, 1 device, 1 thread,
  0 Begin*Vertices draws (so banjo_renut_deferred_chain has nothing to act on), the pool at 52 MB with 0 made or
  deleted.
- **QueueDraw, 289 samples (2.3 %)**: 0x2A3714 (65) after the loads of the new capture record's fields, 0x2A3778 (44)
  after the chain lock's release (stlrb).
- **QueuePrefetchedPlain, 180 samples (1.5 %)**: spread out, the largest 23.

Reading: the pool already hands out the last freed records first, in batches, and prefetches the next record for
writing (ports of sa2-nx, bangaio-nx, ssasr-nx, deadpool-nx, pgr4-nx; off-by-default.md lists the tried and
rejected ones: renut_ring_prefetch_whole_delta +0.2 %, renut_capture_give_readonly +1.0 %, renut_chain_resume
+0.84 %). What is left is the records' and the device's lines moving between the game thread's core and the render
thread's, which the hand-over of draws between two threads brings. A further gain looks like a fraction of a
millisecond in a 33 ms frame, for a change in code several ports have tuned: not started. No change made.

### Correction (2026-12-11): the appended keys of runs 17 and 18 were never read

The keys added at the end of the run tomls went under the toml's last table, `[input_p2]`, so the game never read
them: in run 17 renut_gpu_profile_counters, banjo_show_fps and deadpool_frame_diag_at_s (hence no frame diagnostic);
in run 18 also transformers_crowd_probe_s and transformers_crowd_density; in Ryujinx emu_crowd1, emu_crowd2 and the
first emu_lod50 the same. So **"sub_8217E290 is never called in the open world" is not shown**: the probe was off.
Run 17's own numbers stand (the keys replaced in place, log_level and the profiles, were read). From now on the run
tomls are written with the keys before the first table (scratchpad toml_keys.py: top-level, same-named lines
replaced).

## Level of detail (2026-12-11, the user: "Yes, try LOD scale")

**How sub_822F3D30 chooses** (the generated code; constants from the image: 0x82005390 = 0.0, 0x82005590 = 0.5):
the instance (r3) points to its model at +8; the centre of the model's box ((+128 + +144) x 0.5) is put through the
instance's matrix (r4) and its squared length f is the squared distance to the camera (the fade compares the same f
with squared fade distances from a table at +12 of *(*(instance)+272) and takes a square root). The model's table at
*(model+188) holds squared distances, largest first, ending with 0.0; the level is the first i with table[i] <= f,
so index 0 is the farthest, simplest one, and the parts list is *(model+176) + 12 i. A table starting with 0.0 has
one level. When the global at 0x82847274 is not 0 (zero-initialised; a debug switch), every model takes the level of
that index instead.

**The setting:** `transformers_lod_distance` (25-100, default 100 = nothing changes; src/cpu/transformers_lod.cpp)
scales each table once, as it is first drawn, by (percent / 100)^2, so each switch happens at that percent of its
distance. It sits in front of sub_822F3D30's machine copy through TryCustomOverride (src/cpu/hot/transformers_overrides.h,
included by banjo_hot_prelude.h), so the copy stays; at 100 it costs one load and a branch a draw. A census line
every 10 s counts why draws were left alone.

**Ryujinx** (the scripted run, the Autobot base level): emu_lod100 (off) 0 errors; emu_lod50b 0 errors, and every
model draw of the level (6,000-100,000 every 10 s) has a one-level table: nothing to scale there, so no change. Whether
the open world's models have levels is the console's to show (the census line at 50 %).

### Console run 19: the open world with LOD 50 % and the pedestrian probe (2026-12-11, the user: "Yes, console run")

out/console_runs/console_run19: the everyday build 4fc5bf85 (no LTO or PGO), the card's toml with the keys at the top
level (toml_run19.toml: logging, the profiles, banjo_show_fps, transformers_lod_distance 50,
transformers_crowd_probe_s 2, transformers_crowd_density 100). The user played the open world. 0 error lines.
43 gameplay windows: 26.3 fps, render thread 18.1 ms, GPU 19.7 ms, 2,542 draws a frame (run 18 A, the same build type
with nothing on: 26.0, 18.0, 20.2, 2,412). The card has 1.1.0 (a7d85498) and c50659fa back, both matched.

**Level of detail: nothing to scale.** Every model draw of the session had a one-level table (about 190,000-400,000
every 10 s, ~1,000 a frame; 0 tables scaled). This game's models do not use sub_822F3D30's distance levels, so a
level-of-detail setting cannot help here.

**Pedestrians: the search does run in the open world** (191 probe lines; run 18 said otherwise only because its keys
were not read). Manager FEFABA70; alive median 115, 90th percentile 213, most 262; the level's max 260. The factor F
at 0x827AD3F0 moves while playing: 1.0 in 73 lines, under 0.5 in 88 (down to 0.167, a limit of 52), so the game
already holds back new pedestrians at times (16,227 path searches, 12,868 refused by its own limit). Pedestrians
already alive above a lowered limit stay; only new ones are refused. So `transformers_crowd_density` has a real
limit to scale: percent x min(F x 310, the level's max).

### Console run 20: crowd density 100 % against 40 % (2026-12-11, the user: "Yes, console run")

out/console_runs/console_run20: the test build 4fc5bf85 in two sessions of the same open-world route, the toml's keys
at the top level (logging, the profiles, banjo_show_fps, transformers_crowd_probe_s 2) with
transformers_crowd_density 100 (a100) and 40 (b40). 0 error lines in both. The card has 1.1.0 (a7d85498) and
c50659fa back, both matched.

| session | windows | fps (lowest window) | 1 % low | render ms | GPU ms | draws | alive: median / 90th / most |
|---|---|---|---|---|---|---|---|
| a100 | 39 | 26.5 (17.7) | 18.6 | 17.8 | 19.9 | 2,483 | 126 / 249 / 262 |
| b40 | 35 | 27.7 (18.4) | 19.0 | 17.0 | 18.5 | 2,343 | 77 / 104 / 108 |

At 40 % the key refused 16,539 of 18,735 path searches; the pedestrians alive fell by 40 % at the median and 58 % at
the 90th percentile, the draws by 6 %, and the frame rate rose 4.5 % (37.7 to 36.1 ms a frame). Two sessions by hand
differ in what was on screen, so the gain is a few percent either way. Reading: the crowd is a small part of the
open world's cost; the main thread's time is the rest of the scene (the engine's per-object work, run 17).

## Crowd density in the game menu; the level-of-detail setting taken out (2026-12-11, the user: "Keep it, drop LOD")

- **Taken out:** transformers_lod_distance (src/cpu/transformers_lod.cpp, src/cpu/hot/transformers_overrides.h and
  banjo_hot_prelude.h's include): run 19 showed no model with more than one level.
- **Kept:** src/cpu/transformers_crowd.cpp, its hook of sub_8217E290 (its bulk copy stays out of localized_bulk.txt).
  `transformers_crowd_density` is live now (no kInitOnly; read at every search) and has a game menu row, "Crowd
  density", 100 / 75 / 50 / 25 %, default 100, under Brightness (game_menu.cpp; T_CROWD and H_CROWD in the twelve
  languages, game_menu_text.h). Applied at once to new pedestrians; those alive stay. The probe key stays, off.
- **Ryujinx** emu_crowdmenu (the everyday build 5fb2e75c, the defaults): 0 error lines, the same 12 info lines of the
  depth hand-over as before, the captures the same scenes as emu_lod100's (the differences are moments: the intro
  movie's frame and Optimus' place; capture 020 within 0.53 of 255).
- Not yet: the row seen on the console, and a release build. The release NRO is PGO + LTO: with this tree changed
  (a new hook, one copy fewer, a menu row) its profile is to be trained again before a 1.1.1 (the PGO rule).

## PGO trained a fourth time, for the crowd density setting (2026-12-11, the user: "Yes, retrain PGO")

**Instrumented build.** E:\trpgo\gen4 (tools\build_switch_release.bat, `CMAKE_EXTRA=-DBANJO_PGO=generate
-DBANJO_SWITCH_LTO=ON -DBANJO_RENUT_RELEASE_SHADERS=ON -DBANJO_PGO_DIR_IN_PLACE=E:/trpgo/pgo-inplace4`, the tree of
e0bc6a93): renut.nro 88,254,716 bytes, sha256 8bed0af1.... Ryujinx emu_pgogen4 with emu_drawlog.toml: the emulated SD
has no package beside the NRO, so this release-shader build drew a black world (40 "in no GLSL package" errors; not the
build). emu_pgogen4b with emu_sync_drawlog.toml (the same plus the sync662/ keys): 0 error lines, the scenes as the
everyday build's. Both streams moved to out/emu_sd_saved (not training data).

**Training (the user's console session, 2026-12-11).** The instrumented NRO on the card with the installer's shipped
toml (c50659fa, unchanged: the card's package is 1.1.0's, so no sync662/ keys now). pgo/banjo_pgo_4.stream (6,088,990
bytes, sha256 3ceb1acf..., matched the card's; the console was at another address by then), merged alone into
E:/trpgo/pgo-inplace4: 539 .gcda files (one more: transformers_crowd.cpp), runs = 1. They replace pgo-inplace/ in the
repository.

**Optimised build.** E:\trpgo\use4 (`CMAKE_EXTRA=-DBANJO_PGO_DIR_IN_PLACE=E:/trpgo/pgo-inplace4`, the same tree):
renut.nro 65,677,564 bytes, sha256 6ba090fe478badf4...; 0 errors, no profile mismatch. Ryujinx emu_pgouse4 (470 s,
emu_sync_drawlog.toml): 0 error lines, the scenes as gen4b's.

### Console run 21: use4 in the open world against 1.1.0 (run 17)

out/console_runs/console_run21: use4 and the card's toml with run 17's logging keys (log_level info, log_file_writer,
switch_profile_stacks, renut_gpu_profile 2, banjo_renut_diag_gpu_shaders; nothing else; crowd density 100). The user
played the open world. 0 error lines. Gameplay windows (draws > 500 a frame), the same filter for both:

| run | NRO | windows | fps | 10th percentile | lowest | render ms | GPU ms | draws |
|---|---|---|---|---|---|---|---|---|
| 17 | 1.1.0 (a7d85498, PGO 3) | 48 | 31.4 | 23.3 | 21.4 | 11.0 | 19.4 | 2,214 |
| 21 | use4 (6ba090fe, PGO 4) | 43 | 33.3 | 25.5 | 20.9 | 11.2 | 19.0 | 2,390 |

Two sessions by hand: about 6 % more frames with 8 % more draws, which is within what two sessions differ by, so
"at least as fast as 1.1.0" is what this shows. The crowd hook at 100 % costs nothing that shows.
The card has 1.1.0 (a7d85498) and c50659fa back, both matched. Not yet: 1.1.1's version number, the installer and the push (the user's word).

## 1.1.1 and the installer (2026-12-11, the user: "Yes, make 1.1.1")

**The NRO's version.** 1.1.1 (app/CMakeLists.txt VERSION). As for 1.1.0, the trained build (use4, 6ba090fe) was not
relinked: nacptool and elf2nro on use4's renut.stripped.elf with the cover icon, in E:\trpgo\use4_v111. The same steps
with 1.1.0 give 6ba090fe byte for byte; the 1.1.1 NRO (aaa8172b..., 65,677,564 bytes) differs from it in one byte
(the version). The PGO rule holds.

**The installer** (transformers-nx-installer): tools/make_release.py as for 1.1.0 with --nro
use4_v111\renut_1.1.1.nro --version 1.1.1: 267 shaders (61 in default.xex, 206 in the NRO); variants.txt, the
pipeline list, shader_common.h and the toml unchanged. README: what 1.1.1 is.

Tests:
- test/full_node.mjs (game, Title Update 1, Unlocks Pack, --reference): the reference files 1.1.0's
  (deko3d_glsl.bin 5cf01b93, deko3d_shaders.bin bc2ef755), so a player of 1.1.0 keeps the shader files.
- test/check_zip.py with the extracted update: OK (1,630 files, TRANS.DAT's 7,555 blocks). The zips deleted.
- test/check_release.py: the 5 release files the manifest names.
- On the console: this code as use4 (run 21); the 1.1.1 NRO itself differs only in its version byte.

Not done: the user's install from the page, the pushes.

## LSFG frame generation: a first study (2026-12-11, the user: "Study LSFG port")

What blacklight_reswitch 1.2.0 has, read from its public files (not cloned; some parts unread, marked so):
- **app/thirdparty/lsfg-deko3d** (PalindromicBreadLoaf, GPL-3.0-or-later; a runtime subset copied from Cemu-nx 1.3.3):
  13 sources (binding, cache_format, cache_load, cache_store, dksh, error, image_graph, layout, pe_resources, schedule,
  sha256, shader_set, spirv_module) and include/lsfg/{backend,common}. Not read yet.
- **app/src/renut_engine/gpu/backend/lsfg_present.cpp** (its own, "prototype-nx (2026-12-05)"): Planned() and
  SubmitFrame(plume::Deko3DSwapChain*, const DkImage&); one generated frame a real one (x2); a present thread of its
  own that shows the generated image, waits the step less 2 ms, then the real one; 128 MiB of memory; RGBA8 images;
  paused while the game menu is open. Keys prototype_lsfg_mode (0 off, 30x2, 25x2, 20x2), _performance (true), _flow
  (4), _max_height (720). It never changes the frame cap.
- **The shaders are not in any repository**: they come from the player's own Lossless.dll (Lossless Scaling, a paid
  PC program), made into a shader cache read from sdmc:/switch/prototype-nx/lsfg/Cache/{Performance,Quality}.
  Its README says its installer prepares the cache in the browser from the player's DLL; that code, the cache's
  format, the call sites in present / render_thread and any GPU cost figures are not read yet.

What this tree has: the base's plume carries a Vulkan bridge (app/thirdparty/plume/plume_lsfg_bridge.h, LSFG-VK,
reading Lossless.dll from a path) with a stub that declines (plume_lsfg_stub.cpp); this port renders through deko3d,
so the Vulkan bridge does not apply. The deko3d route is blacklight_reswitch's.

Decisions for the user: a clone of the repository to read it whole (a download); whether they own Lossless Scaling
(without its DLL there is nothing to run); and, later, a console test (it changes the picture: off by default).

### The study, from a clone (E:\Ports\Xbox Recomp\_refs\blacklight_reswitch, depth 1 at 0097fead; outside this project)

**Runtime (the NRO).**
- app/thirdparty/lsfg-deko3d: 13 .cpp and 17 headers, about 4,700 lines, GPL-3.0-or-later, "unmodified except
  version.hpp". It reads the cache, plans the passes within a 128 MiB budget and binds them; no shaders inside.
- lsfg_present.{h,cpp} (835 lines): Planned / Active / Drain / SubmitFrame. While on, Renut draws its picture
  (scan-out and overlays) into a B8G8R8A8 render target of its own instead of a swap image; SubmitFrame (on the queue's
  owner, the command stage after its submit) copies it into one of two slots, runs the chain, copies the generated
  frame beside it; a present thread with its own deko3d queue acquires swap images and shows generated then real,
  each step = max(measured real interval, the mode's hold) / 2, sleeping the step less 2 ms. The two slots'
  backpressure holds the game to the mode's real rate. Menu open: Planned() 0, the usual present after a Drain.
- present.cpp: about 90 lines under PROTOTYPE_LSFG (LsfgTarget, PresentGeneratedLocked, StageLsfgCall, the Drain at a
  swap-chain rebuild and before an ordinary present). Every base function they use is in this tree's present.cpp too
  (RecordScanOut, FitFrame, detail::SubmitWasStaged, record::StageCall / WaitStageCall, NotePresentFence,
  overlay::DrawLocked); the swap chain is B8G8R8A8_UNORM here as there (video.cpp).
- game_menu.cpp: an atomic "menu open" flag and two rows (mode: Off / 30x2 / 25x2 / 20x2; quality: Performance /
  Quality). This tree's menu has no such flag yet.

**The player's cache (the installer).** installer/lib/lsfg.js (4 KB) runs wasm/lsfgprep-bundle.js (3.8 MB, a prebuilt
emscripten bundle: lsfg-deko3d's preparer + SPIRV-Cross + devkitPro uam 1.1.0, from celosia-nx's installer, GPL-3.0)
in a worker: Lossless.dll in, lsfg/Cache/{Performance,Quality}/ out, put into the package. Its source is celosia-nx's,
not in this clone. The cache depends only on the DLL, not on the game.

**Not found anywhere:** GPU cost figures (their README's numbers count real frames only), and notes on artifacts.

**What adopting it would take here:** the library unmodified; lsfg_present with this port's key names
(transformers_lsfg_*) and cache folder (sdmc:/switch/transformers-nx/lsfg/Cache); the present.cpp blocks; a menu-open
flag and two rows in the twelve languages; CMake; installer: lsfg.js, the bundle, an optional "Lossless.dll" step and
its i18n. Off by default (mode 0: only a check before each present). Then PGO trained again before a release.
Questions only a console can answer: the generator's GPU time at 720p (this port's GPU ~19 ms of a 33 ms frame in the
open world), its 128 MiB beside this game's memory, and how 25x2 / 20x2 look with real frames that dip below the hold
(run 21: 10th percentile 25.5 fps). Rules: the player's Lossless.dll and the cache made from it are like game data,
never committed or shared; testing needs the user's own DLL.

### LSFG ported (2026-12-11, the user: "Yes, port it")

The port (from the clone at 0097fead, nothing else changed in it):
- app/thirdparty/lsfg-deko3d: copied whole (31 files), unmodified.
- src/renut_engine/gpu/backend/lsfg_present.{h,cpp}: theirs with the keys renamed (transformers_lsfg_mode, _performance,
  _flow, _max_height, _dump; groups Transformers/Graphics and /Diagnostics), the SD folder
  sdmc:/switch/transformers-nx/lsfg/Cache, the menu flag blur::g_transformers_game_menu_open, the missing-cache
  message pointing at the installer. **One change of behaviour:** when the generator cannot be made for the menu's
  settings (no cache, say), Planned() returns 0 so frames take the usual present (g_unavailable_settings), instead of
  their present thread's "real frames only"; a change of the network tries again.
- present.cpp: their five TRANSFORMERS_LSFG blocks (include, the Drain in RebuildSwapChain, LsfgTarget and
  PresentGeneratedLocked, the branch before the swap image's acquire, StageLsfgCall).
- plume: RenderTextureFlag::NO_COMPRESSION (deko3d only: a render target without hardware compression), theirs,
  used only by LSFG's picture; the first build failed without it.
- game menu: the open flag (set in Open, cleared in BeginClose), rows "Frame generation (LSFG)" (30 x2, 25 x2, 20 x2,
  Off; default Off) and "LSFG quality" (Performance, Quality), texts in the twelve languages (written here).
- CMakeLists: their lsfg_deko3d library block, TRANSFORMERS_LSFG=1.

Ryujinx (the everyday build): emu_lsfgoff (default, mode 0): 0 error lines, "[lsfg] mode 0", 52-60 fps as before.
emu_lsfgnocache (mode 1, no cache, their behaviour): the missing cache reported, but every frame through the present
thread at 1-58 fps with holds up to 1.9 s; hence the change above. emu_lsfgnocache2 (with it): the warning once, then
43-60 fps, 0 error lines. LSFG itself (with a cache) is not tested yet: that needs the user's own Lossless.dll.

The installer: lib/lsfg.js and wasm/lsfgprep-bundle.js (theirs), an optional "Add LSFG frame generation" step after
the DLC (app.js, index.html), the files passed through worker.js to buildPackage (lib/install.js: under
switch/transformers-nx/lsfg/Cache/), NOTICES and README. Open: the bundle's source is not in blacklight_reswitch (its
header names wasm-src/make-bundle.js; probably celosia-nx's): to be found and named before the installer is published.

### LSFG with the user's cache in Ryujinx (2026-12-11)

The user's Lossless.dll (E:\Ports\Xbox Recomp\transformers\lsfg, outside every repository) made into the cache by the
installer's own preparer run in Node (a scratch harness loading wasm/lsfgprep-bundle.js in a vm context: a web-only
Emscripten build, no Node or file access of its own; the DLL given to it in memory): Performance 26 shaders, 165,112
bytes, 7 s; Quality 26, 361,876 bytes, 31 s; written to that folder's Cache/ and copied to the emulated SD's
lsfg/Cache. Like game data: never committed or shared.

emu_lsfg25 (the everyday build, transformers_lsfg_mode 2 = 25 x2, Performance): 0 error lines; "[lsfg] ready 1280x720
performance flow 1/4 x2: 25 passes, 100 dispatches, 1.3 MiB own"; in play 26.8-27.5 real fps and 53.7-54.9 shown (one
generated frame each), 18.3 ms between images on average, worst 19-64 ms in the steady windows (loads: up to 553 ms).
The frame captures are the real picture (before the generator): the same scenes as without LSFG. The generated
frames' look, the GPU time and memory on the console are not known yet (Ryujinx's GPU is the PC's).

### Console run 22: LSFG 25 x2 on the console (2026-12-11, the user: "Yes, console run")

out/console_runs/console_run22: the everyday build 9ffdce10 (LSFG, no PGO or LTO), the card's toml with logging, the
profiles, banjo_show_fps, transformers_lsfg_mode 2 (25 x2), Performance; the cache from the user's DLL put in
sdmc:/switch/transformers-nx/lsfg/Cache (52 files, all matched; three needed a second put; left on the card, the
user's own). The user played the open world and opened the game menu twice. 0 error lines.
- "[lsfg] ready 1280x720 performance flow 1/4 x2: 25 passes, 100 dispatches, 1.3 MiB own": the generator ran.
- In play 23-27.6 real fps and 46-55 shown (one generated frame each); the menu's pauses and returns worked.
- Gameplay windows against run 20 a100 (the same build type, no LSFG, crowd 100): game 24.5 fps (10th percentile
  19.7) against 26.5 (18.3): the real rate held near 25 by the mode, the low end a little higher; render thread 18.7 ms
  against 17.8; Renut's GPU 21.5 ms against 19.9 (the generator's own queue is not in that figure); draws 2,680
  against 2,483 (another session).
- Pacing: 52.4 images a second shown (median); images later than 25 ms: 4 in a median 10 s, up to 215 in the worst
  window (a load).
- GPU memory: the region 568 MB, peak 567, 97 MB free at the end, against run 20's 516 MB, peak 514: LSFG's images
  grew it about 50 MB; it fitted.
The card has 1.1.0 (a7d85498) and c50659fa back, both matched (a first restore from the installer's release folder put
1.1.1 there by mistake; corrected).
**Decision (the user, 2026-12-11, after run 22: "Smoother, keep it"):** LSFG stays, off by default (the menu's
Frame generation row; the installer's optional Lossless.dll step). Before a release: PGO trained again on this code,
and the preparer bundle's source named in the installer's notices.

## PGO trained a fifth time, for LSFG (2026-12-11, the user: "Yes, retrain PGO")

- Instrumented: E:\trpgo\gen5 (the tree of 170a115e; as gen4's options): 88,430,844 bytes, sha256 8e301d68.... Ryujinx
  emu_pgogen5 (emu_sync_drawlog.toml): 0 error lines, LSFG mode 0; its stream moved to out/emu_sd_saved.
- Training: the user's console session with the card's toml c50659fa. pgo/banjo_pgo_5.stream (6,132,414 bytes, sha256
  bdb7b2c5..., matched the card's) merged into E:/trpgo/pgo-inplace5: 540 .gcda files (one more: lsfg_present.cpp's
  object and the library's), runs = 1; the largest arc count 8,756,578,722, so sum_max is held at 0xFFFFFFFF
  (pgo_summary.py's cap; the format's field is 32-bit): GCC's hot threshold a little lower than the exact one.
- Optimised: E:\trpgo\use5 (`-DBANJO_PGO_DIR_IN_PLACE=E:/trpgo/pgo-inplace5`): 65,685,756 bytes, sha256 ee6c9151...;
  0 errors, no profile mismatch. Ryujinx emu_pgouse5 (LSFG off): 0 error lines, 54-60 fps in the menus' and first
  level's windows; emu_pgouse5_lsfg (25 x2, the user's cache on the emulated SD): 0 error lines, 27 real and 54 shown.
- **The training's settings were not the shipped ones:** after the session the card's toml (ea9cb55f) had four keys the
  game menu wrote when it closed: transformers_crowd_density = 25, transformers_lsfg_mode = 3 (20 x2, with the cache
  from run 22 on the card), transformers_lsfg_performance = true, input_rumble = false. With logging off there is no
  log of when they changed. So part (or all) of the session ran with LSFG on and a quarter of the crowd, against the
  PGO rule (train with the settings the build ships with: crowd 100, LSFG off). The user decides: keep PGO 5 or train
  again. The card has 1.1.0 (a7d85498) back; its toml is left as the user's menu wrote it (their own choices).

### PGO trained again on the shipped settings: PGO 5 (2026-12-11, the user: "Retrain with defaults")

- The same instrumented build (gen5, 8e301d68...: the code has not changed since), the card's toml put back to the
  shipped c50659fa (crowd 100, LSFG off, rumble on). The user played without changing the menu; afterwards the card's
  toml was still c50659fa.
- pgo/banjo_pgo_6.stream (6,112,974 bytes, sha256 61c08882..., matched the card's). The first session's profile moved
  aside to E:/trpgo/pgo-inplace5_session1 (the streams write into the gen build's folder), the second merged into a
  fresh E:/trpgo/pgo-inplace5: 540 .gcda files, runs = 1, sum_max 2,884,779,543 (under the 32-bit cap this time; the
  first session's largest count, 8.8 billion, came from LSFG or the small crowd).
- Optimised: E:\trpgo\use6: 65,808,636 bytes, sha256 4c1e649b...; 0 errors, no profile mismatch. Copied to the
  repository's pgo-inplace/ as PGO 5.
- Ryujinx: emu_pgouse6 / emu_pgouse6b (LSFG off) and emu_pgouse6_lsfg (25 x2): 0 error lines each, "[lsfg] ready"
  with 25 x2. Their frame rates mean nothing: the user's own shader build (another tool) held the CPU at 100 % through
  all three (3-60 fps, render thread up to 64 ms a frame); the first Ryujinx also took a minute to exit, so the second
  run did not start until the retry. Speed is for the console run.
- The card has 1.1.0 (a7d85498) and the user's own toml (ea9cb55f, the menu's choices from the first session) back,
  both matched.

### Console run 23: the PGO 5 release (2026-12-11, the user: "Yes, console run")

out/console_runs/console_run23: E:\trpgo\use6 (4c1e649b..., the tree of 8ab45166 with PGO 5), run 21's toml (the shipped
settings with logging: crowd 100, LSFG off). The user played the open world about 5 minutes, then set Frame generation
to 25 x2 in the game menu and played on. 0 error lines.

| Gameplay windows (draws > 500 a frame) | run 23, LSFG off | run 21 (1.1.1, PGO 4) | run 23, LSFG 25 x2 |
|---|---|---|---|
| Windows | 43 | 43 | 24 |
| Game fps (mean) | **35.7** | 33.3 | 25.4 real (about 50 shown) |
| 10th percentile / lowest | **27.4 / 24.3** | 25.5 / 20.9 | 22.4 / 19.0 |
| Render thread | 10.7 ms | 11.2 ms | 11.6 ms |
| Renut's GPU a frame | 18.6 ms | 19.0 ms | 20.2 ms (the generator's queue not in it) |
| Draws a frame | 2,250 | 2,390 | 2,275 |

- LSFG off: about 7 % more frames than 1.1.1, the low end 2-3 fps higher (another session: 6 % fewer draws, so part
  of it is the route).
- LSFG on: "[lsfg] ready ... 25 x2" when switched in the menu, 19.8-27.5 real and 39.7-55.0 shown frames a second.
- GPU memory at the end: the region 564 MB, peak 531, 60 MB free.
The card has 1.1.0 (a7d85498) and the user's toml (ea9cb55f) back, both matched.

## 1.2.0 and the installer (2026-12-11, the user: "Yes, make 1.2.0")

**The NRO's version.** 1.2.0 (app/CMakeLists.txt VERSION). As before the trained build (use6, 4c1e649b) was not
relinked: nacptool and elf2nro on use6's renut.stripped.elf with the cover icon, in E:\trpgo\use6_v120. With 1.1.1 the
same steps give 4c1e649b byte for byte; the 1.2.0 NRO (6f399d7c..., 65,808,636 bytes) differs from it in two bytes
(the version). The PGO rule holds: trained on the shipped settings (PGO 5), measured on the console (run 23).

**The installer** (transformers-nx-installer): tools/make_release.py as for 1.1.1 with --nro
use6_v120\renut_1.2.0.nro --version 1.2.0: only the NRO and manifest.json changed (the shaders, variants, pipeline list,
shader_common.h and the toml as 1.1.1's). README: what 1.2.0 is.

Tests:
- test/full_node.mjs (game, Title Update 1, Unlocks Pack, --reference): 61 shaders, 1,467 variants; the reference files
  1.1.0's (deko3d_glsl.bin 5cf01b93, deko3d_shaders.bin bc2ef755), so a player of 1.1.x keeps the shader files.
- test/check_zip.py with the extracted update: OK (1,630 files, TRANS.DAT's 7,555 blocks). The zip deleted.
- test/check_release.py: the release files the manifest names.
- **The page's LSFG step**, in the browser pane on the local server (127.0.0.1:8195): lib/lsfg.js's prepareLsfg with the
  user's Lossless.dll (a copy put in the served folder for the test, untracked, deleted after): both modes, 52 files in
  70 s (the pane hidden), every file equal to the cache made by the bundle in Node, the one run 22 and 23 used on the
  console. The page numbers it step 4. Not tested: a whole package with the DLL through the page's buttons (the file
  picker is the user's); buildPackage only writes the files prepareLsfg returns.

Found in passing: release/LICENSES.txt is still the installer template's (titled KATAMARI-NX, naming katamari-nx.nro).
The installer does not put it in any package (the manifest does not name it; nothing reads it), so the players' SD
folders never had it; it sits in the release folder of the repository and the page's site. Not changed in 1.2.0.

Not done: the user's install from the page, the pushes.

**Fixed (the user, 2026-12-11: "Yes, fix it"):** the installer's release/LICENSES.txt is now transformers-nx's: its
header, the GPL section's list, the source links (reNut's adaptation, uam's patches, the LGPL relink) and the
game-data paragraph (with lsfg/), plus Ridge Racer 6 Recomp's BSD text. The port's THIRD_PARTY_NOTICES.md had the same
template leftovers, fixed too: the copyright line (the base's code ChanseyIsTheBest's, this port's Iqbalriz's), the
installer named as transformers-nx-installer, and the trademark line (Transformers: Hasbro and Activision; the Switch
icon). app/icon/app.ico (the PC build's icon, the base's) is not described there and was not checked.
docs/building.md keeps the base's Katamari examples, as it says itself. kanelynch-nx and its installer have the
same leftovers (not changed here).

## The base's ports 663-732: a first study (2026-12-11, the user: "ultimate base has new commits again, can we pull it
again and see what can we salvage")

renut-ultimate\base pulled (fast-forward, the user's word): 4e6a2970 (port 662) to a1c2aec3 (port 732), 9 commits,
272 files, about 31,000 lines. Read from docs/changelog.md and docs/ultimate-fixes.md; nothing merged yet.

**Where this port spends its time** (run 21's rex_profile.log, 33 open-world windows at 25-45 fps): the game's main
thread 98.2 % of a core, the render thread 38.6 %, another game thread 16.7 %, the stage 7.5 %; CPU total 170 % of
400 %. Run 23: GPU 18.6 ms a frame at 35.7 fps (28 ms frames). So the open world is held by the main thread, not
the GPU or the render thread: the ports that make the game's code or the main thread's Direct3D calls cheaper are the
ones that can raise the frame rate here.

By value for this port:
- **Ports 663-669, 709, 716, game-code batch 1** (the generator and post-codegen: liveness, machine copies, store cards,
  indirect-call promotions, memcpy inlining). On Katamari after 709: the main thread 3-5 % less a frame, the game's job
  thread 4-8 % less, fps +2-3 %. Needs this port's own data (the prompts' steps: a counted PC run, the promotions list,
  lists from a console PGO run). The largest change: all generated code again.
- **Ports 710-714, pgr4-nx hand-off 5** (the Direct3D setters and draw path on the game's thread, the stage on core 3):
  PGR4's main-thread host code 11.2 to about 7.5 ms a frame. Exact, on by default.
- **Ports 704-708** (render thread round 4): exact; the render thread is not this port's limit.
- **Port 715**: the SDK's developer windows (L+R and the D-pad) and L+R+ZL's A/B lap off by default. In this port both
  are **on** today (input_lr_dpad_menus, input_lr_zl_ab_lap true in sdk/src/input/switch/switch_input_driver.cpp): a
  player can open them. Worth taking whatever else is decided.
- **Ports 717-722 (FNV-NX)**: dynamic resolution restarting after a mode change (this port has the menu rows), one
  barrier before a resolve's mip copies, STFS read guards (the DLC is STFS), no swap chain rebuild on a window notice,
  the keyboard applet pause. **724-727 (ReXGlue v0.14.0)**: kernel fixes, on.
- **Ports 728-731**: FXAA and FSR 1 (picture options, off), uam's half precision (only the new shaders reach it), a
  multisampled resolve into a cube face, LSFG (renut_lsfg_*), the frame cap in steps of 5. **732**: LSFG's cache read
  from sdmc:/config/lsfg first, shared with other ports and emulators; the base's installer writes it there.
- 670-689 (blacklight's base changes) and 690-703 (Street12-NX): mostly off by default or for other games' faults.
- Shaders: XenosRecomp's only change (684, precise positions) is off; uam's patch 15 only for dk_h2op. The game's
  shader files should stay 1.1.0's (to be confirmed by the installer test after a merge).

**LSFG overlaps:** the base's 731 is pgr4-nx's form of the same blacklight code, with differences: keys renut_lsfg_*
(this port: transformers_lsfg_*), the mode as 1 or 2 generated frames with the frame cap (generation only at a cap of
40 or more, or none) instead of this port's 30 / 25 / 20 x2, the shared folder (732), and **no fallback** when the
cache is missing (its Planned() still plans generation after "[lsfg] unavailable"; this port's g_unavailable_settings
fix of 267e43dd is not in it: a hand-off item for the base). A merge would take the base's, keep this port's fallback,
and choose the menu's form.

## The base's ports 663-733 merged (branch ultimate-732, 2026-12-11, the user: "Merge all on a branch")

The base's commits came from GitHub (the local clone in renut-ultimate\base is partial and could not serve its objects
to a fetch); the base had port 733 by then (LSFG's shared cache under sdmc:/config/lsfg/Cache/Deko3D). master stays at
4340fae2 (1.2.0 and its notes); the merge is 8065b2d9 on ultimate-732, its resolutions in its message: the base's LSFG
(renut_lsfg_*, the shared folder) with this port's no-cache fallback, the base's frame cap in steps of 5 (this port's
default 60), the base's AA / upscale rows with "Off" as their reset default (as this port ships), this port's game lists.

Defaults (a script over every REXCVAR_DEFINE, master against the merge): changed only input_lr_dpad_menus and
input_lr_zl_ab_lap (now false: port 715), renut_capture_give_readonly (true, port 706) and renut_memo_set_second_lines
(false, port 708). New keys: every one that could change the picture is off or empty (renut_aa_* empty follow this
port's SMAA keys, false; FSR only by the upscale row; LSFG mode 0). The player's toml key transformers_lsfg_mode is
gone: renut_lsfg_mode now (the user's card toml has the old key; the menu writes the new one).

Builds:
- PC (tools/build_pc.bat; the generator rebuilt, codegen and post_codegen.py in full by the build itself): 0 errors,
  53 min. post_codegen: 161 machine copies in 12 shards, store-card runs across members (1,525 member calls continue
  their caller's run), 82 calls without the r1 reload, 0 headers over the 24,000-line cap, 84 promotions (this port's
  list); idea 113 had no out/hot_insns.json yet (the counted run, next).
- tools/switch_shaders.ps1: 267 compiled, 0 failed.
- Switch (tools/build_switch.bat): the first try failed at the new FSR host shaders ("no function dk_h2op"): the PC uam
  in out/deko3d_tools/uam-build was a copy of kanelynch-nx's of 2026-12-05 (its uam patches 1-12). Built from this tree
  with devkitPro's MSYS2 gcc (out/deko3d_tools/uam-msys732; the old binary kept as out/deko3d_tools/uam_before732.exe).
  Port 683 made uam's CMake skip `_GNU_SOURCE HAVE_POSIX_MEMALIGN` for an MSYS system, which is right for clang64 but
  not for MSYS's own gcc (strdup undeclared, os_memory_aligned.h missing): given as CMAKE_C_FLAGS / CMAKE_CXX_FLAGS
  instead (a hand-off item for the base). Then 0 errors, 47 min: e1fe6a07..., 57,977,084 bytes.
- Host shaders, old uam against new: 100 the same, 2 changed by their sources (rectangle_list*), 6 by single bits
  (point_sprite*, present_lut_cs, stream_convert_cs, target_readback_cs, ui_depth_upscale_ps): the FMZ bits of uam patch
  14 (port 612), which the old copied uam did not have. So since the 662 merge this port's host shaders were built
  without patch 14; now as the base means them. The game's shaders are compiled by the NRO's own uam (built from the
  tree) and the installer's wasm uam (tag uam110-sw8-bnx7, accepted on the console in runs 21-23): not affected.

Ryujinx (e1fe6a07, while the user's Ounce2NX shader build held the CPU at 100%: 5-7 fps, so no timing): emu_m732
(emu_drawlog.toml) and emu_m732_lsfg (emu_lsfg25.toml with the key renamed renut_lsfg_mode): 0 error lines each,
instruction forms self-check 45,144 of 45,144, "[lsfg] ready 1280x720 performance ... 25 passes" from the port's own
lsfg/Cache/Performance (the base's shared sdmc:/config/lsfg folder is not on the emulator card: the fallback works).
At that speed both reached the legal screen in 470 s, not gameplay. Still to do on this branch: gameplay in Ryujinx
with the CPU free, the counted PC run and indirect census for batch 1's per-game lists, the PC verify and poison runs.

### Game-code batch 1's per-game data on ultimate-732 (2026-12-13, the user: "Run them now")

- **Counted run + indirect census** (`count732`, PC, 900 s, the census script into the first level; 0 errors, gameplay
  at 60 fps): app/out/pc/logs/hot_counts.txt and out/indirect_m732.txt (1,012 sites). The census path must have no
  space: `--banjo_diag_indirect_census=E:/Ports/Xbox Recomp/...` was split at the space and the table went to a file
  named E:/Ports/Xbox (moved into out/).
- **Lists:** indirect_promotions.py --merge: 84 old sites, 8 targets added, 5 new (89; 19 with two or three targets);
  indirect_no_cache.py: 8 polymorphic sites (app/indirect_no_cache.txt); pgo_hot_edges.py over PGO 5's pgo-inplace/:
  1,241 edges to 139 leaves; hot_layout.py --make-list-pgo: 2,265 functions; switch_hot_bulk.py --pgo --merge: 274
  functions added (164 to 438 entries).
- **switch_hot_bulk.py on a finished tree stops** ("a leaf-local form this tool does not know"): the card passes write
  `{ REX_LEAF_STORE(...); { REX_CARD_FLUSH_G(); return; } }` returns, which localize_native.unleaf_numbered does not
  take apart (in post_codegen the copies are made before those passes, so post_codegen itself is fine). Run it on a
  fresh code generation (tools/codegen.ps1 first), then post_codegen. A hand-off item for the base.
- **Counted again** after the copies changed (`count732b`, as the base's prompt says): hot_insns 435 copies, 1,171
  functions entered; idea 113 404 registers left in ctx in 65 functions, idea 117 293 functions.
- **Verify** (`verify_m732`, `verify_m732b`, tools/run_pc_verify.ps1, 900 s each): 17 copies differed, the same
  register at the return with the same values in both runs (r0, r4, r6, f9, f10; r4 often the original's plus 0x38, r0
  the original's link-register value against 0): 11 among the 274 new entries and 6 old ones that verify_bulk2 had
  passed before the merge (820C9AC0, 820C9C58, 82294788, 822BB5D8, 822BDBA0, 822F48A8), so batch 1's copy rules
  changed them. The pattern looks like the base's leaf-local scratch case (game-code-ideas.md, passes 4-5: a value the
  generator keeps in a leaf-local, compared only because the callers' liveness is conservative), but no proof was
  made here that no caller reads them, so the 17 are `# out:` lines in localized_bulk.txt, not excused. 418 copies.
- **Verify again** (`verify_m732c`): **0 differences**, 412 of 418 copies reached, 595.1 M calls compared; the
  generated-code self-checks (891 M read-only constants, 17.5 M promoted indirect calls) 0 differences.
- **Poison** (`poison_m732`, banjo_hot_poison_dead, 900 s): played into the first level at 60 fps, the picture right,
  no crash or NaN. Two reports at a root's exit, r4 of sub_82210FA0 and XER of sub_822AD7F0: both roots passed
  verify_m732c with poison off, which is the base's pass-4 case (the original calls a member's hooked copy, which
  poisons the dead register at its return; the copy inlines it and poisons nothing). Kept.
- tools/tests/localize_inlined_cap_test.py: OK (0 headers over the cap).
- **Switch** (tools/build_switch.bat with the lists): 0 errors; 61,815,036 bytes (57,977,084 with 161 copies: +3.8 MB
  for the 418). Ryujinx `emu_m732b` (600 s, LSFG off): 0 errors, gameplay (Optimus on the Decepticon level), the
  self-check 45,144 of 45,144.
- **The merge lost a line of this port's:** `FlushHeldStripsIfAnyLocked()` at the top of PresentLocked
  (transformers_renut_tiled_strips, run 12). The merge took the base's present.cpp on the belief that this port's side
  held only LSFG there. Found by `emu_m732b_lsfg` (LSFG 25x2): every capture black from the start (LSFG-off captures were
  right), the frame read before its held strip resolves were made. Put back (present.cpp); `emu_m732c_lsfg` (300 s):
  captures as the LSFG-off run's, gameplay, 26.6 real / 53.3 shown fps, 0 errors; `emu_m732c` (LSFG off, 300 s): 0 errors,
  the same captures. NRO 1c7d3277. A check over every file of the merge (each line this port added since 4e6a2970,
  looked for in the merged file) found nothing else lost: the rest is the LSFG this port replaced with the base's, and
  port 698's limiter (off by default, as before).
- Not done: a console run, a PGO retrain on this tree (the copies changed: PGO 5's profile no longer matches it all),
  the installer for the base's shared LSFG folder.

## The base's ports 734-757 merged (ultimate-732, 2026-12-13, the user: "pull again and merge then check it")

The base from 1b8b23c8 to c6a1beaa (241 files): ds2-nx's audio hooks and region key (off), natives until 10 % of the
limiting thread in the prompts, LLVM BOLT for Switch NROs (off), the exception entry next to crt0, Project G.E.C.K.'s and
blacklight_reswitch 1.2.1's fixes (frame caps that do not divide 60 run by the limiter's timer; LSFG's 25 x2 / 20 x2
paced by the game's limiter; LSFG off on compressed swap images; room for LSFG's compute jobs), natives/ (every port's
hand natives, reference code, not built), game-code batch 3 and the memory predictor (merge 426ac890, its resolutions
in its message). Neither uam nor the code generator changed; the DKSH cache tag is the same (uam110-sw8-bnx7), so the
console's and the installer's caches stay good.

- Katamari's data came in again: app/src/cpu/hot/prefetch_ahead.txt (48 rules) and silent_stores.txt (11 stores), by
  Katamari's guest addresses: emptied until this game's own censuses (docs/memory-predictor.md).
- Defaults: banjo_renut_heap_walk_every 10 to 0 (port 744); new keys that could change the picture are off or empty;
  display_sync_timed_caps and renut_lsfg_low_latency on (fixes); ssasr_present_uncompressed is true by default, so
  port 750's condition for LSFG holds.
- Nothing of this port's lost (each line this branch added over the base at 733, looked for in the merged files).
- PC: codegen and post_codegen (batch 3; 0 prefetch rules, 0 silent stores; 418 copies; the cap test OK), build 0
  errors. `verify_m757`: 0 differences, 412 of 418 copies, 588.4 M calls; self-checks 0 differences. `poison_m757`:
  plays into the first level at 60 fps, the same two root-exit reports as before (sub_822AD7F0 XER, sub_82210FA0 r4).
- **Ryujinx stopped 35 s in** (`emu_m757`, `emu_m757_lsfg`: "Invalid memory access at 0x625A00000", PC in
  RexSpecLoadSelfTest): batch 3's start-up self-test (banjo_renut_tuning.cpp BanjoTlbTestTick) makes a load where
  nothing is mapped on purpose and counts on the SDK's exception handler to give 0; Ryujinx does not hand that fault to
  the program. It only matters to the predictor's look-aheads, and with no rules there are none: the test now returns
  without the read when the rex_spec_load table holds only its own entry (sdk/src/core/exception_handler_switch.cpp),
  and the log says so. A hand-off item for the base (any port with rules still stops in Ryujinx at the first frame).
- Switch (60,389,628 bytes, e0d76557...): `emu_m757b` (600 s, LSFG off) 0 errors, gameplay, the captures as before;
  `emu_m757b_lsfg` (300 s, 25 x2) 0 errors, gameplay, 25.0 real / 49.9 shown fps (port 742's pacing holds the game at
  exactly 25).

## The base's ports 758-766 merged (ultimate-732, 2026-12-14, the user: "pull again latest ultimate base")

The base from c6a1beaa to 225f7fa4 (merge 93bb2f20, no conflicts): NFSMW-NX's improvements (ports 758-763:
the fourth core shared, off; faster kernel waits and semaphores, the overlay's own thread, off), the memory predictor's
self-test key, game-code batch 4 (the runtime's busy variables on cache lines of their own, RENUT_HOT_DATA, on).
app/config/hot_data.txt is the base's list of the runtime's own variables, not a game's, so it is kept as it came.

- Defaults: renut_handover_min_texels 4096 to 4097; kernel_wait_fast, thread_semaphore_fast,
  renut_fallback_groups_compared, renut_interval_memo_gate and renut_prefetch_selftest on; renut_marks_learn_most 16;
  switch_overlay_own_thread off. Port 758's shared fourth core (`switch_thread_cores = "NAME=0xF@3"`,
  `switch_overlay_own_thread = true`) is a candidate for this game's limiting main thread, but the base says its form
  has not run on a console: a console A/B, at the user's word.
- Nothing of this port's lost. The code generator did not change.
- **The Switch link failed** ("cannot open linker script file E:/Ports/Xbox"): RENUT_HOT_DATA writes the build folder's
  absolute path into switch.specs after -T, and GCC splits a specs line at spaces. app/CMakeLists.txt now writes the
  script's bare name when the folder has a space (the link runs in the build folder); a folder without one keeps the
  base's form. (A first try lost the -T match: an `if(MATCHES)` sets CMAKE_MATCH_0 again; the match is now kept first.)
  A hand-off item for the base: RENUT_PIN_HOT_CODE's and RENUT_SWITCH_BOLT's `-T [^ ]*` patterns have the same limit.

## The memory predictor for this game (2026-12-14, the user: the dev's note on docs/memory-predictor.md)

Done as docs/memory-predictor.md says, on the 758-766 tree.

- **Recording** (`census_m766`, app/out/pc_census, -DRENUT_MISS_CENSUS=ON, `--banjo_cpu_enhancements=false`, the census
  input script): 50 min at 11-20 fps, three recordings of 453 MB each in the open world (Bumblebee's town, at 25, 37 and
  49 min). The census build runs codegen and post_codegen itself, so the GEN copy was taken from that build's tree.
  The recordings were deleted afterwards (game data's rule); the sites and silent-store tables stay in that folder.
- **What there is to win** (`miss_left`, recordings 1 and 2): the main thread 1.68e8 cycles, 21 % of them waiting for
  loads; the second thread 1 %. The top load, sub_822F5BD8 lbz r11,1(r4), is 14 % of the wait.
- **Silent stores:** 45 (sub_822F18F0's stores lead, 94-100 % of them change nothing); 142 stores made conditional.
- **Rules** (`prefetch_tune --earlier 250`): 47 lines on 32 loads. On the recording the search did not see: **11.6 %
  of the main thread's cycles gone** (waiting 23 % to 11 %), 19 % more lines from memory, which the other threads pay
  for. The first search stopped at writing its result (`--out` named the folder, not the file); its rules were taken
  again with `--start`, and two more rounds added 4. 822F4C28 (lwz r31,4(r31), worth 0.18 % in the model) is not
  taken by prefetch_ahead.py (its load writes its own base), so 31 loads have rules: a hand-off item, the search
  should not offer what the writer refuses.
- **Verify** `verify_pf1`: one difference, sub_822D50C8 r6 at the return (copy 0, original 0x8286b500). Without rules
  its copy's skip mask was 0x18F8 (r6, r7, r12 dead at the return); with them 0x838. A rule moved earlier reads one of
  those registers before the guest writes it, so reg_liveness counts them live: 22,122 fewer dead general-register
  sites in all (296,259 against 318,381). The value only feeds a prefetch address, but it is a register difference, so
  the copy is kept out (`# out:` in localized_bulk.txt; 417 copies). `verify_pf2`: 0 differences, 411 of 417 copies,
  576.6 M calls; self-checks 0 differences. `poison_pf2`: 60 fps, the same two root-exit reports as before.
- **Switch:** the NRO with the rules, app/out/switch/renut.nro (57,534,716 bytes, e21d7ced...), and one without them
  for the emulator, app/out/switch-pfoff (-DRENUT_PREFETCH_AHEAD=OFF, 57,514,236 bytes): Ryujinx ends a program at the
  first guess that fails. `emu_pf2` (600 s, LSFG off) 0 errors, gameplay, 37-42 fps, black captures at level loads only
  (as `emu_m757b`); `emu_pf2_lsfg` (300 s) 0 errors, 25.0 real / 50.0 shown fps.
- **Not known yet:** what the rules do on the console. The model counts waits, not time; the base's Katamari won 21 %,
  PGR4 5 %. The console decides (docs/memory-predictor.md: each thread's CPU time over a whole scene, two runs per
  build, with and without the rules), at the user's word.

## The base's ports 767-905 merged, and fixes from five other ports (ultimate-732, 2026-12-17, the user: "Bundle, no diet", then "you can continue or you can pull new ultimate base first then continue")

The user asked for one test bundle with what the other ports had that this one could use, so the console tests cover
all of it at once. The base was pulled first (225f7fa4 to 8f48c3d5, ports 767-905) and merged; the bundle is a second
commit on top. The register diet (lswtcs-nx's) is left out, as the user chose.

**The merge's conflicts and decisions:**
- pgo-inplace/ keeps this port's profile; the base's 95 Katamari profile files there are not taken.
- app/src/cpu/hot/prefetch_ahead.txt keeps this port's 47 rules.
- app/CMakeLists.txt: the base's port 825 (RENUT_HOT_LD_BY_NAME, the linker script by name when the build folder has a
  space) with this port's fix kept: the `-T` match is saved before the `MATCHES " "` test, which sets CMAKE_MATCH_0
  again. The base's form has that bug (a hand-off item). AUTHOR and VERSION stay this port's.
- banjo_renut_deko3d.cpp: the DKSH cache's name takes the base's second flags word (port 794; `_x<n>` when not 0).
  On this build it is 0, so the cache file is still deko3d_shaders.bin.
- draw.cpp ResolveTargetsLocked: this port's tiled strips first, then the base's pgr3 cube block.
- tools/switch_shaders.ps1: this PC's Python in Program Files as well as C:\Python314.
- The base's port 800 (banjo_hot_opt.inc, Katamari's 267 -O2 roots) and port 798 (prefetch_ab.txt, Katamari's
  groups): their lists are emptied here, as they are guest addresses of another game. This game has no lists of its
  own yet.
- **The base's port 796 (renut_resolve_clears_held) is off for this game** (app/transformers_switch_defaults.toml).
  With it on, each strip's clear was held and pushed by itself, so this port's tiled strips saw a clear between the
  strips and joined none: `verify_m905` 92,881 strips held, 0 whole resolves (`verify_pf2`, before the merge: 29,208).
  Port 796 joined none of them either ("0 joined to the one before"). With it off (`verify_m905b`,
  `--renut_resolve_clears_held=false`) 20,238 whole resolves. Both forms give the same pixels; ours measured -1.0 ms
  of GPU on the console (run 12). The PC build has no fixed toml, so PC runs need the key on the command line.

**The bundle (from the survey of watchdogs-nx, gtav-nx, TCRSVx360, lswtcs-nx and TCRSV2x360):**
- tools/inline_save_rest.py (watchdogs-nx d27cbe6d): the save and restore stubs (`__savegprlr_N` and the others)
  made always-inline functions in app/generated/rex_save_rest_inl.h, included at the end of the PCH; post_codegen's
  last step, and its first with `--restore`. 236 stubs, 15,894 call sites in 107 files. RENUT_INLINE_SAVE_REST=0
  turns it off; -DREX_INLINE_SAVE_REST_OFF compiles the calls as calls.
- The controller's grace time (gtav-nx 31c3a9a3, sdk/src/input/switch/switch_input_driver.cpp): a controller gone
  for less than the grace time reports a neutral pad, not the last buttons and sticks held.
- ObDereferenceObject (gtav-nx 45de3d7b, xboxkrnl_ob.cpp and xobject.cpp): an object made by XObject::CreateNative
  (a file, a module, an enumerator) is found by the handle CreateNative now writes into its object header. Before,
  only objects with a dispatch header were found, so these were never let go. The object is taken only when its
  native pointer is the one given.
- The game's compare-and-swap ordered (gtav-nx's fix for its hang by the pier): `blur_guest_cas_relaxed = false`
  and `banjo_cpu_guest_cas_no_barrier = false` in the fixed toml. This game's code has the same lock-free pattern
  (52 lwarx and 119 mtmsrd lines). No hang was seen here, so this is the safe form, at the cost of a barrier on each
  interlocked operation. Its cost is for the console to measure.

**Looked at and left out:**
- watchdogs-nx's shader optimiser passes: the hoisted-scale vec2s (6382280f) and vfetch_switch (beb85601) changed 0
  of this game's 267 shaders. vfetch_addr is not exact (32-bit wrap). pre_cleanup is not exact (the precedence of
  `_5 && _5 == x`). Its vfetch extension needs a run-time constant (1410). The base already has its x16 clobber,
  fetchconv and pwl_exact fixes (ports 860-863).
- watchdogs-nx's host textures freed with the guest's memory (34bab1f2): the base already drops freed ranges, the
  port's callback looks wrong (parent_base_address), and this game's logs show no memory pressure.
- gtav-nx's XEnumerate result (040d429c): saves and DLC work here; no gain, some risk. Its XamTaskSchedule handle
  release conflicts with the base's port 725. Its XAM marketplace and XamGetLanguage changes: this game does not
  import them.
- For the console test's toml, not built in: the base's port 758 (a shared fourth core), switch_yield_spin=16, and
  the memory predictor on and off.

**Rebuilt:** codegen (108 files written) and post_codegen by hand: the build's own codegen step does not run again
when only the generator changed, as codegen.d does not list rexglue.exe (a hand-off item). post_codegen: 31 rules,
45 stores marked, 142 stores made conditional, the save and restore stubs inlined. The host uam was built again for
the base's uam patches 16-18 (out/deko3d_tools/uam-msys732: `ninja uam.exe`, as the default target builds only the
library; copied to uam-build; the old one kept as out/deko3d_tools/uam_before905.exe). tools/switch_shaders.ps1:
267 shaders, 267 compiled, 0 failed (vs 101, ps 166). The merged optimiser changes 241 of the 267, so a release needs
the new GLSL package, DKSH cache and the installer's py/ again.

**Checks:**
- `verify_m905` (900 s, port 796 on): every self-check and the native copies 0 differences (410 of 417 reached,
  581.8 M calls); 0 errors.
- `verify_m905b` (900 s, port 796 off): 0 differences (408 of 417, 500.6 M calls); 20,238 whole resolves; 0 errors.
- `poison_m905` (900 s): the same two reports as `poison_pf2` (sub_822AD7F0 xer, sub_82210FA0 r4), nothing new.
- Switch: app/out/switch/renut.nro (60,340,476 bytes, 0d959337...) and app/out/switch-pfoff (60,311,804 bytes,
  9aa002af...), 0 errors.
- Ryujinx (switch-pfoff): `emu_m905_stall` (180 s) 59-60 fps in gameplay, sound, 15,027 whole resolves, 0 errors;
  `emu_m905_cold` (240 s, the DKSH cache emptied first) 55-57 fps, 0 errors; `emu_m905_lsfg` (300 s) 0 errors,
  25.0 real / 50.0 shown fps.
- **One hang, not seen again.** `emu_m905`, the first run of the new NRO (an empty DKSH cache, the old build's
  pipeline list, the stall watch off), stopped about one second after the first movie opened: no game frame, no
  sound, black captures for the whole 600 s. Ryujinx's log has no error. 25 runs after it did not hang: 3 long ones,
  13 short ones with the stall watch on and 10 with it off, including one with the DKSH cache emptied again. Its
  cause was found and fixed on 2026-12-18: see "The movie-start hang: found and fixed" below.

Not done: the console A/B, the PGO profile trained again, the installer's sync, pushes. All at the user's word.

## Natives from the natives library (ultimate-732, 2026-12-17, the user: "Wire the natives")

tools/natives_find.py on this game's image found 413 functions whose instruction words match a native of the
library (natives/, masked addresses): 255 of them XAudio2 / XMA, 77 XAudio, 66 C runtime. The XAudio2 matches are cold
glue. The XAudio2 thread's hot code is sub_82562068 (princeton_digital::stereo_room_t<float>::process, the reverb:
58.7 % of that thread on the PC profile out/pc_runs/pcprof1). It matches nothing: its compile differs from PGR4's
8290FFA8 (a 17888-byte frame against 17872). PGR4's reverb native (natives/pgr4/pgr4_hand_reverb.h) would have to be
adapted by hand, about 1,500 lines of exact DSP, for about 1.5 % of a core here. Not done.

Wired (app/src/cpu/hot/hand.txt, localized.txt, banjo_hand_natives.h), the hot ones of the matches:

- sub_82343EF0, the C runtime memcpy (505 console samples, our hottest function): Katamari's 827E6F50 words, so
  the base's n_82C111C0 under banjo_hand_memcpy, as Katamari did.
- sub_82343E50, memset (87 samples): Katamari's 827E7A40 words, so n_82C116F0 under banjo_hand_memset.
- sub_82343D90, memmove (PGO: 1.08 % of the arcs): Bangai-O's 82424250 words, its native copied as n_82424250
  (signed dst < src goes to memcpy's native, the rest runs the generated copy).

localized.txt needs a line for each: the bulk list leaves a hand.txt function out, so without one the native runs
only inside its callers' copies (localize_native.py warns).

Tried and taken out: sub_8235EF30 and sub_8235F038, Direct3D's vertex and pixel float-constant writers (90 and 49
samples), Hexic 2's 9211A0A0 / 9211A1A8 words. verify_nat1 found 11 differences: these two and nine of their callers'
copies, all in the 28 bytes below r1. The originals' first call (bl 0x82343c7c) saves r29-r31 and the link word
there. Hexic 2's native writes neither, and the values are the caller's locals, which the native cannot know.
Their bulk copies stay.

Checks:

- PC verify verify_nat2 (900 s, port 796 off as on the Switch): 0 differences, 0 errors, memcpy and memset natives
  ON. Loading took 37 captures against 24-28 before: every memcpy call is compared in a verify run. Without the
  compare (poison_nat2) loading took 2 captures, the same as poison_m905.
- Poison poison_nat2: one of the two known reports (sub_822AD7F0 xer).
- Switch builds: 0 errors; renut.nro 60,528,892 bytes, switch-pfoff 60,504,316.
- Ryujinx emu_nat2 (600 s, stall watch on): 0 errors, natives ON, the right picture in gameplay. Gameplay ran at
  13-37 fps, with the render thread at 26-74 ms a frame, against 30-57 fps in emu_pf2 / emu_m757b. The PC was busy
  with the user's other work (WSL's VM at about 3 cores afterwards), and the natives run on guest threads, not the
  render thread. That timing says nothing. The bundle's own runs (emu_m905_*) never reached gameplay, so a
  gameplay timing of the merge with the PC idle is still missing.

## The console test build of ultimate-732 (2026-12-18, the user: "make the console test build")

Made as console_sync662's was, in out/console_runs/console_test905 (not tracked; nothing on the card yet):

- **renut.nro**: app/out/switch-release (release shaders, no PGO, no LTO; the predictor's rules on, as the
  everyday switch build). Rebuilt on the tree of d03747e6, with the movie-start hang's fix: 59,754,748 bytes, sha256
  d5b6adb7.... (The first build, on 70df38a7, without the fix: 59,750,652 bytes, a33d3aef....) The shader files first:
  tools/renut_release_shaders.py on switch_shaders.ps1's 2026-12-17 output (267 shaders). PGO 5's profile does not
  match this tree, so compare it with the no-PGO console runs (sync662, run 12), not with 1.2.0.
- **sync905/** for the card's sdmc:/switch/transformers-nx/sync905 (game data: the card only, never shared):
  - deko3d_glsl.bin, 395,760 bytes (6fa0de15), the 267 shaders;
  - deko3d_shaders.bin, 1,491,672 bytes, and its .idx, the DKSH cache from two Ryujinx runs. The cache file is named by
    uam's flags and tagged by the compiler, so the pfoff NRO's runs fill it for the release NRO (Ryujinx cannot run
    the predictor's rules);
  - pipeline_list.bin, 1,173,490 bytes: the installer's release list (828,598) with what the two runs added.
- **toml_a.toml**: run 23's toml (the shipped settings with logging) plus `transformers_deko3d_files_folder =
  "sync905"` and `renut_pipeline_list = "sync905/pipeline_list.bin"`, so the player's files beside the NRO are not
  touched. **toml_b.toml**: the same plus `switch_yield_spin = 16` and `kernel_handle_lookup_striped = true` (PGR4's
  release setting). Left out: port 758's fourth core (`switch_thread_cores` needs the heavy thread's name, and this
  game is GPU-bound on the console: run 23, GPU 17.7 ms against the render thread's 10.7). The predictor off would need
  a release-shader NRO built without the rules (-DRENUT_PREFETCH_AHEAD=OFF): not made.

Ryujinx (switch-pfoff, emu_sync905.toml: emu_m905_stall.toml with the two folder keys):
- emu_sync905: the cache started empty. **It hung at the first movie**, as emu_m905 did (below).
- emu_sync905b: 0 errors, the menus at 58-60 fps, gameplay at 24-49 fps (emu_pf2's range: the PC was idle this time;
  emu_nat2's 13-37 was the PC's load). The cache from 103 variants to 1.49 MB, the compiles over by the first minutes
  of gameplay.
- The emulated SD's sync905 folder was moved into the test folder; the files beside the NRO there are unchanged
  (deko3d_shaders.bin 3d1fc7cf, pipeline_list.bin 8dc869f8).

**The hang at the first movie** (emu_sync905's stall dumps, named with tools/switch-cpu-profile.py): 6 game frames,
then none. The XDK movie player's loop (sub_82592C08, on main) waits on its event E3 (0xf80000f0, vtable slot 176,
guest LR 0x82593120); the video decoder thread XT@82591878 waits on E1 (LR 0x82592304) for main. Not the merge:
emu_pgouse6b (2026-12-11, the PGO 5 build that became 1.2.0) hung the same way, unnoticed then. 3 of the 92 Ryujinx
runs that opened a movie hung (pgouse6b, m905, sync905), each with heavy shader compiles at the time. The first
reading of it here, "a wake-up lost between a check and a wait", was wrong (E0-E3 are auto-reset: nothing is lost);
the cause and the fix are in the next section.

## The movie-start hang: found and fixed (2026-12-18)

**Reproduced** in Ryujinx with an empty DKSH cache (a fresh `hangtest` files folder with the installer's
pipeline_list.bin, out/emu_tomls/emu_hangtest.toml): 7 of 8 runs hung at the first movie. Floating the compile
threads (`sasrt_compile_threads_core = -1`) did not help (1 of 2 hung).

**What the player does.** CMoviePlayer (vtable 0x820870c8; init sub_82592420) has four threads: audio decoder
XT@82591848 (sub_82591E28), video decoder XT@82591878 (sub_82592110), audio feeder XT@825918A8 (sub_82593870) and an
end-of-movie thread XT@825918D8. Each suspends itself (sub_821F5488) when its stream ends. The control loop
(sub_82592C08, on main) takes each decoded frame and hands it to the video renderer (vtable 0x820866C8, slot 80
sub_82585270). The renderer copies the frame into one of three texture sets, draws it, and inserts a GPU callback
(D3DDevice_InsertCallback, 0x825838E8 → slot 92 sub_82584F20) that gives the set back. With all three in flight it
answers E_PENDING (0x8000000A) and changes nothing. On E_PENDING the loop waits on E3 and asks again. **Only the video
decoder sets E3** (after each frame, LR 0x825922CC); the GPU callback does not. The decoder decodes ahead to a
threshold, then waits on E1 for the loop.

**The hang.** With a cold shader cache Renut's render thread blocks on compiles for seconds. It reached the three
frames' callbacks only after the decoder had decoded ahead and gone idle. Logged in emu_hangfix17: the loop's last
wait at 17.398 s, the callbacks run at 17.453, 17.501 and 17.533 s, then no E3 for ever. The audio played to the end
(its threads suspended themselves after ~10 s, the movie's length), the video stayed on frame 6. On the console the
GPU gives the frames back within a frame, long before the decoder runs dry, so the game never meets this.

Ruled out on the way: the decoder hook (no error path sub_82590A88, no empty reads), a lost resume (the self-suspends
are the streams' ends), and late GPU callbacks (all 20 inserted were reached and run; a thread that ran reached
callbacks after 100 ms changed nothing and was taken out).

**The fix** (app/src/cpu/transformers_wmv_ffmpeg.cpp, `transformers_movie_render_poll_ms = 33`, 0 off): a hook on
the wait thunk sub_82591990 gives that one wait (LR 0x82593120) a 33 ms timeout. The loop then asks the renderer again,
which costs nothing while it still answers E_PENDING. The game's other slot-176 waits are unchanged. Ryujinx with an
empty DKSH cache: emu_hangfix20-23, 4 of 4 ran through (10-11 fps lines; the three movies closed with 311, 201-206
and 122-168 frames, 0 damaged); 0 errors.

## Console run of the test build: the hang's fix on the console (2026-12-18 07:49, the user: "Run console test")

out/console_runs/console_test905: renut.nro d5b6adb7... (the tree of d03747e6: release shaders, no PGO, no LTO) as
transformers-nx.nro, toml_a.toml as transformers.toml, sync905/ on the card (its four files put and matched). Before:
the card's NRO matched 1.1.0 (a7d85498) and its toml the user's ea9cb55f (saved in card_saved/). About 9.5 minutes,
the user playing from the start into gameplay. renut_029.log (2,390,127 bytes):

- **Movies: 7 opened, 7 closed** (311, 381, 3655, 195, 59, 44, 39 frames), 0 not decoded. The intro (3655 frames) has
  2 frames FFmpeg flags as damaged, as in console_hevc1 (2026-12-10): the file's own, not this build.
- 0 error lines. The warnings are the game's own missing files (D:\SHADERS, a few XMA impacts) and SLOW reads.
- Gameplay windows (500 draws a frame or more), against run 23 (PGO 5, 1.2.0's build) and sync662 (no PGO, base 662):

| run | build | windows | fps (10th percentile, lowest) | render thread ms | GPU ms | draws a frame |
|---|---|---|---|---|---|---|
| **test905** | base 905, no PGO, no LTO | 34 | **32.5** (25.3, 23.2) | 16.9 | 19.6 | 2,271 |
| 23 | 1.2.0's tree, PGO 5 + LTO | 67 | 32.0 (23.6, 19.0) | 11.0 | 19.2 | 2,259 |
| sync662 | base 662, no PGO, no LTO | 68 | 55.5 (50.1, 44.0) | 11.4 | 17.0 | 1,086 |

  The same frame rate as run 23 at the same draws: the GPU is the limit. Without PGO the render thread takes 16.9 ms
  a frame (7.4 us a draw, against sync662's 10.5 and run 23's 4.9); under the GPU's 19.6, so a release needs PGO
  trained on this tree for headroom, not for frames.
- **Run-time shader compiles: 297** (0 failed), from 07:53 (the first level) on; 98 draws waited for one, 13.1 s in
  all. The DKSH cache in sync905/ came from two Ryujinx runs that did not reach as far: it grew on the card from
  1,491,672 to 2,925,264 bytes (and the pipeline list from 1,173,490 to 1,798,782), so a second run starts warm.
  Run 23 had 0 because its cache was warm.

After the run: the card's NRO 1.1.0 (a7d85498) and the user's toml (ea9cb55f) back, both matched; the player's files
beside the NRO kept their sizes. sync905/ stays on the card (4.8 MB; game data, the card only).

## PGO trained a sixth time, on ultimate-732 (2026-12-18, the user: "Retrain PGO")

- **Instrumented:** E:\trpgo\gen905 (tools\build_switch_release.bat, `CMAKE_EXTRA=-DBANJO_PGO=generate
  -DBANJO_SWITCH_LTO=ON -DBANJO_RENUT_RELEASE_SHADERS=ON -DBANJO_PGO_DIR_IN_PLACE=E:/trpgo/pgo-inplace905`, the tree of
  f2956946): renut.nro 86,010,108 bytes, sha256 9aa289b9..., 0 errors.
- **Ryujinx:** emu_pgogen905_selftest (emu_sync905.toml) stopped at 31 s, "Invalid memory access at 0x625A00000" in
  RexSpecLoadSelfTest: this build has the prefetch rules, so the start-up self-test makes its read where nothing is, and
  Ryujinx does not give that fault to the program (the case of 2026-12-13; the console takes it: console_test905's log
  says "0, and the program goes on"). out/emu_tomls/emu_sync905_noself.toml (the same plus `renut_prefetch_selftest =
  false`): emu_pgogen905 into gameplay, 0 error lines, 3 movies closed; its stream moved to
  out/emu_sd_saved/emu_pgogen905.stream (not training data). **Any Ryujinx run of a build with the rules needs that
  key.**
- **Training** (the user's console session, 2026-12-18): the card's toml was the installer's shipped one (c50659fa:
  crowd 100, LSFG off, logging off) plus the sync905/ keys (out/console_runs/console_pgotrain905/train_toml.toml,
  18e44d38...), since the card's package beside the NRO is 1.1.0's. Afterwards the toml was unchanged (the menu not
  used). pgo/banjo_pgo_7.stream: 6,343,601 bytes, sha256 941f7fc9..., copied by the user to E:\trpgo\streams7 (the
  same size as the card's; the console was off the network for the hash check). Merged alone into
  E:/trpgo/pgo-inplace905: 544 .gcda files (four more than PGO 5's 540: fxaa.cpp, renut_bolt.cpp,
  renut_branch_thunks.cpp, trail.cpp, new in the base), runs = 1, sum_max 3,070,286,994 (under the 32-bit cap).
- **Optimised:** E:\trpgo\use905 (`CMAKE_EXTRA=-DBANJO_PGO_DIR_IN_PLACE=E:/trpgo/pgo-inplace905`, the same tree):
  renut.nro 62,605,564 bytes, sha256 909d2663...; 0 errors, no profile mismatch (the 4 Vulkan-header LTO notes only).
  tools/pgo_profile_check.py: every function in the profile, none changed since. Ryujinx emu_pgouse905
  (emu_sync905_noself.toml, 470 s): 0 error lines, gameplay, 3 movies closed, 0 run-time compiles.
- The profile replaces pgo-inplace/ in the repository as PGO 6 (its source_root.sha256 stays beside it in
  E:/trpgo/pgo-inplace905 only: .gitignore keeps it out).
- The card has 1.1.0 (a7d85498) and the user's toml (ea9cb55f) back, both matched. The training stream stays in the
  card's pgo/ folder.

Not yet: a console run of use905 against run 23 (1.2.0) and console_test905 (the user's word), the installer
(translator, shader files, this NRO), a version number, pushes.

### Console run 24: PGO 6 (use905) against 1.2.0 (run 23) (2026-12-18 11:35, the user: "Console run")

out/console_runs/console_run24: E:\trpgo\use905 (909d2663..., the tree of 4e5c0be9's profile), console_test905's
toml_a (run 23's toml, the shipped settings with logging, plus the sync905/ keys; the cache there warm from test905),
handheld. The training stream on the card matched the PC's copy first (941f7fc9). renut_030.log (3,492,233 bytes):

- 0 error lines; the prefetch self-test "0, and the program goes on"; 14 movies opened and closed (the user skipped
  them: 23-132 frames each), 0 damaged; **0 run-time compiles** (0 draws waited).
- Gameplay windows (500 draws a frame or more; dynamic resolution off in all three runs: native 720 lines):

| run | build | windows | fps (10th percentile, lowest) | render thread ms | GPU ms | draws a frame |
|---|---|---|---|---|---|---|
| **24** | base 905, PGO 6 + LTO | 65 | **38.1** (29.8, 24.3) | **10.2** | **17.3** | 2,232 |
| test905 | base 905, no PGO, no LTO | 34 | 32.5 (25.3, 23.2) | 16.9 | 19.6 | 2,271 |
| 23 | 1.2.0's tree, PGO 5 + LTO | 67 | 32.0 (23.6, 19.0) | 11.0 | 19.2 | 2,259 |

  By draws a frame (the scenes differ between sessions), run 24 against run 23:

| draws a frame | run 24 fps / render / GPU (us a draw) | run 23 fps / render / GPU (us a draw) |
|---|---|---|
| 500-1800 | 44.2 / 7.7 / 14.3 (9.85) | 38.7 / 7.7 / 14.9 (11.42) |
| 1800-2200 | 39.1 / 9.7 / 17.7 (8.72) | 33.8 / 10.6 / 18.4 (9.14) |
| 2200-2600 | 35.7 / 10.6 / 17.5 (7.36) | 30.3 / 11.5 / 20.0 (8.52) |
| 2600 and more | 33.0 / 12.6 / 20.0 (6.72) | 27.0 / 13.5 / 22.4 (7.24) |

- Reading: 14-22 % more frames in every band. The GPU's time a draw is 5-14 % lower (the base's Renut work since
  1.2.0's tree; test905's higher GPU times came with its 297 run-time compiles, the draws on generic variants
  meanwhile), the render thread 0.9-1.0 ms a frame lower with PGO 6 (against 16.9 ms without PGO). Another session
  and route than run 23, so the bands are the fairer reading, not the totals.
- The card has 1.1.0 (a7d85498) and the user's toml (ea9cb55f) back, both matched.

Not yet: the installer (the base's translator and uam, the shader files, this NRO), a version number, pushes (the
user's word).

## The base's ports 906-948 merged (ultimate-732, 2026-12-18, the user: "pull latest base again")

By the base's new docs/syncing-a-port-prompt.md; the whole record is docs/ultimate-sync.md. In short: game-code batch 8
(27 codegen edits) on this game's code, verify 0 differences; MAKO Scaler as upscale filter 6 (a player's choice); the
run-ahead helper on by default but with no rules for this game yet; uam patch 19 and the translator's ports 915 / 916
change none of this game's shaders. BOLT (port 737) was already here from the 767-905 merge, off. PGO 6 predates batch 8.

## The run-ahead helper's rules (T14) for this game (ultimate-732, 2026-12-18, the user: "Make the rules")

As docs/memory-predictor.md says, on the tree synced to the base's 14672d47 (b524483b).

- **Recording** (`census_m948`, app/out/pc_census, -DRENUT_MISS_CENSUS=ON, `--banjo_cpu_enhancements=false`, the
  census input script, 50 min): three recordings of 453 MB each at 25, 37 and 49 min, the same moments as census_m766
  (the script is deterministic: the captures match). The first in a busy fight (7-10 fps), the second at the defeat
  screen, the third at 16 fps. RAW and GEN kept in out/census948 for the tools; the recordings deleted afterwards.
- **Model** (out/census948/miss_replay.exe, built with LLVM's clang++: tools/miss_replay.cpp changed since the 12-14 build):
  the main thread 2.84e8 cycles, 21 % waiting; with this game's prefetch rules 2.58e8 (-9.3 %), 11 % waiting.
- **Rules** (tools/runahead_rules.py --waits on miss_left over every waiting load, `--top 3000`; with `--top 60` only
  4 candidates had waits behind them): 1489 candidates in 667 functions; of its 64, the 29 with waits behind them
  (5.9 % of the waits in all) taken; 35 with none left out. 103 post sites in the generated code.
- **Verify** `verify_run1` (900 s): every self-check 0 differences (r1 mirror after 794 M calls, call reloads, stack
  forwards), native copies 393 of 393 reached and 0 differences, bulk 390 of 414; 0 errors; 4 movies closed.
- **Switch** app/out/switch/renut.nro: 60,553,468 bytes, 36ada83e..., 0 errors. Ryujinx `emu_run1` (480 s,
  emu_sync948_noself.toml): 0 errors, gameplay, 3 movies closed. The helper on cores 0x7 with 29 rules: 8.5 M posts,
  12.5 M lines asked for. Rules 1, 21, 23, 24, 25 and 28 found an object in 42-89 % of their peeks and do most of the
  asking; 13 rules fell under 10 % and the helper dropped them by itself (memory_runahead_auto_drop). They posted about
  120 k times in 8 minutes, so they stay in the file. Rules 2-7, 17 and 18 were not reached in that run.
  The rule numbers are the rules' order by address.
- **Not known yet:** the time on the console (the base's in-run A/B 660 in a build with CMake RENUT_RUNAHEAD_AB_POSTS;
  Katamari: main thread -2.6 %). PGO trains after these rules (they change the code).

## PGO trained a seventh time, on the synced tree with the run-ahead rules (2026-12-19, the user: "Retrain PGO")

- **Instrumented:** E:\trpgo\gen948 (tools\build_switch_release.bat, `CMAKE_EXTRA=-DBANJO_PGO=generate
  -DBANJO_SWITCH_LTO=ON -DBANJO_RENUT_RELEASE_SHADERS=ON -DBANJO_PGO_DIR_IN_PLACE=E:/trpgo/pgo-inplace948`, the tree of
  c2093a4e): renut.nro 86,165,756 bytes, sha256 4d519265..., 0 errors. The first try stopped at
  libtiny-aes.a: ranlib "could not create temporary file whilst writing archive: Permission denied", a passing lock on
  this PC; the same command again finished it.
- **Ryujinx:** emu_pgogen948 (emu_sync948_noself.toml, 300 s): 0 error lines, gameplay, 3 movies closed, the helper
  on with 29 rules; its stream moved to out/emu_sd_saved/emu_pgogen948.stream (not training data).
- **Training** (the user's console session, 2026-12-19): the card's 1.1.0 and toml matched before (a7d85498, ea9cb55f;
  the toml saved as out/console_runs/console_pgotrain948/card_toml_before.toml). PGO 6's training toml (18e44d38: the
  shipped settings plus the sync905/ keys; the shader package and the DKSH cache tag are unchanged since). The console
  slept during the build and refused the first upload; after it woke, both files went up and matched. The toml was
  unchanged afterwards. pgo/banjo_pgo_8.stream: 6,351,511 bytes, sha256 40d6b910..., copied by the user to
  E:\trpgo\streams8, matched against the card's. Merged alone into E:/trpgo/pgo-inplace948: 545 .gcda files (one
  more than PGO 6: runahead.cpp, the helper), runs = 1, sum_max 3,038,104,980 (under the 32-bit cap).
- **Optimised:** E:\trpgo\use948 (`CMAKE_EXTRA=-DBANJO_PGO_DIR_IN_PLACE=E:/trpgo/pgo-inplace948`, the same tree):
  renut.nro 62,597,372 bytes, sha256 4e3f3f3c...; 0 errors, no profile mismatch; tools/pgo_profile_check.py: every
  function in the profile, none changed since. Ryujinx emu_pgouse948 (emu_sync948_noself.toml, 480 s): 0 error lines,
  gameplay, 3 movies closed, the helper on with 29 rules.
- The profile replaces pgo-inplace/ in the repository as PGO 7.
- The card has 1.1.0 (a7d85498) and the user's toml (ea9cb55f) back, both matched. The training stream stays in the
  card's pgo/ folder.

Not yet: a console run of use948 against run 24 (use905), the run-ahead A/B, the installer, a version number, pushes.

### Console run 25: PGO 7 (use948) against PGO 6 (run 24) (2026-12-19 01:4x, the user: "Console run")

out/console_runs/console_run25: E:\trpgo\use948 (4e3f3f3c..., the tree of 20b24630's profile: the base synced to
14672d47, the 29 run-ahead rules, PGO 7), run 24's toml (toml_run25.toml = toml_run24.toml, 39e9ce43: the shipped
settings with logging, the sync905/ keys), handheld. renut_031.log (3,355,003 bytes):

- 0 error lines; the prefetch self-test "0, and the program goes on"; 14 movies closed, 0 damaged; the uam self-test
  in 3 ms (the cache warm).
- The run-ahead helper on core 3 (0x8) with 29 rules: 84.6 M posts, 126 M lines asked for in the session. 17 rules
  found an object in 25-97 % of their peeks (rule 28, 822F5C84 in sub_822F5BD8, 97 %; rule 25, 822F4F6C, 84 %; rule
  1, 820D56A0, 89 %); 12 fell under 10 % and the helper left them alone (rules 2-4, 6-8, 14, 19, 20, 22, 27, 29: the
  console agrees with Ryujinx on all but 11-13 and 15-16, which the console's gameplay reached and found objects in).
- Gameplay windows (500 draws a frame or more):

| run | build | windows | fps (10th percentile, lowest) | render thread ms | GPU ms | draws a frame |
|---|---|---|---|---|---|---|
| **25** | base 948, run-ahead rules, PGO 7 + LTO | 61 | **38.8** (32.0, 24.9) | **10.0** | 17.5 | 2,220 |
| 24 | base 905, PGO 6 + LTO | 65 | 38.1 (29.8, 24.3) | 10.2 | 17.3 | 2,232 |

  By draws a frame, fps / render thread ms / GPU ms (GPU microseconds a draw):

| draws a frame | run 25 | run 24 |
|---|---|---|
| 500-1800 | 44.3 / 7.7 / 15.2 (9.86) | 44.2 / 7.7 / 14.3 (9.85) |
| 1800-2200 | 39.4 / 9.3 / 17.1 (8.65) | 39.1 / 9.7 / 17.7 (8.72) |
| 2200-2600 | 37.0 / 10.6 / 18.4 (7.62) | 35.7 / 10.6 / 17.5 (7.36) |
| 2600 and more | 34.9 / 12.1 / 19.2 (6.65) | 33.0 / 12.6 / 20.0 (6.72) |

- Reading: +1.8 % overall, the same in the lighter bands and +3.6 % / +5.8 % in the two heaviest; the 10th percentile
  +7 %. GPU time a draw the same within 3 %. Two sessions and routes: within what a session's route moves, except
  perhaps the heaviest band. The base's batch 8, the run-ahead helper and PGO 7 are all in it; the helper's own share
  needs the in-run A/B (a build with CMake RENUT_RUNAHEAD_AB_POSTS, docs/memory-predictor.md).
- The card has 1.1.0 (a7d85498) and the user's toml (ea9cb55f) back, both matched.

Not yet: the installer, a version number, pushes (the user's word).

## 1.3.0 and the installer (2026-12-19, the user: "Make the release")

**The NRO's version.** 1.3.0 (app/CMakeLists.txt VERSION). First the PGO 7 build (use948) repacked: nacptool, the NACP
UTF-8 patch and elf2nro as the build's own POST_BUILD, on its renut.stripped.elf (a 1.2.0 repack gives use948's NRO
byte for byte; 1.3.0 differs in one byte). Then the shaders below were added, which changes only the shader tables:
E:\trpgo\use948 rebuilt with the same profile (`-DBANJO_PGO_DIR_IN_PLACE=E:/trpgo/pgo-inplace948`): 7 build steps,
no profile mismatch, tools/pgo_profile_check.py every function in the profile. The 1.3.0 NRO is that build's own
(VERSION 1.3.0 in the build): E:\trpgo\use948_v130\renut_1.3.0.nro, 70,338,812 bytes, sha256 63ffdc4c... The run-25
NRO is kept beside it (renut_use948_run25.nro).

**Missing shaders on later maps** (the user: "there are still like shader missing on some maps, the example is on
decepticon map"). On the Decepticon campaign's desert map the ground was black on 1.1.0 and on use948 alike
(out/console_runs/shots, console_run26). renut_032.log: "DRAWS NOT DRAWN: 60,000-79,000 (no host shader ...)" every
10 s, and "Shader ... is not in the shader cache: captured to /switch/transformers-nx/shader_capture/...": the game
builds these shaders at run time from TRANS.DAT on maps no earlier run had reached (the same case as the Unlocks
Pack's 29, 2026-12-09). The `D:\SHADERS\0X...` opens that fail beside them are the game's own cache path (no such
folder on the disc): not the cause.
- Round 1: the card's shader_capture/ (101 files, copied by the user to E:\trpgo\shader_capture_1219): 72 not in
  out/renut_shader_dump (28 captured on 2026-12-12 on other maps, 44 on 2026-12-19). Added to the dump (267 to 339)
  and to out/transformers_shader_records.json as a third nro_shaders list. app/out/pc/renut_gpu/shader_cache.cpp
  moved aside and tools/build_pc.bat (the PC table made again), tools/switch_shaders.ps1 (339 compiled, 0 failed),
  tools/renut_release_shaders.py --keep out/transformers_shader_records.json (278 in the NRO), the release NRO again.
  The card: the ground draws (the user).
- Round 2: the user played three more maps with missing parts: 109 more captures (E:\trpgo\shader_capture_1219b):
  the dump 339 to 448, 387 in the NRO; switch_shaders 448 compiled, 0 failed. The user: "All draw now".
- Ryujinx emu_v130 and emu_v130b (the native package and cache in sync948/): 0 errors, 0 draws not drawn, 0 shaders
  missing. The scripted route does not reach those maps: the console did.
- Still possible: a map nobody has played yet may make shaders none of these runs made; they are captured the same way
  for the next build. An unpacker for TRANS.DAT would find them all up front.

**The card keeps the newest build** (the user: "always give me the newest one"; "just replace it with the default and
new one"): 1.3.0 with the shipped toml plus logging and the sync905/ keys (out/console_runs/card_newest/transformers.toml),
sync905/deko3d_glsl.bin the 448-shader package (the native one, made by tools/switch_shaders.ps1).

**The installer** (transformers-nx-installer):
- py/ and release/shader_common.h from this tree (tools/sync_from_base.py --base transformers-nx: deko3d_glsl_opt.py and
  shader_common.h changed); wasm/renut_hlsl and wasm/uam rebuilt from this tree (EMSDK E:/tools/emsdk; uam with the
  VS 2022 Build Tools CMake in a fresh build folder). lib/variants.js CACHE_TAG uam110-sw8-bnx7, as the NRO's.
- The pipeline list: the 1.2.0 release's (591 records), the card's sync905/pipeline_list.bin (1,997, copied by the
  user: every map played on the console) and emu_v130b's (849), merged by tools/pipeline_list_merge.py: 2,005 records.
- tools/make_release.py --version 1.3.0 with the records, that list, the shipped toml and the title update. **First
  try: 34 variants compiled at run time** in Ryujinx (1.1.0's page test: 0). Every one set constants 1430 + location
  (pgr3_gpu_raw_vertex_inputs, on since the base's ports 767-905), which tools/deko3d_variant_cache.py writes only for
  the lists named with `--raw-inputs`. Again with `--variant-arg=--raw-inputs=<the card's list>` and the emulator's:
  2,740 stage variants (508 with raw inputs; 102 vertex shaders' layouts known).
- test/full_node.mjs (the disc image, Title Update 1, the Unlocks Pack, --reference): 61 shaders, 3,183 variants
  (1.2.0: 1,467), deko3d_glsl.bin 987,048 bytes (new: the translator changed since 1.2.0's), deko3d_shaders.bin;
  test/check_zip.py OK (1,637 entries, the reference shader files, TRANS.DAT's 7,555 blocks); test/check_release.py OK.
  The zip deleted.
- Ryujinx emu_page130 (the page's deko3d_glsl.bin, DKSH cache and pipeline list in page130/, removed after):
  3,183 variants read, **0 run-time compiles**, 0 errors, 0 draws not drawn, 3 movies closed.
- README: what 1.3.0 is; players install again (new shader files).

Not done: the user's install from the page, pushes.

**TRANS.DAT unpacked, and the shaders the game keeps in it** (2026-12-19, the user: "Look into TRANS.DAT", then "Add as
1.3.0"; after the user's install from the page worked). The question: could a map nobody had played still lack a shader?
- The game image holds the HLSL source of Traveller's Tales' shader builder (NU2; 140,625 bytes at 0x826D9318: 189
  `#pragma nu2_declare` and 516 `nu2_use` fragments, joined per material by the game's code and compiled with the
  linked D3DX9; the `D:\SHADERS\0X...` opens are that compiler's developer cache). The image also names
  `shaders\shaders.pak`.
- TRANS.DAT's layout and LZ2K, now in tools/transformers_trans_dat.py (list, extract): the index at the first word
  negated and shifted left 8 (0x76059D00); per file {offset >> 8, stored size, size, type}; name records {i16 a, i16 b,
  u32 name}: a > 0 a folder whose last child is record a, a <= 0 file number -a, b the previous sibling. LZ2K chunks
  ("LZ2K", unpacked size, packed size) are Okumura's ar002 (LHA -lh5-) with DICBIT 13 (NP 14, PBIT 4), or stored as
  they are when the packed size equals the unpacked one. The first try took every chunk as packed: 12 level files
  failed on their stored chunks. A C++ copy of the decoder (in the session's scratch folder, not kept) unpacked all
  134 compressed files (1.21 to 2.15 GB) in 19 s, every one to the index's size; shaders.pak the same bytes as the
  Python tool's.
- The scan (tools/transformers_shader_scan.py) over all 134 unpacked files and the image: **only shaders/shaders.pak
  (1,118,780 bytes unpacked) holds shaders: 420 containers**, with default.xex's 61 481 in all (151 vertex, 330
  pixel). The stored files had none (2026-12-09's scan). **433 of the 448 in out/renut_shader_dump are among them**:
  the shaders "made at run time" that each new map brought (the PC's 177, the Unlocks Pack's 29, the console's 181)
  were mostly shaders.pak's, loaded when a map first needs them. 48 were never captured (10 vertex, 38 pixel): the maps
  and modes nobody had played.
- 15 of the dump are in neither: the shader builder's (4 of the PC's 177, 6 of the Unlocks Pack's, 5 of the
  console's). The Unlocks Pack (dlc/Unlock.bonus.content) is one unlock file, so its 6 are the builder's too. More
  such may come from materials nobody has drawn; finding them all up front would mean running the game's material
  system for every material: not done. They are captured as before.
- Added: the 48 to out/renut_shader_dump (448 to 496) and a fourth nro_shaders list in the records; the PC table made
  again (496 rows), tools/switch_shaders.ps1 (496 compiled, 0 failed), renut_release_shaders.py (435 in the NRO),
  E:\trpgo\use948 rebuilt with PGO 7 (0 failed, every function in the profile): 71,276,796 bytes, sha256 357631fb...,
  now E:\trpgo\use948_v130\renut_1.3.0.nro (the 448-shader one kept in prev448/). The installer's 1.3.0 again with it.
- The user's install from the page, then the new NRO uploaded (357631fb, hash matched) and a session: no shader_capture/
  folder (no shader missing; capture does not need the log, which the release toml has off); the DKSH cache's index
  3,183 to 3,222 records (39 variants compiled in play); pipeline_list.bin 2,846,076 to 3,310,138 bytes, copied by
  the user (E:\trpgo\pipeline_list_card_1219b.bin, bcd4436c, matched the card): 2,361 records, 356 not in the release's.
- The installer's 1.3.0 again with that list (merged: 2,361 records) and --raw-inputs from it too: variants.txt 2,740 to
  2,792; test/full_node.mjs 3,283 variants; test/check_zip.py and test/check_release.py OK; Ryujinx emu_page130 with
  the page's files: 0 errors, 0 draws not drawn, 0 shaders missing, 2 variants compiled, both during the start's
  prebuild of the list (stage 4, constants 950-953 32768: a pixel shader's variant the export does not predict for 2 of
  the new pipelines), compiled once and then in the cache.

## The cheats and the Chinese menu from pull request #1 (2026-12-22, merged at 5746b0a5)

mzy1996's pull request adds a Cheats tab to the game menu with four toggles from the Xbox 360 XYZEngine trainer and
Simplified / Traditional Chinese menu text; docs/transformers-cheats-zh.md is the author's own description.

- The trainer was for TU0. Its three hook sites sit 0x18 bytes later in TU1: damage 0x82131984 in sub_82131690, ammo
  0x820DC458 in sub_820DC3E0, nitro 0x8210263C in sub_821024F8. tools/transformers_cheats.py finds each function by
  its DEFINE_REX_FUNC name in any renut_recomp.N.cpp (the split differs between builds) and adds the hook;
  post_codegen.py removes the hooks first and adds them last, and `--restore` takes them out.
- Damage: the TU0 stub read the player flag from r10, but in TU1 guest calls run between the flag's rlwinm and the
  hook and clobber r10, so the hook reads it again: `(REX_LOAD_D_U32(ctx.r31.u32, 1580) >> 17) & 1`.
- Nitro: [r31+212] is the boost time used. The function compares it with 5.0 (0x82024D64) and empties the bar at
  5.0 s. The addend at 0x8275403C is 0.0 in the image but is the frame time, written each frame. The TU0 trainer
  added f17 instead; TU1 never sets f17 here, and the author's first fix (adding 10.0) emptied the bar at once. The
  hook now sets the sum to 0.0, so the bar stays full (checked on the console).
- Ammo: a one-round shot that leaves more than 0 sets the count to 5; it also applies to the enemies' weapons (the
  TU0 stub's r22 guard has no TU1 equivalent).
- The menu: `menu_font` still defaults to System; the embedded GameHan 16 px Hei face (OFL 1.1, its text beside the
  font in app/resources) is used only when the language is Chinese. UiLanguage() keeps Chinese even though the game's
  own language list has none, so the menu shows Chinese while the game stays in English.
