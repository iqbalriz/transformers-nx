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
