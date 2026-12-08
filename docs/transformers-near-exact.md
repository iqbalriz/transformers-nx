# Transformers: The Game: what is not exact, and the switches it decides

transformers-nx, 2026-12-09. Every number here comes from a PC run of Renut's renderer (Vulkan) with the runtime census on
(`banjo_diag_runtime_census`, a line every 10 s). The PC build keeps `BLUR_FPCR_ONE_MODE` OFF so the census can count.
The Switch build decides nothing from these numbers alone. Each switch is built, checked on the PC (verify, 0
differences) and in Ryujinx (the same picture), and measured on the console only on the user's word (porting prompt
step 7).

## The run

`cg13_gameplay1` (2026-12-09 01:49, 900 s, 89 windows):

    powershell -File tools/cg13_census.ps1 -Seconds 900 -Name cg13_gameplay1 -Visible -Sticks 600
      -Script <START and A in turn every 15 s from 15 s to 870 s: out/pc_runs/census_script.txt>
      -Extra "--banjo_renderer=renut --renut_gpu_backend=vulkan --ssasr_renut_host50_census=true
              --ssasr_submit_worker=true --banjo_renut_snapshot_deltas_verify=true
              --renut_delta_layout_guard_looks=32 --audio_channel_census=true
              --banjo_diag_indirect_census=<path>"

run_pc.ps1 splits -Extra at spaces, so the census file's absolute path (`E:\Ports\Xbox Recomp\...`) was cut at the
space. The file was written to `E:\Ports\Xbox` and was moved to out/indirect_gameplay1.txt. Next time, give it a path
relative to app/out/pc (as kanelynch-nx did) or one without spaces.

The census build ran at full speed here: 60 fps in gameplay with the census on. The run covered:

- the intro movie, the title screen and the menus;
- the first Autobot level from about 200 s on: Bumblebee in the town, the HUD and minimap, Optimus's radio calls, and
  fights with the first Decepticon drones.

**Scenes still to census:** the script reaches only the first level. The heavier scenes (the Decepticon campaign,
the large city fights with many cars and destructible objects, the boss fights) need play that a blind input script
does not reach. Census them with a hand-played run (`-Visible`) or from a save at the scene; put a census file per scene
next to out/indirect_gameplay1.txt. Until then every verdict below means "the menus and the first level's first
minutes".

## The table

| Census | Counts (cumulative over 900 s unless "a second") | Verdict |
|---|---|---|
| **CG-13** (one flush mode, `BLUR_FPCR_ONE_MODE`) | 69 of 89 windows met denormals; at most 26,095 FPU-mode regions and 9,906 any-mode cold paths a second; on average 20,868 of 1,077,888 regions a second (1.9 %); about 1.39 M flush-mode switches a second that the Switch build leaves out | **Not clean.** The sites (below) are compares against thresholds and culling tests; none divides or normalises the value, and each looked-at compare gives the same result with the value flushed. **ON** (the base's default) is kept |
| a. #1 signalling NaNs at float copy stores | 0 | clean |
| a. #2 NaNs into float-to-integer conversions | 0 | clean |
| a. #17 divisions by zero, INT_MIN / -1 | 0, 0 (unsigned 0) | clean |
| a. #5 integer compares copying XER[SO] | 0 | clean |
| a. #41 float compares with a NaN | 2,252 | off (any count keeps it off) |
| a. #42 vector max/min lanes that differ | 0 of 457,594 | clean |
| a. #3 / #4 FPSCR writes / reads | 1,422 / 1,422; 792 change the mode, **396 to a mode other than nearest** (the census's "toward zero 396") | The game sets round-toward-zero and back. #3 / #4 stay exact. Step 7 checks that the Switch build keeps the guest's rounding mode with one flush mode (the CG-13 key changes the flush bit only) |
| b. r1 mirror (`BLUR_NX_R1_ASSUME`) | checked after 8.92 G calls: 0 differences | census clean; the guard build of step 7 b decides |
| Stack forwards against the real load | 16.4 M checked: 0 differences | clean |
| Generated-code self-checks | 2.97 G loads folded to read-only constants, 1.76 M critical-section owners from the PCR: 0 differences | clean |
| d. Stale frame words (elisions) | 0 written, 0 read. This build elides nothing; the elision census needs a `SSASR_STALE_CENSUS=ON` build (step 7 d) | to do in step 7 d |
| g. Relaxed floats: single ops with an input that is not a single | 620,189 of 1.44 G; one ulp or less 126,487, more than one ulp 0, NaN / infinite 0 | **census clean (within one ulp)**. The guard build of step 7 g decides; it can change the picture, so the user decides |
| h. Denormal singles through float copies (`REX_SSASR_PURE_FLUSH`) | 7,512,241 | **not clean: off** |
| #32 compare-and-swap words | 96 words written by guest compare-and-swaps, 18 of them by one thread only (7.1 M of 9.2 M CAS) | step 7 reads it |
| #57 / #34 single-object waits | 191,490 succeeded, 13 polls, 1 timed out | step 7 reads it |
| #38 card marks | 35.5 G marks of the generated tree; the copies' run marks 0 | - |
| Near-exact audio (Blur's node loop) | gains 0, ramps 0 | this game does not use the loop |
| #43 exp memo, #49 resampling blocks | 0, 0 | not used |
| Delta layout guard (d3d.h's Device) | "32 clean looks (4096 marked groups, 60 changed, every change marked): retired" | **the ported layout is right**: m_Constants at +0x400, everything after it 128 bytes below Katamari's (docs/transformers-notes.md, "The device layout") |
| Snapshot verify (`banjo_renut_snapshot_deltas_verify`) | 491,167 draws checked, 0 differ | clean |
| N18 census (state tags) | 490,396 staged draws, 225,189 (46 %) with a state tag, all of them word 2's alone (tags 2.10 and 2.17); 0 with the map's tags alone | word 2's tags come alone: step 7 j looks at tag narrowing for them |
| Capture pool | 0 made, 18 deleted, 57.9 MB held | the 64 MB pool does not have to make captures (18 deletions early on) |
| Audio channels (`audio_channel_census`, speaker config 00010001) | FL FR C RL RR 1,875 frames each, LFE 0 | the game writes 5.0 (no LFE). The stereo check (step 5, `audio_speaker_config=1`) must still play the centre and rear channels, folded in |
| Indirect calls | 1,043 sites, 376.7 M calls; 913 sites always or nearly always one target (12.7 % of calls) | app/indirect_promotions.txt: 84 sites (12 with two or three targets, 14 with a dominant one); the guards catch 19.0 % of the calls (applied in step 6) |
| Threading keys (ports 401-404), a second | handle lookups 1,132 (0 found the lock taken), critical-section waits 0, mutant waits 0, PulseEvent 0, SignalObjectAndWait on an event 0 | census fine for `kernel_handle_lookup_striped`. `kernel_critsec_direct_futex`, `thread_mutant_acquire_fast` and `thread_event_pulse_exact` have nothing to act on (0 a second) |
| `sasrt_gpu_skip_inert_draws` | 0 in every window (89 of 89) | step 5: **false** in the port's toml |

## CG-13's sites (out/pc_runs/cg13_gameplay1/sites.txt)

A site is a place where one flush mode for all code would change a scalar result:

- "on" is the switch back into flush mode that ended a scalar stretch with a denormal operand or an underflow inside.
  The stretch itself comes before the switch, often in the caller; the switch sits at the function's first vector
  instruction.
- "?" is the caller of an any-mode cold path: a denormal single loaded by `lfs`.

There are 112 sites, with 11.4 M hits cumulative. The start-up self-check's own sites (banjo::FormsSelfCheck) are left
out. The heaviest:

| Function | Share | What is there |
|---|---|---|
| sub_821E9490 | 46.1 % | A bounding-sphere test against the view frustum: the centre minus the camera, multiplied by the plane rows (`fmadds` of a 4x4 table at 0x8207 4BD0), and each plane distance compared with −radius (`fcmpu`/`blt`). A denormal product is flushed to 0 against a normal threshold, so no compare changes |
| sub_822D5C20 | 12.2 % | `vmsum3fp128` at its first vector instruction (a dot product). The scalar stretch is before it |
| sub_82292E50, sub_82294240 (`lfs f13,352(r3)`) and the five callers of sub_822926E8 (`lfs f1,352(r3); blr`, a getter) | 21 % together | A float of an object at +352 that decays to a denormal. sub_82292E50 compares it with 0.01 (0x82005454) and uses 0 below that. Either value is below 0.01, so nothing changes. sub_82101238 compares it with the constant 0.25 at 0x82004CE4 (`lfs f31,0(r9)`, r9 = 0x82004CE4; `bge`). A denormal of either sign and its flushed zero are both below 0.25, so nothing changes |
| sub_8218EA28, sub_82210998, sub_8218B6F0, sub_821C7020, sub_821C8A78, sub_8217EC98 and others | under 5 % each | `vsubfp` / `vaddfp` / `vmsum3fp128` at the entry of vector code (positions and differences). The stretch is in the caller |
| sub_822D7F20, sub_821CA350, sub_82225A90 (`lfs` from the stack and from tables) | under 2 % each | Denormal singles loaded from a frame or a table become 0 |
| sub_82184500 (`fmuls`) | 0.04 % | A product that underflows |

No site divides by the value or normalises it, and every compare looked at gives the same result with the value flushed
(thresholds 0.01, 0.25 and −radius). CG-13 stays ON for the Switch build. Run the census again in the later scenes and
after any large change to the code generation.

## Step 7: which switches are on (2026-12-09)

**On in the Switch build:**
- `BLUR_FPCR_ONE_MODE` (CG-13, the base's Switch default): every site is a threshold or culling compare (above).
- `BLUR_NEAR_EXACT` with `BLUR_NX_ONLY` = REX_NX_SNAN_PASS (#1), REX_NX_FCTI_NO_NAN (#2), REX_NX_DIV_NO_CHECK (#17),
  REX_NX_XER_SO_ZERO (#5) and REX_NX_VMINMAX_FAST (#42): each counted 0 in every window of cg13_gameplay1 (#42: 0 of
  457,594 lanes differ). The default is in app/CMakeLists.txt, for the Switch only; the PC build stays exact so the
  censuses can count.

**Off:**
- #41 REX_NX_FCMP_NO_UN: 2,252 float compares with a NaN.
- #19 REX_NX_NO_TRAPS: no census for it. The game's traps are the `twi 31,r0,22` reads of step 2.
- b `BLUR_NX_R1_ASSUME`: the r1 mirror census is clean (0 differences after 8.92 G calls in the census, 1.03 G more
  in verify_bulk2), but the guard build of the step was not made. A console profile has to show the r1 saves first.
- c `BLUR_LOCALIZE_ABI_TRUST`: the game has setjmp / longjmp (0x82667210 / 0x826670F0), the callees that break the
  ABI. Off.
- d The stack-frame elisions: not built (needs a SSASR_STALE_CENSUS build and every reader classified).
- e Loose barriers: off (`SSASR_NON_EXACT` OFF).
- f NaN signs and loose stack forwarding: off. The PC guard found a NaN's sign stored to memory (sub_82227838 above).
- g Relaxed floats: census within one ulp, but it can change the picture: the user's decision.
- h The denormal flush of the float copies: 7.5 M denormal singles through float copies, off.
- i LiveOut trimming: on, as in the base. Its poison race is below.
- j The exact options: off (no console A/B yet). The N18 census shows word 2's tags come alone (2.10 and 2.17), so
  `ssasr_tags_narrow` could narrow them; that needs the guard race and a console gain first.
- k The threading keys: off, because the game does not use what they speed up. Handle lookups were 1,132 a second
  with the lock never taken (the key wants about 10,000). Critical-section waits, mutant waits, PulseEvent and
  SignalObjectAndWait on an event were all 0.

**Checked:** the Switch NRO with this set and the 162 machine copies in Ryujinx (`emu_bulk1`, 600 s): into gameplay,
the same picture, 0 errors. The census counted 0 of the events these switches change, so the PC build was not rebuilt
with them for a separate verify run (it would compare the copies with originals built the same way). The console A/B
waits for the user's word.
