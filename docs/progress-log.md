# transformers-nx progress log

One line per step, newest last. Times are local (the PC's clock).

- 2026-12-09 00:0x: disc extracted (4.6 GB: TRANS.DAT 1.9 GB, 236 .wmv, 1387 .xma), title update #1 (default.xexp
  only) and the "Unlocks Pack" DLC (one 9-byte file) extracted.
- 2026-12-09 00:1x-00:3x: repo from the base's files; Katamari's pieces out and kanelynch-nx's generic fixes in (as
  that port's commit d37c355d, renamed); Ryujinx data folder `ryu-data\transformers`.
- 2026-12-09 00:4x: codegen clean on the first run with the title update (0.0.0.1 -> 0.0.1.1); pointer_fixpoint 58
  functions, gap_sweep 33; setjmp 0x82667210 / longjmp 0x826670F0 by shape; built_ptr_scan 0 candidates;
  switch_check: 0 tables without code, 2 odd shapes (tail calls through tables); post_codegen.py in full (exit 0).
- 2026-12-09 00:5x: first PC build (Renut compiled, its hooks off; host pieces from kanelynch-nx's build of the same
  SDK); `boot1` plays the intro movie; `menu1` reaches **gameplay** (emulated GPU) with no fix needed.
- 2026-12-09 00:5x: Renut's hook map for XDK 2.0.5426 from hexic2-nx's (same D3D build): 314 hooks placed, the guest
  data found, the layout port (hexic2-nx's tool) ready to apply.
- 2026-12-09 01:xx: the layout port's misses moved by hand (four state getters, the Wrap words; getter check 0
  differences), command_buffers' inherit tail at 0x2700; KATAMARI_RENUT_HOOKS on. First Renut runs on Vulkan
  (`renut1`-`renut4`): every draw was dropped for "no host shader" until the shaders the game compiles at run time were
  captured (44, then 133 more) and built in; `renut4` (menu1's buttons) reaches **gameplay at 60 fps** (Bumblebee in
  the first level, the HUD and minimap; 1,100-2,900 draws a frame), 0 draws dropped, 0 shaders missing.
- 2026-12-09 02:xx: step 1's census (`cg13_gameplay1`, 900 s, Renut on Vulkan, title to the first level's fights) and
  docs/transformers-near-exact.md: CG-13 69 of 89 windows, every site a threshold or culling compare (ON kept); layout
  guard retired clean, verify 0 of 491,167 draws; relaxed floats within one ulp; denormal float copies 7.5 M (flush
  off); 84 indirect promotions written. Step 2: cc_entry none, cc_exit 6 reads all `twi 31,r0,22` (value-independent).
  Hook argument registers: all 316 read theirs (non-LTCG).
- 2026-12-09 03:xx: step 3, the Switch build: renut_switch_shader_cache.py and switch_shaders.ps1 (the deko3d GLSL
  package of the 238 shaders), defaults toml written (renut_post_process_precision "High", SMAA after
  0E67753852849788, off by default), NRO 1.0.0 by Iqbalriz.
- 2026-12-09 04:xx: step 4, Ryujinx: 148 "Creating shader failed" until the package was made and the tree
  reconfigured; then the bloom pyramid in the top-left, from precision "Game" (also on the PC; base handoff 1);
  emu_switch3 reaches gameplay with the right picture, 0 errors, verify clean after start-up.
- 2026-12-09 05:xx: step 8, movies: the game's XMedia WMV9 wrapper is Kane & Lynch's (filler sub_825C5008);
  transformers_wmv_ffmpeg.cpp at this game's addresses. PC wmv2 (mode 2): 120 pictures compared, 0 samples
  different; wmv1 (mode 1): 692 frames by FFmpeg, 0 failed. No Opus: every sound is XMA, no PCM ships.
- 2026-12-09 05:xx-06:xx: step 5 (the four keys from the census; stereo ignored by the game, 5.1 kept). Step 6:
  emu_profile1 (Ryujinx) and pcprof1 (PC) profiles, 166 machine copies listed, codegen + one post_codegen (also the 84
  indirect promotions); verify_bulk2 (900 s) found one copy (sub_82227838, a NaN sign stored) and it was kept out: 162
  copies. Step 7: near-exact #1, #2, #17, #5, #42 on in the Switch build; emu_bulk1 to gameplay, 0 errors.
- 2026-12-09 06:xx: step 10: the rc1 console package (builds/2026-12-09_0555_rc1); the release NRO (177 run-time
  shaders built in); transformers-nx-installer (commit 5c76e9a, not pushed): Node build and check_zip OK, the zip's
  folder in Ryujinx to gameplay; an H.265 test movie decoded by nxvideo in Ryujinx.
- 2026-12-09 06:4x: step 11: base handoffs 2 (run_pc.ps1's -Extra and paths with spaces; patch, applied here too) and
  3 (the installer's check_zip.py and an update file in the game folder) added to ../out/base-handoff.md. Waiting on
  the user: console runs, PGO + LTO, pushes, the decisions in the final report.
- 2026-12-09 16:0x-16:2x: console_run1 at the user's word. Run 1 crashed ~80 s in (XamEnumerate wrote an unset count;
  fixed in sdk/src/kernel/xam/xam_enum.cpp, base handoff 4). Run 2 with the fix: 12 minutes into the first level, no
  crash; menus 60 fps, gameplay ~20-27 fps at handheld clocks, the render thread the limit (memcpy in
  FlushVertexFillsLocked's copy fills). Installer release NRO replaced (installer commit 1198cf6). Card toml restored.
- 2026-12-09 16:2x-17:1x: console_run2 at the user's word (everyday NRO): fetch copies ~18 GB every 10 s. Ryujinx:
  the Unlocks Pack causes it (emu_dlc1). transformers_renut_diag_fetch_copy_census found four 1.25 MB rings through
  fetch 94; transformers_renut_fetch_contained reuses a copy's inside: Ryujinx 14-24 to 29-46 fps with the DLC.
  Installer release NRO replaced (e25955c). Card restored. Console measurement of the fix waits for the user's word.
- 2026-12-09 17:3x-17:4x: console_run3 at the user's word, the fixed release NRO: gameplay 17-37 fps to 50-60 fps at
  handheld clocks, render thread 27-60 ms to 9-18 ms a frame, the GPU now the limit. No crash. Card toml restored; the
  fixed release NRO left on the card.
- 2026-12-09 18:xx: the Unlocks Pack's 29 shaders (no host shader, up to 100,000 draws skipped every 10 s on the
  console) added to the dump (267) and built into the NRO (206); Ryujinx with the pack: 0 draws not drawn, 0 errors.
  Installer release files remade with the new NRO and the pack's pipelines.
- 2026-12-09 18:5x-19:0x: console_run4 at the user's word, the release NRO with the pack's shaders: 0 draws skipped,
  no crash; gameplay 40-42 fps (the skipped draws now cost GPU time: 19 to 24 ms a frame). GPU passes recorded.
- 2026-12-09 19:xx-23:xx: console runs 5-10 (GPU profile by shader, one frame's diagnostic, players' toml, the bloom
  pyramid round by round, the colour hand-over and bandwidth ruled out); Ryujinx emu_pyramid1 found the pyramid's mip
  levels never made. The fix (transformers_renut_level_textures, A/B 451); console_run11: 44.5 to 52.8 fps, GPU 22.7
  to 18.3 ms a frame. Installer release updated.
- 2026-12-10 00:xx-01:xx: transformers_renut_tiled_strips (A/B 452); console_run12: 53.5 to 54.9 fps, GPU 18.2 to 17.2
  ms. Installer release updated. What is left in the frame is the game's own work (docs, "After run 12").
- 2026-12-10 01:xx-13:xx: PGO + LTO at the user's word: instrumented build, Ryujinx check, the user's console
  training session, merge (537 .gcda, pgo-inplace/), optimised build c18fc88a; console_run13 against run 12: 54.2 to
  55.9 fps, render thread 15.5 to 9.5 ms a frame, GPU 17.6 to 16.9. Installer release updated (3fbbbbb).
- 2026-12-10 13:xx: base handoff patches for entries 1, 4, 5 and the new entry 6 (tiled strips) in ../out, applied to a
  copy of the base and syntax-checked; console package rc2 (..\builds\2026-12-10_1337_rc2) with the PGO + LTO NRO.
- 2026-12-10 14:xx-15:4x: the user's decisions: MSAA stays off, "Game" precision. "Game" made the compiled default
  (0a447d67), PGO trained again with it (the user's second session), use2 555c5ed0; console_run14 against run 13:
  56.08 against 55.86 fps, GPU 16.67 against 16.90 ms. Installer release (e20b0c8) and package rc3 with it.
- 2026-12-18 afternoon: the base's 8f48c3d5..14672d47 (ports 906-948, 4 commits) merged by docs/syncing-a-port-prompt.md;
  generator, codegen, post_codegen (batch 8), PC, uam (patch 19), shaders (package unchanged), Switch rebuilt;
  verify_m948 0 differences, emu_m948 0 errors. Record: docs/ultimate-sync.md.
- 2026-12-18 evening: the run-ahead helper's rules (T14): census_m948 (three recordings), miss_left, runahead_rules.py:
  29 rules; verify_run1 0 differences, emu_run1 0 errors (the helper dropped 13 rules itself). Recordings deleted.
- 2026-12-19 night: PGO 7 on the synced tree with the T14 rules: gen948, the user's training (stream 40d6b910), 545
  .gcda, use948 (4e3f3f3c...) with no mismatch; Ryujinx 0 errors; the card restored.
- 2026-12-19 early: console run 25, use948 (PGO 7) against run 24: 38.8 against 38.1 fps (+5.8 % in the heaviest
  band), 0 errors; the run-ahead helper kept 17 of its 29 rules on the console. Card restored.
- 2026-12-19 night: 1.3.0. Missing shaders on later maps found (the Decepticon map's black ground): 181 captured on
  the console in two rounds, 387 run-time shaders in the NRO; the release NRO rebuilt with PGO 7 (63ffdc4c). Installer:
  py/wasm from this tree, a merged pipeline list, variants with --raw-inputs (0 run-time compiles in Ryujinx).
- 2026-12-19 late: TRANS.DAT decoded (tools/transformers_trans_dat.py: index, names, LZ2K = ar002 DICBIT 13). Only
  shaders/shaders.pak holds shaders: 420, with the image's 61 481; 433 were already in the build, 48 never captured.
  Added: 496 shaders, 435 in the NRO (357631fb); the installer's 1.3.0 remade.
- 2026-12-22: pull request #1 (mzy1996) merged: a Cheats tab with the four XYZEngine trainer toggles moved from TU0
  to TU1 (tools/transformers_cheats.py, run by post_codegen.py) and Simplified / Traditional Chinese menu text with
  the GameHan font for Chinese only. Review fixes: functions found by name, the damage flag read from [r31+1580],
  menu_font kept on System, the OFL text, Chinese kept when the game has none. Infinite Nitro emptied the bar:
  [r31+212] is the boost time used (empty at 5.0 s) and 0x8275403C the frame time; the hook now holds it at 0.
  All four cheats and the Chinese menu checked on the console (7fca05c0). Not in 1.3.0; for the next release.
- 2026-12-22: 1.4.0 (the cheats and the Chinese menu). draw.cpp back to the base's form: the pull request's move of the
  card-group declaration shifted every line and pgo_profile_check reported draw.cpp LOST (964 of 1,167 functions);
  after the revert 0 changed. NRO 879c243d (E:\trpgo\use948_v140\renut_1.4.0.nro, PGO 7 + LTO, release shaders).
  Installer: the NRO and the version only. test/full_node.mjs (from the unpacked game folder; the ISO had been moved)
  3,283 variants, the same as the reference; check_zip OK (1,637 entries); check_release OK.
