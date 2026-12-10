transformers-nx: Transformers: The Game (Xbox 360, title 415607F1) on the Nintendo Switch
=========================================================================================

A ReXGlue static recompilation, built from the Renut ultimate base (renut_nx_ultimate_base): its SDK fork, its
post-codegen CPU passes and Renut's Direct3D-level renderer on plume's deko3d back end. Your own game files are
needed; nothing of the game is in this package except the recompiled code.

Credits: Renut's renderer (its author permits its reuse in these ports), the Renut ultimate base and the ports whose
fixes it carries (its README, THIRD_PARTY_NOTICES.md and docs/ultimate-fixes.md name them), renut-nx, sa2-nx,
NetherSX2_nx, battd_nx, and the bejeweled3-nx / zuma ports (the hot-function method). The movie decoder is
kanelynch-nx's, itself culdcept-nx's (with sasrt-nx's and tw2de_nx's method). GPL-3.0 where the sources are.

SD card layout
--------------
sdmc:/switch/transformers-nx/transformers-nx.nro   the program (start it from the homebrew menu, or from a
                                                   forwarder that launches this path)
sdmc:/switch/transformers-nx/transformers.toml     your options, the only toml the NRO reads (see "The tomls")
sdmc:/switch/transformers-nx/game_root/            the disc's files: default.xex, TRANS.DAT, audio/, FMV/ (extract
                                                   your disc image; the image itself is not read)
sdmc:/switch/transformers-nx/update_root/          REQUIRED: the title update's default.xexp (Title Update 1). The
                                                   port is recompiled from the updated code.
sdmc:/switch/transformers-nx/dlc/                  optional: the DLC package (the Unlocks Pack), installed at the
                                                   first start (not tested on the console yet)
sdmc:/switch/transformers-nx/logs/                 written by the game: renut_NNN.log, logs/rex/rex_profile.log
                                                   and rex_crash.log when something goes wrong

The tomls
---------
The settings are compiled into the NRO, and it reads one file over them: transformers.toml (the package's is
configs/renut_play.toml: your options, every diagnostic off). Delete transformers.toml and the next start writes the
short default one. A toml under any other name does nothing, so to use one of configs/, copy it over
transformers.toml:
  configs/renut_play.toml   for playing (the same as the shipped transformers.toml)
  configs/renut.toml        the log, the CPU stack profiler and the GPU profile on (see "A console profile")
  configs/renut_ab.toml     renut.toml with an in-run A/B: each listed renderer target off and on for 30 s halves;
                            target 1 does nothing on the Switch (the control)

The built-in settings
---------------------
- The picture is the Xbox 360's apart from edge smoothing: 1280x720 in handheld and docked (the console scales it to
  the TV), no MSAA and no SMAA by default. The Xbox 360 drew the game with 2x MSAA; msaa_level = 2 in
  transformers.toml gives that back at a GPU cost. The game menu (hold A+B+X+Y+L+R together) turns on MSAA, SMAA or
  docked dynamic resolution if you want them.
- The post-processing targets are drawn at the Xbox 360's own 8 bits (renut_post_process_precision = "Game"). Each
  of the bloom pyramid's mip levels has its own texture, as on the console. renut_post_process_precision = "High"
  in transformers.toml gives 16-bit targets instead.
- Up to 60 fps (frame_cap = "60"): 60 where the console keeps up, else below it. The game's own cap is 30 fps
  (frame_cap = "Game"): a steadier pace.
- The movies (FMV/, WMV3) are decoded by FFmpeg on the host, picture for picture the game's own decoder's
  (checked: 120 pictures, 0 samples different).
- On the console (handheld, the Unlocks Pack installed): about 56 fps in gameplay, 60 in the menus; the GPU is the
  limit.

A console profile
-----------------
Copy configs/renut.toml over transformers.toml, play the part to measure, close the game (HOME, X, A), and take
logs/renut_NNN.log (the newest) and logs/rex/rex_profile.log. The ELF beside this README (transformers-nx.elf) is
the one this NRO was built from: profile addresses ("image+0x...") map to source lines with
  aarch64-none-elf-addr2line -f -C -e transformers-nx.elf 0x<offset>
and source_<commit>.tgz is the source of that commit. Copy configs/renut_play.toml back over transformers.toml for
playing: the profiler costs CPU time.

Known
-----
- The DLC installer is the base's (Renut upstream's); the Unlocks Pack is not tested on the console.
- Online play is not supported.
