# Syncs with the ultimate base

The base: [renut_nx_ultimate_base](https://github.com/ChanseyIsTheBest/renut_nx_ultimate_base), merged into this port's
branch (the port shares the base's history since a0e00d52, so a three-way `git merge` takes every commit in the range).
docs/syncing-a-port-prompt.md is the procedure. LAST below is the base commit the port is at.

## LAST = 14672d47 (2026-12-18)

**Range:** 8f48c3d5..14672d47, 4 commits (ports 906-948 and the sync prompt):
- 4b09b30e ports 906-907: game-code batch 8 (27 codegen edits, tools/codegen_batch8.py), PGR4's SDK natives on Katamari;
- 906d6a25 ports 908-909 and two fixes to 906: the run-ahead helper (T14, on), T4 (B16T, off);
- d800cb15 ports 910-948: The Evil Within's and MUA2's fixes, MAKO Scaler (945, 948), uam patch 19, Katamari's composite
  hook, prompts;
- 14672d47 the sync prompt; ult_port_sync.py --range.

**Conflicts and how they were resolved:**
- tools/post_codegen.py: the base's codegen_batch8.py step, then this port's inline_save_rest.py as the very last step
  (its own rule; batch 8 was written against the text fixed_ctx.py leaves, and inline_save_rest still inlines the same
  236 stubs at 15,894 sites after it).
- tools/switch_shaders.ps1: the base's port 918 form (-PcBuild); the Python fallback C:\Python314, then this PC's
  Program Files Python, then `python` (peers_tew_918_switch_shaders_test passes).
- README.md, app/src/cpu/hot/hand.txt, localized.txt, prefetch_ahead.txt: this port's. The base's additions there are
  Katamari's (its SDK natives' lines, its 39 T14 rules).
- app/src/cpu/hot/banjo_hand_natives.h: this port's, with the base's generic part ported by hand (HAND): port 909's
  B16T / Splat16 / WithB16 and the four call sites in the memcpy / memset / bulk natives (the memcpy form by default, as
  the base). Katamari's section and its `#include "cpu/hot/sdk/katamari_sdk_natives.h"` not taken.
- app/katamari_switch_defaults.toml and app/src/cpu/hot/sdk/ (port 907's Katamari SDK natives): Katamari's, not taken
  (as 242c7a53). CMake RENUT_KATAMARI_SDK_NATIVES stays at the base's ON: without the header it only defines a macro.

**Regenerated / rebuilt:** the host generator (pch_h.inja changed), codegen (215 files written) and post_codegen.py in
full (batch 8: 409 files; prefetch rules 31; 45 silent stores), the PC build (which ran them again itself, and built
the new XenosRecomp), the host uam (patch 19; out/deko3d_tools/uam-msys732, the old one kept as uam_before948.exe), the
game's shader package (267 of 267; deko3d_glsl.bin byte-identical, 6fa0de15: ports 915 and 916 change none of this
game's shaders). The DKSH cache was not made again: patch 19 keeps the cache tag uam110-sw8-bnx7, and Ryujinx compiled 0.

**Checks:**
- PC verify `verify_m948` (900 s): every self-check 0 differences (r1 mirror after 937 M calls, call reloads, stack
  forwards), native copies 411 of 411 reached and 0 differences, bulk 408 of 414; 0 errors; 4 movies closed.
- Switch app/out/switch/renut.nro: 60,545,276 bytes, a56c2a52..., 0 errors.
- Ryujinx `emu_m948` (480 s, out/emu_tomls/emu_sync948_noself.toml: the self-test off, as for any build with prefetch
  rules): 0 errors, gameplay, 3 movies closed, 0 run-time compiles; the captures show the same scenes as emu_pgouse905's,
  drawn the same way.
- Tests the range added: 28 pass. Not passing here, and why: katamari_composite_hook_test and port_natives_test's tree
  tests (Katamari's files, not taken); hand_b16_test's count of WithB16 sites (7 or more: Katamari's natives; this port
  has 4); hand_b16_test's and runahead_test's host compiles (this PC's MSYS g++ cannot write its temp files; the
  aarch64 compiles pass); mako_upscale_test (needs numpy, not installed).

**Keys:** none turned on in this game's toml. MAKO (945) acts only when a player picks upscale filter 6.

**Prompt steps left:**
- The run-ahead helper's rules (T14, on by default): done, see below. Originally: they needed this game's miss recordings again (the census build,
  docs/memory-predictor.md), then tools/runahead_rules.py; before the next PGO training (they change the code).
- The composite hook keys (banjo_renut_composite_after_ps, banjo_renut_ui_follow_ps): only when the frame needs them;
  this game's SMAA hook (banjo_renut_smaa_after_ps) is set; not looked at again with a draw log.
- banjo_hot_opt.inc: emptied here (2026-12-17); this game's own list is optional (the user's choice).
- Console: an A/B of the synced build against the one before (the user's word).
- PGO 6 (4e5c0be9) was trained before batch 8 changed the generated code: a release from this tree needs PGO again.
- The 2-day sync timer the prompts now set: the user's choice.

**Done since (2026-12-18):** the run-ahead helper's rules, 29 of them, from new miss recordings (docs/transformers-notes.md
"The run-ahead helper's rules (T14) for this game"). PC verify 0 differences, Ryujinx 0 errors.
